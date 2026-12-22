#!/usr/bin/env python3
"""Version 2: the same vectors in BusPlanner brand colours only.   python3 prep.py <vectors dir>   writes art/ (git-ignored: the repo is public)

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

# Brand guide: BusPlanner Yellow, Yellow 200, BusPlanner Navy, Navy 100, white. In between: tints of those, for shading only.
YELLOW, Y200, NAVY, N100, WHITE = [np.array(c, float) for c in ((252, 186, 48), (254, 235, 192), (0, 39, 76), (226, 236, 244), (255, 255, 255))]


def ramp(lum, stops):
    """lum 0..1 to a colour through (position, colour) stops"""
    p = [q for q, _ in stops]
    return np.stack([np.interp(lum, p, [c[k] for _, c in stops]) for k in range(3)], -1)


BLUE = [(0, NAVY), (.10, NAVY), (.86, N100), (1, WHITE)]
GOLD_R = [(0, NAVY), (.35, NAVY * .22 + YELLOW * .78), (.62, NAVY * .10 + YELLOW * .90), (.68, YELLOW), (.74, YELLOW), (.90, Y200), (1, WHITE)]


def brand(rgb, gold=True, blue=BLUE):
    """any colour to the brand: yellows and oranges to the yellow ramp, the rest to navy tints, by lightness"""
    a = np.asarray(rgb, float)
    lum = a @ np.array([.299, .587, .114]) / 255
    out = ramp(lum, blue)
    if gold:
        mx, mn = a.max(-1), a.min(-1)
        d = np.maximum(mx - mn, 1e-6)
        hue = np.where(mx == a[..., 0], (a[..., 1] - a[..., 2]) / d * 60, 999)
        g = (hue > 22) & (hue < 62) & (d > 45)
        out = np.where(g[..., None], ramp(lum, GOLD_R), out)
    return out


def svg_brand(src, dst, **kw):
    t = open(os.path.join(SRC, src), encoding="utf-8").read()
    t = re.sub("#([0-9a-fA-F]{6})\\b", lambda m: "#%02X%02X%02X" % tuple(int(round(v)) for v in brand([int(m[1][i:i + 2], 16) for i in (0, 2, 4)], **kw)), t)
    p = os.path.join(ART, dst)
    open(p, "w", encoding="utf-8").write(t.replace("<svg ", '<svg fill="#00274C" ', 1))
    return p


# 1. buses in brand yellow, one unpainted for the spray scene; vehicles in navy tints
PALE = [(0, NAVY), (.12, NAVY), (.5, N100 * .72 + NAVY * .28), (.72, N100), (1, WHITE)]
files = [svg_brand("bus/a.svg", "_bus.svg"), svg_brand("bus/a.svg", "_blank.svg", gold=False, blue=PALE), svg_brand("cars/a.svg", "_cars.svg", gold=False)]
subprocess.run(["node", os.path.join(HERE, "prep.js"), *files, ART], check=True)
for f in files:
    os.remove(f)
# the point of the scene is that every vehicle looked different: each gets its own share of the palette
for n, stops in {"car9": [(0, NAVY), (.25, NAVY), (.45, NAVY * .55 + N100 * .45), (1, WHITE)], "car3": [(0, NAVY), (.45, NAVY * .8 + N100 * .2), (1, N100)],
                 "car5": [(0, NAVY), (.3, NAVY), (.7, Y200 * .92), (.85, Y200), (1, WHITE)], "car2": [(0, NAVY), (.55, N100 * .8 + NAVY * .2), (.75, WHITE), (1, WHITE)],
                 "car1": [(0, NAVY), (.3, NAVY * .3 + Y200 * .7), (.6, Y200), (1, WHITE)]}.items():
    p = os.path.join(ART, n + ".png")
    m = Image.open(p).convert("RGBA")
    a = np.asarray(m).copy()
    a[..., :3] = ramp(a[..., :3] @ np.array([.299, .587, .114]) / 255, stops).astype("uint8")
    Image.fromarray(a).save(p)


mix_ = lambda t: NAVY * (1 - t) + N100 * t
# the opening: the same bus in the colours it could have been
for n, stops in {"bus_navy": [(0, NAVY * .55), (.12, NAVY * .55), (.5, mix_(.55)), (.72, mix_(.16)), (.9, mix_(.22)), (1, N100)],
                 "bus_cream": [(0, NAVY), (.12, NAVY), (.5, N100 * .72 + NAVY * .28), (.72, Y200 * .93), (.9, Y200), (1, WHITE)]}.items():
    m = Image.open(os.path.join(ART, "bus_blank.png")).convert("RGBA")
    a = np.asarray(m).copy()
    a[..., :3] = ramp(a[..., :3] @ np.array([.299, .587, .114]) / 255, stops).astype("uint8")
    Image.fromarray(a).save(os.path.join(ART, n + ".png"))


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


def tone(*stops):
    return lambda m: Image.fromarray(ramp(np.asarray(m, float) @ np.array([.299, .587, .114]) / 255, stops).astype("uint8"))


mix = lambda t: NAVY * (1 - t) + N100 * t
crop((0, 0, 1500, 566), 1180, "town_day", tone((0, NAVY), (.2, mix(.18)), (.55, mix(.52)), (.82, N100), (1, WHITE)))
crop((760, 0, 1500, 566), 1180, "town_grey", tone((0, mix(.62)), (.5, mix(.86)), (.8, N100 * .5 + WHITE * .5), (1, WHITE)))
crop((312, 600, 820, 1059), 1180, "town_dawn", tone((0, NAVY), (.25, NAVY * .55 + Y200 * .45), (.55, NAVY * .28 + Y200 * .72), (.82, Y200), (1, WHITE)))
crop((312, 600, 820, 1059), 1180, "town_dusk", tone((0, NAVY * .7), (.3, mix(.06)), (.8, mix(.20)), (1, mix(.55))))
crop((1100, 482, 1500, 565), 240, "road", tone((0, NAVY), (.2, mix(.18)), (.55, mix(.52)), (.82, N100), (1, WHITE)))

# 3. paint tools: off the white sheet, recoloured where the story needs yellow
S = Image.open(os.path.join(SRC, "tools/a.jpg")).convert("RGB")


PAL = np.array([(255, 255, 255), (255, 253, 243), (54, 211, 222), (0, 175, 185), (201, 48, 0), (221, 62, 8), (248, 97, 0), (184, 0, 0), (26, 88, 134),
                (17, 55, 83), (0, 55, 84), (233, 146, 0), (255, 193, 0)], float)

SHADE = NAVY * .13 + YELLOW * .87
TOOL = np.array([WHITE, WHITE, mix(.78), mix(.52), NAVY, mix(.12), mix(.28), NAVY, mix(.12), NAVY, NAVY, SHADE, YELLOW])


def tool(name, box, remap=(), size=900):
    m = S.crop([v * 3 for v in box])
    m = m.resize((m.width * 3, m.height * 3), Image.LANCZOS)     # recolour big and hard, then shrink: clean edges
    p = m.copy()
    ImageDraw.floodfill(p, (0, 0), (255, 0, 255), thresh=60)
    q = np.asarray(p)
    al = Image.fromarray((~((q[..., 0] == 255) & (q[..., 1] == 0) & (q[..., 2] == 255)) * 255).astype("uint8")).filter(ImageFilter.MinFilter(7))
    rgb = np.asarray(m).astype(np.int32)
    near = np.stack([((rgb - c.astype(int)) ** 2).sum(-1) for c in PAL]).argmin(0)
    if True:                                                     # blended edge pixels take the colour beside them
        near = np.asarray(Image.fromarray(near.astype('uint8')).filter(ImageFilter.ModeFilter(15)))
    new = TOOL.copy()
    for old, to in remap:
        new[((PAL - np.array(old)) ** 2).sum(-1).argmin()] = to
    m = Image.fromarray(new[near].astype("uint8"))
    m.putalpha(al)
    m = m.crop(m.getbbox())
    m.thumbnail((size, size), Image.LANCZOS)
    m.save(os.path.join(ART, name + ".png"))
    print(name, m.size)


C1, C2, RED, ORANGE, GOLD, STEEL = (54, 211, 222), (0, 175, 185), (201, 48, 0), (233, 146, 0), (255, 193, 0), (26, 88, 134)
ImageDraw.floodfill(S, (224 * 3, 686 * 3), STEEL, thresh=60)     # the fan's rivet hole, so it shows on white cards
tool("fan", (100, 520, 390, 720), [((221, 62, 8), YELLOW), ((201, 48, 0), SHADE), ((248, 97, 0), Y200), (GOLD, WHITE), (ORANGE, mix(.8))])
tool("roller", (800, 465, 1035, 720))
tool("brush", (505, 475, 620, 720))
tool("bucket", (450, 150, 710, 330))
tool("bucket_y", (450, 150, 710, 330), [(C1, YELLOW), (C2, SHADE), (ORANGE, mix(.12)), (GOLD, mix(.35)), (STEEL, NAVY)])
tool("can", (105, 1195, 300, 1410), [(RED, YELLOW), (C1, N100), (C2, mix(.62))])
tool("gun", (853, 1220, 1060, 1410))
tool("spray", (775, 1200, 853, 1330), [(ORANGE, YELLOW)], 400)
