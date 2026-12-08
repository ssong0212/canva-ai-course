"""Stage sets for 'Jang Yeong-sil'.  Each set = depth layers (sky, back, mid,
front) so the camera gets parallax.  Light is always two flat steps split by
a sharp diagonal.  Layers are drawn at 1x on oversize canvases (camera room).
"""
import math
import sys

sys.path.insert(0, "/home/user/canva-ai-course/shorts")
import numpy as np                                     # noqa: E402

from inkcel.ink import Drawing as _D, INK                   # noqa: E402


class Drawing(_D):
    sharp = True

from inkcel import anatomy as A                       # noqa: E402
from inkcel.render import svg_to_image                # noqa: E402
from palette import PAL                               # noqa: E402

LW, LH = 1500, 2500         # layer canvas (output is 1080x1920)


def clip_half(poly, p0, n):
    """Keep the part of poly where (p - p0) . n >= 0 (Sutherland-Hodgman)."""
    out = []
    P = list(poly)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        da = (a[0] - p0[0]) * n[0] + (a[1] - p0[1]) * n[1]
        db = (b[0] - p0[0]) * n[0] + (b[1] - p0[1]) * n[1]
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def lit_shape(d, poly, base, lit, p0, ang, w=3.4, line=True):
    """Flat base + the lit half cut by a sharp diagonal through p0."""
    d.fill(poly, base, jit=0.6, closed_smooth=False)
    n = (math.cos(ang), math.sin(ang))
    part = clip_half(poly, p0, n)
    if len(part) >= 3:
        d.fill(part, lit, jit=0.3, closed_smooth=False)
    if line:
        d.outline(poly, w=w, gaps=2)


def roof(d, x0, x1, y, h, col, col_dk, eave=60):
    """Korean tiled roof: curved eaves, tile rows of short dashes."""
    pts = [(x0 - eave, y + 20), (x0 - eave * 0.4, y - 10), (x0 + 40, y - h * 0.8), ((x0 + x1) / 2, y - h),
           (x1 - 40, y - h * 0.8), (x1 + eave * 0.4, y - 10), (x1 + eave, y + 20), ((x0 + x1) / 2, y + 30)]
    d.fill(pts, col, jit=0.8, closed_smooth=False)
    d.fill([(x0 - eave, y + 20), ((x0 + x1) / 2, y + 30), (x1 + eave, y + 20), (x1 + eave * 0.6, y + 46),
            (x0 - eave * 0.6, y + 46)], col_dk, jit=0.5, closed_smooth=False)
    d.outline(pts, w=3.6, gaps=2)
    for k in range(1, 6):
        t = k / 6
        yy = y - h * (1 - t) * 0.92
        d.dash_row((x0 + 30 - eave * t * 0.8, yy + 6), (x1 - 30 + eave * t * 0.8, yy + 6), dash=10, gap=6, w=2.0, tilt=1.4)
    d.ink([(x0 - eave, y + 22), (x0 - eave * 0.4, y + 34), ((x0 + x1) / 2, y + 36), (x1 + eave * 0.4, y + 34),
           (x1 + eave, y + 22)], w=4.0)


def pine(d, x, y, h, col, col_dk, trunk):
    d.fill([(x - 10, y), (x + 12, y), (x + 8 + h * 0.05, y - h * 0.7), (x - 4, y - h * 0.72)], trunk, jit=0.5)
    d.ink([(x - 10, y), (x - 4, y - h * 0.72)], w=2.6)
    d.ink([(x + 12, y), (x + 8 + h * 0.05, y - h * 0.7)], w=2.6)
    for k in range(4):
        cy = y - h * (0.45 + k * 0.17)
        cw = h * (0.42 - k * 0.07)
        blob = []
        for j in range(11):
            t = j / 10
            bx = x - cw + 2 * cw * t
            blob.append((bx, cy - (28 + d.r(0, 22)) * math.sin(math.pi * t) - (8 if j % 2 else 0)))
        blob += [(x + cw * 0.7, cy + 22), (x, cy + 30), (x - cw * 0.7, cy + 22)]
        d.fill(blob, col, jit=1.0, closed_smooth=False)
        d.fill([(x - cw, cy + 10), (x - cw * 0.5, cy - 12), (x + cw * 0.6, cy + 10), (x + cw * 0.4, cy + 26)], col_dk, jit=0.6)
        d.outline(blob, w=3.0, gaps=2, sharp=False)
        d.dash_fill(blob, spacing=12, dash=5, gap=6, w=1.4, tilt=1.0)


