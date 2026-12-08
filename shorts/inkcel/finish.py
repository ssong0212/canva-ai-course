"""Vintage cel finish, applied to the whole composited frame (before captions).

1. ink softened ~1px, then unsharp (radius 5, 60%) -> faint halo on every line
2. slow, subtle mottling on flat fills
3. colour channels blurred more than luminance and offset 2px
4. soft bloom, warm tone, blacks lifted to dark brown, light vignette
5. fine grain on luminance only
"""
import numpy as np
from scipy.ndimage import gaussian_filter, shift as ndshift, zoom

_BROWN = np.array([38, 21, 13], np.float32) / 255.0


class Finisher:
    def __init__(self, w=1080, h=1920, seed=7):
        self.w, self.h = w, h
        rs = np.random.RandomState(seed)
        # low-res mottle fields; we blend between them over time
        self.mot = [gaussian_filter(rs.randn(24, 14), 1.2) for _ in range(6)]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2)
        self.vig = (1 - 0.22 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
        self.grain_rs = np.random.RandomState(seed + 1)

    def mottle(self, t):
        # one full blend cycle every ~6 s, very soft
        u = (t / 6.0) % len(self.mot)
        i = int(u)
        f = u - i
        f = f * f * (3 - 2 * f)
        m = self.mot[i] * (1 - f) + self.mot[(i + 1) % len(self.mot)] * f
        m = zoom(m, (self.h / m.shape[0], self.w / m.shape[1]), order=3)
        return m.astype(np.float32)

    def __call__(self, img, t=0.0, frame=0):
        a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
        # 1 soften + unsharp
        a = gaussian_filter(a, (0.55, 0.55, 0))
        a = np.clip(a + 0.6 * (a - gaussian_filter(a, (5, 5, 0))), 0, 1)
        # 2 mottle (stronger on flat, bright areas)
        Y = a @ np.array([0.299, 0.587, 0.114], np.float32)
        flat = np.clip((Y - 0.25) * 1.6, 0, 1)
        a = a * (1 + 0.035 * self.mottle(t) * flat)[..., None]
        # 3 chroma blur + 2px offset
        Y = a @ np.array([0.299, 0.587, 0.114], np.float32)
        cb = a[..., 2] - Y
        cr = a[..., 0] - Y
        cb = ndshift(gaussian_filter(cb, 2.2), (0, 2), order=1, mode="nearest")
        cr = ndshift(gaussian_filter(cr, 2.2), (1, -1), order=1, mode="nearest")
        R = Y + cr
        B = Y + cb
        G = (Y - 0.299 * R - 0.114 * B) / 0.587
        a = np.clip(np.stack([R, G, B], -1), 0, 1)
        # 4 bloom
        hi = np.clip(a - 0.86, 0, 1)
        a = a + 0.22 * gaussian_filter(hi, (14, 14, 0))
        # warm tone
        a = a * np.array([1.02, 1.0, 0.955], np.float32)
        # lift blacks to dark brown
        a = _BROWN + a * (1 - _BROWN * 0.9)
        a = a * self.vig
        # 5 fine grain on luminance only
        g = self.grain_rs.randn(self.h, self.w).astype(np.float32) * 0.018
        a = a + g[..., None]
        return np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
