"""Original cast for 'Jang Yeong-sil' — drawn for this story only.

 * JANG  — the protagonist.  Thin, very tall, an enormous hooked nose, a
           horsehair headband with a tiny topknot, sparse jagged goatee.
 * KING  — a caricature of King Sejong (historical, d. 1450).  Huge round
           mass, giant jaw, thick black beard, winged crown, gold roundel.
 * MIN   — the objecting minister.  Tiny, double-chinned, drooping
           walrus moustache, tall winged gauze hat, sagging eye bags.
 * extras — guard / bearer / judge, same line, fewer marks.
"""
import math
import sys

sys.path.insert(0, __file__.rsplit("/shorts/", 1)[0] + "/shorts")

from inkcel.ink import Drawing, INK, lerp            # noqa: E402
from inkcel import anatomy as A                      # noqa: E402
from inkcel.render import svg_to_image               # noqa: E402
from palette import PAL                              # noqa: E402

EXPRS = ["neutral", "blink", "talk", "angry", "joy", "smug", "shock", "sad", "fear"]


def _jawshift(pts, y_line, dy):
    return [(x, y + dy * min(1.0, max(0.0, (y - y_line) / 60.0))) for x, y in pts]


# ======================================================================
# JANG YEONG-SIL
# ======================================================================
def jang_head(expr="neutral", hat="band"):
    d = Drawing(1000, 1150, scale=2, seed="jang_head")
    P = PAL
    jaw = {"shock": 1.0, "fear": 0.45, "angry": 0.4, "joy": 0.35, "talk": 0.22}.get(expr, 0.0)
    J = jaw * 95
    # ---- back of the neck (drawn under the head)
    d.part("neck")
    d.shape([(380, 820), (560, 830), (575, 1050), (370, 1050)], P["skin"], w=4)
    d.fill([(380, 830), (450, 835), (432, 1045), (372, 1045)], P["skin_dk"], jit=0.5)
    # ---- skull + face silhouette (lumpy, big, features small & central)
    d.part("skull")
    outline = [(395, 905), (300, 820), (232, 690), (205, 545), (214, 450), (240, 395), (262, 330), (300, 280), (352, 232), (395, 214),
               (440, 178), (500, 172), (548, 190), (600, 178), (655, 214), (690, 262), (735, 320), (752, 410), (742, 470), (722, 520),
               (735, 600), (742, 680), (732, 745), (708, 810), (668, 872), (600, 915), (520, 930), (455, 925)]
    outline = _jawshift(outline, 760, J)
    d.fill(outline, P["skin"], jit=1.2)
    # two-step light: back/underside in shadow with a sharp diagonal edge
    sh = [(395, 905), (300, 820), (232, 690), (205, 545), (222, 400), (280, 285), (370, 205),
          (420, 186), (330, 420), (360, 600), (470, 760), (590, 840 + J * 0.9), (660, 875 + J), (600, 915 + J), (520, 930 + J), (455, 925 + J)]
    d.fill(sh, P["skin_dk"], jit=0.8)
    # lit bone: forehead, cheekbone
    d.fill([(520, 215), (640, 230), (700, 300), (690, 360), (560, 330)], P["skin_lt"], jit=1.0)
    d.fill([(600, 560), (690, 545), (712, 600), (640, 625)], P["skin_lt"], jit=0.8)
    # ear
    d.part("ear")
    ear = [(330, 470), (290, 455), (262, 500), (268, 580), (300, 625), (335, 610)]
    d.shape(ear, P["skin_dk"], w=3.6)
    d.ink([(300, 495), (285, 540), (305, 590)], w=2.2)
    d.ink([(310, 520), (318, 560)], w=1.8)
    d.outline(outline, w=4.4, gaps=2, wob=0.9)
    # skull-following wrinkles on the forehead
    d.part("forehead")
    for k, yy in enumerate((300, 335, 368)):
        d.ink([(520 + k * 6, yy + 10), (600, yy - 6), (690, yy + 8)], w=2.0, taper=(0.4, 0.4))
    # pores / ticks on skin
    d.ticks([(450, 600), (700, 600), (690, 760), (470, 760)], 14, length=2.5, w=1.4)
    d.dots([(470, 250), (680, 250), (690, 420), (470, 420)], 10, r=0.9)
    # stubble along the jaw
    d.part("stubble")
    d.stubble(_jawshift([(470, 780), (700, 760), (690, 860), (600, 905), (490, 890)], 760, J), n=70)
    # ---- eyes / brows
    d.part("eyes")
    ey = 465
    A.eye(d, (538, ey), 21, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.3, 0.1), bags=3)
    A.eye(d, (648, ey - 4), 17, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.3, 0.1), bags=2)
    d.part("brows")
    bm = expr if expr in ("angry", "sad", "shock", "fear", "smug") else "neutral"
    A.brow(d, (532, ey - 62), 64, bm, w=8.5, flip=1)
    A.brow(d, (652, ey - 64), 50, bm, w=7.5, flip=-1)
    # ---- the nose: huge, hooked, it breaks the silhouette
    d.part("nose")
    flare = {"angry": 1.25}.get(expr, 1.0)
    nose = [(590, 445), (628, 470), (690, 535), (770, 615), (812, 668), (808, 712), (770, 730),
            (730, 722), (700, 728 * 1.0), (660, 712), (636, 680), (618, 600), (598, 520)]
    d.fill(nose, P["skin"], jit=0.8)
    d.fill([(600, 455), (640, 480), (700, 545), (770, 620), (790, 655), (760, 640), (690, 575), (620, 510)],
           P["skin_lt"], jit=0.5)
    d.fill([(660, 712), (700, 728), (740, 724), (720, 690), (680, 690)], P["skin_dk"], jit=0.5)
    d.ink([(592, 448), (640, 480), (700, 545), (770, 615), (812, 668), (808, 712), (775, 730), (735, 722)], w=4.6, taper=(0.3, 0.1))
    # nostril + wing
    d.ink([(668 - 8 * flare, 712), (654 - 10 * flare, 690), (668, 668), (700, 672)], w=3.6, taper=(0.1, 0.4))
    d.fill(A.ellipse((735, 716), 15 * flare, 7 * flare, 10, -0.15), INK, jit=0.2)
    d.dots([(700, 600), (790, 650), (790, 700), (700, 700)], 8, r=1.0)
    # deep nose-to-cheek fold
    d.ink([(650, 690), (628, 745 + J * 0.3), (630, 795 + J * 0.6)], w=3.0, taper=(0.2, 0.5))
    # ---- mouth
    d.part("mouth")
    mmode = {"neutral": "neutral", "blink": "neutral", "talk": "talk", "angry": "angry", "joy": "joy",
             "smug": "smug", "shock": "shock", "sad": "sad", "fear": "fear"}[expr]
    A.mouth(d, (668, 782 + J * 0.35), 82, mmode, P, jaw=jaw)
    # ---- sparse jagged goatee that follows the jaw
    d.part("goatee")
    gy = 862 + J
    goatee = [(620, gy - 30), (660, gy - 36), (690, gy - 20), (686, gy + 30), (668, gy + 72), (650, gy + 40),
              (640, gy + 80), (624, gy + 30), (608, gy + 50), (606, gy - 6)]
    d.fill(goatee, INK, jit=1.4)
    d.fur([(606, gy + 10), (640, gy + 80), (686, gy + 20)], n=12, length=8, w=1.8)
    # ---- headband (manggeon: black horsehair) + tiny topknot
    d.part("band")
    if hat == "band":
        band = [(238, 352), (360, 262), (520, 236), (680, 270), (745, 330), (738, 372), (670, 318),
                (520, 290), (370, 316), (250, 400)]
        d.fill(band, INK, jit=0.6)
        for k in range(5):
            d.dash_row((300 + k * 90, 330 - k * 12 + (10 if k > 2 else 0)), (370 + k * 90, 318 - k * 10),
                       dash=5, gap=4, w=1.6, color=PAL["cobalt_lt"], tilt=1.2)
        d.part("topknot")
        knot = [(430, 182), (470, 110), (520, 96), (555, 125), (548, 182)]
        d.shape(knot, INK, w=3.6)
        d.ink([(470, 140), (520, 120)], w=1.8, color=PAL["cobalt_lt"])
        # cloth tie knot behind the ear
        d.shape([(222, 380), (186, 360), (170, 410), (208, 420)], PAL["cream"], w=3.2)
        d.shape([(188, 410), (150, 470), (130, 540), (170, 520), (205, 440)], PAL["cream"], w=3.2)
        d.ticks([(150, 470), (190, 430), (175, 510), (140, 530)], 4, length=3, w=1.4)
    elif hat == "samo":   # official's gauze hat (after promotion)
        d.part("samo")
        cap = [(250, 330), (300, 170), (460, 120), (640, 150), (720, 240), (740, 330), (520, 300)]
        d.shape(cap, INK, w=4)
        d.shape([(380, 160), (400, 40), (560, 30), (600, 140)], INK, w=4)
        for side in (-1, 1):
            wx = 490 + side * 300
            d.shape([(wx - 70, 110), (wx + 70, 90), (wx + 80, 140), (wx - 60, 160)], INK, w=3.4)
            d.ink([(wx - 50, 115), (wx + 60, 100)], w=1.6, color=PAL["cobalt_lt"])
        d.dash_row((300, 290), (700, 270), dash=4, gap=6, w=1.4, color=PAL["cobalt_lt"], tilt=1.3)
    return d


