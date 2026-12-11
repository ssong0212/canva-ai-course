"""Shot list for 'Jang Yeong-sil'.  Cut by clause against timing.json; times are
absolute seconds on the narration track.  Each shot: set, camera keys
(u in 0..1, target, zoom[, roll]), characters with expression / pose tracks,
props, and a one-line Korean description for the preview sheet."""


def J(x, y, sc, **k):
    return dict(who="jang", x=x, y=y, sc=sc, **k)


def K(x, y, sc, **k):
    return dict(dict(who="king", x=x, y=y, sc=sc, phase=1.3), **k)


def M(x, y, sc, **k):
    return dict(dict(who="min", x=x, y=y, sc=sc, phase=2.1), **k)


def P(name, x, y, sc, **k):
    return dict(name=name, x=x, y=y, sc=sc, **k)


F = 2050   # floor line for foreground feet

SHOTS = [
    # ---------------------------------------------------------- 01 cold open: the palanquin
    dict(id=1, t=(0.0, 2.35), set="road", kind="와이드", desc="행차 길, 임금의 가마가 다가온다",
         cam=[(0, (750, 1450), 1.15), (1, (750, 1520), 1.55)],
         props=[P("palanquin", 750, 1720, 0.5, arg=0.0, bob=5)], chars=[], fx=["birds", "dust"]),
    dict(id=2, t=(2.35, 3.9), set="road", kind="인서트", desc="가마 채가 '뚝' 부러진다",
         cam=[(0, (750, 1640), 2.8, 0.02), (1, (760, 1660), 3.2, -0.03)], shake=(2.95, 26),
         props=[P("palanquin", 750, 1720, 0.5, arg=[(0, 0.0), (2.95, 1.0)])], chars=[], fx=["splinters@2.95"]),
    dict(id=3, t=(3.9, 5.25), set="road", kind="클로즈업", desc="세종, 얼굴이 굳는다",
         cam=[(0, ("head", 0, (0, 40)), 2.6, 0.04), (1, ("head", 0, (0, 20)), 3.1, -0.02)], shake=(3.9, 14),
         chars=[K(820, F, 0.3, ex=[(3.9, "shock"), (4.6, "angry")], pose=[(3.9, "open"), (4.45, "fist")], jump=3.92)]),
    # ---------------------------------------------------------- 02 who made it
    dict(id=4, t=(5.25, 7.55), set="workshop", kind="미디엄", desc="만든 사람은 조선 최고의 천재",
         cam=[(0, ("chest", 0, (120, -80)), 1.45), (1, ("chest", 0, (60, -120)), 1.7)],
         chars=[J(560, F, 0.3, ex=[(5.25, "neutral"), (6.2, "smug")], pose=[(5.25, "hold"), (6.3, "raise")])],
         props=[P("tools", 1050, 1690, 0.35), P("jagyeongru", 1180, 1760, 0.3)], fx=["motes"]),
    dict(id=5, t=(7.55, 9.3), set="workshop", kind="클로즈업", desc="장영실. 이름이 떨어진다",
         cam=[(0, ("head", 0), 2.2), (1, ("head", 0, (0, -20)), 2.9)],
         chars=[J(620, F, 0.3, ex=[(7.55, "neutral"), (8.1, "joy")], pose=[(7.55, "chin")], nod=0)], fx=["motes"]),
    # ---------------------------------------------------------- 03-04 a slave
    dict(id=6, t=(9.3, 11.0), set="yard", kind="와이드", desc="그는 원래 노비였다 — 넓은 마당에 홀로",
         cam=[(0, (750, 1400), 0.98), (1, (750, 1450), 1.1)],
         chars=[J(560, 2000, 0.22, ex=[(9.3, "sad")], pose=[(9.3, "sweep")], sweep=1)],
         props=[P("broom", 690, 2010, 0.22, rot=-0.35, swing=(9.3, 0.0))], fx=["birds", "dust"]),
    dict(id=7, t=(11.0, 12.6), set="yard", kind="투샷", desc="쓸고 있는 장영실, 대신이 내려다본다",
         cam=[(0, (700, 1650), 1.35), (1, (740, 1630), 1.5)],
         chars=[J(480, F, 0.27, ex=[(11.0, "neutral"), (11.9, "sad")], pose=[(11.0, "sweep")], sweep=1),
                M(1020, F, 0.3, flip=True, ex=[(11.0, "smug")], pose=[(11.0, "idle"), (11.7, "point")])],
         props=[P("broom", 640, 2060, 0.27, rot=-0.35)], fx=["dust"]),
    dict(id=8, t=(12.6, 14.3), set="yard", kind="클로즈업", desc="어머니는 기생 — 고개가 떨어진다",
         cam=[(0, ("head", 0, (20, 0)), 2.5), (1, ("head", 0, (0, 40)), 2.9, 0.02)],
         chars=[J(620, F, 0.3, ex=[(12.6, "sad")], pose=[(12.6, "idle"), (13.1, "slump")])]),
    # ---------------------------------------------------------- 05 the hands
    dict(id=9, t=(14.3, 15.65), set="workshop", kind="인서트", desc="그런데 손재주가 — 손과 연장",
         cam=[(0, (930, 1560), 2.4), (1, (910, 1540), 2.8)],
         chars=[J(820, F, 0.3, ex=[(14.3, "neutral")], pose=[(14.3, "hold")], shake=1)],
         props=[P("tools", 930, 1640, 0.42, swing=(14.9, 0.12), front=True)], fx=["motes", "sparks@14.9"]),
    dict(id=10, t=(15.65, 17.15), set="workshop", kind="미디엄", desc="너무 뛰어났다 — 번쩍 들어 올린 톱니",
         cam=[(0, ("chest", 0, (0, -150)), 1.5, -0.03), (1, ("chest", 0, (0, -220)), 1.8, 0.02)],
         chars=[J(600, F, 0.3, ex=[(15.65, "shock"), (16.1, "joy")], pose=[(15.65, "hold"), (16.0, "fist_up")], jump=16.0)],
         fx=["motes", "sparkle@16.0"]),
    # ---------------------------------------------------------- 06 freed and promoted
    dict(id=11, t=(17.15, 18.6), set="court", kind="와이드", desc="세종이 그를 노비에서 풀어 주고",
         cam=[(0, (750, 1500), 1.0), (1, (800, 1560), 1.2)],
         chars=[K(1050, F, 0.3, flip=True, ex=[(17.15, "joy")], pose=[(17.15, "idle"), (17.6, "open")]),
                J(450, F, 0.26, ex=[(17.15, "fear"), (17.9, "shock")], pose=[(17.15, "bow")])]),
    dict(id=12, t=(18.6, 20.1), set="court", kind="투샷", desc="벼슬을 준다 — 관복을 받는 장영실",
         cam=[(0, (720, 1550), 1.45), (1, (700, 1500), 1.7)],
         chars=[J(500, F, 0.3, outfit="official", ex=[(18.6, "shock"), (19.2, "joy")], pose=[(18.6, "present")], jump=18.65),
                K(1050, F, 0.3, flip=True, ex=[(18.6, "joy")], pose=[(18.6, "present")])],
         props=[P("robe_gift", 760, 1560, 0.4, bob=6, front=True)], fx=["sparkle@18.7"]),
    # ---------------------------------------------------------- 07 the ministers revolt
    dict(id=13, t=(20.1, 21.8), set="court", kind="와이드", desc="신하들이 들고일어난다",
         cam=[(0, (750, 1600), 1.2, -0.04), (1, (720, 1620), 1.35, 0.03)], shake=(20.3, 8),
         chars=[M(950, F, 0.33, flip=True, ex=[(20.1, "angry")], pose=[(20.1, "fist_up")], shake=1),
                M(650, F - 30, 0.28, ex=[(20.1, "angry")], pose=[(20.1, "fist")], phase=0.4),
                K(1260, F, 0.28, flip=True, ex=[(20.1, "neutral"), (20.9, "angry")], pose=[(20.1, "idle")])]),
    dict(id=14, t=(21.8, 23.9), set="court", kind="클로즈업", desc="\"기생의 아들을 어찌!\" — 턱이 떨어진다",
         cam=[(0, ("head", 0, (-20, 30)), 2.4, 0.05), (1, ("head", 0, (-10, 20)), 3.2, -0.04)], shake=(22.1, 10),
         chars=[M(800, F, 0.33, flip=True, ex=[(21.8, "angry")], talk=[(22.0, 23.7)], pose=[(21.8, "point")], shake=1)]),
    # ---------------------------------------------------------- 08 the king pushes it through
    dict(id=15, t=(23.9, 25.5), set="court", kind="로우앵글", desc="세종은 밀어붙인다 — 대신이 움츠린다",
         cam=[(0, ("chest", 0, (-150, -150)), 1.35, -0.05), (1, ("chest", 0, (-120, -260)), 1.6, -0.02)],
         chars=[K(1000, F, 0.36, flip=True, ex=[(23.9, "angry")], pose=[(23.9, "point")]),
                M(430, F, 0.3, ex=[(23.9, "shock"), (24.4, "fear")], pose=[(23.9, "cower")], jump=24.0)]),
    # ---------------------------------------------------------- 09 he repays
    dict(id=16, t=(25.5, 27.2), set="workshop", kind="미디엄", desc="장영실은 보답한다 — 소매를 걷고",
         cam=[(0, ("chest", 0, (80, -60)), 1.5), (1, ("chest", 0, (40, -120)), 1.75)],
         chars=[J(600, F, 0.3, outfit="official", ex=[(25.5, "neutral"), (26.0, "smug")], pose=[(25.5, "bow"), (26.1, "hold")])],
         props=[P("tools", 900, 1680, 0.35, swing=(26.4, 0.1), front=True)], fx=["motes", "sparks@26.4"]),
    # ---------------------------------------------------------- 10 jagyeongru
    dict(id=17, t=(27.2, 29.0), set="workshop", kind="틸트 업", desc="사람 손 없이 스스로 종을 치는 물시계",
         cam=[(0, (720, 1700), 1.25), (1, (720, 1250), 1.25)],
         props=[P("jagyeongru", 720, 1800, 0.55, arg=[(27.2, 0), (28.4, 1)])], chars=[], fx=["motes", "drips"]),
    dict(id=18, t=(29.0, 31.0), set="workshop", kind="투샷", desc="자격루 — 인형이 북을 치고, 장영실이 감탄",
         cam=[(0, (820, 1500), 1.55), (1, (860, 1460), 1.8)],
         props=[P("jagyeongru", 640, 1850, 0.5, arg=[(29.0, 1), (29.6, 2), (30.3, 3)])],
         chars=[J(1150, F, 0.27, flip=True, outfit="official", ex=[(29.0, "shock"), (29.8, "joy")], pose=[(29.0, "open")], jump=29.62)],
         fx=["motes", "drips", "ring@29.6"]),
    # ---------------------------------------------------------- 11 the king's words
    dict(id=19, t=(31.0, 32.6), set="court", kind="투샷", desc="세종이 말한다",
         cam=[(0, (800, 1550), 1.4), (1, (780, 1530), 1.55)],
         chars=[K(1050, F, 0.32, flip=True, ex=[(31.0, "neutral")], talk=[(31.1, 32.4)], pose=[(31.0, "idle"), (31.5, "open")]),
                J(470, F, 0.28, outfit="official", ex=[(31.0, "neutral"), (31.9, "shock")], pose=[(31.0, "bow")])]),
    dict(id=20, t=(32.6, 35.0), set="court", kind="클로즈업", desc="\"이 사람이 아니었다면, 만들지 못했다\"",
         cam=[(0, ("head", 0, (0, 30)), 2.5), (1, ("head", 0, (0, 0)), 2.9)],
         chars=[K(820, F, 0.32, flip=True, ex=[(32.6, "joy")], talk=[(32.8, 34.9)], pose=[(32.6, "open")]),
                J(300, F, 0.28, outfit="official", ex=[(32.6, "sad"), (33.8, "joy")], pose=[(32.6, "bow")])]),
    # ---------------------------------------------------------- 12 favourite subject
    dict(id=21, t=(35.0, 36.6), set="court", kind="클로즈업", desc="노비가 — 눈물 그렁한 미소",
         cam=[(0, ("head", 0), 2.3, 0.03), (1, ("head", 0, (0, -20)), 2.7)],
         chars=[J(600, F, 0.3, outfit="official", ex=[(35.0, "sad"), (35.6, "joy")], pose=[(35.0, "bow"), (35.5, "idle")])]),
    dict(id=22, t=(36.6, 38.5), set="court", kind="풀백", desc="왕이 가장 아끼는 신하가 된다",
         cam=[(0, (760, 1550), 1.5), (1, (750, 1420), 1.02)],
         chars=[K(950, F, 0.3, flip=True, ex=[(36.6, "joy")], pose=[(36.6, "open")]),
                J(560, F, 0.28, outfit="official", ex=[(36.6, "joy")], pose=[(36.6, "present")], nod=1)],
         fx=["sparkle@36.7"]),
    # ---------------------------------------------------------- 13 1442, again
    dict(id=23, t=(38.5, 40.45), set="road", kind="와이드", desc="그리고 1442년 — 부러진 가마",
         cam=[(0, (750, 1600), 1.9, 0.06), (1, (750, 1620), 1.6, 0.03)], shake=(38.95, 22),
         props=[P("palanquin", 750, 1720, 0.5, arg=1.0)], chars=[], fx=["dust", "splinters@38.95"]),
    dict(id=24, t=(40.45, 42.6), set="road", kind="투샷", desc="세종은 노하고, 장영실은 얼어붙는다",
         cam=[(0, (760, 1580), 1.45), (1, (740, 1560), 1.7, -0.03)],
         chars=[K(1080, F, 0.32, flip=True, ex=[(40.45, "angry")], pose=[(40.45, "point")]),
                J(440, F, 0.28, outfit="official", ex=[(40.45, "shock"), (41.2, "fear")], pose=[(40.45, "cower")], jump=40.5)]),
    # ---------------------------------------------------------- 14 the trial
    dict(id=25, t=(42.6, 44.0), set="trial", kind="와이드", desc="의금부가 외친다 — 밤의 마당",
         cam=[(0, (750, 1500), 1.0), (1, (760, 1560), 1.2)],
         chars=[M(1000, F, 0.32, flip=True, ex=[(42.6, "angry")], pose=[(42.6, "point")]),
                J(450, F, 0.27, ex=[(42.6, "fear")], pose=[(42.6, "slump")])],
         props=[P("paddle", 1230, F - 20, 0.33, rot=0.3, front=True)], fx=["torch", "moths"]),
    dict(id=26, t=(44.0, 45.7), set="trial", kind="클로즈업", desc="\"곤장 백 대!\"",
         cam=[(0, ("head", 0, (40, 60)), 2.2, -0.05), (1, ("head", 0, (20, 30)), 2.8, 0.04)], shake=(44.3, 12),
         chars=[M(820, F, 0.34, flip=True, ex=[(44.0, "angry")], talk=[(44.2, 45.5)], pose=[(44.0, "fist_up")])],
         props=[P("paddle", 640, 1560, 0.34, rot=-0.6, swing=(44.4, 0.4), front=True)], fx=["torch"]),
    # ---------------------------------------------------------- 15 eighty blows, dismissed
    dict(id=27, t=(45.7, 47.7), set="trial", kind="클로즈업", desc="세종은 스무 대를 깎아 준다",
         cam=[(0, ("head", 0, (0, 20)), 2.4), (1, ("head", 0, (0, 40)), 2.7, 0.02)],
         chars=[K(760, F, 0.32, ex=[(45.7, "sad")], pose=[(45.7, "idle"), (46.3, "chin")])], fx=["torch"]),
    dict(id=28, t=(47.7, 49.6), set="trial", kind="인서트", desc="곤장 팔십 대 — 내려치는 곤장",
         cam=[(0, (760, 1700), 1.6, 0.04), (1, (760, 1720), 1.9, -0.04)], shake=(48.25, 18),
         chars=[J(560, F, 0.3, ex=[(47.7, "fear"), (48.25, "shock")], pose=[(47.7, "cower")], jump=48.25),
                M(1100, F, 0.3, flip=True, ex=[(47.7, "angry")], pose=[(47.7, "raise")])],
         props=[P("paddle", 900, 1500, 0.33, rot=-1.0, swing=(48.2, 1.1), front=True)], fx=["torch", "impact@48.25"]),
    dict(id=29, t=(49.6, 51.8), set="trial", kind="와이드", desc="그리고 파직 — 홀로 남은 장영실",
         cam=[(0, (720, 1600), 1.35), (1, (720, 1480), 1.08)],
         chars=[J(700, F, 0.3, ex=[(49.6, "sad")], pose=[(49.6, "slump")])], fx=["torch", "moths"]),
    # ---------------------------------------------------------- 16 gone from the record
    dict(id=30, t=(51.8, 53.6), set="gate", kind="와이드", desc="그날 이후 — 성문 너머로 걸어간다",
         cam=[(0, (750, 1600), 1.2), (1, (750, 1520), 1.35)],
         chars=[J(820, F, 0.26, flip=True, ex=[(51.8, "sad")], pose=[(51.8, "slump")], move=(51.8, 53.6, -60, -250))],
         fx=["birds_night", "mist"]),
    dict(id=31, t=(53.6, 55.55), set="gate", kind="인서트", desc="실록에서 이름이 지워진다",
         cam=[(0, (750, 1420), 1.6), (1, (750, 1440), 1.9)],
         props=[P("annals", 750, 1800, 0.62, arg=[(53.6, 0.0), (54.1, 0.3), (54.6, 0.6), (55.0, 0.9), (55.3, 1.0)], front=True)],
         chars=[], fx=["mist"]),
    # ---------------------------------------------------------- 17 nobody knows
    dict(id=32, t=(55.55, 57.6), set="gate", kind="와이드", desc="언제 죽었는지 — 텅 빈 성문",
         cam=[(0, (750, 1300), 1.05), (1, (700, 1250), 1.15)], chars=[], fx=["birds_night", "mist"]),
    dict(id=33, t=(57.6, 60.0), set="gate", kind="패닝", desc="어디 묻혔는지, 아무도 모른다 — 달",
         cam=[(0, (700, 1400), 1.3), (1, (650, 900), 1.6)], chars=[], fx=["mist"]),
    # ---------------------------------------------------------- 18-19 two rumours
    dict(id=34, t=(60.0, 61.6), set="road", kind="미디엄", desc="누군가 일부러 가마를? — 대신의 그림자",
         cam=[(0, (900, 1600), 1.5, 0.05), (1, (880, 1580), 1.7, 0.03)],
         props=[P("palanquin", 650, 1760, 0.55, arg=1.0)],
         chars=[M(1100, F, 0.3, flip=True, ex=[(60.0, "smug")], pose=[(60.0, "chin")])], fx=["dark"]),
    dict(id=35, t=(61.6, 63.2), set="road", kind="클로즈업", desc="망가뜨렸다는 말도 있고 — 음흉한 미소",
         cam=[(0, ("head", 0, (0, 20)), 2.6, 0.04), (1, ("head", 0, (-10, 0)), 3.1)],
         chars=[M(900, F, 0.32, flip=True, ex=[(61.6, "neutral"), (62.1, "smug")], pose=[(61.6, "chin")])], fx=["dark"]),
    dict(id=36, t=(63.2, 64.8), set="gate", kind="미디엄", desc="세종이 그를 지키려고?",
         cam=[(0, ("chest", 0, (0, -120)), 1.6), (1, ("chest", 0, (0, -180)), 1.8)],
         chars=[K(820, F, 0.32, ex=[(63.2, "sad"), (64.0, "neutral")], pose=[(63.2, "idle"), (63.8, "point")])], fx=["mist"]),
    dict(id=37, t=(64.8, 66.4), set="gate", kind="투샷", desc="숨겼다는 말도 있다 — 성문 밖으로",
         cam=[(0, (760, 1600), 1.4), (1, (780, 1560), 1.55)],
         chars=[K(1120, F, 0.3, flip=True, ex=[(64.8, "sad")], pose=[(64.8, "point")]),
                J(560, F, 0.27, flip=True, ex=[(64.8, "sad"), (65.6, "joy")], pose=[(64.8, "idle")], move=(65.3, 66.4, -180, -60))],
         fx=["mist", "birds_night"]),
    # ---------------------------------------------------------- 20-21 his time stopped
    dict(id=38, t=(66.4, 68.5), set="workshop_night", kind="와이드", desc="조선의 시간을 만든 남자 — 빈 공방",
         cam=[(0, (750, 1500), 1.05), (1, (760, 1420), 1.25)],
         props=[P("jagyeongru", 720, 1800, 0.5, arg=0)], chars=[], fx=["drips", "motes_night"]),
    dict(id=39, t=(68.5, 70.3), set="workshop_night", kind="클로즈업", desc="정작 그의 시간은 — 마지막 물방울",
         cam=[(0, (700, 1350), 2.2), (1, (700, 1330), 2.5)],
         props=[P("jagyeongru", 720, 1800, 0.5, arg=0)], chars=[], fx=["drips", "motes_night"]),
    dict(id=40, t=(70.3, 73.0), set="workshop_night", kind="정지", desc="거기서 멈췄다 — 모든 것이 멈춘다",
         cam=[(0, (720, 1450), 1.4), (1, (720, 1460), 1.32)],
         props=[P("jagyeongru", 720, 1800, 0.5, arg=0)], chars=[], fx=["freeze", "fade_out"]),
]
