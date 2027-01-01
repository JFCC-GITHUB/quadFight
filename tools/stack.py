"""Sprite-stack models baked to flat atlases: numpy version of html5Ninja's stack_lab (StackModel.gd + bake.gd),
technique after RayFernando1337/sprite-stack-kit (MIT; no code copied).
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

    def ball(self, cx, cy, cz, rx, ry, rz, c):
        z, y, x = np.mgrid[0:self.h, 0:self.l, 0:self.w]
        self.c[((x - self.w // 2 - cx) / rx) ** 2 + ((y - self.l // 2 - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1] = c

    def slices(self):
        """Unrotated slices side by side, for the "flies apart" effect."""
        out = np.zeros((self.h, self.l, self.w, 4), np.uint8)
        out[..., :3] = self.pal[self.c]
        out[..., 3] = (self.c > 0) * 255
        return Image.fromarray(np.concatenate(list(out), axis=1))

    def frame(self, theta, smooth=False):
        """One rotation as an RGBA array, plus the anchor (the ground point under the model). smooth: see calm()."""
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
        tones = np.stack([base, base * 0.6 + np.array([13, 8, 41]) * 0.4, base * 0.8 + 51])    # side in the light, in the dark, top
        kind = np.where(e[2:, 1:-1, 1:-1], 2, np.where(lit > -0.1, 0, 1))
        cell = np.full((fh, fw, 4), -1)         # which voxel each pixel shows: tone, z, y, x
        img = np.zeros((fh, fw, 4), np.uint8)
        yy, xx = np.mgrid[0:fh, 0:fw]
        dx = xx + 0.5 - ax
        for z in range(self.h):                 # every slice is inverse mapped, so there are no holes
            dy = (yy + 0.5 - (ay - z * cz)) / s
            i = np.floor(ct * dx + st * dy + self.w / 2).astype(int)
            k = np.floor(-st * dx + ct * dy + self.l / 2).astype(int)
            ok = (i >= 0) & (k >= 0) & (i < self.w) & (k < self.l)
            ok[ok] = self.c[z][k[ok], i[ok]] > 0
            cell[ok] = np.stack([kind[z][k[ok], i[ok]], np.full(ok.sum(), z), k[ok], i[ok]], axis=1)
        t, z, k, i = cell[cell[..., 0] >= 0].T
        on = cell[..., 0] >= 0
        if smooth:
            t = calm(cell[..., 0], np.where(on, self.c[cell[..., 1], cell[..., 2], cell[..., 3]], 0))[on]
        img[on, :3] = tones[t, z, k, i]
        img[on, 3] = 255
        a = np.pad(img[..., 3] > 0, 1)
        edge = (a[:-2, 1:-1] | a[2:, 1:-1] | a[1:-1, :-2] | a[1:-1, 2:]) & ~a[1:-1, 1:-1]
        img[edge] = (*OUTLINE, 255)
        if self.shadow:
            sh = (img[..., 3] == 0) & (np.hypot(dx, (yy + 0.5 - ay) / s) < self.w * 0.5)
            img[sh] = (0, 0, 0, 76)
        return img, ax, ay


def calm(tone, mat):
    """Removes single-pixel light / dark noise: a pixel whose tone no neighbour of the same material shares takes the tone most of
    those neighbours have. Materials never change, so eyes, seams and other one-pixel details stay."""
    for _ in range(2):
        t, m = np.pad(tone, 1, constant_values=-1), np.pad(mat, 1)
        near = np.stack([np.where(np.roll(m, d, a) == m, np.roll(t, d, a), -1)[1:-1, 1:-1] for a in (0, 1) for d in (1, -1)])
        votes = np.stack([(near == v).sum(axis=0) for v in range(3)])
        lone = (tone >= 0) & (np.take_along_axis(votes, np.maximum(tone, 0)[None], 0)[0] == 0) & (votes.sum(axis=0) >= 2)
        tone = np.where(lone, votes.argmax(axis=0), tone)
    return tone


def atlas(poses):
    """Columns = angles, rows = poses, every frame cropped to the box they all fit in. Returns the image and its frame size
    and anchor (px, py = the ground point under the figure)."""
    frames = [[m.frame(math.tau * a / ANGLES, smooth=True) for a in range(ANGLES)] for m in poses]
    _, ax, ay = frames[0][0]
    grid = np.array([[f[0] for f in row] for row in frames])
    used = grid[..., 3].any(axis=(0, 1))
    ys, xs = np.nonzero(used.any(axis=1))[0], np.nonzero(used.any(axis=0))[0]
    grid = grid[:, :, ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    im = Image.fromarray(np.concatenate([np.concatenate(list(row), axis=1) for row in grid]))
    assert max(im.size) <= 4096                 # largest texture every phone accepts
    return im, {"fw": grid.shape[3], "fh": grid.shape[2], "px": ax - int(xs[0]), "py": ay - int(ys[0])}