# ======================================================================
def road(night=False):
    """The royal procession road, spring 1442 (day)."""
    L = {}
    d = Drawing(LW, LH, scale=1, seed="road_sky")
    d.part("sky")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], PAL["sky"], jit=0, closed_smooth=False)
    L["sky"] = d
    d = Drawing(LW, LH, scale=1, seed="road_back")
    d.part("mountains")
    for k, (base, col, lit) in enumerate(((1250, PAL["peri"], PAL["cobalt_lt"]), (1380, PAL["cobalt_lt"], PAL["sky"]))):
        pts = [(0, base + 200)]
        x = 0
        while x < LW:
            pts.append((x, base - d.r(80, 320) * (1.2 - k * 0.4)))
            x += d.r(120, 260)
        pts += [(LW, base + 200), (LW, LH), (0, LH)]
        lit_shape(d, pts, col, lit, (LW * 0.6, base - 300), -2.2, w=3.0)
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed="road_mid")
    d.part("wall")
    wall = [(0, 1420), (LW, 1380), (LW, 1560), (0, 1590)]
    d.fill(wall, PAL["cream_dk"], jit=0.5, closed_smooth=False)
    d.stones((0, 1400, LW, 1580), course=40, brick=(50, 100), color=PAL["cream_dk"], shade=PAL["peri"])
    roof(d, -40, LW + 40, 1395, 70, PAL["cobalt"], PAL["cobalt_dk"], eave=0)
    d.part("pines")
    for x, h in ((140, 620), (420, 520), (1180, 700), (1420, 540)):
        pine(d, x, 1450, h, PAL["cobalt_dk"], "#16245a", PAL["crimson_dk"])
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed="road_front")
    d.part("ground")
    g = [(0, 1560), (LW, 1540), (LW, LH), (0, LH)]
    lit_shape(d, g, PAL["cream_dk"], PAL["cream"], (LW * 0.35, 1700), -0.6, line=False)
    d.ink([(0, 1562), (LW / 2, 1548), (LW, 1542)], w=3.4)
    for k in range(4):   # wheel ruts / footpath marks
        y = 1700 + k * 160
        d.ink([(d.r(0, 300), y), (LW / 2, y + d.r(-20, 20)), (LW - d.r(0, 300), y + d.r(-30, 30))], w=2.2, taper=(0.4, 0.4))
    for _ in range(40):
        x, y = d.r(0, LW), d.r(1600, LH)
        d.shape(A.ellipse((x, y), d.r(8, 22), d.r(5, 12), 8), PAL["cream_dk"] if d.r() < 0.5 else PAL["peri"], w=2.0)
    for _ in range(26):
        x, y = d.r(0, LW), d.r(1580, LH)
        for k in range(4):
            d.ink([(x + k * 6, y), (x + k * 6 + d.r(-6, 6), y - d.r(14, 28))], w=1.8, taper=(0.05, 0.8))
    L["front"] = d
    return L


