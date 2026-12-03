"""Pilot: IRONPAW in the 'fighting-game select art' style (thick ink outline, flat colour, big roaring face)."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from pix3 import Cv

INK = "#1a0d12"
FUR = ("#c06a2c", "#85431f", "#eaa05a")
FUR_D = ("#a45826", "#6e3719", "#d0894a")
CREAM = ("#f8dca4", "#d6a86e", "#fff3d0")
IRON = ("#8da2c6", "#56699a", "#e2ecfb")
RED = ("#e04a4a", "#9c2030", "#ff9a8a")
GOLD = ("#ffd24a", "#c88a20", "#fff2a8")


def ironpaw():
    c = Cv(64, 64)
    # cape
    c.flat(c.poly((6, 36), (22, 34), (20, 52), (24, 64), (0, 64), (1, 50)), *RED)
    # body: huge shoulders
    c.flat(c.poly((8, 40), (50, 36), (60, 48), (62, 64), (2, 64)), *FUR_D)
    c.flat(c.poly((16, 46), (46, 42), (52, 56), (52, 64), (12, 64), (12, 54)), *IRON)
    c.line((32, 44), (32, 63), INK); c.line((33, 44), (33, 63), INK)
    c.dots([(20, 52), (44, 50), (20, 60), (45, 58)], GOLD[0])
    c.flat(c.ell(11, 42, 11, 9), *FUR)            # far shoulder
    c.flat(c.ell(50, 46, 11, 9), *FUR)            # near shoulder
    # ears
    c.flat(c.ell(14, 9, 6.5, 6.5), *FUR); c.flat(c.ell(14, 10, 3, 3), "#f09aa0", "#c4646c")
    c.flat(c.ell(44, 8, 5.5, 5.5), *FUR_D)
    # head: broad skull, big forward snout, open roaring mouth
    c.flat(c.ell(28, 25, 19.5, 15.5) | c.ell(11, 32, 7, 7), *FUR)
    c.flat(c.ell(51, 26, 9.5, 6.5), *CREAM)                                          # snout
    jaw = c.poly((30, 34), (57, 34), (58, 41), (51, 47), (37, 46), (29, 40))
    c.flat(jaw, *CREAM)
    mouth = c.poly((33, 34), (55, 33), (53, 40), (45, 43), (35, 40))
    c.flat(mouth, "#5a0f1c", None, None, thick=0)
    c.flat(c.poly((36, 39), (50, 39), (46, 43), (39, 43)), "#e8607a", "#b83a58", None, thick=0)   # tongue
    for x in (35, 39, 43, 47, 51):                                                   # top fangs
        c.line((x, 34), (x, 38), "#ffffff"); c.line((x + 1, 34), (x + 1, 37), "#ffffff")
    for x in (38, 43, 48):                                                           # bottom fangs
        c.line((x, 43), (x, 40), "#ffffff")
    c.flat(c.poly((30, 19), (42, 21), (41, 27), (31, 26)), "#fff6dc", "#d8c490", None, thick=1)   # eye
    c.flat(c.ell(37, 24, 3.2, 3.2), "#ffb02a", "#e07a10", None, thick=1)
    c.dots([(37, 24), (37, 25), (38, 24), (38, 25)], INK)
    c.flat(c.poly((46, 21), (52, 22), (51, 26), (46, 25)), "#fff6dc", "#d8c490", None, thick=1)    # far eye
    c.dots([(49, 24), (50, 24)], INK)
    c.flat(c.poly((26, 12), (44, 18), (44, 21), (26, 17)), "#4a2410", None, None, thick=1)          # angry brow
    c.flat(c.poly((46, 18), (54, 20), (54, 22), (46, 21)), "#4a2410", None, None, thick=1)
    c.flat(c.ell(58, 23, 3, 2.6), "#2a1418", None, None, thick=1)                                   # nose
    c.dots([(57, 22)], "#8a7a88")
    for x, y in ((20, 28), (22, 33), (26, 30)):                                                      # fur flicks
        c.line((x, y), (x + 2, y + 3), FUR[1])
    # claw scars
    for k in range(3):
        c.line((16 + k * 3, 8 + k), (19 + k * 3, 24 + k), INK)
        c.line((17 + k * 3, 8 + k), (20 + k * 3, 24 + k), "#ff6a5a")
    # foreground fist with iron claws, low in the corner so it does not cover the roar
    c.flat(c.poly((48, 56), (62, 52), (64, 64), (46, 64)), *IRON)
    c.flat(c.ell(56, 57, 8.5, 7.5), *FUR)
    for x0 in (50, 55, 60):
        c.flat(c.poly((x0, 51), (x0 + 3, 51), (x0 + 1, 41)), "#e8f0ff", "#9ab0d8", "#ffffff", thick=1)
    c.line((51, 58), (61, 58), INK); c.line((54, 52), (54, 58), INK); c.line((59, 52), (59, 58), INK)
    c.flat(c.poly((0, 22), (7, 24), (0, 27)), "#ffffff", None, None, thick=0)       # impact streaks
    c.flat(c.poly((0, 30), (5, 31), (0, 33)), "#ffffff", None, None, thick=0)
    return c


if __name__ == "__main__":
    from PIL import Image
    out = os.environ.get("SHEET_DIR", "/tmp")
    new = ironpaw().image(8)
    old = Image.open(os.path.join(os.path.dirname(__file__), "..", "assets", "chars", "ironpaw.png")).convert("RGBA")
    S = Image.new("RGB", (512 * 3 + 40, 512), (30, 24, 54))
    S.paste(old, (0, 0), old)
    burst = Image.new("RGB", (512, 512), (36, 26, 70))
    import math
    from PIL import ImageDraw
    d = ImageDraw.Draw(burst)
    for i in range(14):
        a0 = i * math.tau / 14
        d.polygon([(256, 300), (256 + 700 * math.cos(a0), 300 + 700 * math.sin(a0)), (256 + 700 * math.cos(a0 + 0.17), 300 + 700 * math.sin(a0 + 0.17))], fill=(190, 96, 40) if i % 2 else (222, 130, 56))
    burst.paste(new, (0, 0), new)
    S.paste(new, (532, 0), new)
    S.paste(burst, (1064, 0))
    S.save(os.path.join(out, "style_pilot.png"))
