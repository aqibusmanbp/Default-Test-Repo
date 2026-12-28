#!/usr/bin/env python3
"""Streets in BusPlanner navy midtones for the blog posts.   python3 prep.py <vectors dir>   writes art/ (git-ignored)
Freepik ids: 1531425 town (town/a.jpg), 10600688 school bus set (already cut out by cut-v3/prep.py)."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "art", n)
Image.MAX_IMAGE_PIXELS = None
T = Image.open(os.path.join(sys.argv[1], "town/a.jpg")).convert("RGB")
u = T.width / 1575
N, P, Y = np.array([0, 39, 76.]), np.array([226, 236, 244.]), np.array([252, 186, 48.])
LUM = np.array([.299, .587, .114])


def tones(lum, stops):
    t = np.interp(lum, [x for x, _ in stops], [y for _, y in stops])[..., None]
    return N * (1 - t) + P * t


def grow(m, ok, steps):
    for _ in range(steps):
        n = m.copy()
        n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        n &= ok
        if (n == m).all():
            break
        m = n
    return m


def airy(v):
    return (v[..., 2] > 205) & (v[..., 1] > 185) & (v[..., 2] >= v[..., 0] - 2) & ((v[..., 2] - v[..., 0] > 18) | (v.min(-1) > 228))


def scene(box, scale):
    """a crop at output size and its sky mask (light blue joined to the top edge)"""
    c = T.crop([round(q * u) for q in box]).resize((round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale)), Image.LANCZOS)
    s = airy(np.asarray(c.resize((c.width // 4, c.height // 4), Image.LANCZOS)).astype(float))
    s[0] = True
    seed = np.zeros_like(s)
    seed[0] = True
    seed = Image.fromarray((grow(seed, s, 1500) * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).resize(c.size, Image.NEAREST)
    v = np.asarray(c).astype(float)
    s = airy(v)
    s[0] = True
    m = Image.fromarray((grow(np.asarray(seed) > 0, s, 14) * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.BoxBlur(.7))
    return v, np.asarray(m).astype(float)[..., None] / 255


SKY = [(.70, -.10), (.775, -.07), (.816, 0), (.87, .06), (1, .18)]               # around the sky's own tone
TOWN = [(0, 0), (.25, .06), (.45, .20), (.55, .40), (.68, .45), (.8, .52), (.9, .76), (1, .90)]
v, s = scene((0, 0, 1575, 530.5), 2.1)
for name, sky, town in (("street", .34, 1), ("street_dusk", .10, .42), ("street_dawn", .30, .80), ("street_day", .44, 1.0)):
    lum = v @ LUM / 255
    a = tones(lum, [(x, max(0, sky + d * (.6 if name == "street_dusk" else 1))) for x, d in SKY])
    b = tones(lum, [(x, min(1, y * town)) for x, y in TOWN])
    if name != "street_day":                                                      # no clouds where the words go
        a = np.minimum(a, tones(np.array(0.), [(0, sky), (1, sky)]))
    Image.fromarray((a * s + b * (1 - s)).round().astype("uint8")).save(A(name + ".jpg"), quality=94)

# one house, early morning, with one window lit: the student waiting inside
box = (1196, 640, 1575, 1030)
v, s = scene(box, 2.95)
lum = v @ LUM / 255
out = tones(lum, [(x, max(0, .16 + d * .7)) for x, d in SKY]) * s + tones(lum, [(x, y * .62) for x, y in TOWN]) * (1 - s)
f = 2.95
x0, y0, x1, y1 = [(q - o) * f for q, o in zip((1266, 921, 1300, 974), (box[0], box[1]) * 2)]
k = Image.new("L", (out.shape[1], out.shape[0]), 0)
d = ImageDraw.Draw(k)
d.rounded_rectangle((x0, y0, x1, y1), 50, fill=255)
d.rectangle((x0, (y0 + y1) / 2, x1, y1), fill=255)
glass = (v[..., 2] - v[..., 0] > 60)                                              # the panes, not the white bars
g = (np.asarray(k) > 0) & glass
g = np.asarray(Image.fromarray((g * 255).astype("uint8")).filter(ImageFilter.BoxBlur(1))).astype(float)[..., None] / 255
out = out * (1 - g) + (Y * .72 + np.array([255, 255, 255.]) * .28) * g
Image.fromarray(out.round().astype("uint8")).save(A("house.jpg"), quality=94)

# the parked bus: the same bus with its lamps off
m = np.asarray(Image.open(A("bus_front.png")).convert("RGBA")).copy()
yy, xx = np.mgrid[:m.shape[0], :m.shape[1]]
for cx, cy, r in ((122.6, 522, 36), (179, 580, 23), (733, 580, 23), (789, 522, 36)):
    z = ((xx - cx) ** 2 + (yy - cy) ** 2) < r ** 2
    y = z & (m[..., 0] > 200) & (m[..., 1] > 170) & (m[..., 2] < 235)
    g = m[..., :3].astype(float) @ LUM
    m[y, :3] = (g[y, None] * np.array([.66, .70, .74])).astype("uint8")
Image.fromarray(m).save(A("bus_off.png"))
