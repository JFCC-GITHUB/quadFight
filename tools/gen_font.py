#!/usr/bin/env python3
"""Cuts Noto Sans TC down to the Chinese characters used in scripts/*.gd -> assets/fonts/NotoSansTC-subset.ttf
Run after adding Chinese text:  python3 tools/gen_font.py NotoSansTC[wght].ttf   (pip install fonttools; the font comes from
raw.githubusercontent.com/google/fonts/main/ofl/notosanstc/)"""
import glob
import os
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
text = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "scripts", "*.gd")))
chars = set(re.findall(r"[\u3000-\u9fff\uff00-\uffef]", text))
font = instancer.instantiateVariableFont(TTFont(sys.argv[1]), {"wght": 800})
cut = subset.Subsetter(subset.Options())
cut.populate(text="".join(chars))
cut.subset(font)
font.save(os.path.join(ROOT, "assets", "fonts", "NotoSansTC-subset.ttf"))
assert chars <= {chr(c) for c in font.getBestCmap()}, "characters missing from the font"
print(len(chars), "characters")
