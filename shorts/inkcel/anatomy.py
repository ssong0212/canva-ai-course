"""Reusable caricature anatomy: lidded eyes, brows, mouths with every tooth,
hands with knuckles, bags and folds.  All drawn through Drawing.ink/shape."""
import math

import numpy as np

from .ink import INK, INK_RED, lerp


class Xf:
    """Local -> canvas transform (translate, rotate, scale, mirror)."""

    def __init__(self, ox, oy, s=1.0, ang=0.0, flip=1):
        self.ox, self.oy, self.s, self.ang, self.flip = ox, oy, s, ang, flip
        self.c, self.sn = math.cos(ang), math.sin(ang)

    def __call__(self, p):
        x, y = p[0] * self.flip * self.s, p[1] * self.s
        return (self.ox + x * self.c - y * self.sn, self.oy + x * self.sn + y * self.c)

    def many(self, P):
        return [self(p) for p in P]


def ellipse(c, rx, ry, n=16, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    out = []
    for a in np.linspace(0, 6.283, n + 1)[:-1]:
        x, y = math.cos(a) * rx, math.sin(a) * ry
        out.append((c[0] + x * cr - y * sr, c[1] + x * sr + y * cr))
    return out


# ------------------------------------------------------------------ eyes
def eye(d, c, r, mode, pal, look=(0.15, 0.1), lid=0.42, far=False, bags=2, flip=1):
    """Small, heavy-lidded eye.  mode: neutral blink angry smug shock sad fear."""
    x, y = c
    s = d.scale
    R = r * s
    if mode == "blink":
        P = [(x - R * 1.05, y - R * 0.05), (x, y + R * 0.35), (x + R * 1.05, y - R * 0.05)]
        d.ink(P, w=4.2)
        for k in range(3):
            q = lerp(P[0], P[2], 0.25 + k * 0.25)
            d.ink([(q[0], q[1] + R * 0.25), (q[0] + R * 0.12 * flip, q[1] + R * 0.6)], w=1.8)
        _bags(d, x, y, R, bags + 1)
        return
    if mode == "shock":
        rr = R * 1.75
        d.shape(ellipse((x, y - R * 0.2), rr, rr * 1.08, 18), pal["lilac"], w=3.0)
        d.fill(ellipse((x + look[0] * R * 0.3, y - R * 0.2), R * 0.17, R * 0.19, 8), INK, jit=0.1)
        _bags(d, x, y + R * 0.9, R, bags)
        return
    ry = R * (0.62 if mode != "smug" else 0.48)
    white = ellipse((x, y), R, ry, 16)
    d.fill(white, pal["lilac"], jit=0.3)
    pr = {"angry": 0.24, "fear": 0.2, "smug": 0.42}.get(mode, 0.42) * R
    px, py = x + look[0] * R * flip, y + look[1] * R
    d.fill(ellipse((px, py), pr, pr * 1.1, 10), INK, jit=0.15)
    if mode not in ("angry", "fear"):
        d.fill(ellipse((px - pr * 0.35, py - pr * 0.4), pr * 0.22, pr * 0.22, 6), "#fbf3e4", jit=0.05)
    # upper lid: skin band covering the top of the eye
    lidf = {"smug": 0.62, "sad": 0.6, "angry": 0.3, "fear": 0.12}.get(mode, lid)
    tilt = {"angry": 0.35, "sad": -0.35}.get(mode, 0.0) * flip
    ly = y - ry + 2 * ry * lidf
    lid_poly = [(x - R * 1.25, y - ry * 1.9 - tilt * R * 0.4), (x + R * 1.25, y - ry * 1.9 + tilt * R * 0.4),
                (x + R * 1.12, ly + tilt * R * 0.45), (x, ly + R * 0.08), (x - R * 1.12, ly - tilt * R * 0.45)]
    d.fill(lid_poly, pal["skin"], jit=0.2)
    # thick lash line + lid crease
    d.ink([(x - R * 1.12, ly - tilt * R * 0.45 + 1), (x - R * 0.4, ly + R * 0.1), (x + R * 0.5, ly + R * 0.08),
           (x + R * 1.15, ly + tilt * R * 0.45 - R * 0.05)], w=4.6, taper=(0.1, 0.25))
    d.ink([(x - R * 0.9, ly - R * 0.38 - tilt * R * 0.3), (x, ly - R * 0.3), (x + R * 0.9, ly - R * 0.38 + tilt * R * 0.3)],
          w=1.8, taper=(0.3, 0.3))
    # lower lid
    low_lift = R * (0.28 if mode == "smug" else 0.0)
    d.ink([(x - R * 0.95, y + ry * 0.35 - low_lift * 0.5), (x, y + ry * 1.02 - low_lift),
           (x + R * 0.95, y + ry * 0.35 - low_lift * 0.5)], w=2.0, taper=(0.3, 0.3))
    _bags(d, x, y + ry * 0.55, R, bags)


def _bags(d, x, y, R, n):
    for k in range(n):
        yy = y + R * (0.45 + 0.32 * k)
        ww = R * (0.95 - 0.12 * k)
        d.ink([(x - ww, yy - R * 0.12), (x - ww * 0.2, yy + R * 0.14), (x + ww * 0.6, yy)],
              w=1.6 + 0.3 * (k == 0), taper=(0.3, 0.5))


def brow(d, c, length, mode, w=9.0, flip=1, bushy=True):
    """Brow as a heavy tapered stroke + bristle ticks."""
    x, y = c
    s = d.scale
    L = length * s
    a = {"angry": 0.45, "sad": -0.4, "shock": -0.1, "fear": -0.35, "smug": -0.12}.get(mode, 0.05) * flip
    lift = {"shock": -0.9, "fear": -0.5, "sad": -0.2, "smug": -0.25, "angry": 0.25}.get(mode, 0.0) * L * 0.5
    p0 = (x - L / 2, y + lift - a * L / 2)
    p2 = (x + L / 2, y + lift + a * L / 2)
    mid = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2 - L * (0.12 if mode != "angry" else 0.02))
    d.ink([p0, mid, p2], w=w, taper=(0.15, 0.55) if flip > 0 else (0.55, 0.15))
    if bushy:
        for k in range(7):
            q = lerp(p0, p2, (k + 0.5) / 7)
            d.ink([(q[0], q[1] + L * 0.04), (q[0] + L * 0.05 * flip, q[1] - L * 0.11)], w=1.6, taper=(0.2, 0.6))


