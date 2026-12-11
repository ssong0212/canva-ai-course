"""Frame composer: one shot + time -> finished-ready RGBA frame (1080x1920).

World space = the set layer canvas (1500x2500).  The camera is a centre point,
a zoom and a small roll; each depth layer follows it by its own parallax
factor, and every layer / prop / rig part is drawn once with one affine.
"""
import functools
import math
import sys

sys.path.insert(0, "/home/user/canva-ai-course/shorts")
import numpy as np                                    # noqa: E402
from PIL import Image                                 # noqa: E402

import cast                                           # noqa: E402
import fx                                             # noqa: E402
import props                                          # noqa: E402
import sets                                           # noqa: E402
from inkcel.rig import T, R, S, Pyramid, blit         # noqa: E402

W, H = 1080, 1920
BASE = np.array([750.0, 1250.0])
PARALLAX = {"sky": 0.25, "back": 0.55, "mid": 0.8, "front": 1.0}
FPS = 30

# --------------------------------------------------------------- caches
@functools.lru_cache(None)
def set_pyrs(name):
    return {k: Pyramid(v) for k, v in sets.layers(name).items()}


@functools.lru_cache(None)
def prop_pyr(name, arg):
    f = getattr(props, name)
    im = props.img(f(arg) if arg is not None else f())
    return Pyramid(im)


@functools.lru_cache(None)
def rig(who, outfit):
    hat = "samo" if (who == "jang" and outfit == "official") else "band"
    return cast.build(who, outfit, hat=hat) if who == "jang" else cast.build(who)


HIP_TO_FOOT = {"jang": 780, "king": 710, "min": 468}
# head centre above the feet, in rig px (measured from the design sheet)
HEAD_UP = {"jang": 2200, "king": 2090, "min": 1440}
HEAD_DX = {"jang": 180, "king": 0, "min": 110}
CHEST_UP = {"jang": 1250, "king": 1280, "min": 800}

# --------------------------------------------------------------- poses
POSES = {
    "idle":   dict(uarm_front=-0.15, farm_front=-0.35, uarm_back=0.12, farm_back=0.05, hands=("relaxed", "relaxed")),
    "point":  dict(uarm_front=-1.45, farm_front=-0.12, uarm_back=0.15, farm_back=0.1, hands=("point", "relaxed")),
    "fist":   dict(uarm_front=-1.6, farm_front=-0.9, uarm_back=0.3, farm_back=0.2, hands=("fist", "relaxed")),
    "fist_up": dict(uarm_front=-2.7, farm_front=-0.5, uarm_back=0.5, farm_back=0.3, hands=("fist", "fist")),
    "open":   dict(uarm_front=-0.9, farm_front=-0.5, uarm_back=-0.5, farm_back=-0.4, hands=("open", "open")),
    "hold":   dict(uarm_front=-0.7, farm_front=-1.4, uarm_back=-0.6, farm_back=-1.2, hands=("grip", "grip")),
    "present": dict(uarm_front=-1.1, farm_front=-0.6, uarm_back=-0.9, farm_back=-0.5, hands=("open", "open")),
    "sweep":  dict(uarm_front=-0.55, farm_front=-0.6, uarm_back=-0.35, farm_back=-0.7, hands=("grip", "grip"), torso=0.12),
    "bow":    dict(uarm_front=0.25, farm_front=0.1, uarm_back=0.25, farm_back=0.1, hands=("relaxed", "relaxed"), torso=0.38, head=0.15),
    "cower":  dict(uarm_front=-1.2, farm_front=-2.1, uarm_back=-0.9, farm_back=-2.0, hands=("open", "open"), torso=-0.08, head=0.1),
    "slump":  dict(uarm_front=0.05, farm_front=-0.05, uarm_back=0.05, farm_back=0.0, hands=("relaxed", "relaxed"), torso=0.18, head=0.28),
    "chin":   dict(uarm_front=-0.6, farm_front=-2.3, uarm_back=0.1, farm_back=0.0, hands=("fist", "relaxed"), head=-0.05),
    "raise":  dict(uarm_front=-2.3, farm_front=-0.3, uarm_back=0.2, farm_back=0.1, hands=("grip", "relaxed")),
}
JOINTS = ("uarm_front", "farm_front", "uarm_back", "farm_back", "torso", "head")