def yard():
    """Dongnae county office yard — where he was a slave (day)."""
    L = {}
    d = Drawing(LW, LH, scale=1, seed="yard_sky")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], PAL["sky"], jit=0, closed_smooth=False)
    L["sky"] = d
    d = Drawing(LW, LH, scale=1, seed="yard_back")
    d.part("hall")
    body = [(160, 900), (1340, 900), (1340, 1500), (160, 1500)]
    lit_shape(d, body, PAL["cream_dk"], PAL["cream"], (900, 900), -0.9)
    for x in (300, 560, 820, 1080):
        d.shape([(x, 960), (x + 180, 960), (x + 180, 1300), (x, 1300)], PAL["crimson_dk"], w=3.2)
        for gx in range(x + 30, x + 180, 40):
            d.ink([(gx, 970), (gx, 1290)], w=1.8)
        for gy in range(1000, 1300, 50):
            d.ink([(x + 10, gy), (x + 170, gy)], w=1.6)
    for x in (180, 1300):
        d.shape([(x, 880), (x + 40, 880), (x + 40, 1500), (x, 1500)], PAL["crimson"], w=3.4)
    d.planks((160, 1300, 1340, 1500), width=60, vertical=False, grain=4)
    roof(d, 140, 1360, 900, 330, PAL["cobalt"], PAL["cobalt_dk"], eave=120)
    d.shape([(120, 1500), (1380, 1500), (1420, 1600), (80, 1600)], PAL["cream_dk"], w=3.4)
    d.stones((90, 1505, 1410, 1600), course=45, brick=(70, 130))
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed="yard_mid")
    d.part("wall")
    for x0 in (0, 1150):
        w = [(x0, 1280), (x0 + 350, 1280), (x0 + 350, 1700), (x0, 1700)]
        lit_shape(d, w, PAL["peri"], PAL["cream_dk"], (x0 + 175, 1300), -0.8)
        d.stones((x0, 1290, x0 + 350, 1700), course=46, brick=(60, 120))
        roof(d, x0, x0 + 350, 1285, 60, PAL["cobalt"], PAL["cobalt_dk"], eave=20)
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed="yard_front")
    g = [(0, 1650), (LW, 1650), (LW, LH), (0, LH)]
    lit_shape(d, g, PAL["cream_dk"], PAL["cream"], (500, 1800), -0.5, line=False)
    d.ink([(0, 1652), (LW, 1652)], w=3.0)
    d.dots(g, 120, r=1.4)
    d.ticks(g, 60, length=5, w=1.6)
    L["front"] = d
    return L


