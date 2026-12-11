"""Shot-list preview sheet: one finished still per shot (with its caption),
shot number, time, shot type and what happens."""
import sys

sys.path.insert(0, "/home/user/canva-ai-course/shorts")
from PIL import Image, ImageDraw, ImageFont          # noqa: E402

import captions                                      # noqa: E402
import compose                                       # noqa: E402
from inkcel.finish import Finisher                   # noqa: E402
from shots import SHOTS                              # noqa: E402

FONT = "/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf"
FONT_R = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
INKC = (23, 11, 8)


def still(shot, u=0.62):
    t0, t1 = shot["t"]
    t = t0 + (t1 - t0) * u
    fin = Finisher(1080, 1920)
    im = Image.fromarray(fin(compose.frame(shot, t).convert("RGB"), t, int(t * 30)))
    return captions.draw(im, t).convert("RGB")


def main(out, cols=8):
    tw, th, gap, lab = 270, 480, 26, 110
    rows = (len(SHOTS) + cols - 1) // cols
    W = cols * tw + (cols + 1) * gap
    Hh = 230 + rows * (th + lab + gap) + gap
    sheet = Image.new("RGB", (W, Hh), (244, 234, 214))
    dr = ImageDraw.Draw(sheet)
    dr.text((W / 2, 70), "장영실 — 샷 리스트 미리보기 (40컷 · 73초)", font=ImageFont.truetype(FONT, 64), fill=INKC, anchor="mm")
    n2 = sum(1 for s in SHOTS if len(s["chars"]) >= 2)
    dr.text((W / 2, 150), f"평균 {73.0 / len(SHOTS):.2f}초마다 화면 전환 · 반응 인물 2명 이상 {n2}컷({n2 / len(SHOTS) * 100:.0f}%) · 전환은 4~6프레임 줌/블러",
            font=ImageFont.truetype(FONT_R, 34), fill=INKC, anchor="mm")
    f1, f2 = ImageFont.truetype(FONT, 24), ImageFont.truetype(FONT_R, 20)
    for i, s in enumerate(SHOTS):
        im = still(s).resize((tw, th), Image.LANCZOS)
        x = gap + (i % cols) * (tw + gap)
        y = 230 + (i // cols) * (th + lab + gap)
        sheet.paste(im, (x, y))
        dr.rectangle((x, y, x + tw, y + th), outline=INKC, width=3)
        dr.text((x, y + th + 10), f"#{s['id']:02d}  {s['t'][0]:.1f}–{s['t'][1]:.1f}s  {s['kind']}", font=f1, fill=INKC)
        desc = s["desc"]
        lines, cur = [], ""
        for word in desc.split(" "):
            if dr.textlength(cur + " " + word, font=f2) > tw and cur:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        lines.append(cur)
        for k, ln in enumerate(lines[:3]):
            dr.text((x, y + th + 42 + k * 24), ln, font=f2, fill=INKC)
        print(i + 1, end=" ", flush=True)
    sheet.save(out, quality=90)


if __name__ == "__main__":
    main(sys.argv[1])