def ease_back(x, s=1.9):
    """Snap with overshoot (easeOutBack)."""
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyed(track, t, default):
    """track: list of (time, value) -> value in force at t (step)."""
    v = default
    for k, val in track:
        if t >= k:
            v = val
    return v


def pose_at(ch, t):
    track = ch.get("pose", [(0, "idle")])
    cur, prev, tk = track[0][1], track[0][1], -9
    for k, name in track:
        if t >= k:
            prev, cur, tk = cur, name, k
    a, b = POSES[prev], POSES[cur]
    f = ease_back((t - tk) / 0.22) if tk > -9 else 1.0
    out = {j: a.get(j, 0.0) + (b.get(j, 0.0) - a.get(j, 0.0)) * f for j in JOINTS}
    hands = b["hands"] if f > 0.4 else a["hands"]
    # life: breathing, a little arm drift, head bob; never fully still
    ph = ch.get("phase", 0.0)
    out["torso"] += 0.012 * math.sin(t * 2.1 + ph)
    out["head"] += 0.025 * math.sin(t * 1.7 + ph * 2) + ch.get("nod", 0) * 0.08 * math.sin(t * 9)
    out["uarm_back"] += 0.03 * math.sin(t * 1.9 + ph)
    out["farm_front"] += 0.03 * math.sin(t * 2.3 + ph)
    if ch.get("shake"):
        out["uarm_front"] += 0.12 * math.sin(t * 28)
    if ch.get("sweep"):
        out["uarm_front"] += 0.25 * math.sin(t * 6)
        out["uarm_back"] += 0.25 * math.sin(t * 6)
    return out, hands


def expr_at(ch, t):
    e = keyed(ch.get("ex", [(0, "neutral")]), t, "neutral")
    for a, b in ch.get("talk", []):          # mouth flaps while speaking
        if a <= t < b and int((t - a) * 8.5) % 2 == 0:
            e = {"neutral": "talk", "sad": "talk", "smug": "talk"}.get(e, e)
            if e in ("angry", "shock"):
                e = "shock" if e == "angry" else "angry"
    # blinks every ~2.6 s for calm faces
    ph = ch.get("phase", 0.0)
    if e in ("neutral", "talk", "smug") and ((t + ph) % 2.6) < 0.1:
        e = "blink"
    if ch["who"] == "min" and e in ("talk", "joy", "sad"):
        e = {"talk": "angry", "joy": "smug", "sad": "fear"}[e]
    if ch["who"] == "king" and e in ("smug", "fear"):
        e = {"smug": "joy", "fear": "shock"}[e]
    return e


def char_pos(ch, t):
    x, y = ch["x"], ch["y"]
    if "move" in ch:                        # (t0, t1, dx, dy)
        t0, t1, dx, dy = ch["move"]
        f = smooth((t - t0) / (t1 - t0))
        x, y = x + dx * f, y + dy * f
        if t0 < t < t1:                       # walking bob
            y -= abs(math.sin((t - t0) * 9)) * 14 * ch["sc"]
    if "jump" in ch:                         # startle hop at time
        tj = ch["jump"]
        if tj <= t < tj + 0.35:
            y -= math.sin((t - tj) / 0.35 * math.pi) * 60 * ch["sc"]
    return x, y


def head_world(ch, t):
    x, y = char_pos(ch, t)
    return np.array([x + (-1 if ch.get("flip") else 1) * HEAD_DX[ch["who"]] * ch["sc"], y - HEAD_UP[ch["who"]] * ch["sc"]])


def chest_world(ch, t):
    x, y = char_pos(ch, t)
    return np.array([x, y - CHEST_UP[ch["who"]] * ch["sc"]])


# --------------------------------------------------------------- camera
def resolve_target(shot, tgt, t):
    if isinstance(tgt[0], str):
        kind, i = tgt[0], tgt[1]
        ch = shot["chars"][i]
        p = head_world(ch, t) if kind == "head" else chest_world(ch, t)
        if len(tgt) > 2:
            p = p + np.array(tgt[2])
        return p
    return np.array(tgt, float)


