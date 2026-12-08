"""Assemble the paper-doll rigs.  Every part keeps its own transparent layer
and pivot; heads are swappable per expression; hands per pose."""
import functools

import characters as C
from inkcel.rig import Rig, Part

HAND_POSES = ["relaxed", "open", "fist", "point", "grip"]

SPECS = {
    "jang": dict(head=C.jang_head, body=C.jang_body, hand=C.jang_hand,
                 hip=(450, 1100), neck=(450, 88), head_pivot=(470, 1000), collar_pivot=(250, 110),
                 sh_front=(585, 135), sh_back=(318, 135), u_piv=(160, 50), elbow=(160, 555),
                 f_piv=(170, 40), wrist=(185, 540), h_piv=(160, 40)),
    "king": dict(head=C.king_head, body=C.king_body, hand=C.king_hand,
                 hip=(750, 1100), neck=(750, 75), head_pivot=(600, 1060), collar_pivot=(350, 140),
                 sh_front=(1120, 250), sh_back=(380, 250), u_piv=(220, 60), elbow=(225, 580),
                 f_piv=(220, 40), wrist=(240, 560), h_piv=(210, 50)),
    "min": dict(head=C.min_head, body=C.min_body, hand=C.min_hand,
                hip=(400, 620), neck=(400, 55), head_pivot=(480, 960), collar_pivot=(230, 100),
                sh_front=(545, 150), sh_back=(255, 150), u_piv=(140, 40), elbow=(145, 375),
                f_piv=(150, 30), wrist=(160, 370), h_piv=(130, 30)),
}


@functools.lru_cache(None)
def build(who, outfit="work", exprs=tuple(C.EXPRS), hat="band"):
    sp = SPECS[who]
    r = Rig()
    body = sp["body"](outfit) if who == "jang" else sp["body"]()
    torso = r.add(Part("torso", C.img(body["torso"]), sp["hip"], z=0))
    for e in exprs:
        h = sp["head"](e, hat=hat) if who == "jang" else sp["head"](e)
        r.add(Part(f"head_{e}", C.img(h), sp["head_pivot"], parent="torso", attach=sp["neck"], z=1), slot="head")
    r.add(Part("collar", C.img(body["collar"]), sp["collar_pivot"], parent="torso", attach=sp["neck"],
               z=0.5 if who == "king" else 2))
    for side, z0, sh in (("back", -10, sp["sh_back"]), ("front", 10, sp["sh_front"])):
        lit = side == "front"
        r.add(Part(f"uarm_{side}", C.img(body[f"uarm_{side}"]), sp["u_piv"], parent="torso", attach=sh, z=z0))
        r.add(Part(f"farm_{side}", C.img(body[f"farm_{side}"]), sp["f_piv"], parent=f"uarm_{side}",
                   attach=sp["elbow"], z=z0 + 1))
        for hp in HAND_POSES:
            r.add(Part(f"hand_{side}_{hp}", C.img(sp["hand"](hp, lit)), sp["h_piv"], parent=f"farm_{side}",
                       attach=sp["wrist"], z=z0 + 2), slot=f"hand_{side}")
    return r
