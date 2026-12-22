#!/usr/bin/env python3
"""Special-attack animations -> assets/fx/<fighter>_<cast|hit>.png, built from the same baked voxel models as the fighters.

A strip has FR square frames. cast (64 px, shown at the fighter's own pixel size, ground at y = 52): cubes circle the fighter,
then its emblem spins over the head. hit (128 px over the 10 columns of the board, ground at y = 112): the attack landing.
Run: python3 tools/gen_fx.py [fighter ...]   (contact sheet -> $SHEET_DIR/fx_sheet.png)
"""
import functools
import math
import os
import random
import sys
import tempfile

import numpy as np
from PIL import Image

from stack import Model

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fx")
FR, HIT, CAST = 12, 128, 64
GROUND = 112
CELL = 12.8     # one board column
TAU = math.tau

# light, main, dark
COLORS = {
    "bastion": ["b4c8ee", "6a88c8", "2e468c"], "blaze": ["ffd24a", "ff7a2a", "c8281a"], "frost": ["e4fbff", "8adcff", "3a86e0"],
    "volt": ["fff4b0", "ffd23a", "b8761a"], "shade": ["ff8ae8", "9a4ae0", "4a2080"], "titan": ["8ae048", "aca284", "625a46"],
    "ironpaw": ["f4fbff", "b6c8dc", "7486a8"], "moonfang": ["ffffff", "a8bcff", "3a62d0"], "nightowl": ["ecd8b4", "b08050", "5a402c"],
    "oldshell": ["e8b850", "8a5a34", "3f6a30"], "lilyhop": ["c8f088", "58b848", "2f8a3c"], "maskcat": ["f0d0ff", "a45ce8", "4a2070"],
}
SAND = ["fff0c8", "e0bc78", "a87c44"]


# ------------------------------------------------------------------ props: (model builder) -> cached frames

def model(w, l, h, colors):
    return Model(w | 1, l | 1, h, colors, shadow=False)


def cube(c, n):
    m = model(n, n, n, [c])
    m.c[:] = 1
    return m


