"""Stack models of the redesign: the blocks (used by gen_assets.py) and the 12 fighters (used by gen_fighters.py).
Poses: stand, walk left, walk right, cast (arms forward), hit (leaning back)."""
import numpy as np

from stack import Model, rgb

POSES = ["stand", "walk1", "walk2", "cast", "hit"]
STEP = {"walk1": 1, "walk2": -1}
STRIDE = 4      # cells a planted foot moves back per walk frame; scripts/portrait.gd moves the figure forward by the same


def body(m, pose, lh, tz, tw, td, pants, boots, suit, sleeve, glove, arm=2):
    p = STEP.get(pose, 0)
    for s in (-1, 1):
        o = s * p * STRIDE                       # the foot; the leg slants up to the hip
        for z in range(lh + 1):
            y = round(o * (1 - z / lh))
            m.box(s, s * (tw - 1), y - 1, y + 1, z, z, pants)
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


def robe(m, pose, top, r0, r1, c, hem):
    """A long robe instead of legs: half width r0 at the ground, r1 at the top; the hem swings with the step."""
    p = STEP.get(pose, 0)
    for z in range(top + 1):
        r = round(r0 + (r1 - r0) * z / top)
        o = round(p * (1 - z / top) * 2)
        m.box(-r - 1, r + 1, -r + o, r - 1 + o, z, z, hem if z < 2 else c, 2)


def frost(pose):   # ice mage: tall blue hood, black face, crystal crown, fur collar, ice staff
    m = Model(25, 21, 44, ["58a8f0", "2f5aa8", "f0f6ff", "0c1230", "8af0ff", "c4ecff", "8a5a34"])
    body(m, pose, 5, 17, 4, 3, 2, 2, 1, 2, 3, 3)
    robe(m, pose, 15, 6, 4, 2, 1)
    m.box(-1, 1, 3, 5, 10, 14, 5)
    m.box(-6, 6, -5, 5, 16, 19, 3, 2)                       # fur collar
    m.box(-6, 6, -6, 5, 20, 31, 1, 3)
    m.box(-5, 5, -5, 4, 32, 33, 1, 3)
    m.box(-3, 3, -4, 2, 34, 35, 1, 2)
    m.box(-4, 4, 4, 5, 21, 29, 4, 1)
    m.box(-5, 5, 5, 6, 30, 31, 6, 1)
    for s in (-1, 1):
        m.box(s * 2, s * 3, 5, 5, 25, 26, 5)
        m.box(s * 4, s * 4, 2, 3, 33, 36, 6)
        m.box(s * 2, s * 2, 3, 4, 33, 38, 5)
    m.box(0, 0, 3, 4, 33, 41, 6)
    f = 8 if pose == "cast" else 3
    m.box(8, 9, f, f + 1, 1, 26, 7)                          # staff
    m.box(7, 10, f - 1, f + 2, 27, 31, 5, 1)
    m.box(8, 9, f, f + 1, 32, 35, 6)
    return lean(m, pose)


def volt(pose):   # storm kid: spiky blond hair, goggles, purple suit with a gold V, one red power glove
    m = Model(23, 21, 42, ["6a3cc0", "3c2078", "ffd23a", "d8875a", "2a2050", "58d8ff", "e23b4e", "fff4b0", "b88a20"])
    body(m, pose, 7, 17, 4, 2, 2, 3, 1, 1, 7, 3)
    m.box(-4, 4, -2, 2, 8, 9, 3)
    for t in range(5):                                       # gold V
        for s in (-1, 1):
            m.box(s * t, s * t, 2, 3, 11 + t, 13 + t, 3)
    m.box(-5, 5, -5, 5, 18, 28, 4, 2)
    m.box(-5, 5, -5, -1, 20, 28, 3, 2)
    for s in (-1, 1):
        m.box(s * 2, s * 3, 4, 5, 22, 23, 5)
        m.box(s * 6, s * 6, -1, 0, 22, 24, 4)
    m.box(-2, 2, 5, 5, 19, 19, 8)
    m.box(-6, 6, -6, 6, 25, 27, 5, 2)                        # goggles pushed up
    for s in (-1, 1):
        m.box(s * 1, s * 4, 5, 7, 25, 27, 6)
        m.box(s * 1, s * 1, 7, 7, 27, 27, 8)
    m.box(-5, 5, -5, 4, 28, 30, 3, 2)
    for x, y, h, lx, ly in ((0, 2, 9, 0, 1), (-4, 0, 7, -3, 0), (4, 0, 7, 3, 0), (0, -3, 9, 0, -4), (-4, -4, 6, -3, -4), (4, -4, 6, 3, -4)):
        for t in range(h):                                   # spikes
            q = 2 if t < h // 3 else 1 if t < h * 2 // 3 else 0
            i, k = x + round(lx * t / h), y + round(ly * t / h)
            m.box(i - q, i + q, k - q, k + q, 29 + t, 29 + t, 8 if t > h - 3 else 3, int(q > 0))
    return lean(m, pose)