def jang_body(outfit="work"):
    """Torso, legs, collar for Jang.  Returns dict of Drawings."""
    P = PAL
    out = {}
    # ---------------- torso + legs (one piece; long robe / trousers)
    d = Drawing(900, 2000, scale=2, seed=f"jang_body_{outfit}")
    d.part("legs")
    if outfit == "work":
        # wide trousers tied at the ankle, straw shoes
        for side, x in ((-1, 360), (1, 540)):
            leg = [(x - 95, 1100), (x + 95, 1100), (x + 105, 1700), (x + 60, 1820), (x - 60, 1820), (x - 100, 1700)]
            d.shape(leg, P["cream"], w=4)
            d.fill([(x + 10 * side, 1110), (x + 95 * side, 1110), (x + 100 * side, 1690), (x + 30 * side, 1700)],
                   P["cream_dk"], jit=0.6) if side < 0 else None
            d.ink([(x - 80, 1760), (x + 80, 1760)], w=3.0)
            d.ink([(x - 20, 1300), (x, 1500), (x + 10, 1680)], w=2.0)
            shoe = [(x - 70, 1820), (x + 90, 1815), (x + 120, 1870), (x - 75, 1880)]
            d.shape(shoe, P["gold_dk"], w=3.6)
            d.dash_row((x - 60, 1845), (x + 100, 1845), dash=6, gap=4, w=1.6, tilt=0.9)
        torso = [(330, 60), (570, 60), (620, 140), (650, 600), (680, 1160), (220, 1160), (250, 600), (280, 140)]
        d.part("torso")
        d.shape(torso, P["cream"], w=4.4)
        d.fill([(330, 60), (450, 60), (420, 1160), (220, 1160), (250, 600), (280, 140)], P["cream_dk"], jit=0.7)
        # jeogori overlap + tie
        d.ink([(560, 80), (430, 380), (300, 600)], w=3.6)
        d.shape([(430, 380), (520, 400), (470, 440)], P["crimson"], w=3)
        d.ink([(470, 420), (520, 640), (500, 760)], w=3.2, color=None)
        d.shape([(495, 410), (520, 640), (545, 650), (515, 410)], P["crimson"], w=2.6)
        # waist sash + leather tool pouch
        d.shape([(236, 700), (668, 690), (672, 760), (232, 772)], P["cobalt"], w=4)
        d.dash_row((250, 735), (650, 725), dash=6, gap=5, w=1.8, color=P["cobalt_lt"], tilt=0.8)
        pouch = [(560, 760), (660, 755), (670, 900), (570, 910)]
        d.shape(pouch, P["gold_dk"], w=3.6)
        d.ink([(560, 800), (665, 795)], w=2.0)
        d.ticks(pouch, 6, length=3, w=1.4)
        # chisel handle sticking out of the pouch
        d.shape([(590, 700), (612, 700), (616, 770), (594, 770)], P["gold"], w=2.6)
        d.planks((594, 700, 614, 770), width=9, grain=1)
        # patched knee and cloth texture
        d.ticks(torso, 30, length=4, w=1.4)
        d.check([(420, 960), (520, 960), (520, 1060), (420, 1060)], cell=14, colors=(P["cobalt_lt"],))
        d.outline([(420, 960), (520, 960), (520, 1060), (420, 1060)], w=2.6)
    else:
        # official's robe (dallyeong), cobalt with a gold chest badge
        robe = [(320, 60), (580, 60), (640, 140), (700, 700), (760, 1830), (140, 1830), (200, 700), (260, 140)]
        d.part("robe")
        d.shape(robe, P["cobalt"], w=4.4)
        d.fill([(320, 60), (440, 60), (390, 1830), (140, 1830), (200, 700), (260, 140)], P["cobalt_dk"], jit=0.7)
        d.ink([(450, 1000), (430, 1400), (440, 1820)], w=2.4)
        d.ink([(600, 1100), (630, 1500), (650, 1820)], w=2.0)
        badge = [(330, 380), (570, 380), (575, 600), (325, 600)]
        d.shape(badge, P["gold"], w=3.4)
        d.swirl((410, 470), 30, w=2.0)
        d.swirl((490, 510), 30, w=2.0, flip=-1)
        d.ticks(badge, 10, length=3, w=1.4)
        d.shape([(210, 760), (690, 750), (695, 800), (205, 812)], P["gold_dk"], w=3.6)   # belt
        for bx in range(250, 690, 70):
            d.fill(A.ellipse((bx, 780), 14, 10, 8), P["gold_lt"], jit=0.2)
        d.dash_fill([(220, 900), (680, 900), (740, 1800), (160, 1800)], spacing=40, dash=5, gap=30, w=1.4,
                    color=P["cobalt_lt"], tilt=1.0)
        for side, x in ((-1, 360), (1, 540)):
            shoe = [(x - 70, 1810), (x + 90, 1805), (x + 120, 1870), (x - 75, 1880)]
            d.shape(shoe, INK, w=3.6)
    out["torso"] = d
    # ---------------- collar (sits over the neck join)
    c = Drawing(500, 300, scale=2, seed=f"jang_collar_{outfit}")
    c.part("collar")
    col = P["cream_lt"] if outfit == "work" else P["cream"]
    c.shape([(60, 120), (250, 20), (440, 120), (400, 200), (250, 110), (100, 200)], col, w=4)
    c.ink([(250, 110), (250, 200)], w=2.6)
    out["collar"] = c
    # ---------------- arm segments (wide sleeves)
    for side, lit in (("front", True), ("back", False)):
        base = (P["cream"] if outfit == "work" else P["cobalt"]) if lit else (P["cream_dk"] if outfit == "work" else P["cobalt_dk"])
        u = Drawing(320, 620, scale=2, seed=f"jang_uarm_{side}_{outfit}")
        u.part("upper")
        u.shape([(90, 30), (230, 30), (260, 560), (70, 580)], base, w=4)
        u.ink([(150, 120), (160, 300), (150, 500)], w=2.0)
        u.ticks([(90, 40), (230, 40), (250, 560), (80, 560)], 8, length=3, w=1.3)
        out[f"uarm_{side}"] = u
        f = Drawing(380, 600, scale=2, seed=f"jang_farm_{side}_{outfit}")
        f.part("fore")
        sleeve = [(90, 20), (250, 20), (330, 470), (250, 560), (60, 560), (40, 470)]
        f.shape(sleeve, base, w=4)
        f.shape([(60, 500), (300, 490), (300, 560), (60, 570)], P["cream_lt"] if outfit != "work" else P["cream_dk"], w=3.4)
        f.ink([(130, 100), (110, 300), (130, 460)], w=2.0)
        out[f"farm_{side}"] = f
    return out


