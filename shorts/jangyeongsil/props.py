"""Props: every noun in the script is drawn (no word left as text)."""
import math
import sys

sys.path.insert(0, "/home/user/canva-ai-course/shorts")
from inkcel.ink import Drawing as _D, INK                   # noqa: E402


class Drawing(_D):
    sharp = True

from inkcel import anatomy as A                       # noqa: E402
from inkcel.render import svg_to_image                # noqa: E402
from palette import PAL                               # noqa: E402
from sets import lit_shape                            # noqa: E402


def palanquin(broken=0.0):
    """The royal palanquin (anyeo): lacquered crimson box, gold trim, two
    long carrying poles.  broken: 0 whole .. 1 poles snapped, roof tilted."""
    d = Drawing(1800, 1100, scale=2, seed="palanquin")
    b = broken
    d.part("poles")
    for y in (760, 820):
        if b < 0.5:
            d.shape([(40, y), (1760, y - 10), (1760, y + 26), (40, y + 36)], PAL["gold_dk"], w=4)
            d.planks((40, y, 1760, y + 30), width=200, vertical=True, grain=1)
        else:
            # snapped in the middle: two halves sagging, a splinter star
            d.shape([(40, y - 60), (880, y + 40), (870, y + 74), (40, y - 26)], PAL["gold_dk"], w=4)
            d.shape([(930, y + 60), (1760, y - 40), (1760, y - 6), (935, y + 96)], PAL["gold_dk"], w=4)
            for k in range(6):
                a = -1.2 + k * 0.45
                d.ink([(905, y + 66), (905 + math.cos(a) * 60, y + 66 + math.sin(a) * 60)], w=3.0, taper=(0.05, 0.8))
    d.part("box")
    tilt = b * 18
    box = [(520, 340 + tilt), (1280, 340 - tilt), (1300, 780 - tilt * 0.5), (500, 780 + tilt * 0.5)]
    lit_shape(d, box, PAL["crimson_dk"], PAL["crimson"], (1000, 400), -0.8, w=4.4)
    for x0 in (580, 800, 1020):
        win = [(x0, 420), (x0 + 180, 420), (x0 + 180, 640), (x0, 640)]
        d.shape(win, PAL["gold"], w=3.4)
        for gx in range(x0 + 30, x0 + 180, 36):
            d.ink([(gx, 425), (gx, 635)], w=1.8)
        d.ink([(x0 + 5, 530), (x0 + 175, 530)], w=1.8)
    d.shape([(500, 700), (1300, 690), (1310, 760), (495, 770)], PAL["gold"], w=3.6)
    for x in range(560, 1280, 120):
        d.swirl((x, 730), 18, w=1.8, color=PAL["crimson_dk"])
    d.part("roof")
    rt = b * 40
    rf = [(440, 360 + rt), (900, 140), (1360, 360 - rt * 0.4), (1300, 380), (500, 390 + rt)]
    lit_shape(d, rf, PAL["cobalt_dk"], PAL["cobalt"], (900, 200), -1.9, w=4.4)
    d.shape(A.ellipse((900, 130), 36, 36, 12), PAL["gold"], w=3)
    d.sparkle((890, 120), r=12)
    if b > 0.3:
        for k in range(4):
            d.crack((700 + k * 160, 420 + k * 30), 1.2 + k * 0.2, 120, 2, 3.0)
    return d


def jagyeongru(strike=0):
    """The self-striking water clock: stacked water jars, a tall tower with
    three puppets (bell, drum, gong).  strike: 0 none, 1 bell, 2 drum, 3 gong."""
    d = Drawing(1700, 2400, scale=2, seed="jagyeongru")
    d.part("jars")
    for k, (x, y, w, h) in enumerate(((140, 380, 300, 260), (220, 760, 260, 230), (280, 1100, 230, 210))):
        jar = [(x, y), (x + w, y), (x + w - 20, y + h), (x + 20, y + h)]
        lit_shape(d, jar, PAL["cobalt_dk"], PAL["cobalt"], (x + w * 0.6, y), -1.0, w=4)
        d.shape([(x - 10, y - 30), (x + w + 10, y - 30), (x + w + 10, y), (x - 10, y)], PAL["gold"], w=3.2)
        d.ink([(x + w - 40, y + h), (x + w - 30, y + h + 80)], w=5)
    d.part("stand")
    st = [(100, 1330), (620, 1330), (640, 2300), (80, 2300)]
    lit_shape(d, st, PAL["gold_dk"], PAL["gold"], (400, 1400), -0.6)
    d.planks((85, 1335, 635, 2295), width=80, vertical=True, grain=4)
    d.part("tower")
    tw = [(760, 300), (1560, 300), (1600, 2300), (720, 2300)]
    lit_shape(d, tw, PAL["crimson_dk"], PAL["crimson"], (1250, 400), -0.7, w=4.6)
    d.planks((730, 300, 1590, 2300), width=120, vertical=True, grain=3)
    roofp = [(700, 320), (1160, 120), (1620, 320)]
    d.shape(roofp, PAL["cobalt"], w=4.4)
    # three niches with puppets: bell (top), drum (mid), gong (low)
    for k, (yy, item) in enumerate(((560, "bell"), (1100, "drum"), (1640, "gong"))):
        nich = [(880, yy - 200), (1440, yy - 200), (1440, yy + 200), (880, yy + 200)]
        d.shape(nich, PAL["cobalt_dk"], w=4)
        # the instrument
        if item == "bell":
            bell = [(1250, yy - 120), (1330, yy - 120), (1370, yy + 60), (1210, yy + 60)]
            d.shape(bell, PAL["gold"], w=3.6)
            d.sparkle((1260, yy - 60), r=10)
        elif item == "drum":
            d.shape(A.ellipse((1290, yy), 90, 110, 16), PAL["crimson"], w=3.6)
            d.shape(A.ellipse((1290, yy), 60, 78, 14), PAL["cream"], w=2.6)
        else:
            d.shape(A.ellipse((1290, yy), 100, 100, 18), PAL["gold"], w=3.6)
            d.outline(A.ellipse((1290, yy), 60, 60, 12), w=2)
            d.sparkle((1260, yy - 30), r=10)
        # puppet: cream robe, tiny head, a striking arm
        hit = strike == k + 1
        d.shape([(980, yy + 180), (1100, yy + 180), (1080, yy - 20), (1000, yy - 20)], PAL["cream"], w=3.2)
        d.shape(A.ellipse((1040, yy - 70), 46, 52, 12), PAL["skin"], w=3.2)
        d.fill(A.ellipse((1050, yy - 74), 5, 6, 6), INK, jit=0.1)
        d.fill(A.ellipse((1070, yy - 76), 5, 6, 6), INK, jit=0.1)
        d.shape([(990, yy - 120), (1090, yy - 120), (1080, yy - 150), (1000, yy - 150)], INK, w=2.6)
        ang = -0.2 if hit else -1.1
        ax, ay = 1080, yy + 10
        ex, ey = ax + math.cos(ang) * 140, ay + math.sin(ang) * 140
        d.ink([(ax, ay), ((ax + ex) / 2, (ay + ey) / 2 - 10), (ex, ey)], w=9)
        d.shape(A.ellipse((ex, ey), 20, 20, 8), PAL["gold_dk"], w=2.6)
        if hit:
            for j in range(5):
                a = -1.6 + j * 0.5
                d.ink([(1290 + math.cos(a) * 140, yy + math.sin(a) * 140),
                       (1290 + math.cos(a) * 200, yy + math.sin(a) * 200)], w=3.2, taper=(0.1, 0.6))
    return d


