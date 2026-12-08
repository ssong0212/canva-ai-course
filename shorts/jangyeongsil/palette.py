"""Fixed palette for 'Jang Yeong-sil' — five colours, each with one darker
(shadow) and one lighter (lit flesh/bone) step.  Nothing else is used,
except ink and the lilac of eye whites (fixed by the house style)."""

COBALT = "#2c46a0"
SKIN = "#e0623a"        # the one warm skin for everybody (orange-red)
CREAM = "#f0e0bc"
GOLD = "#d9a22a"
CRIMSON = "#a8222c"

PAL = {
    "cobalt": COBALT, "cobalt_dk": "#1d2f72", "cobalt_lt": "#5f78c4",
    "sky": "#b8c6e8",          # pale day sky (blue, lightened)
    "peri": "#7f86c6",         # blue-violet day shadow
    "skin": SKIN, "skin_dk": "#b9432a", "skin_lt": "#f28e66",
    "cream": CREAM, "cream_dk": "#d4bf93", "cream_lt": "#fbf3df",
    "gold": GOLD, "gold_dk": "#a5761a", "gold_lt": "#f0c75a",
    "crimson": CRIMSON, "crimson_dk": "#771520", "crimson_lt": "#cc3f45",
    "lilac": "#d9cbe8",
    "mouth": "#4d140a",
    "nail": "#8a2e1e",
    "night_lit": "#f08f7a",    # salmon light at night
    "night_sh": "#26397f",     # cobalt shadow at night
}

SWATCHES = [("코발트", COBALT), ("피부 주황빨강", SKIN), ("크림", CREAM), ("금색", GOLD), ("단청 빨강", CRIMSON)]
