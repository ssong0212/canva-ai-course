"""Character design sheet: palette, line-up, expression heads, hands."""
import sys

sys.path.insert(0, "/home/user/canva-ai-course/shorts")
from PIL import Image, ImageDraw, ImageFont   # noqa: E402

import cast                                    # noqa: E402
import characters as C                         # noqa: E402
from inkcel.rig import T, S                    # noqa: E402
from inkcel.finish import Finisher             # noqa: E402
from palette import PAL, SWATCHES              # noqa: E402

FONT = "/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf"
FONT_R = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
W, H = 3200, 4000
BG = (244, 234, 214, 255)
INKC = (23, 11, 8)


def label(dr, xy, text, size=40, anchor="mm", font=FONT_R, fill=INKC):
    dr.text(xy, text, font=ImageFont.truetype(font, size), fill=fill, anchor=anchor)


def paste_scaled(cv, im, cx, cy, h):
    s = h / im.height
    im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def main(out):
    cv = Image.new("RGBA", (W, H), BG)
    dr = ImageDraw.Draw(cv)
    label(dr, (W / 2, 90), "장영실 — 등장인물 디자인 시트", 92, font=FONT)
    label(dr, (W / 2, 175), "잉크 셀 · 전부 코드로 그림 · 이야기 전용 오리지널 디자인", 40)
    # ---- palette
    x = 340
    label(dr, (160, 300), "고정 색", 46, font=FONT)
    for name, hexc in SWATCHES:
        key = {"코발트": "cobalt", "피부 주황빨강": "skin", "크림": "cream", "금색": "gold", "단청 빨강": "crimson"}[name]
        for k, suf in enumerate(("_dk", "", "_lt")):
            c = PAL[key + suf]
            rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
            dr.rounded_rectangle((x + k * 120, 250, x + k * 120 + 110, 360), 18, fill=rgb, outline=INKC, width=4)
        label(dr, (x + 175, 395), f"{name} {hexc}", 30)
        x += 420
    dr.rounded_rectangle((x, 250, x + 110, 360), 18, fill=(217, 203, 232), outline=INKC, width=4)
    label(dr, (x + 55, 395), "눈 흰자 라일락", 28)
    # ---- line-up
    label(dr, (160, 520), "실루엣", 46, font=FONT)
    lineup = [("jang", 700, 0.55, "neutral", "장영실 (주인공)", "마르고 길쭉 · 매부리코 · 망건과 상투"),
              ("king", 1650, 0.55, "joy", "세종 (역사 인물 캐리커처)", "거대함 · 큰 턱 · 검은 수염 · 익선관"),
              ("min", 2650, 0.6, "angry", "반대하는 대신", "작음 · 이중 턱 · 늘어진 흰 콧수염")]
    base = 2150
    for who, cx, sc, ex, nm, desc in lineup:
        r = cast.build(who)
        sp = cast.SPECS[who]
        hip_to_foot = {"jang": 1880 - 1100, "king": 1810 - 1100, "min": 1088 - 620}[who]
        pose = {"uarm_front": -0.15, "farm_front": -0.35, "uarm_back": 0.12, "farm_back": 0.05}
        if who == "min":
            pose = {"uarm_front": -1.6, "farm_front": -0.9, "uarm_back": 0.3, "farm_back": 0.2}
        hands = {"jang": ("relaxed", "relaxed"), "king": ("open", "relaxed"), "min": ("fist", "relaxed")}[who]
        r.draw(cv, T(cx, base - hip_to_foot * sc) @ S(sc), pose,
               swaps={"head": "head_" + ex, "hand_front": "hand_front_" + hands[0], "hand_back": "hand_back_" + hands[1]})
        label(dr, (cx, base + 60), nm, 46, font=FONT)
        label(dr, (cx, base + 115), desc, 32)
    # ---- expressions
    y = 2520
    rows = [("jang", ["neutral", "blink", "talk", "angry", "joy", "smug", "shock", "sad", "fear"], C.jang_head),
            ("king", ["neutral", "blink", "talk", "angry", "joy", "shock", "sad"], C.king_head),
            ("min", ["neutral", "blink", "angry", "smug", "shock", "fear"], C.min_head)]
    names = {"neutral": "무표정", "blink": "깜빡임", "talk": "말하기", "angry": "분노", "joy": "기쁨",
             "smug": "으쓱", "shock": "충격", "sad": "슬픔", "fear": "두려움"}
    label(dr, (160, y - 90), "표정", 46, font=FONT)
    for who, exs, fn in rows:
        step = (W - 300) / len(exs)
        for i, e in enumerate(exs):
            im = C.img(fn(e))
            cx = 230 + step * (i + 0.5)
            paste_scaled(cv, im, cx, y + 120, 260)
            label(dr, (cx, y + 275), names[e], 30)
        y += 360
    # ---- hands
    label(dr, (160, y + 10), "손", 46, font=FONT)
    for i, (hp, lit) in enumerate([("relaxed", True), ("open", True), ("fist", True), ("point", True),
                                   ("grip", True), ("relaxed", False), ("open", False)]):
        im = C.img(C.jang_hand(hp, lit))
        cx = 420 + i * 380
        paste_scaled(cv, im, cx, y + 120, 230)
        label(dr, (cx, y + 255), ({"relaxed": "편히", "open": "펼침", "fist": "주먹", "point": "가리킴",
                                    "grip": "쥠"}[hp]) + (" · 밝게" if lit else " · 그늘"), 28)
    rgb = cv.convert("RGB")
    fin = Finisher(W, H)
    rgb = Image.fromarray(fin(rgb, 0.0))
    rgb.save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
