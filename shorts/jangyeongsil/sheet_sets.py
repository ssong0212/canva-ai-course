"""Stage design sheet: every set as a 9:16 frame, finished, labelled."""
import sys
sys.path.insert(0, "/home/user/canva-ai-course/shorts")
from PIL import Image, ImageDraw, ImageFont
import sets, props
from inkcel.finish import Finisher

FONT = "/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf"
FONT_R = "/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf"
ITEMS = [("road", "① 행차 길 · 낮", "부러지는 가마"), ("yard", "② 동래 관아 마당 · 낮", "노비 시절"),
         ("workshop", "③ 공방 · 창문 빛줄기", "손재주, 보답"), ("court", "④ 궁궐 어전", "벼슬, 반대, 칭찬"),
         ("clock", "⑤ 자격루", "스스로 종을 치는 물시계"), ("trial", "⑥ 의금부 · 밤", "곤장 백 대"),
         ("gate", "⑦ 성문 · 밤", "기록에서 사라짐"), ("workshop_night", "⑧ 빈 공방 · 밤", "멈춘 시간")]


def frame(n):
    L = sets.layers("workshop" if n == "clock" else n)
    cv = Image.new("RGBA", (sets.LW, sets.LH), (0, 0, 0, 255))
    for k in ("sky", "back", "mid", "front"):
        if k in L:
            cv.alpha_composite(L[k])
    if n == "clock":
        j = props.img(props.jagyeongru(1))
        j = j.resize((int(j.width * 0.42), int(j.height * 0.42)), Image.LANCZOS)
        cv.alpha_composite(j, (330, 720))
    if n == "road":
        p = props.img(props.palanquin(1.0))
        p = p.resize((p.width // 2, p.height // 2), Image.LANCZOS)
        cv.alpha_composite(p, (300, 1150))
    return cv.crop((210, 290, 210 + 1080, 290 + 1920))


def main(out):
    fin = Finisher(1080, 1920)
    tw, th = 540, 960
    W, H = 4 * tw + 5 * 40, 2 * th + 3 * 40 + 260 + 2 * 110
    sheet = Image.new("RGB", (W, H), (244, 234, 214))
    dr = ImageDraw.Draw(sheet)
    dr.text((W / 2, 90), "장영실 — 무대 디자인 시트", font=ImageFont.truetype(FONT, 92), fill=(23, 11, 8), anchor="mm")
    dr.text((W / 2, 180), "깊이 층 4장(하늘·뒤·중간·앞) · 빛은 대각선 두 단계 · 밤은 연어색 빛과 코발트 그림자",
            font=ImageFont.truetype(FONT_R, 40), fill=(23, 11, 8), anchor="mm")
    for i, (n, title, use) in enumerate(ITEMS):
        im = Image.fromarray(fin(frame(n).convert("RGB"), i * 0.7)).resize((tw, th), Image.LANCZOS)
        x = 40 + (i % 4) * (tw + 40)
        y = 260 + (i // 4) * (th + 150)
        sheet.paste(im, (x, y))
        dr.rectangle((x, y, x + tw, y + th), outline=(23, 11, 8), width=4)
        dr.text((x + tw / 2, y + th + 40), title, font=ImageFont.truetype(FONT, 40), fill=(23, 11, 8), anchor="mm")
        dr.text((x + tw / 2, y + th + 88), use, font=ImageFont.truetype(FONT_R, 32), fill=(23, 11, 8), anchor="mm")
    sheet.save(out, quality=90)


if __name__ == "__main__":
    main(sys.argv[1])