# ------------------------------------------------------------------ mouth
def mouth(d, c, width, mode, pal, jaw=0.0, beard_cover=0.0):
    """Mouths.  Open mouths get lip rim, dark inside, tongue, single teeth,
    gums on a grin.  `jaw` (0..1) is how far the jaw has dropped."""
    x, y = c
    s = d.scale
    W = width * s
    if mode in ("neutral", "blink", "sad", "fear-closed"):
        curve = {"sad": 0.18}.get(mode, -0.02)
        P = [(x - W / 2, y + curve * W * 0.6), (x - W * 0.15, y - curve * W * 0.2),
             (x + W * 0.2, y - curve * W * 0.2), (x + W / 2, y + curve * W * 0.6)]
        d.ink(P, w=3.6, taper=(0.25, 0.25))
        d.ink([(x - W * 0.2, y + W * 0.18), (x + W * 0.15, y + W * 0.2)], w=1.8)   # lower lip
        d.ink([(x - W / 2 - W * 0.05, y - W * 0.05 + curve * W * 0.6),
               (x - W / 2 + W * 0.02, y + W * 0.08 + curve * W * 0.6)], w=2.0)   # corner tick
        return
    if mode == "smug":
        P = [(x - W / 2, y - W * 0.12), (x - W * 0.1, y + W * 0.12), (x + W * 0.3, y + W * 0.05), (x + W * 0.55, y - W * 0.2)]
        d.ink(P, w=3.8, taper=(0.2, 0.3))
        d.ink([(x + W * 0.5, y - W * 0.3), (x + W * 0.62, y - W * 0.12)], w=2.0)
        d.ink([(x - W * 0.55, y - W * 0.22), (x - W * 0.46, y - W * 0.05)], w=2.0)
        return
    # ---- open mouths
    op = {"talk": 0.35, "joy": 0.55, "angry": 0.55, "shock": 1.0, "shout": 0.85, "fear": 0.6}.get(mode, 0.5)
    op = max(op, jaw)
    H = W * (0.28 + 0.62 * op)
    smile = {"joy": 0.32, "angry": -0.18, "shout": -0.1, "shock": 0.0, "fear": -0.08}.get(mode, 0.05)
    wide = {"joy": 1.25, "angry": 1.15, "shock": 0.78, "shout": 1.0}.get(mode, 0.9)
    Ww = W * wide
    top = [(x - Ww / 2, y - smile * W * 0.3), (x - Ww * 0.25, y - H * 0.18), (x, y - H * 0.2),
           (x + Ww * 0.25, y - H * 0.18), (x + Ww / 2, y - smile * W * 0.3)]
    bot = [(x + Ww * 0.42, y + H * 0.5), (x + Ww * 0.15, y + H * 0.85), (x - Ww * 0.15, y + H * 0.85),
           (x - Ww * 0.42, y + H * 0.5)]
    if mode == "shock":
        top = [(x - Ww / 2, y + H * 0.1), (x - Ww * 0.3, y - H * 0.25), (x, y - H * 0.3),
               (x + Ww * 0.3, y - H * 0.25), (x + Ww / 2, y + H * 0.1)]
        bot = [(x + Ww * 0.4, y + H * 0.65), (x + Ww * 0.12, y + H * 0.95), (x - Ww * 0.12, y + H * 0.95),
               (x - Ww * 0.4, y + H * 0.65)]
    outer = top + bot
    # lip rim (one step darker skin) then dark inside
    d.fill([(p[0] + (p[0] - x) * 0.12, p[1] + (p[1] - y) * 0.16) for p in outer], pal["skin_dk"], jit=0.4)
    inner = [(p[0], p[1]) for p in outer]
    d.fill(inner, pal["mouth"], jit=0.3)
    # tongue
    tw, ty = Ww * 0.32, y + H * 0.62
    d.fill(ellipse((x + Ww * 0.03, ty), tw, H * 0.22, 10), pal["skin_lt"], jit=0.3)
    d.ink([(x + Ww * 0.03, ty - H * 0.12), (x + Ww * 0.03, ty + H * 0.05)], w=1.6)
    # upper teeth (gums on a grin)
    n_up = 6 if mode != "shock" else 4
    gum_h = H * (0.13 if mode in ("joy", "angry") else 0.0)
    tx0, tx1 = x - Ww * 0.36, x + Ww * 0.36
    ty0 = y - H * 0.17
    if gum_h:
        d.fill([(tx0 - Ww * 0.04, ty0 - 2), (tx1 + Ww * 0.04, ty0 - 2), (tx1, ty0 + gum_h), (tx0, ty0 + gum_h)],
               pal["skin_lt"], jit=0.3, closed_smooth=False)
    th = H * (0.2 if mode != "shock" else 0.14)
    for i in range(n_up):
        a = tx0 + (tx1 - tx0) * i / n_up
        b = tx0 + (tx1 - tx0) * (i + 1) / n_up
        curve = abs((i + 0.5) / n_up - 0.5) * H * 0.12
        q = [(a + 1, ty0 + gum_h + curve), (b - 1, ty0 + gum_h + curve),
             (b - 1.5, ty0 + gum_h + curve + th * d.r(0.85, 1.05)), (a + 1.5, ty0 + gum_h + curve + th * d.r(0.85, 1.05))]
        col = pal["gold"] if pal.get("gold_tooth") == i else pal["cream"]
        d.fill(q, col, jit=0.25, closed_smooth=False)
        d.ink([q[1], q[2]], w=1.6)
    d.ink([(tx0, ty0 + gum_h + th * 1.02), (x, ty0 + gum_h + th * 1.1), (tx1, ty0 + gum_h + th * 1.02)], w=1.6)
    # lower teeth
    n_lo = 5 if mode != "shock" else 4
    by = y + H * (0.58 if mode != "shock" else 0.78)
    for i in range(n_lo):
        a = x - Ww * 0.28 + Ww * 0.56 * i / n_lo
        b = x - Ww * 0.28 + Ww * 0.56 * (i + 1) / n_lo
        q = [(a + 1, by), (b - 1, by), (b - 1.5, by - th * 0.7), (a + 1.5, by - th * 0.65)]
        d.fill(q, pal["cream"], jit=0.2, closed_smooth=False)
        d.ink([q[0], q[3]], w=1.4)
    # lip outline
    d.ink(top, w=3.6, taper=(0.1, 0.1))
    d.ink([top[-1]] + bot + [top[0]], w=4.0, taper=(0.1, 0.1))
    d.ink([(x - Ww * 0.2, y + H * 0.95 + W * 0.06), (x + Ww * 0.18, y + H * 0.95 + W * 0.07)], w=1.8)


