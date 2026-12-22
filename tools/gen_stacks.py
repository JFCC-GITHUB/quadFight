#!/usr/bin/env python3
"""Sprite-stack fighters and voxel blocks for the style lab (lab/), baked at build time.

Usage:  python3 tools/gen_stacks.py      (needs Pillow + numpy)
A fighter is a voxel model written as code (x across, +y = front, z up). Every pose is baked into 48 rotations seen from
40 degrees above, so in the game a whole fighter is ONE textured quad. Same technique as html5Ninja's stack_lab (after
RayFernando1337/sprite-stack-kit, MIT; no code copied from the kit).
Writes lab/art/<id>.png (columns = angles, rows = POSES), <id>_slices.png (the break-apart effect), blocks.png, stacks.json.
"""
import json
import math
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "art")
ANGLES, ELEV = 48, math.radians(40)
W, L, H = 31, 31, 44   # same grid for every fighter, so they share one frame size
POSES = ["idle", "breathe", "walk_a", "walk_b", "attack", "hurt", "win"]
OUTLINE = (11, 10, 20)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


class Model:
    def __init__(self):
        z, y, x = np.mgrid[0:H, 0:L, 0:W]
        self.x, self.y, self.z = x - W // 2, y - L // 2, z
        self.on = np.zeros((H, L, W), bool)
        self.col = np.zeros((H, L, W, 3))

    def paint(self, mask, c):
        self.on |= mask
        self.col[mask] = rgb(c)

    def box(self, x0, x1, y0, y1, z0, z1, c):
        x0, x1 = min(x0, x1), max(x0, x1)
        self.paint((self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1) & (self.z >= z0) & (self.z <= z1), c)

    def ell(self, cx, cy, cz, rx, ry, rz, c, only=None):
        m = ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 + ((self.z - cz) / rz) ** 2 <= 1.0
        self.paint(m if only is None else m & only, c)

    def limb(self, a, b, r, c):
        """A round bar from a to b."""
        a, d = np.array(a, float), np.subtract(b, a).astype(float)
        p = np.stack([self.x, self.y, self.z], -1) - a
        t = np.clip((p @ d) / max(d @ d, 1e-6), 0, 1)[..., None]
        self.paint(((p - t * d) ** 2).sum(-1) <= r * r, c)

    def lean(self, k):
        """Shears the figure forwards (+) or backwards (-)."""
        for z in range(H):
            s = round(z * k)
            self.on[z], self.col[z] = np.roll(self.on[z], s, 0), np.roll(self.col[z], s, 0)

    def recolor(self, mask, c):
        """Paints only cells that are already solid (details on a surface)."""
        self.paint(mask & self.on, c)


# ------------------------------------------------------------------ poses

def hands(pose, tw, tz):
    """Hand positions (-x, +x) for a torso of half width tw whose shoulders are at height tz."""
    o = {"walk_a": 3, "walk_b": -3}.get(pose, 0)
    if pose == "attack":
        return (-tw + 1, 7, tz - 2), (tw + 2, -3, tz - 5)   # the arm nearer to the viewer
    if pose == "hurt":
        return (-tw - 4, 3, tz + 1), (tw + 4, 3, tz + 1)
    if pose == "win":
        return (-tw - 3, 1, tz + 9), (tw + 3, 1, tz + 9)
    return (-tw - 2, 1 + o, tz - 7), (tw + 2, 1 - o, tz - 7)


def legs(m, pose, hip, spread, r, pants, boots):
    o = {"walk_a": 3, "walk_b": -3, "attack": 2, "hurt": -1}.get(pose, 0)
    for s in (-1, 1):
        foot = s * o
        m.limb((s * spread, 0, hip), (s * spread, foot, 2), r, pants)
        m.box(s * spread - 1, s * spread + 1, foot - 2, foot + 3, 0, 2, boots)


def eyes(m, x0, x1, front, z0, z1, c):
    """Two cells deep: a one-cell face can fall between two pixel rows."""
    for s in (-1, 1):
        m.box(s * x0, s * x1, front - 1, front, z0, z1, c)


# ------------------------------------------------------------------ fighters

