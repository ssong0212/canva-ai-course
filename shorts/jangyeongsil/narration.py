"""Narration lines: (id, delivery direction, spoken text, caption text).
Numbers are spelled out so the TTS reads them correctly; captions keep digits."""
LINES = [
    ("01", "[tense, low voice]", "천사백사십이 년 봄. 임금의 가마가, 뚝. 부러진다.", "1442년 봄. 임금의 가마가, 뚝. 부러진다."),
    ("02", "[heavy, dramatic]", "만든 사람은 조선 최고의 천재. 장영실.", None),
    ("03", "[calm storytelling]", "그는 원래 노비였다.", None),
    ("04", "[calm, a little sad]", "동래 관아의 노비. 어머니는 기생.", None),
    ("05", "[warm, rising]", "그런데 손재주가, 너무 뛰어났다.", None),
    ("06", "[excited]", "세종은 그를 노비에서 풀어 주고, 벼슬을 준다.", None),
    ("07", "[excited]", "신하들이 들고일어난다. [angry old man shouting] 기생의 아들을 어찌!", "신하들이 들고일어난다. \"기생의 아들을 어찌!\""),
    ("08", "[confident]", "세종은 밀어붙인다.", None),
    ("09", "[bright]", "장영실은 보답한다.", None),
    ("10", "[amazed]", "사람 손 없이 스스로 종을 치는 물시계, 자격루.", None),
    ("11", "[warm, slow]", "세종이 말한다. [gentle king] 이 사람이 아니었다면, 만들지 못했다.", "세종이 말한다. \"이 사람이 아니었다면, 만들지 못했다.\""),
    ("12", "[triumphant]", "노비가, 왕이 가장 아끼는 신하가 된다.", None),
    ("13", "[sudden, cold, low]", "그리고 천사백사십이 년. 가마가 부러진다.", "그리고 1442년. 가마가 부러진다."),
    ("14", "[forceful]", "의금부가 외친다. [shouting] 곤장 백 대!", "의금부가 외친다. \"곤장 백 대!\""),
    ("15", "[sad, slow]", "세종은 스무 대를 깎아 준다. 곤장 팔십 대. 그리고 파직.", None),
    ("16", "[whispering, mysterious]", "그날 이후, 장영실은 기록에서 사라진다.", None),
    ("17", "[whispering]", "언제 죽었는지, 어디 묻혔는지, 아무도 모른다.", None),
    ("18", "[mysterious]", "누군가 일부러 가마를 망가뜨렸다는 말도 있고,", None),
    ("19", "[mysterious]", "세종이 그를 지키려고 숨겼다는 말도 있다.", None),
    ("20", "[soft, wistful]", "조선의 시간을 만든 남자.", None),
    ("21", "[soft, wistful]", "정작 그의 시간은, [pause] 거기서 멈췄다.", "정작 그의 시간은, 거기서 멈췄다."),
]


def tts_text(line):
    return f"{line[1]} {line[2]}"


if __name__ == "__main__":
    tot = 0
    for l in LINES:
        b = len(tts_text(l).encode("utf8"))
        tot += b
        print(l[0], b)
    print("total bytes", tot)
