"""Sprite-stack models baked to flat atlases: numpy version of html5Ninja's stack_lab (StackModel.gd + bake.gd).
A model is a grid of palette indices [z][y][x] (0 = empty), +y = front; bake() turns it and looks at it from 40 degrees above.
"""
import math

import numpy as np
from PIL import Image

ANGLES = 48
ELEV = math.radians(40)
OUTLINE = (11, 10, 20)


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


class Model:
    def __init__(self, w, l, h, colors, shadow=True):
        self.w, self.l, self.h, self.shadow = w, l, h, shadow
        self.c = np.zeros((h, l, w), np.uint8)
        self.pal = np.array([[0, 0, 0]] + [rgb(c) for c in colors], float)

    def box(self, x0, x1, y0, y1, z0, z1, c, cut=0):
        """Filled box, centred coordinates; cut = how many cells its vertical edges are rounded off."""
        x0, x1 = min(x0, x1), max(x0, x1)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if min(x - x0, x1 - x) + min(y - y0, y1 - y) < cut:
                    continue
                i, k = x + self.w // 2, y + self.l // 2
                if 0 <= i < self.w and 0 <= k < self.l:
                    self.c[max(z0, 0):max(z1 + 1, 0), k, i] = c

    def frame(self, theta):
        """One rotation as an RGBA array, plus the anchor (the ground point under the model)."""
        s, cz = math.sin(ELEV), math.cos(ELEV)
        r = math.ceil(math.hypot(self.w, self.l) / 2)
        fw, fh = 2 * r + 3, math.ceil(2 * r * s + self.h * cz) + 4
        ax, ay = r + 1.5, fh - 2 - r * s
        ct, st = math.cos(theta), math.sin(theta)
        p = np.pad(self.c, 1)
        e = p == 0
        nx = e[1:-1, 1:-1, 2:].astype(int) - e[1:-1, 1:-1, :-2]
        ny = e[1:-1, 2:, 1:-1].astype(int) - e[1:-1, :-2, 1:-1]
        lit = -0.7 * (nx * ct - ny * st) + 0.7 * (nx * st + ny * ct)
        base = self.pal[self.c]
        tone = np.where((lit > -0.1)[..., None], base, base * 0.6 + np.array([13, 8, 41]) * 0.4)
        tone = np.where(e[2:, 1:-1, 1:-1][..., None], base * 0.8 + 51, tone)
        img = np.zeros((fh, fw, 4), np.uint8)
        yy, xx = np.mgrid[0:fh, 0:fw]
        dx = xx + 0.5 - ax
        for z in range(self.h):                 # every slice is inverse mapped, so there are no holes
            dy = (yy + 0.5 - (ay - z * cz)) / s
            i = np.floor(ct * dx + st * dy + self.w / 2).astype(int)
            k = np.floor(-st * dx + ct * dy + self.l / 2).astype(int)
            ok = (i >= 0) & (k >= 0) & (i < self.w) & (k < self.l)
            ok[ok] = self.c[z][k[ok], i[ok]] > 0
            img[ok, :3] = tone[z][k[ok], i[ok]]
            img[ok, 3] = 255
        a = np.pad(img[..., 3] > 0, 1)
        edge = (a[:-2, 1:-1] | a[2:, 1:-1] | a[1:-1, :-2] | a[1:-1, 2:]) & ~a[1:-1, 1:-1]
        img[edge] = (*OUTLINE, 255)
        if self.shadow:
            sh = (img[..., 3] == 0) & (np.hypot(dx, (yy + 0.5 - ay) / s) < self.w * 0.5)
            img[sh] = (0, 0, 0, 76)
        return img, ax, ay

    def slices(self):
        """Unrotated slices side by side, for the "flies apart" effects."""
        out = np.zeros((self.h, self.l, self.w, 4), np.uint8)
        out[..., :3] = self.pal[self.c]
        out[..., 3] = (self.c > 0) * 255
        return Image.fromarray(np.concatenate(list(out), axis=1))


def atlas(poses):
    """Columns = angles, rows = poses. Returns the image and what the game needs to draw it."""
    rows = []
    for m in poses:
        fr = [m.frame(math.tau * a / ANGLES) for a in range(ANGLES)]
        rows.append(np.concatenate([f[0] for f in fr], axis=1))
    im = np.concatenate(rows)
    fw = im.shape[1] // ANGLES
    assert im.shape[1] <= 4096                  # largest texture every phone accepts
    m = poses[0]
    return Image.fromarray(im), {"fw": fw, "fh": im.shape[0] // len(poses), "px": fr[0][1], "py": fr[0][2],
                                 "w": m.w, "l": m.l, "h": m.h}
