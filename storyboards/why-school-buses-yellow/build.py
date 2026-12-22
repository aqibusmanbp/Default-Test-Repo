"""Builds the storyboard for video 3, "Why are school buses yellow?".

Run:  python3 build.py   (writes index.html beside this file)

Every frame is drawn on the 1080 x 1920 Shorts grid. Scenes are inline SVG in
the flat vector style of the seven references in assets/refs; text sits on top
as HTML so captions wrap and the marker shapes follow the words.
"""
import base64
import colorsys
import html
import json
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def b64(path):
    with open(os.path.join(HERE, path), "rb") as fh:
        return base64.b64encode(fh.read()).decode()


# ---------------------------------------------------------------- palette
NAVY = "#00274C"
NAVY2 = "#1E3355"
GOLD = "#FCBA30"
BUS, BUS_HI, BUS_LO = "#F9B934", "#FFCC52", "#EAA423"
WIN, WIN_HI = "#E4EBF4", "#F5F8FC"
PAX = "#B3C2D7"
FLOOR, FLOOR_HI, FLOOR_SH, FLOOR_LN = "#F8F1E4", "#FCF8F1", "#EADFCB", "#F1E7D6"
B1, B2, B3, B4 = "#E3E9F2", "#D2DCE9", "#C1CFE2", "#AFC0D8"
# 1939: muted, archival
A_FLOOR, A_FLOOR_LN, A_SH = "#EFE8DA", "#E6DCCA", "#DCCDB3"
A1, A2, A3, A4 = "#E4DBCB", "#D6CAB5", "#C7B89F", "#B8A88E"
WOOD_T, WOOD_F, WOOD_L = "#B48E68", "#8F6D4F", "#7C5E44"
RED = "#D64534"
GREEN = "#2E9E5B"   # the check badge in shot 6


def cq(px):
    """Frame pixels to container-query width units."""
    return f"{px / 10.8:.3f}cqw"


def pct_y(y):
    return f"{y / 19.2:.3f}%"


def pct_x(x):
    return f"{x / 10.8:.3f}%"


# ---------------------------------------------------------------- helpers
def shade(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


def tint(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r + (255 - r) * f), int(g + (255 - g) * f), int(b + (255 - b) * f))


def windows_grid(x0, y0, cols, rows, w, h, gx, gy, fill):
    return "".join(f'<rect x="{x0 + c * (w + gx)}" y="{y0 + r * (h + gy)}" width="{w}" height="{h}" rx="2" fill="{fill}"/>'
                   for r in range(rows) for c in range(cols))


def framed_windows(x0, y0, cols, rows, w, h, gx, gy, frame, glass, sill, bar):
    """Windows with a frame, a cross bar and a sill."""
    o = []
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * (w + gx), y0 + r * (h + gy)
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{frame}"/>'
                     f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" rx="2" fill="{glass}"/>'
                     f'<rect x="{x + w / 2 - 1.5:.1f}" y="{y + 4}" width="3" height="{h - 8}" fill="{bar}"/>'
                     f'<rect x="{x + 4}" y="{y + h * 0.45:.1f}" width="{w - 8}" height="3" fill="{bar}"/>'
                     f'<polygon points="{x + 6},{y + 6} {x + w * 0.42:.1f},{y + 6} {x + 6},{y + h * 0.4:.1f}" fill="#FFFFFF" fill-opacity=".45"/>'
                     f'<rect x="{x - 4}" y="{y + h}" width="{w + 8}" height="6" rx="2" fill="{sill}"/>')
    return "".join(o)


# ---------------------------------------------------------------- scenery
def sky(kind="now"):
    return f'<rect width="1080" height="1920" fill="url(#{"gSky" if kind == "now" else "gSkyA"})"/>'


def floor(fy=1150, kind="now"):
    base, line = (FLOOR, FLOOR_LN) if kind == "now" else (A_FLOOR, A_FLOOR_LN)
    return (f'<rect y="{fy}" width="1080" height="{1920 - fy}" fill="{base}"/>'
            f'<rect y="{fy}" width="1080" height="8" fill="{line}"/>')


def tree(x, fy, h=150, r=60, tone=B3, dark=B4, light=B2, trunk=B4):
    """A round tree in three tones: shade low right, highlight high left."""
    cy = fy - h
    o = [f'<path d="M{x - 6} {fy}L{x - 3} {cy}H{x + 3}L{x + 6} {fy}Z" fill="{trunk}"/>',
         f'<path d="M{x} {fy - h * 0.45:.0f}L{x + r * 0.42:.0f} {fy - h * 0.8:.0f}M{x} {fy - h * 0.6:.0f}L{x - r * 0.36:.0f} {fy - h * 0.9:.0f}" stroke="{trunk}" stroke-width="5" stroke-linecap="round"/>']
    blobs = [(0, 0, r), (-r * 0.62, r * 0.3, r * 0.7), (r * 0.64, r * 0.26, r * 0.74), (r * 0.05, -r * 0.55, r * 0.68)]
    for dx, dy, rr in blobs:
        o.append(f'<circle cx="{x + dx + r * 0.1:.0f}" cy="{cy + dy + r * 0.12:.0f}" r="{rr:.0f}" fill="{dark}"/>')
    for dx, dy, rr in blobs:
        o.append(f'<circle cx="{x + dx:.0f}" cy="{cy + dy:.0f}" r="{rr * 0.94:.0f}" fill="{tone}"/>')
    o.append(f'<circle cx="{x - r * 0.24:.0f}" cy="{cy - r * 0.62:.0f}" r="{r * 0.3:.0f}" fill="{light}"/>'
             f'<circle cx="{x - r * 0.72:.0f}" cy="{cy + r * 0.2:.0f}" r="{r * 0.22:.0f}" fill="{light}"/>')
    return "".join(o)


def poplar(x, fy, h=210, w=74, tone=B3, dark=B4, trunk=B4):
    """A tall tree as in reference 7: one leaf shape, shaded on its right side."""
    cy, ry, rx = fy - h * 0.58, h * 0.42, w / 2
    leaf = (f'M{x} {cy - ry:.0f}C{x + rx * 1.15:.0f} {cy - ry * 0.4:.0f} {x + rx * 1.1:.0f} {cy + ry * 0.75:.0f} {x} {cy + ry:.0f}'
            f'C{x - rx * 1.1:.0f} {cy + ry * 0.75:.0f} {x - rx * 1.15:.0f} {cy - ry * 0.4:.0f} {x} {cy - ry:.0f}Z')
    lit = (f'M{x} {cy - ry:.0f}C{x + rx * 0.5:.0f} {cy - ry * 0.4:.0f} {x + rx * 0.45:.0f} {cy + ry * 0.75:.0f} {x} {cy + ry:.0f}'
           f'C{x - rx * 1.1:.0f} {cy + ry * 0.75:.0f} {x - rx * 1.15:.0f} {cy - ry * 0.4:.0f} {x} {cy - ry:.0f}Z')
    return (f'<rect x="{x - 4}" y="{fy - h * 0.3:.0f}" width="8" height="{h * 0.3:.0f}" fill="{trunk}"/>'
            f'<path d="{leaf}" fill="{dark}"/><path d="{lit}" fill="{tone}"/>'
            f'<path d="M{x} {cy + ry * 0.9:.0f}V{cy - ry * 0.35:.0f}" stroke="{dark}" stroke-width="4" stroke-linecap="round"/>')


def bush_row(fy, items, tone, dark):
    o = [f'<rect x="-10" y="{fy - 34}" width="1100" height="34" fill="{tone}"/>']
    for x, r in items:
        o.append(f'<circle cx="{x + r * 0.12:.0f}" cy="{fy - r * 0.5:.0f}" r="{r}" fill="{dark}"/>')
    for x, r in items:
        o.append(f'<circle cx="{x}" cy="{fy - r * 0.56:.0f}" r="{r * 0.94:.0f}" fill="{tone}"/>')
    return "".join(o)


