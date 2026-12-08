"""inkcel.ink — hand-inked cel toolkit.

Every line in a picture is a *filled polygon* made by `Drawing.ink()`:
Catmull-Rom smoothing, pressure swell, tapered points, slight wobble.
No SVG stroke is ever used.

Coordinates are pixels of the drawing canvas.  Characters are drawn at 2x,
so a "4px at 1080" line is w=8 here; pass `scale` to Drawing to keep the
nominal widths in 1080-space.
"""
import math
import random
import zlib

import numpy as np

INK = "#170b08"        # warm sepia black
INK_RED = "#4d140a"    # the thinnest lines bleed this dark red


def _crc(name):
    return zlib.crc32(str(name).encode("utf8")) & 0xFFFFFFFF


# ---------------------------------------------------------------- geometry
def catmull(pts, samples=10, closed=False):
    P = np.asarray(pts, dtype=float)
    if len(P) < 2:
        return P
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(samples):
            t = s / samples
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t +
                              (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-2])
    return np.array(out)


def resample(P, step=2.0):
    P = np.asarray(P, float)
    if len(P) < 2:
        return P
    d = np.sqrt(((P[1:] - P[:-1]) ** 2).sum(1))
    L = np.concatenate([[0], np.cumsum(d)])
    if L[-1] < 1e-6:
        return P[:1]
    n = max(2, int(L[-1] / step) + 1)
    s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], 1)


def normals(P):
    T = np.gradient(P, axis=0)
    ln = np.sqrt((T ** 2).sum(1))[:, None] + 1e-9
    T = T / ln
    return np.stack([-T[:, 1], T[:, 0]], 1)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def hexmix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def fmt(P):
    return " ".join("%.1f,%.1f" % (p[0], p[1]) for p in P)