def jang_hand(pose="relaxed", lit=True):
    d = Drawing(320, 360, scale=2, seed=f"jang_hand_{pose}_{lit}")
    d.part("hand")
    A.hand(d, (160, 40), 115, 0.0, pose, PAL, lit=lit)
    return d


# ======================================================================
# KING SEJONG (caricature)
# ======================================================================
def king_head(expr="neutral"):
    d = Drawing(1200, 1200, scale=2, seed="king_head")
    P = PAL
    jaw = {"shock": 1.0, "fear": 0.4, "angry": 0.45, "joy": 0.5, "talk": 0.25}.get(expr, 0.0)
    J = jaw * 90
    d.part("skull")
    # enormous square jaw, small skull top, jowls
    outline = [(330, 1000), (240, 870), (220, 700), (250, 520), (330, 400), (460, 330), (620, 320),
               (770, 360), (870, 450), (910, 560), (905, 650), (935, 740), (950, 850), (920, 960),
               (840, 1050), (720, 1100), (560, 1110), (420, 1080)]
    outline = _jawshift(outline, 760, J)
    d.fill(outline, P["skin"], jit=1.4)
    sh = [(330, 1000 + J), (240, 870 + J * 0.6), (220, 700), (250, 520), (330, 400), (400, 360), (360, 600),
          (470, 860), (700, 1000 + J), (840, 1050 + J), (720, 1100 + J), (560, 1110 + J), (420, 1080 + J)]
    d.fill(sh, P["skin_dk"], jit=0.9)
    d.fill([(600, 360), (760, 380), (840, 460), (700, 470)], P["skin_lt"], jit=0.8)
    d.fill([(740, 660), (860, 650), (890, 720), (780, 740)], P["skin_lt"], jit=0.8)
    # ear
    d.part("ear")
    d.shape([(300, 560), (250, 545), (232, 620), (248, 700), (290, 730), (320, 700)], P["skin_dk"], w=3.6)
    d.ink([(265, 590), (258, 650), (285, 700)], w=2.2)
    d.outline(outline, w=4.6, gaps=2, wob=1.0)
    # double chin + jowl folds
    d.part("folds")
    d.ink(_jawshift([(420, 1030), (560, 1075), (720, 1060)], 760, J), w=2.4, taper=(0.3, 0.3))
    d.ink(_jawshift([(330, 880), (360, 950), (420, 990)], 760, J), w=2.2, taper=(0.3, 0.4))
    d.ticks([(450, 700), (850, 700), (850, 900), (450, 900)], 14, length=2.4, w=1.3)
    # ---- eyes (small, under heavy lids, deep bags)
    d.part("eyes")
    ey = 590
    A.eye(d, (610, ey), 20, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.25, 0.1), bags=3)
    A.eye(d, (750, ey - 4), 17, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.25, 0.1), bags=3)
    d.part("brows")
    bm = expr if expr in ("angry", "sad", "shock", "fear", "smug") else "neutral"
    A.brow(d, (605, ey - 58), 72, bm, w=11, flip=1)
    A.brow(d, (752, ey - 60), 56, bm, w=9.5, flip=-1)
    # ---- short broad nose
    d.part("nose")
    nose = [(690, 580), (720, 640), (770, 700), (790, 740), (760, 770), (700, 770), (668, 742), (672, 660)]
    d.shape(nose, P["skin"], w=4.2)
    d.fill([(700, 610), (740, 670), (770, 720), (740, 715), (700, 650)], P["skin_lt"], jit=0.4)
    d.fill(A.ellipse((745, 755), 13, 6, 8), INK, jit=0.2)
    d.fill(A.ellipse((690, 752), 9, 5, 8), INK, jit=0.2)
    d.ink([(660, 760), (620, 820 + J * 0.3), (615, 880 + J * 0.6)], w=3.2, taper=(0.2, 0.5))
    # ---- mouth (placed so a grin clears the moustache)
    d.part("mouth")
    mmode = {"neutral": "neutral", "blink": "neutral", "talk": "talk", "angry": "angry", "joy": "joy",
             "smug": "smug", "shock": "shock", "sad": "sad", "fear": "fear"}[expr]
    my = 848 + J * 0.35
    # moustache first (it sits above the mouth and lifts on a grin)
    d.part("moustache")
    lift = {"joy": -22, "smug": -10}.get(expr, 0)
    must = [(560, 805 + lift), (640, 782), (720, 790), (800, 780 + lift), (860, 820 + lift), (820, 830 + lift),
            (720, 822), (640, 822), (585, 840 + lift)]
    d.fill(must, INK, jit=1.4)
    d.fur([(560, 820 + lift), (720, 826), (860, 828 + lift)], n=18, length=9, w=1.8)
    d.part("mouth2")
    A.mouth(d, (705, my + 10), 96, mmode, P, jaw=jaw)
    # ---- thick black beard following the jaw
    d.part("beard")
    by = 960 + J
    beard = [(560, by - 60), (640, by - 40), (720, by - 46), (820, by - 70), (850, by + 10), (800, by + 120),
             (760, by + 200), (720, by + 140), (690, by + 230), (650, by + 140), (610, by + 190), (580, by + 90),
             (540, by + 20)]
    d.fill(beard, INK, jit=1.8)
    d.fur([(540, by + 20), (610, by + 190), (690, by + 230), (760, by + 200), (850, by + 10)], n=26, length=10, w=2.0)
    d.dash_row((600, by + 20), (790, by + 10), dash=6, gap=8, w=1.4, color=P["cobalt_lt"], tilt=1.3)
    # ---- crown: ikseongwan with two upright wings
    d.part("crown")
    cap = [(300, 470), (330, 330), (470, 250), (650, 240), (820, 290), (900, 420), (880, 470), (620, 420)]
    d.shape(cap, INK, w=4.2)
    d.shape([(430, 260), (470, 120), (700, 110), (760, 250)], INK, w=4.2)
    # ikseongwan wings: two tall narrow plates at the BACK of the cap (screen
    # left in this 3/4 view), overlapping, so they read as a crown not ears
    for k, (wx, wy, rot) in enumerate(((395, 150, -0.35), (455, 125, -0.18))):
        leaf = A.ellipse((wx, wy), 30, 105, 14, rot=rot)
        d.shape(leaf, INK, w=3.2)
        d.ink(A.ellipse((wx, wy), 20, 88, 12, rot=rot)[1:7], w=1.6, color=P["gold"])
    d.dash_row((350, 430), (860, 420), dash=4, gap=7, w=1.4, color=P["cobalt_lt"], tilt=1.3)
    d.sparkle((700, 180), r=9)
    return d


