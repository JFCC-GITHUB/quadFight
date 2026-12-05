"""Voxel (sprite-stack style) fighter models: sculpted from 3D shapes, rendered by voxel.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from voxel import Model, render

FUR, CREAM, IRON, RED, PINK, MOUTH, TOOTH, EYEW, IRIS, PUPIL, BROW, SCAR, NOSE, CLAW, GOLD, TONGUE, LEATHER, ARMOR, ORANGE, GRAPHITE, VISOR = range(1, 22)
RAMPS = {
    FUR: ["#ffd496", "#ea9f50", "#c0702e", "#7e4220"],
    CREAM: ["#fff7df", "#f6dca8", "#d6ab72", "#96694a"],
    IRON: ["#f4f8ff", "#b8c9e6", "#7a8db6", "#465283"],
    RED: ["#ff9c86", "#ec5242", "#a82c3a", "#661830"],
    PINK: ["#ffd6c8", "#f2a0a0", "#c46a74", "#7c3448"],
    MOUTH: ["#a62c48", "#7c1c36", "#5a102a", "#3a0a1c"],
    TOOTH: ["#ffffff", "#ffffff", "#f0f0f4", "#d0d0dc"],
    EYEW: ["#ffffff", "#fff6dc", "#f0e2b8", "#c8b888"],
    IRIS: ["#ffd868", "#ffb02a", "#e8860e", "#a85a08"],
    PUPIL: ["#2a1418", "#1a0d12", "#1a0d12", "#120808"],
    BROW: ["#6a3a1c", "#4a2410", "#3a1c0c", "#2a1208"],
    SCAR: ["#ffb0a0", "#ff7a68", "#e0503c", "#a83024"],
    NOSE: ["#5a4a58", "#2a1a22", "#1a0d12", "#120808"],
    CLAW: ["#ffffff", "#e4edff", "#9db2da", "#5c6c9c"],
    GOLD: ["#fff8c0", "#ffd450", "#e09a28", "#a0602a"],
    TONGUE: ["#ff9ab0", "#e8607a", "#b83a58", "#7a1c3a"],
    LEATHER: ["#c89060", "#8a5634", "#5c3622", "#341c14"],
}
RAMPS[ARMOR] = ["#ffffff", "#e8eef6", "#b6c1d4", "#6c7692"]
RAMPS[ORANGE] = ["#ffd696", "#ff9a2e", "#d2621a", "#7a3410"]
RAMPS[GRAPHITE] = ["#8c92aa", "#5c627a", "#3a3e52", "#22242f"]
RAMPS[VISOR] = ["#e8ffff", "#9ff8ff", "#40f0ff", "#1a9ab8"]
# small full-body sprites: fewer, more contrasting tones read better at ~48 px
RAMPS_SMALL = dict(RAMPS)
RAMPS_SMALL.update({
    FUR: ["#ffcf8a", "#d98a3e", "#9c5226", "#552a16"],
    IRON: ["#ffffff", "#bcd0ee", "#6f84b4", "#353c6a"],
    RED: ["#ffa08a", "#f0463c", "#a82034", "#550f26"],
    CREAM: ["#fffbe8", "#f8dba0", "#cc9c62", "#7c5236"],
})


def ironpaw():
    m = Model(64, 64, 64)
    m.flat = {TOOTH, PUPIL, NOSE}
    # body
    m.ellipsoid((32, 21, 22), (17, 4, 18), RED)                        # cape behind
    m.ellipsoid((32, 30, 17), (15, 10, 15), FUR)                       # torso
    m.ellipsoid((32, 36, 17), (13.5, 6.5, 12), IRON)                   # breastplate (sticks out of the fur)
    m.box((31.2, 41, 6), (32.8, 43, 25), IRON)                         # centre ridge
    for x, z in ((24, 24), (40, 24), (24, 12), (40, 12)):
        m.ellipsoid((x, 41.5, z), (1.4, 1.4, 1.4), GOLD)
    m.ellipsoid((15, 30, 28), (8.5, 8, 8), FUR)                        # shoulders
    m.ellipsoid((49, 30, 28), (8.5, 8, 8), FUR)
    m.ellipsoid((15, 30, 32), (7.5, 6.5, 3.5), IRON)                   # pauldrons
    m.ellipsoid((49, 30, 32), (7.5, 6.5, 3.5), IRON)
    m.capsule((14, 31, 26), (13, 35, 8), 5.2, FUR)                     # far arm down, fist at the hip
    m.ellipsoid((13, 36, 6), (6, 6, 6), FUR)
    m.capsule((49, 31, 27), (46, 40, 30), 5.2, FUR)                    # near arm raised across the chest
    m.capsule((47, 37, 29), (45, 42, 31), 6.3, IRON)                   # gauntlet
    m.ellipsoid((44, 46, 32), (7, 6, 6.5), FUR)                        # fist
    for x in (40, 44, 48):                                             # iron claws
        m.cone((x, 49, 33), (x + 2, 59, 37), 2.3, CLAW)
    # head: a round skull, a long bear muzzle with the nose on its tip, a roaring jaw below it
    m.ellipsoid((32, 31, 45), (14, 12.5, 12.5), FUR)
    m.ellipsoid((32, 33, 38), (11, 9, 5), FUR)                         # heavy cheeks / jowls
    m.ellipsoid((19.5, 28, 55), (4.6, 4, 4.6), FUR)                    # round ears
    m.ellipsoid((44.5, 28, 55), (4.6, 4, 4.6), FUR)
    m.ellipsoid((19.5, 31.5, 55.3), (2.6, 1.5, 2.6), PINK)
    m.ellipsoid((44.5, 31.5, 55.3), (2.6, 1.5, 2.6), PINK)
    m.ellipsoid((32, 43, 43), (6, 9, 4.6), CREAM)                      # muzzle
    m.ellipsoid((32, 51.5, 45.2), (3.2, 2.2, 2.1), NOSE)               # nose on the muzzle tip
    m.ellipsoid((32, 41, 35), (5.6, 8, 2.6), CREAM)                    # lower jaw
    m.ellipsoid((32, 43, 38.6), (4.8, 7.4, 1.6), MOUTH)                # the open mouth between them
    m.ellipsoid((32, 42, 37.2), (3, 5, 0.9), TONGUE)
    for x in (28.5, 35.5):                                             # fangs, top and bottom
        m.cone((x, 49, 40.4), (x, 49, 37.2), 1.3, TOOTH)
        m.cone((x + (0.8 if x < 32 else -0.8), 47.5, 36.6), (x + (0.8 if x < 32 else -0.8), 47.5, 39.2), 1.1, TOOTH)
    for x in (25.5, 38.5):                                             # small fierce eyes above the muzzle
        m.ellipsoid((x, 41.5, 49), (2.8, 1.6, 2.3), EYEW)
        m.ellipsoid((x + (0.5 if x < 32 else -0.5), 42.6, 48.8), (2.0, 1.0, 1.9), IRIS)
        m.ellipsoid((x + (0.7 if x < 32 else -0.7), 43.4, 48.7), (0.9, 0.6, 1.1), PUPIL)
    m.capsule((20.5, 40.5, 53), (28.5, 43, 51.6), 1.1, BROW)           # angry brow ridges
    m.capsule((43.5, 40.5, 53), (35.5, 43, 51.6), 1.1, BROW)
    for k in range(3):                                                 # claw scars over the left eye
        m.mark_surface([(21 + k * 2.4 + t * 2.5, 56 - t * 14) for t in np.linspace(0, 1, 30)], FUR, SCAR)
    return m


def ironpaw_full():
    """IRONPAW as a small full-body fighter: big head, stance, cape, iron claws (chibi proportions)."""
    m = Model(48, 44, 56)
    m.flat = {TOOTH, PUPIL, NOSE, EYEW}
    m.ellipsoid((24, 12, 22), (12, 2.5, 13), RED)                      # cape behind
    m.ellipsoid((17, 23, 2.5), (4, 6, 2.5), LEATHER)                   # boots
    m.ellipsoid((31, 23, 2.5), (4, 6, 2.5), LEATHER)
    m.capsule((18, 20, 5), (19, 20, 14), 4.3, FUR)                     # legs
    m.capsule((30, 20, 5), (29, 20, 14), 4.3, FUR)
    m.ellipsoid((24, 20, 23), (11, 8, 9), FUR)                         # torso
    m.ellipsoid((24, 25, 24), (8, 4, 7), IRON)                         # breastplate
    m.ellipsoid((24, 20, 15.5), (10.5, 8, 2.6), LEATHER)               # belt
    m.ellipsoid((24, 28, 15.5), (1.8, 1, 1.8), GOLD)
    m.ellipsoid((13, 20, 30), (4.8, 4.5, 3), IRON)                     # pauldrons
    m.ellipsoid((35, 20, 30), (4.8, 4.5, 3), IRON)
    m.capsule((13, 21, 28), (12, 22, 19), 3.3, FUR)                    # far arm down
    m.ellipsoid((12, 23, 17), (3.8, 3.8, 3.8), FUR)
    m.capsule((35, 21, 28), (38, 28, 29), 3.3, FUR)                    # near arm forward
    m.capsule((37, 26, 29), (38.5, 30, 30), 3.8, IRON)                 # gauntlet
    m.ellipsoid((39, 32, 30.5), (4, 3.6, 3.8), FUR)                    # fist
    for x in (36.5, 39.5, 42.5):                                       # iron claws
        m.cone((x, 34.5, 31.5), (x + 1, 42, 35), 1.3, CLAW)
    m.ellipsoid((24, 21, 41), (10, 9, 9), FUR)                         # big head
    m.ellipsoid((16, 19, 49), (3.4, 3, 3.4), FUR)                      # ears
    m.ellipsoid((32, 19, 49), (3.4, 3, 3.4), FUR)
    m.ellipsoid((16, 21.5, 49.3), (1.8, 1, 1.8), PINK)
    m.ellipsoid((32, 21.5, 49.3), (1.8, 1, 1.8), PINK)
    m.ellipsoid((24, 29, 39), (4.6, 5.2, 3.2), CREAM)                  # muzzle
    m.ellipsoid((24, 34, 40.3), (2.1, 1.4, 1.5), NOSE)
    m.ellipsoid((24, 30, 35.8), (3.2, 3.6, 1.2), MOUTH)                # roaring mouth
    for x in (22, 26):
        m.cone((x, 33, 37), (x, 33, 35), 0.9, TOOTH)
    for x in (20, 28):                                                 # eyes
        m.ellipsoid((x, 28.6, 43), (1.6, 1, 1.5), EYEW)
        m.ellipsoid((x + (0.4 if x < 24 else -0.4), 29.4, 42.8), (0.8, 0.6, 1.0), PUPIL)
    m.capsule((16.5, 28, 45.5), (22, 30, 44.2), 0.9, BROW)
    m.capsule((31.5, 28, 45.5), (26, 30, 44.2), 0.9, BROW)
    for k in range(2):
        m.mark_surface([(17 + k * 2 + t * 2, 48 - t * 9) for t in np.linspace(0, 1, 16)], FUR, SCAR)
    return m


def ironpaw_blocky():
    """IRONPAW built only from boxes: every face is flat, so each face gets one clean tone."""
    m = Model(48, 44, 56)
    m.flat = {TOOTH, PUPIL, NOSE, EYEW}
    b = m.box
    b((13, 10, 9), (35, 12, 33), RED)                                  # cape
    b((14, 18, 0), (20, 26, 3), LEATHER); b((28, 18, 0), (34, 26, 3), LEATHER)   # boots
    b((15, 18, 4), (20, 24, 13), FUR); b((28, 18, 4), (33, 24, 13), FUR)        # legs
    b((14, 15, 14), (34, 26, 17), LEATHER)                             # belt
    b((23, 26, 14), (25, 27, 17), GOLD)                                # buckle
    b((13, 15, 18), (35, 26, 31), FUR)                                 # torso
    b((17, 26, 19), (31, 28, 30), IRON)                                # breastplate
    b((23, 28, 20), (25, 29, 29), IRON)                                # ridge
    b((9, 15, 28), (17, 25, 32), IRON); b((31, 15, 28), (39, 25, 32), IRON)     # pauldrons
    b((9, 17, 16), (14, 23, 27), FUR)                                  # far arm down
    b((8, 17, 12), (14, 24, 16), FUR)                                  # far fist
    b((34, 17, 23), (39, 31, 27), FUR)                                 # near arm forward
    b((34, 29, 22), (40, 33, 28), IRON)                                # gauntlet
    b((34, 34, 22), (40, 38, 28), FUR)                                 # fist
    for x in (34, 37, 40):                                             # claws: three thin blades
        b((x, 39, 25), (x + 1, 44, 26), CLAW); b((x, 42, 27), (x + 1, 44, 28), CLAW)
    b((14, 15, 33), (34, 30, 50), FUR)                                 # big square head
    b((14, 17, 50), (19, 21, 54), FUR); b((29, 17, 50), (34, 21, 54), FUR)     # ears
    b((15, 21, 51), (18, 21, 53), PINK); b((30, 21, 51), (33, 21, 53), PINK)
    b((19, 31, 34), (29, 35, 40), CREAM)                               # short square muzzle
    b((22, 36, 38), (26, 37, 40), NOSE)                                # nose on its tip
    b((21, 35, 34), (27, 36, 36), MOUTH)                               # open mouth under the nose
    b((21, 35, 35), (21, 36, 36), TOOTH); b((27, 35, 35), (27, 36, 36), TOOTH)  # fangs
    b((16, 31, 42), (19, 31, 45), EYEW); b((29, 31, 42), (32, 31, 45), EYEW)    # big square eyes
    b((18, 31, 42), (19, 31, 44), PUPIL); b((29, 31, 42), (30, 31, 44), PUPIL)
    b((15, 31, 46), (20, 31, 47), BROW); b((28, 31, 46), (33, 31, 47), BROW)    # brows
    b((22, 31, 45), (22, 31, 49), SCAR); b((24, 31, 44), (24, 31, 48), SCAR)    # scar between the eyes
    return m


def mecha_bear():
    """An original mecha bear for IRONPAW: a bear-shaped armour suit built from boxes (white plates, orange trim,
    graphite joints, a glowing visor). Not modelled on any existing robot design."""
    m = Model(48, 44, 68)
    m.flat = {VISOR, PUPIL}
    b = m.box
    b((16, 9, 17), (32, 13, 32), GRAPHITE)                             # backpack
    b((18, 7, 15), (21, 9, 20), ORANGE); b((27, 7, 15), (30, 9, 20), ORANGE)   # thrusters
    b((13, 17, 0), (20, 27, 4), ORANGE); b((28, 17, 0), (35, 27, 4), ORANGE)   # heavy feet
    b((14, 18, 5), (20, 24, 12), ARMOR); b((28, 18, 5), (34, 24, 12), ARMOR)   # legs
    b((15, 24, 8), (19, 25, 11), ORANGE); b((29, 24, 8), (33, 25, 11), ORANGE) # knee guards
    b((14, 16, 13), (34, 25, 16), GRAPHITE)                            # waist joint
    b((13, 15, 17), (35, 26, 31), ARMOR)                               # torso
    b((17, 26, 21), (31, 27, 30), ORANGE)                              # chest plate
    for z in (23, 25, 27):                                             # chest vents
        b((19, 27, z), (29, 27, z), GRAPHITE)
    b((7, 14, 27), (17, 26, 34), ARMOR); b((31, 14, 27), (41, 26, 34), ARMOR)  # big shoulder blocks
    b((7, 14, 35), (17, 26, 35), ORANGE); b((31, 14, 35), (41, 26, 35), ORANGE)
    b((9, 17, 19), (14, 23, 26), GRAPHITE)                             # far arm
    b((8, 16, 12), (15, 24, 18), ARMOR)                                # far fist
    b((34, 18, 23), (38, 30, 27), GRAPHITE)                            # near arm, reaching forward
    b((33, 30, 21), (40, 35, 28), ORANGE)                              # claw gauntlet
    for x in (33, 36, 39):                                             # three claw blades
        b((x, 36, 24), (x + 1, 42, 25), ARMOR); b((x, 40, 26), (x + 1, 42, 27), ARMOR)
    b((14, 14, 36), (34, 30, 51), ARMOR)                               # helmet head
    b((14, 17, 51), (19, 22, 56), ARMOR); b((29, 17, 51), (34, 22, 56), ARMOR) # ears
    b((15, 22, 52), (18, 22, 55), ORANGE); b((30, 22, 52), (33, 22, 55), ORANGE)
    b((16, 31, 43), (32, 31, 46), GRAPHITE)                            # visor housing
    b((17, 32, 44), (31, 32, 45), VISOR)                               # glowing visor
    b((19, 31, 36), (29, 36, 41), ARMOR)                               # snout armour
    b((22, 37, 39), (26, 37, 41), GRAPHITE)                            # nose plate
    for z in (37, 39):                                                 # mouth grille
        b((20, 37, z), (28, 37, z), GRAPHITE)
    b((14, 15, 47), (34, 30, 48), ORANGE)                              # orange head band
    return m


def mecha_variant(kind):
    """Other fighters in the mecha look: the bear's body with a new head / back (wolf, owl, turtle). Palettes: MECHA_PALS."""
    m = mecha_bear()
    b = m.box
    b((14, 17, 51), (34, 22, 58), 0)                                   # drop the bear ears
    if kind == "wolf":
        for x0 in (14, 30):                                            # tall pointed ears
            b((x0 - 1, 16, 51), (x0 + 5, 24, 56), ARMOR); b((x0, 17, 57), (x0 + 4, 23, 61), ARMOR)
            b((x0 + 1, 18, 62), (x0 + 3, 22, 64), ORANGE)              # glowing tips
            b((x0 + 1, 24, 52), (x0 + 3, 24, 59), GRAPHITE)           # dark inner ear
        b((19, 31, 36), (29, 41, 40), 0); b((18, 31, 36), (30, 40, 41), ARMOR)   # long snout
        b((22, 41, 38), (26, 41, 40), GRAPHITE)
        b((17, 6, 20), (31, 14, 31), ORANGE)                           # bushy tail pack
    elif kind == "owl":
        for x0 in (15, 29):                                            # ear tufts
            b((x0, 17, 51), (x0 + 3, 22, 54), ARMOR); b((x0, 17, 55), (x0 + 1, 21, 57), ARMOR)
        b((16, 31, 43), (32, 31, 46), 0)
        for x0 in (16, 25):                                            # two big round eyes
            b((x0, 31, 41), (x0 + 6, 32, 47), GRAPHITE); b((x0 + 1, 32, 42), (x0 + 5, 33, 46), VISOR)
            b((x0 + 3, 33, 43), (x0 + 3, 33, 45), PUPIL)
        b((19, 31, 36), (29, 36, 41), 0); b((22, 32, 36), (26, 38, 40), ORANGE)   # beak
        b((4, 8, 17), (11, 14, 33), ARMOR); b((37, 8, 17), (44, 14, 33), ARMOR)   # folded wings
    else:                                                              # turtle
        b((19, 31, 36), (29, 36, 41), 0); b((18, 31, 36), (30, 35, 41), ARMOR)
        b((8, 4, 12), (40, 15, 36), ORANGE); b((11, 4, 37), (37, 15, 43), ORANGE)   # big shell, wider than the body
        b((8, 4, 24), (40, 15, 25), GRAPHITE); b((23, 4, 12), (25, 15, 43), GRAPHITE)  # shell seams
        b((14, 14, 47), (34, 30, 48), GRAPHITE)
    return m