def skyline(fy, tone=B1, win="#EEF2F8", roof=None):
    """Far town blocks, as in references 4 to 7."""
    roof = roof or shade(tone, 0.96)
    blocks = [(-20, 120, 190), (96, 90, 250), (182, 130, 160), (600, 110, 230), (706, 150, 300), (852, 100, 200), (948, 150, 260)]
    o = []
    for x, w, h in blocks:
        o.append(f'<rect x="{x}" y="{fy - h}" width="{w}" height="{h}" fill="{tone}"/>'
                 f'<rect x="{x - 4}" y="{fy - h - 10}" width="{w + 8}" height="12" fill="{roof}"/>')
        o.append(windows_grid(x + 14, fy - h + 22, max(1, (w - 18) // 34), max(1, (h - 60) // 46), 20, 26, 14, 20, win))
    return "".join(o)


def school(cx, fy, s=1.0, body=B3, win=B1, roof=B4, trim=B2, flag=True):
    """Soft-blue school, as in references 3 and 7: two wings, a portico, a pediment, a clock and a flag."""
    dark = shade(body, 0.9)
    g = [f'<g transform="translate({cx} {fy}) scale({s})">']
    for x0 in (-320, 110):
        g.append(f'<rect x="{x0}" y="-236" width="210" height="236" fill="{body}"/>')
        g.append(f'<rect x="{x0 - 8}" y="-252" width="226" height="18" rx="3" fill="{roof}"/>'
                 f'<rect x="{x0}" y="-234" width="210" height="6" fill="{trim}"/>')
        g.append(framed_windows(x0 + 18, -206, 4, 3, 34, 46, 13, 18, trim, win, trim, body))
        g.append(f'<rect x="{x0}" y="-14" width="210" height="14" fill="{roof}"/>')
    # the main block's shadow on the wings
    g.append(f'<rect x="-128" y="-236" width="18" height="236" fill="{dark}"/><rect x="110" y="-236" width="18" height="236" fill="{dark}"/>')
    g.append(f'<rect x="-128" y="-316" width="256" height="316" fill="{body}"/>')
    g.append(f'<polygon points="-150,-312 0,-392 150,-312" fill="{roof}"/><polygon points="-118,-318 0,-380 118,-318" fill="{trim}"/>')
    g.append(f'<rect x="-140" y="-322" width="280" height="14" rx="3" fill="{roof}"/>')
    g.append(f'<circle cx="0" cy="-346" r="24" fill="{roof}"/><circle cx="0" cy="-346" r="18" fill="{win}"/>'
             f'<path d="M0 -346V-358M0 -346L9 -341" stroke="{roof}" stroke-width="3.5" stroke-linecap="round"/>')
    g.append(framed_windows(-104, -290, 4, 2, 36, 50, 20, 22, trim, win, trim, body))
    # portico, door and steps
    g.append(f'<rect x="-84" y="-148" width="168" height="14" rx="3" fill="{roof}"/>')
    for px in (-76, -46, 34, 64):
        g.append(f'<rect x="{px}" y="-134" width="12" height="112" fill="{trim}"/>')
    g.append(f'<path d="M-30 -22V-96Q-30 -124 0 -124Q30 -124 30 -96V-22Z" fill="{roof}"/>'
             f'<rect x="-24" y="-96" width="21" height="72" rx="2" fill="{win}"/><rect x="3" y="-96" width="21" height="72" rx="2" fill="{win}"/>')
    g.append(f'<rect x="-96" y="-22" width="192" height="12" fill="{trim}"/><rect x="-112" y="-10" width="224" height="10" fill="{roof}"/>')
    if flag:
        g.append(f'<rect x="246" y="-340" width="5" height="90" fill="{roof}"/><circle cx="248.5" cy="-342" r="5" fill="{roof}"/>'
                 f'<path d="M251 -336H296L284 -322L296 -308H251Z" fill="{GOLD}"/>')
    g.append("</g>")
    return "".join(g)


def present_backdrop(fy=1150, school_x=540, school_s=1.0):
    """Sky, far town, trees, the soft-blue school and a bush line, and the light ground."""
    return sky("now") + town(fy, school_x, school_s) + floor(fy, "now")


def town(fy=1150, school_x=540, school_s=1.0):
    """The soft-blue town of today without its sky or ground."""
    out = [skyline(fy - 30, B1, "#EEF2F8")]
    out.append(tree(70, fy - 20, 170, 74, B2, B3, B1, B3))
    out.append(poplar(250, fy - 10, 230, 80, B2, B3, B3))
    out.append(tree(1000, fy - 20, 190, 80, B2, B3, B1, B3))
    out.append(school(school_x, fy, school_s))
    out.append(poplar(140, fy, 260, 92, B3, B4, B4))
    out.append(tree(930, fy, 160, 64, B3, B4, B2, B4))
    out.append(bush_row(fy, [(20, 58), (120, 48), (380, 40), (700, 42), (980, 52), (1080, 58)], B2, B3))
    return "".join(out)


def oldtown(fy=1150):
    """1930s town in archival tones: gabled houses with porches and a schoolhouse with a belfry."""
    o = []
    for x, w, h, c in [(-30, 180, 160, A2), (150, 150, 128, A1), (690, 160, 146, A1), (850, 190, 178, A2), (1030, 130, 136, A1)]:
        rf = A3 if c == A1 else A4
        o.append(f'<rect x="{x}" y="{fy - h}" width="{w}" height="{h}" fill="{c}"/>')
        o.append(f'<rect x="{x + w - 46}" y="{fy - h - 70}" width="20" height="40" fill="{rf}"/>')
        o.append(f'<polygon points="{x - 12},{fy - h + 2} {x + w / 2},{fy - h - 64} {x + w + 12},{fy - h + 2}" fill="{rf}"/>'
                 f'<polygon points="{x + w / 2},{fy - h - 64} {x + w + 12},{fy - h + 2} {x + w / 2},{fy - h + 2}" fill="{shade(rf, 0.92)}"/>')
        o.append(framed_windows(x + 20, fy - h + 26, max(1, (w - 30) // 52), 2, 26, 32, 26, 20, A3, "#EEE9DE", A3, c))
        o.append(f'<rect x="{x + 8}" y="{fy - 50}" width="{w - 16}" height="8" fill="{A3}"/>')
    sx = 400
    o.append(f'<rect x="{sx}" y="{fy - 186}" width="270" height="186" fill="{A2}"/>')
    o.append(f'<polygon points="{sx - 18},{fy - 184} {sx + 135},{fy - 276} {sx + 288},{fy - 184}" fill="{A4}"/>'
             f'<polygon points="{sx + 135},{fy - 276} {sx + 288},{fy - 184} {sx + 135},{fy - 184}" fill="{shade(A4, 0.92)}"/>')
    o.append(f'<rect x="{sx + 112}" y="{fy - 338}" width="46" height="78" fill="{A2}"/>'
             f'<polygon points="{sx + 102},{fy - 336} {sx + 135},{fy - 372} {sx + 168},{fy - 336}" fill="{A4}"/>'
             f'<path d="M{sx + 122} {fy - 290}V{fy - 312}Q{sx + 135} {fy - 326} {sx + 148} {fy - 312}V{fy - 290}Z" fill="{A3}"/>'
             f'<circle cx="{sx + 135}" cy="{fy - 300}" r="6" fill="{A4}"/>')
    o.append(f'<rect x="{sx + 110}" y="{fy - 100}" width="50" height="100" fill="{A4}"/><rect x="{sx + 116}" y="{fy - 94}" width="38" height="94" fill="{A3}"/>')
    o.append(framed_windows(sx + 26, fy - 154, 2, 1, 38, 58, 20, 0, A3, "#EEE9DE", A3, A2))
    o.append(framed_windows(sx + 176, fy - 154, 2, 1, 38, 58, 20, 0, A3, "#EEE9DE", A3, A2))
    o.append(tree(330, fy, 130, 54, A2, A3, A1, A3))
    o.append(tree(1050, fy, 112, 44, A2, A3, A1, A3))
    return "".join(o)


def house(x, fy, w, h, body, roof, win, door, trim):
    """A street house for the morning scenes: gable, porch, chimney."""
    rd = shade(roof, 0.9)
    return (f'<rect x="{x + w * 0.66:.0f}" y="{fy - h - 74}" width="22" height="50" fill="{rd}"/>'
            f'<rect x="{x}" y="{fy - h}" width="{w}" height="{h}" fill="{body}"/>'
            f'<polygon points="{x - 14},{fy - h + 4} {x + w / 2},{fy - h - 70} {x + w + 14},{fy - h + 4}" fill="{roof}"/>'
            f'<polygon points="{x + w / 2},{fy - h - 70} {x + w + 14},{fy - h + 4} {x + w / 2},{fy - h + 4}" fill="{rd}"/>'
            f'<rect x="{x + w / 2 - 14}" y="{fy - h - 40}" width="28" height="22" rx="3" fill="{win}"/>'
            + framed_windows(x + 18, fy - h + 24, 1, 1, 40, 50, 0, 0, trim, win, trim, body)
            + framed_windows(x + w - 58, fy - h + 24, 1, 1, 40, 50, 0, 0, trim, win, trim, body)
            + f'<rect x="{x + w / 2 - 18}" y="{fy - 70}" width="36" height="70" rx="3" fill="{door}"/>'
            f'<circle cx="{x + w / 2 + 9}" cy="{fy - 36}" r="3" fill="{trim}"/>'
            f'<rect x="{x + w / 2 - 34}" y="{fy - 82}" width="68" height="10" rx="2" fill="{trim}"/>'
            f'<rect x="{x + w / 2 - 30}" y="{fy - 8}" width="60" height="8" fill="{trim}"/>')


# ---------------------------------------------------------------- the bus sheet, traced as vectors
# The owner's bus sheet (assets/bus-views.jpg, 864 x 1152) is too small to place at frame size,
# so its side and front views are traced here as flat shapes, at the sheet's own proportions.
# Side view local units: 1520 x 700 (the sheet's side view at 4x); front view: 930 x 990 (3x).
BV = dict(y="#F6B82F", hi="#F9C75C", lo="#EEAA2A", line="#D6941E", nv="#34495E", nvd="#283A4C",
          gl="#3F5A71", gl2="#57728B", sash="#A3B0BA", rim="#E5A234", rimd="#C98A2A", red="#C94B45",
          head="#F6EFDC", amber="#ED842A")


def _rr(x, y, w, h, r, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{extra}/>'


def side_symbol():
    """Driver side, front to the left, stop arm out of use. Ground at y 664."""
    c = BV
    o = ['<symbol id="busSide" viewBox="36 40 1452 626">']
    # under the body: chassis, mud flaps
    o.append(_rr(596, 536, 440, 44, 10, c["nvd"]))
    o.append(_rr(356, 548, 18, 74, 5, c["nvd"]) + _rr(1205, 548, 18, 72, 5, c["nvd"]))
    # wheel wells
    o.append(f'<path d="M108.6 578A131 131 0 1 1 369.4 578Z" fill="{c["nvd"]}"/>')
    o.append(f'<path d="M969.3 556A123 123 0 0 1 1214.7 556Z" fill="{c["nvd"]}"/>')
    # the body: nose, hood, windshield, roof, rear face, then the sill with both wheel arches
    body = ("M60 505L63 440C65 396 70 362 94 341C150 330 250 312 336 300L342 270L352 122Q356 58 384 45L400 43H1426"
            "Q1462 44 1466 82L1480 494V556H1214.7A123 123 0 0 0 969.3 556H602L596 578H369.4A131 131 0 1 0 108.6 578H62Z")
    o.append(f'<path d="{body}" fill="{c["y"]}"/>')
    # roof cap and drip rail
    o.append(f'<path d="M360 118L371 70Q378 46 400 44H1426Q1458 45 1463 72L1466 118Z" fill="{c["hi"]}"/>')
    o.append(f'<rect x="388" y="118" width="1078" height="5" fill="#E9AC33"/>')
    # hood: light top, the crease, the seam to the cowl, the fender rim
    o.append(f'<path d="M84 356C140 334 240 314 332 303L334 322C250 330 150 348 80 380Z" fill="{c["hi"]}"/>')
    o.append(f'<path d="M318 305C330 380 346 470 354 560" stroke="{c["line"]}" stroke-width="4" fill="none"/>')
    # windshield seen edge on, and the sign pod's side at the top of the front cap
    o.append(f'<path d="M358 140H390V286H342Z" fill="{c["nvd"]}"/><path d="M362 146H384V280H349Z" fill="{c["gl"]}"/>')
    o.append(f'<path d="M382 48L344 64Q330 72 332 82L354 86L357 124H382Z" fill="{c["nvd"]}"/>')
    # windows: the driver's two panes, then six passenger windows
    o.append(_rr(415, 148, 152, 131, 7, c["nvd"]) + _rr(420, 153, 142, 121, 4, c["gl"]))
    o.append(f'<rect x="420" y="211" width="142" height="8" fill="{c["sash"]}"/><rect x="489" y="153" width="9" height="121" fill="{c["sash"]}"/>')
    o.append(f'<polygon points="440,153 466,153 446,274 420,274" fill="#FFFFFF" fill-opacity=".14"/>')
    wins = [(612, 108), (750, 107), (887, 108), (1026, 107), (1165, 107), (1302, 108)]
    for i, (x, w) in enumerate(wins):
        o.append(_rr(x, 148, w, 131, 7, c["nvd"]) + _rr(x + 5, 153, w - 10, 121, 4, c["gl"]))
        o.append(f'<rect x="{x + 5}" y="211" width="{w - 10}" height="8" fill="{c["sash"]}"/>')
        if i in (1, 3, 4):
            o.append(f'<polygon points="{x + w * .52:.0f},153 {x + w * .7:.0f},153 {x + w * .34:.0f},274 {x + w * .16:.0f},274" fill="#FFFFFF" fill-opacity=".14"/>')
    # rails
    o.append(_rr(413, 297, 1036, 14, 7, c["nv"]) + _rr(583, 378, 902, 14, 7, c["nv"]))
    o.append(_rr(412, 458, 566, 14, 7, c["nv"]) + _rr(1204, 458, 244, 14, 7, c["nv"]))
    o.append(_rr(604, 539, 344, 17, 6, c["nv"]) + _rr(1235, 539, 160, 17, 6, c["nv"]))
    # compartment doors
    for y, h in ((335, 97), (490, 84)):
        o.append(_rr(430, y, 142, h, 8, "none", f' stroke="{c["line"]}" stroke-width="4"'))
        o.append(_rr(538, y + h / 2 - 3, 18, 6, 3, c["line"]))
    # wiper, lamps, bumpers
    o.append(f'<path d="M292 368L342 410" stroke="{c["nvd"]}" stroke-width="8" stroke-linecap="round"/>')
    o.append(_rr(66, 450, 40, 36, 8, c["head"]) + _rr(100, 450, 28, 36, 6, c["amber"]))
    o.append(_rr(51, 505, 86, 66, 12, c["nv"]) + _rr(1421, 494, 65, 63, 8, c["nv"]))
    o.append(f'<circle cx="395" cy="105" r="8" fill="{c["amber"]}"/><circle cx="1442" cy="105" r="8" fill="{c["red"]}"/>'
             f'<circle cx="1390" cy="501" r="9" fill="{c["red"]}"/>')
    # mirrors: the side mirror ahead of the driver's window, the crossover mirror on the nose
    o.append(f'<path d="M400 136H410V300H400" stroke="{c["nvd"]}" stroke-width="6" fill="none"/>')
    o.append(_rr(409, 156, 32, 78, 9, c["nvd"]) + _rr(409, 240, 32, 44, 9, c["nvd"]))
    o.append(f'<path d="M62 330L112 428M48 344H106L166 392" stroke="{c["nvd"]}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<ellipse cx="62" cy="306" rx="16" ry="26" fill="{c["nvd"]}"/>')
    # the stop arm, folded against the side
    o.append(_rr(583, 324, 34, 70, 6, c["nvd"]))
    oc = " ".join(f"{660 + 57 * math.cos(math.radians(22.5 + 45 * k)):.1f},{348 + 57 * math.sin(math.radians(22.5 + 45 * k)):.1f}" for k in range(8))
    ic = " ".join(f"{660 + 50 * math.cos(math.radians(22.5 + 45 * k)):.1f},{348 + 50 * math.sin(math.radians(22.5 + 45 * k)):.1f}" for k in range(8))
    o.append(f'<polygon points="{oc}" fill="#FFFFFF"/><polygon points="{ic}" fill="{c["red"]}"/>'
             f'<text x="660" y="360" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" font-weight="800" font-size="32" letter-spacing="-.5" fill="#FFFFFF">STOP</text>')
    # wheels
    for cx, cy, kind in ((239, 565, "f"), (1092, 564, "r")):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="100" fill="{c["nv"]}"/><circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{c["nvd"]}" stroke-width="6"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="66" fill="{c["rim"]}"/>')
        if kind == "f":
            o.append(f'<circle cx="{cx}" cy="{cy}" r="56" fill="none" stroke="{c["rimd"]}" stroke-width="4"/>')
            o.append("".join(f'<rect x="{cx - 5}" y="{cy - 50}" width="10" height="16" rx="4" fill="{c["rimd"]}" transform="rotate({k * 45} {cx} {cy})"/>' for k in range(8)))
        else:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="48" fill="{c["rimd"]}"/>')
        o.append(f'<path d="M{cx - 52} {cy - 30}A60 60 0 0 1 {cx - 10} {cy - 60}" stroke="#F3BE52" stroke-width="7" fill="none" stroke-linecap="round"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="{c["nvd"]}"/><circle cx="{cx}" cy="{cy}" r="8" fill="{c["nv"]}"/>')
    o.append("</symbol>")
    return "".join(o)


def front_symbol():
    """Head on, symmetric about x 465. Ground at y 935."""
    c = BV
    o = ['<symbol id="busFront" viewBox="24 24 882 914">']

    def both(fn):
        return fn(1) + fn(-1)

    def mx(x, side):
        return x if side == 1 else 930 - x
    # tyres and the dark band under the bumper
    o.append(_rr(103, 820, 98, 115, 18, c["nv"]) + _rr(729, 820, 98, 115, 18, c["nv"]) + _rr(228, 826, 474, 28, 8, c["nvd"]))
    # body: the cap with its curved roof, then the wider lower body and fenders
    o.append(f'<path d="M112 170Q112 128 140 112Q300 30 465 30Q630 30 790 112Q818 128 818 170V600H112Z" fill="{c["y"]}"/>')
    o.append(f'<path d="M84 730V612Q86 556 140 530L790 530Q844 556 846 612V730Z" fill="{c["y"]}"/>')
    o.append(f'<path d="M146 112Q300 34 465 34Q630 34 784 112L776 118Q630 46 465 46Q300 46 154 118Z" fill="{c["hi"]}"/>')
    # sign band: lamp pods, the sign, clearance and marker lamps
    o.append(both(lambda s: f'<path d="M{mx(132, s)} 92Q{mx(200, s)} 64 {mx(284, s)} 56L{mx(300, s)} 166H{mx(132, s)}Z" fill="{c["nvd"]}"/>'))
    o.append(both(lambda s: f'<circle cx="{mx(190, s)}" cy="128" r="22" fill="{c["red"]}"/><circle cx="{mx(250, s)}" cy="128" r="22" fill="{c["amber"]}"/>'))
    o.append(f'<text x="465" y="141" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" font-weight="800" font-size="50" letter-spacing="-1" fill="{c["nvd"]}" textLength="276" lengthAdjust="spacingAndGlyphs">SCHOOL BUS</text>')
    o.append("".join(_rr(x - 13, 42, 26, 12, 5, c["amber"]) for x in (410, 465, 520)))
    o.append(both(lambda s: _rr(mx(103, s) - (0 if s == 1 else 10), 136, 10, 18, 3, c["red"])))
    o.append(f'<rect x="112" y="168" width="706" height="8" fill="{c["lo"]}"/>')
    # windshield
    o.append(_rr(124, 182, 682, 222, 24, c["nvd"]))
    o.append(_rr(135, 193, 326, 200, 16, "#48617A") + _rr(470, 193, 326, 200, 16, "#48617A"))
    o.append("".join(f'<polygon points="{dx + 330},193 {dx + 380},193 {dx + 240},393 {dx + 190},393" fill="#FFFFFF" fill-opacity=".14"/>'
                     f'<polygon points="{dx + 410},193 {dx + 428},193 {dx + 298},393 {dx + 280},393" fill="#FFFFFF" fill-opacity=".1"/>' for dx in (0, 335)))
    o.append(f'<path d="M585 393A62 62 0 0 1 705 393" stroke="{c["gl2"]}" stroke-width="7" fill="none"/>')
    o.append(f'<path d="M245 418L440 374M500 374L690 418" stroke="{c["nvd"]}" stroke-width="7" stroke-linecap="round"/>')
    # hood: fender shading, the raised centre panel, the badge slot
    o.append(both(lambda s: f'<path d="M{mx(84, s)} 730V612Q{mx(86, s)} 556 {mx(140, s)} 530H{mx(270, s)}V730Z" fill="{c["lo"]}"/>'))
    o.append(f'<path d="M160 540Q158 446 236 428H694Q772 446 770 540Q465 556 160 540Z" fill="{c["hi"]}"/>')
    o.append(_rr(436, 482, 58, 11, 5, "#E4A12C"))
    # grille
    o.append(_rr(292, 533, 346, 168, 22, c["nv"]))
    o.append("".join(f'<rect x="312" y="{y}" width="306" height="9" rx="4" fill="#4A6075"/>' for y in range(552, 690, 19)))
    o.append(f'<rect x="377" y="545" width="7" height="146" fill="{c["nv"]}"/><rect x="546" y="545" width="7" height="146" fill="{c["nv"]}"/>')
    # headlights
    o.append(both(lambda s: _rr(min(mx(97, s), mx(139, s)), 645, 42, 56, 8, c["amber"]) + _rr(min(mx(139, s), mx(241, s)), 645, 102, 56, 16, c["head"])
                  + f'<ellipse cx="{mx(186, s)}" cy="672" rx="24" ry="14" fill="#FFFFFF"/>'))
    # bumper
    o.append(_rr(82, 722, 766, 108, 14, c["nv"]))
    o.append(_rr(180, 764, 66, 30, 9, c["nvd"]) + _rr(314, 764, 302, 30, 9, c["nvd"]) + _rr(684, 764, 66, 30, 9, c["nvd"]))
    o.append(f'<circle cx="266" cy="779" r="6" fill="#6B7D8F"/><circle cx="664" cy="779" r="6" fill="#6B7D8F"/>')
    # mirrors: brackets, the two side mirrors, the crossover mirrors on their arms
    o.append(both(lambda s: f'<path d="M{mx(116, s)} 196H{mx(58, s)}V404H{mx(116, s)}" stroke="{c["nvd"]}" stroke-width="6" fill="none" stroke-linejoin="round"/>'))
    o.append(both(lambda s: _rr(min(mx(33, s), mx(88, s)), 222, 55, 98, 9, c["nvd"]) + _rr(min(mx(33, s), mx(88, s)), 334, 55, 52, 9, c["nvd"])))
    o.append(both(lambda s: f'<path d="M{mx(66, s)} 470L{mx(134, s)} 596M{mx(88, s)} 482L{mx(222, s)} 548" stroke="{c["nvd"]}" stroke-width="7" stroke-linecap="round"/>'
                  f'<ellipse cx="{mx(64, s)}" cy="455" rx="42" ry="32" fill="{c["nvd"]}"/>' + _rr(min(mx(122, s), mx(148, s)), 586, 26, 36, 6, c["nvd"])))
    o.append("</symbol>")
    return "".join(o)


SIDE_VB = (36, 40, 1452, 626)    # bumper to rear bumper; the bottom edge is the ground
FRONT_VB = (24, 24, 882, 914)


def sbus(x, ground, w, shadow=None):
    """The side view placed with its front bumper's left edge near x and its tyres on `ground`."""
    vx, vy, vw, vh = SIDE_VB
    s = w / vw
    h = vh * s
    sh = (f'<ellipse cx="{x + (760 - vx) * s:.1f}" cy="{ground - 6 * s:.1f}" rx="{690 * s:.1f}" ry="{14 * s:.1f}" fill="{shadow}"/>'
          if shadow else "")
    return sh + f'<use href="#busSide" x="{x:.1f}" y="{ground - h:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


def side_at(x, ground, w):
    vx, vy, vw, vh = SIDE_VB
    s = w / vw
    top = ground - vh * s
    return lambda px, py: (x + (px - vx) * s, top + (py - vy) * s)


def fbus(cx, ground, w, shadow=None):
    """The front view centred on cx with its tyres on `ground`."""
    vx, vy, vw, vh = FRONT_VB
    s = w / vw
    h = vh * s
    sh = (f'<ellipse cx="{cx:.1f}" cy="{ground - 8 * s:.1f}" rx="{420 * s:.1f}" ry="{20 * s:.1f}" fill="{shadow}"/>' if shadow else "")
    return sh + f'<use href="#busFront" x="{cx - w / 2:.1f}" y="{ground - h:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


# ---------------------------------------------------------------- 1930s vehicles
def spoked(cx, cy, r, tire, rim, spoke):
    sp = "".join(f'<path d="M{cx} {cy}L{cx + (r - 9) * math.cos(a):.1f} {cy + (r - 9) * math.sin(a):.1f}" stroke="{spoke}" stroke-width="3.5"/>'
                 for a in [i * math.pi / 6 for i in range(12)])
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}"/><circle cx="{cx}" cy="{cy}" r="{r - 7}" fill="{rim}"/>{sp}'
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{spoke}"/><circle cx="{cx}" cy="{cy}" r="4" fill="{rim}"/>')


def disc_wheel(cx, cy, r, tire, rim, hub):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}"/><circle cx="{cx}" cy="{cy}" r="{r * 0.62:.0f}" fill="{rim}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.62:.0f}" fill="none" stroke="{tint(rim, 0.3)}" stroke-width="3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.26:.0f}" fill="{hub}"/>'
            + "".join(f'<circle cx="{cx + r * 0.42 * math.cos(a):.1f}" cy="{cy + r * 0.42 * math.sin(a):.1f}" r="2.6" fill="{hub}"/>'
                      for a in [i * 2 * math.pi / 6 for i in range(6)]))


def vintage_bus(x, y, s, body="#8FA68F", trim="#E4D6C2", kind="wagon"):
    """A 1930s school bus on a truck chassis: a long hood with louvres, a radiator shell,
    black fenders that sweep over the front wheel, a lamp on the fender and a wooden or steel body.
    Front to the right; wheel bottoms at y 200."""
    ink, glass, chrome = "#4E4740", "#E9E3D5", "#B9AE9B"
    lite, dk = tint(body, 0.22), shade(body, 0.84)
    o = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<path d="M-8 206H408L390 194H10Z" fill="{A_SH}"/>',
         # chassis rail and the rear wheel arch
         f'<rect x="14" y="148" width="300" height="10" fill="{ink}"/>',
         # body with a crowned roof, its overhang and drip rail
         f'<path d="M0 44Q0 22 22 20H254Q274 22 274 42V152H0Z" fill="{body}"/>',
         f'<path d="M-6 26Q-4 12 14 12H262Q280 12 282 26L282 30H-6Z" fill="{dk}"/>',
         f'<path d="M0 30H274V40H0Z" fill="{lite}"/>']
    if kind == "coach":
        o.append("".join(f'<rect x="{rx}" y="2" width="4" height="12" fill="{ink}"/>' for rx in (30, 110, 190, 250)))
        o.append(f'<rect x="20" y="0" width="240" height="5" rx="2" fill="{ink}"/>')
    # windows: five passenger bays and the entrance door at the front
    o.append(framed_windows(12, 44, 5, 1, 34, 40, 10, 0, dk, glass, dk, body))
    o.append(f'<rect x="236" y="40" width="32" height="108" rx="3" fill="{dk}"/><rect x="240" y="46" width="24" height="40" rx="2" fill="{glass}"/>'
             f'<rect x="240" y="92" width="24" height="50" rx="2" fill="{body}"/><rect x="258" y="98" width="3" height="12" rx="1.5" fill="{ink}"/>')
    # belt line, and a planked or panelled lower body
    o.append(f'<rect x="0" y="94" width="236" height="9" fill="{trim}"/>')
    if kind == "wagon":
        o.append("".join(f'<rect x="{px}" y="106" width="3" height="42" fill="{dk}"/>' for px in range(16, 232, 18)))
    else:
        o.append(f'<rect x="10" y="110" width="104" height="32" rx="4" fill="none" stroke="{dk}" stroke-width="3"/><rect x="124" y="110" width="104" height="32" rx="4" fill="none" stroke="{dk}" stroke-width="3"/>')
    o.append(f'<path d="M30 152Q78 100 126 152Z" fill="{ink}"/>')
    # cowl, windshield and the long hood with louvres
    o.append(f'<path d="M272 40L286 44L292 96H272Z" fill="{glass}"/><path d="M272 40L286 44L292 96" stroke="{dk}" stroke-width="4" fill="none"/>')
    o.append(f'<path d="M272 96H362Q378 96 380 112V152H272Z" fill="{body}"/><path d="M272 96H362Q376 96 379 106H272Z" fill="{lite}"/>')
    o.append("".join(f'<rect x="{lx}" y="110" width="5" height="30" rx="2.5" fill="{dk}"/>' for lx in (296, 310, 324, 338, 352)))
    # radiator shell and cap, bumper
    o.append(f'<rect x="374" y="88" width="16" height="66" rx="6" fill="{chrome}"/>'
             + "".join(f'<rect x="377" y="{gy}" width="10" height="3" fill="#8F8676"/>' for gy in range(96, 148, 8))
             + f'<rect x="378" y="80" width="8" height="10" rx="2" fill="{chrome}"/>'
             f'<rect x="384" y="158" width="22" height="9" rx="4" fill="{chrome}"/>')
    # black fenders: rear over the arch, front sweeping down to a short running board
    o.append(f'<path d="M24 156Q30 120 78 118Q126 120 132 156Z" fill="{ink}"/>')
    o.append(f'<path d="M262 168L270 160H292Q300 124 334 120Q372 120 392 160L394 168Z" fill="{ink}"/>'
             f'<path d="M298 150Q306 128 334 126Q362 126 378 148" stroke="#6E655B" stroke-width="3" fill="none"/>')
    # the lamp on its bar
    o.append(f'<rect x="366" y="100" width="18" height="5" fill="{ink}"/><circle cx="392" cy="104" r="12" fill="#EFE8D6" stroke="{ink}" stroke-width="3.5"/><circle cx="395" cy="101" r="4" fill="#FFFFFF"/>')
    if kind == "wagon":
        o.append(spoked(78, 168, 32, ink, "#B9AE9B", ink) + spoked(330, 168, 32, ink, "#B9AE9B", ink))
    else:
        o.append(disc_wheel(78, 168, 32, ink, "#BFB4A2", "#8E8576") + disc_wheel(330, 168, 32, ink, "#BFB4A2", "#8E8576"))
    o.append("</g>")
    return "".join(o)


def sedan(x, y, s, body="#7088A6", dark="#5B7190"):
    """1930s sedan with separate fenders and white-wall tyres. Wheel bottoms at y 200."""
    ink, lite = "#3E3A36", tint(body, 0.25)
    o = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<path d="M0 206H350L332 194H16Z" fill="{A_SH}"/>',
         f'<path d="M10 150Q10 120 40 116L110 110Q140 60 190 58H230Q262 60 282 108L318 116Q332 120 332 140V160H10Z" fill="{body}"/>',
         f'<path d="M118 108Q146 62 190 60H230Q258 62 276 104L282 108Z" fill="{lite}"/>',
         f'<path d="M128 108Q150 74 190 72H226Q248 74 264 108Z" fill="#E9E3D5"/><rect x="196" y="70" width="7" height="40" fill="{body}"/>',
         f'<path d="M150 108Q160 90 176 82" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="5" fill="none" stroke-linecap="round"/>',
         f'<rect x="196" y="116" width="2" height="40" fill="{dark}"/><rect x="176" y="126" width="14" height="4" rx="2" fill="{dark}"/>',
         f'<path d="M226 164Q236 112 288 116Q330 120 334 164Z" fill="{dark}"/><path d="M8 164Q12 118 60 116Q106 118 114 164Z" fill="{dark}"/>',
         f'<rect x="104" y="156" width="132" height="8" fill="#4B4F57"/>',
         f'<rect x="326" y="148" width="18" height="10" rx="4" fill="#C9C2B4"/><rect x="0" y="148" width="16" height="10" rx="4" fill="#C9C2B4"/>',
         f'<circle cx="326" cy="122" r="10" fill="#EFE8D6" stroke="{ink}" stroke-width="3"/>',
         f'<circle cx="62" cy="170" r="30" fill="{ink}"/><circle cx="62" cy="170" r="20" fill="#EEE8DB"/><circle cx="62" cy="170" r="11" fill="#8F887C"/><circle cx="62" cy="170" r="4" fill="#EEE8DB"/>',
         f'<circle cx="282" cy="170" r="30" fill="{ink}"/><circle cx="282" cy="170" r="20" fill="#EEE8DB"/><circle cx="282" cy="170" r="11" fill="#8F887C"/><circle cx="282" cy="170" r="4" fill="#EEE8DB"/>',
         "</g>"]
    return "".join(o)


