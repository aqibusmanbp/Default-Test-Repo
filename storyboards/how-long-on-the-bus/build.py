"""Builds the storyboard for video 4, "How long is your kid on the bus?".

Run:  python3 build.py   (writes index.html beside this file)

Every frame is drawn on the 1080 x 1920 Shorts grid in the navy look of video 1, with one
stopwatch at the top centre as the thread of the video. The bus drawings and some scenery
helpers come from video 3's build (storyboards/why-school-buses-yellow/build.py), which is
final, so it is imported as it is and never edited from here.
"""
import base64
import html
import importlib.util
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
V3_PATH = os.path.join(HERE, "..", "why-school-buses-yellow", "build.py")
_spec = importlib.util.spec_from_file_location("v3build", V3_PATH)
v3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v3)

fbus, sbus, school, tree, poplar, skyline, bush_row, house = (v3.fbus, v3.sbus, v3.school, v3.tree, v3.poplar,
                                                               v3.skyline, v3.bush_row, v3.house)
cq, pct_y, pct_x = v3.cq, v3.pct_y, v3.pct_x


def b64(path):
    with open(os.path.join(HERE, path), "rb") as fh:
        return base64.b64encode(fh.read()).decode()


# ---------------------------------------------------------------- palette (video 1's navy look)
NAVY = "#00274C"
NAVY_D = "#001A36"
PANEL = "#0A3260"
PANEL_HI = "#123F75"
LINE = "#1E4C86"
STEEL = "#C9D6E5"
GOLD = "#FCBA30"
GOLD_D = "#A36A06"
SHADOW = "#001126"

CAP_BOTTOM = 1428       # every caption and the hook end here
CAP_LH = 72 * 1.15      # one caption line
GAP = 24                # source line to caption block


# ---------------------------------------------------------------- the stopwatch: one design, always top centre
SW = dict(cx=540, cy=500, r=118)


def stopwatch(readout, frac, goal=None):
    """White dial, navy ticks, a gold arc for the minutes gone and a navy readout.
    frac is the share of an hour the arc shows; goal draws a gold notch at that share."""
    cx, cy, r = SW["cx"], SW["cy"], SW["r"]
    tr = 92
    circ = 2 * math.pi * tr
    o = [f'<g data-k="sw">',
         f'<circle cx="{cx}" cy="{cy + 10}" r="{r}" fill="{SHADOW}" fill-opacity=".45"/>',
         # crown and side pusher
         f'<rect x="{cx - 8}" y="{cy - r - 18}" width="16" height="22" fill="#E3EAF2"/>',
         f'<rect x="{cx - 22}" y="{cy - r - 36}" width="44" height="22" rx="6" fill="#FFFFFF"/>',
         f'<g transform="rotate(45 {cx} {cy})"><rect x="{cx - 7}" y="{cy - r - 14}" width="14" height="20" fill="#E3EAF2"/>'
         f'<rect x="{cx - 16}" y="{cy - r - 26}" width="32" height="16" rx="5" fill="#FFFFFF"/></g>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r - 6}" fill="none" stroke="#E3EAF2" stroke-width="4"/>']
    for k in range(60):
        a = k / 60 * 2 * math.pi
        r0 = 100 if k % 5 == 0 else 104
        x0, y0 = cx + r0 * math.sin(a), cy - r0 * math.cos(a)
        x1, y1 = cx + 110 * math.sin(a), cy - 110 * math.cos(a)
        o.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{NAVY}" stroke-width="{4 if k % 5 == 0 else 2}" stroke-linecap="round"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{tr}" fill="none" stroke="#DCE6F1" stroke-width="12"/>')
    # the arc is always drawn (hidden at zero) so the animatic can grow it from 00:00
    cap = "butt" if frac >= 1 else "round"
    o.append(f'<circle data-k="arc" cx="{cx}" cy="{cy}" r="{tr}" fill="none" stroke="{GOLD}" stroke-width="12" stroke-linecap="{cap}" '
             f'stroke-dasharray="{circ * min(frac, 1):.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})"{"" if frac > 0 else " opacity=\"0\""}/>')
    if goal is not None:
        a = goal * 2 * math.pi
        gx, gy = cx + (r + 4) * math.sin(a), cy - (r + 4) * math.cos(a)
        deg = goal * 360
        o.append(f'<g transform="rotate({deg:.1f} {gx:.1f} {gy:.1f})"><polygon points="{gx - 16:.1f},{gy + 14:.1f} {gx + 16:.1f},{gy + 14:.1f} {gx:.1f},{gy - 10:.1f}" '
                 f'fill="{GOLD}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round" transform="rotate(180 {gx:.1f} {gy:.1f})"/></g>')
    o.append(f'<text x="{cx}" y="{cy + 2}" text-anchor="middle" dominant-baseline="central" font-family="Montserrat, Arial, sans-serif" '
             f'font-weight="800" font-size="50" letter-spacing="-1" fill="{NAVY}">{readout}</text>')
    o.append("</g>")
    return "".join(o)


SW_INK = (SW["cy"] - SW["r"] - 36, SW["cy"] + SW["r"] + 10)   # crown top to shadow bottom: y 346 to 628


# ---------------------------------------------------------------- frame helpers
def frame_svg(body):
    return f'<svg class="sc" viewBox="0 0 1080 1920" aria-hidden="true">{body}</svg>'


def logo():
    return '<i class="lg w"></i>'


def scrims():
    """Light scrims over footage: top 0.45 for the logo and stopwatch, bottom 0.62 for the caption (V205)."""
    return ('<rect width="1080" height="700" fill="url(#gTopScrim)"/>'
            '<rect y="1040" width="1080" height="880" fill="url(#gBotScrim)"/>')


def cap(text, lines, sub=None):
    s = f'<span class="cs">{sub}</span>' if sub else ""
    return f'<div class="cap" data-lines="{lines}">{text}{s}</div>'


def cap_top(lines, sub=False):
    return CAP_BOTTOM - lines * CAP_LH - ((16 + 44 * 1.25) if sub else 0)


def source_line(text, lines, sub=False, src_lines=1):
    # round 4, from your note: the source sits at the bottom of the frame, 24 px under the caption,
    # whatever the caption's length (lines and sub are kept so the calls read as before)
    y = CAP_BOTTOM + 32
    return f'<div class="srcl" style="top:{pct_y(y)}">{text}</div>'


def standin():
    return '<div class="si">Stock clip, drawn stand-in</div>'


def navy_field(ring_y=500):
    """Video 1's field: a radial navy ground, faint rings behind the stopwatch and a route grid floor."""
    o = ['<rect width="1080" height="1920" fill="url(#gNavy)"/>']
    for rr, a in [(260, .10), (420, .07), (600, .05), (800, .04)]:
        o.append(f'<circle cx="540" cy="{ring_y}" r="{rr}" fill="none" stroke="#7FB3E6" stroke-opacity="{a}" stroke-width="3"/>')
    # perspective floor below the picture
    hz, vx = 1240, 540
    for k in range(-7, 8):
        o.append(f'<path d="M{vx + k * 40} {hz}L{vx + k * 260} 1920" stroke="#4F86C6" stroke-opacity=".16" stroke-width="2"/>')
    for k, y in enumerate([1270, 1320, 1400, 1520, 1700]):
        o.append(f'<path d="M0 {y}H1080" stroke="#4F86C6" stroke-opacity="{.10 + k * .02:.2f}" stroke-width="2"/>')
    return "".join(o)


def panel(x, y, w, h):
    return (f'<rect x="{x}" y="{y + 12}" width="{w}" height="{h}" rx="24" fill="{SHADOW}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="{PANEL}" stroke="{LINE}" stroke-width="3"/>'
            f'<path d="M{x + 24} {y + 3}H{x + w - 24}" stroke="#7FB3E6" stroke-opacity=".35" stroke-width="3"/>')


# ---------------------------------------------------------------- stock stand-ins
def poles(side, H, n=7, col="#1D3048", vx=540):
    """Telephone poles receding to the vanishing point along one verge, with two wires."""
    o, tops = [], []
    for k in range(n):
        t = (k + 1) / (n + 1)
        t = t ** 1.8
        y = H + (1920 - H) * t * 0.55
        x = vx + side * (40 + 900 * t)
        h = 30 + 520 * t
        w = 3 + 12 * t
        o.append(f'<rect x="{x - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}"/>'
                 f'<rect x="{x - w * 2.6:.1f}" y="{y - h + h * 0.06:.1f}" width="{w * 5.2:.1f}" height="{max(2, w * 0.5):.1f}" fill="{col}"/>')
        tops.append((x, y - h + h * 0.06))
    for dy in (0, 1):
        pts = " ".join(f"{x:.1f},{y + dy * 10 * (k + 1) / n:.1f}" for k, (x, y) in enumerate(tops))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
    return "".join(o)


def tree_line(y, col, xs, r):
    return "".join(f'<circle cx="{x}" cy="{y - rr * 0.6:.0f}" r="{rr}" fill="{col}"/>' for x, rr in zip(xs, r)) + f'<rect y="{y - 8}" width="1080" height="16" fill="{col}"/>'


