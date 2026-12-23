#!/usr/bin/env python3
"""Pasco cut: take the brand-coloured Freepik art made for video 3 and add a bus with no driver (no yellow).

    python3 prep.py            run storyboards/why-school-buses-yellow/cut-v2/prep.py first
"""
import os
import shutil

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "../../../storyboards/why-school-buses-yellow/cut-v2/art")
ART = os.path.join(HERE, "art")
NAVY, N100, WHITE = (np.array(c, float) for c in ((0, 39, 76), (226, 236, 244), (255, 255, 255)))

os.makedirs(ART, exist_ok=True)
for n in ("bus_right.png", "bus_left.png", "bus_front.png", "hub.png", "town_day.jpg", "town_dawn.jpg"):
    shutil.copy(os.path.join(SRC, n), ART)

# the parked bus: every yellow becomes a pale navy tint, the rest stays
m = Image.open(os.path.join(ART, "bus_front.png")).convert("RGBA")
a = np.asarray(m).copy()
c = a[..., :3].astype(float)
lum = c @ np.array([.299, .587, .114]) / 255
mix = lambda t: NAVY * (1 - t) + N100 * t
stops = [(0, NAVY), (.2, mix(.3)), (.5, mix(.62)), (.72, mix(.84)), (.9, mix(.95)), (1, WHITE)]
new = np.stack([np.interp(lum, [p for p, _ in stops], [v[k] for _, v in stops]) for k in range(3)], -1)
yellow = np.clip((c[..., 0] - c[..., 2] - 12) / 40, 0, 1)[..., None]
a[..., :3] = (c * (1 - yellow) + new * yellow).round().astype("uint8")
Image.fromarray(a).save(os.path.join(ART, "bus_parked.png"))
