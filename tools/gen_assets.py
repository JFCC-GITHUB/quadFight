#!/usr/bin/env python3
"""Generate QuadFight art assets (blocks, background, logo, icons).

Usage:  python3 tools/gen_assets.py      (needs Pillow + numpy)
Outputs into assets/. Re-run after tweaking colours/shapes here.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

import stack_models

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")

# Piece colours: I O T S Z J L  (keep in sync with scripts/style.gd)
# Block colour themes, piece order: I O T S Z J L, then the neutral VS-mode garbage block.  Written to assets/themes.json,
# which scripts/style.gd reads at runtime (this file is the single source of truth).
THEMES = [
    {"id": "dojo", "name": "Dojo",   # the default (first)
     "colors": ["d8443c", "4fb4dc", "6cb844", "ee8428", "4668c0", "f2c230", "a45cc8", "7c8496"]},
    {"id": "neon", "name": "Neon",
     "colors": ["ff3df2", "39ff88", "fff23d", "3dbcff", "ff5a3d", "a05bff", "3dffe8", "8a8fa8"]},
    {"id": "pastel", "name": "Pastel",
     "colors": ["a8e6ff", "ffe29a", "d3b8ff", "b5f0b0", "ffaab5", "9fb4ff", "ffc79a", "c4c8d8"]},
    {"id": "colorblind", "name": "Colorblind",  # Okabe-Ito palette
     "colors": ["56b4e9", "f0e442", "cc79a7", "009e73", "d55e00", "0072b2", "e69f00", "9a9a9a"]},
]

# The dojo at three times of day: sky seen through the round window (top, bottom), sun or moon, wall wood, floor stone, light.
BACKGROUNDS = [
    {"id": "night", "name": "Night", "sky": ("16204c", "4a5a9c"), "orb": "f4f0dc", "hill": "141a38", "wood": "3a2c48",
     "floor": "57536a", "paper": "8a86b4", "light": "9ab0e8"},
    {"id": "dusk", "name": "Dusk", "sky": ("5a2a5c", "f08a4a"), "orb": "ffd27a", "hill": "3a1a3c", "wood": "4e2e36",
     "floor": "6a5058", "paper": "c88a6a", "light": "ffb070"},
    {"id": "day", "name": "Day", "sky": ("4a8ac0", "b8dcec"), "orb": "fff6d8", "hill": "3c6a5a", "wood": "5e4030",
     "floor": "68645e", "paper": "c8bc9c", "light": "fff0c0"},
]


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def vgradient(size, top, bottom, stops=None):
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    if stops is None:
        stops = [(0, top), (1, bottom)]
    out = np.zeros((h, w, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        seg = (t >= p0) & (t <= p1)
        k = np.clip((t - p0) / max(p1 - p0, 1e-6), 0, 1)
        col = np.array(c0)[None, None, :] * (1 - k[..., None]) + np.array(c1)[None, None, :] * k[..., None]
        out = np.where(seg[..., None], np.broadcast_to(col, (h, 1, 3)), out)
    return Image.fromarray(np.broadcast_to(out, (h, w, 3)).astype(np.uint8), "RGB")


# ------------------------------------------------------------------ blocks

BLOCK_UP = 4   # every art pixel is 4x4 texels, so linear filtering in the game keeps it crisp


def make_blocks():
    """All blocks of all themes in one texture (one texture = the whole board is one draw batch). A theme is a row of 34 px, a
    kind a column of 17 px: 15 x 20 tile (lit top 5 + front 15), below it a 5 x 5 tile for small boards and a 13 x 6 slab
    (one slice of the stack, for the line-clear effect). Regions are read by scripts/style.gd."""
    im = np.zeros((34 * len(THEMES), 17 * 8, 4), np.uint8)
    for t, theme in enumerate(THEMES):
        for k, color in enumerate(theme["colors"]):
            m = stack_models.block(color, k)
            y, x = t * 34, k * 17
            fr = m.frame(0.0)[0]
            ys, xs = np.nonzero(fr[..., 3])
            tile = fr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            assert tile.shape[1] == 15 and 17 <= tile.shape[0] <= 20, tile.shape
            im[y + 20 - tile.shape[0]:y + 20, x:x + 15] = tile
            c = np.array(hex_rgb(color))
            mini = im[y + 21:y + 26, x:x + 5]
            mini[:] = (*c, 255)
            mini[0, :, :3] = c * 0.7 + 76
            mini[4, :, :3] = mini[:, 4, :3] = c * 0.5
            slab = im[y + 27:y + 33, x:x + 13]
            slab[..., :3], slab[..., 3] = m.pal[m.c[9]], 255
    out = Image.fromarray(im)
    return out.resize((out.width * BLOCK_UP, out.height * BLOCK_UP), Image.NEAREST)


# ------------------------------------------------------------------ background

def shade(c, k):
    """Lighter (k > 0, towards warm white) or darker (k < 0, towards night purple) version of a colour."""
    return mix(c, (255, 244, 224), k) if k > 0 else mix(c, (13, 8, 30), -k)


def make_background(cfg, up=4):
    """A dojo hall as 270 x 480 pixel art: plank wall, posts and beams, round window, paper screens, lanterns, stone floor.
    The floor starts at 7/12 of the height, where the fighters stand in a match."""
    w, h, fy = 270, 480, 280
    wood, floor, paper = hex_rgb(cfg["wood"]), hex_rgb(cfg["floor"]), hex_rgb(cfg["paper"])
    img = Image.new("RGB", (w, h), wood)
    d = ImageDraw.Draw(img)
    rnd = random.Random(5)
    for x in range(0, w, 15):                                    # planks
        c = shade(wood, rnd.choice((-0.16, -0.1, -0.05, 0.02)))
        d.rectangle((x, 0, x + 14, fy), fill=c)
        d.line((x, 0, x, fy), fill=shade(wood, -0.42))
        for _ in range(7):
            gx, gy = x + rnd.randrange(2, 13), rnd.randrange(fy)
            d.line((gx, gy, gx, gy + rnd.randrange(8, 40)), fill=shade(c, -0.12))
    # round window: sky, sun or moon, hills, bamboo, lattice
    cx, cy, r = 135, 150, 62
    win = vgradient((w, h), None, None, [(0, hex_rgb(cfg["sky"][0])), ((cy - r) / h, hex_rgb(cfg["sky"][0])),
                                         ((cy + r) / h, hex_rgb(cfg["sky"][1])), (1, hex_rgb(cfg["sky"][1]))])
    wd = ImageDraw.Draw(win)
    for _ in range(26 if cfg["id"] == "night" else 0):
        wd.point((rnd.randrange(cx - r, cx + r), rnd.randrange(cy - r, cy + 10)), fill=(220, 226, 255))
    wd.ellipse((cx + 8, cy - 40, cx + 36, cy - 12), fill=hex_rgb(cfg["orb"]))
    hill = hex_rgb(cfg["hill"])
    wd.polygon([(60, 212), (92, 160), (112, 180), (140, 146), (172, 184), (188, 168), (215, 212)], fill=mix(hill, hex_rgb(cfg["sky"][1]), 0.35))
    wd.polygon([(60, 220), (84, 186), (120, 200), (160, 178), (215, 216)], fill=hill)
    for bx, lean in ((88, 3), (98, -2), (180, -4)):              # bamboo
        wd.line((bx, 220, bx + lean, 84), fill=shade(hill, -0.4), width=3)
        for y in range(96, 214, 17):
            wd.line((bx - 2, y, bx + 4, y), fill=shade(hill, 0.2))
            s = 1 if (y // 17) % 2 else -1
            wd.polygon([(bx + lean, y), (bx + lean + s * 14, y + 7), (bx + lean + s * 5, y + 1)], fill=shade(hill, -0.3))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    for k, c in ((6, shade(wood, -0.6)), (5, shade(wood, 0.16)), (1, shade(wood, -0.5))):
        d.ellipse((cx - r - k, cy - r - k, cx + r + k, cy + r + k), fill=c)
    img.paste(win, (0, 0), m)
    for q in (-1, 1):
        d.rectangle((cx + q * 22 - 1, cy - 57, cx + q * 22 + 1, cy + 57), fill=shade(wood, -0.3))
        d.rectangle((cx - 57, cy + q * 22 - 1, cx + 57, cy + q * 22 + 1), fill=shade(wood, -0.3))
    # paper screens in the side bays
    for x0 in (9, 216):
        d.rectangle((x0, 128, x0 + 45, fy - 14), fill=shade(wood, -0.5))
        for qy in range(6):
            for qx in range(3):
                x, y = x0 + 2 + qx * 15, 130 + qy * 23
                d.rectangle((x, y, x + 12, y + 20), fill=shade(paper, -0.2 - 0.05 * qy))
                d.line((x, y, x + 12, y), fill=shade(paper, -0.05))
    # posts and beams
    def beam(x0, y0, x1, y1):
        d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=shade(wood, -0.7))
        d.rectangle((x0, y0, x1, y1), fill=shade(wood, 0.1))
        if x1 - x0 > y1 - y0:
            d.line((x0, y0, x1, y0), fill=shade(wood, 0.28)); d.line((x0, y1, x1, y1), fill=shade(wood, -0.25))
        else:
            d.line((x0, y0, x0, y1), fill=shade(wood, 0.28)); d.line((x1, y0, x1, y1), fill=shade(wood, -0.25))
    for x in (1, 57, 206, 262):
        beam(x, 0, x + 6, fy)
    beam(0, 42, w, 50); beam(0, 112, 57, 116); beam(212, 112, w, 116); beam(0, fy - 12, w, fy)
    for x in (32, 238):                                          # lanterns
        d.line((x, 51, x, 60), fill=shade(wood, -0.7))
        d.rectangle((x - 5, 60, x + 5, 62), fill=(24, 16, 26)); d.rectangle((x - 5, 86, x + 5, 88), fill=(24, 16, 26))
        for y in range(63, 86):
            q = 8 if 65 < y < 83 else 7
            c = (216, 68, 60) if y % 4 else (150, 36, 40)
            d.line((x - q, y, x + q, y), fill=c)
            d.line((x - 2, y, x + 3, y), fill=(255, 190, 110) if y % 4 else (226, 120, 70))
    # stone floor: rows grow towards the viewer, joints fan out from the middle
    rows, y, k = [], fy + 1, 7.0
    while y < h:
        rows.append((int(y), int(y + k))); y += k; k *= 1.22
    for j, (y0, y1) in enumerate(rows):
        for q in range(-9, 10):
            c = shade(floor, rnd.choice((-0.1, -0.05, 0.0, 0.05)) - 0.02 * j)
            f0, f1 = 0.55 + (y0 - fy) / 150, 0.55 + (y1 - fy) / 150
            o = 0.5 * (j % 2)
            xs = [cx + (q + o) * 34 * f0, cx + (q + o + 1) * 34 * f0, cx + (q + o + 1) * 34 * f1, cx + (q + o) * 34 * f1]
            d.polygon([(xs[0], y0), (xs[1], y0), (xs[2], y1), (xs[3], y1)], fill=c, outline=shade(floor, -0.36))
            d.line((xs[0] + 1, y0 + 1, xs[1] - 1, y0 + 1), fill=shade(c, 0.1))
    # window light on the floor, darkness towards the corners, in flat steps
    arr = np.asarray(img).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    light = np.array(hex_rgb(cfg["light"]), float)
    pool = np.clip(1.25 - np.hypot((xx - cx) / 95, (yy - 345) / 48), 0, 1) * (yy > fy)
    glow = sum(np.clip(1 - np.hypot(xx - lx, yy - 74) / 46, 0, 1) for lx in (32, 238)) * (yy <= fy)
    dark = np.clip(np.hypot((xx - cx) / 190, (yy - 215) / 330) - 0.35, 0, 1)
    step = lambda v, n: np.round(v * n) / n
    arr += (light - arr) * (step(pool, 4) * 0.22)[..., None]
    arr += (np.array([255, 150, 80.0]) - arr) * (step(glow, 5) * 0.26)[..., None]
    arr *= (1 - step(dark, 6) * 0.6)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((w * up, h * up), Image.NEAREST)


# ------------------------------------------------------------------ panels and buttons (nine-patches, 2 texels per art pixel)

def nine(px, name):
    os.makedirs(os.path.join(ASSETS, "ui"), exist_ok=True)
    im = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(ASSETS, "ui", name + ".png"), optimize=True)


def bevel(px, light, dark, lip=1):
    """Outline, lit top and left edge, dark right edge and foot; the corner pixels are cut off."""
    n, m = px.shape[:2]
    px[1:-1, 1, :3] = px[1, 1:-1, :3] = light
    px[1:-1, -2, :3] = dark
    px[n - 1 - lip:n - 1, 1:-1, :3] = dark
    px[0, :, :3] = px[-1, :, :3] = px[:, 0, :3] = px[:, -1, :3] = (11, 10, 20)
    for y in (0, -1):
        for x in (0, -1):
            px[y, x, 3] = 0
    return px


def make_ui():
    rng = np.random.default_rng(2)
    def stone(n, base, var):
        px = np.zeros((n, n, 4)); px[..., 3] = 255
        px[..., :3] = np.array(base, float) + (rng.integers(-1, 2, (n, n)) * var)[..., None]
        for _ in range(n // 5):                                  # chips
            y, x = rng.integers(6, n - 8, 2)
            px[y, x:x + 3, :3] -= var * 3; px[y + 1, x:x + 3, :3] += var * 2
        return px
    nine(bevel(stone(48, (40, 34, 56), 1.6), (92, 84, 112), (22, 18, 34), 2), "panel")
    for name, foot in (("stone", 4), ("stone_down", 1)):         # greys: the game multiplies them with the button colour
        nine(bevel(stone(32, (236, 236, 236), 5), (255, 255, 255), (138, 132, 150), foot), name)
    for name, foot in (("wood", 4), ("wood_down", 1)):
        px = np.zeros((32, 32, 4)); px[..., 3] = 255
        grain = np.array([238, 230, 240, 226, 236, 240, 228, 238])[np.arange(32) % 8]
        px[..., :3] = grain[:, None, None]
        for _ in range(9):
            y, x = rng.integers(4, 27), rng.integers(3, 20)
            px[y, x:x + rng.integers(5, 10), :3] = 208
        nine(bevel(px, (255, 255, 255), (138, 128, 140), foot), name)
    for name, foot in (("round", 4), ("round_down", 1)):         # 42 art pixels = the 84 px pad buttons
        n = 42
        yy, xx = np.mgrid[0:n, 0:n]
        r = np.hypot(xx - 20.5, yy - 20.5)
        up = np.hypot(xx - 20.5, yy - 20.5 + foot)
        px = np.zeros((n, n, 4)); px[r <= 21] = (11, 10, 20, 255)
        px[r <= 20] = (138, 132, 150, 255)
        face = (up <= 19.5) & (r <= 20)
        px[face] = (236, 236, 236, 255)
        px[face & (np.hypot(xx - 20.5, yy - 20.5 + foot - 1.6) > 19.2) & (yy < 21)] = (255, 255, 255, 255)
        nine(px, name)
    px = np.zeros((32, 32, 4)); px[..., 3] = 255                 # board: a wooden frame around the dark well
    px[..., :3] = (138, 90, 52)
    px[::3, :, :3] = (122, 78, 44)
    px = bevel(px, (190, 134, 84), (84, 50, 32), 1)
    px[4:-4, 4:-4] = (11, 10, 20, 255); px[5:-5, 5:-5] = (15, 11, 26, 240)
    for y in (1, -4):
        for x in (1, -4):                                        # brass corners
            px[y:y + 3 if y > 0 else y + 3 or None, x:x + 3 if x > 0 else x + 3 or None, :3] = (242, 194, 48)
    nine(px, "board")


# ------------------------------------------------------------------ logo

FONT5 = {"Q": ["###", "#.#", "#.#", "#.#", "#.#", "###", "..#"], "U": ["#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
         "A": ["###", "#.#", "#.#", "###", "#.#", "#.#", "#.#"], "D": ["##.", "#.#", "#.#", "#.#", "#.#", "#.#", "##."],
         "F": ["###", "#..", "#..", "##.", "#..", "#..", "#.."], "I": ["#", "#", "#", "#", "#", "#", "#"],
         "G": ["###", "#..", "#..", "#.#", "#.#", "#.#", "###"], "H": ["#.#", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
         "T": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."]}
LOGO_FRAMES = 7


def make_logo():
    """A hanging wooden sign with block letters as a voxel model, baked in LOGO_FRAMES small turns (the title sways it)."""
    m = stack_models.Model(131, 15, 112, ["8a5a34", "6e4428", "a8743e", "f2c230", "b07d10", "d8443c", "8a2420", "f2c230", "3a2a24", "d8b070"],
                           shadow=False)
    m.box(-62, 62, -3, 0, 6, 98, 1)
    for z in range(6, 99):
        if z % 13 == 0:
            m.box(-62, 62, -3, 0, z, z, 2)
        elif (z * 7) % 13 < 3:
            m.box(-62 + z * 11 % 50, -20 + z * 11 % 60, -1, 0, z, z, 3)
    for z0, z1 in ((4, 8), (96, 100)):
        m.box(-64, 64, -4, 2, z0, z1, 9)
    for s in (-1, 1):
        m.box(s * 60, s * 64, -4, 2, 4, 100, 9)
        m.box(s * 57, s * 64, 2, 3, 4, 10, 8); m.box(s * 57, s * 64, 2, 3, 94, 100, 8)
        m.box(s * 40, s * 42, -2, 0, 100, 111, 10)               # ropes
    def word(text, z0, n, k, main):
        """n = voxels per font pixel across, k = up."""
        width = sum(len(FONT5[c][0]) * n + 4 for c in text) - 4
        x = -(width // 2)
        for c in text:
            for j, row in enumerate(FONT5[c]):
                for i, ch in enumerate(row):
                    if ch == "#":
                        z = z0 + (6 - j) * k
                        m.box(x + i * n, x + i * n + n - 1, 1, 7, z, z + k - 1, main)
            x += len(FONT5[c][0]) * n + 4
    word("QUAD", 53, 8, 6, 4)
    word("FIGHT", 12, 7, 5, 6)
    fr = [m.frame(math.radians((i - LOGO_FRAMES // 2) * 4))[0] for i in range(LOGO_FRAMES)]
    ys, xs = np.nonzero(np.any([f[..., 3] for f in fr], axis=0))
    out = Image.fromarray(np.concatenate([f[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for f in fr], axis=1))
    out = out.resize((out.width * 4, out.height * 4), Image.NEAREST)
    assert out.width <= 4096, out.size
    return out


# ------------------------------------------------------------------ icons

class Icon:
    def __init__(self, size=128, ss=4):
        self.size, self.ss = size, ss
        self.S = size * ss
        self.img = Image.new("L", (self.S, self.S), 0)
        self.d = ImageDraw.Draw(self.img)
        self.w = int(self.S * 0.1)

    def p(self, x, y):
        return (x * self.S, y * self.S)

    def stroke(self, pts, w=None):
        w = w or self.w
        pts = [self.p(*q) for q in pts]
        self.d.line(pts, fill=255, width=w, joint="curve")
        for (x, y) in pts:
            self.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)

    def poly(self, pts, fill=255):
        self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def arc(self, cx, cy, r, a0, a1, w=None):
        w = w or self.w
        S = self.S
        box = ((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S)
        self.d.arc(box, a0, a1, fill=255, width=w)
        for a in (a0, a1):
            x = (cx + (r - w / S / 2) * math.cos(math.radians(a))) * S
            y = (cy + (r - w / S / 2) * math.sin(math.radians(a))) * S
            self.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)

    def rrect(self, x0, y0, x1, y1, r, fill=True, w=None):
        box = (*self.p(x0, y0), *self.p(x1, y1))
        if fill:
            self.d.rounded_rectangle(box, radius=r * self.S, fill=255)
        else:
            self.d.rounded_rectangle(box, radius=r * self.S, outline=255, width=w or self.w)

    def erase_line(self, a, b, w):
        self.d.line((self.p(*a), self.p(*b)), fill=0, width=w)

    def save(self, name):
        """As pixel art: 26 x 26, with a grey lower edge that gives the shape some thickness; 5 texels per pixel."""
        n = 26
        on = np.asarray(self.img.resize((n, n), Image.BOX)) > 90
        px = np.zeros((n, n, 4), np.uint8)
        px[on] = (255, 255, 255, 255)
        foot = on & ~np.vstack([on[1:], np.zeros((1, n), bool)])
        px[foot] = (178, 170, 190, 255)
        Image.fromarray(px).resize((n * 5, n * 5), Image.NEAREST).save(os.path.join(ASSETS, "icons", name + ".png"), optimize=True)


def arrow_head(ic, tip, direction, size=0.16):
    ang = math.atan2(direction[1], direction[0])
    left = (tip[0] - size * math.cos(ang - 0.6), tip[1] - size * math.sin(ang - 0.6))
    right = (tip[0] - size * math.cos(ang + 0.6), tip[1] - size * math.sin(ang + 0.6))
    ic.poly([tip, left, right])
    ic.stroke([tip, left, right, tip], w=int(ic.S * 0.04))


def make_icons():
    ic = Icon(); ic.stroke([(0.62, 0.22), (0.36, 0.5), (0.62, 0.78)], w=int(ic.S * 0.12)); ic.save("left")
    ic = Icon(); ic.stroke([(0.38, 0.22), (0.64, 0.5), (0.38, 0.78)], w=int(ic.S * 0.12)); ic.save("right")
    ic = Icon(); ic.stroke([(0.22, 0.38), (0.5, 0.64), (0.78, 0.38)], w=int(ic.S * 0.12)); ic.save("down")
    ic = Icon(); ic.stroke([(0.22, 0.62), (0.5, 0.36), (0.78, 0.62)], w=int(ic.S * 0.12)); ic.save("up")
    ic = Icon()
    ic.stroke([(0.26, 0.18), (0.5, 0.38), (0.74, 0.18)])
    ic.stroke([(0.26, 0.42), (0.5, 0.62), (0.74, 0.42)])
    ic.stroke([(0.22, 0.82), (0.78, 0.82)])
    ic.save("drop")
    def rot_icon(name, cw):
        ic = Icon()
        cx, cy, r = 0.5, 0.54, 0.3
        a0, a1 = 292, 608  # arc with a gap at the top
        ic.arc(cx, cy, r, a0, a1)
        ang = math.radians(a1 if cw else a0)
        pt = (cx + r * math.cos(ang) - 0.05 * math.cos(ang), cy + r * math.sin(ang) - 0.05 * math.sin(ang))
        tan = (-math.sin(ang), math.cos(ang)) if cw else (math.sin(ang), -math.cos(ang))
        arrow_head(ic, (pt[0] + tan[0] * 0.1, pt[1] + tan[1] * 0.1), tan, 0.2)
        ic.save(name)
    rot_icon("rotate", True)
    rot_icon("rotate_ccw", False)
    rot_icon("retry", False)
    ic = Icon()
    ic.stroke([(0.2, 0.36), (0.72, 0.36)]); arrow_head(ic, (0.84, 0.36), (1, 0), 0.15)
    ic.stroke([(0.8, 0.66), (0.28, 0.66)]); arrow_head(ic, (0.16, 0.66), (-1, 0), 0.15)
    ic.save("hold")
    ic = Icon(); ic.rrect(0.26, 0.22, 0.42, 0.78, 0.04); ic.rrect(0.58, 0.22, 0.74, 0.78, 0.04); ic.save("pause")
    ic = Icon(); ic.poly([(0.32, 0.2), (0.32, 0.8), (0.8, 0.5)]); ic.stroke([(0.32, 0.2), (0.32, 0.8), (0.8, 0.5), (0.32, 0.2)], w=int(ic.S * 0.06)); ic.save("play")

    def speaker(ic):
        ic.poly([(0.14, 0.4), (0.3, 0.4), (0.5, 0.2), (0.5, 0.8), (0.3, 0.6), (0.14, 0.6)])
        ic.stroke([(0.14, 0.4), (0.14, 0.6)], w=int(ic.S * 0.05))
    ic = Icon(); speaker(ic); ic.arc(0.5, 0.5, 0.17, -50, 50, w=int(ic.S * 0.07)); ic.arc(0.5, 0.5, 0.32, -50, 50, w=int(ic.S * 0.07)); ic.save("sound_on")
    ic = Icon(); speaker(ic); ic.stroke([(0.62, 0.38), (0.86, 0.62)], w=int(ic.S * 0.07)); ic.stroke([(0.86, 0.38), (0.62, 0.62)], w=int(ic.S * 0.07)); ic.save("sound_off")

    def note(ic):
        ic.d.ellipse((*ic.p(0.18, 0.62), *ic.p(0.4, 0.82)), fill=255)
        ic.d.ellipse((*ic.p(0.56, 0.54), *ic.p(0.78, 0.74)), fill=255)
        ic.stroke([(0.37, 0.72), (0.37, 0.24)], w=int(ic.S * 0.07))
        ic.stroke([(0.75, 0.64), (0.75, 0.16)], w=int(ic.S * 0.07))
        ic.poly([(0.34, 0.2), (0.78, 0.1), (0.78, 0.24), (0.34, 0.34)])
    ic = Icon(); note(ic); ic.save("music_on")
    ic = Icon(); note(ic); ic.erase_line((0.1, 0.1), (0.9, 0.9), int(ic.S * 0.16)); ic.stroke([(0.14, 0.14), (0.86, 0.86)], w=int(ic.S * 0.07)); ic.save("music_off")

    ic = Icon()
    ic.d.pieslice((*ic.p(0.26, -0.06), *ic.p(0.74, 0.62)), 0, 180, fill=255)
    ic.rrect(0.26, 0.16, 0.74, 0.3, 0.0)
    ic.arc(0.27, 0.3, 0.12, 90, 270, w=int(ic.S * 0.06))
    ic.arc(0.73, 0.3, 0.12, -90, 90, w=int(ic.S * 0.06))
    ic.rrect(0.45, 0.58, 0.55, 0.74, 0.0)
    ic.rrect(0.3, 0.74, 0.7, 0.86, 0.03)
    ic.save("trophy")
    ic = Icon()
    ic.stroke([(0.16, 0.5), (0.5, 0.2), (0.84, 0.5)])
    ic.stroke([(0.26, 0.44), (0.26, 0.82), (0.74, 0.82), (0.74, 0.44)])
    ic.rrect(0.43, 0.6, 0.57, 0.82, 0.02)
    ic.save("home")

    # Settings gear: 8 teeth around a ring with a hole.
    ic = Icon()
    pts = []
    for i in range(8):
        a0 = i * 45.0
        for da, r in [(-13, 0.31), (-9, 0.42), (9, 0.42), (13, 0.31)]:
            ang = math.radians(a0 + da)
            pts.append((0.5 + r * math.cos(ang), 0.5 + r * math.sin(ang)))
    ic.poly(pts)
    ic.d.ellipse((*ic.p(0.5 - 0.31, 0.5 - 0.31), *ic.p(0.5 + 0.31, 0.5 + 0.31)), fill=255)
    ic.d.ellipse((*ic.p(0.5 - 0.14, 0.5 - 0.14), *ic.p(0.5 + 0.14, 0.5 + 0.14)), fill=0)
    ic.save("gear")

    # Crossed swords (VS mode)
    ic = Icon()
    for sx in (1, -1):
        a = (0.5 - sx * 0.3, 0.14)
        b = (0.5 + sx * 0.3, 0.80)
        ic.stroke([a, b], w=int(ic.S * 0.085))
        # cross guard near the grip
        gx, gy = 0.5 + sx * 0.19, 0.60
        dx, dy = 0.10 * sx, 0.04
        ic.stroke([(gx - dx, gy + dy * 0.2 - 0.05), (gx + dx, gy + dy * 0.2 + 0.05)], w=int(ic.S * 0.07))
        ic.d.ellipse((*ic.p(b[0] - 0.045, b[1] - 0.03), *ic.p(b[0] + 0.045, b[1] + 0.06)), fill=255)
    ic.save("swords")
    make_fullscreen_icons()


def make_app_icon():
    """App icon (window / .exe / .app): blocks in a wooden frame.
    Writes assets/icon_1024.png, assets/icon.ico (16-256), assets/icon.icns and assets/pwa_144|180|512.png."""
    n = 64
    px = np.zeros((n, n, 4)); px[..., 3] = 255
    px[..., :3] = (110, 70, 44)
    px[::8, :, :3] = (78, 48, 34)
    px = bevel(px, (190, 134, 84), (70, 42, 30), 2)
    px[6:-6, 6:-6, :3] = (15, 11, 26)
    base = Image.fromarray(px.astype(np.uint8))
    sheet = make_blocks()
    layout = {(0, 2): 5, (1, 2): 2, (2, 2): 0, (1, 1): 2, (2, 1): 3, (0, 0): 1, (1, 0): 1, (2, 0): 1}
    for (cx, cy), k in layout.items():                           # bottom row first: a block covers the lid of the one below
        x = k * 17 * BLOCK_UP
        t = sheet.crop((x, 0, x + 15 * BLOCK_UP, 20 * BLOCK_UP)).resize((15, 20), Image.NEAREST)
        base.alpha_composite(t, (10 + cx * 15, 7 + cy * 15))
    base = base.resize((1024, 1024), Image.NEAREST)
    base.save(os.path.join(ASSETS, "icon_1024.png"))
    base.save(os.path.join(ASSETS, "icon.ico"),
              sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    base.save(os.path.join(ASSETS, "icon.icns"))
    # home-screen / PWA icons (the web export's manifest and apple-touch-icon)
    for n in (144, 180, 512):
        base.resize((n, n), Image.LANCZOS).save(os.path.join(ASSETS, f"pwa_{n}.png"))


def make_fullscreen_icons():
    for name, out in (("fullscreen", False), ("fullscreen_exit", True)):
        ic = Icon()
        a, b = (0.38, 0.62) if out else (0.2, 0.8)  # corners sit near the edges, or pulled in to the middle
        w = int(ic.S * 0.09)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cx, cy = (a if sx < 0 else 1 - a), (a if sy < 0 else 1 - a)
            ix, iy = (sx if out else -sx), (sy if out else -sy)  # arms point away from the middle, or toward it when exiting
            ic.stroke([(cx + ix * 0.17, cy), (cx, cy), (cx, cy + iy * 0.17)], w=w)
        ic.save(name)


def make_knob():
    n = 13
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - 6, yy - 6)
    px = np.zeros((n, n, 4), np.uint8)
    px[r <= 6.4] = (11, 10, 20, 255); px[r <= 5.4] = (176, 125, 16, 255)
    px[(r <= 5.4) & (yy < 9)] = (242, 194, 48, 255); px[(r <= 5.4) & (r > 4.2) & (yy < 5)] = (255, 236, 150, 255)
    Image.fromarray(px).resize((n * 4, n * 4), Image.NEAREST).save(os.path.join(ASSETS, "icons", "knob.png"))


def main():
    import json
    import glob
    for d in ("blocks", "icons", "fonts"):
        os.makedirs(os.path.join(ASSETS, d), exist_ok=True)
    for old in glob.glob(os.path.join(ASSETS, "blocks", "*.png")):
        os.remove(old)
    make_blocks().save(os.path.join(ASSETS, "blocks", "blocks.png"))
    for bg in BACKGROUNDS:
        make_background(bg).quantize(256, dither=Image.Dither.NONE).save(os.path.join(ASSETS, f"bg_{bg['id']}.png"), optimize=True)
    make_logo().save(os.path.join(ASSETS, "logo.png"))
    make_ui()
    make_icons()
    make_knob()
    make_app_icon()
    with open(os.path.join(ASSETS, "themes.json"), "w") as f:
        json.dump({"themes": THEMES,
                   "backgrounds": [{"id": b["id"], "name": b["name"]} for b in BACKGROUNDS]},
                  f, indent=1)
    print("assets written to", ASSETS)


if __name__ == "__main__":
    main()