# ---------------------------------------------------------------- people
SKIN = ["#E2C4A6", "#C9A283", "#A27A5E", "#D8B596", "#8E6A50"]
HAIR = ["#4A3F36", "#6E6257", "#2F2A26", "#9A8E80"]


def hair(cx, top, kind, col):
    hi = tint(col, 0.22)
    if kind == "short":
        return (f'<path d="M{cx - 36} {top + 46}Q{cx - 39} {top + 2} {cx} {top}Q{cx + 39} {top + 2} {cx + 36} {top + 46}Q{cx + 30} {top + 20} {cx + 6} {top + 18}Q{cx - 20} {top + 20} {cx - 36} {top + 46}Z" fill="{col}"/>'
                f'<path d="M{cx - 20} {top + 9}Q{cx} {top + 3} {cx + 18} {top + 8}" stroke="{hi}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if kind == "part":
        return (f'<path d="M{cx - 36} {top + 48}Q{cx - 40} {top + 2} {cx + 2} {top}Q{cx + 40} {top + 2} {cx + 36} {top + 44}Q{cx + 20} {top + 16} {cx - 14} {top + 22}Q{cx - 28} {top + 28} {cx - 36} {top + 48}Z" fill="{col}"/>'
                f'<path d="M{cx - 8} {top + 8}Q{cx + 14} {top + 5} {cx + 26} {top + 16}" stroke="{hi}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    if kind == "bald":
        return (f'<path d="M{cx - 35} {top + 54}Q{cx - 37} {top + 28} {cx - 25} {top + 20}L{cx - 23} {top + 44}Z" fill="{col}"/>'
                f'<path d="M{cx + 35} {top + 54}Q{cx + 37} {top + 28} {cx + 25} {top + 20}L{cx + 23} {top + 44}Z" fill="{col}"/>'
                f'<ellipse cx="{cx - 12}" cy="{top + 16}" rx="10" ry="5" fill="#FFFFFF" fill-opacity=".28"/>')
    if kind == "cap":
        return (f'<path d="M{cx - 36} {top + 40}Q{cx - 36} {top - 2} {cx} {top - 2}Q{cx + 36} {top - 2} {cx + 36} {top + 40}Z" fill="{col}"/>'
                f'<path d="M{cx - 36} {top + 40}Q{cx - 36} {top - 2} {cx} {top - 2}Q{cx - 18} {top + 4} {cx - 22} {top + 40}Z" fill="{hi}"/>'
                f'<path d="M{cx - 40} {top + 30}H{cx + 54}Q{cx + 60} {top + 38} {cx + 50} {top + 42}H{cx - 40}Z" fill="{shade(col, 0.78)}"/>'
                f'<rect x="{cx - 8}" y="{top + 12}" width="16" height="10" rx="3" fill="#C9B98F"/>')
    return (f'<path d="M{cx - 42} {top + 80}Q{cx - 48} {top - 4} {cx} {top - 4}Q{cx + 48} {top - 4} {cx + 42} {top + 80}H{cx + 30}Q{cx + 34} {top + 26} {cx} {top + 22}Q{cx - 34} {top + 26} {cx - 30} {top + 80}Z" fill="{col}"/>'
            f'<path d="M{cx - 26} {top + 8}Q{cx - 6} {top} {cx + 16} {top + 6}" stroke="{hi}" stroke-width="4" fill="none" stroke-linecap="round"/>')


def person(cx, top, base, suit, skin, hcol, hkind, tie="#8C5A4E", woman=False, glasses=False, hands=True, s=1.0, chair=True):
    """Upper body seen across a table: head at `top`, torso down to `base`.
    With s, the figure is drawn at that scale, standing on the same `base`."""
    if s != 1.0:
        inner = person(cx, base - (base - top) / s, base, suit, skin, hcol, hkind, tie, woman, glasses, hands, 1.0, chair)
        return f'<g transform="translate({cx} {base}) scale({s}) translate({-cx} {-base})">{inner}</g>'
    dark, deep = shade(suit, 0.84), shade(suit, 0.72)
    skd = shade(skin, 0.86)
    o = []
    if chair:
        o.append(f'<rect x="{cx - 60}" y="{top + 84}" width="120" height="{base - top - 84}" rx="16" fill="{WOOD_F}"/>'
                 f'<rect x="{cx - 60}" y="{top + 84}" width="120" height="18" rx="9" fill="{WOOD_T}"/>'
                 f'<rect x="{cx - 52}" y="{top + 90}" width="40" height="5" rx="2" fill="#FFFFFF" fill-opacity=".22"/>')
    torso = (f'M{cx - 64} {base}V{top + 150}Q{cx - 64} {top + 108} {cx - 24} {top + 104}H{cx + 24}'
             f'Q{cx + 64} {top + 108} {cx + 64} {top + 150}V{base}Z')
    o.append(f'<path d="{torso}" fill="{suit}"/>')
    o.append(f'<path d="M{cx + 34} {top + 105}Q{cx + 64} {top + 110} {cx + 64} {top + 150}V{base}H{cx + 40}Z" fill="{dark}"/>')
    o.append(f'<path d="M{cx - 48} {top + 132}Q{cx - 52} {top + 170} {cx - 50} {base}" stroke="{deep}" stroke-width="2.5" fill="none"/>'
             f'<path d="M{cx + 48} {top + 132}Q{cx + 52} {top + 170} {cx + 50} {base}" stroke="{deep}" stroke-width="2.5" fill="none"/>')
    if woman:
        o.append(f'<path d="M{cx - 22} {top + 104}Q{cx} {top + 142} {cx + 22} {top + 104}Z" fill="#F2ECE0"/>')
        o.append(f'<path d="M{cx - 22} {top + 104}L{cx - 36} {top + 124}L{cx - 8} {top + 118}ZM{cx + 22} {top + 104}L{cx + 36} {top + 124}L{cx + 8} {top + 118}Z" fill="#F7F2E8"/>')
        o.append(f'<circle cx="{cx - 34}" cy="{top + 150}" r="6" fill="#C9A35A"/><circle cx="{cx - 34}" cy="{top + 150}" r="2.5" fill="#E8D19A"/>')
    else:
        o.append(f'<polygon points="{cx - 18},{top + 104} {cx + 18},{top + 104} {cx},{top + 154}" fill="#F2ECE0"/>')
        o.append(f'<polygon points="{cx - 6},{top + 112} {cx + 6},{top + 112} {cx + 9},{top + 166} {cx},{top + 178} {cx - 9},{top + 166}" fill="{tie}"/>'
                 f'<polygon points="{cx - 7},{top + 104} {cx + 7},{top + 104} {cx + 5},{top + 114} {cx - 5},{top + 114}" fill="{shade(tie, 0.85)}"/>')
        o.append(f'<polygon points="{cx - 18},{top + 104} {cx - 2},{top + 162} {cx - 34},{top + 130}" fill="{deep}"/>')
        o.append(f'<polygon points="{cx + 18},{top + 104} {cx + 2},{top + 162} {cx + 34},{top + 130}" fill="{deep}"/>')
        o.append(f'<polygon points="{cx - 44},{top + 150} {cx - 30},{top + 150} {cx - 34},{top + 140}" fill="#F2ECE0"/>')
    o.append(f'<rect x="{cx - 11}" y="{top + 76}" width="22" height="30" fill="{skin}"/><rect x="{cx - 11}" y="{top + 76}" width="22" height="9" fill="{skd}"/>')
    o.append(f'<circle cx="{cx - 34}" cy="{top + 50}" r="7.5" fill="{skin}"/><circle cx="{cx + 34}" cy="{top + 50}" r="7.5" fill="{skin}"/>'
             f'<circle cx="{cx - 34}" cy="{top + 50}" r="3.5" fill="{skd}"/><circle cx="{cx + 34}" cy="{top + 50}" r="3.5" fill="{skd}"/>')
    o.append(f'<ellipse cx="{cx}" cy="{top + 46}" rx="34" ry="40" fill="{skin}"/>')
    o.append(f'<path d="M{cx + 20} {top + 16}Q{cx + 36} {top + 40} {cx + 22} {top + 78}Q{cx + 34} {top + 60} {cx + 34} {top + 46}Q{cx + 34} {top + 26} {cx + 20} {top + 16}Z" fill="{skd}" fill-opacity=".55"/>')
    o.append(hair(cx, top, hkind, hcol))
    o.append(f'<path d="M{cx - 19} {top + 39}Q{cx - 12} {top + 35} {cx - 5} {top + 39}M{cx + 5} {top + 39}Q{cx + 12} {top + 35} {cx + 19} {top + 39}" stroke="{shade(hcol, 0.9)}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    o.append(f'<circle cx="{cx - 12}" cy="{top + 50}" r="3.6" fill="#2E2A27"/><circle cx="{cx + 12}" cy="{top + 50}" r="3.6" fill="#2E2A27"/>')
    o.append(f'<path d="M{cx + 1} {top + 52}L{cx - 4} {top + 61}H{cx + 3}" stroke="{skd}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    if glasses:
        o.append(f'<circle cx="{cx - 12}" cy="{top + 50}" r="10" fill="none" stroke="#2E2A27" stroke-width="2.5"/>'
                 f'<circle cx="{cx + 12}" cy="{top + 50}" r="10" fill="none" stroke="#2E2A27" stroke-width="2.5"/>'
                 f'<path d="M{cx - 2} {top + 50}H{cx + 2}M{cx - 22} {top + 48}L{cx - 33} {top + 46}M{cx + 22} {top + 48}L{cx + 33} {top + 46}" stroke="#2E2A27" stroke-width="2.5"/>')
    o.append(f'<path d="M{cx - 9} {top + 67}Q{cx} {top + 74} {cx + 9} {top + 67}" stroke="#5E3F33" stroke-width="3" fill="none" stroke-linecap="round"/>')
    if hands:
        o.append(f'<path d="M{cx - 66} {base}L{cx - 58} {base - 44}Q{cx - 50} {base - 52} {cx - 36} {base - 44}L{cx - 22} {base}Z" fill="{dark}"/>'
                 f'<path d="M{cx + 66} {base}L{cx + 58} {base - 44}Q{cx + 50} {base - 52} {cx + 36} {base - 44}L{cx + 22} {base}Z" fill="{deep}"/>')
        o.append(f'<rect x="{cx - 34}" y="{base - 14}" width="8" height="14" fill="#F2ECE0"/><rect x="{cx + 26}" y="{base - 14}" width="8" height="14" fill="#F2ECE0"/>')
        o.append(f'<ellipse cx="{cx - 16}" cy="{base - 7}" rx="15" ry="9" fill="{skin}"/><ellipse cx="{cx + 16}" cy="{base - 7}" rx="15" ry="9" fill="{skin}"/>'
                 f'<path d="M{cx - 6} {base - 10}h4M{cx + 2} {base - 10}h4" stroke="{skd}" stroke-width="2.5" stroke-linecap="round"/>')
    return "".join(o)


# ---------------------------------------------------------------- rooms and tables
def hands_on_table(cx, y, suit, skin, s=1.0):
    """Sleeves and hands resting on the table top, drawn after the table."""
    dk, skd = shade(suit, 0.84), shade(skin, 0.86)
    o = [f'<g transform="translate({cx} {y}) scale({s})">']
    for side in (-1, 1):
        x = 30 * side
        o.append(f'<path d="M{x - 18} -10Q{x} -16 {x + 18} -10L{x + 16} 6H{x - 16}Z" fill="{dk}"/>'
                 f'<rect x="{x - 14 + 14 * side * -0.4:.0f}" y="-2" width="8" height="8" fill="#F2ECE0"/>'
                 f'<ellipse cx="{x - 14 * side}" cy="3" rx="16" ry="8" fill="{skin}"/>'
                 f'<path d="M{x - 22 * side} 0h{-6 * side}" stroke="{skd}" stroke-width="2.5" stroke-linecap="round"/>')
    o.append("</g>")
    return "".join(o)


def room_wall(kind="1939", rail=952, win=(140, 640, 270, 290), board=(590, 652, 360, 252), clock=(500, 690), bottom=1150):
    """The back wall: paper above a chair rail, panelled wainscot below, a curtained window,
    a chalkboard (1939) or a route board (today), and a wall clock."""
    if kind == "1939":
        wall, wains, panel, rail_c, frame, view, curtain = "url(#gSkyA)", "#E6DAC4", "#DDCFB6", "#C7B595", "#CDBEA4", "#E9ECE5", "#B9A58C"
    else:
        wall, wains, panel, rail_c, frame, view, curtain = "url(#gSky)", "#F4ECDD", "#EDE2CF", "#E2D3B8", "#D9E2EE", "#E7EEF6", B3
    o = [f'<rect width="1080" height="{bottom}" fill="{wall}"/>']
    o.append(f'<rect y="{rail + 10}" width="1080" height="{bottom - rail - 10}" fill="{wains}"/>')
    for px in range(24, 1080, 176):
        o.append(f'<rect x="{px}" y="{rail + 30}" width="148" height="{max(10, bottom - rail - 60)}" rx="4" fill="none" stroke="{panel}" stroke-width="5"/>')
    o.append(f'<rect y="{rail}" width="1080" height="12" fill="{rail_c}"/><rect y="{rail}" width="1080" height="4" fill="{tint(rail_c, 0.3)}"/>')
    if win:
        x, y, w, h = win
        o.append(f'<rect x="{x - 12}" y="{y - 12}" width="{w + 24}" height="{h + 24}" rx="4" fill="{frame}"/>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{view}"/>')
        if kind == "1939":
            o.append(tree(x + w * 0.3, y + h, h * 0.5, w * 0.16, "#D6DBCE", "#CBD1C2", "#E0E4DA", "#C2C6B8"))
        else:
            o.append(f'<g transform="translate({x} {y + h}) scale(.42)"><g transform="translate(-200 0)">{skyline(0, B2, B1)}</g></g>')
            o.append(f'<g opacity=".45">{sbus(x + 18, y + h - 6, 150)}</g>')
        o.append(f'<rect x="{x + w / 2 - 4}" y="{y}" width="8" height="{h}" fill="{frame}"/><rect x="{x}" y="{y + h * 0.48:.0f}" width="{w}" height="8" fill="{frame}"/>')
        o.append(f'<polygon points="{x + 8},{y + 8} {x + w * 0.3:.0f},{y + 8} {x + 8},{y + h * 0.35:.0f}" fill="#FFFFFF" fill-opacity=".4"/>')
        o.append(f'<rect x="{x - 26}" y="{y + h + 10}" width="{w + 52}" height="14" rx="3" fill="{rail_c}"/>')
        o.append(f'<rect x="{x - 40}" y="{y - 30}" width="{w + 80}" height="10" rx="5" fill="{shade(rail_c, 0.85)}"/>')
        cd = shade(curtain, 0.86)
        for side, cxx in ((-1, x - 6), (1, x + w + 6)):
            o.append(f'<path d="M{cxx - 34} {y - 24}H{cxx + 34}Q{cxx + 16 * side} {y + h * 0.5:.0f} {cxx + 30 * side} {y + h + 10}H{cxx - 30 * side}Q{cxx - 14 * side} {y + h * 0.5:.0f} {cxx - 34} {y - 24}Z" fill="{curtain}"/>')
            o.append(f'<path d="M{cxx - 10} {y - 20}Q{cxx - 2 * side} {y + h * 0.5:.0f} {cxx + 8 * side} {y + h + 8}" stroke="{cd}" stroke-width="8" fill="none"/>')
    if board:
        x, y, w, h = board
        if kind == "1939":
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#A88663"/><rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="#BC9C78"/>'
                     f'<rect x="{x + 14}" y="{y + 14}" width="{w - 28}" height="{h - 28}" fill="#6F7B71"/>'
                     f'<path d="M{x + 50} {y + 60}Q{x + 110} {y + 44} {x + 170} {y + 64}M{x + 50} {y + 96}Q{x + 100} {y + 88} {x + 130} {y + 100}M{x + 190} {y + 88}Q{x + 240} {y + 72} {x + 290} {y + 90}" stroke="#8D978E" stroke-width="5" fill="none" stroke-linecap="round"/>'
                     f'<rect x="{x + 60}" y="{y + 140}" width="96" height="40" rx="8" fill="none" stroke="#97A198" stroke-width="4"/>'
                     f'<circle cx="{x + 80}" cy="{y + 186}" r="9" fill="none" stroke="#97A198" stroke-width="4"/><circle cx="{x + 136}" cy="{y + 186}" r="9" fill="none" stroke="#97A198" stroke-width="4"/>'
                     f'<rect x="{x + 6}" y="{y + h}" width="{w - 12}" height="10" fill="#93744F"/>'
                     f'<rect x="{x + 60}" y="{y + h - 6}" width="34" height="8" rx="3" fill="#EDE7DA"/><rect x="{x + w - 110}" y="{y + h - 10}" width="54" height="12" rx="3" fill="#7A6450"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{NAVY}"/><rect x="{x + 12}" y="{y + 12}" width="{w - 24}" height="{h - 24}" rx="6" fill="#E9EEF5"/>'
                     f'<path d="M{x + 40} {y + h - 50}Q{x + w * 0.35:.0f} {y + 40} {x + w * 0.62:.0f} {y + h * 0.55:.0f}T{x + w - 40} {y + 50}" stroke="{NAVY}" stroke-width="5" fill="none" stroke-dasharray="14 10"/>'
                     + pin(x + 40, y + h - 40, 0.42) + pin(x + w * 0.62, y + h * 0.55, 0.42) + pin(x + w - 40, y + 60, 0.42))
    if clock:
        x, y = clock
        o.append(f'<circle cx="{x}" cy="{y}" r="36" fill="{shade(rail_c, 0.8)}"/><circle cx="{x}" cy="{y}" r="29" fill="#FBF8F1"/>'
                 + "".join(f'<rect x="{x - 1.5}" y="{y - 26}" width="3" height="6" fill="#8C7F6A" transform="rotate({a} {x} {y})"/>' for a in range(0, 360, 30))
                 + f'<path d="M{x} {y}V{y - 18}M{x} {y}L{x + 13} {y + 6}" stroke="#3E3A36" stroke-width="3.5" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="3" fill="#3E3A36"/>')
    return "".join(o)


def boards(y0, y1, kind="1939"):
    """The floor: plain and light, a skirting board where it meets the wall."""
    base, line = (A_FLOOR, A_FLOOR_LN) if kind == "1939" else (FLOOR, FLOOR_LN)
    skirt = "#D9CBB2" if kind == "1939" else "#EADFCB"
    return (f'<rect y="{y0}" width="1080" height="{y1 - y0}" fill="{base}"/>'
            f'<rect y="{y0 - 14}" width="1080" height="14" fill="{skirt}"/><rect y="{y0}" width="1080" height="6" fill="{line}"/>')


def room():
    return room_wall("1939", clock=(1012, 720)) + boards(1150, 1920)


def paint_can(cx, by, w=46, h=52, body="#A39C8E", band="#CBC2B0", paint=None):
    rim = shade(body, 0.85)
    o = [f'<rect x="{cx - w / 2}" y="{by - h}" width="{w}" height="{h}" rx="4" fill="{body}"/>',
         f'<rect x="{cx - w / 2}" y="{by - h + 12}" width="{w}" height="16" fill="{band}"/>',
         f'<rect x="{cx - w / 2 + w * 0.62:.1f}" y="{by - h}" width="{w * 0.38:.1f}" height="{h}" fill="{rim}" fill-opacity=".45"/>',
         f'<ellipse cx="{cx}" cy="{by - h}" rx="{w / 2}" ry="{w * 0.16:.1f}" fill="{rim}"/>']
    if paint:
        o.append(f'<ellipse cx="{cx}" cy="{by - h}" rx="{w / 2 - 4}" ry="{w * 0.12:.1f}" fill="{paint}"/>')
    return "".join(o)


def long_table():
    o = [f'<path d="M110 1196H970L940 1180H140Z" fill="{A_SH}"/>',
         f'<rect x="170" y="1060" width="28" height="128" fill="{WOOD_L}"/><rect x="882" y="1060" width="28" height="128" fill="{WOOD_L}"/>',
         f'<rect x="170" y="1060" width="9" height="128" fill="#FFFFFF" fill-opacity=".14"/><rect x="882" y="1060" width="9" height="128" fill="#FFFFFF" fill-opacity=".14"/>',
         f'<rect x="140" y="1018" width="800" height="48" fill="{WOOD_F}"/>',
         f'<rect x="160" y="1028" width="360" height="28" rx="3" fill="none" stroke="{WOOD_L}" stroke-width="3"/><rect x="560" y="1028" width="360" height="28" rx="3" fill="none" stroke="{WOOD_L}" stroke-width="3"/>',
         f'<rect x="128" y="1000" width="824" height="20" rx="4" fill="url(#gWood)"/>',
         f'<rect x="128" y="1000" width="824" height="4" rx="2" fill="#D9B892"/>']
    o.append(f'<rect x="452" y="992" width="104" height="10" rx="2" fill="#F6F1E6" transform="rotate(-3 504 997)"/><rect x="462" y="985" width="90" height="9" rx="2" fill="#E6DFD0" transform="rotate(4 507 990)"/>')
    o.append(f'<rect x="560" y="994" width="60" height="5" rx="2" fill="#5C4A3A" transform="rotate(-8 590 996)"/>')
    o.append(f'<rect x="612" y="993" width="92" height="9" rx="2" fill="#F6F1E6" transform="rotate(2 658 997)"/><rect x="622" y="987" width="76" height="8" rx="2" fill="#E6DFD0"/>')
    for i, c in enumerate(["#9AA79B", "#B7998C", "#8E9DB0", "#A9A08C", "#C2B39A"]):
        o.append(f'<rect x="828" y="952" width="16" height="50" rx="4" fill="{c}" stroke="#F7F1E6" stroke-width="1.5" transform="rotate({-34 + i * 17} 836 998)"/>')
    o.append(f'<circle cx="836" cy="998" r="5" fill="#6B5848"/>')
    o.append(paint_can(922, 1002, 40, 44, paint="#B7998C"))
    return "".join(o)


def table_front(y_top=1084, y_front=1136, y_base=1192, kind="1939"):
    """A table seen front on and a little from above: its top, its front edge, its legs."""
    if kind == "1939":
        top_f, edge, leg, sh = "url(#gWood)", WOOD_F, WOOD_L, A_SH
    else:
        top_f, edge, leg, sh = "url(#gWoodNow)", "#D3DDEA", "#B9C8DB", FLOOR_SH
    return (f'<path d="M-20 {y_base + 4}H1100V{y_base + 14}H-20Z" fill="{sh}"/>'
            f'<polygon points="40,{y_top} 1040,{y_top} 1100,{y_front} -20,{y_front}" fill="{top_f}"/>'
            f'<polygon points="40,{y_top} 1040,{y_top} 1043,{y_top + 6} 37,{y_top + 6}" fill="#FFFFFF" fill-opacity=".22"/>'
            + "".join(f'<path d="M{x0} {y_top + 12 + k * 13}H{x0 + ln}" stroke="#000000" stroke-opacity=".06" stroke-width="3" stroke-linecap="round"/>'
                      for k, (x0, ln) in enumerate([(90, 300), (520, 420), (60, 220), (700, 300)]))
            + f'<rect x="-20" y="{y_front}" width="1120" height="{y_base - y_front}" fill="{edge}"/>'
            f'<rect x="-20" y="{y_front}" width="1120" height="5" fill="#FFFFFF" fill-opacity=".18"/>')


def tabletop_scene():
    """The table seen from above at an angle, filling the lower frame, for the paint samples."""
    o = [room_wall("1939", rail=820, win=(110, 650, 250, 160), board=(640, 650, 330, 160), clock=(522, 714), bottom=930)]
    o.append(f'<rect y="930" width="1080" height="990" fill="{A_FLOOR}"/>')
    o.append(f'<polygon points="30,900 1050,900 1180,1172 -100,1172" fill="url(#gWood)"/>')
    for k, (x0, x1, y) in enumerate([(60, 420, 930), (520, 980, 952), (20, 300, 990), (380, 900, 1020), (40, 640, 1066), (700, 1100, 1100), (-40, 380, 1130)]):
        o.append(f'<path d="M{x0} {y}H{x1}" stroke="#000000" stroke-opacity=".055" stroke-width="4" stroke-linecap="round"/>')
    o.append(f'<polygon points="30,900 1050,900 1054,908 26,908" fill="#FFFFFF" fill-opacity=".25"/>')
    o.append(f'<rect x="-20" y="1172" width="1120" height="28" fill="{WOOD_F}"/><rect x="-20" y="1172" width="1120" height="5" fill="#FFFFFF" fill-opacity=".16"/>')
    return "".join(o)


def muted_colours(n=50, seed=1939):
    rnd = random.Random(seed)
    out = []
    hues = [h for h in range(0, 360, 7) if not 28 <= h <= 66]
    rnd.shuffle(hues)
    for i in range(n):
        h = hues[i % len(hues)] / 360
        l = 0.50 + rnd.random() * 0.24
        s = 0.14 + rnd.random() * 0.18
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        out.append("#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255)))
    return out


PICK = 33  # the strip that becomes the warm orange-yellow
PICK_MUTED = "#D1A55A"


def sample_strip(x, y_end, length, col, w=44):
    """One paint strip: three shades of its colour and a white tab at the rivet end."""
    lt, dk = tint(col, 0.28), shade(col, 0.86)
    seg = (length - 54) / 3
    yb = y_end + length
    return (f'<rect x="{x - w / 2}" y="{y_end}" width="{w}" height="{length}" rx="9" fill="#FBF8F1" stroke="#E5DCCB" stroke-width="2"/>'
            f'<rect x="{x - w / 2 + 4}" y="{y_end + 4}" width="{w - 8}" height="{seg:.1f}" rx="6" fill="{lt}"/>'
            f'<rect x="{x - w / 2 + 4}" y="{y_end + 6 + seg:.1f}" width="{w - 8}" height="{seg:.1f}" fill="{col}"/>'
            f'<rect x="{x - w / 2 + 4}" y="{y_end + 8 + 2 * seg:.1f}" width="{w - 8}" height="{seg:.1f}" fill="{dk}"/>'
            f'<rect x="{x - 12}" y="{yb - 40}" width="24" height="4" rx="2" fill="#D8CFBE"/><rect x="{x - 9}" y="{yb - 30}" width="18" height="4" rx="2" fill="#D8CFBE"/>')


def fan_on_table(cx=540, cy=1128, length=372, spread=78, n=50, squash=0.5):
    cols = muted_colours(n)
    cols[PICK] = PICK_MUTED
    strips, shadow = [], []
    for i in range(n):
        a = -spread + i * (2 * spread / (n - 1))
        shadow.append(f'<rect x="{cx - 22}" y="{cy - length - 26}" width="44" height="{length}" rx="9" fill="#8A6A4D" fill-opacity=".55" transform="rotate({a:.2f} {cx} {cy})"/>')
        strips.append(f'<g transform="rotate({a:.2f} {cx} {cy})">{sample_strip(cx, cy - length - 26, length, cols[i])}</g>')
    flat = f"translate({cx} {cy}) scale(1 {squash}) translate({-cx} {-cy})"
    return (f'<g transform="translate(10 12) {flat}">{"".join(shadow)}</g>'
            f'<g transform="{flat}">{"".join(strips)}</g>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="20" ry="12" fill="#6B5848"/><ellipse cx="{cx}" cy="{cy - 2}" rx="8" ry="5" fill="#D8CBB5"/>')


PICK_YELLOW = "#F5A523"   # the warm orange-yellow chosen in 1939: the one strong strip in the deck
TOP_WOOD, TOP_SEAM = "#DCC29C", "#CDB087"


def topview_table():
    """The 1939 table seen from directly above: light oak boards running across the frame."""
    o = [f'<rect width="1080" height="1920" fill="{TOP_WOOD}"/>']
    for y in range(150, 1920, 232):
        o.append(f'<rect y="{y}" width="1080" height="4" fill="{TOP_SEAM}"/>')
    for x0, y, ln in [(60, 330, 260), (620, 410, 300), (180, 610, 200), (760, 700, 220), (40, 900, 180),
                      (820, 1250, 200), (90, 1520, 300), (640, 1600, 260), (300, 1760, 220)]:
        o.append(f'<path d="M{x0} {y}H{x0 + ln}" stroke="#000000" stroke-opacity=".045" stroke-width="4" stroke-linecap="round"/>')
    return "".join(o)


def can_top(cx, cy, r, paint=None, body="#A39C8E"):
    """A paint can seen from above: a flat offset shadow, the rim, and the paint or the lid."""
    rim, inner = shade(body, 0.88), tint(body, 0.25)
    o = [f'<circle cx="{cx + 10}" cy="{cy + 12}" r="{r}" fill="#8A6A4D" fill-opacity=".28"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{rim}"/><circle cx="{cx}" cy="{cy}" r="{r - 8}" fill="{body}"/>']
    if paint:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 16}" fill="{paint}"/>'
                 f'<path d="M{cx - (r - 30)} {cy - 10}Q{cx} {cy - (r - 34)} {cx + (r - 30)} {cy - 14}" stroke="{tint(paint, 0.3)}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    else:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 20}" fill="none" stroke="{inner}" stroke-width="5"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r - 40}" fill="none" stroke="{inner}" stroke-width="3"/>')
    return "".join(o)


def notebook_top(x, y, ang=-9):
    """An open notebook seen from above, with a pencil across it."""
    return (f'<g transform="rotate({ang} {x} {y})">'
            f'<rect x="{x - 150 + 10}" y="{y - 190 + 12}" width="300" height="380" rx="8" fill="#8A6A4D" fill-opacity=".28"/>'
            f'<rect x="{x - 150}" y="{y - 190}" width="300" height="380" rx="8" fill="#7E6B58"/>'
            f'<rect x="{x - 142}" y="{y - 182}" width="284" height="364" rx="5" fill="#F4EFE4"/>'
            + "".join(f'<rect x="{x - 116}" y="{y - 150 + k * 34}" width="{200 - (k % 3) * 40}" height="5" rx="2" fill="#CFC5B2"/>' for k in range(9))
            + f'<g transform="rotate(32 {x} {y})"><rect x="{x - 14}" y="{y - 160}" width="28" height="300" rx="6" fill="#C8A35C"/>'
            f'<rect x="{x - 14}" y="{y + 110}" width="28" height="30" fill="#BCA88A"/><path d="M{x - 14} {y - 160}L{x} {y - 206}L{x + 14} {y - 160}Z" fill="#E9D9B8"/>'
            f'<path d="M{x - 5} {y - 192}L{x} {y - 206}L{x + 5} {y - 192}Z" fill="#3E3A36"/></g></g>')


def fan_top(cx=540, cy=1116, length=486, spread=66, n=50, pull=48):
    """The fan deck from directly above, so every strip faces the camera. Fifty muted strips,
    and one, the warm orange-yellow, pulled out of the deck and lying on top of it."""
    cols = muted_colours(n)
    rows, shadows, pick = [], [], ""
    for i in range(n):
        a = -spread + i * (2 * spread / (n - 1))
        ln = length + (pull if i == PICK else 0)
        y_end = cy - ln + 34
        sh = f'<rect x="{cx - 25 + 8}" y="{y_end + 10}" width="50" height="{ln}" rx="9" fill="#8A6A4D" fill-opacity=".22" transform="rotate({a:.2f} {cx} {cy})"/>'
        g = f'<g transform="rotate({a:.2f} {cx} {cy})">{sample_strip(cx, y_end, ln, PICK_YELLOW if i == PICK else cols[i], w=50)}</g>'
        if i == PICK:
            pick = sh + g
        else:
            shadows.append(sh)
            rows.append(g)
    return ("".join(shadows) + "".join(rows) + pick
            + f'<circle cx="{cx + 6}" cy="{cy + 8}" r="24" fill="#8A6A4D" fill-opacity=".3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="24" fill="#8C6E3F"/><circle cx="{cx}" cy="{cy}" r="15" fill="#C9A867"/><circle cx="{cx}" cy="{cy}" r="6" fill="#8C6E3F"/>')


def flat_strip(x, y, ang, col, length=230, squash=0.5):
    """A loose strip lying on the table."""
    return (f'<g transform="translate({x} {y}) scale(1 {squash}) rotate({ang})">'
            f'<rect x="-14" y="{-length / 2 + 12}" width="44" height="{length}" rx="9" fill="#8A6A4D" fill-opacity=".5"/>'
            f'<g transform="translate(0 {-length / 2})">{sample_strip(0, 0, length, col)}</g></g>')


def notebook(x, y, ang=-8):
    return (f'<g transform="translate({x} {y}) scale(1 .55) rotate({ang})">'
            f'<rect x="-86" y="-110" width="180" height="230" rx="8" fill="#8A6A4D" fill-opacity=".5"/>'
            f'<rect x="-96" y="-122" width="180" height="230" rx="8" fill="#7E6B58"/><rect x="-90" y="-118" width="170" height="222" rx="5" fill="#F4EFE4"/>'
            + "".join(f'<rect x="-76" y="{-96 + k * 24}" width="{130 - (k % 3) * 22}" height="5" rx="2" fill="#CFC5B2"/>' for k in range(8))
            + f'<rect x="40" y="-150" width="12" height="200" rx="5" fill="#C8A35C" transform="rotate(24 46 -50)"/></g>')


CARD = dict(x=250, y=640, w=580, h=470, label=168)
TABLE = dict(top=1084, front=1136, base=1186)


def card_holder(kind="1939"):
    """The little wooden block with a slot that holds the sample card upright on the table."""
    x, w = CARD["x"] + 130, CARD["w"] - 260
    y = CARD["y"] + CARD["h"] - 16
    col, side = (WOOD_F, WOOD_L) if kind == "1939" else (NAVY2, NAVY)
    return (f'<path d="M{x - 30} {y + 44}H{x + w + 110}L{x + w + 60} {y + 20}H{x}Z" fill="#000000" fill-opacity=".12"/>'
            f'<polygon points="{x + 8},{y - 6} {x + w - 8},{y - 6} {x + w},{y + 6} {x},{y + 6}" fill="{tint(col, 0.25)}"/>'
            f'<rect x="{x}" y="{y + 6}" width="{w}" height="30" rx="3" fill="{col}"/>'
            f'<rect x="{x + w - 70}" y="{y + 6}" width="70" height="30" fill="{side}"/>')


def swatch_card(colour, gloss=False, check=False, kind="1939"):
    """A sample card standing in its holder on the table: a wide colour field inside
    a white card, a label panel, and a flat shadow on the wall and the table."""
    x, y, w, h, lab = CARD["x"], CARD["y"], CARD["w"], CARD["h"], CARD["label"]
    m = 24
    top = h - lab
    wall_sh = A_SH if kind == "1939" else "#ECE2CF"
    o = [f'<rect x="{x + 22}" y="{y - 8}" width="{w}" height="{h - 60}" rx="24" fill="{wall_sh}"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="#FFFDF7"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="none" stroke="#E6DDCB" stroke-width="3"/>',
         f'<rect x="{x + m}" y="{y + m}" width="{w - 2 * m}" height="{top - m}" rx="14" fill="{colour}"/>',
         f'<rect x="{x + m}" y="{y + m}" width="{w - 2 * m}" height="{top - m}" rx="14" fill="url(#gSheen)"/>',
         f'<path d="M{x + m} {y + top - 34}V{y + top - 14}Q{x + m} {y + top} {x + m + 14} {y + top}H{x + w - m - 14}Q{x + w - m} {y + top} {x + w - m} {y + top - 14}V{y + top - 34}Z" fill="{shade(colour, 0.92)}"/>',
         f'<circle cx="{x + w / 2}" cy="{y + 12}" r="6" fill="#E6DDCB"/>']
    if gloss:
        o.append(f'<polygon points="{x + m + 140},{y + m} {x + m + 270},{y + m} {x + m + 60},{y + top} {x + m},{y + top} {x + m},{y + m + 190}" fill="#FFFFFF" fill-opacity=".30"/>')
        o.append(f'<polygon points="{x + m + 310},{y + m} {x + m + 350},{y + m} {x + m + 140},{y + top} {x + m + 100},{y + top}" fill="#FFFFFF" fill-opacity=".22"/>')
    if check:
        cx, cy = x + w - 6, y + 6
        o.append(f'<g data-k="check" data-ox="{cx}" data-oy="{cy}"><circle cx="{cx}" cy="{cy}" r="46" fill="#FFFFFF"/><circle cx="{cx}" cy="{cy}" r="38" fill="{GREEN}"/>'
                 f'<path d="M{cx - 17} {cy + 1}L{cx - 5} {cy + 13}L{cx + 18} {cy - 12}" stroke="#FFFFFF" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    o.append(card_holder(kind))
    return "".join(o)


def card_label(main, sub=None):
    """HTML over the card's white label area."""
    x, y, w, h, lab = CARD["x"], CARD["y"], CARD["w"], CARD["h"], CARD["label"]
    top = y + h - lab
    inner = f'<span class="cm">{main}</span>' + (f'<span class="cs">{sub}</span>' if sub else "")
    return (f'<div class="cl" style="left:{pct_x(x + 28)};width:{pct_x(w - 56)};top:{pct_y(top + 2)};height:{pct_y(lab - 30)}">'
            f'{inner}</div>')


def stamp(cx, cy, text, rot=-6, w=430, h=200, col=NAVY):
    return (f'<g transform="rotate({rot} {cx} {cy})"><g data-k="stampb" data-ox="{cx}" data-oy="{cy}">'
            f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="14" fill="none" stroke="{col}" stroke-width="12"/>'
            f'<rect x="{cx - w / 2 + 20}" y="{cy - h / 2 + 20}" width="{w - 40}" height="{h - 40}" rx="6" fill="none" stroke="{col}" stroke-width="4"/></g>'
            f'<text data-k="stampt" x="{cx}" y="{cy + 54}" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" font-weight="800" '
            f'font-size="150" letter-spacing="4" fill="{col}">{text}</text></g>')


def red_tag(cx, cy, rot=-7, opacity=1):
    w, h = 560, 116
    x0, y0 = cx - w / 2, cy - h / 2
    return (f'<g transform="rotate({rot} {cx} {cy})" opacity="{opacity}">'
            f'<path d="M{x0 + 30} {y0 + 10}H{x0 + w}V{y0 + h + 10}H{x0 + 30}L{x0} {y0 + h - 20}V{y0 + 40}Z" fill="#000000" fill-opacity=".14"/>'
            f'<path d="M{x0 + 30} {y0}H{x0 + w - 10}Q{x0 + w} {y0} {x0 + w} {y0 + 10}V{y0 + h - 10}Q{x0 + w} {y0 + h} {x0 + w - 10} {y0 + h}H{x0 + 30}L{x0} {y0 + h - 30}V{y0 + 30}Z" fill="{RED}"/>'
            f'<path d="M{x0 + 30} {y0}H{x0 + w - 10}Q{x0 + w} {y0} {x0 + w} {y0 + 10}V{y0 + 18}H{x0 + 22}L{x0 + 30} {y0}Z" fill="#E86A57"/>'
            f'<circle cx="{x0 + 34}" cy="{cy}" r="12" fill="#F4E9DA"/><circle cx="{x0 + 34}" cy="{cy}" r="5" fill="#A6301F"/>'
            f'<path d="M{x0 + 34} {cy}C{x0 - 10} {cy - 30} {x0 - 30} {cy - 70} {x0 - 40} {cy - 110}" stroke="#C9B48F" stroke-width="4" fill="none"/>'
            f'<polygon points="{x0 + 92},{cy - 26} {x0 + 120},{cy + 24} {x0 + 64},{cy + 24}" fill="#FFFFFF"/>'
            f'<rect x="{x0 + 89}" y="{cy - 8}" width="6" height="18" rx="2" fill="{RED}"/><circle cx="{x0 + 92}" cy="{cy + 16}" r="3.5" fill="{RED}"/>'
            f'<text x="{x0 + 140}" y="{cy + 15}" font-family="Montserrat, Arial, sans-serif" font-weight="800" font-size="42" fill="#FFFFFF">Lead-Based Paint</text>'
            f'</g>')


def hazard_tag(cx, cy, rot=-8):
    """A red tag on a string with a hazard sign and no words: the caption says lead-based paint."""
    w, h = 176, 116
    x0, y0 = cx - w / 2, cy - h / 2
    tx, ty = x0 + 104, cy   # the sign's centre
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<path d="M{x0 + 30 + 8} {y0 + 10}H{x0 + w + 8}V{y0 + h + 10}H{x0 + 30 + 8}L{x0 + 8} {y0 + h - 20}V{y0 + 40}Z" fill="#000000" fill-opacity=".14"/>'
            f'<path d="M{x0 + 30} {y0}H{x0 + w - 10}Q{x0 + w} {y0} {x0 + w} {y0 + 10}V{y0 + h - 10}Q{x0 + w} {y0 + h} {x0 + w - 10} {y0 + h}H{x0 + 30}L{x0} {y0 + h - 30}V{y0 + 30}Z" fill="{RED}"/>'
            f'<path d="M{x0 + 30} {y0}H{x0 + w - 10}Q{x0 + w} {y0} {x0 + w} {y0 + 10}V{y0 + 18}H{x0 + 22}L{x0 + 30} {y0}Z" fill="#E86A57"/>'
            f'<circle cx="{x0 + 32}" cy="{cy}" r="12" fill="#F4E9DA"/><circle cx="{x0 + 32}" cy="{cy}" r="5" fill="#A6301F"/>'
            f'<path d="M{x0 + 32} {cy}C{x0 - 12} {cy - 30} {x0 - 34} {cy - 70} {x0 - 44} {cy - 112}" stroke="#C9B48F" stroke-width="4" fill="none"/>'
            f'<path d="M{tx} {ty - 40}L{tx + 42} {ty + 34}H{tx - 42}Z" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="8" stroke-linejoin="round"/>'
            f'<rect x="{tx - 5}" y="{ty - 16}" width="10" height="30" rx="4" fill="{RED}"/><circle cx="{tx}" cy="{ty + 24}" r="6" fill="{RED}"/>'
            f'</g>')


def pin(cx, cy, s=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({s})"><ellipse cx="0" cy="2" rx="22" ry="7" fill="#000000" fill-opacity=".14"/>'
            f'<path d="M0 0C-34 -40 -40 -58 -40 -74A40 40 0 0 1 40 -74C40 -58 34 -40 0 0Z" fill="{GOLD}"/>'
            f'<path d="M0 0C-34 -40 -40 -58 -40 -74A40 40 0 0 1 0 -114C-14 -96 -18 -70 0 0Z" fill="#FFD36E"/>'
            f'<circle cx="0" cy="-74" r="15" fill="{NAVY}"/></g>')


# ---------------------------------------------------------------- frames
def hook(k, body, ox=None, oy=None):
    """A named group that animatic.py moves; ox, oy are its transform origin in frame px."""
    org = f' data-ox="{ox}" data-oy="{oy}"' if ox is not None else ""
    return f'<g data-k="{k}"{org}>{body}</g>'


def frame_svg(body):
    return f'<svg class="sc" viewBox="0 0 1080 1920" aria-hidden="true">{body}</svg>'


def logo(kind="n"):
    return f'<i class="lg {kind}"></i>'


def eyebrow(y, text):
    return f'<div class="eb" style="top:{pct_y(y)}">{text}</div>'


def title(y, text, size=64, cls="tt"):
    return f'<div class="{cls}" style="top:{pct_y(y)};--fs:{cq(size)}">{text}</div>'


def keep_marks(text):
    """A highlighted phrase never breaks over two lines: its box stays whole (round 8)."""
    return re.sub(r"<b>(.*?)</b>", lambda m: "<b>" + m.group(1).replace(" ", "&nbsp;") + "</b>", text)


def cap(text):
    return f'<div class="cap">{keep_marks(text)}</div>'


def standin():
    return '<div class="si">Stock clip, drawn stand-in</div>'


# Shots 1, 2 and 13 take the ground of the BusPlanner post: white to cream, a soft circle in the
# top corner and the side view on a gold line, with the headline centred (round 5).
POST_GROUND = 1170
SIDE_INK = (46, 1486)   # the side view's drawn extent, mirror to rear bumper, in local units
SIDE_HERO = dict(x=540 - (sum(SIDE_INK) / 2 - SIDE_VB[0]) * 871 / SIDE_VB[2], w=871)   # whole and centred: ink from x 108 to 972
TOP = 430   # the ink of the first line of text above a scene: 165 px clear of the logo, which ends at y 265


def post_sky(circle=True):
    return '<rect width="1080" height="1920" fill="url(#gPost)"/>' + ('<circle cx="1010" cy="250" r="300" fill="#FEF0D3"/>' if circle else "")


def post_ground(g=POST_GROUND, line=True):
    return (f'<rect y="{g}" width="1080" height="{1920 - g}" fill="#FFF3DA"/>'
            + (f'<rect y="{g}" width="1080" height="12" fill="{GOLD}"/>' if line else ""))


def headline(y, html_text, size, cls=""):
    return f'<div class="ph{(" " + cls) if cls else ""}" style="top:{pct_y(y)};--fs:{cq(size)}">{html_text}</div>'


def f01():
    body = post_sky() + post_ground() + sbus(SIDE_HERO["x"], POST_GROUND, SIDE_HERO["w"])
    return (frame_svg(body) + logo()
            + headline(406, 'Why Are School<br>Buses <span class="pl">Yellow?</span>', 100)
            + cap("It’s not random."))


def f02():
    g = POST_GROUND
    body = (post_sky() + f'<g transform="translate(540 {g}) scale(1.25) translate(-540 {-g})">{town(g, school_x=540, school_s=1.0)}</g>'.join(['<g data-k="town">', '</g>']) + post_ground()
            + sbus(SIDE_HERO["x"], POST_GROUND, SIDE_HERO["w"]) + stamp(540, 534, "1939", w=380, h=170))
    return frame_svg(body) + logo() + cap("It was decided at one <b>conference</b> in 1939.")


def telegraph_pole(x, fy, h=520, col=None):
    col = col or A4
    top = fy - h
    return (f'<rect x="{x - 7}" y="{top}" width="14" height="{h}" fill="{col}"/><rect x="{x - 7}" y="{top}" width="5" height="{h}" fill="#FFFFFF" fill-opacity=".18"/>'
            f'<rect x="{x - 70}" y="{top + 36}" width="140" height="12" rx="2" fill="{col}"/><rect x="{x - 52}" y="{top + 82}" width="104" height="10" rx="2" fill="{col}"/>'
            + "".join(f'<rect x="{x + dx - 4}" y="{top + 24}" width="8" height="13" rx="3" fill="#EDE6D8"/>' for dx in (-58, -30, 30, 58)))


def street_lamp(x, fy, h=250, col=None):
    col = col or A4
    return (f'<rect x="{x - 5}" y="{fy - h}" width="10" height="{h}" fill="{col}"/><rect x="{x - 14}" y="{fy - 16}" width="28" height="16" rx="3" fill="{col}"/>'
            f'<path d="M{x - 18} {fy - h}L{x - 12} {fy - h - 38}H{x + 12}L{x + 18} {fy - h}Z" fill="#EFE6D2"/><rect x="{x - 22}" y="{fy - h - 2}" width="44" height="8" rx="3" fill="{col}"/>'
            f'<path d="M{x - 14} {fy - h - 38}L{x} {fy - h - 52}L{x + 14} {fy - h - 38}Z" fill="{col}"/>')


def f03():
    fy = 1060
    body = [sky("1939"),
            f'<g transform="translate(540 {fy}) scale(1.22) translate(-540 {-fy})">{oldtown(fy)}</g>',
            f'<path d="M-20 {fy - 452}Q300 {fy - 400} 560 {fy - 440}T1100 {fy - 446}M-20 {fy - 410}Q300 {fy - 360} 560 {fy - 400}T1100 {fy - 404}" stroke="{A4}" stroke-width="3" fill="none"/>',
            telegraph_pole(150, fy + 6, col="#A39480"), telegraph_pole(930, fy + 6, col="#A39480"),
            street_lamp(330, fy, col="#9A8B76"), street_lamp(560, fy, 270, col="#9A8B76"),
            f'<rect y="{fy}" width="1080" height="{1920 - fy}" fill="{A_FLOOR}"/>',
            f'<rect y="{fy}" width="1080" height="22" fill="#E3D7C2"/><rect y="{fy + 22}" width="1080" height="6" fill="#D3C4AA"/>',
            f'<rect y="{fy + 28}" width="1080" height="112" fill="#E8DECB"/>',
            "".join(f'<rect x="{x}" y="{fy + 80}" width="70" height="7" rx="3" fill="#F3EDE2"/>' for x in range(10, 1080, 150)),
            f'<rect y="{fy + 140}" width="1080" height="6" fill="#D3C4AA"/>',
            hook("veh1", sedan(380, fy + 50 - 170, 0.85)),
            hook("veh0", vintage_bus(-96, fy + 132 - 250, 1.25, "#8FA68F", "#E4D6C2", "wagon")),
            hook("veh2", vintage_bus(560, fy + 132 - 250, 1.25, "#B0685B", "#E4D6C2", "coach"))]
    return frame_svg("".join(body)) + logo() + cap("With no <b>national standard</b>,")


def f04():
    body = [room()]
    S = 1.15
    seated = [(476, "#4F5A66", SKIN[1], "#46505C", "cap", "#7A5148", False, False),
              (656, "#7B7064", SKIN[0], HAIR[3], "bald", "#55606E", False, True),
              (836, "#6A6270", SKIN[2], HAIR[2], "bob", None, True, False)]
    for cx, suit, skin, hc, hk, tie, woman, gl in seated:
        body.append(person(cx, 1002 - 170 * S, 1002, suit, skin, hc, hk, tie or "#8C5A4E", woman, gl, s=S))
    cx, top = 268, 1002 - 230 * S
    body.append(person(cx, top, 1002, "#3F4B5C", SKIN[3], HAIR[0], "part", "#7A3F38", hands=False, s=S, chair=False))
    body.append(f'<path d="M{cx + 60} {top + 150}Q{cx + 92} {top + 196} {cx + 120} {top + 176}" stroke="#36414F" stroke-width="38" fill="none" stroke-linecap="round"/>'
                f'<path d="M{cx + 104} {top + 184}L{cx + 116} {top + 178}" stroke="#F2ECE0" stroke-width="10" stroke-linecap="round"/>')
    body.append(f'<ellipse cx="{cx + 134}" cy="{top + 168}" rx="17" ry="14" fill="{SKIN[3]}"/><ellipse cx="{cx + 146}" cy="{top + 160}" rx="7" ry="5" fill="{SKIN[3]}"/>')
    body.append(long_table())
    for cx, suit, skin, *_ in seated:
        body.append(hands_on_table(cx, 1004, suit, skin, S))
    # a light name card in the post's info-card style: cream, a thin rule, navy name, grey line
    nx, ny, nw, nh, r, px = 108, 596, 400, 112, 14, 268   # px: Dr. Cyr's centre
    body.append(f'<path d="M{nx + r} {ny}H{nx + nw - r}Q{nx + nw} {ny} {nx + nw} {ny + r}V{ny + nh - r}Q{nx + nw} {ny + nh} {nx + nw - r} {ny + nh}'
                f'H{px + 20}L{px} {ny + nh + 18}L{px - 20} {ny + nh}H{nx + r}Q{nx} {ny + nh} {nx} {ny + nh - r}V{ny + r}Q{nx} {ny} {nx + r} {ny}Z" '
                f'fill="#FFFDF8" stroke="#D6C7AB" stroke-width="3" stroke-linejoin="round"/>')
    ov = (logo() + eyebrow(512, "Teachers College, Columbia University")
          + f'<div class="nc" style="left:{pct_x(nx)};top:{pct_y(ny)};width:{pct_x(nw)};height:{pct_y(nh)}"><span class="n1">Dr. Frank Cyr</span><span class="n2">Educator from Nebraska</span></div>'
          + cap("Dr. Frank Cyr brought"))
    return frame_svg("".join(body)) + ov


def f05():
    """Straight down on the table, so the strips face the camera (owner, round 8)."""
    body = [topview_table(),
            can_top(118, 600, 96, paint="#9AA79B"), can_top(286, 446, 70),
            notebook_top(918, 520),
            hook("fan", fan_top(), 540, 1116)]
    return frame_svg("".join(body)) + logo() + cap("They went through <b>50 paint samples</b>")


def card_room(kind="1939"):
    if kind == "1939":
        return (room_wall("1939", rail=930, win=(40, 660, 170, 250), board=(870, 680, 220, 220), clock=None, bottom=TABLE["top"])
                + boards(TABLE["top"], 1920) + table_front(**{"y_top": TABLE["top"], "y_front": TABLE["front"], "y_base": TABLE["base"]}))
    return (room_wall("now", rail=930, win=(40, 660, 170, 250), board=(860, 700, 180, 180), clock=None, bottom=TABLE["top"])
            + boards(TABLE["top"], 1920, "now") + table_front(TABLE["top"], TABLE["front"], TABLE["base"], "now"))


def f06():
    cols = muted_colours()
    body = [card_room(), flat_strip(120, 1114, -70, cols[3], 200, 0.32), flat_strip(965, 1112, 64, cols[41], 200, 0.32),
            swatch_card("#F5A523", check=True)]
    return frame_svg("".join(body)) + logo() + card_label("Warm Orange-Yellow", "Chosen in 1939") + cap("that stood out <b>in any light</b>.")


def fog_scene():
    """Morning fog: the road runs to the horizon and the bus comes head on, lamps lit.
    Fog is flat translucent bands, never a blur."""
    g, w, cx = 1196, 540, 540
    o = ['<rect width="1080" height="1920" fill="url(#gFog)"/>']
    o.append(f'<g opacity=".45">{skyline(1000, "#CCD2D6", "#DCE0E2")}</g>')
    for x, h, pw in [(70, 220, 80), (200, 170, 64), (880, 200, 76), (1010, 240, 84)]:
        o.append(poplar(x, 1000, h, pw, "#C3C9CC", "#B8BFC3", "#B8BFC3"))
    o.append('<rect y="1000" width="1080" height="920" fill="#D9DBD9"/>')
    o.append('<polygon points="500,1000 580,1000 1300,1920 -220,1920" fill="#C3C7C8"/>')
    o.append('<polygon points="500,1000 506,1000 -30,1920 -60,1920" fill="#E8E7E1"/><polygon points="574,1000 580,1000 1140,1920 1110,1920" fill="#E8E7E1"/>')
    o.append("".join(f'<polygon points="{537 - k * 1.5:.1f},{y} {543 + k * 1.5:.1f},{y} {544 + k * 2:.1f},{y + 20 + k * 9} {536 - k * 2:.1f},{y + 20 + k * 9}" fill="#EDEBE3"/>'
                     for k, y in enumerate([1030, 1080, 1150, 1250, 1390])))
    o.append('<rect y="600" width="1080" height="150" fill="#F4F5F3" fill-opacity=".45"/>')
    # lamp light falls on the road ahead of the bus
    s_ = w / FRONT_VB[2]
    top = g - FRONT_VB[3] * s_
    o.append(f'<g data-k="fogbus" data-ox="{cx}" data-oy="{g}">')
    for lx in (190, 740):
        x = cx - w / 2 + (lx - FRONT_VB[0]) * s_
        y = top + (672 - FRONT_VB[1]) * s_
        o.append(f'<polygon points="{x - 30:.0f},{y:.0f} {x + 30:.0f},{y:.0f} {x + 150 * (1 if lx > 465 else -1) + 110:.0f},{1420} {x + 150 * (1 if lx > 465 else -1) - 110:.0f},{1420}" fill="url(#gBeam)"/>')
    o.append(fbus(cx, g, w, "#BDC1C2"))
    for lx in (190, 740):
        x = cx - w / 2 + (lx - FRONT_VB[0]) * s_
        y = top + (672 - FRONT_VB[1]) * s_
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{26 * s_ * 1.6:.0f}" fill="#FFF8DC" fill-opacity=".55"/>')
    o.append('</g>')
    for y, h, a in [(700, 70, .30), (860, 40, .20), (1040, 54, .24), (1250, 80, .20)]:
        o.append(f'<rect y="{y}" width="1080" height="{h}" fill="#F4F5F3" fill-opacity="{a}"/>')
    return "".join(o)


def f07():
    return (frame_svg(fog_scene()) + logo()
            + cap("Yellow is one of the <b>easiest colors</b>") + standin())


def f08():
    body = card_room() + swatch_card("#EB9C1A") + hook("tag", hazard_tag(772, 652))
    return frame_svg(body) + logo() + card_label("National School Bus Chrome") + cap("was <b>lead-based paint</b>.")


def f09():
    body = card_room() + swatch_card("#EB9C1A") + stamp(540, 803, "1978", rot=-5, w=410, h=184)
    return frame_svg(body) + logo() + card_label("National School Bus Chrome") + cap("After the 1978 <b>lead paint ban</b>,")


def f10():
    body = card_room("now") + swatch_card("#FBBE1E", gloss=True, kind="now")
    return (frame_svg(body) + logo() + card_label("National School Bus Glossy Yellow")
            + cap("<b>color 13432</b>."))


def morning_street():
    o = ['<rect width="1080" height="1920" fill="url(#gMorn)"/>',
         '<circle cx="880" cy="700" r="58" fill="#FFEFC4"/>',
         skyline(1010, "#D6E2EE", "#E8EFF6")]
    o.append(tree(80, 1046, 180, 76, "#B9CCB0", "#A9BEA0", "#CADBC2", "#9C8C78"))
    o.append(house(150, 1046, 230, 150, "#EEF1F4", "#B6C6D8", "#D6E3EF", "#9FB3CB", "#FFFFFF"))
    o.append(house(640, 1046, 220, 140, "#F3EEE6", "#AFC0D3", "#D6E3EF", "#B39C82", "#FFFFFF"))
    o.append(tree(470, 1046, 160, 66, "#B9CCB0", "#A9BEA0", "#CADBC2", "#9C8C78"))
    o.append(tree(960, 1046, 200, 84, "#B9CCB0", "#A9BEA0", "#CADBC2", "#9C8C78"))
    o.append(bush_row(1046, [(260, 30), (560, 34), (820, 30)], "#BFD2B6", "#AFC4A6"))
    o.append('<rect y="1046" width="1080" height="44" fill="#EEE9DF"/><rect y="1088" width="1080" height="10" fill="#DAD3C5"/>')
    o.append('<rect y="1098" width="1080" height="822" fill="#CDD2D7"/>')
    o.append("".join(f'<rect x="{x}" y="1236" width="90" height="10" rx="5" fill="#F4F4F2"/>' for x in range(30, 1080, 190)))
    sx = 112   # the bus-stop sign on the far curb, clear of the bus's nose
    o.append(f'<rect x="{sx - 5}" y="860" width="10" height="214" fill="#6C7580"/><rect x="{sx - 43}" y="790" width="86" height="104" rx="10" fill="#FFFFFF" stroke="#6C7580" stroke-width="5"/>'
             f'<rect x="{sx - 25}" y="810" width="50" height="40" rx="7" fill="{BV["y"]}"/><rect x="{sx - 19}" y="816" width="38" height="14" rx="2" fill="{WIN}"/>'
             f'<circle cx="{sx - 15}" cy="854" r="5" fill="{NAVY2}"/><circle cx="{sx + 15}" cy="854" r="5" fill="{NAVY2}"/><rect x="{sx - 31}" y="866" width="62" height="10" rx="4" fill="#6C7580"/>')
    o.append(hook("bus", sbus(224, 1186, 940, "#B8BEC4")))
    return "".join(o)


def f11():
    return (frame_svg(morning_street()) + logo()
            + cap("Today, <b>millions of kids</b>") + standin())


def bus_row():
    o = ['<rect width="1080" height="1920" fill="url(#gMorn)"/>', skyline(1040, "#D6E2EE", "#E8EFF6")]
    o.append(school(540, 1040, 1.15, "#C9D6E6", "#EEF3F9", "#AFC0D8", "#DCE5F0"))
    o.append(bush_row(1040, [(60, 34), (300, 30), (780, 34), (1040, 36)], "#BFD2B6", "#AFC4A6"))
    o.append('<rect y="1040" width="1080" height="34" fill="#EEE9DF"/><rect y="1072" width="1080" height="8" fill="#DAD3C5"/>')
    o.append('<rect y="1080" width="1080" height="840" fill="#D3D7DB"/>')
    o.append(fbus(220, 1150, 330, "#BCC1C6"))
    o.append(fbus(860, 1150, 330, "#BCC1C6"))
    o.append(fbus(540, 1186, 420, "#BCC1C6"))
    return "".join(o)


def f12():
    return (frame_svg(bus_row()) + logo()
            + cap("still ride to school in that <b>yellow</b>.") + standin())


def f13():
    """The bookend of shot 1: the same ground and corner circle, the headline centred, and the
    side-view bus on the gold line, which turns into a dashed route ahead of it to a stop."""
    g, x, w = 1200, 320, 800
    p = side_at(x, g, w)
    nose = p(51, 0)[0]
    o = [post_sky(), post_ground(g, line=False)]
    o.append(f'<rect x="{nose + 20:.0f}" y="{g}" width="{1080 - nose:.0f}" height="12" fill="{GOLD}"/>')
    o.append(f'<path d="M{nose - 18:.0f} {g + 6}H186" stroke="{GOLD}" stroke-width="12" stroke-dasharray="26 18"/>')
    o.append(hook("bus", sbus(x, g, w)))
    o.append(pin(150, g + 8, 1.05))
    return (frame_svg("".join(o)) + logo("n ct")
            + headline(406, 'The Color Is Set.<br>Your Routes Are<br><span class="pl">Up to You.</span>', 86, "end")
            + f'<div class="ef p" style="top:{pct_y(g + 44)}">Follow for more school bus stories.</div>'
            + f'<div class="url" style="top:{pct_y(g + 126)}">busplanner.com</div>')


FRAMES = [
    dict(n=1, t="0.0 to 2.5 s", d=2.5, k="v", f=f01, ft=False,
         vo="It’s not random.",
         on="The ground of the BusPlanner post: white to cream, a soft circle in the top corner and the navy logo. The question is centred in navy, with “Yellow?” in navy on a BP yellow pill, as in the post. Your bus, in side view, stands whole on the gold line, centred under it.",
         mo="Still from frame 0, so the question reads before anything moves."),
    dict(n=2, t="2.5 to 6.0 s", d=3.5, k="v", f=f02,
         vo="It was decided at one conference in 1939.",
         on="The question fades; a soft-blue town and the school’s clock tower rise behind the bus, which keeps its place on the gold line. “1939” stamps in at the centre, where the question was, above the school’s roof.",
         mo="On the beat at 2.5 s the headline fades in place and the town rises behind the bus in 8 frames; the bus does not move. The stamp’s border presses down with no overshoot; the year appears with it by opacity."),
    dict(n=3, t="6.0 to 8.0 s", d=2, k="v", f=f03,
         vo="With no national standard,",
         on="A 1930s street in archival tones, with telegraph wires and gas lamps. A green school wagon with a planked body, a blue sedan and a red coach with a roof rack, each a different color, roll past on long hoods and black fenders.",
         mo="The palette cross-fades to sepia in 6 frames as the first vehicle enters; the vehicles slide left to right at one steady speed, bodies bobbing on their springs."),
    dict(n=4, t="8.0 to 15.0 s", d=7, k="v", f=f04,
         vo="Dr. Frank Cyr brought transport officials, school leaders and paint experts to one table.",
         on="A 1930s room at a long table. One small eyebrow, “Teachers College, Columbia University”, sits over the scene; there is no second heading. A light name card over Dr. Cyr, cream with a thin rule like the post’s info card: “Dr. Frank Cyr” in navy, “Educator from Nebraska” in grey. Paint cans and a swatch deck on the table hint at who is there.",
         mo="Cut on the beat. The eyebrow and name card fade in (6 frames, 12 px rise at most); his arm opens toward the table as “to one table” lands.",
         note="Dr. Cyr is a generic figure with a name card, not a likeness (production notes). The name is on his card, so the caption does not highlight it a second time."),
    dict(n=5, t="15.0 to 18.0 s", d=3, k="v", f=f05,
         vo="They went through 50 paint samples",
         on="Straight down on the table, so every strip faces the camera. Fifty muted paint strips fan out from one brass rivet; one warm orange-yellow strip is pulled out of the deck and lies on top, the only strong color on the table. Two paint cans and an open notebook with a pencil sit at the edges of the frame.",
         mo="The fan opens from the rivet in 12 frames (a shape, so it may spring); the yellow strip is part of the deck from the start.",
         note="The yellow strip is the one chosen in shot 6, so the eye finds it here first. No counter: the caption carries the number."),
    dict(n=6, t="18.0 to 23.0 s", d=5, k="v", f=f06,
         vo="and kept the one that stood out in any light.",
         on="Cut to eye level. The yellow strip becomes a sample card standing in a wooden holder on the table: a warm orange-yellow field in a white card, a green check badge, the label “Warm Orange-Yellow” / “Chosen in 1939”. It is the only strong color in the room.",
         mo="The card rises 16 px into its holder and its color saturates in 6 frames; at 1 s the badge pops in (a shape, so it may spring) and the label fades in.",
         note="One focal point: the card, then the caption. The big “1” counter is gone, so the eye has one place to land. The same card and holder carry shots 8 to 10."),
    dict(n=7, t="23.0 to 30.5 s", d=7.5, k="s", f=f07, ft=True,
         vo="Yellow is one of the easiest colors to spot, especially early morning and late afternoon.",
         on="Stock: a real yellow school bus coming out of morning fog, headlights on. No text over the clip: the caption is the only line.",
         mo="The clip plays at its own speed.",
         note="Drawn stand-in with the front view from your bus sheet. The caption is plain navy, so the lower part of the clip needs bright fog or road behind it. The final is a licensed clip with no readable lettering and no children."),
    dict(n=8, t="30.5 to 36.0 s", d=5.5, k="v", f=f08,
         vo="The catch? The original “school bus chrome” was lead-based paint.",
         on="Back to the card in its holder, now a deeper chrome yellow, labelled “National School Bus Chrome”. A red tag on a string with a hazard sign and no words: the caption says lead-based paint.",
         mo="The label cross-fades. The tag lands on “lead-based paint”: it drops 16 px into place at its angle in 4 frames, with no overshoot and no sound."),
    dict(n=9, t="36.0 to 39.0 s", d=3, k="v", f=f09,
         vo="After the 1978 lead paint ban,",
         on="“1978” stamps onto the card’s chrome field. The red tag is gone.",
         mo="Same stamp move as 1939, on the beat of “1978”; the tag fades out as it lands. The wipe in shot 10 clears the stamp."),
    dict(n=10, t="39.0 to 43.0 s", d=4, k="v", f=f10,
         vo="it became glossy yellow, color 13432.",
         on="A diagonal wipe turns the card glossy yellow and the room into today: cream walls, a light table, a route board, your bus passing outside the window, faded back behind the glass. New label: “National School Bus Glossy Yellow”; the number is the caption’s, so the card does not repeat it.",
         mo="One hard-edged wipe, 10 frames, crosses card and background together; the gloss bands ride in with it. The label cross-fades."),
    dict(n=11, t="43.0 to 45.0 s", d=2, k="s", f=f11, ft=True,
         vo="Today, millions of kids",
         on="Stock: a yellow school bus pulling up to a stop on a bright morning. No text over the clip: the caption is the only line.",
         mo="The bus pulls in and stops on the beat.",
         note="Drawn stand-in with the side view from your bus sheet, stop arm side to camera, at a stop on the far curb. No recognizable children; no district lettering."),
    dict(n=12, t="45.0 to 48.0 s", d=3, k="s", f=f12, ft=True,
         vo="still ride to school in that yellow.",
         on="Stock: a row of yellow buses outside a school. The caption is the only line.",
         mo="A slow push along the row, if the clip has one.",
         note="Drawn stand-in: three front views from your bus sheet lined up outside the school. No readable school name."),
    dict(n=13, t="48.0 to 52.0 s", d=4, k="v", f=f13,
         vo="The color is set. Your routes are up to you.",
         on="A bookend of shot 1: the same ground and corner circle, the navy logo centred at the top, and three centred lines at one size: “The Color Is Set.” / “Your Routes Are” in navy / “Up to You.” in navy on a BP yellow pill. Your bus, in side view, rolls along the gold line, which turns into a dashed route ahead of it to a stop pin. “Follow for more school bus stories.” sits centred under the road, with busplanner.com in a navy pill below it.",
         mo="The lines fade in; the bus rolls in from the right along the line and stops short of the pin, the dashes still ahead of it; hold to the end.",
         note="The line is the voiceover, so the end card carries no caption under it. No demo ask."),
]


CAPTIONS = [
    ("0.0", "2.5", "It’s not random.", ""),
    ("2.5", "6.0", "It was decided at one conference in 1939.", "conference"),
    ("6.0", "8.0", "With no national standard,", "national standard"),
    ("8.0", "10.0", "Dr. Frank Cyr brought", ""),
    ("10.0", "12.0", "transport officials, school leaders", ""),
    ("12.0", "15.0", "and paint experts to one table.", "paint experts"),
    ("15.0", "18.0", "They went through 50 paint samples", "50 paint samples"),
    ("18.0", "20.0", "and kept the one", ""),
    ("20.0", "23.0", "that stood out in any light.", "in any light"),
    ("23.0", "26.0", "Yellow is one of the easiest colors", "easiest colors"),
    ("26.0", "28.5", "to spot, especially early morning", "early morning"),
    ("28.5", "30.5", "and late afternoon.", "late afternoon"),
    ("30.5", "32.0", "The catch?", ""),
    ("32.0", "34.0", "The original “school\u00a0bus\u00a0chrome”", ""),
    ("34.0", "36.0", "was lead-based paint.", "lead-based paint"),
    ("36.0", "39.0", "After the 1978 lead paint ban,", "lead paint ban"),
    ("39.0", "41.0", "it became glossy yellow,", ""),
    ("41.0", "43.0", "color 13432.", "color 13432"),
    ("43.0", "45.0", "Today, millions of kids", "millions of kids"),
    ("45.0", "48.0", "still ride to school in that yellow.", "yellow"),
]

VO = [
    ("0 to 6 s", "It’s not random. It was decided at one conference in 1939."),
    ("6 to 15 s", "With no national standard, Dr. Frank Cyr brought transport officials, school leaders and paint experts to one table."),
    ("15 to 23 s", "They went through 50 paint samples and kept the one that stood out in any light."),
    ("23 to 30.5 s", "Yellow is one of the easiest colors to spot, especially early morning and late afternoon."),
    ("30.5 to 36 s", "The catch? The original “school bus chrome” was lead-based paint."),
    ("36 to 43 s", "After the 1978 lead paint ban, it became glossy yellow, color 13432."),
    ("43 to 48 s", "Today, millions of kids still ride to school in that yellow."),
    ("48 to 52 s", "The color is set. Your routes are up to you."),
]

SPOKEN = {"1939": "nineteen thirty nine", "50": "fifty", "1978": "nineteen seventy eight", "13432": "thirteen four thirty two"}


def spoken_words():
    n = 0
    for _, line in VO:
        for w in line.replace("“", " ").replace("”", " ").replace("-", " ").split():
            w = w.strip(".,?")
            n += len(SPOKEN[w].split()) if w in SPOKEN else 1
    return n


FACTS = [
    ("“Decided at one conference in 1939”", "“In 1939, Dr. Frank Cyr … brought together transportation officials, school administrators, and paint specialists” at “the historic conference at the Teachers College of Columbia University.”", "y", "Matches"),
    ("Dr. Frank Cyr, educator from Nebraska", "“Dr. Frank Cyr, an educator from Nebraska”", "y", "Matches"),
    ("1939 conference, Teachers College, Columbia University", "“the historic conference at the Teachers College of Columbia University”", "y", "Matches"),
    ("“With no national standard”", "“School transportation lacked universal safety standards and consistent colors.”", "y", "Matches"),
    ("Transport officials, school leaders and paint experts", "“transportation officials, school administrators, and paint specialists”", "y", "Matches"),
    ("50 paint samples, the one that stood out in any light", "“participants reviewed 50 paint samples before selecting one that stood out under all lighting conditions”", "y", "Matches"),
    ("Warm orange-yellow", "“a warm orange-yellow hue”", "y", "Matches"),
    ("Stands out in rain, fog, snow and low light", "“School buses stand out clearly in rain, fog, snow, or low light.”", "y", "Matches"),
    ("“One of the easiest colors to spot, especially early morning and late afternoon”", "“one of the easiest colors for the human eye to notice, especially in early morning and late afternoon”", "y", "Matches"),
    ("School bus chrome was lead-based paint", "“Originally, the color was called national school bus chrome; it contained lead-based paint with hexavalent chromium.”", "y", "Matches"),
    ("1978 ban, glossy yellow, color 13432", "“After the 1978 lead paint ban, it became the national school bus glossy yellow, also known as color 13432 in the federal standard 595a.”", "y", "Matches"),
    ("Millions of kids still ride", "“shaping how millions of children travel each day”", "y", "Matches"),
    ("Left out on purpose", "The post’s claims that federal standards require yellow paint, and that yellow is “the most visible color”.", "y", "Left out, as the script notes ask"),
]

SOURCE = [
    ("Voiceover", "The eight lines below, once the wording is settled. About {sec} s at a natural pace.", "A person records it, or makes it in ElevenLabs"),
    ("Stock A, shot 7", "A real North American yellow school bus coming out of morning fog toward camera, headlights on. At least 8 s, with room to crop to 9:16. No readable district or operator lettering, no children. A calm, bright lower third for the navy caption.", "Envato through its connector, or Freepik; a person downloads and registers it"),
    ("Stock B, shot 11", "A yellow school bus pulling up to a stop on a bright morning. At least 3 s. No recognizable children, no lettering. A calm, bright lower third for the caption.", "Same"),
    ("Stock C, shot 12", "A row of yellow buses outside a school. At least 3 s. No readable school or district name. A calm, bright lower third for the caption.", "Same"),
    ("Music", "A light, curious bed, human-made stock, sitting about 18 dB under the voice. No sound effects.", "A person auditions and picks"),
    ("Bus", "Your bus sheet (assets/bus-views.jpg): its side and front views are traced as vectors for every bus in the video. The sheet is 864 × 1152 px, so the original vector files would let the build place your exact artwork at full size.", "In hand; vector files wanted"),
    ("Logos", "In hand from busplanner.com: navy, white, and a one-color navy made from the navy file for the yellow frame.", "Done"),
]

CHANGES = [
    ("One line of text per frame", "As in video 1, each frame has one picture and one caption. The script’s on-screen titles (“Stands Out in Rain, Fog, Snow and Low Light”, “Still Yellow Today”) are left out, because they competed with the caption at the same weight. Headings that stay (the cover, the swatch labels, the end card) are in Title Case, house rule V108."),
    ("Your bus, the same drawing in every frame", "The side view from your bus sheet carries shots 1, 2, 10, 11 and 13, and its front view shots 7 and 12. Both are traced as vectors from the sheet, so they stay sharp at any size. The photo-style 3/4 bus from round 2 is no longer used."),
    ("The post’s ground opens and closes the video", "Shot 1 takes the post’s white-to-cream ground, soft corner circle and gold line, with the question centred over your bus. Shot 13 closes on the same ground, the gold line turning into a route to a stop, and ends on busplanner.com."),
    ("Highlights: navy type on a BP yellow box", "Caption key words and the headline pills (“Yellow?” and “Up to You.”) are navy on BP yellow #FCBA30, as in your post."),
    ("Looser line spacing", "Captions are set at line height 1.3, against the house default of 1.15; headings at 1.18 to 1.2; labels at 1.3."),
    ("No caption on the end card", "Its line is the voiceover word for word; showing both says it twice."),
]

DECISIONS = [
    ("Settled: music only", "Your last request was a music-only cut, so the voice timing question is closed. Captions carry the story, the cut runs 52 s, paced for reading (about 2 words a second, under the 58 s limit), and every cut lands on the beat of a 120 BPM track. The voiceover below is kept for a voiced version later; at a natural pace its {w} words need about {sec} s."),
    ("Settled: the post’s wording", "The two lines that drifted now say what the post says: “one conference in 1939” and “especially early morning and late afternoon”."),
    ("Settled: color", "Color on screen and in the captions, as in the post and the federal standard’s name (color 13432), for a US audience."),
    ("Series look", "Video 1 is navy; this one is light, from your references. I recommend the history explainers become their own series in this light look. If you want one look for every BusPlanner Short, say so and video 3 moves to navy."),
    ("Music", "The bed in the draft is a placeholder made here. Keep it, or pick a licensed hype track that a person auditions and downloads."),
    ("Stock clips, shots 7, 11 and 12", "These frames are drawn stand-ins for three short stock clips (the brief is under What to source). Keep the drawings and the video is all vector; or a person downloads the three clips."),
]


QA = [
    ("All", "Text sat above and below every picture at the same weight and color, so the eye bounced between three things.", "The rule from video 1: one picture, then one caption. Titles over shots 7 to 12 are gone, shot 4 keeps one small eyebrow, and the caption is the only bold line in every middle frame."),
    ("5", "Seen from the side, the strips were edge-on and none of them was yellow.", "Shot from straight above, so every strip faces the camera. The warm orange-yellow strip is pulled out of the deck and lies on top: the one strong color, and the card in shot 6."),
    ("5, 6", "The big 50 and 1 counters were a third focal point next to the picture and the caption.", "Both are gone. The caption carries the number, and the yellow strip and the card carry the choice."),
    ("8", "The red tag repeated “Lead-Based Paint” while the caption said it.", "The tag keeps its red shape and a hazard sign, with no words."),
    ("2, 4, 8, 9, 10", "Captions highlighted words the picture already showed: the 1939 and 1978 stamps, the name on Dr. Cyr’s card, the chrome and glossy yellow labels.", "The highlight moves to the new information (“conference”, “lead paint ban”), or the page has none. Shot 10’s card drops its number, which the caption says."),
    ("4", "The solid navy name card was the heaviest shape in the frame and pulled the eye from the room.", "It is now a light card in the style of the post’s info card: cream, a thin warm rule, “Dr. Frank Cyr” in navy and “Educator from Nebraska” in grey, a little smaller, with no shadow. It still points to him."),
    ("13", "The three-line end line did not match your reference.", "It now follows it: “We Didn’t Pick the” / “Color. We Plan” / “Where It Goes.”, all at 86 px, the size at which the first line fits the margins, with looser spacing between the lines (1.4) and a wider pill. The bus is a little smaller and lower, so the lines keep their room."),
    ("1, 13", "The pill was tight at the sides next to your reference.", "Both pills, “Yellow?” and “Where It Goes.”, now have wider side padding and a slightly rounder corner."),
    ("All", "Every frame was rechecked after the changes.", "All text sits inside x 108 to 972 and y 192 to 1440, every caption page is two lines or fewer, and no picture comes within 64 px of a caption."),
]


CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#FFFDF8,#0B1A2B);--ink:light-dark(#0D1B2A,#E8EDF3);--mute:light-dark(#536273,#A3B3C5);--line:light-dark(#E8E1D3,#213650);--card:light-dark(#FFFFFF,#0F2238);--soft:light-dark(#FBF5EA,#122A44);--navy:#00274C;--gold:#FCBA30;--vec:light-dark(#00274C,#4F86C6);--stk:#9CC5EC;--warn:light-dark(#B4432A,#FF9A7D);--ok:light-dark(#2F7D4E,#7FD3A0)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Montserrat,"Helvetica Neue",Arial,sans-serif;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,60px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
h1{font-size:clamp(34px,5vw,52px);line-height:1.15;margin:0 0 12px;font-weight:800;letter-spacing:-.02em}
h2{font-size:clamp(24px,3vw,32px);line-height:1.2;margin:0 0 8px;font-weight:800;letter-spacing:-.01em}
h3{font-size:17px;margin:0 0 6px;font-weight:700}
p{margin:0 0 12px;max-width:70ch}
.lede{color:var(--mute);margin-bottom:20px}
header.band{background:#00274C;color:#FFFFFF}
header .hlogo{width:190px;aspect-ratio:1000/182;background:var(--lgW) left/contain no-repeat;margin-bottom:22px}
.hero .f{box-shadow:0 0 0 3px #FCBA30}
header .meta{font-weight:600;margin-bottom:18px}
header p{color:#D5DFEA}
.status{display:inline-block;background:transparent;color:#FCBA30;border:2px solid #FCBA30;font-weight:700;font-size:14px;border-radius:6px;padding:4px 10px;margin-bottom:16px}
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,300px);gap:clamp(20px,4vw,56px);align-items:start}
@media(max-width:760px){.top{grid-template-columns:minmax(0,1fr)}.top .hero{max-width:300px}}
.hero figcaption{font-size:14px;font-weight:600;margin-top:8px}
.dec{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.dec li{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:10px;padding:12px 14px;font-size:15px;color:#D5DFEA}
.dec b{display:block;color:#FFFFFF;font-size:16px}
.round{background:rgba(252,186,48,.12);border:1px solid rgba(252,186,48,.5);border-radius:10px;padding:12px 14px;margin:0 0 18px;font-size:15px;color:#F3F6FA;max-width:70ch}
.round b{color:#FCBA30}
nav.scroll{display:flex;gap:6px;white-space:nowrap;overflow-x:auto;border-bottom:1px solid var(--line);padding:10px max(5vw,16px);background:var(--bg)}
nav.scroll a{flex:none;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px;padding:10px 12px;border-radius:8px}
nav.scroll a:hover,nav.scroll a:focus-visible{background:var(--soft);outline:2px solid var(--gold)}
@media(min-width:900px){nav.scroll{position:sticky;top:0;z-index:5}}
.alt{background:var(--soft)}
.tl{display:flex;height:46px;border-radius:8px;overflow:hidden;margin:16px 0 6px}
.tl i{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:12px;font-weight:700;color:#0D1B2A;border-right:2px solid var(--bg)}
.tl i.v{color:#FFFFFF}
.tl i.v{background:var(--vec)}.tl i.s{background:var(--stk)}
.ticks{display:flex;justify-content:space-between;font-size:13px;color:var(--mute)}
.split{display:flex;gap:18px;flex-wrap:wrap;font-size:14px;margin-top:10px}
.split span::before{content:"";display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px;background:var(--c)}
.rules{padding-left:20px;color:var(--mute);display:grid;gap:6px;max-width:82ch;font-size:15px;margin:4px 0 0}
.rules b{color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr));gap:22px;margin-top:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;display:grid;gap:12px;align-content:start}
.hd{display:flex;gap:8px;align-items:center;font-size:13px;font-weight:700;flex-wrap:wrap}
.chip{font-size:12px;font-weight:700;border-radius:5px;padding:2px 7px;color:#0D1B2A;background:var(--c)}
.chip.v{color:#FFFFFF}
.card dl{margin:0;display:grid;gap:8px;font-size:14px;line-height:1.45}
.card dt{font-size:12px;font-weight:700;color:var(--mute)}
.card dd{margin:0}
.card dd.vo{font-style:italic}
.flag{font-size:13px;border-left:3px solid var(--navy);padding:6px 10px;background:var(--soft);border-radius:0 6px 6px 0}
/* frames: 1080 x 1920 geometry; 1 px = 1/10.8 cqw */
.f{position:relative;aspect-ratio:9/16;container-type:inline-size;overflow:hidden;border-radius:8px;background:#FFFDF8;font-family:Montserrat,Arial,sans-serif;color:#00274C}
.f>*{position:absolute}
.f .sc{inset:0;width:100%;height:100%}
.f .lg{left:10%;top:10.4167%;width:33.333cqw;aspect-ratio:1024/186;background:var(--lgN) left top/contain no-repeat}
.f .lg.m{background-image:var(--lgM)}
.f .lg.w{background-image:var(--lgW);aspect-ratio:1000/182}
.f .lg.ct{left:27.5%;top:10.2%;width:45cqw}
.f .lg.c{left:24.07%;top:27.08%;width:51.85cqw}
.f .eb{left:10%;right:10%;text-align:center;font:700 2.593cqw/1.3 Montserrat,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#2C5A8C}
.f .tt{left:10%;right:10%;text-align:center;font:800 var(--fs)/1.2 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance}
.f .tt.hook{line-height:1.04;letter-spacing:-.02em}.f .tt.hook span{display:block}
.f .tt.w{color:#FFFFFF}.f .tt.w .g{color:#FCBA30}
.f .tt.num{line-height:1;letter-spacing:-.03em}
.f .ph{left:10%;right:10%;text-align:center;font:800 var(--fs)/1.18 Montserrat,Arial,sans-serif;letter-spacing:-.02em;color:#00274C}
.f .ph .pl{display:inline-block;background:#FCBA30;color:#00274C;border-radius:.18em;padding:.04em .26em .08em;margin-top:.1em;line-height:1.1}
.f .ph.end{line-height:1.4}.f .ph.end .pl{margin-top:.12em}
.f .cap{left:10%;right:10%;bottom:25.625%;text-align:center;font:800 6.667cqw/1.3 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance}
.f .cap b{font-weight:800;background:#FCBA30;color:#00274C;padding:0 .12em;border-radius:.12em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.f.ft .cap,.f.ft .tt{color:#00274C}
.f.ft .cap b{color:#00274C}
.f .nc{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;color:#00274C}
.f .nc .n1{font:800 3.704cqw/1.25 Montserrat,Arial,sans-serif}
.f .nc .n2{font:500 2.593cqw/1.4 Montserrat,Arial,sans-serif;color:#5B6B7D}
.f .cl{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#00274C}
.f .cl .cm{font:800 3.333cqw/1.3 Montserrat,Arial,sans-serif;letter-spacing:.03em;text-transform:uppercase;text-wrap:balance}
.f .cl .cs{font:500 2.963cqw/1.4 Montserrat,Arial,sans-serif;color:#4A5C72;margin-top:1cqw}
.f .ec{left:10%;right:10%;text-align:center;font:800 6.667cqw/1.25 Montserrat,Arial,sans-serif;color:#fff;text-wrap:balance}
.f .ec span{display:block}.f .ec span+span{margin-top:2.2cqw;color:#FCBA30}
.f .ef{left:10%;right:10%;text-align:center;font:500 3.333cqw/1.4 Montserrat,Arial,sans-serif;color:#C9D6E5}
.f .ef.n{color:#00274C;font-weight:600}
.f .ef.p{color:#00274C;font-weight:600;font-size:3.704cqw}
.f .url{left:0;right:0;margin:0 auto;width:max-content;background:#00274C;color:#FFFFFF;font:700 3.704cqw/1.2 Montserrat,Arial,sans-serif;letter-spacing:.01em;border-radius:99px;padding:1.6cqw 4.4cqw}
.f .si{left:3%;bottom:2.2%;font:700 2.6cqw/1 Montserrat,Arial,sans-serif;background:rgba(13,27,42,.82);color:#fff;border-radius:99px;padding:1.4cqw 2.6cqw}
.look{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(20px,4vw,48px);margin-top:18px;align-items:start}
@media(max-width:820px){.look{grid-template-columns:minmax(0,1fr)}}
.refs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,96px),1fr));gap:8px;margin:10px 0 18px}
.refs img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:6px;border:1px solid var(--line);display:block}
.pal{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,128px),1fr));gap:8px;margin:8px 0 16px}
.pal div{border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:13px}
.pal i{display:block;height:44px;background:var(--c)}
.pal span{display:block;padding:5px 8px;line-height:1.3}
.pal small{color:var(--mute)}
.gridf{max-width:330px}
.gridf svg{width:100%;height:auto;display:block;border-radius:8px;border:1px solid var(--line)}
.scrollx{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.45}
th{text-align:left;font-size:12px;color:var(--mute);font-weight:700;padding:8px 10px;border-bottom:1px solid var(--line)}
td{padding:10px;border-bottom:1px solid var(--line);vertical-align:top}
td.st{white-space:nowrap;font-weight:700}
td.st.y{color:var(--ok)}td.st.c{color:var(--warn)}
mark{background:#FCBA30;color:#00274C;border-radius:3px;padding:0 3px}
.chg{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));margin-top:14px}
.chg div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font-size:14px}
.chg b{display:block;font-size:15px;margin-bottom:2px}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(20px,4vw,48px)}
@media(max-width:820px){.two{grid-template-columns:minmax(0,1fr)}}
.copy{font:700 14px Montserrat,Arial,sans-serif;background:var(--navy);color:#fff;border:0;border-radius:8px;padding:10px 16px;min-height:44px;cursor:pointer}
.copy:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0 12px}
.box p{margin:0 0 8px}.box p:last-child{margin:0}
.vo td:first-child{white-space:nowrap;color:var(--mute);font-weight:600}
#script td:first-child{white-space:nowrap}
.notes{padding-left:20px;display:grid;gap:8px;max-width:82ch}
footer{color:var(--mute);font-size:13px}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute);font-weight:700}.stack td:empty{display:none}}
"""

DEFS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<linearGradient id="gPost" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".45" stop-color="#FFFBF1"/><stop offset="1" stop-color="#FFF4DE"/></linearGradient>
<linearGradient id="gSky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#FFFBF3"/><stop offset="1" stop-color="#FCEACB"/></linearGradient>
<linearGradient id="gSkyA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6F1E7"/><stop offset=".55" stop-color="#EFE6D5"/><stop offset="1" stop-color="#E4D5BB"/></linearGradient>
<linearGradient id="gFog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3D9DE"/><stop offset=".5" stop-color="#E9EBEA"/><stop offset="1" stop-color="#E2E0DA"/></linearGradient>
<linearGradient id="gMorn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFDAF2"/><stop offset=".55" stop-color="#E6F0F8"/><stop offset="1" stop-color="#FFF5E2"/></linearGradient>
<linearGradient id="gWood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9A67E"/><stop offset="1" stop-color="#B38D67"/></linearGradient>
<linearGradient id="gWoodNow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3E3C8"/><stop offset="1" stop-color="#E6CFAA"/></linearGradient>
<linearGradient id="gSheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".26"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity=".06"/></linearGradient>
<linearGradient id="gNavyCard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B3768"/><stop offset="1" stop-color="#00274C"/></linearGradient>
<radialGradient id="gNavy" cx=".5" cy=".4" r=".75"><stop offset="0" stop-color="#0D3A6B"/><stop offset=".55" stop-color="#00274C"/><stop offset="1" stop-color="#001A36"/></radialGradient>
<linearGradient id="gBeam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF8D8" stop-opacity=".6"/><stop offset="1" stop-color="#FFF8D8" stop-opacity="0"/></linearGradient>
</defs></svg>"""


def grid_diagram():
    """The 9:16 frame with its zones, drawn to scale."""
    z = [
        '<svg viewBox="0 0 1080 1920" role="img" aria-label="The frame grid: logo, text zone, scene zone, caption band and the Shorts overlays">',
        '<rect width="1080" height="1920" fill="url(#gSky)"/>',
        f'<rect y="1150" width="1080" height="770" fill="{FLOOR}"/>',
        '<rect x="972" y="880" width="108" height="820" fill="#00274C" fill-opacity=".14"/>',
        '<rect y="1440" width="1080" height="480" fill="#00274C" fill-opacity=".10"/>',
        '<rect x="108" y="200" width="360" height="65" rx="6" fill="#00274C" fill-opacity=".85"/>',
        '<rect x="108" y="410" width="864" height="230" rx="8" fill="#2C5A8C" fill-opacity=".18" stroke="#2C5A8C" stroke-width="4" stroke-dasharray="14 10"/>',
        '<rect x="108" y="664" width="864" height="536" rx="8" fill="#F4B544" fill-opacity=".22" stroke="#C98A12" stroke-width="4" stroke-dasharray="14 10"/>',
        '<rect x="108" y="1265" width="864" height="163" rx="8" fill="#00274C" fill-opacity=".16" stroke="#00274C" stroke-width="4"/>',
        '<path d="M108 0V1920M972 0V1920" stroke="#C0392B" stroke-width="3" stroke-dasharray="10 12"/>',
    ]
    labels = [(232, "Logo", "#00274C", 500), (525, "Eyebrow, title, counter", "#14304F", 540), (932, "Scene · y 664 to 1200", "#7A520A", 540),
              (1360, "Captions end at y 1428", "#00274C", 540), (1680, "Shorts title and buttons", "#3D4E63", 540)]
    for y, t, c, x in labels:
        anchor = "start" if x == 500 else "middle"
        z.append(f'<text x="{x}" y="{y}" font-family="Montserrat, Arial, sans-serif" font-weight="700" font-size="46" fill="{c}" text-anchor="{anchor}" dominant-baseline="middle">{t}</text>')
    z.append('</svg>')
    return "".join(z)


def frame_div(fr, extra_cls=""):
    cls = "f" + (" ft" if fr.get("ft") else "") + extra_cls
    return f'<div class="{cls}" role="img" aria-label="Frame {fr["n"]}, {fr["t"]}">{fr["f"]()}</div>'


def build():
    lg = dict(N=b64("assets/logo-navy.png"), M=b64("assets/logo-navy-mono.png"), W=b64("assets/logo-white.png"))
    total = sum(fr["d"] for fr in FRAMES)
    vec = sum(fr["d"] for fr in FRAMES if fr["k"] == "v")
    words = spoken_words()
    secs = round(words / 165 * 60)
    e = html.escape

    dec_html = "".join(f'<li><b>{e(h)}</b>{e(t.format(w=words, sec=secs, need=round(words / 32 * 60 / 5) * 5, cut=round((words - 165 * 32 / 60) / 5) * 5))}</li>' for h, t in DECISIONS)
    tl = "".join(f'<i class="{"v" if fr["k"] == "v" else "s"}" style="width:{fr["d"] / total * 100:.3f}%" title="Shot {fr["n"]}, {fr["t"]}">{fr["n"]}</i>' for fr in FRAMES)

    cards = []
    for fr in FRAMES:
        kind = ("Vector", "var(--vec)") if fr["k"] == "v" else ("Stock footage", "var(--stk)")
        note = f'<div class="flag">{e(fr["note"])}</div>' if fr.get("note") else ""
        cards.append(
            f'<article class="card"><div class="hd">Shot {fr["n"]}&nbsp; {fr["t"]} <span class="chip{" v" if fr["k"] == "v" else ""}" style="--c:{kind[1]}">{kind[0]}</span></div>'
            f'{frame_div(fr)}<dl><dt>Voiceover</dt><dd class="vo">{e(fr["vo"])}</dd><dt>On screen</dt><dd>{e(fr["on"])}</dd>'
            f'<dt>Motion</dt><dd>{e(fr["mo"])}</dd></dl>{note}</article>')

    refs = "".join(f'<img src="data:image/jpeg;base64,{b64(f"assets/refs/ref{i}.jpg")}" alt="Style reference {i}">' for i in range(1, 8))
    pal_now = [("#FFFFFF", "Sky", "white to cream"), ("#FCEACB", "Sky, far corner", "#FCEACB"), (FLOOR, "Ground", FLOOR),
               (B2, "Far blue", B2), (B4, "Near blue", B4), (NAVY, "Navy", "type, windows, rails"), (BV["y"], "Bus yellow", BV["y"]), (GOLD, "BP yellow", "highlights, the gold line")]
    pal_old = [("#EFE6D5", "1939 wall", "#EFE6D5"), (A_FLOOR, "1939 floor", A_FLOOR), (A3, "1939 shapes", A3), (WOOD_T, "Table", WOOD_T),
               ("#5D6470", "Suits", "slate, taupe, brown"), (RED, "Red tag", "one use only")]

    def pal(items):
        return "".join(f'<div><i style="--c:{c}"></i><span>{e(n)}<br><small>{e(s)}</small></span></div>' for c, n, s in items)

    facts = "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td class="st {s}">{e(t)}</td></tr>' for a, b, s, t in FACTS)
    src = "".join(f'<tr><td><b>{e(a)}</b></td><td>{e(b.format(sec=secs))}</td><td>{e(c)}</td></tr>' for a, b, c in SOURCE)

    def marked(text, m):
        t = e(text)
        return t.replace(e(m), f"<mark>{e(m)}</mark>", 1) if m else t

    caps = "".join(f'<tr><td>{a} to {b} s</td><td>{marked(t, m)}</td></tr>' for a, b, t, m in CAPTIONS)
    vo_rows = "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a, b in VO)
    vo_text = "\n".join(b for _, b in VO)
    chg = "".join(f'<div><b>{e(a)}</b>{e(b)}</div>' for a, b in CHANGES)
    qa = "".join(f'<tr><td class="st">{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td></tr>' for a, b, c in QA)

    hero = frame_div(FRAMES[0])
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>School bus yellow storyboard</title>
<meta name="claude:search" content="A storyboard for a 32-second vertical history explainer on why school buses are yellow. Thirteen 9:16 frames drawn as flat vector illustrations in cream, soft blue, navy and school-bus yellow, with the BusPlanner school bus traced from the owner’s bus sheet, with 1939 scenes in muted archival tones, each with its voiceover, on-screen text and motion, plus a fact check, a sourcing list, caption pages and build notes. Also called a shot list or animatic plan.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>:root{{--lgN:url(data:image/png;base64,{lg['N']});--lgM:url(data:image/png;base64,{lg['M']});--lgW:url(data:image/png;base64,{lg['W']})}}{CSS}</style>
</head>
<body>
{DEFS.replace("</defs>", side_symbol() + front_symbol() + "</defs>")}
<header class="band"><div class="wrap top">
<div>
<div class="hlogo" role="img" aria-label="BusPlanner"></div>
<span class="status">Final storyboard</span>
<h1>Why are school buses yellow?</h1>
<div class="meta">Storyboard for video 3 · History explainer · 9:16 · 52 s, music only, every cut on the beat of a 120 BPM track · YouTube Shorts</div>
<p>Thirteen frames, one per shot, drawn on the real 1080 × 1920 Shorts grid in the flat vector style of your seven references. The story is the script’s, every fact matches the BusPlanner post, and captions carry it with music only. This is the final storyboard. Nothing has been searched, downloaded or spent beyond the BusPlanner logos.</p>
<p class="round"><b>Round 8, from your notes:</b> one picture and one caption in every middle frame, as in video 1. The titles over shots 7 to 12 and the big counters in shots 5 and 6 are gone, shot 5 is shot from straight above with one yellow strip in the deck, and the lead tag in shot 8 is a sign with no words. What changed is under Design QA.</p>
<h3 style="color:#fff">Settled, and still open before publishing</h3>
<ul class="dec">{dec_html}</ul>
</div>
<figure class="hero" style="margin:0">{hero}<figcaption>Frame 0: the question, centred over your bus</figcaption></figure>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#mix">Mix</a><a href="#frames">Frames</a><a href="#qa">Design QA</a><a href="#changes">Changes from the script</a><a href="#look">Look and grid</a><a href="#facts">Fact check</a><a href="#source">What to source</a><a href="#script">Script and captions</a><a href="#build">Build notes</a></nav>

<section class="band" id="mix"><div class="wrap">
<h2>Vector {vec:.0f} s, stock {total - vec:.0f} s: the plan’s 75 / 25 split</h2>
<p class="lede">Thirteen shots in script time. Vector carries the story; the three stock shots carry the real buses. The house audit’s 70% footage rule for Shorts (V103) flags this mix by design, so the build needs the owner’s written accept, as the illustrated Pasco Short did.</p>
<div class="tl" role="img" aria-label="Timeline of thirteen shots, vector in gold, stock in blue">{tl}</div>
<div class="ticks"><span>0 s</span><span>13</span><span>26</span><span>39</span><span>52 s</span></div>
<div class="split"><span style="--c:var(--vec)">Vector {vec:.0f} s ({vec / total * 100:.0f}%)</span><span style="--c:var(--stk)">Stock footage {total - vec:.0f} s ({(total - vec) / total * 100:.0f}%)</span></div>
</div></section>

<section class="band alt" id="frames"><div class="wrap">
<h2>Thirteen frames, one per shot</h2>
<p class="lede">Each frame shows the moment the shot settles, with the caption page on screen then.</p>
<ul class="rules">
<li><b>Color tells the time.</b> Today is cream, soft blue and full yellow; 1939 is sepia and muted, so the chosen yellow is the one strong color in the room. The wipe in shot 10 brings the present back.</li>
<li><b>Placement.</b> Logo top left at y 200 to 265; the picture from about y 600 to 1200; one caption, ending at y 1428. Middle frames carry no second line of bold text: at most one small eyebrow (shot 4). Text stays inside x 108 to 972, clear of the Shorts buttons.</li>
<li><b>Hierarchy.</b> As in video 1: the picture first, the caption second. A caption highlights new information, never a word the picture already shows.</li>
<li><b>Edges.</b> Flat shapes with hard edges, as in the references: no blur, glow or soft shadow. Shadows are flat shapes on the ground.</li>
<li><b>Motion.</b> Text appears by opacity and moves 16 px at most; shapes, wipes and cuts carry the punch.</li>
<li><b>Captions.</b> At most two lines at line height 1.3, navy on the light ground and over footage, the key words in navy on a BP yellow box.</li>
</ul>
<div class="grid">{''.join(cards)}</div>
</div></section>

<section class="band" id="qa"><div class="wrap">
<h2>Design QA, round 8</h2>
<p class="lede">Your round 8 notes and a detail pass over all thirteen frames first, then the earlier rounds.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>Shot</th><th>Found</th><th>Fixed</th></tr></thead><tbody>{qa}</tbody></table></div>
</div></section>

<section class="band alt" id="changes"><div class="wrap">
<h2>What changed from the script, and why</h2>
<p class="lede">The story, timing and words are the script’s. These are the only changes.</p>
<div class="chg">{chg}</div>
</div></section>

<section class="band" id="look"><div class="wrap">
<h2>The look comes from your seven references</h2>
<p class="lede">Your references are 4:5. The frames keep their make-up (a white-to-cream sky, a light cream ground, soft-blue buildings behind, navy and yellow up front) and add height for the text above and the captions below.</p>
<div class="look"><div>
<div class="refs">{refs}</div>
<h3>Today</h3><div class="pal">{pal(pal_now)}</div>
<h3>1939</h3><div class="pal">{pal(pal_old)}</div>
<p><b>Type:</b> Montserrat, the BusPlanner face. Hook and end line 86 to 96 px 800 at line height 1.18, captions 72 px 800 at 1.3, eyebrow 28 px 700 in spaced capitals, labels 36 to 44 px 800 at 1.25 to 1.3, small lines 28 to 40 px 500 to 700. Headings in Title Case.</p>
</div>
<figure class="gridf" style="margin:0">{grid_diagram()}<figcaption style="font-size:13px;color:var(--mute);margin-top:6px">The grid, to scale. Red dashes: the 108 px margins. Shaded: what YouTube covers.</figcaption></figure>
</div>
</div></section>

<section class="band alt" id="facts"><div class="wrap">
<h2>Every fact and line matches the post</h2>
<p class="lede">Source: <a href="https://busplanner.com/resources/blog/why-school-buses-yellow/">“Why Are School Buses Yellow?”</a> on busplanner.com, by Team BusPlanner, January 13, 2026, read December 17, 2026.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>In the video</th><th>What the post says</th><th>Status</th></tr></thead><tbody>{facts}</tbody></table></div>
</div></section>

<section class="band" id="source"><div class="wrap">
<h2>What to source before the build</h2>
<p class="lede">Three stock clips, a voice and a music bed. Claude searches Envato only through its official connector, and a person downloads and registers every item.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>Item</th><th>What it needs</th><th>Who</th></tr></thead><tbody>{src}</tbody></table></div>
</div></section>

<section class="band alt" id="script"><div class="wrap two">
<div>
<h2>Voiceover</h2>
<p class="lede">This cut is music only. The lines are kept for a voiced version later, with the two lines that now match the post.</p>
<button class="copy" id="copyVo" type="button">Copy voiceover</button>
<div class="scrollx"><table class="vo" style="margin-top:12px"><tbody>{vo_rows}</tbody></table></div>
<h3 style="margin-top:22px">Post caption</h3>
<div class="box"><p id="postCap">Why are school buses yellow? One conference in 1939, 50 paint samples, and a paint that once contained lead.</p><p>#SchoolBus #History #Shorts</p></div>
<button class="copy" id="copyCap" type="button">Copy post caption</button>
</div>
<div>
<h2>Caption pages</h2>
<p class="lede">Nineteen pages, each two lines at most, the marked words on the yellow marker. Times move with the recorded voice.</p>
<div class="scrollx"><table><thead><tr><th>Script time</th><th>Page</th></tr></thead><tbody>{caps}</tbody></table></div>
</div>
</div></section>

<section class="band" id="build"><div class="wrap">
<h2>Build notes</h2>
<ul class="notes">
<li>Built in Remotion at 1080 × 1920, 30 fps, one component per vector scene; the three stock clips conformed to 9:16 with <code>prep_clip.py</code>.</li>
<li>No sound effects anywhere: the stamps and the red tag land silently, on a beat of the music.</li>
<li>Captions are set at line height 1.3 for this video, against the house default of 1.15, per your round 4 note. A picture stays above y 1199 over a two-line caption page and above y 1292 over a one-line page, 64 px clear of the caption.</li>
<li>Caption highlights are navy type on a BP yellow box. In Remotion this is the caption emphasis style for this look; the navy look of video 1 keeps its own.</li>
<li>The music sits about 18 dB under the voice; the mix lands at -14 LUFS.</li>
<li>Next step, once you approve this: a low-res animatic (540 × 960) with a scratch voice, like the Pasco draft, so the pacing can be judged in motion.</li>
</ul>
<footer>Storyboard for video 3. Scenes and stock stand-ins are drawn illustrations. The BusPlanner logos are from busplanner.com. Facts are checked against the post linked in the fact check.</footer>
</div></section>
<script>
{{
const vo={json.dumps(vo_text)};
const cap=document.getElementById('postCap').textContent+'\\n\\n#SchoolBus #History #Shorts';
function wire(id,text,label){{const b=document.getElementById(id);if(!b)return;b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(text);b.textContent='Copied';}}catch(e){{b.textContent='Copy blocked: select the text';}}setTimeout(()=>{{b.textContent=label}},1800);}});}}
wire('copyVo',vo,'Copy voiceover');
wire('copyCap',cap,'Copy post caption');
}}
</script>
</body>
</html>
"""
    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    print(f"wrote {out}: {len(doc) / 1024:.0f} KB; spoken words {words}, about {secs} s at 165 wpm; vector {vec:.1f} s of {total:.1f} s")


if __name__ == "__main__":
    build()
