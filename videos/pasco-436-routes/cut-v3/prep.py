#!/usr/bin/env python3
"""Pasco version 3 art, in its own colours.   python3 prep.py <vectors dir> <booth storyboard frame 08.png>   writes art/ (git-ignored)

Freepik ids: 10600688 school bus set (bus/a.svg), 1531425 town (town/a.jpg). The laptop is BusPlanner's own booth-video frame.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
for name, (x0, y0, x1, y1) in {"street_a": (0, 0, 1575, 530.5), "street_b": (331, 625, 862, 1038)}.items():
    c = T.crop([round(v * u) for v in (x0, y0, x1, y1)])
    c.resize((round((x1 - x0) * 2.1), round((y1 - y0) * 2.1)), Image.LANCZOS).save(A(name + ".jpg"), quality=95)

# the bushes of the same street, cut out for the near verge
for name, (x0, y0, x1, y1) in {"bush": (1124, 976, 1201, 1020), "shrub": (1299, 974, 1327, 1021)}.items():
    c = T.crop([round(v * u) for v in (x0, y0, x1, y1)])
    q = np.asarray(c).astype(int)
    green = (q[..., 1] - q[..., 2] > 45) & (q[..., 1] > q[..., 0]) & (np.abs(q - (179, 210, 70)).max(-1) > 9)
    k = Image.fromarray((green * 255).astype("uint8")).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(9))
    out = Image.new("L", (c.width + 2, c.height + 2))                       # solid: everything the outside cannot reach
    out.paste(k, (1, 1))
    ImageDraw.floodfill(out, (0, 0), 128)
    k = out.point(lambda v: 0 if v == 128 else 255).crop((1, 1, c.width + 1, c.height + 1))
    k = k.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15)).resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c = c.resize(k.size, Image.LANCZOS)
    c.putalpha(k)
    c.crop(k.getbbox()).save(A(name + ".png"))

# the real BusPlanner screen on its laptop, off the flat background
L = Image.open(SCREEN).convert("RGB").crop((806, 217, 1894, 863))
p = L.copy()
for xy in ((0, 0), (L.width - 1, 0), (0, L.height - 1), (L.width - 1, L.height - 1)):
    ImageDraw.floodfill(p, xy, (255, 0, 255), thresh=12)
q = np.asarray(p)
al = (~((q[..., 0] == 255) & (q[..., 1] == 0) & (q[..., 2] == 255)) * 255).astype("uint8")
L.putalpha(Image.fromarray(al))
L.save(A("laptop.png"))
