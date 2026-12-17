"""Cut the approved bus out of its street scene (numpy only, no blur)."""
import sys
import numpy as np
from PIL import Image, ImageDraw

SRC = sys.argv[1]
OUT = sys.argv[2]

im = Image.open(SRC).convert("RGBA")
a = np.array(im).astype(np.int32)
R, G, B, A = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
H, W = A.shape

# What counts as the bus: its yellows and oranges, its navy trim and tyres,
# its reds. Everything else may be background if it touches the outside.
mx = np.maximum(np.maximum(R, G), B)
mn = np.minimum(np.minimum(R, G), B)
sat = (mx - mn) / np.maximum(mx, 1)
yellow = (R > 170) & (G > 110) & (B < 175) & (R > B + 80)
navy = (G < 64) & (R < 60) & (mx < 90)
red = (R > 150) & (G < 110) & (B < 110)
bus_like = yellow | navy | red

# hard outer limit: a generous outline round the bus and its mirrors
lim = Image.new("L", (W, H), 0)
ImageDraw.Draw(lim).polygon(
    [(88, 840), (180, 760), (232, 702), (330, 684), (520, 686), (985, 768),
     (1000, 800), (1000, 1045), (900, 1062), (896, 1108), (770, 1108),
     (700, 1098), (520, 1098), (505, 1138), (380, 1140), (240, 1128),
     (120, 1128), (92, 1060)], fill=255)
inside = np.array(lim) > 0

bg_ok = ~bus_like
# seeds: the transparent sky, everything outside the outline, and the pockets
# the mirror arms close off
seed = (A == 0) | ~inside
for (x, y) in [(150, 905), (140, 945), (205, 820), (210, 850), (205, 790), (125, 930),
               (560, 1080), (700, 1080), (560, 1065), (750, 1085), (900, 1080)]:
    seed[y, x] = True

reach = seed & (bg_ok | ~inside)
prev = -1
it = 0
while True:
    grow = reach.copy()
    grow[1:, :] |= reach[:-1, :]
    grow[:-1, :] |= reach[1:, :]
    grow[:, 1:] |= reach[:, :-1]
    grow[:, :-1] |= reach[:, 1:]
    grow &= (bg_ok | ~inside | seed)
    n = int(grow.sum())
    reach = grow
    it += 1
    if n == prev:
        break
    prev = n

mask = inside & ~reach & (A > 0)
print("iterations", it, "bus px", int(mask.sum()))


S = 4
def cover(draw_fn):
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    draw_fn(d, S)
    return np.array(big.resize((W, H), Image.BOX)).astype(np.float32) / 255.0

def tyres(d, s):
    def ell(cx, cy, rx, ry):
        d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255)
    d.polygon([(x * s, y * s) for x, y in [(104, 1021), (392, 1021), (392, 1083), (236, 1083),
              (127, 1068), (112, 1063), (105, 1055)]], fill=255)
    ell(182, 1075, 54, 44)
    ell(449, 1065, 55, 67)
    d.rectangle([498 * s, 960 * s, 516 * s, 1092 * s], fill=255)
    ell(642, 1058, 48, 34)
    ell(835, 1052, 60, 48)
    d.polygon([(x * s, y * s) for x, y in [(516, 1044), (885, 1040), (885, 1066), (516, 1070)]], fill=255)
    d.rectangle([880 * s, 1030 * s, 897 * s, 1076 * s], fill=255)
    ell(452, 1050, 60, 80)
    ell(835, 1045, 62, 60)
    d.rounded_rectangle([110 * s, 974 * s, 147 * s, 1006 * s], radius=6 * s, fill=255)

def hubs(d, s):
    d.ellipse([(850 - 24) * s, (1046 - 34) * s, (850 + 24) * s, (1046 + 34) * s], fill=255)
    d.ellipse([(462 - 34) * s, (1068 - 44) * s, (462 + 34) * s, (1068 + 44) * s], fill=255)

def mirrors(d, s):
    def ln(p, q, w=4):
        d.line([(p[0] * s, p[1] * s), (q[0] * s, q[1] * s)], fill=255, width=int(w * s))
        for c in (p, q):
            r = w * s / 2
            d.ellipse([c[0] * s - r, c[1] * s - r, c[0] * s + r, c[1] * s + r], fill=255)
    d.rounded_rectangle([186 * s, 785 * s, 211 * s, 835 * s], radius=4 * s, fill=255)
    d.rounded_rectangle([186 * s, 840 * s, 210 * s, 865 * s], radius=4 * s, fill=255)
    ln((197.5, 773), (236, 773)); ln((197.5, 773), (197.5, 787))
    ln((197.5, 863), (197.5, 875)); ln((197.5, 875), (232, 875))
    d.ellipse([(116 - 19) * s, (875 - 19) * s, (116 + 19) * s, (875 + 19) * s], fill=255)
    ln((111, 892), (129, 951)); ln((114, 896), (157, 926))
    d.rounded_rectangle([124 * s, 945 * s, 136 * s, 960 * s], radius=2 * s, fill=255)

t_cov = cover(tyres)
m_cov = cover(mirrors)
light = mx > 112
head = np.zeros_like(light); head[970:1010, 105:150] = True
t_cov = np.where(light & ~yellow & ~head, 0, t_cov)
t_cov = np.maximum(t_cov, cover(hubs))

# the colour-flood mask, one pixel in, edges averaged over 3x3
m = mask.copy()
er = m.copy()
er[1:, :] &= m[:-1, :]
er[:-1, :] &= m[1:, :]
er[:, 1:] &= m[:, :-1]
er[:, :-1] &= m[:, 1:]
f = er.astype(np.float32)
pad = np.pad(f, 1, mode="edge")
soft = sum(pad[dy:dy + H, dx:dx + W] for dy in range(3) for dx in range(3)) / 9.0
# the mirror area is drawn, not flooded
# background left inside the mirror pockets: only where no bus colour is
pocket = np.zeros_like(soft, bool)
pocket[740:915, 80:186] = True
pocket[915:945, 80:140] = True
pocket[740:770, 186:240] = True
soft = np.where(pocket & ~yellow, 0, soft)
alpha = np.maximum(np.maximum(soft, t_cov), m_cov)

rgb = np.array(im)[..., :3].astype(np.float32)
navy_rgb = np.array([26, 44, 62], np.float32)
paint = m_cov > 0.5
rgb[paint] = navy_rgb
# the roof edge: the source fades it into a white sky; keep it yellow, drop faint dust
oa = A.astype(np.float32) / 255.0
alpha = alpha * np.where(A < 90, 0, oa)
rgb_src = np.array(im)[..., :3].astype(np.int32)
fringe = (A < 255) & (A > 0) & (mx > 170) & (sat < 0.45)
# drop islands under 150 px
from collections import deque
on = alpha > 0.02
seen = np.zeros_like(on)
for y0, x0 in zip(*np.nonzero(on)):
    if seen[y0, x0]:
        continue
    comp = []
    q = deque([(y0, x0)]); seen[y0, x0] = True
    while q:
        y, x = q.popleft(); comp.append((y, x))
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and on[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True; q.append((yy, xx))
    if len(comp) < 150:
        ys, xs = zip(*comp); alpha[list(ys), list(xs)] = 0
rgb[fringe] = np.array([248, 186, 44], np.float32)
out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), np.clip(alpha * 255, 0, 255).astype(np.uint8)])
img = Image.fromarray(out)
bbox = img.getbbox()
print("bbox", bbox)
img.crop(bbox).save(OUT)