def camera(shot, t):
    """Keys: list of (u, target, zoom[, roll]) with u in 0..1 of the shot."""
    t0, t1 = shot["t"]
    u = (t - t0) / (t1 - t0)
    keys = shot["cam"]
    if u <= keys[0][0]:
        k0 = k1 = keys[0]
        f = 0
    else:
        k0, k1 = keys[0], keys[-1]
        for a, b in zip(keys, keys[1:]):
            if a[0] <= u <= b[0]:
                k0, k1 = a, b
                break
        f = smooth((u - k0[0]) / max(1e-6, k1[0] - k0[0])) if k1 is not k0 else 0
    c = resolve_target(shot, k0[1], t) * (1 - f) + resolve_target(shot, k1[1], t) * f
    z = k0[2] * (1 - f) + k1[2] * f
    roll = (k0[3] if len(k0) > 3 else 0) * (1 - f) + (k1[3] if len(k1) > 3 else 0) * f
    # hand-held sway: the camera never stops
    c = c + np.array([7 * math.sin(t * 0.9 + 1), 6 * math.sin(t * 0.7)]) / z
    sh = shot.get("shake")
    if sh:
        ts, amp = sh
        if ts <= t < ts + 0.5:
            k = (1 - (t - ts) / 0.5) * amp
            c = c + np.array([math.sin(t * 61) * k, math.cos(t * 47) * k])
            roll += math.sin(t * 53) * k * 0.0008
    return c, z, roll


def cam_matrix(c, z, roll, factor):
    cf = BASE + (c - BASE) * factor
    zf = 1 + (z - 1) * factor
    return T(W / 2, H / 2) @ R(roll * factor) @ S(zf) @ T(-cf[0], -cf[1])


# --------------------------------------------------------------- props
def prop_arg(p, t):
    a = p.get("arg")
    if isinstance(a, list):
        a = keyed(a, t, a[0][1])
    return a


def draw_prop(cv, p, t, Mc):
    arg = prop_arg(p, t)
    pyr = prop_pyr(p["name"], arg)
    w, h = pyr.levels[0].size
    x, y = p["x"], p["y"]
    if "bob" in p:
        y += p["bob"] * math.sin(t * 6)
    rot = p.get("rot", 0.0)
    if "swing" in p:                         # (t_hit, amp): paddle / hammer arc
        th, amp = p["swing"]
        rot += amp * math.sin(min(max((t - th) / 0.25, -1), 1) * math.pi / 2)
    M = Mc @ T(x, y) @ R(rot) @ S(p["sc"] * (-1 if p.get("flip") else 1), p["sc"]) @ T(-w / 2, -h)
    blit(cv, pyr, M, p.get("alpha", 1.0))


# --------------------------------------------------------------- frame
def frame(shot, t):
    cv = Image.new("RGBA", (W, H), (23, 11, 8, 255))
    c, z, roll = camera(shot, t)
    for k in ("sky", "back", "mid", "front"):
        pyrs = set_pyrs(shot["set"])
        if k in pyrs:
            blit(cv, pyrs[k], cam_matrix(c, z, roll, PARALLAX[k]))
    Mc = cam_matrix(c, z, roll, 1.0)
    fx.apply(cv, t, Mc, shot, "back")
    for p in shot.get("props", []):
        if not p.get("front"):
            draw_prop(cv, p, t, Mc)
    for ch in sorted(shot["chars"], key=lambda q: q["y"]):
        if "on" in ch and not (ch["on"][0] <= t < ch["on"][1]):
            continue
        pose, hands = pose_at(ch, t)
        e = expr_at(ch, t)
        x, y = char_pos(ch, t)
        sc = ch["sc"]
        fl = -1 if ch.get("flip") else 1
        r = rig(ch["who"], ch.get("outfit", "work"))
        root = Mc @ T(x, y - HIP_TO_FOOT[ch["who"]] * sc) @ S(sc * fl, sc)
        swaps = {"head": "head_" + e, "hand_front": "hand_front_" + hands[0], "hand_back": "hand_back_" + hands[1]}
        r.draw(cv, root, {k: v for k, v in pose.items()}, swaps=swaps)
    for p in shot.get("props", []):
        if p.get("front"):
            draw_prop(cv, p, t, Mc)
    fx.apply(cv, t, Mc, shot, "front")
    return cv
