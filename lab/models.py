"""Sample cast and blocks for the redesign. Poses: stand, walk left, walk right, cast (arms up), hit (leaning back)."""
import numpy as np

from stack import Model

POSES = ["stand", "walk1", "walk2", "cast", "hit"]
STEP = {"walk1": 1, "walk2": -1}


def body(m, pose, lh, tz, tw, td, pants, boots, suit, sleeve, glove, arm=2):
    p = STEP.get(pose, 0)
    for s in (-1, 1):
        o = s * p * 2
        m.box(s, s * (tw - 1), o - 1, o + 1, 0, lh, pants)
        m.box(s, s * (tw - 1), o - 1, o + 2, 0, 1, boots)
        x0, x1 = s * (tw + 1), s * (tw + arm)
        if pose == "cast":                       # both arms thrust forward
            m.box(x0, x1, -1, 6, tz - 4, tz - 1, sleeve)
            m.box(x0, x1, 6, 9, tz - 5, tz - 1, glove)
        elif pose == "hit":
            m.box(x0, s * (tw + arm + 2), -1, 1, tz - 3, tz, sleeve)
            m.box(s * (tw + arm + 1), s * (tw + arm + 3), -1, 1, tz - 3, tz, glove)
        else:
            m.box(x0, x1, -s * p * 2 - 1, -s * p * 2 + 1, tz - 7, tz, sleeve)
            m.box(x0, x1, -s * p * 2 - 1, -s * p * 2 + 1, tz - 9, tz - 7, glove)
    m.box(-tw, tw, -td, td, lh + 1, tz, suit)


def lean(m, pose):
    """The hit pose tips the whole figure backwards, the cast pose a little forwards."""
    for z in range(m.h):
        n = round(z * {"hit": -0.13, "cast": 0.07}.get(pose, 0))
        m.c[z] = np.roll(m.c[z], n, axis=0)
        m.c[z][slice(0, n) if n > 0 else slice(m.l + n, m.l)] = 0
    return m


def face(m, hw, f, z0, z1, c, eyes, ez, eye):
    m.box(1 - hw, hw - 1, f - 1, f, z0, z1, c)
    for s in (-1, 1):
        m.box(s * hw, s * hw, f - 2, f - 1, z0, z1, c)
        m.box(s * eyes[0], s * eyes[1], f - 1, f, ez[0], ez[1], eye)


