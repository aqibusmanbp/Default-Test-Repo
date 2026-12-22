#!/usr/bin/env python3
"""Cut the five Freepik vectors into moving parts.   python3 prep.py <vectors dir>   writes art/ (git-ignored: the repo is public)

Freepik ids: 10600688 school bus set (bus/a.svg), 13744654 old vehicles (cars/a.svg), 1531425 town (town/a.jpg),
1530520 paint tools (tools/a.jpg).
"""
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, ART = os.path.abspath(sys.argv[1]), os.path.join(HERE, "art")
os.makedirs(ART, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None

# 1. the set's orange moved to school bus yellow
YEL = {"FF9200": "F6A800", "FCB035": "FFC132", "FEAC02": "FBB216", "FEB401": "FFC21F", "FFCB6E": "FFDA7D", "FFD38D": "FFE4A0", "B76400": "8F6200"}
svg = open(os.path.join(SRC, "bus/a.svg"), encoding="utf-8").read()
for a, b in YEL.items():
    svg = re.sub("#" + a, "#" + b, svg, flags=re.I)
bus = os.path.join(ART, "_bus.svg")
open(bus, "w", encoding="utf-8").write(svg)
subprocess.run(["node", os.path.join(HERE, "prep.js"), bus, os.path.join(SRC, "cars/a.svg"), ART], check=True)
os.remove(bus)


def disc(src, out, cx, cy, r):
    m = Image.open(os.path.join(ART, src)).convert("RGBA").crop((round(cx - r), round(cy - r), round(cx + r), round(cy + r)))
    k = Image.new("L", (m.width * 4, m.height * 4))
    ImageDraw.Draw(k).ellipse((4, 4, k.width - 5, k.height - 5), fill=255)
    a = np.minimum(np.array(k.resize(m.size, Image.LANCZOS)), np.array(m)[..., 3])
    m.putalpha(Image.fromarray(a))
    m.save(os.path.join(ART, out))


# the bus hubs turn (5.5 px per unit; the part's box starts at x 47)
disc("bus_right.png", "hub.png", (130.5 - 47) * 5.5, (131.1 - 45) * 5.5, 11.4 * 5.5)

# 2. town: day, grey, dawn, dusk crops at output size
T = Image.open(os.path.join(SRC, "town/a.jpg")).convert("RGB")
k = 4000 / 1143


def crop(box, h, name, f=None):
    m = T.crop([round(v * k) for v in box])
    m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    if f:
        m = f(m)
    m.save(os.path.join(ART, name + ".jpg"), quality=94)


def tint(rgb, sat):
    def f(m):
        a = np.asarray(m).astype(float)
        g = a @ [0.3, 0.59, 0.11]
        a = g[..., None] * (1 - sat) + a * sat
        return Image.fromarray(np.clip(a * np.array(rgb), 0, 255).astype("uint8"))
    return f


crop((0, 0, 1500, 566), 1180, "town_day")
crop((760, 0, 1500, 566), 1180, "town_grey", lambda m: Image.fromarray(np.clip(np.asarray(m.convert("L").convert("RGB")) * 0.72 + 62, 0, 255).astype("uint8")))
crop((312, 600, 820, 1059), 1180, "town_dawn", tint((1.10, 0.84, 0.74), 0.70))
crop((1100, 482, 1500, 565), 240, "road")
crop((312, 600, 820, 1059), 1180, "town_dusk", tint((0.50, 0.50, 0.80), 0.70))

# 3. paint tools: off the white sheet, recoloured where the story needs yellow
S = Image.open(os.path.join(SRC, "tools/a.jpg")).convert("RGB")


PAL = np.array([(255, 255, 255), (255, 253, 243), (54, 211, 222), (0, 175, 185), (201, 48, 0), (221, 62, 8), (248, 97, 0), (184, 0, 0), (26, 88, 134),
                (17, 55, 83), (0, 55, 84), (233, 146, 0), (255, 193, 0)], float)


def tool(name, box, remap=(), size=900):
    m = S.crop([v * 3 for v in box])
    m = m.resize((m.width * 3, m.height * 3), Image.LANCZOS)     # recolour big and hard, then shrink: clean edges
    p = m.copy()
    ImageDraw.floodfill(p, (0, 0), (255, 0, 255), thresh=60)
    q = np.asarray(p)
    al = Image.fromarray((~((q[..., 0] == 255) & (q[..., 1] == 0) & (q[..., 2] == 255)) * 255).astype("uint8")).filter(ImageFilter.MinFilter(7))
    rgb = np.asarray(m).astype(np.int32)
    near = np.stack([((rgb - c.astype(int)) ** 2).sum(-1) for c in PAL]).argmin(0)
    if remap:                                                    # blended edge pixels take the colour beside them
        near = np.asarray(Image.fromarray(near.astype('uint8')).filter(ImageFilter.ModeFilter(15)))
    new = PAL.copy()
    for old, to in remap:
        new[((PAL - np.array(old)) ** 2).sum(-1).argmin()] = to
    m = Image.fromarray(new[near].astype("uint8"))
    m.putalpha(al)
    m = m.crop(m.getbbox())
    m.thumbnail((size, size), Image.LANCZOS)
    m.save(os.path.join(ART, name + ".png"))
    print(name, m.size)


C1, C2, RED, NAVY, GOLD = (54, 211, 222), (0, 175, 185), (201, 48, 0), (26, 88, 134), (255, 193, 0)
tool("fan", (100, 520, 390, 720))
tool("roller", (800, 465, 1035, 720), [((233, 146, 0), (222, 146, 0))])
tool("brush", (505, 475, 620, 720))
tool("bucket", (450, 150, 710, 330))
tool("bucket_y", (450, 150, 710, 330), [(C1, (252, 186, 48)), (C2, (222, 146, 0)), ((233, 146, 0), NAVY), (GOLD, (54, 116, 166))])
tool("tube", (795, 100, 1040, 330))
tool("can", (105, 1195, 300, 1410), [(RED, (252, 186, 48)), (C1, (214, 224, 232)), (C2, (150, 168, 182))])
tool("gun", (853, 1220, 1060, 1410), [((233, 146, 0), (222, 146, 0))])
tool("spray", (775, 1200, 853, 1330), [((233, 146, 0), (252, 186, 48))], 400)
