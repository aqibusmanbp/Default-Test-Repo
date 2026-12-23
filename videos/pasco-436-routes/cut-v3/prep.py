#!/usr/bin/env python3
"""Pasco version 3 art, in its own colours.   python3 prep.py <vectors dir> <brand storyboard r1 frame 07.png>   writes art/ (git-ignored)

Freepik ids: 10600688 school bus set (bus/a.svg), 1531425 town (town/a.jpg). The laptop is the brand guide's, from BusPlanner's own storyboard.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, SCREEN = map(os.path.abspath, sys.argv[1:3])
ART = os.path.join(HERE, "art")
os.makedirs(ART, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
A = lambda n: os.path.join(ART, n)

bus = os.path.join(SRC, "bus/a.svg")
subprocess.run(["node", os.path.join(HERE, "prep.js"), bus, bus, os.path.join(SRC, "cars/a.svg"), ART], check=True)
for f in os.listdir(ART):
    if f.startswith("car") or f == "bus_blank.png":
        os.remove(A(f))


def disc(src, out, cx, cy, r):
    m = Image.open(A(src)).convert("RGBA").crop((round(cx - r), round(cy - r), round(cx + r), round(cy + r)))
    k = Image.new("L", (m.width * 4, m.height * 4))
    ImageDraw.Draw(k).ellipse((4, 4, k.width - 5, k.height - 5), fill=255)
    m.putalpha(Image.fromarray(np.minimum(np.array(k.resize(m.size, Image.LANCZOS)), np.array(m)[..., 3])))
    m.save(A(out))


disc("bus_right.png", "hub.png", (130.5 - 47) * 5.5, (131.1 - 45) * 5.5, 11.4 * 5.5)

# a bus with no driver: the same bus with the colour taken out
m = Image.open(A("bus_front.png")).convert("RGBA")
a = np.asarray(m).copy()
g = a[..., :3].astype(float) @ np.array([.299, .587, .114])
a[..., :3] = np.stack([np.clip(g * .84 + 34, 0, 255)] * 3, -1).round()
dark = (np.asarray(m)[..., :3].max(-1) < 70)[..., None]
a[..., :3] = np.where(dark, np.asarray(m)[..., :3], a[..., :3])
Image.fromarray(a).save(A("bus_idle.png"))

# the streets, from the top of the picture to the kerb; 2.1 output pixels to a pixel of the 1575 px preview
T = Image.open(os.path.join(SRC, "town/a.jpg")).convert("RGB")
u = T.width / 1575
for name, (x0, y0, x1, y1) in {"street_a": (0, 0, 1575, 530.5)}.items():
    c = T.crop([round(v * u) for v in (x0, y0, x1, y1)])
    c.resize((round((x1 - x0) * 2.1), round((y1 - y0) * 2.1)), Image.LANCZOS).save(A(name + ".jpg"), quality=95)

# the brand guide's laptop with the real BusPlanner Pro screen, off its plain white page
L = Image.open(SCREEN).convert("RGB")
keep = Image.new("L", L.size, 0)
ImageDraw.Draw(keep).rectangle((500, 338, 1418, 908), fill=255)             # the lid; the page's yellow line stops at its sides
ImageDraw.Draw(keep).rectangle((338, 908, 1581, 966), fill=255)             # the base
W = Image.new("RGB", L.size, "white")
W.paste(L, (0, 0), keep)
p = W.copy()
ImageDraw.floodfill(p, (0, 0), (255, 0, 255), thresh=40)
q = np.asarray(p)
out = Image.fromarray((((q == (255, 0, 255)).all(-1)) * 255).astype("uint8"))
al = Image.eval(out, lambda v: 255 - v)
W.putalpha(al)
W.crop(al.getbbox()).save(A("laptop.png"))