def king_body():
    P = PAL
    out = {}
    d = Drawing(1500, 1900, scale=2, seed="king_body")
    d.part("robe")
    # a vast round crimson robe (gonryongpo)
    robe = [(560, 60), (940, 60), (1180, 260), (1330, 800), (1360, 1750), (140, 1750), (170, 800), (320, 260)]
    d.shape(robe, P["crimson"], w=4.6)
    d.fill([(560, 60), (700, 60), (560, 900), (520, 1750), (140, 1750), (170, 800), (320, 260)], P["crimson_dk"], jit=0.8)
    d.fill([(1000, 200), (1150, 320), (1230, 620), (1100, 560)], P["crimson_lt"], jit=0.6)
    d.part("medallion")
    d.medallion((750, 520), 150, P["gold"], P["crimson"])
    d.part("brocade")
    for k in range(14):
        x = d.r(260, 1240)
        y = d.r(1000, 1650)
        d.swirl((x, y), 18, w=1.6, color=P["gold"], flip=1 if k % 2 else -1)
    d.part("belt")
    d.shape([(230, 860), (1270, 850), (1280, 930), (225, 945)], P["gold"], w=4)
    for bx in range(300, 1260, 90):
        d.shape(A.ellipse((bx, 896), 24, 18, 8), P["cobalt"], w=2.2)
        d.sparkle((bx + 6, 890), r=4) if bx % 270 == 30 else None
    d.part("hem")
    d.ink([(700, 1000), (690, 1400), (700, 1740)], w=2.6)
    d.ink([(1000, 1000), (1050, 1400), (1080, 1740)], w=2.2)
    for x in (560, 900):
        d.shape([(x, 1740), (x + 170, 1735), (x + 200, 1800), (x - 10, 1810)], INK, w=3.6)
    out["torso"] = d
    c = Drawing(700, 360, scale=2, seed="king_collar")
    c.part("collar")
    c.shape([(60, 150), (350, 30), (640, 150), (590, 250), (350, 130), (110, 250)], P["cream"], w=4)
    c.ink([(350, 130), (350, 250)], w=2.6)
    out["collar"] = c
    for side, lit in (("front", True), ("back", False)):
        base = P["crimson"] if lit else P["crimson_dk"]
        u = Drawing(440, 640, scale=2, seed=f"king_uarm_{side}")
        u.part("upper")
        u.shape([(90, 30), (350, 30), (390, 580), (60, 600)], base, w=4.2)
        u.swirl((220, 300), 20, w=1.6, color=P["gold"])
        out[f"uarm_{side}"] = u
        f = Drawing(520, 620, scale=2, seed=f"king_farm_{side}")
        f.part("fore")
        f.shape([(80, 20), (360, 20), (470, 480), (360, 580), (60, 580), (30, 480)], base, w=4.2)
        f.shape([(50, 520), (420, 505), (430, 580), (50, 590)], P["gold"], w=3.4)
        f.swirl((230, 280), 20, w=1.6, color=P["gold"], flip=-1)
        out[f"farm_{side}"] = f
    return out