def workshop(night=False):
    """Jang's workshop: planks, tools, a furnace, one shaft of window light."""
    L = {}
    wall = PAL["night_sh"] if night else PAL["peri"]
    wall_lit = PAL["cobalt_lt"] if night else PAL["cream_dk"]
    beam = PAL["night_lit"] if night else PAL["cream"]
    d = Drawing(LW, LH, scale=1, seed=f"ws_back_{night}")
    d.part("walls")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], wall, jit=0, closed_smooth=False)
    d.planks((0, 300, LW, 1700), width=70, vertical=True, grain=6)
    # window + the single warm beam it throws (sharp edged)
    win = [(980, 520), (1260, 520), (1260, 820), (980, 820)]
    d.shape(win, PAL["sky"] if not night else PAL["cobalt_dk"], w=4)
    for gx in (1050, 1120, 1190):
        d.ink([(gx, 525), (gx, 815)], w=3.2)
    for gy in (620, 720):
        d.ink([(985, gy), (1255, gy)], w=3.2)
    if night:
        d.fill(A.ellipse((1150, 590), 34, 34, 14), PAL["cream"], jit=0.3)
    d.fill([(980, 820), (1260, 820), (840, 1700), (330, 1700)], beam, jit=0.4, closed_smooth=False)
    # tools hanging on pegs
    d.part("tools")
    for i, x in enumerate((180, 330, 480, 630)):
        d.ink([(x, 600), (x, 640)], w=4)
        if i % 2 == 0:   # saw
            d.shape([(x - 20, 640), (x + 20, 640), (x + 10, 940), (x - 10, 940)], PAL["cream_lt"], w=3.0)
            for ty in range(660, 930, 18):
                d.ink([(x + 10, ty), (x + 20, ty + 9)], w=1.6)
            d.shape([(x - 26, 600), (x + 26, 600), (x + 22, 650), (x - 22, 650)], PAL["gold_dk"], w=3)
            d.sparkle((x - 6, 700), r=7)
        else:            # mallet
            d.shape([(x - 8, 640), (x + 8, 640), (x + 8, 880), (x - 8, 880)], PAL["gold_dk"], w=2.8)
            d.shape([(x - 45, 600), (x + 45, 600), (x + 45, 660), (x - 45, 660)], PAL["gold"], w=3.2)
            d.planks((x - 45, 600, x + 45, 660), width=20, vertical=False, grain=2)
    # shelf of jars and gears
    d.shape([(120, 1080), (760, 1080), (760, 1110), (120, 1110)], PAL["gold_dk"], w=3.2)
    for x in (170, 290, 420):
        d.shape([(x - 40, 1080), (x - 50, 1000), (x - 20, 960), (x + 20, 960), (x + 50, 1000), (x + 40, 1080)],
                PAL["cobalt"], w=3.2)
        d.sparkle((x - 18, 1000), r=6) if x == 290 else None
    for x in (560, 680):
        gear = []
        for k in range(16):
            a = k / 16 * 6.283
            rr = 50 if k % 2 == 0 else 38
            gear.append((x + math.cos(a) * rr, 1020 + math.sin(a) * rr))
        d.shape(gear, PAL["gold"], w=3.2)
        d.shape(A.ellipse((x, 1020), 12, 12, 8), PAL["gold_dk"], w=2.2)
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed=f"ws_mid_{night}")
    d.part("bench")
    top = [(150, 1480), (1350, 1460), (1380, 1530), (120, 1550)]
    lit_shape(d, top, PAL["gold_dk"], PAL["gold"], (700, 1500), -0.4)
    d.planks((130, 1485, 1370, 1545), width=30, vertical=False, grain=8)
    for x in (200, 1280):
        d.shape([(x, 1540), (x + 50, 1540), (x + 50, 1900), (x, 1900)], PAL["gold_dk"], w=3.4)
    # furnace (right) for the sparks
    d.part("furnace")
    f = [(1120, 1100), (1400, 1100), (1430, 1460), (1090, 1460)]
    lit_shape(d, f, PAL["crimson_dk"], PAL["crimson"], (1200, 1100), -1.0)
    d.stones((1095, 1105, 1425, 1455), course=36, brick=(50, 90))
    d.shape([(1190, 1300), (1330, 1300), (1330, 1440), (1190, 1440)], INK, w=3)
    d.fill([(1200, 1360), (1320, 1360), (1320, 1435), (1200, 1435)], PAL["gold_lt"], jit=0.6)
    d.fill([(1215, 1395), (1305, 1395), (1300, 1432), (1220, 1432)], PAL["cream_lt"], jit=0.5)
    # wood blank + shavings on the bench
    d.shape([(360, 1440), (700, 1430), (710, 1480), (350, 1490)], PAL["cream_dk"], w=3.2)
    d.planks((355, 1435, 705, 1485), width=16, vertical=False, grain=3)
    for _ in range(14):
        x, y = d.r(720, 980), d.r(1450, 1480)
        d.swirl((x, y), 8, turns=1.2, w=1.8, color=PAL["gold_dk"])
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed=f"ws_front_{night}")
    fl = [(0, 1700), (LW, 1700), (LW, LH), (0, LH)]
    d.fill(fl, PAL["gold_dk"] if not night else PAL["night_sh"], jit=0, closed_smooth=False)
    d.fill([(330, 1700), (840, 1700), (500, LH), (-300, LH)], PAL["gold"] if not night else PAL["night_lit"], jit=0.4,
           closed_smooth=False)
    d.planks((0, 1700, LW, LH), width=90, vertical=False, grain=5)
    d.ink([(0, 1702), (LW, 1702)], w=3.4)
    for _ in range(30):
        x, y = d.r(0, LW), d.r(1720, LH)
        d.swirl((x, y), 7, turns=1.1, w=1.6, color=PAL["cream"])
    L["front"] = d
    return L


