"""Background life + one-shot accents, drawn in the same ink style (ticks and
dots, palette colours only).  Each fx name may carry '@t' for its trigger time."""
import math

import numpy as np
from PIL import Image, ImageDraw

from palette import PAL

INK = (23, 11, 8)


def rgb(k, a=255):
    c = PAL[k]
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def _rs(seed):
    return np.random.RandomState(seed)


def _w(Mc, x, y):
    q = Mc @ np.array([x, y, 1.0])
    return q[0], q[1]


def _scale(Mc):
    return math.hypot(Mc[0, 0], Mc[1, 0])


def birds(cv, t, Mc, shot, night=False):
    d = ImageDraw.Draw(cv)
    rs = _rs(3)
    for i in range(5):
        x0, y0, sp = rs.uniform(-200, 1100), rs.uniform(150, 650), rs.uniform(60, 110)
        x = (x0 + sp * t) % 1400 - 160
        y = y0 + 18 * math.sin(t * 1.3 + i)
        flap = math.sin(t * 11 + i * 2)
        s = rs.uniform(14, 22)
        col = INK if not night else rgb("cobalt_lt")[:3]
        d.line([(x - s, y - flap * s * 0.6), (x, y + s * 0.2), (x + s, y - flap * s * 0.6)], fill=col, width=4, joint="curve")


def dust(cv, t, Mc, shot, col="cream_lt", n=26, band=(1200, 1900)):
    d = ImageDraw.Draw(cv)
    rs = _rs(5)
    for i in range(n):
        x = (rs.uniform(0, 1080) + 25 * t * rs.uniform(0.5, 1.5)) % 1100 - 10
        y = rs.uniform(*band) + 30 * math.sin(t * 0.8 + i)
        r = rs.uniform(2, 4.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(col, 200))


def motes(cv, t, Mc, shot, night=False):
    # floating specks in the window beam (the beam runs top-right to bottom-left)
    d = ImageDraw.Draw(cv)
    rs = _rs(11)
    col = rgb("night_lit" if night else "cream_lt", 210)
    for i in range(34):
        u = (rs.uniform(0, 1) + t * rs.uniform(0.01, 0.03)) % 1
        wx = 1350 - u * 1100 + rs.uniform(-160, 160)
        wy = 500 + u * 1500 + 25 * math.sin(t + i)
        x, y = _w(Mc, wx, wy)
        r = rs.uniform(1.8, 3.5) * min(2, _scale(Mc))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def burst(cv, t, Mc, shot, t0, kind):
    dt = t - t0
    if not (0 <= dt < 0.7):
        return
    d = ImageDraw.Draw(cv)
    rs = _rs(int(t0 * 100))
    if kind == "splinters":
        cx, cy = _w(Mc, 750, 1590)
        cols = [rgb("gold_dk"), rgb("gold"), rgb("crimson_dk")]
    elif kind == "sparks":
        p = shot["props"][0] if shot.get("props") else dict(x=900, y=1600)
        cx, cy = _w(Mc, p["x"], p["y"] - 80)
        cols = [rgb("gold_lt"), rgb("cream_lt")]
    else:  # impact
        cx, cy = 540, 1000
        cols = [rgb("cream_lt"), rgb("night_lit")]
    s = _scale(Mc)
    for i in range(16):
        a = rs.uniform(0, 2 * math.pi)
        v = rs.uniform(300, 700) * (s if kind != "impact" else 1.6)
        x = cx + math.cos(a) * v * dt
        y = cy + math.sin(a) * v * dt + 900 * dt * dt
        L = rs.uniform(10, 24)
        d.line([(x, y), (x - math.cos(a) * L, y - math.sin(a) * L)], fill=cols[i % len(cols)], width=5)
        d.line([(x, y), (x - math.cos(a) * L, y - math.sin(a) * L)], fill=INK, width=1)
    if kind == "impact" and dt < 0.12:
        for i in range(14):                       # speed lines
            a = i / 14 * 2 * math.pi
            d.line([(cx + math.cos(a) * 260, cy + math.sin(a) * 260), (cx + math.cos(a) * 620, cy + math.sin(a) * 620)],
                   fill=rgb("cream_lt"), width=6)


def star(d, x, y, r, col):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.28
        a = k * math.pi / 4
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d.polygon(pts, fill=col, outline=INK)


def sparkle(cv, t, Mc, shot, t0):
    dt = t - t0
    if not (0 <= dt < 1.1):
        return
    d = ImageDraw.Draw(cv)
    rs = _rs(int(t0 * 10))
    if shot["chars"]:
        import compose
        hx, hy = _w(Mc, *compose.head_world(shot["chars"][0], t))
    else:
        hx, hy = 540, 800
    for i in range(6):
        a = rs.uniform(0, 2 * math.pi)
        rr = rs.uniform(150, 330)
        k = max(0.0, math.sin(min(1, (dt - i * 0.08) / 0.5) * math.pi)) if dt > i * 0.08 else 0
        if k > 0:
            star(d, hx + math.cos(a) * rr, hy + math.sin(a) * rr, 26 * k + 6, rgb("gold_lt"))


