"""Paper-doll rig + affine compositor.

A Part is a transparent image drawn at 2x with its own pivot.  Parts hang
off a parent at an attach point.  Each frame we pose the joints, multiply by
the camera matrix and draw every layer *once* straight onto the output with
a single affine transform (no intermediate full-size buffers)."""
import math

import numpy as np
from PIL import Image


def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def R(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def S(sx, sy=None):
    return np.array([[sx, 0, 0], [0, sy if sy is not None else sx, 0], [0, 0, 1]], float)


class Pyramid:
    """Image + pre-shrunk copies so heavy downscales stay clean."""

    def __init__(self, im):
        self.levels = [im]
        while min(self.levels[-1].size) > 64 and len(self.levels) < 5:
            a = self.levels[-1]
            self.levels.append(a.resize((max(1, a.width // 2), max(1, a.height // 2)), Image.LANCZOS))

    def pick(self, scale):
        k = 0
        while k + 1 < len(self.levels) and scale < 0.6:
            scale *= 2
            k += 1
        return self.levels[k], 2 ** k


def blit(canvas, pyr, M, opacity=1.0):
    """Draw image (in its own px) onto canvas through 3x3 matrix M."""
    sx = math.hypot(M[0, 0], M[1, 0])
    im, f = pyr.pick(sx)
    M = M @ S(f)
    w, h = im.size
    corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float).T
    C = M @ corners
    x0 = int(math.floor(C[0].min())) - 1
    y0 = int(math.floor(C[1].min())) - 1
    x1 = int(math.ceil(C[0].max())) + 1
    y1 = int(math.ceil(C[1].max())) + 1
    W, H = canvas.size
    cx0, cy0, cx1, cy1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    Mi = np.linalg.inv(M) @ T(cx0, cy0)
    data = (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2])
    out = im.transform((cx1 - cx0, cy1 - cy0), Image.AFFINE, data, resample=Image.BILINEAR)
    if opacity < 1.0:
        a = out.getchannel("A").point(lambda v: int(v * opacity))
        out.putalpha(a)
    canvas.alpha_composite(out, (cx0, cy0))


class Part:
    def __init__(self, name, image, pivot, parent=None, attach=(0, 0), z=0):
        self.name = name
        self.pyr = Pyramid(image) if image is not None else None
        self.pivot = pivot
        self.parent = parent
        self.attach = attach     # in parent's image px
        self.z = z


class Rig:
    """Holds parts; `draw(canvas, M_root, pose)` where pose maps part name
    -> angle (radians) and optional swaps {'head': 'head_shock'}."""

    def __init__(self):
        self.parts = {}
        self.variants = {}       # slot -> {variant: Part}

    def add(self, part, slot=None):
        self.parts[part.name] = part
        if slot:
            self.variants.setdefault(slot, {})[part.name] = part
        return part

    def draw(self, canvas, M_root, pose, swaps=None, hide=(), order_override=None):
        swaps = swaps or {}
        active = []
        for slot, opts in self.variants.items():
            pick = swaps.get(slot, next(iter(opts)))
            active.append(opts[pick])
        for p in self.parts.values():
            if not any(p.name in o for o in self.variants.values()):
                active.append(p)
        mats = {}

        def mat(p):
            if p.name in mats:
                return mats[p.name]
            ang = pose.get(p.name, pose.get(self._slot_of(p), 0.0))
            off = pose.get(p.name + ".off", (0, 0))
            if p.parent is None:
                M = M_root @ T(off[0], off[1]) @ R(ang) @ T(-p.pivot[0], -p.pivot[1])
            else:
                parent = self._resolve(p.parent, swaps)
                M = mat(parent) @ T(p.attach[0] + off[0], p.attach[1] + off[1]) @ R(ang) @ T(-p.pivot[0], -p.pivot[1])
            mats[p.name] = M
            return M

        order = sorted(active, key=lambda p: (order_override or {}).get(p.name, p.z))
        for p in order:
            if p.name in hide or p.pyr is None:
                continue
            blit(canvas, p.pyr, mat(p))

    def _slot_of(self, p):
        for slot, opts in self.variants.items():
            if p.name in opts:
                return slot
        return p.name

    def _resolve(self, name, swaps):
        if name in self.variants:
            return self.variants[name][swaps.get(name, next(iter(self.variants[name])))]
        return self.parts[name]