def dawn_road():
    """Shot 1 (round 3): dawn on a long, empty rural road; the bus comes head on, big, lamps lit."""
    H = 820
    o = ['<rect width="1080" height="1920" fill="url(#gDawn)"/>',
         f'<circle cx="790" cy="{H - 6}" r="96" fill="#FFE2AE"/><circle cx="790" cy="{H - 6}" r="70" fill="#FFF1D2"/>',
         f'<path d="M0 {H - 70}Q140 {H - 130} 300 {H - 84}T640 {H - 96}T1080 {H - 110}V{H}H0Z" fill="#7383A5"/>',
         f'<path d="M0 {H - 34}Q200 {H - 80} 420 {H - 40}T860 {H - 52}T1080 {H - 46}V{H}H0Z" fill="#56698F"/>',
         tree_line(H, "#3A4F74", [40, 90, 150, 210, 300, 360, 690, 760, 820, 900, 960, 1030], [22, 30, 18, 26, 20, 16, 18, 28, 22, 30, 20, 26]),
         f'<rect y="{H}" width="1080" height="{1920 - H}" fill="#2C4560"/>']
    # field furrows converging on the vanishing point
    for k in range(-9, 10):
        if k == 0:
            continue
        x0, x1 = 540 + k * 170, 540 + (k + (1 if k > 0 else -1)) * 170
        o.append(f'<polygon points="540,{H} 540,{H} {x0 * 1.9 - 486:.0f},1920 {(x0 + x1) / 2 * 1.9 - 486:.0f},1920" fill="{"#30506A" if k % 2 else "#284159"}"/>')
    o.append(f'<polygon points="524,{H} 556,{H} 1420,1920 -340,1920" fill="#3B4A5E"/>')
    o.append(f'<polygon points="524,{H} 528,{H} -300,1920 -340,1920" fill="#C9C1B4"/><polygon points="552,{H} 556,{H} 1420,1920 1380,1920" fill="#C9C1B4"/>')
    for k in range(8):
        y0 = H + 20 + k * k * 18
        y1 = y0 + 10 + k * 7
        hw0, hw1 = 1 + k * 0.6, 2 + k * 1.4
        o.append(f'<polygon points="{540 - hw0:.1f},{y0} {540 + hw0:.1f},{y0} {540 + hw1:.1f},{y1} {540 - hw1:.1f},{y1}" fill="#E8C46A"/>')
    o.append(poles(1, H))
    for k in range(10):   # fence posts on the left verge, shrinking to the horizon
        t = ((k + 1) / 11) ** 1.6
        x = 540 - (60 + 620 * t)
        y = H + (1920 - H) * t * 0.5
        h = 14 + 110 * t
        o.append(f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{3 + 9 * t:.0f}" height="{h:.0f}" fill="#1D3048"/>')
    # the bus, big and head on, with flat lamp beams on the road ahead of it
    g, w = 1050, 360   # round 5: raised 60 px so the title lockup has room under the bus
    s = w / v3.FRONT_VB[2]
    top = g - v3.FRONT_VB[3] * s
    lamps = []
    for lx in (190, 740):
        lamps.append((540 - w / 2 + (lx - v3.FRONT_VB[0]) * s, top + (672 - v3.FRONT_VB[1]) * s))
    o.append(f'<g data-k="bus" data-ox="540" data-oy="{g}">')
    for (x, y), d in zip(lamps, (-1, 1)):
        o.append(f'<polygon points="{x - 14:.0f},{y + 10:.0f} {x + 14:.0f},{y + 10:.0f} {x + d * 120 + 90:.0f},1400 {x + d * 120 - 90:.0f},1400" fill="#FFF3C8" fill-opacity=".16"/>')
    o.append(fbus(540, g, w, "#1F3248"))
    for x, y in lamps:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="#FFF6D6" fill-opacity=".85"/>')
    o.append('</g>')
    return "".join(o)


def kid_back(cx, base, h, shirt, pack, hair, skin="#B98E6E"):
    """A child seen from behind: hair, shoulders and a backpack. No face is ever drawn."""
    s = h / 100
    return (f'<g transform="translate({cx} {base}) scale({s:.3f})">'
            f'<rect x="-13" y="-36" width="10" height="36" rx="4" fill="#3C4A5E"/><rect x="3" y="-36" width="10" height="36" rx="4" fill="#3C4A5E"/>'
            f'<path d="M-20 -40V-68Q-20 -80 -8 -80H8Q20 -80 20 -68V-40Z" fill="{shirt}"/>'
            f'<rect x="-16" y="-78" width="32" height="34" rx="8" fill="{pack}"/><rect x="-11" y="-60" width="22" height="10" rx="3" fill="{v3.shade(pack, .85)}"/>'
            f'<rect x="-5" y="-86" width="10" height="8" fill="{skin}"/>'
            f'<circle cx="0" cy="-94" r="13" fill="{hair}"/></g>')


def _mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    c = [round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(c)


def _poly(pts, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"{extra}/>'


def bus_window():
    """Shot 2 (round 4): a real one-point perspective down the bus aisle. Seat rows recede to the
    bright windshield, split-sash windows run down both walls, ceiling ribs converge, sun from the
    right lays hard-edged patches on the aisle. A child sits in the row ahead, seen from behind,
    head turned to the window. Depth comes from projection, overlap and colour fading to the light."""
    f, Xc, HY = 760, 0.1, 860
    P = lambda X, Y, Z: (540 + f * (X - Xc) / Z, HY + f * Y / Z)
    Q = lambda pts, fill, extra="": _poly([P(*p) for p in pts], fill, extra)
    HAZE = "#EDE6D3"
    fade = lambda c, z: _mix(_mix(c, "#2C3440", max(0, (2.4 - z) / 2.4) * .6), HAZE, min(.62, max(0, (z - 1.0) / 13)))
    SL = [0.35, 0.8, 1.4, 2.2, 3.4, 5.0, 10.0]   # depth slices for the big surfaces
    W, FL, WT, WB, CE = 1.15, 1.2, -0.5, 0.1, -0.8      # wall x, floor, window top, sill, ceiling
    Z0, Z1 = 0.35, 10.0
    o = ['<rect width="1080" height="1920" fill="url(#gWinSky)"/>',
         '<rect y="840" width="1080" height="1080" fill="#A9C493"/>',
         '<path d="M0 846Q200 826 380 842T760 836T1080 844V880H0Z" fill="#B8CBB0"/>',
         '<rect y="874" width="1080" height="1046" fill="#94B67E"/>',
         '<circle cx="1000" cy="690" r="60" fill="#FFF3D6"/>']
    o = ['<g data-k="outside" data-ox="540" data-oy="860">'] + o + ['</g>']
    # the front bulkhead with the windshield opening, a driver's seat and the entry stanchion
    fz = Z1
    o.append(Q([(-W, CE, fz), (W, CE, fz), (W, -0.62, fz), (-W, -0.62, fz)], "#CFC6B2")
             + Q([(-W, 0.18, fz), (W, 0.18, fz), (W, FL, fz), (-W, FL, fz)], "#8E8A80")
             + Q([(-W, -0.62, fz), (-1.0, -0.62, fz), (-1.0, 0.18, fz), (-W, 0.18, fz)], "#CFC6B2")
             + Q([(1.0, -0.62, fz), (W, -0.62, fz), (W, 0.18, fz), (1.0, 0.18, fz)], "#CFC6B2")
             + Q([(-0.06, -0.62, fz), (0.06, -0.62, fz), (0.06, 0.18, fz), (-0.06, 0.18, fz)], "#57606B")
             + Q([(-0.95, -0.05, 9.4), (-0.35, -0.05, 9.4), (-0.35, FL, 9.4), (-0.95, FL, 9.4)], "#5C6A63")
             + Q([(0.55, -0.6, 9.0), (0.6, -0.6, 9.0), (0.6, FL, 9.0), (0.55, FL, 9.0)], "#B8B2A2"))
    # floor, with the ribbed rubber aisle strip
    o.append(Q([(-W, FL, Z0), (W, FL, Z0), (W, FL, Z1), (-W, FL, Z1)], fade("#4A4F57", 3)))
    o.append(Q([(-0.3, FL, Z0), (0.3, FL, Z0), (0.3, FL, Z1), (-0.3, FL, Z1)], fade("#3A3F47", 3)))
    # sun through the right windows: hard-edged patches on the aisle floor
    zs = [0.9 + 0.85 * k for k in range(11)]
    for za in zs[1:9]:
        o.append(Q([(0.3, FL, za + 0.35), (-0.3, FL, za + 0.6), (-0.3, FL, za + 1.12), (0.3, FL, za + 0.87)],
                   fade("#8C8576", za)))
    for z in [1.0 + 0.3 * k for k in range(31)]:
        o.append(Q([(-0.3, FL, z), (0.3, FL, z), (0.3, FL, z + 0.03), (-0.3, FL, z + 0.03)], fade("#2E333A", z)))
    # walls: the panel above the windows, the cove into the ceiling, the lower panel under the sills
    for s in (1, -1):
        x = s * W
        for za, zb in zip(SL, SL[1:]):
            zm = (za + zb) / 2
            o.append(Q([(x, -0.62, za), (x, WT, za), (x, WT, zb), (x, -0.62, zb)], fade("#D9D2C1" if s > 0 else "#CFC7B4", zm)))
            o.append(Q([(x, -0.62, za), (s * 0.95, CE, za), (s * 0.95, CE, zb), (x, -0.62, zb)], fade("#E4DDCC" if s > 0 else "#D6CEBB", zm)))
            o.append(Q([(x, WB, za), (x, FL, za), (x, FL, zb), (x, WB, zb)], fade("#9A9688" if s > 0 else "#8E8A7D", zm)))
            o.append(Q([(x, WT, za), (x, WB, za), (x, WB, zb), (x, WT, zb)], "#FFFFFF", ' fill-opacity=".14"'))
        o.append(Q([(x, WB - 0.03, Z0), (x, WB + 0.02, Z0), (x, WB + 0.02, Z1), (x, WB - 0.03, Z1)], "#7D7A70"))
        # split sash: the horizontal bar halfway up every window, and its latches
        o.append(Q([(x, -0.2, Z0), (x, -0.16, Z0), (x, -0.16, Z1), (x, -0.2, Z1)], "#B9B5A9"))
        for z in zs:
            o.append(Q([(x, WT, z), (x, WB, z), (x, WB, z + 0.12), (x, WT, z + 0.12)], fade("#C9C2B0", z)))
            for zl in (z + 0.3, z + 0.62):
                o.append(Q([(x, -0.22, zl), (x, -0.15, zl), (x, -0.15, zl + 0.06), (x, -0.22, zl + 0.06)], fade("#7E8790", zl)))
    # ceiling, its ribs and a roof hatch
    for za, zb in zip(SL, SL[1:]):
        o.append(Q([(-0.95, CE, za), (0.95, CE, za), (0.95, CE, zb), (-0.95, CE, zb)], fade("#EFE9DA", (za + zb) / 2)))
    o.append(Q([(-0.4, CE, 4.6), (0.4, CE, 4.6), (0.4, CE, 5.4), (-0.4, CE, 5.4)], "#DCD4C2")
             + Q([(-0.32, CE, 4.7), (0.32, CE, 4.7), (0.32, CE, 5.3), (-0.32, CE, 5.3)], "#E8E1CF"))
    for z in zs:
        pts = [P(W, -0.62, z), P(0.95, CE, z), P(-0.95, CE, z), P(-W, -0.62, z)]
        o.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" '
                 f'stroke="{fade("#C4BBA6", z)}" stroke-width="{max(2, 26 / z):.1f}"/>')
    # seat rows, far to near; the child sits just beyond the nearest right-hand seat back
    SEAT, SEAT_TOP, SEAT_SIDE = "#2F5C52", "#3E7366", "#264B43"
    TOP, T = 0.2, 0.14

    CB, BB = 0.78, 0.84           # cushion top, bottom of the seat back

    def outline(x0, x1, rad=0.09):
        pts = [(x0, BB)]
        for k in range(6):
            a = math.pi - k * math.pi / 10
            pts.append((x0 + rad + rad * math.cos(a), TOP + rad - rad * math.sin(a)))
        for k in range(6):
            a = math.pi / 2 - k * math.pi / 10
            pts.append((x1 - rad + rad * math.cos(a), TOP + rad - rad * math.sin(a)))
        pts.append((x1, BB))
        return pts

    def seat_under(x0, x1, z, side):
        """What stands beyond a seat back: the cushion and the steel stand (an aisle leg, a wall rail)."""
        g = []
        xa = x0 + 0.07 if side > 0 else x1 - 0.07       # the aisle-side leg
        xs = x0 if side > 0 else x1
        g.append(Q([(xa - 0.022, CB + 0.08, z + 0.34), (xa + 0.022, CB + 0.08, z + 0.34), (xa + 0.022, FL, z + 0.3), (xa - 0.022, FL, z + 0.3)], fade("#8F99A3", z)))
        g.append(Q([(xa - 0.022, FL - 0.02, z + 0.1), (xa + 0.022, FL - 0.02, z + 0.1), (xa + 0.022, FL, z + 0.5), (xa - 0.022, FL, z + 0.5)], fade("#6F7882", z)))
        g.append(Q([(xa - 0.02, CB + 0.08, z + 0.05), (xa + 0.02, CB + 0.08, z + 0.05), (xa + 0.02, CB + 0.11, z + 0.42), (xa - 0.02, CB + 0.11, z + 0.42)], fade("#7E8790", z)))
        # the cushion: its aisle edge and its front lip
        g.append(Q([(xs, CB, z), (xs, CB, z + 0.46), (xs, CB + 0.09, z + 0.46), (xs, CB + 0.09, z)], fade("#2A5249", z)))
        g.append(Q([(x0, CB, z + 0.46), (x1, CB, z + 0.46), (x1, CB + 0.09, z + 0.46), (x0, CB + 0.09, z + 0.46)], fade("#33645A", z)))
        return "".join(g)

    def seat_back(x0, x1, z):
        g = []
        out = outline(x0, x1)
        g.append(_poly([P(x, y, z + T) for x, y in out], fade(SEAT_SIDE, z)))
        for (xa, ya), (xb, yb) in zip(out, out[1:]):
            up = ya <= TOP + 0.05 and yb <= TOP + 0.05
            g.append(Q([(xa, ya, z), (xb, yb, z), (xb, yb, z + T), (xa, ya, z + T)], fade(SEAT_TOP if up else SEAT_SIDE, z)))
        g.append(_poly([P(x, y, z) for x, y in out], fade(SEAT, z)))
        # the steel frame along the bottom edge, piping, and the chrome grab rail on top
        g.append(Q([(x0, BB - 0.03, z), (x1, BB - 0.03, z), (x1, BB, z), (x0, BB, z)], fade("#9AA4AE", z)))
        g.append(Q([(x0 + 0.05, 0.4, z), (x1 - 0.05, 0.4, z), (x1 - 0.05, 0.406, z), (x0 + 0.05, 0.406, z)], fade("#24463F", z)))
        top = [P(x, y - 0.012, z) for x, y in out[2:-2]]
        g.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in top)}" fill="none" stroke="{fade("#D5DCE0", z)}" '
                 f'stroke-width="{max(1.5, f * 0.03 / z):.1f}" stroke-linejoin="round"/>')
        return "".join(g)

    def student(X, Z, hair, top, dy=0.0, tail=False, cap=None):
        """A child seen from behind: hair and a hoodie or jacket. No face is drawn."""
        hx, hy = P(X, dy, Z)
        r = f * 0.105 / Z
        g = (f'<path d="M{hx - r * 2.1:.1f} {hy + r * 3:.1f}Q{hx - r * 2:.1f} {hy + r * 1.05:.1f} {hx - r * 0.2:.1f} {hy + r * 0.95:.1f}'
             f'Q{hx + r * 2:.1f} {hy + r * 1.0:.1f} {hx + r * 2.1:.1f} {hy + r * 3:.1f}Z" fill="{top}"/>'
             f'<path d="M{hx - r * 1.2:.1f} {hy + r * 1.35:.1f}Q{hx - r * 0.1:.1f} {hy + r * 0.55:.1f} {hx + r * 1.15:.1f} {hy + r * 1.3:.1f}'
             f'Q{hx + r * 0.1:.1f} {hy + r * 2.0:.1f} {hx - r * 1.2:.1f} {hy + r * 1.35:.1f}Z" fill="{_mix(top, "#000000", .2)}"/>'
             f'<rect x="{hx - r * 0.38:.1f}" y="{hy + r * 0.5:.1f}" width="{r * 0.76:.1f}" height="{r * 0.6:.1f}" fill="#8A6A52"/>')
        if tail:
            g += f'<ellipse cx="{hx - r * 0.1:.1f}" cy="{hy + r * 1.05:.1f}" rx="{r * 0.32:.1f}" ry="{r * 0.6:.1f}" fill="{hair}"/>'
        g += f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{r * 0.9:.1f}" ry="{r:.1f}" fill="{hair}"/>'
        if cap:
            g += (f'<path d="M{hx - r * 0.92:.1f} {hy - r * 0.05:.1f}Q{hx - r * 0.9:.1f} {hy - r * 1.12:.1f} {hx:.1f} {hy - r * 1.1:.1f}'
                  f'Q{hx + r * 0.9:.1f} {hy - r * 1.12:.1f} {hx + r * 0.92:.1f} {hy - r * 0.05:.1f}Z" fill="{cap}"/>'
                  f'<rect x="{hx - r * 0.95:.1f}" y="{hy - r * 0.2:.1f}" width="{r * 1.9:.1f}" height="{r * 0.22:.1f}" fill="{_mix(cap, "#000000", .25)}"/>')
        else:
            g += (f'<path d="M{hx - r * 0.55:.1f} {hy - r * 0.62:.1f}Q{hx + r * 0.1:.1f} {hy - r * 0.98:.1f} {hx + r * 0.62:.1f} {hy - r * 0.5:.1f}" '
                  f'fill="none" stroke="{_mix(hair, "#FFFFFF", .25)}" stroke-width="{r * 0.12:.1f}" stroke-linecap="round"/>')
        return g

    # who sits where: (row, X, hair, top, dy, ponytail, cap); rows count from the nearest seat back
    KIDS = [(0, 0.72, "#3A2A1E", "#2F5E9E", 0.0, False, None),
            (1, -0.8, "#1C1A1A", "#B8433B", 0.02, False, None),
            (2, 0.52, "#C9A063", "#4E7D5B", 0.05, True, None),
            (3, -0.56, "#5A3A22", "#7A7F87", 0.0, False, "#2F4A7A"),
            (3, 0.86, "#2A2220", "#D99A2B", 0.06, False, None),
            (5, -0.84, "#7A3E22", "#6B4F8F", 0.03, True, None)]

    # the wall rails the seats are bolted to
    for sx in (1, -1):
        o.append(Q([(sx * W, CB, Z0), (sx * W, CB + 0.03, Z0), (sx * W, CB + 0.03, Z1), (sx * W, CB, Z1)], "#7E8790"))
    rows = [1.1 + 0.85 * k for k in range(10)]
    for k in reversed(range(len(rows))):
        z = rows[k]
        o.append(seat_under(-1.1, -0.3, z, -1) + seat_under(0.3, 1.1, z, 1))
        for i, (row, X, hair, top, dy, tail, cap) in enumerate(KIDS):
            if row == k:
                o.append(f'<g data-k="kid{i}">' + student(X, z + 0.4, hair, top, dy, tail, cap) + '</g>')
        o.append(seat_back(-1.1, -0.3, z) + seat_back(0.3, 1.1, z))
    return "".join(o)