def ring(cv, t, Mc, shot, t0):
    dt = (t - t0) % 0.7
    if t < t0:
        return
    d = ImageDraw.Draw(cv)
    p = shot["props"][0]
    cx, cy = _w(Mc, p["x"] + 60, p["y"] - 2400 * p["sc"] * 0.55)
    for k in range(3):
        r = 60 + (dt + k * 0.23) * 380
        a = int(max(0, 255 * (1 - (dt + k * 0.23) / 0.9)))
        if a > 0:
            d.arc((cx - r, cy - r, cx + r, cy + r), -60, 60, fill=INK + (a,), width=6)


def drips(cv, t, Mc, shot):
    if not shot.get("props"):
        return
    d = ImageDraw.Draw(cv)
    p = shot["props"][0]
    s = _scale(Mc) * p["sc"] / 0.42
    freeze = "freeze" in shot.get("fx", [])
    for i, (ox, oy, L) in enumerate(((-230, -1500, 160), (-210, -1290, 140), (-195, -1090, 140))):
        x, y0 = _w(Mc, p["x"] + ox * p["sc"] / 0.42, p["y"] + oy * p["sc"] / 0.42)
        u = 0.62 if freeze and t > 71.2 else ((t * 1.4 + i * 0.37) % 1)
        y = y0 + u * L * s
        r = 6 * s
        d.ellipse((x - r, y - r * 1.4, x + r, y + r), fill=rgb("sky"), outline=INK, width=2)


def torch(cv, t, Mc, shot):
    d = ImageDraw.Draw(cv)
    for wx in (140, 1360):
        x, y = _w(Mc, wx, 1330)
        s = _scale(Mc)
        fl = 1 + 0.18 * math.sin(t * 17 + wx) + 0.1 * math.sin(t * 29)
        glow = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        R = 190 * s * fl
        gd.ellipse((x - R, y - R, x + R, y + R), fill=rgb("night_lit", 38))
        cv.alpha_composite(glow)
        h = 70 * s * fl
        d.polygon([(x - 22 * s, y), (x + 22 * s, y), (x + 5 * s * math.sin(t * 13), y - h)], fill=rgb("gold_lt"), outline=INK)
        d.polygon([(x - 10 * s, y), (x + 10 * s, y), (x, y - h * 0.55)], fill=rgb("cream_lt"))


def moths(cv, t, Mc, shot):
    d = ImageDraw.Draw(cv)
    for i in range(4):
        x, y = _w(Mc, (140, 1360)[i % 2], 1260)
        a = t * (5 + i) + i
        r = 50 + 20 * i
        px, py = x + math.cos(a) * r, y + math.sin(a * 1.3) * r * 0.6
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=rgb("cream_lt"))


def mist(cv, t, Mc, shot):
    over = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for i in range(3):
        y = 1500 + i * 150
        x = (t * (18 + 8 * i) + i * 300) % 1600 - 500
        d.rounded_rectangle((x, y, x + 900, y + 46), 23, fill=rgb("cobalt_lt", 40))
    cv.alpha_composite(over)


def tint(cv, col, a):
    cv.alpha_composite(Image.new("RGBA", cv.size, rgb(col, a)))


def apply(cv, t, Mc, shot, layer):
    for name in shot.get("fx", []):
        nm, _, at = name.partition("@")
        t0 = float(at) if at else None
        if layer == "back":
            if nm == "birds":
                birds(cv, t, Mc, shot)
            elif nm == "birds_night":
                birds(cv, t, Mc, shot, night=True)
            elif nm == "motes":
                motes(cv, t, Mc, shot)
            elif nm == "motes_night":
                motes(cv, t, Mc, shot, night=True)
            elif nm == "torch":
                torch(cv, t, Mc, shot)
            elif nm == "moths":
                moths(cv, t, Mc, shot)
        else:
            if nm == "dust":
                dust(cv, t, Mc, shot)
            elif nm in ("splinters", "sparks", "impact"):
                burst(cv, t, Mc, shot, t0, nm)
            elif nm == "sparkle":
                sparkle(cv, t, Mc, shot, t0)
            elif nm == "ring":
                ring(cv, t, Mc, shot, t0)
            elif nm == "drips":
                drips(cv, t, Mc, shot)
            elif nm == "mist":
                mist(cv, t, Mc, shot)
            elif nm == "dark":
                tint(cv, "night_sh", 95)
            elif nm == "fade_out":
                t1 = shot["t"][1]
                k = min(1, max(0, (t - (t1 - 1.3)) / 1.1))
                if k > 0:
                    cv.alpha_composite(Image.new("RGBA", cv.size, INK + (int(235 * k),)))
