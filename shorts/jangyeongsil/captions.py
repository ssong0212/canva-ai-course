"""Captions: bold rounded yellow #ffe21a with a dark outline, bottom centre,
1-3 words at a time, 3-frame fade-in with a small pop.  Drawn after the finish."""
import functools
import json
import os

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf"   # 나눔스퀘어라운드 ExtraBold
YELLOW = (255, 226, 26)
OUTLINE = (23, 11, 8)
Y = 1585            # baseline centre; below faces and hands in every shot
HERE = os.path.dirname(os.path.abspath(__file__))


def groups():
    data = json.load(open(os.path.join(HERE, "timing.json")))
    out = []
    for line in data["lines"]:
        ws = line["words"]
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            end_punct = w["w"][-1] in ",.!?\""
            nxt = ws[i + 1]["w"] if i + 1 < len(ws) else ""
            short_tail = len(nxt) <= 3 and nxt[-1:] in ",." and len(cur) < 3
            if end_punct or len(cur) == 3 or (len(txt) + len(nxt) + 1 > 10 and not short_tail) or i == len(ws) - 1:
                out.append(dict(text=txt.strip('"').rstrip(",."), s=cur[0]["s"], e=w["e"], line_end=line["end"]))
                cur = []
    # each group stays up until the next one starts (or a short hold after its line)
    for a, b in zip(out, out[1:]):
        a["until"] = min(b["s"], a["line_end"] + 0.35) if b["s"] > a["line_end"] else b["s"]
    out[-1]["until"] = out[-1]["line_end"] + 0.6
    return out


GROUPS = groups()


@functools.lru_cache(None)
def _font(size):
    return ImageFont.truetype(FONT, size)


@functools.lru_cache(512)
def _render(text, size):
    f = _font(size)
    stroke = max(6, size // 9)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # soft drop shadow then outlined text
    d.text((10 - l + 4, 10 - t + 6), text, font=f, fill=OUTLINE + (150,), stroke_width=stroke, stroke_fill=OUTLINE + (150,))
    d.text((10 - l, 10 - t), text, font=f, fill=YELLOW, stroke_width=stroke, stroke_fill=OUTLINE)
    return im


def draw(img, t, fps=30):
    """img: PIL RGB/RGBA 1080x1920.  Returns RGBA with the caption on top."""
    img = img.convert("RGBA")
    for g in GROUPS:
        if g["s"] <= t < g["until"]:
            k = min(1.0, (t - g["s"]) * fps / 3.0)          # 3-frame fade-in
            size = 104 if len(g["text"]) <= 7 else 90
            im = _render(g["text"], size)
            sc = 0.86 + 0.14 * k + 0.05 * max(0, 1 - abs(k - 0.8) * 5)
            if abs(sc - 1) > 0.01:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            if k < 1:
                a = im.getchannel("A").point(lambda v: int(v * k))
                im.putalpha(a)
            x = (img.width - im.width) // 2
            y = Y - im.height // 2
            img.alpha_composite(im, (x, y))
    return img


if __name__ == "__main__":
    for g in GROUPS:
        print(f'{g["s"]:6.2f}-{g["until"]:6.2f}  {g["text"]}')