def king_hand(pose="relaxed", lit=True):
    d = Drawing(420, 460, scale=2, seed=f"king_hand_{pose}_{lit}")
    d.part("hand")
    A.hand(d, (210, 50), 150, 0.0, pose, PAL, lit=lit, ring=True)
    return d


# ======================================================================
# THE MINISTER (tiny, walrus moustache)
# ======================================================================
def min_head(expr="neutral"):
    d = Drawing(1000, 1100, scale=2, seed="min_head")
    P = PAL
    jaw = {"shock": 1.0, "angry": 0.75, "joy": 0.35, "talk": 0.25, "fear": 0.5}.get(expr, 0.0)
    J = jaw * 80
    d.part("skull")
    outline = [(330, 880), (250, 760), (215, 600), (240, 460), (320, 360), (440, 310), (580, 312),
               (700, 360), (775, 450), (790, 560), (770, 650), (785, 740), (760, 840), (690, 930),
               (580, 980), (470, 975), (390, 940)]
    outline = _jawshift(outline, 760, J)
    d.fill(outline, P["skin"], jit=1.3)
    d.fill([(330, 880 + J), (250, 760), (215, 600), (240, 460), (320, 360), (380, 335), (350, 560), (450, 780),
            (620, 900 + J), (690, 930 + J), (580, 980 + J), (470, 975 + J), (390, 940 + J)], P["skin_dk"], jit=0.9)
    d.fill([(560, 340), (690, 380), (740, 460), (620, 430)], P["skin_lt"], jit=0.7)
    d.part("ear")
    d.shape([(300, 560), (260, 550), (245, 620), (262, 690), (300, 700)], P["skin_dk"], w=3.4)
    d.outline(outline, w=4.4, gaps=2)
    # double chin: two stacked folds
    d.part("chins")
    for k in range(2):
        d.ink(_jawshift([(430, 900 + k * 40), (560, 940 + k * 40), (690, 905 + k * 32)], 760, J), w=2.4, taper=(0.3, 0.3))
    d.ticks([(450, 640), (740, 640), (740, 820), (450, 820)], 12, length=2.4, w=1.3)
    # skull-following wrinkles
    for yy in (380, 410):
        d.ink([(470, yy + 10), (580, yy - 8), (680, yy + 6)], w=1.8, taper=(0.4, 0.4))
    d.part("eyes")
    ey = 560
    A.eye(d, (560, ey), 18, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.2, 0.15), lid=0.5, bags=4)
    A.eye(d, (672, ey - 2), 15, {"talk":"neutral","joy":"smug"}.get(expr, expr), P, look=(0.2, 0.15), lid=0.5, bags=3)
    d.part("brows")
    bm = expr if expr in ("angry", "sad", "shock", "fear", "smug") else "neutral"
    A.brow(d, (556, ey - 52), 56, bm, w=7.5, flip=1)
    A.brow(d, (676, ey - 54), 44, bm, w=6.5, flip=-1)
    d.part("nose")
    nose = [(630, 560), (650, 620), (700, 680), (690, 720), (640, 724), (610, 700)]
    d.shape(nose, P["skin_lt"], w=4.0)
    d.fill(A.ellipse((668, 712), 10 * (1.3 if expr == "angry" else 1), 5, 8), INK, jit=0.2)
    d.part("mouth")
    mmode = {"neutral": "neutral", "blink": "neutral", "talk": "talk", "angry": "shout", "joy": "joy",
             "smug": "smug", "shock": "shock", "sad": "sad", "fear": "fear"}[expr]
    A.mouth(d, (650, 800 + J * 0.45), 74, mmode, P, jaw=jaw)
    # drooping walrus moustache (hangs down at the sides, lifts in a grin)
    d.part("moustache")
    lift = {"joy": -18, "smug": -8}.get(expr, 0)
    for side in (-1, 1):
        sx = 650
        m = [(sx, 745), (sx + side * 70, 750 + lift), (sx + side * 120, 800 + lift), (sx + side * 130, 900 + lift + J * 0.4),
             (sx + side * 110, 940 + lift + J * 0.4), (sx + side * 96, 850 + lift), (sx + side * 40, 785)]
        d.fill(m, P["cream"], jit=1.2)
        d.fur(m[1:5], n=12, length=7, w=1.6, out=side)
        d.ink(m[:5], w=2.8, taper=(0.2, 0.5))
    # tall gauze hat with side wings
    d.part("hat")
    cap = [(240, 470), (280, 330), (420, 280), (600, 280), (740, 330), (790, 470), (520, 420)]
    d.shape(cap, INK, w=4)
    d.shape([(360, 300), (380, 80), (640, 70), (680, 290)], INK, w=4)
    for side in (-1, 1):
        wx = 515 + side * 330
        d.ink([(515 + side * 150, 240), (wx - side * 70, 222)], w=3.0)
        d.shape([(wx - 80, 200), (wx + 80, 180), (wx + 90, 230), (wx - 70, 250)], INK, w=3.2)
    d.dash_row((300, 450), (760, 440), dash=4, gap=7, w=1.4, color=P["cobalt_lt"], tilt=1.3)
    d.dash_row((400, 180), (640, 170), dash=4, gap=7, w=1.4, color=P["cobalt_lt"], tilt=1.3)
    return d