def blaze(pose, dz):
    """Fire ninja: flame hair, red mask, burning fist."""
    m = Model()
    legs(m, pose, 9, 3, 2.2, "4a2430", "1c1420")
    t = 18 - dz
    lh, rh = hands(pose, 5, t)
    for x, h in ((-6, lh), (6, rh)):
        m.limb((x, 0, t - 1), h, 1.9, "57283a")
    m.ell(0, 0, t - 5, 6.4, 4.4, 8, "57283a", m.z >= 8)
    zig = (np.abs((m.x + 40) % 4 - 2) + t - 6 == m.z) & (m.y >= 2)
    m.recolor(zig, "ff7a2a")
    m.box(-5, 5, -3, 3, 9, 10, "ff9a2a")
    c = t + 7                                               # head centre
    m.ell(0, 0, c, 6.4, 6, 6.6, "e0a070")
    m.recolor((m.z <= c - 2) & (m.z >= t + 1), "b8202e")     # mask over the mouth
    m.recolor((m.y <= -1) & (m.z >= t + 1), "c23a1c")
    eyes(m, 2, 3, 6, c - 1, c + 1, "1a0c14")
    m.ell(0, 0, c + 4, 6.6, 6.0, 1.3, "7a1622")              # headband
    m.box(-1, 1, 5, 6, c + 4, c + 5, "aab6c6")
    for x, y, h, lx, ly in ((0, 0, 8, 0, 0), (-3, -1, 8, -3, -1), (3, -1, 8, 3, -1), (0, -4, 7, 0, -5), (-5, -3, 4, -5, -3), (5, -3, 4, 5, -3)):
        for k in range(h + 1):                              # flame spikes, red roots to yellow tips
            r = 3.4 * (1 - k / (h + 1)) + 0.4
            f = k / h
            m.ell(x + lx * f, y + ly * f, c + 4 + k, r, r, 0.9, "ff5a1c" if f < 0.35 else "ff9a24" if f < 0.7 else "ffe04a")
    m.ell(0, 0, t, 5.6, 4.8, 1.6, "d8293a")                  # scarf, its tail behind
    m.limb((0, -4, t), (-3, -9, t - 3), 1.5, "d8293a")
    m.ell(*rh, 2.2, 2.2, 2.2, "e0a070")
    hx, hy, hz = lh
    m.ell(hx, hy, hz, 3.4, 3.4, 3.2, "ff5a1c")
    m.ell(hx, hy, hz + 2, 2.7, 2.7, 3, "ff9a24")
    m.ell(hx, hy, hz + 4, 1.6, 1.6, 2.6, "ffe04a")
    return m


def ironpaw(pose, dz):
    """Bear in plate armour with steel claws."""
    m = Model()
    legs(m, pose, 9, 4, 2.9, "7a4424", "4e2a18")
    t = 19 - dz
    lh, rh = hands(pose, 7, t)
    for x, h in ((-8, lh), (8, rh)):
        m.limb((x, 0, t - 2), h, 2.7, "a8622e")
    m.ell(0, 0, t - 6, 8.6, 6.2, 8.5, "a8622e", m.z >= 7)
    m.recolor((m.z >= 10) & (m.z <= t - 1) & (np.abs(m.x) <= 8) & (np.abs(m.y) >= 2), "93a3b8")   # breastplate
    m.recolor((m.z == t - 6) & (np.abs(m.y) >= 2) & (np.abs(m.x) <= 8), "5b6880")
    m.recolor((m.x == 0) & (m.y >= 2) & (m.z >= 11) & (m.z <= t - 1), "5b6880")
    m.box(-7, 7, -5, 5, 8, 9, "8c2430")
    m.box(-1, 1, 5, 6, 8, 10, "f2c230")
    for s in (-1, 1):
        m.ell(s * 8, 0, t - 1, 3.4, 3.6, 2.8, "b9c6d6")      # pauldrons
    c = t + 7
    for s in (-1, 1):
        m.ell(s * 6, -1, c + 7, 2.8, 1.9, 2.8, "a8622e")
        m.ell(s * 6, 0, c + 7, 1.5, 1.5, 1.6, "e59a86")
    m.ell(0, 0, c, 8, 7, 7.2, "b8703a")
    m.ell(0, 6, c - 3, 3.8, 3.6, 2.8, "e8bd84")              # snout
    m.box(-1, 1, 8, 9, c - 2, c - 1, "2a1620")
    m.box(-2, 2, 8, 9, c - 5, c - 5, "7a4424")
    eyes(m, 3, 5, 6, c - 1, c + 1, "ffd34d")
    eyes(m, 3, 4, 6, c - 1, c, "1c1018")
    for s in (-1, 1):
        m.box(s * 2, s * 5, 5, 6, c + 2, c + 2, "5e3218")    # angry brows
    for x in (-5, -3):                                      # scar
        m.recolor((m.x == x) & (m.y >= 1) & (m.z >= c + 3), "e2523c")
    for h in (lh, rh):
        m.ell(*h, 3, 3, 3, "8a4e26")
        for k in (-2, 0, 2):
            up = pose == "win"
            m.limb((h[0] + k, h[1] + 2, h[2]), (h[0] + k, h[1] + (3 if up else 4), h[2] + (5 if up else -1)), 0.7, "e6eef6")
    return m