def windshield():
    """Shot 3 (round 6, after the owner's reference): the driver's view from a flat-front bus cab. The road, its centre line, poles and tree
    clumps recede to one vanishing point and fade toward the haze. Round 5 adds a farm, fences,
    reflector posts, a bus-stop-ahead sign (pictogram only), a mailbox, a pickup ahead, clouds and tree shadows.
    No readable instruments, no lettering."""
    f, HY, EYE = 900, 860, 2.0
    P = lambda X, Y, Z: (540 + f * X / Z, HY + f * Y / Z)
    Q = lambda pts, fill, extra="": _poly([P(*p) for p in pts], fill, extra)
    HAZE = "#CFE6EC"
    fade = lambda c, z: _mix(c, HAZE, min(.8, (z / 300) ** 0.75))
    o = ['<g data-k="outside" data-ox="540" data-oy="860"><rect width="1080" height="1920" fill="url(#gSky3)"/>']
    for cx, cy, k in [(300, 800, 1.3), (620, 812, 1.0), (930, 790, 1.4), (90, 815, 0.9)]:   # cloud banks on the horizon
        o.append(f'<g fill="#D7EAF5"><circle cx="{cx - 70 * k:.0f}" cy="{cy + 10 * k:.0f}" r="{42 * k:.0f}"/><circle cx="{cx:.0f}" cy="{cy - 14 * k:.0f}" r="{58 * k:.0f}"/>'
                 f'<circle cx="{cx + 74 * k:.0f}" cy="{cy + 4 * k:.0f}" r="{46 * k:.0f}"/><rect x="{cx - 112 * k:.0f}" y="{cy + 10 * k:.0f}" width="{232 * k:.0f}" height="{60 * k:.0f}"/></g>'
                 f'<g fill="#FFFFFF"><circle cx="{cx - 64 * k:.0f}" cy="{cy + 2 * k:.0f}" r="{36 * k:.0f}"/><circle cx="{cx + 4 * k:.0f}" cy="{cy - 22 * k:.0f}" r="{50 * k:.0f}"/>'
                 f'<circle cx="{cx + 70 * k:.0f}" cy="{cy - 4 * k:.0f}" r="{38 * k:.0f}"/></g>')
    for bx, by in [(520, 716), (544, 728), (562, 710)]:
        o.append(f'<path d="M{bx - 8} {by - 4}Q{bx - 4} {by - 6} {bx} {by}Q{bx + 4} {by - 6} {bx + 8} {by - 4}" fill="none" stroke="#3E4C5C" stroke-width="2"/>')
    # rolling hills, striped with crops, then the fields
    o.append(f'<path d="M0 {HY - 40}Q120 {HY - 78} 260 {HY - 46}T520 {HY - 20}V{HY}H0Z" fill="#8CC152"/>'
             f'<path d="M0 {HY - 26}Q140 {HY - 52} 300 {HY - 26}" fill="none" stroke="#A6D16A" stroke-width="8"/>'
             f'<path d="M560 {HY}Q680 {HY - 60} 820 {HY - 64}T1080 {HY - 92}V{HY}Z" fill="#7DB544"/>'
             f'<path d="M640 {HY - 18}Q760 {HY - 52} 900 {HY - 52}T1080 {HY - 74}M700 {HY - 4}Q820 {HY - 32} 960 {HY - 30}T1080 {HY - 50}" fill="none" stroke="#9CCB5A" stroke-width="9"/>')
    for x, y, h in [(70, HY - 62, 46), (96, HY - 58, 38), (720, HY - 50, 44), (746, HY - 54, 52), (772, HY - 56, 40), (980, HY - 80, 58), (1010, HY - 84, 50), (1040, HY - 86, 62)]:
        o.append(f'<ellipse cx="{x}" cy="{y - h * 0.5:.0f}" rx="{h * 0.17:.0f}" ry="{h * 0.55:.0f}" fill="#3E7A36"/>'
                 f'<rect x="{x - 1.5}" y="{y - 4}" width="3" height="8" fill="#5A4632"/>')
    o.append(f'<rect y="{HY}" width="1080" height="{1920 - HY}" fill="url(#gField)"/>')
    # crop rows parallel to the road
    for X in list(range(-40, -6, 3)) + list(range(6, 44, 3)):
        (x0, y0), (x1, y1) = P(X, EYE, 400), P(X, EYE, 3)
        o.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="#79AA43" stroke-opacity=".5" stroke-width="3"/>')
    # gravel shoulders, the road, its edge lines and the dashed yellow centre line
    o.append(Q([(-80, EYE, 58), (80, EYE, 58), (80, EYE, 62), (-80, EYE, 62)], "#9C9B92"))   # a side road crossing at 60 m
    o.append(Q([(-6.0, EYE, 500), (2.9, EYE, 500), (2.9, EYE, 1.5), (-6.0, EYE, 1.5)], "#B9AE97"))
    o.append(Q([(-5.15, EYE, 500), (2.05, EYE, 500), (2.05, EYE, 1.5), (-5.15, EYE, 1.5)], "#6B737C"))
    o.append(Q([(-5.15, EYE, 500), (2.05, EYE, 500), (2.05, EYE, 1.5), (-5.15, EYE, 1.5)], "url(#gRoad)"))
    for xa in (1.9, -5.0):
        o.append(Q([(xa, EYE, 500), (xa + 0.12, EYE, 500), (xa + 0.12, EYE, 1.5), (xa, EYE, 1.5)], "#ECE9E0"))
    z = 4.0
    while z < 400:
        o.append(Q([(-1.62, EYE, z), (-1.5, EYE, z), (-1.5, EYE, z + 3), (-1.62, EYE, z + 3)], fade("#F2C94C", z)))
        z += 12
    # the oncoming car, for scale
    cz, cx = 70, -3.3
    o.append(Q([(cx - 0.9, EYE - 1.45, cz), (cx + 0.9, EYE - 1.45, cz), (cx + 0.9, EYE, cz), (cx - 0.9, EYE, cz)], fade("#8E3B3B", cz))
             + Q([(cx - 0.7, EYE - 1.4, cz), (cx + 0.7, EYE - 1.4, cz), (cx + 0.75, EYE - 0.95, cz), (cx - 0.75, EYE - 0.95, cz)], fade("#2E3A48", cz)))
    # roadside things, far to near, fading into the haze: tree clumps, a farm, poles, fences,
    # reflector posts, a school bus stop ahead sign (pictogram only), a mailbox, a pickup ahead
    trees = [(-11, 260), (-14, 200), (-9.5, 150), (-12, 110), (-10, 78), (-15, 60), (-11, 42), (-13, 28),
             (10, 240), (13, 170), (9.5, 120), (16, 52), (11, 34)]
    poles_z = [400 - 36 * k for k in range(11)] + [16]
    items = ([(z, "t", x) for x, z in trees] + [(z, "p", 4.2) for z in poles_z]
             + [(125, "barn", 24), (150, "house", -32), (48, "truck", 0.25), (19, "sign", 3.3), (12, "mail", 3.7)]
             + [(z, "post", 2.9) for z in (8, 20, 45, 70, 95, 120, 150)]
             + [(z, "fence", x) for x in (-7.5, 6.2) for z in range(10, 200, 9)])
    for z, kind, X in sorted(items, key=lambda t: -t[0]):
        if kind == "t":
            col, dk = fade("#5E9A3E", z), fade("#467A30", z)
            (tx, ty), r = P(X, EYE - 3.2, z), f * 2.6 / z
            bx, by = P(X, EYE, z)
            if z < 60 and X < 0:   # its hard shadow reaching across the road
                o.append(Q([(X + 2, EYE, z - 1.5), (X + 6.5, EYE, z - 3), (X + 6.5, EYE, z - 6.5), (X + 2, EYE, z - 5)], "#3E4650", ' fill-opacity=".3"'))
            o.append(f'<rect x="{bx - r * 0.12:.1f}" y="{ty:.1f}" width="{r * 0.24:.1f}" height="{by - ty:.1f}" fill="{fade("#4A3C2E", z)}"/>'
                     f'<circle cx="{tx - r * 0.55:.1f}" cy="{ty + r * 0.2:.1f}" r="{r * 0.8:.1f}" fill="{dk}"/>'
                     f'<circle cx="{tx + r * 0.6:.1f}" cy="{ty + r * 0.15:.1f}" r="{r * 0.85:.1f}" fill="{dk}"/>'
                     f'<circle cx="{tx:.1f}" cy="{ty - r * 0.35:.1f}" r="{r:.1f}" fill="{col}"/>'
                     f'<circle cx="{tx - r * 0.3:.1f}" cy="{ty - r * 0.6:.1f}" r="{r * 0.45:.1f}" fill="{fade("#82B852", z)}"/>')
        elif kind == "p":
            w = 0.28
            o.append(Q([(X - w / 2, EYE - 10, z), (X + w / 2, EYE - 10, z), (X + w / 2, EYE, z), (X - w / 2, EYE, z)], fade("#5B4E40", z))
                     + Q([(X - 1.2, EYE - 9.4, z), (X + 1.2, EYE - 9.4, z), (X + 1.2, EYE - 9.2, z), (X - 1.2, EYE - 9.2, z)], fade("#5B4E40", z)))
        elif kind == "barn":
            red, roof = fade("#A23B2E", z), fade("#5E6670", z)
            o.append(Q([(X + 9, EYE - 14, z + 4), (X + 12, EYE - 14, z + 4), (X + 12, EYE, z + 4), (X + 9, EYE, z + 4)], fade("#C9CDD1", z))
                     + Q([(X + 9, EYE - 14, z + 4), (X + 10.5, EYE - 15.2, z + 4), (X + 12, EYE - 14, z + 4)], fade("#8A939C", z))
                     + Q([(X - 5, EYE - 5, z), (X + 5, EYE - 5, z), (X + 5, EYE, z), (X - 5, EYE, z)], red)
                     + Q([(X - 5.6, EYE - 5, z), (X, EYE - 8.5, z), (X + 5.6, EYE - 5, z)], roof)
                     + Q([(X - 1.6, EYE - 3.2, z), (X + 1.6, EYE - 3.2, z), (X + 1.6, EYE, z), (X - 1.6, EYE, z)], fade("#E9E4DA", z))
                     + Q([(X - 1.3, EYE - 2.9, z), (X + 1.3, EYE - 2.9, z), (X + 1.3, EYE, z), (X - 1.3, EYE, z)], fade("#7D2C23", z)))
        elif kind == "house":
            o.append(Q([(X - 4, EYE - 4, z), (X + 4, EYE - 4, z), (X + 4, EYE, z), (X - 4, EYE, z)], fade("#EDE9E1", z))
                     + Q([(X - 4.6, EYE - 4, z), (X, EYE - 7, z), (X + 4.6, EYE - 4, z)], fade("#5A6470", z))
                     + Q([(X - 2.6, EYE - 2.8, z), (X - 1.4, EYE - 2.8, z), (X - 1.4, EYE - 1.6, z), (X - 2.6, EYE - 1.6, z)], fade("#5D7690", z))
                     + Q([(X + 1.4, EYE - 2.8, z), (X + 2.6, EYE - 2.8, z), (X + 2.6, EYE - 1.6, z), (X + 1.4, EYE - 1.6, z)], fade("#5D7690", z)))
        elif kind == "truck":   # a pickup ahead in our lane, from behind: no plate, no lettering
            body, dk = fade("#2E4E72", z), fade("#22384F", z)
            o.append(Q([(X - 1.05, EYE - 0.1, z), (X + 1.05, EYE - 0.1, z), (X + 1.05, EYE, z), (X - 1.05, EYE, z)], "#2A2F36", ' fill-opacity=".45"')
                     + Q([(X - 0.95, EYE - 0.55, z), (X - 0.6, EYE - 0.55, z), (X - 0.6, EYE - 0.05, z), (X - 0.95, EYE - 0.05, z)], "#1C1F24")
                     + Q([(X + 0.6, EYE - 0.55, z), (X + 0.95, EYE - 0.55, z), (X + 0.95, EYE - 0.05, z), (X + 0.6, EYE - 0.05, z)], "#1C1F24")
                     + Q([(X - 0.85, EYE - 1.85, z + 2), (X + 0.85, EYE - 1.85, z + 2), (X + 0.85, EYE - 1.1, z + 2), (X - 0.85, EYE - 1.1, z + 2)], dk)
                     + Q([(X - 0.62, EYE - 1.75, z + 2), (X + 0.62, EYE - 1.75, z + 2), (X + 0.62, EYE - 1.3, z + 2), (X - 0.62, EYE - 1.3, z + 2)], fade("#22303D", z))
                     + Q([(X - 1.0, EYE - 1.15, z), (X + 1.0, EYE - 1.15, z), (X + 1.0, EYE - 0.45, z), (X - 1.0, EYE - 0.45, z)], body)
                     + Q([(X - 1.0, EYE - 0.5, z), (X + 1.0, EYE - 0.5, z), (X + 1.0, EYE - 0.3, z), (X - 1.0, EYE - 0.3, z)], fade("#9AA3AD", z))
                     + Q([(X - 0.95, EYE - 1.08, z), (X - 0.78, EYE - 1.08, z), (X - 0.78, EYE - 0.75, z), (X - 0.95, EYE - 0.75, z)], "#D2342B")
                     + Q([(X + 0.78, EYE - 1.08, z), (X + 0.95, EYE - 1.08, z), (X + 0.95, EYE - 0.75, z), (X + 0.78, EYE - 0.75, z)], "#D2342B"))
        elif kind == "sign":   # a yellow diamond with a bus pictogram, the shape the warning sign uses; no words
            (cx, cy), s_ = P(X, EYE - 2.6, z), f * 0.55 / z
            px, py = P(X, EYE, z)
            o.append(f'<rect x="{px - 1.5:.1f}" y="{cy:.1f}" width="3" height="{py - cy:.1f}" fill="{fade("#7B858F", z)}"/>'
                     f'<path d="M{cx:.1f} {cy - s_:.1f}L{cx + s_:.1f} {cy:.1f}L{cx:.1f} {cy + s_:.1f}L{cx - s_:.1f} {cy:.1f}Z" fill="#F5C518" stroke="#1E1E1E" stroke-width="1.5"/>'
                     f'<rect x="{cx - s_ * 0.45:.1f}" y="{cy - s_ * 0.18:.1f}" width="{s_ * 0.9:.1f}" height="{s_ * 0.3:.1f}" rx="{s_ * 0.05:.1f}" fill="#1E1E1E"/>'
                     f'<circle cx="{cx - s_ * 0.25:.1f}" cy="{cy + s_ * 0.16:.1f}" r="{s_ * 0.08:.1f}" fill="#1E1E1E"/>'
                     f'<circle cx="{cx + s_ * 0.25:.1f}" cy="{cy + s_ * 0.16:.1f}" r="{s_ * 0.08:.1f}" fill="#1E1E1E"/>')
        elif kind == "mail":
            o.append(Q([(X - 0.05, EYE - 1.1, z), (X + 0.05, EYE - 1.1, z), (X + 0.05, EYE, z), (X - 0.05, EYE, z)], "#6E5A44")
                     + Q([(X - 0.24, EYE - 1.38, z), (X + 0.24, EYE - 1.38, z), (X + 0.24, EYE - 1.1, z), (X - 0.24, EYE - 1.1, z)], "#59626C")
                     + Q([(X + 0.24, EYE - 1.5, z), (X + 0.28, EYE - 1.5, z), (X + 0.28, EYE - 1.2, z), (X + 0.24, EYE - 1.2, z)], "#C8352B"))
        elif kind == "post":   # white reflector posts with an amber tip
            o.append(Q([(X - 0.05, EYE - 1.1, z), (X + 0.05, EYE - 1.1, z), (X + 0.05, EYE, z), (X - 0.05, EYE, z)], fade("#F1F1EE", z))
                     + Q([(X - 0.05, EYE - 1.1, z), (X + 0.05, EYE - 1.1, z), (X + 0.05, EYE - 0.95, z), (X - 0.05, EYE - 0.95, z)], fade("#F0A21E", z)))
        elif kind == "fence":
            o.append(Q([(X - 0.06, EYE - 1.2, z), (X + 0.06, EYE - 1.2, z), (X + 0.06, EYE, z), (X - 0.06, EYE, z)], fade("#7A6650", z)))
    for X in (-7.5, 6.2):   # the fence rails
        for h in (1.0, 0.55):
            pts = [P(X, EYE - h, z) for z in range(10, 200, 9)]
            o.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#7A6650" stroke-opacity=".8" stroke-width="2"/>')
    for dx in (-1.0, 1.0):
        pts = [P(4.2 + dx, EYE - 9.3 + 0.6, z) for z in poles_z]
        o.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#4E4438" stroke-opacity=".7" stroke-width="2"/>')
    # time-lapse streaks along the verges
    for X, za, zb in [(-7.5, 30, 6), (3.6, 26, 5), (-9, 14, 3.4), (5.2, 12, 3)]:
        (x0, y0), (x1, y1) = P(X, EYE, za), P(X, EYE, zb)
        o.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="#F2F5EC" stroke-opacity=".55" stroke-width="4" stroke-linecap="round"/>')
    # the cab, drawn after the owner's reference: a grey shell with three openings (the side window and the
    # two windshield panes), the mirror on its stalk, wipers parked upright, the dash, the wheel and the entry rail
    SIDE = "M0 600L150 646L150 1176L0 1262Z"
    def rr(x0, y0, x1, y1, r):
        return (f"M{x0 + r} {y0}H{x1 - r}Q{x1} {y0} {x1} {y0 + r}V{y1 - r}Q{x1} {y1} {x1 - r} {y1}"
                f"H{x0 + r}Q{x0} {y1} {x0} {y1 - r}V{y0 + r}Q{x0} {y0} {x0 + r} {y0}Z")
    LP, RP = rr(206, 648, 694, 1172, 20), rr(716, 648, 1038, 1172, 20)
    o.append('</g><g data-k="cab">')
    o.append(f'<path d="M0 0H1080V1920H0Z{SIDE}{LP}{RP}" fill="#3F4349" fill-rule="evenodd"/>'
             f'<path d="{SIDE}{LP}{RP}" fill="none" stroke="#1E2125" stroke-width="12" stroke-linejoin="round"/>'
             # headliner and the two folded visors
             '<path d="M0 0H1080V560Q540 520 0 560Z" fill="#33363B"/>'
             '<path d="M220 572Q440 548 680 552V612Q440 606 236 628Z" fill="#4A4E55"/><path d="M730 552Q900 552 1030 566V622Q900 608 744 612Z" fill="#4A4E55"/>'
             '<path d="M150 646L206 660V1172L150 1176Z" fill="#2E3136"/><path d="M1038 660L1080 650V1180L1038 1172Z" fill="#2E3136"/>'
             # the mirror on its stalk, in the side window
             '<path d="M150 760H112V786" fill="none" stroke="#1E2125" stroke-width="9" stroke-linejoin="round"/>'
             '<rect x="44" y="782" width="86" height="236" rx="14" fill="#1E2125"/><rect x="54" y="792" width="66" height="216" rx="9" fill="#DCE0E5"/>'
             '<path d="M60 980L112 900M60 1004L116 930" stroke="#C4CAD1" stroke-width="5"/>'
             # wipers parked upright, with their pantograph arms
             '<path d="M612 1170L650 980M662 1170L650 980" stroke="#1E2125" stroke-width="6" fill="none"/>'
             '<path d="M650 1010L656 760" stroke="#1E2125" stroke-width="7" stroke-linecap="round"/>'
             '<path d="M786 1170L818 990M832 1170L818 990" stroke="#1E2125" stroke-width="6" fill="none"/>'
             '<path d="M818 1020L826 770" stroke="#1E2125" stroke-width="7" stroke-linecap="round"/>'
             # the dash: a broad top shelf under the windshield, then the instrument face
             '<path d="M0 1186Q540 1150 1080 1186V1920H0Z" fill="#43474E"/>'
             '<path d="M0 1186Q540 1150 1080 1186" fill="none" stroke="#5C6169" stroke-width="10"/>'
             '<path d="M0 1450Q300 1410 520 1414Q760 1418 1080 1460V1920H0Z" fill="#2E3136"/>'
             '<path d="M0 1450Q300 1410 520 1414Q760 1418 1080 1460" fill="none" stroke="#575C63" stroke-width="8"/>'
             # gauge cluster: two round dials with blue rims, no numbers
             '<path d="M300 1470Q300 1440 330 1440H560Q590 1440 590 1470V1560H300Z" fill="#1F2226"/>'
             '<circle cx="385" cy="1508" r="46" fill="#14171A" stroke="#4FB3D9" stroke-width="5"/>'
             '<circle cx="505" cy="1508" r="46" fill="#14171A" stroke="#4FB3D9" stroke-width="5"/>'
             '<path d="M385 1508L360 1478M505 1508L522 1474" stroke="#E7EEF3" stroke-width="4" stroke-linecap="round"/>'
             '<rect x="425" y="1462" width="40" height="12" rx="3" fill="#4FB3D9"/>')
    tiles = ["#6E8FA8", "#9EC5E8", "#E3D6C4", "#6E8FA8", "#E3A24A", "#4A5058", "#E3A24A", "#9EC5E8",
             "#E3D6C4", "#6E8FA8", "#4A5058", "#E3D6C4", "#E3A24A", "#9EC5E8", "#6E8FA8", "#4A5058"]
    o.append('<rect x="96" y="1474" width="178" height="178" rx="16" fill="#23262B"/>')
    for k, c in enumerate(tiles):   # left switch panel
        o.append(f'<rect x="{110 + (k % 4) * 40}" y="{1488 + (k // 4) * 40}" width="32" height="32" rx="5" fill="{c}"/>')
    # right of the wheel: the map screen and its button row, then round controls
    o.append('<rect x="640" y="1446" width="210" height="140" rx="14" fill="#1A1D21"/>'
             '<rect x="652" y="1458" width="186" height="116" rx="6" fill="#E6EAE3"/>'
             '<path d="M652 1540Q720 1520 760 1470H838V1574H652Z" fill="#B9D89B"/>'
             '<path d="M652 1510Q740 1500 838 1530" fill="none" stroke="#7FB8E0" stroke-width="7"/>'
             '<path d="M690 1458L740 1574M652 1488H838M780 1458L760 1574" stroke="#FFFFFF" stroke-width="6"/>'
             '<path d="M690 1458L740 1574" stroke="#4FB3D9" stroke-width="6"/><circle cx="716" cy="1516" r="8" fill="#E2483D"/>')
    for k, c in enumerate(["#6E8FA8", "#E3D6C4", "#9EC5E8", "#4A5058", "#E3A24A", "#D94A4A"]):
        o.append(f'<rect x="{646 + k * 34}" y="1600" width="28" height="28" rx="5" fill="{c}"/>')
    o.append('<rect x="872" y="1500" width="96" height="110" rx="14" fill="#1F2226"/>')
    for cx, cy in [(898, 1528), (942, 1528), (898, 1572), (942, 1572)]:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="#4A5058" stroke="#2A2D32" stroke-width="3"/>')
    # the wheel: rim, highlight, three spokes and the hub
    o.append('<ellipse cx="445" cy="1760" rx="250" ry="226" fill="none" stroke="#202327" stroke-width="48"/>'
             '<ellipse cx="445" cy="1748" rx="250" ry="226" fill="none" stroke="#4A4E55" stroke-width="6"/>'
             '<path d="M210 1760H380M510 1760H680M445 1830V1980" stroke="#202327" stroke-width="40"/>'
             '<rect x="370" y="1700" width="150" height="120" rx="30" fill="#3A3E44"/><rect x="400" y="1728" width="90" height="56" rx="14" fill="#2C2F34"/>'
             '<circle cx="330" cy="1760" r="9" fill="#5C6169"/><circle cx="560" cy="1760" r="9" fill="#5C6169"/>')
    o.append('</g>')
    return "".join(o)