MECHA_PALS = {
    "bear": {ARMOR: ["#9fb4ff", "#4f6ad8", "#2f3f96", "#1a2152"], ORANGE: ["#fff2a0", "#ffd23a", "#d29a12", "#7a5208"]},
    "wolf": {ARMOR: ["#e6eef8", "#9fb0c8", "#5f6f90", "#2e364f"], ORANGE: ["#d6fbff", "#6fe6f2", "#2fa6c8", "#14607a"]},
    "owl": {ARMOR: ["#d8b896", "#a87a52", "#6e4a30", "#3a2418"], ORANGE: ["#ffe9a0", "#ffb52a", "#d27a12", "#7a3e08"]},
    "turtle": {ARMOR: ["#b6e884", "#62b84a", "#357a34", "#1a4220"], ORANGE: ["#f2e0a8", "#c8a45a", "#8c6a32", "#4a3414"]},
}


if __name__ == "__main__":
    from PIL import Image
    out = os.environ.get("SHEET_DIR", "/tmp")
    m = ironpaw()
    old = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "chars", "ironpaw.png")).convert("RGBA").resize((480, 480), Image.NEAREST)
    S = Image.new("RGB", (4 * 490, 480), (30, 24, 54))
    S.paste(old, (0, 0), old)
    for i, (size, yaw) in enumerate(((96, 0.45), (96, 0.7), (96, 0.95))):
        im = render(m, RAMPS, size=size, yaw=yaw, pitch=0.12, scale=1.5 * size / 64, center=(32, 32, 38)).resize((480, 480), Image.NEAREST)
        S.paste(im, ((i + 1) * 490, 0), im)
    S.save(os.path.join(out, "voxel_pilot.png"))