def titan(pose, dz):
    """Stone golem: moss, crystals, huge fists."""
    m = Model()
    legs(m, pose, 9, 4, 3.2, "6d6350", "504838")
    t = 20 - dz
    lh, rh = hands(pose, 7, t)
    for x, h in ((-9, lh), (9, rh)):
        m.limb((x, 0, t - 3), h, 2.6, "857a62")
    m.box(-8, 8, -5, 5, 10, t, "766c56")
    m.box(-6, 6, -4, 4, 7, 10, "6d6350")
    rng = np.random.default_rng(4)
    m.recolor(rng.random((H, L, W)) < 0.10, "7a6f58")        # rough stone
    for s in (-1, 1):
        m.box(s * 7, s * 12, -4, 4, t - 4, t + 2, "9c9174")   # shoulders
    m.box(-12, -7, -4, 4, t + 2, t + 2, "5fae3a")
    for x, y, h in ((-9, 0, 6), (-11, -2, 4), (-8, 2, 3)):
        m.limb((x, y, t + 2), (x - 1, y, t + 2 + h), 1.1, "9cf04a")
    m.ell(0, 5, t - 6, 2.4, 2, 3.4, "6ee83a")                # heart crystal
    m.ell(0, 6, t - 5, 1.1, 1.4, 1.4, "e4ffc0")
    c = t + 2
    m.box(-6, 6, -5, 5, c, c + 11, "b0a484")
    m.recolor(rng.random((H, L, W)) < 0.05, "7a6f58")
    m.box(-6, 6, 5, 6, c + 7, c + 8, "857a62")               # brow
    m.box(-6, 6, 4, 5, c + 3, c + 6, "221e1a")
    eyes(m, 2, 4, 5, c + 4, c + 6, "c8ff3a")
    m.box(-5, 5, 5, 6, c, c + 2, "9c9174")                   # jaw
    for s in (-1, 1):
        m.box(s * 4, s * 4, 5, 6, c + 2, c + 4, "f4f0dc")
    m.ell(0, 0, c + 11, 7, 6.2, 3.4, "4f9a34")               # moss
    m.recolor((rng.random((H, L, W)) < 0.25) & (m.z >= c + 11), "86d048")
    for h in (lh, rh):
        x, y, z = (round(v) for v in h)
        m.box(x - 3, x + 3, y - 3, y + 3, z - 4, z + 2, "9c9174")
        m.box(x - 3, x + 3, y + 3, y + 3, z - 1, z - 1, "6d6350")
    return m


FIGHTERS = {"blaze": blaze, "ironpaw": ironpaw, "titan": titan}


def build(fn, pose):
    m = fn(pose, 1 if pose in ("breathe", "hurt") else 0)
    m.lean({"attack": 0.13, "hurt": -0.14}.get(pose, 0))
    return m


# ------------------------------------------------------------------ baking

R = math.ceil(math.hypot(W, L) / 2)
SE, CE = math.sin(ELEV), math.cos(ELEV)
FW, FH = 2 * R + 3, math.ceil(2 * R * SE + H * CE) + 4
PX, PY = R + 1.5, FH - 2 - R * SE   # the ground point under the figure


def pad(on, dz, dy, dx):
    """`on` shifted by one cell: is the neighbour in that direction solid?"""
    p = np.pad(on, 1)
    return p[1 + dz:1 + dz + H, 1 + dy:1 + dy + L, 1 + dx:1 + dx + W]


def bake(m, a):
    """One rotation: slices bottom to top, inverse mapped (no holes), three flat tones, then outline and shadow."""
    ct, st = math.cos(a), math.sin(a)
    nx = (~pad(m.on, 0, 0, 1)).astype(int) - ~pad(m.on, 0, 0, -1)
    ny = (~pad(m.on, 0, 1, 0)).astype(int) - ~pad(m.on, 0, -1, 0)
    lit = -0.7 * (nx * ct - ny * st) + 0.7 * (nx * st + ny * ct)
    tone = np.where((lit > -0.1)[..., None], m.col, lerp(m.col, (13, 8, 41), 0.4))
    tone = np.where(pad(m.on, 1, 0, 0)[..., None], tone, lerp(m.col, (255, 255, 255), 0.2))
    img = np.zeros((FH, FW, 4), np.uint8)
    py, px = np.mgrid[0:FH, 0:FW]
    dx = px + 0.5 - PX
    for z in range(H):
        if not m.on[z].any():
            continue
        dy = (py + 0.5 - (PY - z * CE)) / SE
        i = np.floor(ct * dx + st * dy + W / 2).astype(int)
        k = np.floor(-st * dx + ct * dy + L / 2).astype(int)
        ok = (i >= 0) & (k >= 0) & (i < W) & (k < L)
        ok[ok] = m.on[z][k[ok], i[ok]]
        img[ok, :3] = tone[z][k[ok], i[ok]]
        img[ok, 3] = 255
    s = np.pad(img[..., 3] > 0, 1)
    edge = (s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]) & ~s[1:-1, 1:-1]
    img[edge] = (*OUTLINE, 255)
    img[(img[..., 3] == 0) & (np.hypot(dx, (py + 0.5 - PY) / SE) < 11)] = (0, 0, 0, 76)
    return img


