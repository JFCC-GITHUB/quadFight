#!/usr/bin/env python3
"""Bakes the sample cast and blocks and writes the self-contained sample page: python3 lab/build.py out.html"""
import base64
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import models
from stack import atlas

HERE = os.path.dirname(os.path.abspath(__file__))


def uri(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def tiles():
    """Row 0: 15 x 20 board tile per kind (front 15 high + the lit top above it). Row 1: 5 x 5 tile for the small board."""
    im = np.zeros((25, 15 * 8, 4), np.uint8)
    for k in range(8):
        fr, _, _ = models.block(k).frame(0.0)
        ys, xs = np.nonzero(fr[..., 3])
        cut = fr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        assert cut.shape[1] == 15 and 17 <= cut.shape[0] <= 20, cut.shape
        im[20 - cut.shape[0]:20, k * 15:k * 15 + 15] = cut
        c = [int(models.COLORS[k][i:i + 2], 16) for i in (0, 2, 4)]
        mini = np.empty((5, 5, 3))
        mini[:] = c
        mini[0] = np.array(c) * 0.7 + 76
        mini[4] = mini[:, 4] = np.array(c) * 0.5
        im[20:25, k * 15:k * 15 + 5, :3] = mini
        im[20:25, k * 15:k * 15 + 5, 3] = 255
    return Image.fromarray(im)


def main(out):
    data = {"fighters": {}, "blocks": [], "tiles": uri(tiles())}
    for name, fn in models.FIGHTERS.items():
        poses = [fn(p) for p in models.POSES]
        im, meta = atlas(poses)
        data["fighters"][name] = {**meta, "img": uri(im), "slices": uri(poses[0].slices())}
        print(name, im.size, meta["fw"], meta["fh"], len(data["fighters"][name]["img"]) * 3 // 4, "bytes")
        if len(sys.argv) > 2:
            im.save(os.path.join(sys.argv[2], name + ".png"))
    for k in range(8):
        data["blocks"].append({"slices": uri(models.block(k).slices())})
    old = Image.new("RGBA", (480, 60))           # today's candy blocks, for the before / after switch
    for k in range(8):
        old.paste(Image.open(os.path.join(HERE, "../assets/blocks/candy_%d.png" % k)).resize((60, 60), Image.LANCZOS), (k * 60, 0))
    data["old"] = uri(old)
    if len(sys.argv) > 2:
        tiles().save(os.path.join(sys.argv[2], "tiles.png"))
        sheet = Image.new("RGB", (4 * 330, 5 * 330), (87, 83, 106))
        for i, fn in enumerate(models.FIGHTERS.values()):
            for j, (pose, deg) in enumerate([("stand", 0), ("stand", -45), ("cast", -45), ("hit", -45), ("walk1", 150)]):
                f = Image.fromarray(fn(pose).frame(math.radians(deg))[0])
                f = f.resize((f.width * 6, f.height * 6), 0)
                sheet.paste(f, (i * 330 + 50, j * 330), f)
        sheet.save(os.path.join(sys.argv[2], "sheet.png"))
    page = open(os.path.join(HERE, "page.html"), encoding="utf-8").read()
    with open(out, "w", encoding="utf-8") as f:
        f.write(page.replace("/*DATA*/null", json.dumps(data)))
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
