#!/usr/bin/env python3
"""The town in its own colours, toned down, with a see-through sky.   python3 prep_town.py <vectors dir>   writes art/ (git-ignored)"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "art", n)
Image.MAX_IMAGE_PIXELS = None
T = Image.open(os.path.join(sys.argv[1], "town/a.jpg")).convert("RGB")
u = T.width / 1575
LUM = np.array([.299, .587, .114])
v = np.asarray(T).astype(float).copy()
R = lambda x0, y0, x1, y1: (slice(round(y0 * u), round(y1 * u)), slice(round(x0 * u), round(x1 * u)))

# the sign and badge come off the small building: it is a shop here
wall = v[R(1030, 905, 1040, 912)].reshape(-1, 3).mean(0)
v[R(1062, 872, 1148, 897)] = wall
v[R(1040, 903, 1072, 936)] = wall

# sky: flat light blues joined to the top edge of each block
small = np.asarray(Image.fromarray(v.astype("uint8")).resize((1575, 1200), Image.LANCZOS)).astype(float)
sky = (small[..., 2] > 200) & (small[..., 1] > 180) & (small[..., 0] > 105) & (small[..., 2] - small[..., 0] > 14) | (small.min(-1) > 236)
seed = np.zeros_like(sky)
seed[1] = True
seed[626, 2:860] = seed[626, 998:1573] = True
m = seed & sky
for _ in range(1500):
    n = m.copy()
    n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    n &= sky
    if (n == m).all():
        break
    m = n
k = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).resize(T.size, Image.BICUBIC)
near = np.asarray(k.filter(ImageFilter.MaxFilter(9))) > 0                          # then the edge again at full size, so it stays crisp
fine = (v[..., 2] > 200) & (v[..., 1] > 180) & (v[..., 0] > 105) & (v[..., 2] - v[..., 0] > 14) | (v.min(-1) > 236)
edge = near & (np.asarray(k.filter(ImageFilter.MinFilter(9))) < 255)
k = np.where(edge, fine & near, np.asarray(k) > 127)
k = np.asarray(Image.fromarray((k * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.BoxBlur(1))).astype(float) / 255

g = (v @ LUM)[..., None]
green = np.clip((v[..., 1] - np.maximum(v[..., 0], v[..., 2])) / 60 + ((v[..., 1] > 1.6 * v[..., 2]) & (v[..., 1] > v[..., 0])), 0, 1)[..., None]
red = np.clip((v[..., 0] - v[..., 1] - 70) / 90, 0, 1)[..., None]
s = .74 - .24 * green - .16 * red
t = g + (v - g) * s
t = t * (1 - .14 * green) + np.array([20, 62, 60]) * .14 * green                    # quieter, cooler greens
t = t * .94 + np.array([255, 250, 240]) * .06
a = 255 * (1 - k * .58)
out = Image.fromarray(np.dstack([t, a]).round().clip(0, 255).astype("uint8"), "RGBA")
cut = lambda n, x0, y0, x1, y1: out.crop([round(q * u) for q in (x0, y0, x1, y1)]).save(A(n))
cut("map.png", 375, 0, 1575, 1112)
cut("row.png", 0, 0, 1575, 522)
cut("low.png", 330, 627, 862, 1030)

# one cloud, on its own, for the exhaust
c = np.asarray(T.crop([round(q * u) for q in (232, 42, 366, 132)])).astype(float)
base = np.array([168, 222, 244.])
al = np.clip((c[..., 0] - base[0] - 4) / 30, 0, 1)
Image.fromarray(np.dstack([np.full(c.shape, 255.), al * 255]).astype("uint8"), "RGBA").save(A("puff.png"))