# ------------------------------------------------------------------ hands
def _finger(L, W, curl=0.0):
    """Finger outline in local coords (base at origin, pointing +y)."""
    pts_l, pts_r = [], []
    joints = (0.42, 0.74)
    for t in np.linspace(0, 1, 9):
        bulge = sum(0.12 * math.exp(-((t - j) / 0.07) ** 2) for j in joints)
        hw = W / 2 * (1.0 - 0.18 * t + bulge)
        pts_l.append((-hw, t * L))
        pts_r.append((hw, t * L))
    tip = [(-W * 0.3, L + W * 0.2), (0, L + W * 0.34), (W * 0.3, L + W * 0.2)]
    return pts_l + tip + pts_r[::-1]


def hand(d, origin, size, ang, pose, pal, lit=True, flip=1, ring=False, back=True):
    """A caricature hand: puffy knuckles, crease ticks, short dark nails that
    stop at the fingertip, knuckle bumps, optional gold ring.
    pose: open | relaxed | fist | point | grip.  Drawn pointing 'down' (+y)
    in local space before rotation."""
    X = Xf(origin[0], origin[1], size * d.scale / 100.0, ang, flip)
    base = pal["skin"] if lit else pal["skin_dk"]
    hi = pal["skin_lt"] if lit else pal["skin"]
    # palm/back of hand
    palm = [(-38, 0), (34, -4), (44, 40), (40, 78), (-36, 82), (-46, 40)]
    d.shape(X.many(palm), base, w=4.2, gaps=1)
    d.fill(X.many([(-20, 12), (18, 10), (14, 34), (-16, 36)]), hi, jit=0.4)   # lit bone of the back
    fingers = [(-30, 78, 0.2), (-10, 84, 0.05), (12, 84, -0.05), (32, 76, -0.22)]
    Ls = [52, 62, 58, 44]
    if pose in ("fist", "grip", "point"):
        # folded fingers = a row of fat knuckle bumps
        for i, (fx, fy, fa) in enumerate(fingers):
            if pose == "point" and i == 1:
                continue
            bump = [(fx - 12, fy - 6), (fx + 12, fy - 6), (fx + 13, fy + 18), (fx, fy + 26), (fx - 13, fy + 18)]
            d.shape(X.many(bump), base, w=3.6)
            d.ink(X.many([(fx - 7, fy + 6), (fx - 2, fy + 10)]), w=1.6)
            d.ink(X.many([(fx + 2, fy + 9), (fx + 7, fy + 5)]), w=1.6)
            nail = [(fx - 5, fy + 14), (fx + 5, fy + 14), (fx + 4, fy + 20), (fx - 4, fy + 20)]
            d.fill(X.many(nail), pal["nail"], jit=0.1, closed_smooth=False)
    if pose in ("open", "relaxed", "point"):
        for i, (fx, fy, fa) in enumerate(fingers):
            if pose == "point" and i != 1:
                continue
            spread = (fa * (2.2 if pose == "open" else 0.8))
            L = Ls[i] * (0.86 if pose == "relaxed" else 1.0)
            F = _finger(L, 23 - 2 * (i == 3))
            ca, sa = math.cos(spread), math.sin(spread)
            Fp = [(fx + p[0] * ca - p[1] * sa, fy - 6 + p[0] * sa + p[1] * ca) for p in F]
            d.shape(X.many(Fp), base, w=3.8, gaps=1)
            for j in (0.42, 0.74):
                cx, cy = fx - sa * (j * L) , fy - 6 + ca * (j * L)
                d.ink(X.many([(cx - 6 * ca, cy - 6 * sa), (cx - 1 * ca, cy - 1 * sa)]), w=1.6)
                d.ink(X.many([(cx + 2 * ca, cy + 2 * sa), (cx + 6 * ca, cy + 5 * sa + 1)]), w=1.5)
            if back:
                nx, ny = fx - sa * (L * 0.84), fy - 6 + ca * (L * 0.84)
                nail = [(nx - 6 * ca, ny - 6 * sa), (nx + 6 * ca, ny + 6 * sa),
                        (nx + 5 * ca - 9 * sa, ny + 5 * sa + 9 * ca), (nx - 5 * ca - 9 * sa, ny - 5 * sa + 9 * ca)]
                d.fill(X.many(nail), pal["nail"], jit=0.1, closed_smooth=False)
                d.ink(X.many([nail[2], nail[3]]), w=1.4)
            if ring and i == 2:
                ry_ = fy - 6 + ca * (L * 0.3)
                d.shape(X.many([(fx - 13, ry_ - 4), (fx + 13, ry_ - 4), (fx + 13, ry_ + 5), (fx - 13, ry_ + 5)]),
                        pal["gold"], w=2.4)
                d.sparkle(X((fx + 6, ry_)), r=4)
    # thumb
    th_ang = {"open": 0.9, "relaxed": 0.6, "fist": -0.2, "grip": 0.1, "point": -0.1}[pose]
    T = _finger(46, 25)
    ca, sa = math.cos(th_ang), math.sin(th_ang)
    Tp = [(40 + p[0] * ca - p[1] * sa, 22 + p[0] * sa + p[1] * ca) for p in T]
    if pose in ("fist", "point"):
        Tp = [(-6 + p[1] * 0.75, 52 + p[0] * 0.8) for p in T]
    d.shape(X.many(Tp), base, w=3.8)
    # knuckle bumps on the back
    for kx in (-26, -6, 14, 32):
        d.ink(X.many([(kx - 5, 66), (kx, 62), (kx + 5, 66)]), w=1.8)
    d.ticks(X.many([(-30, 10), (30, 8), (30, 56), (-30, 58)]), 5, length=3, w=1.4)