# ---------------------------------------------------------------- drawing
class Drawing:
    """Collects SVG elements.  Call `part(name)` before each body part: it
    re-seeds the random generator so the part is redrawn identically on every
    frame and only what you change moves."""

    def __init__(self, w, h, scale=2.0, seed="x"):
        self.w, self.h, self.scale = w, h, scale
        self.els = []
        self.base_seed = seed
        self.rng = random.Random(_crc(seed))

    # -- seeding
    def part(self, name):
        self.rng = random.Random(_crc(f"{self.base_seed}/{name}"))
        return self

    def r(self, a=0.0, b=1.0):
        return self.rng.uniform(a, b)

    def _noise(self, n_freq=3, amp=1.0):
        ph = [self.r(0, 6.283) for _ in range(n_freq)]
        fr = [self.r(0.6, 1.4) * (k + 1) * 1.7 for k in range(n_freq)]
        am = [amp / (k + 1) for k in range(n_freq)]

        def f(t):
            t = np.asarray(t)
            return sum(am[k] * np.sin(fr[k] * t * 6.283 + ph[k]) for k in range(n_freq)) / 1.6
        return f

    # -- raw
    def raw(self, s):
        self.els.append(s)

    def poly(self, P, fill, opacity=None):
        op = f' fill-opacity="{opacity:.3f}"' if opacity is not None else ""
        self.els.append(f'<path d="M{fmt(P)}Z" fill="{fill}"{op}/>')

    # -- the one ink function
    def ink(self, pts, w=4.0, taper=(0.18, 0.22), wob=0.5, color=None,
            closed=False, press=0.35, samples=8, minw=0.12):
        """Points -> variable-width filled polygon.  `w` is nominal width at
        1080 scale.  Pressure swells the middle, the ends taper to a point."""
        if len(pts) < 2:
            return
        s = self.scale
        P = catmull(pts, samples, closed)
        P = resample(P, 1.6 * s)
        if len(P) < 3:
            return
        n = len(P)
        t = np.linspace(0, 1, n)
        N = normals(P)
        # wobble: low-frequency sideways drift
        wf = self._noise(3, wob * s)
        P = P + N * wf(t * (n / 120.0 + 1))[:, None]
        # pressure: swell + slow variation
        pf = self._noise(2, press)
        prof = (0.72 + 0.42 * np.sin(np.pi * t) ** 0.8) * (1 + pf(t))
        if not closed:
            a, b = taper
            ta = np.clip(t / max(a, 1e-3), 0, 1) ** 0.65
            tb = np.clip((1 - t) / max(b, 1e-3), 0, 1) ** 0.65
            prof = prof * np.minimum(ta, tb)
        hw = np.maximum(prof * w * s * 0.5, minw * s * 0.5)
        L = P + N * hw[:, None]
        R = P - N * hw[:, None]
        poly = np.vstack([L, R[::-1]])
        col = color or (INK if w >= 2.6 else INK_RED)
        self.els.append(f'<path d="M{fmt(poly)}Z" fill="{col}"/>')

    # -- hand-cut flat fill
    def fill(self, pts, color, jit=0.9, closed_smooth=True, samples=6):
        P = catmull(pts, samples, closed=True) if closed_smooth else np.asarray(pts, float)
        P = resample(np.vstack([P, P[:1]]), 3 * self.scale)
        n = len(P)
        f = self._noise(4, jit * self.scale)
        N = normals(P)
        t = np.linspace(0, 1, n)
        P = P + N * f(t * (n / 60.0 + 1))[:, None]
        self.els.append(f'<path d="M{fmt(P)}Z" fill="{color}"/>')
        return P

    sharp = False   # subclasses for architecture set this True

    def shape(self, pts, color, w=4.0, gaps=1, wob=0.6, line=True, jit=0.9, sharp=None):
        """Fill plus an inked outline broken into overlapping strokes."""
        sh = self.sharp if sharp is None else sharp
        self.fill(pts, color, jit=jit, closed_smooth=not sh)
        if line:
            self.outline(pts, w=w, gaps=gaps, wob=wob, sharp=sh)

    def outline(self, pts, w=4.0, gaps=1, wob=0.6, color=None, sharp=None):
        sh = self.sharp if sharp is None else sharp
        if sh:
            Q = list(pts) + [pts[0]]
            P = []
            for i in range(len(Q) - 1):
                for t in np.linspace(0, 1, 7)[:-1]:
                    P.append(lerp(Q[i], Q[i + 1], t))
            P = np.array(P)
            n = len(P)
            k = gaps + 1
            start = int(self.r(0, n))
            for i in range(k):
                a = start + i * n // k
                b = start + (i + 1) * n // k + 2
                seg = [tuple(P[j % n]) for j in range(a, b)]
                # straight runs: keep corners crisp by feeding all points, low smoothing
                self.ink(seg, w=w * self.r(0.85, 1.15), wob=wob * 0.6, color=color, taper=(0.04, 0.05), samples=2)
            return
        P = catmull(pts, 6, closed=True)
        n = len(P)
        k = gaps + 1
        start = int(self.r(0, n))
        cuts = sorted(int(self.r(0, n)) for _ in range(k - 1))
        idx = [(start + c) % n for c in [0] + cuts]
        idx.append(idx[0] + n)
        for i in range(len(idx) - 1):
            a = idx[i]
            b = idx[i + 1] + int(self.r(2, 6))   # overlap like a re-inked line
            seg = [P[j % n] for j in range(a, b)]
            if len(seg) > 3:
                self.ink(seg[::2] if len(seg) > 8 else seg, w=w * self.r(0.85, 1.15),
                         wob=wob, color=color, taper=(0.08, 0.1), samples=3)

    # ---------------------------------------------------------- textures
    def ticks(self, region, n, length=5, w=1.8, angle=None, spread=0.6, color=None):
        """Short tick marks scattered inside a polygon (never long hatching)."""
        poly = np.asarray(region, float)
        x0, y0 = poly.min(0)
        x1, y1 = poly.max(0)
        tries = 0
        made = 0
        while made < n and tries < n * 30:
            tries += 1
            x, y = self.r(x0, x1), self.r(y0, y1)
            if not point_in_poly(x, y, poly):
                continue
            a = (angle if angle is not None else self.r(0, math.pi)) + self.r(-spread, spread)
            L = length * self.scale * self.r(0.6, 1.3)
            self.ink([(x, y), (x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5),
                      (x + math.cos(a) * L, y + math.sin(a) * L)],
                     w=w, wob=0.15, color=color, taper=(0.35, 0.45))
            made += 1

    def dots(self, region, n, r=1.2, color=INK):
        poly = np.asarray(region, float)
        x0, y0 = poly.min(0)
        x1, y1 = poly.max(0)
        made = tries = 0
        while made < n and tries < n * 30:
            tries += 1
            x, y = self.r(x0, x1), self.r(y0, y1)
            if point_in_poly(x, y, poly):
                rr = r * self.scale * self.r(0.6, 1.3)
                self.els.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rr:.1f}" ry="{rr*self.r(0.7,1):.1f}" fill="{color}"/>')
                made += 1

    def dash_row(self, a, b, dash=7, gap=5, w=2.0, tilt=0.5, color=None):
        """A row of short dashes along a line (wool, knit, fur)."""
        L = math.dist(a, b)
        s = self.scale
        step = (dash + gap) * s
        n = max(1, int(L / step))
        ang = math.atan2(b[1] - a[1], b[0] - a[0]) + tilt
        for i in range(n):
            p = lerp(a, b, (i + self.r(0.2, 0.8)) / n)
            d = dash * s * self.r(0.7, 1.2) * 0.5
            self.ink([(p[0] - math.cos(ang) * d, p[1] - math.sin(ang) * d), p,
                      (p[0] + math.cos(ang) * d, p[1] + math.sin(ang) * d)],
                     w=w, wob=0.1, color=color, taper=(0.4, 0.4))

    def dash_fill(self, region, spacing=14, **kw):
        poly = np.asarray(region, float)
        x0, y0 = poly.min(0)
        x1, y1 = poly.max(0)
        y = y0 + spacing * self.scale * 0.5
        row = 0
        while y < y1:
            xs = [x for x in np.arange(x0, x1, 4 * self.scale) if point_in_poly(x, y, poly)]
            if xs:
                off = (row % 2) * spacing * self.scale * 0.4
                self.dash_row((xs[0] + off, y), (xs[-1], y + self.r(-2, 2)), **kw)
            y += spacing * self.scale
            row += 1

    def fur(self, pts, n=30, length=7, w=1.8, out=1, color=None):
        """Short hairs along an edge, pointing outward."""
        P = resample(catmull(pts, 6), 2)
        N = normals(P) * out
        for i in range(n):
            k = int((i + self.r(0.1, 0.9)) / n * (len(P) - 1))
            p, nn = P[k], N[k]
            L = length * self.scale * self.r(0.6, 1.3)
            bend = self.r(-0.4, 0.4)
            q = (p[0] + (nn[0] + bend * nn[1]) * L, p[1] + (nn[1] - bend * nn[0]) * L)
            self.ink([tuple(p), lerp(tuple(p), q, 0.5), q], w=w, wob=0.1, color=color,
                     taper=(0.05, 0.7))

    def stubble(self, region, n=60, length=2.4, w=1.4):
        self.ticks(region, n, length=length, w=w, angle=math.pi / 2, spread=0.5)

    def crack(self, start, angle, length=60, depth=3, w=2.4):
        """A branching crack (stone, plaster, a breaking pole)."""
        s = self.scale
        x, y = start
        pts = [(x, y)]
        a = angle
        n = 6
        for i in range(n):
            a += self.r(-0.5, 0.5)
            x += math.cos(a) * length * s / n
            y += math.sin(a) * length * s / n
            pts.append((x, y))
        self.ink(pts, w=w, wob=0.3, taper=(0.05, 0.6))
        if depth > 0:
            for _ in range(self.rng.randint(1, 2)):
                k = self.rng.randint(1, n - 1)
                self.crack(pts[k], a + self.r(-1.2, 1.2), length * 0.5, depth - 1, w * 0.7)

    def stones(self, rect, course=34, brick=(60, 110), mortar=None, color=None, shade=None):
        """Stacked stone courses: broken mortar lines, the odd crack."""
        x0, y0, x1, y1 = rect
        s = self.scale
        y = y0
        row = 0
        while y < y1 - 4:
            h = course * s * self.r(0.85, 1.15)
            yb = min(y + h, y1)
            x = x0 - self.r(0, brick[1] * s * 0.5) * (row % 2)
            while x < x1:
                bw = self.r(*brick) * s
                xa, xb = max(x, x0), min(x + bw, x1)
                if xb - xa > 6 * s:
                    q = [(xa + 2 * s, y + 2 * s), (xb - 2 * s, y + self.r(1, 3) * s),
                         (xb - self.r(1, 3) * s, yb - 2 * s), (xa + self.r(1, 3) * s, yb - self.r(1, 3) * s)]
                    if color:
                        self.fill(q, color if self.r() > 0.25 or not shade else shade, jit=0.8, closed_smooth=False)
                    # broken mortar: only some edges inked
                    edges = [(q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])]
                    for e in edges:
                        if self.r() < 0.72:
                            a, b = e
                            t0, t1 = self.r(0, 0.2), self.r(0.75, 1)
                            self.ink([lerp(a, b, t0), lerp(a, b, (t0 + t1) / 2), lerp(a, b, t1)],
                                     w=2.6 * self.r(0.8, 1.2), wob=0.6, taper=(0.15, 0.2))
                    if self.r() < 0.12:
                        self.crack((self.r(xa, xb), self.r(y, yb)), self.r(0, 6.28), 20, 1, 1.6)
                    if self.r() < 0.5:
                        self.dots(q, 3, r=0.9)
                x += bw
            y = yb
            row += 1

    def planks(self, rect, width=46, vertical=True, grain=5):
        """Wood: plank seams plus short grain marks and the odd knot."""
        x0, y0, x1, y1 = rect
        s = self.scale
        if vertical:
            x = x0
            while x < x1:
                pw = width * s * self.r(0.85, 1.15)
                x += pw
                if x < x1 - 4:
                    self.ink([(x, y0), (x + self.r(-2, 2), (y0 + y1) / 2), (x + self.r(-2, 2), y1)],
                             w=3.0, wob=0.8, taper=(0.02, 0.02))
                for _ in range(grain):
                    gx = x - pw * self.r(0.15, 0.85)
                    gy = self.r(y0, y1)
                    L = self.r(18, 50) * s
                    self.ink([(gx, gy), (gx + self.r(-2, 2), gy + L / 2), (gx + self.r(-3, 3), gy + L)],
                             w=1.6, wob=0.5, taper=(0.4, 0.4))
                if self.r() < 0.25:
                    kx, ky = x - pw / 2, self.r(y0, y1)
                    self.ink([(kx - 5 * s, ky), (kx, ky - 7 * s), (kx + 5 * s, ky), (kx, ky + 7 * s)],
                             w=1.8, closed=True, wob=0.2)
        else:
            y = y0
            while y < y1:
                ph = width * s * self.r(0.85, 1.15)
                y += ph
                if y < y1 - 4:
                    self.ink([(x0, y), ((x0 + x1) / 2, y + self.r(-2, 2)), (x1, y + self.r(-2, 2))],
                             w=3.0, wob=0.8, taper=(0.02, 0.02))
                for _ in range(grain):
                    gy = y - ph * self.r(0.15, 0.85)
                    gx = self.r(x0, x1)
                    L = self.r(18, 60) * s
                    self.ink([(gx, gy), (gx + L / 2, gy + self.r(-2, 2)), (gx + L, gy + self.r(-2, 2))],
                             w=1.6, wob=0.5, taper=(0.4, 0.4))

    def swirl(self, c, r, turns=1.6, w=2.4, color=None, flip=1):
        """Brocade scroll: a spiral with a leaf tail."""
        pts = []
        n = 14
        for i in range(n + 1):
            t = i / n
            a = flip * t * turns * 6.283
            rr = r * self.scale * (1 - 0.8 * t)
            pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
        self.ink(pts[::-1], w=w, wob=0.15, color=color, taper=(0.4, 0.15))
        tail = [(c[0] + r * self.scale, c[1]), (c[0] + r * self.scale * 1.5, c[1] + flip * r * self.scale * 0.6),
                (c[0] + r * self.scale * 1.9, c[1] + flip * r * self.scale * 0.2)]
        self.ink(tail, w=w * 0.8, wob=0.1, color=color, taper=(0.2, 0.6))

    def medallion(self, c, r, fill, inner, w=3.0):
        """Round medallion (the king's chest roundel): rings, petals, scrolls."""
        s = self.scale
        ring = [(c[0] + math.cos(a) * r * s, c[1] + math.sin(a) * r * s) for a in np.linspace(0, 6.283, 14)[:-1]]
        self.shape(ring, fill, w=w, jit=0.4)
        ring2 = [(c[0] + math.cos(a) * r * 0.78 * s, c[1] + math.sin(a) * r * 0.78 * s) for a in np.linspace(0, 6.283, 14)[:-1]]
        self.outline(ring2, w=1.8, gaps=2)
        for k in range(8):
            a = k / 8 * 6.283
            p = (c[0] + math.cos(a) * r * 0.62 * s, c[1] + math.sin(a) * r * 0.62 * s)
            self.swirl(p, r * 0.12, turns=1.1, w=1.6, flip=1 if k % 2 else -1)
        core = [(c[0] + math.cos(a) * r * 0.32 * s, c[1] + math.sin(a) * r * 0.32 * s) for a in np.linspace(0, 6.283, 10)[:-1]]
        self.shape(core, inner, w=2.0, jit=0.3)
        self.swirl(c, r * 0.22, turns=1.4, w=2.0)

    def check(self, region, cell=22, colors=("#000",), w=1.6):
        """Real check pattern clipped by sampling inside the region."""
        poly = np.asarray(region, float)
        x0, y0 = poly.min(0)
        x1, y1 = poly.max(0)
        c = cell * self.scale
        for i, x in enumerate(np.arange(x0, x1, c)):
            for j, y in enumerate(np.arange(y0, y1, c)):
                if (i + j) % 2 == 0 and point_in_poly(x + c / 2, y + c / 2, poly):
                    self.fill([(x + 2, y + 2), (x + c - 2, y + 2), (x + c - 2, y + c - 2), (x + 2, y + c - 2)],
                              colors[(i // 2 + j) % len(colors)], jit=0.5, closed_smooth=False)

    def flowers(self, region, n, petal, center, r=6):
        poly = np.asarray(region, float)
        x0, y0 = poly.min(0)
        x1, y1 = poly.max(0)
        made = tries = 0
        s = self.scale
        while made < n and tries < n * 40:
            tries += 1
            x, y = self.r(x0, x1), self.r(y0, y1)
            if not point_in_poly(x, y, poly):
                continue
            for k in range(5):
                a = k / 5 * 6.283 + self.r(-0.2, 0.2)
                px, py = x + math.cos(a) * r * s, y + math.sin(a) * r * s
                pet = [(px + math.cos(a + d) * r * 0.6 * s, py + math.sin(a + d) * r * 0.6 * s)
                       for d in np.linspace(0, 6.283, 7)[:-1]]
                self.fill(pet, petal, jit=0.3)
            self.fill([(x + math.cos(a) * r * 0.4 * s, y + math.sin(a) * r * 0.4 * s)
                       for a in np.linspace(0, 6.283, 7)[:-1]], center, jit=0.2)
            made += 1

    def sparkle(self, c, r=10, w=2.2, color=None):
        """One glint for lamps, coins, blades."""
        s = self.scale
        x, y = c
        col = color or "#fff6d8"
        star = []
        for k in range(8):
            a = k / 8 * 6.283
            rr = r * s if k % 2 == 0 else r * s * 0.22
            star.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        self.els.append(f'<path d="M{fmt(star)}Z" fill="{col}"/>')

    # ---------------------------------------------------------- output
    def svg(self, extra_defs=""):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}"><defs>{extra_defs}</defs>' + "".join(self.els) + "</svg>")