# ------------------------------------------------------------------ blocks

# I O T S Z J L + garbage: colour and an emblem carved into the front, so kinds differ by shape too, not only by colour.
BLOCKS = [
    ("35b8d8", ["...#...", "..###..", "...#...", "...#...", "...#...", "..###..", "...#..."]),
    ("eebb34", [".......", ".#####.", ".#...#.", ".#.#.#.", ".#...#.", ".#####.", "......."]),
    ("9a55d0", ["...#...", "...#...", "..###..", "###.###", "..###..", "...#...", "...#..."]),
    ("58b848", [".....##", "...####", "..####.", ".####..", ".###...", ".#.....", "#......"]),
    ("dc4438", ["...#...", "..##...", "..###..", ".#####.", ".##.##.", ".#...#.", "..###.."]),
    ("4468d0", ["..###..", ".##....", "##.....", "##.....", "##.....", ".##....", "..###.."]),
    ("ea8232", ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"]),
    ("7d7a8c", ["..#....", "..##...", "...#.#.", "...###.", "..#....", ".##....", ".#....."]),
]
BW, BCAP = 15, 4   # a block is 15 x 15 with a 4 px lit top that shows only when nothing lies on it


def make_block(color, emblem):
    c = rgb(color)
    light, dark, deep = lerp(c, (255, 255, 255), 0.45), lerp(c, (13, 8, 41), 0.28), lerp(c, (13, 8, 41), 0.5)
    b = np.zeros((BW + BCAP, BW, 4), np.uint8)
    b[..., :3], b[..., 3] = OUTLINE, 255
    b[1:BCAP, 1:-1, :3] = light
    f = b[BCAP:, :, :3]
    f[0:-1, 1:-1] = c
    f[0, 1:-1] = lerp(c, (255, 255, 255), 0.22)
    f[1:-1, 1] = lerp(c, (255, 255, 255), 0.22)
    f[1:-1, -2] = dark
    f[-3:-1, 1:-1] = dark                                   # the slices of the stack show at the foot
    f[-2, 1:-1] = deep
    e = np.array([[ch == "#" for ch in row] for row in emblem])
    f[3:10, 4:11][e] = deep
    lip = np.zeros_like(e)
    lip[1:] = e[:-1] & ~e[1:]
    f[3:10, 4:11][lip] = lerp(c, (255, 255, 255), 0.3)      # light catches the lower edge of the carving
    return b


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in FIGHTERS.items():
        atlas = np.zeros((FH * len(POSES), FW * ANGLES, 4), np.uint8)
        for p, pose in enumerate(POSES):
            m = build(fn, pose)
            rim = m.on[-1].any() or m.on[:, [0, -1]].any() or m.on[:, :, [0, -1]].any()
            assert m.on[0].any() and not rim, f"{name}/{pose} is cut off by the grid"
            for a in range(ANGLES):
                atlas[p * FH:(p + 1) * FH, a * FW:(a + 1) * FW] = bake(m, math.tau * a / ANGLES)
            if p == 0:
                s = np.concatenate([m.col, m.on[..., None] * 255.0], -1)
                Image.fromarray(np.hstack(list(s)).astype(np.uint8), "RGBA").save(f"{OUT}/{name}_slices.png", optimize=True)
        assert max(atlas.shape[:2]) <= 4096   # largest texture every phone accepts
        Image.fromarray(atlas, "RGBA").save(f"{OUT}/{name}.png", optimize=True)
        print(name, atlas.shape[1], "x", atlas.shape[0], os.path.getsize(f"{OUT}/{name}.png") // 1024, "KB")
    sheet = np.hstack([np.pad(make_block(*b), ((0, 0), (0, 1), (0, 0))) for b in BLOCKS])
    im = Image.fromarray(sheet, "RGBA")
    im.save(f"{OUT}/blocks.png", optimize=True)
    with open(f"{OUT}/stacks.json", "w") as f:
        json.dump({"angles": ANGLES, "elev": 40, "w": W, "l": L, "h": H, "fw": FW, "fh": FH, "px": PX, "py": PY,
                   "poses": POSES, "fighters": list(FIGHTERS), "bw": BW, "bcap": BCAP}, f, indent=1)


if __name__ == "__main__":
    main()