def court():
    """The throne hall: sun-moon-five-peaks screen, crimson pillars, a door
    shaft of light on the stone floor."""
    L = {}
    d = Drawing(LW, LH, scale=1, seed="court_back")
    d.part("wall")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], PAL["peri"], jit=0, closed_smooth=False)
    d.planks((0, 0, LW, 1500), width=110, vertical=True, grain=3)
    # the screen
    d.part("screen")
    scr = [(260, 500), (1240, 500), (1240, 1350), (260, 1350)]
    d.shape(scr, PAL["cobalt"], w=4.4)
    d.fill(A.ellipse((480, 660), 70, 70, 16), PAL["crimson"], jit=0.4)      # sun
    d.outline(A.ellipse((480, 660), 70, 70, 16), w=3)
    d.fill(A.ellipse((1020, 660), 60, 60, 16), PAL["cream_lt"], jit=0.4)    # moon
    d.outline(A.ellipse((1020, 660), 60, 60, 16), w=3)
    peaks = [(260, 1200), (360, 900), (480, 1100), (620, 800), (750, 1050), (880, 820), (1020, 1100), (1140, 900),
             (1240, 1200), (1240, 1350), (260, 1350)]
    lit_shape(d, peaks, PAL["cobalt_dk"], PAL["cobalt_lt"], (750, 900), -2.4, w=3.4)
    for x in (380, 640, 900, 1120):   # water swirls at the foot
        d.swirl((x, 1300), 26, w=2.2, color=PAL["cream"])
    for x in (330, 1170):
        pine(d, x, 1340, 300, PAL["crimson_dk"], PAL["crimson_dk"], PAL["gold_dk"])
    d.shape([(240, 480), (1260, 480), (1260, 510), (240, 510)], PAL["gold"], w=3)
    d.shape([(240, 1340), (1260, 1340), (1260, 1370), (240, 1370)], PAL["gold"], w=3)
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed="court_mid")
    d.part("pillars")
    for x in (80, 1330):
        p = [(x, 0), (x + 110, 0), (x + 110, 1720), (x, 1720)]
        lit_shape(d, p, PAL["crimson_dk"], PAL["crimson"], (x + 70, 800), 0.1)
        for y in (200, 700, 1200):
            d.swirl((x + 55, y), 24, w=2.0, color=PAL["gold"])
    d.part("dais")
    for k in range(3):
        y = 1420 + k * 70
        st = [(300 - k * 70, y), (1200 + k * 70, y), (1220 + k * 70, y + 70), (280 - k * 70, y + 70)]
        lit_shape(d, st, PAL["gold_dk"], PAL["gold"], (900, y), -0.7)
        d.swirl((750, y + 35), 16, w=1.8, color=PAL["crimson_dk"])
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed="court_front")
    fl = [(0, 1630), (LW, 1630), (LW, LH), (0, LH)]
    d.fill(fl, PAL["peri"], jit=0, closed_smooth=False)
    d.fill([(900, 1630), (1500, 1630), (1500, LH), (300, LH)], PAL["cream_dk"], jit=0.3, closed_smooth=False)
    d.stones((0, 1640, LW, LH), course=110, brick=(160, 260))
    d.ink([(0, 1632), (LW, 1632)], w=3.4)
    L["front"] = d
    return L


def trial():
    """Night: the State Tribunal yard.  Salmon torchlight, cobalt shadows,
    a pale moon with a soft halo."""
    L = {}
    d = Drawing(LW, LH, scale=1, seed="trial_sky")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], PAL["cobalt_dk"], jit=0, closed_smooth=False)
    for r, op in ((260, 0.10), (190, 0.16), (130, 0.25)):
        d.poly(A.ellipse((1080, 420), r, r, 30), PAL["cobalt_lt"], opacity=op)
    d.shape(A.ellipse((1080, 420), 80, 80, 18), PAL["cream_lt"], w=3)
    d.dots(A.ellipse((1080, 420), 70, 70, 12), 5, r=2, color=PAL["cream_dk"])
    L["sky"] = d
    d = Drawing(LW, LH, scale=1, seed="trial_back")
    d.part("hall")
    body = [(100, 1000), (1400, 1000), (1400, 1560), (100, 1560)]
    lit_shape(d, body, PAL["night_sh"], PAL["night_lit"], (700, 1300), 2.6)
    for x in (220, 520, 820, 1120):
        d.shape([(x, 1060), (x + 160, 1060), (x + 160, 1400), (x, 1400)], PAL["cobalt_dk"], w=3)
        for gx in range(x + 30, x + 160, 34):
            d.ink([(gx, 1070), (gx, 1390)], w=1.6)
    roof(d, 80, 1420, 1000, 320, PAL["cobalt_dk"], "#121c48", eave=120)
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed="trial_mid")
    d.part("bench")
    plat = [(350, 1480), (1150, 1480), (1180, 1580), (320, 1580)]
    lit_shape(d, plat, PAL["night_sh"], PAL["night_lit"], (700, 1500), 2.5)
    d.planks((330, 1485, 1170, 1575), width=26, vertical=False, grain=6)
    # punishment bench with straps
    d.shape([(420, 1760), (1080, 1740), (1090, 1790), (410, 1810)], PAL["gold_dk"], w=3.6)
    d.planks((415, 1745, 1085, 1805), width=24, vertical=False, grain=5)
    for x in (470, 1030):
        d.shape([(x, 1800), (x + 30, 1800), (x + 30, 1920), (x, 1920)], PAL["gold_dk"], w=3)
    for x in (560, 900):
        d.shape([(x, 1738), (x + 26, 1738), (x + 26, 1812), (x, 1812)], PAL["crimson_dk"], w=2.4)
    # torch posts (flames are animated sprites)
    for x in (230, 1270):
        d.shape([(x - 12, 1250), (x + 12, 1250), (x + 16, 1800), (x - 16, 1800)], PAL["gold_dk"], w=3)
        d.shape([(x - 34, 1220), (x + 34, 1220), (x + 24, 1260), (x - 24, 1260)], INK, w=3)
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed="trial_front")
    g = [(0, 1600), (LW, 1600), (LW, LH), (0, LH)]
    lit_shape(d, g, PAL["night_sh"], PAL["night_lit"], (750, 1900), -1.9, line=False)
    d.dots(g, 140, r=1.4, color=PAL["cobalt_dk"])
    d.ticks(g, 40, length=5, w=1.6)
    d.ink([(0, 1602), (LW, 1602)], w=3.0)
    L["front"] = d
    return L


