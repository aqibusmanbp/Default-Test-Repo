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
SOFT = (.50, .34)
for name, (x0, y0, x1, y1) in {"street_a": (0, 0, 1575, 530.5)}.items():
    c = T.crop([round(v * u) for v in (x0, y0, x1, y1)])
    c = c.resize((round((x1 - x0) * 2.1), round((y1 - y0) * 2.1)), Image.LANCZOS)
    v = np.asarray(c).astype(float)                                         # softer than the stock file, so the bus and the words lead: less colour, then a light veil
    v = v @ np.array([[.299], [.587], [.114]]) * (1 - SOFT[0]) + v * SOFT[0]
    v = v * (1 - SOFT[1]) + np.array([238, 243, 247]) * SOFT[1]
    Image.fromarray(v.round().astype("uint8")).save(A(name + ".jpg"), quality=95)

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

# version 3, round 3: the laptop's screen is live, so its picture is cut out, and the driverless bus from the side
fx, fy = al.getbbox()[:2]
lap = np.asarray(Image.open(A("laptop.png"))).copy()
sx, sy, sw, sh = 517 - fx, 359 - fy, 884, 544
lap[sy:sy + sh, sx:sx + sw] = (255, 255, 255, 255)
# it has to stand off a white, a pale and a navy page: a space-grey base, less wide, and a metal edge on the black lid
y0 = 908 - fy
base = Image.fromarray(lap[y0:]).resize((1092, lap.shape[0] - y0), Image.LANCZOS)
b = np.asarray(base).copy()
b[..., :3] = (b[..., :3] * .60 + np.array([4, 10, 18])).round()
off = (lap.shape[1] - 1092) // 2
new = lap[:, off:off + 1092].copy()
new[y0:] = b
on = new[:y0, :, 3] > 128
core = on.copy()
for _ in range(4):
    q = core.copy()
    q[1:] &= core[:-1]; q[0] = False; q[:, 1:] &= core[:, :-1]; q[:, :-1] &= core[:, 1:]
    core = q
new[:y0][on & ~core] = (142, 152, 163, 255)
sx -= off
Image.fromarray(new).save(A("laptop.png"))
print("laptop", new.shape[1], new.shape[0], "screen", sx, sy, sw, sh)


def idle(src, out):
    m = np.asarray(Image.open(A(src)).convert("RGBA")).copy()
    g = m[..., :3].astype(float) @ np.array([.299, .587, .114])
    n = np.stack([np.clip(g * .84 + 34, 0, 255)] * 3, -1).round()
    m[..., :3] = np.where((m[..., :3].max(-1) < 70)[..., None], m[..., :3], n)
    Image.fromarray(m).save(A(out))


idle("bus_right.png", "bus_right_idle.png")

# three real screens from BusPlanner's own screenshot library (<vectors dir>/../ui). Each keeps its product labels; a school's name is taken off whole.
UI = os.path.join(SRC, "..", "ui")
shot = lambda n: Image.open(os.path.join(UI, n)).convert("RGB")
near = lambda a, c, d: (np.abs(a.astype(int) - np.array(c)).max(-1) <= d)


def grow(k, n):
    for _ in range(n):
        q = k.copy()
        q[1:] |= k[:-1]; q[:-1] |= k[1:]; q[:, 1:] |= k[:, :-1]; q[:, :-1] |= k[:, 1:]
        k = q
    return k


shot("stops.png").save(A("ui_stops.png"))
g = shot("gps.png")
g.save(A("ui_gps.png"))
a = np.asarray(g).copy()                                                    # the same screen before the actual path is drawn
r_, g_, b_ = (a[..., i].astype(int) for i in range(3))
pur = (b_ > 110) & (g_ < 110) & (b_ - g_ > 60) & (r_ < 190) & (b_ - r_ > 30)
yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
pur &= (xx > 100) & ~((xx < 100) & (yy < 460)) & ~((xx < 380) & (yy < 366))
k = grow(pur, 2) & ~((xx < 380) & (yy < 366)) & (xx > 98)
green = (g_ > 180) & (r_ < 90) & (b_ < 90)
solid = grow(green, 5) & k & ~((xx > 500) & (yy > 236)) & ~((xx > 452) & (yy > 400))
a[k & ~solid] = (255, 255, 255)
a[solid] = (0, 214, 0)
dots = Image.new("L", g.size, 0)
ImageDraw.Draw(dots).line([(500, 236), (530, 244), (590, 262), (640, 284), (680, 309), (723, 345), (775, 373), (806, 388), (808, 402), (750, 416), (700, 440), (650, 476),
                           (622, 496), (570, 491), (510, 476), (454, 463)], fill=255, width=17, joint="curve")
a[(np.asarray(dots) > 0) & (a.max(-1) < 95)] = (255, 255, 255)
for x0, y0 in ((706, 27), (793, 31)):                                       # the two stop pins are blue, not the path
    a[y0:y0 + 19, x0:x0 + 25] = np.asarray(g)[y0:y0 + 19, x0:x0 + 25]
Image.fromarray(a).save(A("ui_gps0.png"))

c = shot("chart.png").crop((0, 0, 1176, 723))
d = np.asarray(c).copy()
d[66:92, 480:1140] = 255
Image.fromarray(d).save(A("ui_chart.png"))
d[100:383, 480:855] = 255
d[182:266, 868:1102] = 255
Image.fromarray(d).save(A("ui_chart0.png"))