def min_body():
    P = PAL
    out = {}
    d = Drawing(800, 1100, scale=2, seed="min_body")
    d.part("robe")
    robe = [(300, 50), (500, 50), (600, 200), (680, 600), (720, 1040), (80, 1040), (120, 600), (200, 200)]
    d.shape(robe, P["cobalt"], w=4.2)
    d.fill([(300, 50), (400, 50), (360, 1040), (80, 1040), (120, 600), (200, 200)], P["cobalt_dk"], jit=0.7)
    badge = [(260, 250), (540, 250), (545, 470), (255, 470)]
    d.shape(badge, P["gold"], w=3.2)
    d.flowers(badge, 4, P["crimson"], P["cream"], r=10)
    d.shape([(150, 560), (650, 550), (655, 610), (145, 620)], P["gold_dk"], w=3.6)
    d.dash_fill([(140, 640), (660, 640), (700, 1000), (100, 1000)], spacing=36, dash=5, gap=26, w=1.4,
                color=P["cobalt_lt"], tilt=1.0)
    for x in (260, 460):
        d.shape([(x, 1030), (x + 120, 1025), (x + 140, 1080), (x - 10, 1088)], INK, w=3.4)
    out["torso"] = d
    c = Drawing(460, 260, scale=2, seed="min_collar")
    c.part("collar")
    c.shape([(50, 110), (230, 20), (410, 110), (370, 180), (230, 100), (90, 180)], P["cream"], w=3.6)
    out["collar"] = c
    for side, lit in (("front", True), ("back", False)):
        base = P["cobalt"] if lit else P["cobalt_dk"]
        u = Drawing(300, 420, scale=2, seed=f"min_uarm_{side}")
        u.part("upper")
        u.shape([(70, 20), (210, 20), (240, 380), (50, 390)], base, w=3.8)
        out[f"uarm_{side}"] = u
        f = Drawing(340, 420, scale=2, seed=f"min_farm_{side}")
        f.part("fore")
        f.shape([(60, 20), (220, 20), (300, 320), (220, 390), (40, 390), (20, 320)], base, w=3.8)
        f.shape([(40, 340), (270, 330), (275, 390), (40, 400)], P["cream"], w=3.0)
        out[f"farm_{side}"] = f
    return out


def min_hand(pose="relaxed", lit=True):
    d = Drawing(260, 300, scale=2, seed=f"min_hand_{pose}_{lit}")
    d.part("hand")
    A.hand(d, (130, 30), 90, 0.0, pose, PAL, lit=lit)
    return d


def img(d):
    return svg_to_image(d.svg())