def paddle():
    """Gonjang: the long flat punishment paddle."""
    d = Drawing(400, 1500, scale=2, seed="paddle")
    p = [(160, 40), (240, 40), (250, 700), (330, 760), (340, 1440), (70, 1440), (80, 760), (150, 700)]
    lit_shape(d, p, PAL["gold_dk"], PAL["gold"], (240, 800), 0.2, w=4.2)
    d.planks((80, 760, 330, 1440), width=60, vertical=True, grain=3)
    return d


def annals(fade=0.0):
    """A page of the royal annals with his name column; fade 0..1 erases it."""
    d = Drawing(1000, 1300, scale=2, seed="annals")
    pg = [(80, 60), (920, 80), (940, 1240), (60, 1220)]
    d.shape(pg, PAL["cream_lt"], w=4)
    d.part("cols")
    for k, x in enumerate(range(830, 120, -90)):
        n = 9
        for j in range(n):
            y = 160 + j * 112
            d.ink([(x - 20, y), (x + 18, y + 6)], w=3.0)
            d.ink([(x - 6, y - 16), (x - 2, y + 30)], w=3.0)
            d.ink([(x + 10, y + 20), (x + 22, y + 34)], w=2.4)
    # the column with his name: gold-highlighted, it fades out
    d.part("name")
    x = 470
    d.fill([(x - 46, 130), (x + 46, 130), (x + 46, 1150), (x - 46, 1150)], PAL["gold_lt"], jit=0.5)
    if fade < 1.0:
        for j in range(3):
            y = 200 + j * 200
            w = 5.5 * (1 - fade) + 0.3
            d.ink([(x - 30, y), (x + 30, y + 8)], w=w)
            d.ink([(x, y - 40), (x + 4, y + 70)], w=w)
            d.ink([(x - 24, y + 50), (x + 26, y + 40)], w=w * 0.8)
    return d


def robe_gift():
    """Folded official's robe on a tray — the promotion."""
    d = Drawing(900, 600, scale=2, seed="robe_gift")
    tray = [(60, 420), (840, 420), (800, 540), (100, 540)]
    lit_shape(d, tray, PAL["crimson_dk"], PAL["crimson"], (500, 440), -0.6)
    robe = [(160, 420), (180, 220), (720, 210), (740, 420)]
    lit_shape(d, robe, PAL["cobalt_dk"], PAL["cobalt"], (500, 220), -1.0)
    d.shape([(330, 240), (570, 236), (575, 360), (325, 364)], PAL["gold"], w=3.2)
    d.swirl((410, 300), 26, w=1.8)
    d.swirl((490, 300), 26, w=1.8, flip=-1)
    return d


def tools():
    """Chisel and mallet for close inserts."""
    d = Drawing(900, 500, scale=2, seed="tools")
    d.shape([(60, 220), (420, 200), (430, 260), (70, 280)], PAL["gold_dk"], w=3.6)
    d.planks((65, 205, 425, 275), width=40, vertical=True, grain=2)
    d.shape([(420, 210), (700, 225), (760, 240), (700, 255), (425, 250)], PAL["cream_lt"], w=3.4)
    d.sparkle((690, 236), r=10)
    return d


def broom():
    d = Drawing(500, 1500, scale=2, seed="broom")
    d.shape([(230, 40), (262, 40), (270, 1000), (238, 1000)], PAL["gold_dk"], w=3.4)
    head = [(150, 1000), (350, 1000), (430, 1440), (70, 1440)]
    d.shape(head, PAL["gold"], w=3.6)
    for x in range(90, 420, 22):
        d.ink([(240 + (x - 250) * 0.4, 1020), (x, 1430)], w=1.8)
    d.shape([(140, 1040), (360, 1040), (360, 1080), (140, 1080)], PAL["crimson_dk"], w=2.6)
    return d


def img(d):
    return svg_to_image(d.svg())
