"""Voxel (sprite-stack style) fighter models: sculpted from 3D shapes, rendered by voxel.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from voxel import Model, render

FUR, CREAM, IRON, RED, PINK, MOUTH, TOOTH, EYEW, IRIS, PUPIL, BROW, SCAR, NOSE, CLAW, GOLD, TONGUE = range(1, 17)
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
}


def ironpaw():
    m = Model(64, 64, 64)
    m.flat = {TOOTH, EYEW, PUPIL, NOSE}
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
    m.capsule((50, 31, 27), (52, 40, 32), 5.2, FUR)                    # near arm raised
    m.capsule((51.5, 37, 31), (52, 42, 33.5), 6.3, IRON)               # gauntlet
    m.ellipsoid((52, 46, 35), (7.5, 6.5, 7), FUR)                      # fist
    for x in (47.5, 52, 56.5):                                         # iron claws
        m.cone((x, 50, 36.5), (x + 1.5, 60, 44), 2.4, CLAW)
    # head
    m.ellipsoid((32, 32, 44), (14.5, 12, 12.5), FUR)
    m.ellipsoid((18, 28, 54), (5.2, 4.5, 5.2), FUR)                    # ears
    m.ellipsoid((46, 28, 54), (5.2, 4.5, 5.2), FUR)
    m.ellipsoid((18, 32, 54.5), (3, 2, 3), PINK)
    m.ellipsoid((46, 32, 54.5), (3, 2, 3), PINK)
    m.ellipsoid((32, 43, 42), (7.8, 8.5, 5), CREAM)                    # snout
    m.ellipsoid((32, 41, 31), (7.2, 7.8, 3.6), CREAM)                  # lower jaw
    m.ellipsoid((32, 42, 36.2), (6, 6.4, 1.9), MOUTH)                  # open mouth
    m.ellipsoid((32, 41, 34.4), (3.6, 4.2, 1.1), TONGUE)
    for x in (27.5, 36.5):                                             # fangs
        m.cone((x, 47, 38), (x, 47, 33.3), 1.5, TOOTH)
        m.cone((x + (1.5 if x < 32 else -1.5), 47, 33.2), (x + (1.5 if x < 32 else -1.5), 47, 37), 1.2, TOOTH)
    m.ellipsoid((32, 51, 44.5), (2.6, 2.1, 2.1), NOSE)
    for x in (23, 41):                                                 # eyes
        m.ellipsoid((x, 42.5, 49), (3.1, 2.4, 2.9), EYEW)
        m.ellipsoid((x + (0.8 if x < 32 else -0.8), 44.2, 48.6), (1.9, 1.3, 1.9), IRIS)
        m.ellipsoid((x + (1.0 if x < 32 else -1.0), 45.2, 48.5), (1.0, 0.8, 1.0), PUPIL)
    m.capsule((16, 41, 54.5), (27.5, 44, 51.2), 1.7, BROW)             # angry brows
    m.capsule((48, 41, 54.5), (36.5, 44, 51.2), 1.7, BROW)
    for k in range(3):                                                 # claw scars on the left side of the face
        m.mark_surface([(20 + k * 2.6 + t * 3, 56 - t * 15) for t in np.linspace(0, 1, 24)], FUR, SCAR)
    return m


if __name__ == "__main__":
    from PIL import Image
    out = os.environ.get("SHEET_DIR", "/tmp")
    m = ironpaw()
    S = Image.new("RGB", (4 * 520, 520), (30, 24, 54))
    for i, yaw in enumerate((0.45, 0.65, 0.85, 1.05)):
        im = render(m, RAMPS, yaw=yaw, pitch=0.1, scale=1.15, center=(32, 32, 31)).resize((512, 512), Image.NEAREST)
        S.paste(im, (i * 520, 0), im)
    S.save(os.path.join(out, "voxel_pilot.png"))