def slab(cs, w, h, d=9, brick=True):
    m = model(w, d, h, cs)
    m.c[:] = 2
    if brick:
        for z in range(0, h, 7):
            m.c[z] = 3
            for x in range((z // 7 % 2) * 7, m.w, 14):
                m.c[z:z + 7, :, x] = 3
    m.c[-2:] = 1
    return m


def tiles(cs, cells):
    """Board cells joined into one block, each with a dark seam."""
    w, h = max(q for q, _ in cells) + 1, max(r for _, r in cells) + 1
    k = 17                                              # 17 cells of height look 13 px high from 40 degrees
    m = model(w * 13, 7, h * k, cs)
    for q, r in cells:
        z = (h - 1 - r) * k
        m.c[z:z + k, :, q * 13:q * 13 + 13] = 3
        m.c[z + 2:z + k - 1, :, q * 13 + 1:q * 13 + 12] = 2
        m.c[z + k - 4:z + k - 1, :, q * 13 + 1:q * 13 + 12] = 1
    return m


def rock(cs, n, seed=3):
    m = model(n, n, n, cs + ["5aa838"])
    rng = np.random.default_rng(seed)
    m.ball(0, 0, n / 2, n * 0.52, n * 0.52, n * 0.52, 2)
    m.box(-n // 2 + 3, n // 2 - 3, -n // 2 + 3, n // 2 - 3, 1, n - 4, 2, 4)
    solid = m.c > 0
    m.c[solid & (rng.random(m.c.shape) < 0.12)] = 3
    m.c[-max(3, n // 6):][m.c[-max(3, n // 6):] > 0] = 4
    m.c[-2:][m.c[-2:] > 0] = 1
    return m


def spike(cs, r, h):
    m = model(2 * r + 1, 2 * r + 1, h, cs)
    for z in range(h):
        q = round(r * (1 - z / h) ** 0.8)
        m.box(-q, q, -q, q, z, z, 2 if z % 9 else 3, q // 2)
        m.box(-q, -q + q // 2, -q, q, z, z, 1, q // 2)
    return m


def flame(cs, n):
    m = model(2 * n + 1, 2 * n + 1, n * 3, cs)
    m.ball(0, 0, n, n, n, n, 3)
    for z in range(n, n * 3):
        q = n * (1 - (z - n) / (2 * n))
        m.ball(0, 0, z, q, q, 1, 2)
    m.ball(0, 1, n, n * 0.8, n * 0.8, n * 1.3, 2)
    m.ball(0, 2, n, n * 0.6, n * 0.7, n, 1)
    return m


def moon(cs, r):
    m = model(2 * r + 1, 5, 2 * r + 3, cs)
    z, _, x = np.mgrid[0:m.h, 0:m.l, 0:m.w]
    x, z = x - r, z - r
    m.c[(x * x + z * z <= r * r) & ((x - r * 0.45) ** 2 + (z - r * 0.25) ** 2 > (r * 0.8) ** 2)] = 1
    return m


def feather(cs):
    m = model(9, 3, 24, cs)
    for z in range(4, 24):
        q = round(4 * math.sin((z - 3) / 21 * math.pi) ** 0.7)
        m.box(-q, q, 0, 0, z, z, 1 if z % 4 else 2)
    m.box(0, 0, -1, 1, 0, 22, 3)
    return m


def dome(cs, r):
    m = model(2 * r + 1, 2 * r + 1, r, cs)
    m.ball(0, 0, 0, r, r, r * 0.95, 2)
    z, y, x = np.nonzero(m.c)
    ring = ((np.arctan2(y - m.l // 2, x - m.w // 2) / TAU * 8) % 1 < 0.14) | (z % 8 == 0)
    m.c[z[ring], y[ring], x[ring]] = 3
    m.box(-r, r, -r, r, 0, 2, 1, r // 2 + 2)
    return m


def pad(cs, r):
    m = model(2 * r + 1, 2 * r + 1, 11, cs + ["ff9ac8", "fff0b0"])
    m.ball(0, 0, 1, r, r, 2, 2)
    m.c[2:4][m.c[2:4] > 0] = 2
    for t in range(r + 1):                              # the notch
        m.box(-t // 3, t // 3, -t - 1, -t, 0, 4, 0)
    m.ball(0, 0, 3, r * 0.6, r * 0.6, 1.2, 1)
    m.ball(2, 1, 5, 4, 4, 2.6, 4)
    m.ball(2, 1, 8, 2, 2, 2, 5)
    return m


def shield(cs, r):
    m = model(2 * r + 1, 5, 2 * r + 4, cs + ["ffd450"])
    for z in range(m.h):
        q = r if z > r else round(r * (z / r) ** 0.6)
        m.box(-q, q, -1, 1, z, z, 4)
        m.box(-q + 2, q - 2, -2, 2, z, z, 2 if z > 2 and z < m.h - 2 else 4)
    m.box(-1, 1, -2, 2, 4, m.h - 4, 1)
    m.box(-r + 3, r - 3, -2, 2, m.h - 10, m.h - 8, 1)
    return m


def zigzag(cs, n):
    m = model(2 * n + 3, 5, 4 * n, cs)
    for z in range(4 * n):
        k = z / (4 * n)
        x = round(n * (0.7 - 1.6 * k) if k < 0.5 else n * (1.0 - 1.4 * (k - 0.5) - 0.5))
        m.box(x - n // 3, x + n // 3, -1, 1, z, z, 2)
        m.box(x, x, -2, 2, z, z, 1)
    return m


def star4(cs, r):
    m = model(2 * r + 1, 5, 2 * r + 1, cs)
    z, _, x = np.mgrid[0:m.h, 0:m.l, 0:m.w]
    a, b = np.abs(x - r), np.abs(z - r)
    m.c[(np.minimum(a, b) * 2.6 + np.maximum(a, b) <= r)] = 2
    m.c[(a + b <= r * 0.35)] = 1
    return m


def paw(cs, r):
    m = model(2 * r + 1, 5, 2 * r + 2, cs)
    m.ball(0, 0, r * 0.6, r * 0.62, 2.5, r * 0.6, 2)
    for x, z in ((-0.72, 1.15), (-0.26, 1.6), (0.26, 1.6), (0.72, 1.15)):
        m.ball(x * r, 0, z * r, r * 0.26, 2.5, r * 0.34, 1)
    return m


def mask(cs, r):
    m = model(2 * r + 1, 5, r + 4, cs + ["b8f040"])
    m.box(-r, r, -1, 1, 3, r, 2)
    m.box(-2, 2, -2, 2, 0, 5, 0)
    for s in (-1, 1):
        m.box(s * (r - 1), s * r, -1, 1, r, r + 3, 1)
        m.box(s * r // 3, s * (r - 3), -2, 2, 5, r - 3, 4)
    return m


# ------------------------------------------------------------------ drawing

class Canvas:
    def __init__(self, n):
        self.n = n
        self.im = Image.new("RGBA", (n, n), (0, 0, 0, 0))

    def put(self, key, x, y, turn=0.0):
        """Draws a prop with its ground point at (x, y); turn in full turns. key = (builder, *args)."""
        im, ax, ay = sprite(key, round(turn * 24) % 24)
        x, y = round(x - ax), round(y - ay)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + im.width, self.n), min(y + im.height, self.n)
        if x1 > x0 and y1 > y0:
            self.im.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

    def cut(self, y):
        """Hides everything below the ground line (props that grow out of it)."""
        self.im.paste((0, 0, 0, 0), (0, round(y), self.n, self.n))


def freeze(v):
    return tuple(freeze(x) for x in v) if isinstance(v, (list, tuple)) else v


@functools.lru_cache(maxsize=None)
def sprite(key, turn):
    fn, *args = key
    img, ax, ay = fn(*[list(a) if isinstance(a, tuple) else a for a in args]).frame(TAU * turn / 24)
    return Image.fromarray(img), ax, ay


def key(fn, *args):
    return (fn, *freeze(args))


def ease(v):
    return max(0.0, min(1.0, v))


def shards(c, cs, x, y, k, n, power, seed, size=(3, 5)):
    """Cubes thrown up from (x, y); k = 0..1 through their flight. They drop out one by one instead of fading."""
    r = random.Random(seed)
    for j in range(n):
        a, p, life, s = r.uniform(0.1, 0.9) * math.pi, power * r.uniform(0.5, 1), r.uniform(0.6, 1), r.randint(*size)
        if not 0 < k < life:
            continue
        px, py = x + math.cos(a) * p * k * 1.3, y - math.sin(a) * p * k * 2.2 + p * 2.4 * k * k
        if py <= y + 3:
            c.put(key(cube, cs[j % 3], s), px, py, j * 0.13 + k * 1.5)


def ring(c, cs, x, y, k, r1, n=14, size=4):
    """Cubes sliding outwards on the ground, seen from above."""
    if 0 < k < 1:
        s = max(2, round(size * (1 - k * 0.6)))
        for j in sorted(range(n), key=lambda j: math.sin(TAU * j / n)):
            a = TAU * j / n
            c.put(key(cube, cs[j % 2], s), x + math.cos(a) * r1 * k, y + math.sin(a) * r1 * k * 0.4, j / n)


def slash(c, cs, x0, y0, x1, y1, k, w=6):
    """A blade stroke of cubes, thick in the middle, that shrinks from its tail."""
    if 0 < k < 1:
        for j in range(26):
            f = j / 25
            if k * 2 - 1 <= f <= k * 2:
                s = max(2, round(w * math.sin(math.pi * (0.1 + 0.8 * f))))
                c.put(key(cube, cs[0] if j % 3 else cs[1], s), x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 0.1)


def fall(t, start, dur=0.3):
    """Height factor of a falling thing: 1 = above the frame, 0 = landed."""
    return 1 - ease((t - start) / dur) ** 2


# ------------------------------------------------------------------ hits (t = 0..1)

def hit_bastion(c, cs, t):
    k = (t - 0.27) / 0.73
    if k < 0:
        c.put(key(slab, cs, 91, 38, 11), 64, GROUND - 130 * fall(t, 0, 0.27))
        return
    r = random.Random(9)
    grains = []
    for j in range(70):                                 # the wall turns to sand and settles over the stack
        gx, h = r.uniform(-52, 52), r.random()
        land = GROUND - 14 * (1 - abs(gx) / 56) * h
        f = ease(k * 1.7 - h * 0.6)
        grains.append((land, 64 + gx * ease(0.7 + k), GROUND - 34 * r.random() - 4 + (land - GROUND + 20) * f ** 2, j, f, land))
    for _, x, y, j, f, land in sorted(grains):
        c.put(key(cube, (SAND + cs[:1])[j % 4], 4 + j % 3), x, min(y, land) if f < 1 else land, j * 0.1 + (0 if f >= 1 else k))
    ring(c, SAND, 64, GROUND, k * 1.6, 62)


def hit_blaze(c, cs, t):
    for x, d in ((20, 0.0), (44, 0.14), (64, 0.05), (84, 0.24), (108, 0.16), (54, 0.32)):
        p = (t - d) / 0.34
        if 0 <= p < 1:
            y = -10 + (GROUND + 10) * p
            for j in range(5, 0, -1):
                c.put(key(cube, cs[2] if j > 3 else cs[1], 8 - j), x + j * 4, y - j * 8, j * 0.1 + p)
            c.put(key(flame, cs, 6), x, y, p * 2)
        elif 1 <= p < 2.3:
            q = (p - 1) / 1.3
            for dx, s in ((-7, 4), (7, 4), (0, 7)):
                n = round(s * (1 - q * 0.8))
                if n > 1:
                    c.put(key(flame, cs, n), x + dx, GROUND + abs(dx) // 3, q)
            shards(c, cs, x, GROUND, q, 5, 18, int(x), (2, 4))


def hit_frost(c, cs, t):
    for x, h, r, d in ((42, 60, 9, 0.0), (88, 66, 9, 0.12), (24, 34, 6, 0.2), (106, 36, 6, 0.24), (65, 96, 13, 0.08)):
        g = ease((t - d) / 0.3) ** 0.6
        if g > 0:
            c.put(key(spike, cs, r, h), x, GROUND + h * 0.8 * (1 - g), 0.06)
    c.cut(GROUND + 6)
    ring(c, cs, 64, GROUND, t * 1.4, 60, 18)
    shards(c, cs, 64, GROUND - 20, (t - 0.2) / 0.8, 16, 46, 4, (2, 4))


def hit_volt(c, cs, t, x=32):
    f = round(t * (FR - 1))
    r = random.Random(40 + f)
    if f < 1 or f > 8:
        ring(c, cs, x, GROUND, (t - 0.25) / 0.75, 44)
        return
    if f <= 6 and f != 4:                                # the bolt: stacked cubes, off for one frame = flicker
        end = 56 if f == 1 else GROUND
        px, y = float(x), 0.0
        while y < end:
            nx = x + r.uniform(-12, 12)
            for j in range(7):
                c.put(key(cube, cs[0] if j % 7 else cs[1], 8 if f in (2, 3) else 5), px + (nx - px) * j / 7, y + j * 2.3, 0.12)
            if y > 40 and r.random() < 0.5:              # side branch
                s = r.choice((-1, 1))
                for j in range(6):
                    c.put(key(cube, cs[1], 4), nx + s * j * 3.4, y + 14 + j * (1 + j % 2 * 2), 0.12)
            px, y = nx, y + 16
    ring(c, cs, x, GROUND, (t - 0.15) / 0.75, 44)
    shards(c, cs, x, GROUND, (t - 0.18) / 0.7, 14, 40, 6)


def rows_up(c, cs, g, cells):
    """Two rows of blocks pushed up from below the board."""
    for r in (1, 0):
        for q in range(10):
            if cells(q, r):
                c.put(key(tiles, cs, [(0, 0)]), CELL * (q + 0.5), GROUND + 26 * (1 - g) - (1 - r) * 13 + 1)
    c.cut(GROUND + 3)


def hit_shade(c, cs, t):
    g = ease((t - 0.35) / 0.3)
    if g > 0:
        rows_up(c, cs, g, lambda q, r: (q + r) % 2 == 0)
        shards(c, cs, 64, GROUND - 20, (t - 0.4) / 0.6, 14, 40, 8, (2, 4))
    slash(c, cs, 14, 14, 114, 100, t / 0.4, 9)
    slash(c, cs, 114, 14, 14, 100, (t - 0.12) / 0.4, 9)


def hit_titan(c, cs, t):
    f = fall(t, 0, 0.33)
    k = (t - 0.33) / 0.67
    ring(c, SAND, 64, GROUND, k * 1.2, 64, 18, 7)
    c.put(key(rock, cs, 57), 64, GROUND - 12 - 150 * f + (3 if 0 < k < 0.12 else 0), 0.05 + 0.25 * f)
    shards(c, cs, 64, GROUND, k, 20, 58, 5, (4, 7))


def hit_ironpaw(c, cs, t):
    for j in range(3):
        slash(c, cs, 24 + j * 26, 8, 50 + j * 26, 98, (t - j * 0.06) / 0.4, 8)
    for x, d in ((2, 0.3), (5, 0.38), (8, 0.46)):
        p = fall(t, d, 0.25)
        if p < 1:
            c.put(key(tiles, cs, [(0, 0), (0, 1), (0, 2)]), CELL * (x - 0.5), GROUND - 130 * p)
            ring(c, cs, CELL * (x - 0.5), GROUND, (t - d - 0.25) / 0.35, 18, 8, 3)


def hit_moonfang(c, cs, t):
    if t < 0.85:
        c.put(key(moon, ["fff4c0", *cs[1:]], 17), 64, 62 - 14 * ease(t * 4), 0.5 * ease(t * 2.2) + 0.5)
    for x, d in ((1, 0.25), (4, 0.36), (6.5, 0.3), (9, 0.42)):
        p = fall(t, d, 0.25)
        if p < 1:
            c.put(key(tiles, cs, [(0, 0), (1, 0)]), CELL * x, GROUND - 90 * p)
            ring(c, cs, CELL * x, GROUND, (t - d - 0.25) / 0.33, 20, 8, 3)


def hit_nightowl(c, cs, t):
    for j in range(8):
        p = ease((t - (j * 3 % 8) * 0.045) / 0.68)
        if p > 0:
            x = 10 + j * 15.4 + math.sin(p * 8 + j) * 6 * (1 - p)
            c.put(key(feather, cs if j % 2 else [cs[0], "3c58b8", cs[2]]), x, -4 + (GROUND + 4) * p, p * 1.5 + j * 0.1)
            if p >= 1:
                ring(c, cs, x, GROUND, (t - (j * 3 % 8) * 0.045 - 0.68) / 0.3, 9, 6, 3)


def hit_oldshell(c, cs, t):
    f = fall(t, 0, 0.3)
    k = (t - 0.3) / 0.7
    hop = 12 * math.sin(math.pi * ease(k / 0.35)) if k > 0 else 0
    ring(c, SAND, 64, GROUND, k * 1.3, 62, 18, 6)
    c.put(key(dome, cs, 34), 64, GROUND - 10 - 130 * f - hop, 0.7 * (1 - ease(k)))
    shards(c, SAND, 64, GROUND, k, 12, 46, 3)


def hit_lilyhop(c, cs, t):
    for x, d in ((24, 0.0), (66, 0.14), (106, 0.28)):
        p = fall(t, d, 0.32)
        k = (t - d - 0.32) / 0.4
        if p < 1:
            ring(c, ["bfe8ff", "58b0e8"], x, GROUND, k, 24, 10, 3)
            c.put(key(pad, cs, 17), x, GROUND - 4 - 120 * p, 0.8 * p + 0.1)
            shards(c, ["bfe8ff", "ffffff", "58b0e8"], x, GROUND, k, 8, 26, int(x), (2, 3))


def hit_maskcat(c, cs, t):
    for j in range(3):
        slash(c, cs, 116, 14 + j * 20, 12, 40 + j * 20, (t - j * 0.05) / 0.36, 7)
    g = ease((t - 0.33) / 0.3)
    if g > 0:
        rows_up(c, cs, g, lambda q, r: q != 5)
    if t > 0.4:
        c.put(key(mask, cs, 13), 70, 66 - 16 * ease((t - 0.4) * 3), (t - 0.4) * 1.67)


HITS = {k[4:]: v for k, v in list(globals().items()) if k.startswith("hit_")}

EMBLEM = {
    "bastion": (shield, 7), "blaze": (flame, 6), "frost": (spike, 5, 20), "volt": (zigzag, 5), "shade": (star4, 9), "titan": (rock, 13),
    "ironpaw": (paw, 8), "moonfang": (moon, 8), "nightowl": (feather,), "oldshell": (dome, 9), "lilyhop": (pad, 9), "maskcat": (mask, 9),
}


def cast(c, name, t):
    """Cubes circle the fighter and rise, then the emblem pops up over the head and spins; a ring runs over the ground."""
    cs = COLORS[name]
    fn, *args = EMBLEM[name]
    if t < 0.62:
        for j in range(12):
            a = TAU * (j / 12 + t * 1.1)
            r = 27 - 12 * t
            up = 38 * ease(t * 1.7 - (j % 4) * 0.12)
            if math.sin(a) > -0.35 or up > 26:           # cubes behind the fighter are left out: the strip lies in front of it
                c.put(key(cube, cs[j % 3], 2 + j % 3), 32 + math.cos(a) * r, 52 + math.sin(a) * r * 0.5 - up, j * 0.1)
    if t > 0.4:
        g = ease((t - 0.4) / 0.2)
        if t < 0.95:
            c.put(key(fn, cs, *args), 32, 20 - 4 * g, (t - 0.4) * 1.5)
        shards(c, cs, 32, 14, (t - 0.5) / 0.5, 10, 20, 2, (2, 3))
        ring(c, cs, 32, 52, (t - 0.4) / 0.6, 30, 16, 3)


# ------------------------------------------------------------------

def strip(draw, n):
    out = Image.new("RGBA", (n * FR, n), (0, 0, 0, 0))
    for i in range(FR):
        c = Canvas(n)
        draw(c, i / (FR - 1))
        out.paste(c.im, (i * n, 0))
    return out


def main(only):
    os.makedirs(OUT, exist_ok=True)
    names = only or list(COLORS)
    sheet = Image.new("RGB", (HIT * FR, (HIT + CAST) * len(names)), (22, 16, 38))
    for row, name in enumerate(names):
        a = strip(lambda c, t: cast(c, name, t), CAST)
        b = strip(lambda c, t: HITS[name](c, COLORS[name], t), HIT)
        a.save(os.path.join(OUT, name + "_cast.png"), optimize=True)
        b.save(os.path.join(OUT, name + "_hit.png"), optimize=True)
        sheet.paste(a, (0, row * (HIT + CAST)), a)
        sheet.paste(b, (0, row * (HIT + CAST) + CAST), b)
        if name == "volt":                               # the same bolt on the right side of the board
            strip(lambda c, t: hit_volt(c, COLORS[name], t, 96), HIT).save(os.path.join(OUT, "volt_hit_r.png"), optimize=True)
    sheet.save(os.path.join(os.environ.get("SHEET_DIR", tempfile.gettempdir()), "fx_sheet.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