def school_arrival():
    """Shot 5: a bus pulled up at a school on a bright morning, students walking in, seen from behind."""
    fy = 1030
    o = ['<rect width="1080" height="1920" fill="url(#gMorn)"/>', '<circle cx="880" cy="760" r="54" fill="#FFEFC4"/>',
         skyline(fy - 20, "#D6E2EE", "#E8EFF6"),
         school(430, fy, 0.92, "#C9D6E6", "#EEF3F9", "#AFC0D8", "#DCE5F0"),
         bush_row(fy, [(40, 34), (220, 30), (650, 30), (1060, 36)], "#BFD2B6", "#AFC4A6"),
         f'<rect y="{fy}" width="1080" height="90" fill="#EEE9DF"/>',
         f'<polygon points="380,{fy} 480,{fy} 560,{fy + 90} 300,{fy + 90}" fill="#E2DACB"/>',
         f'<rect y="{fy + 90}" width="1080" height="10" fill="#DAD3C5"/><rect y="{fy + 100}" width="1080" height="820" fill="#7D8792"/>']
    o.append(f'<g data-k="bus">{sbus(560, fy + 150, 500, "#B8BEC4")}</g>')
    for cx, base, h, sh, pk, hr in [(452, fy + 44, 86, "#5B7FA8", "#D9534F", "#3B2F28"), (512, fy + 70, 94, "#7A8C6E", "#2F5D8C", "#6B4F3A"),
                                     (395, fy + 22, 78, "#A0704D", "#3E7A5C", "#2A2622")]:
        o.append(f'<g data-k="walk{len([x for x in o if 'data-k="walk' in x])}" data-ox="{cx}" data-oy="{base}">' + kid_back(cx, base, h, sh, pk, hr) + '</g>')
    return "".join(o)


# ---------------------------------------------------------------- vector scenes
def arrow_svg():
    return ('<svg class="arw" viewBox="0 0 100 50" aria-hidden="true"><path d="M4 25H82M62 7L86 25L62 43" fill="none" '
            'stroke="currentColor" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def calendar():
    """Shot 4: a school month, Monday to Friday, with a few days missed: an illustration of
    chronic absenteeism, with no number on it."""
    x, y, w, h = 250, 700, 580, 340
    o = [panel(x, y, w, h)]
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="70" rx="24" fill="{PANEL_HI}"/><rect x="{x}" y="{y + 46}" width="{w}" height="24" fill="{PANEL_HI}"/>')
    for rx in (x + 130, x + w - 130):
        o.append(f'<rect x="{rx - 9}" y="{y - 22}" width="18" height="50" rx="9" fill="{STEEL}"/>')
    for k in range(5):
        o.append(f'<rect x="{x + 50 + k * 102}" y="{y + 30}" width="76" height="10" rx="5" fill="#7FB3E6" fill-opacity=".55"/>')
    missed = {(0, 2), (1, 4), (3, 1)}
    cw, ch, gx, gy = 86, 50, 16, 12
    for r in range(4):
        for c in range(5):
            cx0 = x + 34 + c * (cw + gx)
            cy0 = y + 96 + r * (ch + gy)
            if (r, c) in missed:
                o.append(f'<g data-k="miss"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="10" fill="{NAVY_D}" stroke="{GOLD}" stroke-width="5"/>'
                         f'<path d="M{cx0 + 30} {cy0 + 16}L{cx0 + 56} {cy0 + 40}M{cx0 + 56} {cy0 + 16}L{cx0 + 30} {cy0 + 40}" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/></g>')
            else:
                o.append(f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="10" fill="{PANEL_HI}"/>'
                         f'<path d="M{cx0 + 30} {cy0 + 29}L{cx0 + 40} {cy0 + 38}L{cx0 + 58} {cy0 + 19}" fill="none" stroke="{STEEL}" stroke-opacity=".7" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(o)


def school_pin(x, y):
    return (f'<rect x="{x - 34}" y="{y - 34}" width="68" height="68" rx="14" fill="#FFFFFF"/>'
            f'<path d="M{x - 20} {y + 18}V{y - 4}L{x} {y - 20}L{x + 20} {y - 4}V{y + 18}Z" fill="{NAVY}"/>'
            f'<rect x="{x - 6}" y="{y + 2}" width="12" height="16" fill="#FFFFFF"/>')


def stop_dot(x, y, col="#FFFFFF"):
    return f'<circle cx="{x}" cy="{y}" r="13" fill="{col}" stroke="{NAVY}" stroke-width="5"/>'


def route_merge():
    """Shot 6 (round 2): a town map, not a diagram. Blocks, a main road, a park and a creek; two
    short routes in their own colours; the merged route in gold, cased, with the bus on it."""
    x0, y0, w, h = 112, 676, 856, 508
    o = [f'<rect x="{x0}" y="{y0 + 14}" width="{w}" height="{h}" rx="28" fill="{SHADOW}"/>',
         f'<clipPath id="cMap"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="28"/></clipPath>',
         f'<g clip-path="url(#cMap)"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#0C3566"/>']
    xs, ys = [270, 450, 640, 820], [790, 930, 1060]
    # city blocks between the streets, two tones
    edges_x = [x0 - 20] + xs + [x0 + w + 20]
    edges_y = [y0 - 20] + ys + [y0 + h + 20]
    for i in range(len(edges_x) - 1):
        for j in range(len(edges_y) - 1):
            bx, by = edges_x[i] + 20, edges_y[j] + 20
            bw, bh = edges_x[i + 1] - edges_x[i] - 40, edges_y[j + 1] - edges_y[j] - 40
            if bw > 20 and bh > 20:
                tone = "#123F75" if (i + j) % 2 else "#0F3A6C"
                o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{tone}"/>')
                for k in range(int(bw // 46)):   # house footprints along the block's top edge
                    o.append(f'<rect x="{bx + 12 + k * 46}" y="{by + 10}" width="30" height="22" rx="4" fill="#1A4C86"/>')
    # a park with trees, and a creek across the lower left
    o.append('<rect x="660" y="950" width="140" height="90" rx="10" fill="#14555E"/>')
    for tx, ty in [(690, 975), (730, 1000), (770, 972), (700, 1018), (765, 1020)]:
        o.append(f'<circle cx="{tx}" cy="{ty}" r="13" fill="#1B6D73"/>')
    o.append(f'<path d="M{x0} 1120Q220 1080 300 1140T{x0 + 330} 1200" fill="none" stroke="#1C5FA6" stroke-width="26"/>')
    # streets: the main road wider and lighter
    for x in xs:
        o.append(f'<path d="M{x} {y0}V{y0 + h}" stroke="{"#2A609E" if x == 640 else "#1E5592"}" stroke-width="{34 if x == 640 else 22}"/>')
    for y in ys:
        o.append(f'<path d="M{x0} {y}H{x0 + w}" stroke="#1E5592" stroke-width="22"/>')
    # the two short routes, faded once they merge
    o.append('<g data-k="before" opacity=".8">'
             '<path d="M252 930V772H780" fill="none" stroke="#7FB8EA" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
             '<path d="M450 1078H838V830" fill="none" stroke="#6CD0C2" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>')
    merged = "M450 1060H640V930H270V790H780"
    o.append(f'<g data-k="route"><path d="{merged}" fill="none" stroke="{GOLD_D}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="{merged}" fill="none" stroke="{GOLD}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></g>')
    for k, (px, py) in enumerate([(450, 1060), (640, 1060), (270, 930), (450, 790)]):
        o.append(f'<circle data-k="stop{k}" data-ox="{px}" data-oy="{py}" cx="{px}" cy="{py}" r="15" fill="#FFFFFF" stroke="{NAVY}" stroke-width="6"/>')
    # the bus, seen from above, heading west on the long leg
    bx, by = 520, 930
    o.append(f'<g data-k="bus"><rect x="{bx - 34}" y="{by - 17}" width="68" height="34" rx="9" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
             f'<rect x="{bx - 22}" y="{by - 9}" width="42" height="18" rx="4" fill="{NAVY}"/><rect x="{bx - 33}" y="{by - 9}" width="6" height="18" rx="2" fill="#FFFFFF"/></g>')
    o.append('</g>')
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="28" fill="none" stroke="{LINE}" stroke-width="4"/>')
    # the school at the end of every route
    sx, sy = 820, 790
    o.append(f'<rect x="{sx - 40}" y="{sy - 40}" width="80" height="80" rx="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="5"/>'
             f'<path d="M{sx - 24} {sy + 22}V{sy - 4}L{sx} {sy - 24}L{sx + 24} {sy - 4}V{sy + 22}Z" fill="{NAVY}"/>'
             f'<rect x="{sx - 7}" y="{sy + 4}" width="14" height="18" fill="#FFFFFF"/>'
             f'<rect x="{sx + 30}" y="{sy - 74}" width="5" height="40" fill="#FFFFFF"/><path d="M{sx + 35} {sy - 74}H{sx + 62}L{sx + 54} {sy - 64}L{sx + 62} {sy - 54}H{sx + 35}Z" fill="{GOLD}"/>')
    return "".join(o)


# ---------------------------------------------------------------- frames
def f01():
    body = '<g data-k="scene" data-ox="540" data-oy="820">' + dawn_road() + '</g>' + scrims() + stopwatch("00:00", 0)
    return (frame_svg(body) + logo()
            + '<div class="hk tl"><span class="t2">How Long Is Your Kid</span><span class="t1">on the Bus?</span></div>'
            + standin())


def f02():
    body = '<g data-k="scene" data-ox="540" data-oy="860">' + bus_window() + '</g>' + scrims() + stopwatch("24:00", 0.4)
    return frame_svg(body) + logo() + cap("There’s <b>no national limit</b>.", 2) + standin()


def f03():
    body = ('<g data-k="scene">' + windshield() + '</g><rect width="1080" height="700" fill="url(#gTopScrim)"/>'
            # round 8: the BusPlanner blue covers the dash and fades out as it rises into the windshield
            '<rect y="720" width="1080" height="1200" fill="url(#gBPFade)"/>' + stopwatch("60:00", 1))
    return (frame_svg(body) + logo()
            + cap("Rides over 1 hour: <b>12% absence rate</b>", 2) + standin())


def f04():
    # round 2: the stopwatch is the only picture, moved down and enlarged; no calendar
    hero = f'<g transform="translate(540 836) scale(1.7) translate(-540 -500)">{stopwatch("45:00", 0.75)}</g>'
    pulses = "".join(f'<circle data-k="pulse{k}" cx="540" cy="836" r="210" fill="none" stroke="{GOLD}" stroke-width="4" opacity="0"/>' for k in range(3))
    body = navy_field(836) + pulses + hero
    # round 7: the first line moves above the stopwatch, so text frames the clock top and bottom
    return (frame_svg(body) + logo() + f'<div class="ttl" style="top:{pct_y(420)}">Rides Over <b>45 Minutes</b></div>'
            + cap('More kids<br><b>often absent</b>', 2, sub="at choice schools"))


def f05():
    body = '<g data-k="scene" data-ox="540" data-oy="1030">' + school_arrival() + '</g>' + scrims() + stopwatch("30:00", 0.5, goal=0.5)
    return frame_svg(body) + logo() + cap("Many aim for <b>under 30&nbsp;minutes</b>", 2, sub="on average") + standin()


def f06():
    # no stopwatch here: the script gives no ride time for the merged route, so the map takes the frame
    body = navy_field(757) + '<g transform="translate(0 -170)">' + route_merge() + '</g>'
    return frame_svg(body) + logo() + cap("Routes joined when <b>drivers were short</b>", 2)


def f07():
    o = ['<rect width="1080" height="1920" fill="url(#gNavy)"/>']
    for rr, a in [(260, .10), (420, .07), (600, .05), (800, .04)]:
        o.append(f'<circle cx="540" cy="780" r="{rr}" fill="none" stroke="#7FB3E6" stroke-opacity="{a}" stroke-width="3"/>')
    # round 3: the bus drives on along a gold line that turns into a dashed route ahead of it
    # round 4: the pill sits at the bottom, ending on the caption line (y 1428); the bus rides 64 px above it
    g, x, w = 1278, 470, 440
    o.append(f'<rect x="{x + 20}" y="{g}" width="{1080 - x}" height="10" fill="{GOLD}"/>'
             f'<path data-k="dash" d="M{x - 10} {g + 5}H108" stroke="{GOLD}" stroke-width="10" stroke-dasharray="24 16"/>')
    o.append(f'<g data-k="bus">{sbus(x, g, w)}</g>')
    return (frame_svg("".join(o))
            + '<div class="end"><i class="lgb"></i><b>Does Your District Limit <span class="g">Bus Ride Times?</span></b>'
              '<span class="es">Some states and districts do.</span></div>'
            + '<div class="endurl"><em>busplanner.com</em></div>')


def f07b():
    """End card, concept B: the route clock. Home and school sit side by side at the top of a ring
    road, but the route runs the long way round it: three quarters of a 60-minute dial in gold, the
    bus still short of school. The stopwatch idea, told as a route."""
    cx, cy, r = 540, 1075, 165
    pt = lambda a, rr=r: (cx + rr * math.sin(math.radians(a)), cy - rr * math.cos(math.radians(a)))

    def arc(a0, a1, rr=r):
        (x0, y0), (x1, y1) = pt(a0, rr), pt(a1, rr)
        big = 1 if (a1 - a0) % 360 > 180 else 0
        return f"M{x0:.1f} {y0:.1f}A{rr} {rr} 0 {big} 1 {x1:.1f} {y1:.1f}"

    o = ['<rect width="1080" height="1920" fill="url(#gNavy)"/>']
    # a faint street grid behind everything, the routing map the card comes from
    for x in range(0, 1081, 90):
        o.append(f'<path d="M{x} 0V1920" stroke="#4F86C6" stroke-opacity=".06" stroke-width="2"/>')
    for y in range(0, 1921, 90):
        o.append(f'<path d="M0 {y}H1080" stroke="#4F86C6" stroke-opacity=".06" stroke-width="2"/>')
    for rr, a in [(330, .08), (450, .05)]:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="#7FB3E6" stroke-opacity="{a}" stroke-width="3"/>')
    # the ring road: a dark carriageway with light kerbs and a minute scale inside it
    o.append(f'<circle cx="{cx}" cy="{cy + 10}" r="{r}" fill="none" stroke="{SHADOW}" stroke-width="50"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#0A2F5A" stroke-width="50"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r + 25}" fill="none" stroke="#2A609E" stroke-width="4"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r - 25}" fill="none" stroke="#2A609E" stroke-width="4"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r - 50}" fill="{PANEL}"/>')
    for m in range(60):
        a = m * 6
        (x0, y0), (x1, y1) = pt(a, r - 58), pt(a, r - (74 if m % 5 == 0 else 65))
        o.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="#7FB3E6" stroke-opacity="{.55 if m % 5 == 0 else .3}" '
                 f'stroke-width="{5 if m % 5 == 0 else 3}"/>')
    # the route: gold the long way round from home to the bus, the rest still to drive
    o.append(f'<path data-k="dashB" d="{arc(300, 350)}" fill="none" stroke="{GOLD}" stroke-opacity=".45" stroke-width="10" stroke-dasharray="18 14"/>')
    o.append(f'<g data-k="routeB"><path d="{arc(40, 300)}" fill="none" stroke="{GOLD_D}" stroke-width="22" stroke-linecap="round"/>'
             f'<path d="{arc(40, 300)}" fill="none" stroke="{GOLD}" stroke-width="14" stroke-linecap="round"/></g>')
    for k, a in enumerate(range(60, 300, 30)):   # stops along the way
        x, y = pt(a)
        o.append(f'<circle data-k="stopB{k}" data-a="{a}" data-ox="{x:.1f}" data-oy="{y:.1f}" cx="{x:.1f}" cy="{y:.1f}" r="13" fill="#FFFFFF" stroke="{NAVY}" stroke-width="5"/>')
    # home and school, next door to each other at the top of the dial
    hx, hy = pt(30, r + 6)
    o.append(f'<rect x="{hx - 34:.1f}" y="{hy - 34:.1f}" width="68" height="68" rx="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="5"/>'
             f'<path d="M{hx - 22:.1f} {hy + 20:.1f}V{hy - 2:.1f}L{hx:.1f} {hy - 22:.1f}L{hx + 22:.1f} {hy - 2:.1f}V{hy + 20:.1f}Z" fill="{NAVY}"/>'
             f'<rect x="{hx - 7:.1f}" y="{hy + 4:.1f}" width="14" height="16" rx="2" fill="{GOLD}"/>')
    sx, sy = pt(0, r + 6)   # the school: a schoolhouse with a bell tower and a gold flag
    o.append(f'<rect x="{sx - 38:.1f}" y="{sy - 38:.1f}" width="76" height="76" rx="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="5"/>'
             f'<rect x="{sx - 25:.1f}" y="{sy + 2:.1f}" width="50" height="22" fill="{NAVY}"/>'
             f'<path d="M{sx - 29:.1f} {sy + 4:.1f}L{sx:.1f} {sy - 12:.1f}L{sx + 29:.1f} {sy + 4:.1f}Z" fill="{NAVY}"/>'
             f'<rect x="{sx - 6:.1f}" y="{sy - 22:.1f}" width="12" height="14" fill="{NAVY}"/>'
             f'<rect x="{sx - 1.5:.1f}" y="{sy - 32:.1f}" width="3" height="12" fill="{NAVY}"/>'
             f'<path d="M{sx + 1.5:.1f} {sy - 32:.1f}H{sx + 16:.1f}L{sx + 11:.1f} {sy - 27:.1f}L{sx + 16:.1f} {sy - 22:.1f}H{sx + 1.5:.1f}Z" fill="{GOLD}"/>'
             f'<rect x="{sx - 5:.1f}" y="{sy + 10:.1f}" width="10" height="14" fill="#FFFFFF"/>'
             f'<rect x="{sx - 19:.1f}" y="{sy + 8:.1f}" width="8" height="8" fill="#FFFFFF"/><rect x="{sx + 11:.1f}" y="{sy + 8:.1f}" width="8" height="8" fill="#FFFFFF"/>')
    # the bus, seen from above, on the ring and heading clockwise toward school
    bx, by = pt(300)
    o.append(f'<g data-k="bus" transform="translate({bx:.1f} {by:.1f}) rotate(300)">'
             f'<rect x="-50" y="-23" width="100" height="46" rx="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>'
             f'<rect x="28" y="-17" width="14" height="34" rx="4" fill="{NAVY}"/>'
             f'<rect x="-34" y="-12" width="18" height="24" rx="3" fill="#FFD56A"/><rect x="-6" y="-12" width="18" height="24" rx="3" fill="#FFD56A"/>'
             f'<rect x="-48" y="-21" width="5" height="42" rx="2" fill="#E2483D"/>'
             f'<rect x="46" y="-21" width="5" height="9" rx="2" fill="#FFFFFF"/><rect x="46" y="12" width="5" height="9" rx="2" fill="#FFFFFF"/></g>')
    return (frame_svg("".join(o))
            + '<div class="end b"><i class="lgb"></i><b>Does Your District Limit <span class="g">Bus Ride Times?</span></b>'
              '<span class="es">Some states and districts do.</span></div>'
            + '<div class="endurl"><em>busplanner.com</em></div>')


FR7B = dict(n="7, concept B", t="33.5 to 39 s", d=5.5, k="v", f=f07b,
            vo="Some states and districts set a limit. Does yours?",
            on="A second end card to choose from. The route clock: a ring road drawn like a dial. Home and school sit next door to each other at the top, but the gold route runs the long way round, three quarters of the dial, with stops along it and the bus still short of school. The last stretch is a dashed gold line. Above it, the logo, “Does Your District Limit Bus Ride Times?” and the small line “Some states and districts do.”; busplanner.com on the gold pill at the bottom.",
            mo="The gold route draws clockwise from home on the beat while the bus rides its front edge, and the stops pop in as it passes (shapes only). The bus stops short of school. Text fades in whole, opacity only.",
            note="Concept A, the bus on the gold route, stays as shot 7. Pick one and the other comes out.")


FRAMES = [
    dict(n=1, t="0 to 5 s", d=5, k="s", f=f01,
         vo="How long is your kid on the bus?",
         on="Stock: a school bus at dawn on a long, empty rural road, coming head on and filling the middle of the frame, headlights on. The stopwatch sits at the top centre at 00:00. The hook is the question, as a title lockup in the caption band, tilted 2 degrees: “How Long Is Your Kid” at 52 px in white on a navy tab, and “on the Bus?” at 98 px in navy on a solid gold bar under it, each with a hard navy offset (no blur). It reads as the video’s title, not a caption.",
         mo="The hook is on screen and still from frame 0. Behind it the camera pushes in 7% on the dawn road for the whole shot while the bus comes on from 78% to full size with a small road bounce. The stopwatch runs from 00:00, its gold arc growing.",
         note="Round 6, from your note: the video opens on the question, not the answer. Viewers decide in the first second, so the first frame carries the whole question, and the clock starts running under it."),
    dict(n=2, t="5 to 8 s", d=3, k="s", f=f02,
         vo="There’s no national limit.",
         on="Stock: inside the bus, looking down the aisle. Rows of seats run back toward the bright windshield, each seat on its steel stand and wall rail, sun from the windows across the aisle. Six students ride, all seen from behind; in the row ahead one sits by the window, head turned to the fields going by. The stopwatch keeps running.",
         mo="Hard cut on the beat; the cabin settles in from 3.5% large over 12 frames. The view outside streams back from the vanishing point (scale 1 to 1.22) so the bus reads as moving, the cabin rocks a few pixels and each rider sways on their own rhythm. The readout counts up to 24:00.",
         note="Backs and silhouettes only: no face, no readable lettering. The Envato and Freepik clips found so far show faces, so this shot may need a generated clip (see What to source)."),
    dict(n=3, t="8 to 17 s", d=9, k="s", f=f03,
         vo="In one study, kids who rode over an hour had a 12% absence rate. Much higher than kids who rode 30 minutes or less.",
         on="Stock: the road through the bus windshield in time-lapse, drawn after your reference: the driver’s cab with the side window and its mirror and upright wipers. BusPlanner blue rises from the bottom, covering the dash and fading out as it climbs into the lower windshield; the caption sits on the solid blue. Outside, the road, poles, fences, trees and a farm running to the horizon, a pickup ahead, a bus-stop-ahead sign and a mailbox on the verge. The stopwatch completes its circle at 60:00. Two caption pages: “Rides over 1 hour: 12% absence rate”, then “Much higher than kids riding 30 min or less”. No source line on screen (round 7, your note): the study is credited in the post text.",
         mo="The road ahead pushes toward the camera for the whole 9 s (scale 1 to 1.42 from the vanishing point): the truck grows, poles and fence posts pass. The cab rocks a few pixels. The readout races to 60:00 in 1.4 s and holds there. The second caption page comes in on a beat at 12.5 s; each page comes in word by word.",
         note="Round 8, simpler words: three pages became two. The numbers are not rounded: 12%, over 1 hour, 30 minutes or less."),
    dict(n=4, t="17 to 23 s", d=6, k="v", f=f04,
         vo="Rides over 45 minutes were linked to more kids often missing school, at choice schools.",
         on="Navy field, and nothing else in the picture: the stopwatch drops from the top and grows to fill the middle of the frame, rewinding to 45:00. Above the stopwatch, “Rides Over 45 Minutes” with “45 Minutes” in gold. At 18.5 s, a beat after the stopwatch lands, the finding comes in below it word by word in two lines, “More kids” then “often absent”, with “at choice schools” under it, while the stopwatch holds at 45:00. No source line on screen: IES is credited in the post text.",
         mo="The stopwatch moves down and scales up in 16 frames as the arc unwinds to 45:00 (a shape, no overshoot), then holds there and pushes in slowly. A gold ring leaves the dial every bar, staggered in three, so the frame never holds still. The line above the stopwatch fades in as it settles; the finding below comes in word by word at 18.5 s, “More kids” on one line and “often absent” on the next. Opacity only.",
         note="“District-choice students” stays on the page with the finding, and 45:00 stays on the stopwatch above it. Round 2, from your note “very cluttered”: the calendar is gone, so the frame holds one picture, the caption and its source."),
    dict(n=5, t="23 to 28 s", d=5, k="s", f=f05,
         vo="Many transportation leaders aim for rides under 30 minutes, on average.",
         on="Stock: a bus pulled up at a school on a bright morning, students walking in, seen from behind. The stopwatch rewinds to 30:00 and a gold notch marks the half hour.",
         mo="The arc unwinds to the 30:00 notch and holds there. The bus pulls in from the right, driving forward (front first, right to left), and stops at the school; the three students walk up toward the door with a small step in each stride, staggered. The scene pushes in 5%. The caption comes in word by word, one word every 8th note.",
         note="30 minutes is a goal, not a rule, and the post says “average”, so the caption is “Many aim for under 30 minutes” with “on average” in the small line under it."),
    dict(n=6, t="28 to 33.5 s", d=5.5, k="v", f=f06,
         vo="Long rides can hide in routes combined when drivers were short, and never rechecked.",
         on="Navy field. A town map: blocks with house footprints, a wider main road, a park and a creek. Two short routes, light blue and teal, fold into one long, winding gold route through all their stops to the school, with the bus on it. No stopwatch: the map fills the frame. Two caption pages: “Routes joined when drivers were short”, then “Never rechecked.”",
         mo="The two short routes dim while the bus drives the merged route from its first stop, turning at each corner and drawing the gold line behind it over 4.4 s; each stop pops (scale 0.4 to 1.25 to 1, a shape) as the bus reaches it. Caption words come in one by one.",
         note="Round 3: no stopwatch in this shot. Its old 50:00 was not a number from the script, so the map now takes the frame."),
    dict(n=7, t="33.5 to 39 s", d=5.5, k="v", f=f07,
         vo="Some states and districts set a limit. Does yours?",
         on="End card on navy: the BusPlanner logo, “Does Your District Limit Bus Ride Times?” with “Bus Ride Times?” in gold, the small line “Some states and districts do.” Below, your bus in side view on a gold line that turns into a dashed route, as in video 3’s end card. At the bottom, on the caption line, busplanner.com in navy #00274C on a solid gold pill.",
         mo="The logo and lines appear by opacity; the bus rolls in from the right along the gold line and stops with the dashed route still ahead of it, idling with a small bounce while the dashes keep flowing left to the end.",
         note="The end card is the only frame without the stopwatch, so the logo leads. No demo ask."),
]

CAPTIONS = [
    ("0.0", "5.0", "How Long Is Your Kid on the Bus?", "on the Bus?"),
    ("5.0", "8.0", "There’s no national limit.", "no national limit"),
    ("8.0", "12.5", "Rides over 1 hour: 12% absence rate", "12% absence rate"),
    ("12.5", "17.0", "Much higher than kids riding 30 min or less", "30 min or less"),
    ("17.0", "23.0", "Above the stopwatch: Rides Over 45 Minutes", "45 Minutes"),
    ("18.5", "23.0", "More kids often absent / at choice schools", "often absent"),
    ("23.0", "28.0", "Many aim for under 30 minutes / on average", "under 30 minutes"),
    ("28.0", "31.0", "Routes joined when drivers were short", "drivers were short"),
    ("31.0", "33.5", "Never rechecked.", "Never rechecked."),
    ("33.5", "39.0", "Does Your District Limit Bus Ride Times?", "Bus Ride Times?"),
]

VO = [
    ("0 to 5 s", "How long is your kid on the bus?"),
    ("5 to 8 s", "There’s no national limit."),
    ("8 to 17 s", "In one study, kids who rode over an hour had a 12% absence rate. Much higher than kids who rode 30 minutes or less."),
    ("17 to 23 s", "Rides over 45 minutes were linked to more kids often missing school, at choice schools."),
    ("23 to 28 s", "Many transportation leaders aim for rides under 30 minutes, on average."),
    ("28 to 33.5 s", "Long rides can hide in routes combined when drivers were short, and never rechecked."),
    ("33.5 to 39 s", "Some states and districts set a limit. Does yours?"),
]

SPOKEN = {"12%": "twelve percent", "45": "forty five", "30": "thirty"}


def spoken_words():
    n = 0
    for _, line in VO:
        for w in line.replace("-", " ").split():
            w = w.strip(".,?")
            n += len(SPOKEN[w].split()) if w in SPOKEN else 1
    return n


RIDE = "https://busplanner.com/resources/blog/evaluate-student-ride-times/"
ROUTER = "https://busplanner.com/resources/blog/6-things-every-router-should-know-student-transportation/"
FACTS = [
    ("“No national limit” (no federal law) on how long your kid rides the bus", "Ride times post, FAQ: “There is no federal law setting a maximum school bus ride time, though some states and districts have their own guidelines.”", "y", "Matches"),
    ("“Some states and districts set their own ride-time limits”", "Same line: “some states and districts have their own guidelines.”", "y", "Matches"),
    ("12% absenteeism for rides over an hour, against rides of 30 minutes or less", "Router post: “students with exceptionally long rides, i.e., more than an hour long, experienced a 12 % absenteeism rate, significantly higher than peers with rides of 30 minutes or less.”", "y", "Matches"),
    ("Study credit in the post text “Cordes et al., via Education Week, 2022”", "The router post links Education Week, June 2022, “Study links longer school bus rides to chronic absenteeism”: “an absenteeism rate of 12 percent among students with exceptionally long rides—those that are more than an hour long”, against “shorter rides (30 minutes or less)”, said Sarah A. Cordes, of Temple University, “who conducted and co-authored the study with two other researchers”. Data: 120,000 New York City bus riders in grades 3 to 6, 2011 to 2017.", "y", "Matches; the article names Cordes only"),
    ("Rides over 45 minutes, higher chronic absenteeism, district-choice students, IES", "Ride times post: “Research supported by the Institute of Education Sciences found that bus rides over 45 minutes were linked to higher chronic absenteeism among district-choice students.” The IES grant page (principal investigator Amy Ellen Schwartz, Syracuse University): “Bus commutes over 45 minutes are deleterious to student outcomes, increasing chronic absenteeism among students who attend district choice school” (Cordes et al., 2022).", "y", "Matches"),
    ("Two findings, one research team", "Both numbers come from the same New York City work by Cordes, Rick and Schwartz (Temple and Syracuse), funded by the IES grant. The simpler voice no longer names IES (the post text credits it), so it no longer sounds like two separate studies.", "y", "Settled by the simpler voice"),
    ("Goal of average rides under 30 minutes", "Router post: “many transportation leaders aim to keep average ride times under 30 minutes when possible.”", "y", "Matches, as a goal, with “average” kept"),
    ("Routes merged in driver shortages and never revisited", "Ride times post, FAQ: “routes consolidated during driver shortages that were never revisited … can all contribute to longer ride times.”", "y", "Matches; the voiceover says “can hide”, not “often hide”"),
]

STOCK = [
    ("Shot 1, bus at dawn on a rural road (at least 6 s)",
     [("Envato", "School bus drives on road through rural American countryside. Homes at winter sunrise. Aerial view.", "BlackBoxGuild", "https://elements.envato.com/school-bus-drives-on-road-through-rural-american-c-ZD2P3H9"),
      ("Envato", "American farm with yellow school bus drive by on road. Red barn at beautiful winter sunrise. Aerial", "BlackBoxGuild", "https://elements.envato.com/american-farm-with-yellow-school-bus-drive-by-on-r-UD7D3PA"),
      ("Envato", "School bus drives on rural country road on bright sunny morning. Aerial view.", "BlackBoxGuild", "https://elements.envato.com/school-bus-drives-on-rural-country-road-on-bright--X4ELFAT")],
     "Strong match. All three are landscape aerials: the 9:16 crop needs the 4K file. A person checks the bus for district lettering."),
    ("Shot 2, a child at a bus window, from behind (at least 4 s)",
     [("Envato", "Interior Empty Schoolbus Closeup. Comfortable Rows Seats Inside Safety Public Transport.", "HeroImages", "https://elements.envato.com/interior-empty-schoolbus-closeup-comfortable-rows--PWZ7EG6"),
      ("Freepik", "Boy Looking Out Train Window (vertical, premium)", "", ""),
      ("Envato", "View From the Back of a Child Looking Out the Train Window", "Oleksandrworldstudio", "https://elements.envato.com/view-from-the-back-of-a-child-looking-out-the-trai-YN4GF3U")],
     "Gap. Every school bus window clip found shows a child’s face, and the from-behind clips are trains. Options: an empty school bus seat by the window with no child, or one generated clip of a silhouette from behind (Magnific: about 2,800 credits at most for a 5 s clip; the account holds 199,144)."),
    ("Shot 3, the road through a bus windshield, time-lapse (at least 10 s)",
     [("Freepik", "View of Foggy Countryside From Moving Vehicle (vertical, premium)", "", ""),
      ("Freepik", "Highway View (vertical, premium)", "", ""),
      ("Envato", "Timelapse Bus Travel 2", "RSfilm", "https://elements.envato.com/timelapse-bus-travel-2-A4WR4EE")],
     "Good. The Freepik clips are native vertical; each premium download is 600 Magnific credits, spent only on your yes. A person checks that the road reads as North American and that no foreign signs show."),
    ("Shot 5, a bus at a school, students walking in from behind (at least 6 s)",
     [("Envato", "Junior Students with Schoolbags Walk To School Building", "LightShoot", "https://elements.envato.com/junior-students-with-schoolbags-walk-to-school-bui-73X5HNY"),
      ("Envato", "School Bus Doors Opening for School Students", "Anastasiia_Shvets", "https://elements.envato.com/school-bus-doors-opening-for-school-students-KCWQ7FW"),
      ("Envato", "Yellow School Buses Lined Up in the Parking", "Oleksandrworldstudio", "https://elements.envato.com/yellow-school-buses-lined-up-in-the-parking-DDRR6R2")],
     "Partial. No single clip found shows the bus and the students together from behind; a person previews the first two for faces. The bus row is the fallback with no children at all."),
]

SOURCE = [
    ("Voiceover", "The seven lines below. About {sec} s at a natural pace, which is why the cut runs 39 s, not 30. Shot 4’s line is now 13 words, so it fits its 6 s.", "A person records it, or makes it in ElevenLabs"),
    ("Stock, shots 1, 2, 3 and 5", "The shortlist above. Native vertical or 4K, no readable district or operator lettering, no recognizable children (backs, silhouettes and hands only), a calm lower third for the caption.", "Claude searched Envato through its connector and Freepik through Magnific; a person previews, downloads and registers each clip"),
    ("Music", "A calm, steady bed, human-made stock, about 18 dB under the voice. No sound effects.", "A person auditions and picks"),
    ("Logos", "The white BusPlanner logo from busplanner.com, in hand.", "Done"),
]

CHANGES = [
    ("Plain words", "Rounds 8 and 9, from your notes: every line is written the way a parent talks. “National”, not “federal”; “absence rate” and “often absent”, not “absenteeism” and “chronically absent”; “choice schools”, not “district-choice students”; “joined” and “rechecked”, not “merged” and “revisited”; shot 3 in two pages, not three. The facts and numbers are the same, the voice matches, and each card lists its text on screen."),
    ("39 s, not 30", "Round 3, from your note: shot 4 is 6 s, not 10.5, and the finding lands 1.5 s after the cut, not 4.5. At 30 s the script’s words would race, the speed you asked to slow down in video 1, so every other shot keeps its length. Well under the 58 s limit."),
    ("One line of text per frame", "As in video 1 and video 3’s round 8: one picture, one caption. The on-screen lines are the script’s; the voice is captioned by an SRT file uploaded to YouTube and LinkedIn, so muted viewers get it without a second block of burned-in text."),
    ("Captions word by word", "As in video 1: every caption page comes in one word at a time, one every 8th note of the 120 BPM bed, each word fading in over 3 frames in its final place, so nothing reflows. The hook is the exception (next line), and the end card question builds the same way."),
    ("The hook is still, not slammed", "House rule: the hook reads on frame 0 and text never bounces. The punch is the cut and the stopwatch starting."),
    ("“Rides over 1 hour” on screen", "The script’s “12% absenteeism” alone did not say for whom. The stopwatch shows 60:00, and the caption says “Rides over 1 hour”, as the post does."),
    ("“Many aim for under 30 minutes”, “on average”", "The post says leaders aim to keep average ride times under 30 minutes; the caption keeps “aim for” and “on average” so it reads as a goal, not a rule. “Many transportation leaders” stays in the voice."),
    ("Long lines become two pages", "At 72 px a caption line holds about 22 characters. Lines that ran to three became two pages on the beat, so every page is two lines at most and nothing shrinks below the house size."),
    ("“Can hide”, not “often hide”", "The post lists merged routes among causes that “can all contribute”; “often” claimed more than it says."),
    ("The end card adds one small line", "“Some states and districts do.” keeps the watch-out’s point for muted viewers, who do not hear the voice’s last line."),
]

DECISIONS = [
    ("Voice or music only", "The script has a voiceover; videos 1 and 3 went music only. This board keeps the voice, as written. If you want music only, the captions already carry the story."),
    ("The child at the window (shot 2)", "No licensed clip found shows a child from behind on a school bus. Pick: an empty seat by the window (real stock), or one generated silhouette from Magnific, about 2,800 credits at most for 5 s. Nothing is spent until you say which; a generated clip is marked AI."),
    ("Series look", "This video is in video 1’s navy look, as the script asks (“Navy card”, “logo on navy”). Video 3 stays light."),
]


CSS4 = r"""
.card dd.ost{display:grid;gap:4px;font-weight:600;color:var(--ink)}
.card dd.ost>span{display:grid;grid-template-columns:44px 1fr;gap:6px}
.card dd.ost i{font-style:normal;font-weight:500;color:var(--mute);font-size:12px;padding-top:2px}
.card dd.ost mark{background:#FCBA30;color:#00274C;padding:0 3px;border-radius:2px}
.card dd.ost small{display:block;font-weight:500;color:var(--mute);font-size:13px}
.f.nv{background:#00274C;color:#FFFFFF}
.f .lg.w{left:10%;top:10.4167%;width:33.333cqw;aspect-ratio:1000/182;background:var(--lgW) left top/contain no-repeat}
.f.nv .cap,.f.nv .hk{left:10%;right:10%;bottom:25.625%;text-align:center;font:800 6.667cqw/1.15 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance;color:#FFFFFF}
.f.nv .hk{font-size:6.667cqw;line-height:1.15}
.f.nv .hk span{display:block}
.f.nv .hk.tl{bottom:24.479%;top:auto;display:block;height:auto;overflow:visible;transform:rotate(-2deg);text-shadow:none}
.f.nv .hk.tl .t1{display:table;font:800 9.074cqw/1 Montserrat,Arial,sans-serif;letter-spacing:-.02em;color:#00274C;white-space:nowrap;background:#FCBA30;padding:1.2cqw 3.3cqw 1.5cqw;margin:1.667cqw auto 0;box-shadow:.926cqw .926cqw 0 #001126;text-shadow:none}
.f.nv .hk.tl .t2{display:table;margin-left:auto;margin-right:auto;font:700 4.815cqw/1.1 Montserrat,Arial,sans-serif;letter-spacing:0;color:#FFFFFF;background:#00274C;padding:.6cqw 2.6cqw;margin-top:.926cqw;box-shadow:.926cqw .926cqw 0 #001126;text-shadow:none}
.f.nv .cap b,.f.nv .hk b{font-weight:800;color:#FCBA30;background:none;padding:0}
.f.nv .cap .cs{display:block;margin-top:1.481cqw;font:700 4.074cqw/1.25 Montserrat,Arial,sans-serif;color:#C9D6E5}
.f.nv .srcl{left:10%;right:10%;text-align:center;font:600 2.593cqw/1.4 Montserrat,Arial,sans-serif;color:#C9D6E5;letter-spacing:.01em}
.f.nv .ttl{position:absolute;left:10%;right:10%;text-align:center;font:800 6.667cqw/1.15 Montserrat,Arial,sans-serif;letter-spacing:-.01em;color:#FFFFFF;white-space:nowrap}
.f.nv .ttl b{font-weight:800;color:#FCBA30}
.f.nv .cap,.f.nv .hk,.f.nv .srcl,.f.nv .ttl{text-shadow:0 .3cqw 0 rgba(0,24,48,.8),.2cqw .2cqw 0 rgba(0,24,48,.75),-.2cqw .2cqw 0 rgba(0,24,48,.75),.2cqw -.2cqw 0 rgba(0,24,48,.75),-.2cqw -.2cqw 0 rgba(0,24,48,.75)}
.f.nv .arw{position:static;display:inline-block;width:.95em;height:.48em;margin:0 .26em;vertical-align:.12em;overflow:visible;color:#FCBA30}
.f.nv .end.b{top:14.5%}
.f.nv .end{left:10%;right:10%;top:25%;text-align:center;display:grid;gap:3.2cqw;justify-items:center}
.f.nv .end .lgb{width:51.85cqw;aspect-ratio:1000/182;background:var(--lgW) center/contain no-repeat;margin-bottom:2.4cqw}
.f.nv .end b{font:800 7.037cqw/1.18 Montserrat,Arial,sans-serif;text-wrap:balance}
.f.nv .end b .g{color:#FCBA30}
.f.nv .end .es{font:600 3.704cqw/1.3 Montserrat,Arial,sans-serif;color:#C9D6E5}
.f.nv .endurl{position:absolute;left:10%;right:10%;bottom:25.625%;text-align:center;line-height:0}
.f.nv .endurl em{display:inline-block;font:700 3.704cqw/1 Montserrat,Arial,sans-serif;color:#00274C;background:#FCBA30;font-style:normal;border:.32cqw solid #FCBA30;border-radius:99cqw;padding:1.7cqw 4.4cqw}
.stk{display:grid;gap:16px;margin-top:16px}
.stk article{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.stk ol{margin:8px 0;padding-left:20px;display:grid;gap:4px;font-size:14px}
.stk .vd{font-size:14px;border-left:3px solid var(--gold);padding:6px 10px;background:var(--soft);border-radius:0 6px 6px 0}
.src{font-size:12px;font-weight:700;border-radius:5px;padding:1px 6px;background:var(--soft);border:1px solid var(--line);margin-right:6px}
"""

DEFS4 = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<linearGradient id="gDawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14325E"/><stop offset=".22" stop-color="#2B4D80"/><stop offset=".33" stop-color="#8A7FA0"/><stop offset=".39" stop-color="#F0AE86"/><stop offset=".43" stop-color="#F8D3A0"/></linearGradient>
<linearGradient id="gDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FBCE6"/><stop offset=".45" stop-color="#D9E9F6"/></linearGradient>
<linearGradient id="gField" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFE0A0"/><stop offset=".18" stop-color="#9CCB5A"/><stop offset="1" stop-color="#6E9F3E"/></linearGradient>
<linearGradient id="gRoad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9B4BF"/><stop offset=".08" stop-color="#7E8791"/><stop offset="1" stop-color="#4C545E"/></linearGradient>
<linearGradient id="gSky3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3FB2EA"/><stop offset=".34" stop-color="#62C4F0"/><stop offset=".45" stop-color="#BDE6F7"/></linearGradient>
<linearGradient id="gBotScrim3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#001830" stop-opacity="0"/><stop offset=".3" stop-color="#001830" stop-opacity=".5"/><stop offset=".72" stop-color="#001830" stop-opacity=".55"/><stop offset="1" stop-color="#001830" stop-opacity="0"/></linearGradient>
<linearGradient id="gBPBlue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D3A6B"/><stop offset=".45" stop-color="#00274C"/><stop offset="1" stop-color="#001A36"/></linearGradient>
<linearGradient id="gBPFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D3A6B" stop-opacity="0"/><stop offset="0.033" stop-color="#0D3A6B" stop-opacity="0"/><stop offset="0.1" stop-color="#0D3A6B" stop-opacity="0.1"/><stop offset="0.167" stop-color="#0D3A6B" stop-opacity="0.28"/><stop offset="0.233" stop-color="#0D3A6B" stop-opacity="0.52"/><stop offset="0.283" stop-color="#0D3A6B" stop-opacity="0.74"/><stop offset="0.325" stop-color="#0D3A6B" stop-opacity="0.9"/><stop offset="0.358" stop-color="#0D3A6B" stop-opacity="1"/><stop offset=".65" stop-color="#00274C"/><stop offset="1" stop-color="#001A36"/></linearGradient>
<linearGradient id="gWinSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFD9F0"/><stop offset=".55" stop-color="#EAF2F8"/></linearGradient>
<linearGradient id="gMorn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFDAF2"/><stop offset=".55" stop-color="#E6F0F8"/><stop offset="1" stop-color="#FFF5E2"/></linearGradient>
<linearGradient id="gTopScrim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#001830" stop-opacity=".45"/><stop offset="1" stop-color="#001830" stop-opacity="0"/></linearGradient>
<linearGradient id="gBotScrim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#001830" stop-opacity="0"/><stop offset=".22" stop-color="#001830" stop-opacity=".5"/><stop offset="1" stop-color="#001830" stop-opacity=".62"/></linearGradient>
<radialGradient id="gNavy" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#0D3A6B"/><stop offset=".55" stop-color="#00274C"/><stop offset="1" stop-color="#001A36"/></radialGradient>
</defs></svg>"""


def frame_div(fr):
    return f'<div class="f nv" role="img" aria-label="Frame {fr["n"]}, {fr["t"]}">{fr["f"]()}</div>'


def srt():
    """The voiceover as an SRT file, one cue per line, on the shot times."""
    def ts(s):
        ms = int(round(s * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out, t = [], 0.0
    for i, (fr, (_, line)) in enumerate(zip(FRAMES, VO), 1):
        out.append(f"{i}\n{ts(t)} --> {ts(t + fr['d'])}\n{line}\n")
        t += fr["d"]
    return "\n".join(out)


def build():
    lg = dict(W=b64("assets/logo-white.png"), N=b64("assets/logo-navy.png"))
    total = sum(fr["d"] for fr in FRAMES)
    vec = sum(fr["d"] for fr in FRAMES if fr["k"] == "v")
    words = spoken_words()
    secs = round(words / 145 * 60)
    e = html.escape

    dec_html = "".join(f'<li><b>{e(h)}</b>{e(t)}</li>' for h, t in DECISIONS)
    tl = "".join(f'<i class="{"v" if fr["k"] == "v" else "s"}" style="width:{fr["d"] / total * 100:.3f}%" title="Shot {fr["n"]}, {fr["t"]}">{fr["n"]}</i>' for fr in FRAMES)

    def screen_text(fr):
        """Every line of text a frame shows, page by page, with its gold words marked."""
        a, b = (float(x) for x in re.findall(r"[\d.]+", fr["t"])[:2])
        rows = []
        for s0, s1, text, mark in CAPTIONS:
            if not a <= float(s0) < b:
                continue
            text = text.replace("Above the stopwatch: ", "")
            main, _, sub = text.partition(" / ")
            h = e(main)
            if mark:
                h = h.replace(e(mark), f"<mark>{e(mark)}</mark>", 1)
            if sub:
                h += f' <small>{e(sub)}</small>'
            rows.append(f'<span><i>{float(s0):g} s</i><span>{h}</span></span>')
        if str(fr["n"]).startswith("7"):
            rows.append('<span><i></i><span><small>Some states and districts do.</small></span></span><span><i></i><span><mark>busplanner.com</mark></span></span>')
        return '<dt>Text on screen</dt><dd class="ost">' + "".join(rows) + '</dd>'

    cards = []
    for fr in FRAMES:
        kind = ("Vector", "var(--vec)") if fr["k"] == "v" else ("Stock footage", "var(--stk)")
        note = f'<div class="flag">{e(fr["note"])}</div>' if fr.get("note") else ""
        cards.append(
            f'<article class="card"><div class="hd">Shot {fr["n"]}&nbsp; {fr["t"]} <span class="chip{" v" if fr["k"] == "v" else ""}" style="--c:{kind[1]}">{kind[0]}</span></div>'
            f'{frame_div(fr)}<dl>{screen_text(fr)}<dt>Voiceover</dt><dd class="vo">{e(fr["vo"])}</dd><dt>On screen</dt><dd>{e(fr["on"])}</dd>'
            f'<dt>Motion</dt><dd>{e(fr["mo"])}</dd></dl>{note}</article>')
        if fr is FRAMES[-1]:   # the second end card concept sits beside the first
            fr = FR7B
            cards.append(
                f'<article class="card"><div class="hd">Shot {fr["n"]}&nbsp; {fr["t"]} <span class="chip v" style="--c:var(--vec)">Vector</span></div>'
                f'{frame_div(fr)}<dl>{screen_text(fr)}<dt>Voiceover</dt><dd class="vo">{e(fr["vo"])}</dd><dt>On screen</dt><dd>{e(fr["on"])}</dd>'
                f'<dt>Motion</dt><dd>{e(fr["mo"])}</dd></dl><div class="flag">{e(fr["note"])}</div></article>')

    facts = "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td class="st {s}">{e(t)}</td></tr>' for a, b, s, t in FACTS)
    src = "".join(f'<tr><td><b>{e(a)}</b></td><td>{e(b.format(sec=secs))}</td><td>{e(c)}</td></tr>' for a, b, c in SOURCE)

    def item(site, title, author, url):
        t = f'<a href="{e(url)}">{e(title)}</a>' if url else e(title)
        by = f", by {e(author)}" if author else ""
        return f'<li><span class="src">{site}</span>{t}{by}</li>'

    stock = "".join(f'<article><h3>{e(h)}</h3><ol>{"".join(item(*i) for i in items)}</ol><div class="vd">{e(v)}</div></article>' for h, items, v in STOCK)

    def marked(text, m):
        t = e(text)
        return t.replace(e(m), f"<mark>{e(m)}</mark>", 1) if m else t

    caps = "".join(f'<tr><td>{a} to {b} s</td><td>{marked(t, m)}</td></tr>' for a, b, t, m in CAPTIONS)
    vo_rows = "".join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a, b in VO)
    vo_text = "\n".join(b for _, b in VO)
    chg = "".join(f'<div><b>{e(a)}</b>{e(b)}</div>' for a, b in CHANGES)
    post_cap = ("How long is your kid on the bus? There’s no national limit on how long a student can ride the school bus. In one study, kids who rode over an hour had "
                "a 12% absence rate. Does your district set its own limit? Sources: Cordes et al., via Education Week, 2022; research supported by the Institute of Education Sciences.")
    tags = "#StudentTransportation #K12 #SchoolBus"
    ticks = "".join(f"<span>{v}</span>" for v in ["0 s", "10", "20", "30", "39 s"])

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How long is your kid on the bus? Storyboard</title>
<meta name="claude:search" content="A storyboard for a 39-second vertical explainer on school bus ride times and absenteeism for parents and school boards. Seven 9:16 frames in a navy look with one stopwatch overlay as the thread, four stock footage shots drawn as stand-ins and three vector frames, each with its voiceover, on-screen text and motion, plus a fact check against two BusPlanner blog posts, an Envato and Freepik stock shortlist, caption pages and an SRT file. Also called a shot list or animatic plan.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>:root{{--lgW:url(data:image/png;base64,{lg['W']});--lgN:url(data:image/png;base64,{lg['N']})}}{v3.CSS}{CSS4}</style>
</head>
<body>
{DEFS4.replace("</defs>", v3.side_symbol() + v3.front_symbol() + "</defs>")}
<header class="band"><div class="wrap top">
<div>
<div class="hlogo" role="img" aria-label="BusPlanner"></div>
<span class="status">Storyboard, round 1</span>
<h1>How long is your kid on the bus?</h1>
<div class="meta">Storyboard for video 4 · Research explainer for parents and school boards · 9:16 · 39 s · YouTube Shorts and LinkedIn</div>
<p>Seven frames, one per shot, drawn on the 1080 × 1920 Shorts grid in video 1’s navy look. One stopwatch sits at the top centre of every shot but the end card, so it reads as the thread. Every number was checked against the two BusPlanner posts. The four stock shots are drawn stand-ins until clips are picked: the shortlist is under What to source. Nothing has been downloaded, generated or spent.</p>
<h3 style="color:#fff">Open before the build</h3>
<ul class="dec">{dec_html}</ul>
</div>
<figure class="hero" style="margin:0">{frame_div(FRAMES[0])}<figcaption>Frame 0: the whole hook, before anything moves</figcaption></figure>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#mix">Mix</a><a href="#frames">Frames</a><a href="#changes">Changes from the script</a><a href="#facts">Fact check</a><a href="#source">What to source</a><a href="#script">Script and captions</a><a href="#build">Build notes</a></nav>

<section class="band" id="mix"><div class="wrap">
<h2>Stock {total - vec:.0f} s, vector {vec:.1f} s: close to the plan’s 55 / 45 split</h2>
<p class="lede">Seven shots. Stock carries the ride, vector carries the research and the route map.</p>
<div class="tl" role="img" aria-label="Timeline of seven shots, stock in blue, vector in navy">{tl}</div>
<div class="ticks">{ticks}</div>
<div class="split"><span style="--c:var(--stk)">Stock footage {total - vec:.0f} s ({(total - vec) / total * 100:.0f}%)</span><span style="--c:var(--vec)">Vector {vec:.1f} s ({vec / total * 100:.0f}%)</span></div>
</div></section>

<section class="band alt" id="frames"><div class="wrap">
<h2>Seven frames, one per shot</h2>
<p class="lede">Each frame shows the moment the shot settles, with the caption page on screen then. Shot 7 has two end card concepts side by side to choose from.</p>
<ul class="rules">
<li><b>The stopwatch.</b> One design throughout, top centre, from y 346 to 628: a white dial, navy ticks, a gold arc for the minutes gone and a navy readout. It runs, races to 60:00, rewinds to 45:00 and 30:00, then climbs again. It is clear of the logo by 81 px and of every caption.</li>
<li><b>Placement.</b> Logo top left at y 200 to 265; the stopwatch; the picture from about y 680 to 1180; one caption, ending at y 1428. Text stays inside x 108 to 972, clear of the Shorts buttons and title.</li>
<li><b>Hierarchy.</b> The picture first, the caption second. Sources are credited in the post text, not on screen (round 7). Key words in gold, as in video 1.</li>
<li><b>Over footage.</b> White type with a hard navy outline, no blur, over light scrims: 0.45 at the top, 0.62 at the bottom.</li>
<li><b>Motion.</b> Text appears by opacity and moves 16 px at most; the stopwatch, the calendar marks and the route carry the motion.</li>
<li><b>No children’s faces.</b> Backs, silhouettes and hands only, in stock and in drawings.</li>
</ul>
<div class="grid">{''.join(cards)}</div>
</div></section>

<section class="band" id="changes"><div class="wrap">
<h2>What changed from the script, and why</h2>
<p class="lede">The story, order and numbers are the script’s. These are the only changes.</p>
<div class="chg">{chg}</div>
</div></section>

<section class="band alt" id="facts"><div class="wrap">
<h2>Every number matches the posts</h2>
<p class="lede">Sources: <a href="{RIDE}">“How to evaluate ride times”</a> and <a href="{ROUTER}">“6 things every router should know”</a> on busplanner.com, read December 18, 2026.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>In the video</th><th>What the post says</th><th>Status</th></tr></thead><tbody>{facts}</tbody></table></div>
</div></section>

<section class="band" id="source"><div class="wrap">
<h2>What to source before the build</h2>
<p class="lede">Claude searched Envato through its connector and Freepik through Magnific. Nothing was previewed, downloaded or licensed: a person previews each clip for faces and lettering, then downloads and registers it.</p>
<div class="stk">{stock}</div>
<h3 style="margin-top:24px">Also needed</h3>
<div class="scrollx"><table class="stack"><thead><tr><th>Item</th><th>What it needs</th><th>Who</th></tr></thead><tbody>{src}</tbody></table></div>
</div></section>

<section class="band alt" id="script"><div class="wrap two">
<div>
<h2>Voiceover</h2>
<p class="lede">Seven lines, {words} spoken words, about {secs} s at a calm pace.</p>
<button class="copy" id="copyVo" type="button">Copy voiceover</button>
<div class="scrollx"><table class="vo" style="margin-top:12px"><tbody>{vo_rows}</tbody></table></div>
<h3 style="margin-top:22px">Post caption</h3>
<div class="box"><p id="postCap">{e(post_cap)}</p><p>{tags}</p></div>
<button class="copy" id="copyCap" type="button">Copy post caption</button>
<button class="copy" id="copySrt" type="button" style="margin-left:8px">Copy captions file (SRT)</button>
</div>
<div>
<h2>On-screen pages</h2>
<p class="lede">Eleven pages, each two lines at most besides the hook, the marked words in gold.</p>
<div class="scrollx"><table><thead><tr><th>Time</th><th>Page</th></tr></thead><tbody>{caps}</tbody></table></div>
</div>
</div></section>

<section class="band" id="build"><div class="wrap">
<h2>Build notes</h2>
<ul class="notes">
<li>Built in Remotion at 1080 × 1920, 30 fps, like the launch film: one component for the stopwatch, reused in every shot, and one per vector scene. Stock clips conformed to 9:16 with <code>prep_clip.py</code>.</li>
<li>Every cut lands on a beat of a 120 BPM bed: 0, 5, 8, 17, 23, 28 and 33.5 s; 39 s in all.</li>
<li>No sound effects: the stopwatch has no tick and no chime.</li>
<li>Captions at line height 1.15, as in video 1. A picture stays above y 1198 over a two-line page, 64 px clear of the caption.</li>
<li>The voice leads; the music sits about 18 dB under it; the mix lands at -14 LUFS.</li>
<li>Any generated clip is marked AI in the episode file, and a person ticks YouTube’s altered or synthetic content box at upload.</li>
<li>Next step, once you approve this: a low-res animatic (540 × 960) with the drawn stand-ins, so the pacing can be judged in motion.</li>
</ul>
<footer>Storyboard for video 4. Scenes and stock stand-ins are drawn illustrations. The BusPlanner logo is from busplanner.com. Facts are checked against the posts linked in the fact check.</footer>
</div></section>
<script>
{{
const vo={json.dumps(vo_text)};
const srt={json.dumps(srt())};
const cap=document.getElementById('postCap').textContent+'\\n\\n{tags}';
function wire(id,text,label){{const b=document.getElementById(id);if(!b)return;b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(text);b.textContent='Copied';}}catch(e){{b.textContent='Copy blocked: select the text';}}setTimeout(()=>{{b.textContent=label}},1800);}});}}
wire('copyVo',vo,'Copy voiceover');
wire('copyCap',cap,'Copy post caption');
wire('copySrt',srt,'Copy captions file (SRT)');
}}
</script>
</body>
</html>
"""
    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    with open(os.path.join(HERE, "voiceover.srt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(srt())
    print(f"wrote {out}: {len(doc) / 1024:.0f} KB; spoken words {words}, about {secs} s at 145 wpm; vector {vec:.1f} s of {total:.1f} s")


if __name__ == "__main__":
    build()