def shade(pose):   # assassin: ragged purple hood and robe, magenta eyes, a drawn katana
    m = Model(25, 23, 42, ["5a3a88", "38205c", "120a20", "ff3ad0", "c8d4ea", "f2c230", "8a5ac8"])
    body(m, pose, 5, 17, 4, 3, 3, 3, 1, 2, 3, 3)
    robe(m, pose, 15, 6, 4, 2, 2)
    for x in range(-8, 9):                                   # ragged hem
        for y in range(-8, 9):
            if (x * 3 + y * 5 + STEP.get(pose, 0)) % 4 == 0:
                m.box(x, x, y, y, 0, 2, 0)
    for t in range(6):
        for s in (-1, 1):
            m.box(s * t, s * t, 3, 4, 9 + t, 9 + t, 7)
    m.box(-6, 6, -5, 5, 17, 19, 7, 2)
    m.box(-6, 6, -6, 5, 20, 31, 1, 3)
    m.box(-5, 5, -6, 4, 32, 33, 1, 3)
    m.box(-3, 3, -6, 2, 34, 35, 1, 1)
    m.box(-1, 1, -8, -2, 35, 37, 7)                          # the hood's tip hangs back
    m.box(-4, 4, 4, 5, 21, 30, 3, 1)
    for s in (-1, 1):
        m.box(s * 2, s * 3, 5, 5, 25, 26, 4)
    f = 9 if pose == "cast" else 2
    m.box(7, 8, f, f + 1, 7, 10, 3)
    m.box(6, 9, f - 1, f + 2, 11, 11, 6)
    for z in range(12, 31):
        m.box(7, 8, f + (z - 12) // 7, f + 1 + (z - 12) // 7, z, z, 5)
    return lean(m, pose)


def titan(pose):   # stone golem: huge shoulders and fists, moss on top, green crystal heart
    m = Model(29, 23, 40, ["8a8064", "625a46", "aca284", "5aa838", "8ae048", "c8ff3a", "1c1a18", "f4f0dc"])
    body(m, pose, 6, 19, 7, 5, 2, 2, 1, 1, 3, 4)
    for x in range(-7, 8):                                   # cracks
        for z in range(7, 20):
            if (x * 7 + z * 11) % 13 == 0:
                m.box(x, x + 1, 4, 5, z, z, 2)
    m.box(-2, 2, 5, 6, 10, 16, 5, 1)
    m.box(-1, 1, 6, 6, 12, 14, 6)
    for s in (-1, 1):
        m.box(s * 7, s * 12, -4, 4, 15, 21, 3, 1)
        m.box(s * 8, s * 11, -3, 3, 22, 22, 4, 1)
    for x, y, h in ((-10, 0, 7), (-11, -2, 4), (-8, 2, 5)):
        m.box(x, x + 1, y, y + 1, 22, 22 + h, 5)
    m.box(-7, 7, -6, 6, 20, 32, 1, 1)
    m.box(-7, 7, 6, 7, 28, 29, 3)                            # brow
    m.box(-6, 6, 5, 6, 24, 27, 7)
    m.box(-6, 6, 6, 8, 20, 22, 3)                            # jaw
    for s in (-1, 1):
        m.box(s * 2, s * 4, 5, 6, 25, 26, 6)
        m.box(s * 4, s * 5, 7, 8, 22, 25, 8)
    m.box(-7, 7, -6, 6, 32, 33, 4, 1)
    for x in range(-6, 7):
        for y in range(-5, 6):
            h = (x * 5 + y * 3) % 4
            m.box(x, x, y, y, 33, 34 + h // 2, 5 if h == 3 else 4)
    return lean(m, pose)


def moonfang(pose):   # grey wolf: long pale snout, blue scarf with a gold moon, navy suit, bushy tail
    m = Model(25, 25, 40, ["98a0b8", "2c3452", "e4e8f4", "3a62d0", "ffd450", "58d0ff", "12101e", "6a7290"])
    body(m, pose, 7, 16, 4, 2, 2, 1, 2, 2, 1, 3)
    p = STEP.get(pose, 0)
    for t in range(9):                                       # tail
        q = 2 if 2 < t < 7 else 1
        m.box(p - q, p + q, -4 - t, -3 - t, 6 + t - q, 8 + t + q, 3 if t > 6 else 1, 1)
    m.box(-5, 5, -4, 4, 15, 18, 4, 2)
    m.box(-2, 1, 4, 5, 14, 17, 5)
    m.box(0, 1, 5, 5, 15, 17, 4)
    m.box(-1, 1, -7, -4, 14, 17, 4)
    m.box(-6, 6, -5, 5, 19, 29, 1, 2)
    m.box(-5, 5, -4, 4, 30, 30, 1, 2)
    for s in (-1, 1):
        m.box(s * 6, s * 8, -3, 1, 19, 22, 8, 1)             # cheek fur
        m.box(s * 2, s * 4, 4, 5, 25, 26, 6)
        m.box(s * 2, s * 5, 5, 6, 27, 27, 8)
        for t in range(7):                                   # ears
            m.box(s * (2 + t // 2), s * (6 - t // 3), -2, 1, 30 + t, 30 + t, 1)
            m.box(s * (3 + t // 2), s * (5 - t // 3), 1, 1, 30 + t, 30 + t, 8)
    m.box(-3, 3, 5, 7, 19, 23, 3)
    m.box(-2, 2, 7, 10, 20, 23, 3)
    m.box(-1, 1, 10, 11, 22, 24, 7)
    m.box(-2, 2, 9, 10, 20, 20, 7)
    return lean(m, pose)


def nightowl(pose):   # owl scholar: brass goggles, round pale belly, feather wings, blue cape
    m = Model(25, 23, 38, ["8a6a4c", "5a402c", "ecd8b4", "f2b430", "2a1a20", "3c58b8", "ffe9a0", "f08020"])
    body(m, pose, 4, 17, 5, 4, 8, 8, 1, 2, 1, 3)
    m.box(-6, 6, -4, 4, 5, 15, 1, 2)
    m.box(-4, 4, 4, 5, 5, 15, 3, 1)
    for x in range(-4, 5):
        for z in range(6, 15):
            if (x + z * 2) % 4 == 0 and z % 2:
                m.box(x, x, 5, 5, z, z, 1)
    for z in range(3, 18):                                   # cape
        w = 5 + (17 - z) // 5
        m.box(-w, w, -5 - (17 - z) // 5, -4 - (17 - z) // 5, z, z, 6)
    m.box(-6, 6, -5, 4, 16, 17, 6, 2)
    m.box(-7, 7, -6, 6, 18, 30, 1, 3)
    m.box(-5, 5, -5, 5, 31, 31, 1, 3)
    m.box(-5, 5, 5, 6, 19, 28, 3, 1)
    for s in (-1, 1):
        m.box(s * 1, s * 5, 6, 7, 22, 28, 4, 0)              # goggles
        m.box(s * 2, s * 4, 7, 7, 23, 27, 7)
        m.box(s * 2, s * 3, 7, 7, 24, 26, 5)
        m.box(s * 7, s * 7, -5, 5, 25, 26, 2)
        for t in range(6):                                   # feather tufts
            m.box(s * (4 + t // 2), s * (6 + t // 3), -1, 1, 30 + t, 30 + t, 2)
    m.box(-1, 1, 6, 8, 20, 22, 8)
    m.box(0, 0, 8, 9, 19, 21, 8)
    return lean(m, pose)


def oldshell(pose):   # turtle master: wide straw hat, white beard, shell on the back, staff
    m = Model(27, 25, 40, ["6a9a4c", "6a4c30", "e8b850", "b88830", "f4f4fa", "8a5a34", "14181c", "3f6a30"])
    body(m, pose, 5, 16, 5, 3, 2, 1, 2, 2, 1, 3)
    m.box(-5, 5, -3, 3, 7, 8, 3)
    m.box(-7, 7, -7, -3, 5, 18, 8, 2)                        # shell
    m.box(-6, 6, -9, -7, 7, 16, 6, 2)
    m.box(-4, 4, -10, -9, 9, 14, 6, 2)
    for x, z in ((-3, 8), (3, 8), (0, 12), (-3, 15), (3, 15)):
        m.box(x - 1, x + 1, -11, -8, z, z + 1, 4)
    m.box(-5, 5, -4, 5, 18, 29, 1, 2)
    m.box(-3, 3, 5, 8, 20, 24, 1, 1)                         # beak
    for s in (-1, 1):
        m.box(s * 2, s * 4, 4, 5, 25, 25, 7)
        m.box(s * 1, s * 5, 5, 6, 26, 27, 5)                 # heavy brows
        m.box(s * 5, s * 6, 5, 6, 24, 26, 5)
    for t in range(10):                                      # beard
        q = max(0, 3 - t // 3)
        m.box(-q, q, 6, 8 - t // 5, 20 - t, 20 - t, 5)
    for t in range(9):                                       # straw hat
        r = 9 - t
        m.box(-r, r, -r + 1, r - 1, 30 + t, 30 + t, 3 if t % 2 == 0 else 4, max(1, r // 2))
    f = 8 if pose == "cast" else 3
    m.box(9, 10, f, f + 1, 0, 24, 6)
    m.box(8, 11, f - 1, f + 2, 25, 27, 6, 1)
    return lean(m, pose)


def lilyhop(pose):   # frog swordsman: eyes on top of the head, lily-pad hat with a flower, teal robe, sword on the back
    m = Model(25, 21, 40, ["58b848", "2a7878", "c8f088", "ffd23a", "14241c", "2f8a3c", "ff9ac8", "8a2c34", "3a2a30"])
    body(m, pose, 6, 16, 5, 3, 2, 1, 2, 2, 1, 3)
    m.box(-5, 5, -3, 3, 7, 8, 9)
    for t in range(6):                                       # light collar in a V
        for s in (-1, 1):
            m.box(s * t, s * t, 3, 4, 10 + t, 12 + t, 3)
    m.box(-7, 7, -5, 5, 17, 26, 1, 2)
    m.box(-6, 6, 5, 6, 17, 21, 3, 1)
    m.box(-6, 6, 5, 6, 20, 20, 5)                            # wide mouth
    for s in (-1, 1):
        m.box(s * 3, s * 7, 0, 5, 26, 31, 1, 1)              # eye bumps
        m.box(s * 4, s * 6, 5, 6, 26, 30, 4)
        m.box(s * 4, s * 6, 5, 6, 28, 28, 5)
        m.box(s * 7, s * 7, 1, 4, 27, 30, 4)
        m.box(s * 1, s * 1, 6, 6, 23, 23, 5)
    m.box(-8, 8, -8, 2, 31, 32, 6, 4)                        # lily pad
    m.box(-6, 6, -6, 0, 33, 33, 1, 3)
    m.box(-1, 0, -8, -4, 31, 33, 0)
    m.box(1, 5, -4, 0, 34, 35, 7, 1)
    m.box(2, 4, -3, -1, 36, 36, 7)
    m.box(3, 3, -2, -2, 36, 37, 4)
    for t in range(22):
        x = -9 + t * 16 // 22
        m.box(x, x + 1, -5, -4, 25 - t, 26 - t, 8 if t < 5 else 4 if t < 7 else 9)
    return lean(m, pose)


FIGHTERS = {"bastion": bastion, "blaze": blaze, "frost": frost, "volt": volt, "shade": shade, "titan": titan,
            "ironpaw": ironpaw, "moonfang": moonfang, "nightowl": nightowl, "oldshell": oldshell, "lilyhop": lilyhop, "maskcat": maskcat}

# I O T S Z J L garbage: 7x7 mark carved into the front of each kind, so kinds differ by shape as well as colour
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


def block(color, kind):
    """13 wide, 6 deep, 17 high: seen from 40 degrees its front fills a 15 x 15 cell with the outline, plus a thin lit top."""
    c = np.array(rgb(color), float)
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