def bastion(pose):   # blue plate knight, red plume, gold crest, sword on the back
    m = Model(25, 21, 42, ["6a88c8", "2e468c", "b4c8ee", "ffd450", "38d0ff", "10142c", "ee5a48", "58d0ff", "946238"])
    body(m, pose, 7, 18, 5, 3, 2, 1, 1, 3, 1, 3)
    m.box(-5, 5, -3, 3, 8, 9, 4)
    m.box(-3, 3, 4, 4, 11, 17, 3)
    m.box(-1, 1, 4, 5, 13, 15, 8)
    for s in (-1, 1):
        m.box(s * 6, s * 9, -3, 3, 17, 21, 1, 1)
        m.box(s * 6, s * 9, -3, 3, 17, 17, 4, 1)
    m.box(-6, 6, -6, 6, 20, 32, 1, 2)
    m.box(-5, 5, -5, 5, 33, 33, 3, 2)
    face(m, 6, 6, 25, 28, 6, (2, 4), (26, 27), 5)
    m.box(0, 0, 6, 7, 20, 32, 4)
    for t in range(9):
        m.box(0, 0, 4 - t, 4 - t, 33, 37 - abs(t - 5) // 2, 7)
        m.box(-1, 1, -4 - t // 2, -4 - t // 2, 35 - t, 37 - t, 7)
    for t in range(24):
        m.box(9 - t * 17 // 24, 10 - t * 17 // 24, -5, -5, 29 - t, 30 - t, 9 if t < 4 else 4 if t < 6 else 3)
    return lean(m, pose)


def blaze(pose):   # fire ninja: flame hair, red mask, burning hands when casting
    m = Model(23, 21, 42, ["463a58", "2c2440", "b8303e", "ffd24a", "ff7a2a", "c8281a", "f0c39a", "fffbd0", "14141f"])
    fire = pose == "cast"
    body(m, pose, 7, 17, 4, 2, 2, 3, 1, 1, 4 if fire else 7)
    m.box(-4, 4, -2, 2, 8, 9, 3)
    m.box(2, 3, 3, 3, 3, 8, 3)
    for x in range(-4, 5):
        m.box(x, x, 3, 3, 13 + abs(x) % 3, 13 + abs(x) % 3, 5)
    m.box(-5, 5, -5, 5, 19, 28, 7, 2)
    m.box(-5, 5, -1, 5, 19, 22, 3, 2)
    face(m, 5, 5, 23, 25, 7, (2, 3), (23, 24), 9)
    m.box(-6, 6, -6, 6, 26, 27, 3, 2)
    m.box(-1, 1, 6, 6, 26, 27, 4)
    m.box(-4, 4, -3, 3, 17, 18, 3, 1)
    for x in range(-5, 6):                       # flames: higher in the middle, ragged, swept back
        for y in range(-7, 5):
            if abs(x) + max(0, abs(y + 1) - 4) > 6:
                continue
            top = 28 + max(0, 8 - abs(x) - abs(y + 1) // 2) + (x * 3 + y * 5) % 4
            m.box(x, x, y, y, 24 if y < -4 else 28, top, 6)
            m.box(x, x, y, y, 28, top - 2, 5)
            if abs(x) < 3:
                m.box(x, x, y, y, 28, top - 5, 4)
    if fire:
        for s in (-1, 1):
            m.box(s * 4, s * 8, 4, 9, 11, 17, 5, 1)
            m.box(s * 5, s * 7, 5, 8, 18, 20, 4)
            m.box(s * 5, s * 7, 8, 9, 12, 16, 8)
    return lean(m, pose)


def ironpaw(pose):   # brown bear in iron plates, steel claws
    m = Model(27, 21, 40, ["9a5e34", "623c28", "d8a870", "b6c8dc", "7486a8", "15101c", "ffb02a", "ee5a48", "f4fbff"])
    body(m, pose, 6, 18, 6, 4, 2, 1, 1, 1, 2, 4)
    m.box(-4, 4, 4, 5, 8, 17, 4, 1)
    m.box(0, 0, 5, 5, 8, 17, 5)
    m.box(-6, 6, -4, 4, 7, 8, 2)
    m.box(-1, 1, 5, 5, 7, 8, 7)
    for s in (-1, 1):
        m.box(s * 7, s * 11, -3, 3, 16, 20, 4, 1)
        m.box(s * 9, s * 9, -1, 1, 21, 22, 9)
        if pose == "cast":
            for c in (7, 9):
                m.box(s * c, s * c, 9, 10, 12, 20, 9)
        elif pose != "hit":
            o = -s * STEP.get(pose, 0) * 2
            for c in (7, 9):
                m.box(s * c, s * c, o + 2, o + 2, 6, 11, 9)
        m.box(s * 4, s * 7, -1, 1, 31, 37, 1, 1)
        m.box(s * 5, s * 6, 0, 1, 33, 36, 3)
    m.box(-7, 7, -6, 6, 19, 32, 1, 3)
    m.box(-3, 3, 6, 9, 20, 25, 3, 1)
    m.box(-1, 1, 9, 10, 24, 25, 6)
    m.box(-2, 2, 9, 9, 21, 21, 6)
    for s in (-1, 1):
        m.box(s * 3, s * 4, 5, 6, 26, 28, 6)
        m.box(s * 3, s * 3, 6, 6, 27, 28, 7)
    m.box(4, 4, 5, 6, 29, 31, 8)
    return lean(m, pose)


def maskcat(pose):   # white cat thief: purple mask and cape, gold bell, long tail
    m = Model(23, 25, 40, ["ece8f8", "7a3cb0", "4a2070", "f2a0a0", "b8f040", "ffd450", "15101c", "c4b8dc"])
    body(m, pose, 7, 16, 4, 2, 3, 1, 2, 2, 1)
    p = STEP.get(pose, 0)
    for z in range(3, 18):                       # cape widens to the ground and swings with the step
        m.box(-5 - (17 - z) // 5, 5 + (17 - z) // 5, -4 - (17 - z) // 4, -3 - (17 - z) // 4, z, z, 3 if z < 5 else 2)
    for t in range(12):
        m.box(p + t // 4, p + 1 + t // 4, -5 - min(t, 6), -4 - min(t, 6), 5 + t, 7 + t, 1 if t < 9 else 2)
    m.box(-5, 5, -3, 3, 16, 17, 2, 1)
    m.box(-1, 1, 3, 4, 15, 17, 6)
    m.box(-6, 6, -5, 5, 18, 29, 1, 2)
    face(m, 6, 5, 23, 26, 2, (2, 4), (24, 25), 5)
    for s in (-1, 1):
        m.box(s * 3, s * 3, 5, 5, 24, 25, 7)
        m.box(s * 6, s * 6, -5, 3, 24, 25, 2)
        for t in range(6):                       # ears
            m.box(s * (2 + t // 2), s * (6 - t // 3), -2, 1, 30 + t, 30 + t, 1)
            m.box(s * (3 + t // 2), s * (5 - t // 3), 1, 1, 30 + t, 30 + t, 4)
        m.box(s * 7, s * 8, 4, 4, 21, 21, 8)
    m.box(-2, 2, 5, 6, 19, 21, 1)
    m.box(0, 0, 6, 7, 21, 21, 4)
    return lean(m, pose)


FIGHTERS = {"bastion": bastion, "blaze": blaze, "ironpaw": ironpaw, "maskcat": maskcat}

# I O T S Z J L garbage
COLORS = ["4fb4dc", "f2c230", "a45cc8", "6cb844", "d8443c", "4668c0", "ee8428", "7c8496"]
# 7x7 mark carved into the front of each kind, so kinds differ by shape as well as colour
MARKS = [
    ["...#...", "...#...", "...#...", "...#...", "...#...", "...#...", "...#..."],
    ["#######", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "#######"],
    ["...#...", "...#...", "...#...", "#######", "...#...", "...#...", "...#..."],
    ["......#", ".....#.", "....#..", "...#...", "..#....", ".#.....", "#......"],
    ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"],
    [".......", "..###..", ".#####.", ".#####.", ".#####.", "..###..", "......."],
    ["...#...", "..###..", ".##.##.", "##...##", "#.....#", ".......", "#######"],
    ["#......", ".##....", "...#...", "...##..", "..#..#.", "..#...#", ".#....."],
]


def block(kind):
    """13 wide, 6 deep, 17 high: seen from 40 degrees its front fills a 15 x 15 cell with the outline, plus a thin lit top."""
    c = np.array([int(COLORS[kind][i:i + 2], 16) for i in (0, 2, 4)], float)
    tones = [c, c * 0.72 + 70, c * 0.68, c * 0.45]
    m = Model(13, 6, 17, ["%02x%02x%02x" % tuple(int(v) for v in t.clip(0, 255)) for t in tones], shadow=False)
    m.c[:] = 1
    f = np.ones((17, 13), np.uint8)              # front face [z][x], two cells deep so no row falls between two pixels
    f[:, 0] = f[-2:, :] = 2                      # lit left and upper edge
    f[:, -1] = f[:2, :] = 3
    for j, row in enumerate(MARKS[kind]):        # 7 rows drawn over ~9 cells of height: the view squashes them back
        for i, ch in enumerate(row):
            if ch == "#":
                f[12 - round(j * 1.3):14 - round(j * 1.3), 3 + i] = 4
    m.c[:, 4] = m.c[:, 5] = f
    return m