def gate():
    """Night: a city gate.  Someone leaves.  Moon with halo."""
    L = {}
    d = Drawing(LW, LH, scale=1, seed="gate_sky")
    d.fill([(0, 0), (LW, 0), (LW, LH), (0, LH)], PAL["cobalt_dk"], jit=0, closed_smooth=False)
    for r, op in ((300, 0.09), (210, 0.15), (140, 0.24)):
        d.poly(A.ellipse((420, 520), r, r, 30), PAL["cobalt_lt"], opacity=op)
    d.shape(A.ellipse((420, 520), 90, 90, 18), PAL["cream_lt"], w=3)
    L["sky"] = d
    d = Drawing(LW, LH, scale=1, seed="gate_back")
    pts = [(0, 1500)]
    x = 0
    while x < LW:
        pts.append((x, 1300 - d.r(60, 260)))
        x += d.r(140, 260)
    pts += [(LW, 1500), (LW, LH), (0, LH)]
    lit_shape(d, pts, PAL["night_sh"], PAL["cobalt"], (900, 1200), -2.3, w=3)
    L["back"] = d
    d = Drawing(LW, LH, scale=1, seed="gate_mid")
    d.part("gate")
    wall = [(0, 1150), (LW, 1150), (LW, 1700), (0, 1700)]
    lit_shape(d, wall, PAL["night_sh"], PAL["night_lit"], (300, 1400), 0.4)
    d.stones((0, 1160, LW, 1700), course=60, brick=(90, 160))
    arch = [(560, 1700), (560, 1420), (620, 1330), (750, 1290), (880, 1330), (940, 1420), (940, 1700)]
    d.shape(arch, PAL["cobalt_dk"], w=4.4)
    roof(d, 300, 1200, 1150, 300, PAL["cobalt_dk"], "#121c48", eave=140)
    d.shape([(380, 850), (1120, 850), (1120, 1150), (380, 1150)], PAL["night_sh"], w=3.6)
    for x in range(420, 1120, 100):
        d.shape([(x, 870), (x + 20, 870), (x + 20, 1150), (x, 1150)], PAL["crimson_dk"], w=2.4)
    roof(d, 340, 1160, 850, 230, PAL["cobalt_dk"], "#121c48", eave=110)
    L["mid"] = d
    d = Drawing(LW, LH, scale=1, seed="gate_front")
    g = [(0, 1690), (LW, 1690), (LW, LH), (0, LH)]
    lit_shape(d, g, PAL["night_sh"], PAL["night_lit"], (750, 2000), -1.2, line=False)
    d.fill([(600, 1690), (900, 1690), (1300, LH), (200, LH)], PAL["cobalt"], jit=0.5, closed_smooth=False)
    d.dots(g, 100, r=1.4, color=PAL["cobalt_dk"])
    d.ink([(0, 1692), (LW, 1692)], w=3.0)
    L["front"] = d
    return L


SETS = {"road": road, "yard": yard, "workshop": workshop, "court": court, "trial": trial, "gate": gate,
        "workshop_night": lambda: workshop(night=True)}


def layers(name):
    return {k: svg_to_image(v.svg()) for k, v in SETS[name]().items()}
