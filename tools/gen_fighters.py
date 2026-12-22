#!/usr/bin/env python3
"""Bakes the 12 fighters (stack_models.py) and their dark copies: 48 angles x 5 poses seen from 40 degrees above.

Writes assets/chars/<id>.png, <id>_dark.png, their _slices.png (for the knock-out) and stacks.json (frame and slice sizes, read by scripts/characters.gd).
Run: python3 tools/gen_fighters.py   (contact sheet -> $SHEET_DIR/fighters_sheet.png)
"""
import json
import os
import tempfile

import numpy as np
from PIL import Image

from stack import atlas
from stack_models import FIGHTERS, POSES

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "chars")


def dark_colors(m):
    """The 'dark self': luminance mapped onto black / purple / crimson, glowing parts (eyes, gems) turned red."""
    rgb_ = m.pal / 255.0
    share = np.bincount(m.c.ravel(), minlength=len(m.pal)) / np.count_nonzero(m.c)
    mx, mn = rgb_.max(axis=-1), rgb_.min(axis=-1)
    lum = rgb_[..., 0] * 0.3 + rgb_[..., 1] * 0.59 + rgb_[..., 2] * 0.11
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    glow = (sat > 0.45) & (lum > 0.45) & (share < 0.06)   # only small bright parts: eyes, gems, flames
    lo, mid, hi = np.array([8, 4, 16.0]), np.array([64, 18, 84.0]), np.array([170, 30, 70.0])
    t = np.clip(lum, 0, 1)[..., None]
    base = np.where(t < 0.5, lo + (mid - lo) * (t / 0.5), mid + (hi - mid) * ((t - 0.5) / 0.5))
    red = np.stack([np.full_like(lum, 255), 40 + 140 * np.clip(lum - 0.5, 0, 1), np.full_like(lum, 56)], axis=-1)
    out = np.where(glow[..., None], red, base)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    sheet = Image.new("RGB", (len(FIGHTERS) * 160, 440), (87, 83, 106))
    for i, (cid, fn) in enumerate(FIGHTERS.items()):
        poses = [fn(p) for p in POSES]
        for row, suffix in enumerate(("", "_dark")):
            if suffix:
                for m in poses:
                    m.pal = dark_colors(m)
            im, meta[cid] = atlas(poses)
            meta[cid].update(w=poses[0].w, l=poses[0].l, h=poses[0].h)
            poses[0].slices().save(os.path.join(OUT, cid + suffix + "_slices.png"), optimize=True)
            im.save(os.path.join(OUT, cid + suffix + ".png"), optimize=True)
            w, h = meta[cid]["fw"], meta[cid]["fh"]
            f = im.crop((43 * w, 0, 44 * w, h)).resize((w * 4, h * 4), Image.NEAREST)
            sheet.paste(f, (i * 160 + 80 - w * 2, row * 220 + 215 - h * 4), f)
        print(cid, im.size)
    with open(os.path.join(OUT, "stacks.json"), "w") as f:
        json.dump(meta, f, indent=1)
    sheet.save(os.path.join(os.environ.get("SHEET_DIR", tempfile.gettempdir()), "fighters_sheet.png"))


if __name__ == "__main__":
    main()
