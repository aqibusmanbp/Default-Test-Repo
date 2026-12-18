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
    if frac > 0:
        cap = "butt" if frac >= 1 else "round"
        o.append(f'<circle data-k="arc" cx="{cx}" cy="{cy}" r="{tr}" fill="none" stroke="{GOLD}" stroke-width="12" stroke-linecap="{cap}" '
                 f'stroke-dasharray="{circ * min(frac, 1):.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})"/>')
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
    y = cap_top(lines, sub) - GAP - 28 * 1.25 * src_lines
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
    g, w = 1110, 360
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


def bus_window():
    """Shot 2 (round 3): from behind, a child's silhouette at a bus window, fields streaming past.
    Ribbed walls with rivets, a split window with latches, the seat's grab bar and stitching."""
    o = ['<rect width="1080" height="1920" fill="#1B355A"/>',
         '<path d="M0 0H1080V300Q540 250 0 300Z" fill="#284A75"/><path d="M0 300Q540 250 1080 300" fill="none" stroke="#33598A" stroke-width="10"/>',
         '<rect x="0" y="640" width="1080" height="520" fill="#24456E"/>']
    for x in (60, 1020):   # wall ribs and rivets
        o.append(f'<rect x="{x - 10}" y="300" width="20" height="900" fill="#1F3D63"/>')
    for y in range(660, 1150, 40):
        o.append(f'<circle cx="92" cy="{y}" r="4" fill="#33598A"/><circle cx="988" cy="{y}" r="4" fill="#33598A"/>')
    wx, wy, ww, wh = 120, 680, 840, 440
    o.append(f'<clipPath id="cWin"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="34"/></clipPath>')
    o.append(f'<g clip-path="url(#cWin)"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#gWinSky)"/>'
             '<circle cx="820" cy="780" r="46" fill="#FFF3D6"/>'
             f'<path d="M{wx} 860Q260 800 420 850T760 830T{wx + ww} 840V{wy + wh}H{wx}Z" fill="#B9CFB0"/>'
             f'<path d="M{wx} 880Q300 850 520 872T{wx + ww} 866V{wy + wh}H{wx}Z" fill="#A9C49A"/>'
             f'<path d="M{wx} 930H{wx + ww}V{wy + wh}H{wx}Z" fill="#8FB07E"/>'
             f'<path d="M{wx} 1010H{wx + ww}V{wy + wh}H{wx}Z" fill="#7C9F6C"/>')
    for x in (200, 250, 300, 640, 700, 900):
        o.append(tree(x, 878, 54, 20, "#93AF85", "#82A075", "#A9C49A", "#6E7F66"))
    for y, x0, x1 in [(950, 180, 560), (976, 620, 940), (1036, 150, 500), (1066, 560, 930), (1098, 200, 700)]:
        o.append(f'<path d="M{x0} {y}H{x1}" stroke="#D8E6CC" stroke-width="6" stroke-linecap="round" stroke-opacity=".75"/>')
    for k in range(6):   # fence posts smeared by speed
        x = 160 + k * 150
        o.append(f'<rect x="{x}" y="1000" width="36" height="50" fill="#6B5B4A" fill-opacity=".55"/><rect x="{x}" y="1012" width="120" height="6" fill="#6B5B4A" fill-opacity=".35"/>')
    o.append('</g>')
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="34" fill="none" stroke="#C8D3DF" stroke-width="20"/>'
             f'<rect x="{wx}" y="800" width="{ww}" height="18" fill="#C8D3DF"/><rect x="531" y="{wy}" width="18" height="{wh}" fill="#C8D3DF"/>'
             f'<rect x="{wx}" y="818" width="{ww}" height="5" fill="#A9B8C9"/>')
    for x in (300, 760):   # window latches
        o.append(f'<rect x="{x - 22}" y="792" width="44" height="22" rx="6" fill="#9DAFC3"/><rect x="{x - 10}" y="784" width="20" height="10" rx="3" fill="#7F93AB"/>')
    # the child: head and shoulders, two tones, a hood at the collar
    o.append('<g transform="translate(0 46)">'
             '<path d="M410 1120Q410 1004 530 992Q561 988 592 992Q712 1004 712 1120Z" fill="#0E1E33"/>'
             '<path d="M470 1010Q561 1048 652 1010Q640 1060 561 1066Q482 1060 470 1010Z" fill="#16294A"/>'
             '<rect x="538" y="950" width="46" height="56" rx="16" fill="#0E1E33"/>'
             '<ellipse cx="561" cy="906" rx="70" ry="76" fill="#0E1E33"/>'
             '<path d="M496 866Q516 812 570 818Q626 826 636 884" fill="none" stroke="#1C3352" stroke-width="10" stroke-linecap="round"/>'
             '<path d="M628 904Q640 916 632 932" fill="none" stroke="#1C3352" stroke-width="8" stroke-linecap="round"/></g>')
    # the seat back in the foreground: grab bar, piping and stitching
    o.append('<path d="M60 1920V1220Q60 1140 150 1140H930Q1020 1140 1020 1220V1920Z" fill="#2B5C8F"/>'
             '<path d="M60 1220Q60 1140 150 1140H930Q1020 1140 1020 1220" fill="none" stroke="#3A70A8" stroke-width="14"/>'
             '<rect x="150" y="1112" width="780" height="22" rx="11" fill="#C8D3DF"/><rect x="150" y="1112" width="780" height="7" rx="3.5" fill="#E6EDF4"/>'
             '<rect x="170" y="1132" width="16" height="30" fill="#9DAFC3"/><rect x="894" y="1132" width="16" height="30" fill="#9DAFC3"/>'
             '<path d="M120 1280H960" stroke="#24507D" stroke-width="6"/>'
             '<path d="M130 1300H950" stroke="#3A70A8" stroke-width="3" stroke-dasharray="14 10"/>'
             '<path d="M1040 1920V1320Q1040 1270 1080 1262V1920Z" fill="#244F7C"/>')
    return "".join(o)


def windshield():
    """Shot 3 (round 3): the road through the windshield, in time-lapse. Layered land, poles,
    a visor, a mirror, wipers and a dash with the wheel's rim; no readable instruments."""
    H = 860
    o = ['<rect width="1080" height="1920" fill="url(#gDay)"/>',
         '<circle cx="250" cy="720" r="40" fill="#FFF7DD"/>',
         f'<path d="M0 {H - 50}Q200 {H - 100} 420 {H - 56}T860 {H - 70}T1080 {H - 60}V{H}H0Z" fill="#B8CBDD"/>',
         tree_line(H, "#7E9F70", [20, 80, 140, 190, 860, 920, 980, 1050], [20, 26, 18, 24, 22, 28, 20, 26]),
         f'<rect y="{H}" width="1080" height="{1920 - H}" fill="#8FB07E"/>']
    for k in range(-8, 9):
        if k == 0:
            continue
        x0, x1 = 540 + k * 150, 540 + (k + (1 if k > 0 else -1)) * 150
        o.append(f'<polygon points="540,{H} 540,{H} {x0 * 1.6 - 324:.0f},1300 {(x0 + x1) / 2 * 1.6 - 324:.0f},1300" fill="{"#97B886" if k % 2 else "#88A977"}"/>')
    o.append(f'<polygon points="528,{H} 552,{H} 1120,1300 -40,1300" fill="#5E6B78"/>'
             f'<polygon points="528,{H} 531,{H} 10,1300 -30,1300" fill="#E8E4DA"/><polygon points="549,{H} 552,{H} 1110,1300 1070,1300" fill="#E8E4DA"/>')
    for k in range(5):
        y0 = H + 16 + k * k * 22
        y1 = y0 + 12 + k * 10
        o.append(f'<polygon points="{539 - k:.0f},{y0} {541 + k:.0f},{y0} {542 + k * 3:.0f},{y1} {538 - k * 3:.0f},{y1}" fill="#F2D27A"/>')
    o.append(poles(1, H, n=6, col="#5D6E5A"))
    for y, x0, x1 in [(1010, 40, 300), (1060, 760, 1060), (1120, 0, 230), (1180, 850, 1080)]:   # time-lapse streaks on the verges
        o.append(f'<path d="M{x0} {y}L{x1} {y - 40}" stroke="#E6EEDC" stroke-width="5" stroke-linecap="round" stroke-opacity=".6"/>')
    # the cab: header and visor, mirror, two panes split by the centre post, pillars, wipers and dash
    o.append('<path d="M0 0H1080V660Q540 610 0 660Z" fill="#1A2433"/>'
             '<path d="M130 636Q330 618 470 614V686Q330 690 150 708Z" fill="#283548"/>'
             '<rect x="490" y="640" width="100" height="44" rx="12" fill="#2C3A4E"/><rect x="498" y="648" width="84" height="28" rx="8" fill="#A9BCCF"/>'
             '<path d="M0 0H170L120 1300H0Z" fill="#1A2433"/><path d="M1080 0H910L960 1300H1080Z" fill="#1A2433"/>'
             '<path d="M530 640H550L556 1180H524Z" fill="#1A2433"/>'
             '<path d="M190 1150L470 1112" stroke="#111A26" stroke-width="10" stroke-linecap="round"/><path d="M610 1112L890 1150" stroke="#111A26" stroke-width="10" stroke-linecap="round"/>'
             '<path d="M0 1160Q540 1110 1080 1160V1920H0Z" fill="#1C2635"/>'
             '<path d="M0 1160Q540 1110 1080 1160" fill="none" stroke="#2C3A4E" stroke-width="10"/>'
             '<path d="M120 1250Q120 1200 200 1200H420Q500 1200 500 1250Z" fill="#253246"/>'
             '<circle cx="230" cy="1236" r="22" fill="#1A2433"/><circle cx="310" cy="1236" r="22" fill="#1A2433"/><circle cx="390" cy="1236" r="22" fill="#1A2433"/>'
             '<path d="M40 1520Q300 1290 560 1520" fill="none" stroke="#111A26" stroke-width="34" stroke-linecap="round"/>')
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
        o.append(kid_back(cx, base, h, sh, pk, hr))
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
    for px, py in [(450, 1060), (640, 1060), (270, 930), (450, 790)]:
        o.append(f'<circle cx="{px}" cy="{py}" r="15" fill="#FFFFFF" stroke="{NAVY}" stroke-width="6"/>')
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
    body = dawn_road() + scrims() + stopwatch("00:00", 0)
    return (frame_svg(body) + logo()
            + '<div class="hk"><span><b>No Federal Limit</b></span><span>on How Long Your</span><span>Kid Rides the Bus.</span></div>'
            + standin())


def f02():
    body = bus_window() + scrims() + stopwatch("24:00", 0.4)
    return frame_svg(body) + logo() + cap("How long is your kid <b>on the bus?</b>", 2) + standin()


def f03():
    body = windshield() + scrims() + stopwatch("60:00", 1)
    return (frame_svg(body) + logo() + source_line("Study by Sarah A. Cordes et al., via Education Week, 2022", 2)
            + cap("Rides over an hour: <b>12% absenteeism</b>", 2) + standin())


def f04():
    # round 2: the stopwatch is the only picture, moved down and enlarged; no calendar
    hero = f'<g transform="translate(540 836) scale(1.7) translate(-540 -500)">{stopwatch("45:00", 0.75)}</g>'
    body = navy_field(836) + hero
    return (frame_svg(body) + logo() + source_line("Research supported by the Institute of Education Sciences", 2, sub=True)
            + cap('Higher <b>chronic absenteeism</b>', 2, sub="among district-choice students"))


def f05():
    body = school_arrival() + scrims() + stopwatch("30:00", 0.5, goal=0.5)
    return frame_svg(body) + logo() + cap("Goal: average rides <b>under 30&nbsp;minutes</b>.", 2) + standin()


def f06():
    body = navy_field() + route_merge() + stopwatch("50:00", 50 / 60)
    return frame_svg(body) + logo() + cap("Merged in a <b>driver shortage</b>.", 2)


def f07():
    o = ['<rect width="1080" height="1920" fill="url(#gNavy)"/>']
    for rr, a in [(260, .10), (420, .07), (600, .05), (800, .04)]:
        o.append(f'<circle cx="540" cy="780" r="{rr}" fill="none" stroke="#7FB3E6" stroke-opacity="{a}" stroke-width="3"/>')
    # round 3: the bus drives on along a gold line that turns into a dashed route ahead of it
    # round 4: the pill sits at the bottom, ending on the caption line (y 1428); the bus rides 64 px above it
    g, x, w = 1278, 470, 440
    o.append(f'<rect x="{x + 20}" y="{g}" width="{1080 - x}" height="10" fill="{GOLD}"/>'
             f'<path d="M{x - 10} {g + 5}H108" stroke="{GOLD}" stroke-width="10" stroke-dasharray="24 16"/>')
    o.append(f'<g data-k="bus">{sbus(x, g, w)}</g>')
    return (frame_svg("".join(o))
            + '<div class="end"><i class="lgb"></i><b>Does Your District Set a <span class="g">Ride&#8209;Time Limit?</span></b>'
              '<span class="es">Some states and districts set their own.</span></div>'
            + '<div class="endurl"><em>busplanner.com</em></div>')


FRAMES = [
    dict(n=1, t="0 to 5 s", d=5, k="s", f=f01,
         vo="There’s no federal limit on how long your kid can ride the bus.",
         on="Stock: a school bus at dawn on a long, empty rural road, coming head on and filling the middle of the frame, headlights on. The stopwatch sits at the top centre at 00:00. The hook is in the caption band in three lines, with “No Federal Limit” in gold.",
         mo="The hook is on screen and still from frame 0, so it reads before anything moves (the script’s “slams in” becomes a cut on the beat). The stopwatch starts running at 0.5 s, its gold arc growing.",
         note="Viewers decide in the first second, so the first frame carries the whole hook. It says “No Federal Limit”, never “No Limit”."),
    dict(n=2, t="5 to 8 s", d=3, k="s", f=f02,
         vo="So how long is your kid on it?",
         on="Stock: from behind, a child’s silhouette at a bus window, fields streaming past. The stopwatch keeps running.",
         mo="Cut on the beat. The clip plays at its own speed; the readout counts up.",
         note="Backs and silhouettes only: no face, no readable lettering. The Envato and Freepik clips found so far show faces, so this shot may need a generated clip (see What to source)."),
    dict(n=3, t="8 to 17 s", d=9, k="s", f=f03,
         vo="In one study, kids riding over an hour had 12% absenteeism, much higher than kids riding 30 minutes or less.",
         on="Stock: the road through the bus windshield in time-lapse. The stopwatch completes its circle at 60:00. Three caption pages: “Rides over an hour: 12% absenteeism”, “Significantly higher than rides of”, “30 minutes or less.” The source line sits above the caption: “Study by Sarah A. Cordes et al., via Education Week, 2022”.",
         mo="The readout races to 60:00 and the arc closes as the first page lands. Each page replaces the last by opacity on a beat, at 11.5 and 14 s.",
         note="The numbers are not rounded: 12%, over an hour, 30 minutes or less."),
    dict(n=4, t="17 to 27.5 s", d=10.5, k="v", f=f04,
         vo="Research supported by the Institute of Education Sciences linked rides over 45 minutes to more chronic absenteeism among district-choice students.",
         on="Navy field, and nothing else in the picture: the stopwatch drops from the top and grows to fill the middle of the frame, rewinding to 45:00. Two caption pages: “Rides over 45 minutes →”, then “Higher chronic absenteeism” with “among district-choice students” under it, while the stopwatch holds at 45:00. Source line: “Research supported by the Institute of Education Sciences”.",
         mo="The stopwatch moves down and scales up in 16 frames as the arc unwinds to three quarters (a shape, no overshoot). Each page appears whole; the qualifier fades in under the second page a beat later and stays.",
         note="“District-choice students” stays on the page with the finding, and 45:00 stays on the stopwatch above it. Round 2, from your note “very cluttered”: the calendar is gone, so the frame holds one picture, the caption and its source."),
    dict(n=5, t="27.5 to 32.5 s", d=5, k="s", f=f05,
         vo="Many transportation leaders aim to keep average rides under 30 minutes.",
         on="Stock: a bus pulled up at a school on a bright morning, students walking in, seen from behind. The stopwatch rewinds to 30:00 and a gold notch marks the half hour.",
         mo="The arc unwinds to the notch. The caption appears whole.",
         note="30 minutes is a goal, not a rule, and the post says “average”, so the caption says “Goal: average rides under 30 minutes.”"),
    dict(n=6, t="32.5 to 38 s", d=5.5, k="v", f=f06,
         vo="Long rides can hide in routes merged during driver shortages and never revisited.",
         on="Navy field. A town map: blocks with house footprints, a wider main road, a park and a creek. Two short routes, light blue and teal, fold into one long, winding gold route through all their stops to the school, with the bus on it, while the stopwatch climbs past 45:00. Two caption pages: “Merged in a driver shortage.”, then “Never revisited.”",
         mo="The two short routes draw on and a bus runs each; then they fade back and the gold route draws through every stop in one line (a shape, 20 frames), one bus riding it. The readout climbs with it.",
         note="The readout climbs for effect; no ride time is claimed for the drawn route."),
    dict(n=7, t="38 to 43.5 s", d=5.5, k="v", f=f07,
         vo="Some states and districts set their own ride-time limits. Does yours?",
         on="End card on navy: the BusPlanner logo, “Does Your District Set a Ride-Time Limit?” with “Ride-Time Limit?” in gold, the small line “Some states and districts set their own.”, Below, your bus in side view on a gold line that turns into a dashed route, as in video 3’s end card. At the bottom, on the caption line, busplanner.com in navy #00274C on a solid gold pill.",
         mo="The stopwatch stops and fades as the logo fades in; the lines appear by opacity; the bus rolls in from the right along the gold line and stops with the dashed route still ahead of it; hold to the end.",
         note="The end card is the only frame without the stopwatch, so the logo leads. No demo ask."),
]

CAPTIONS = [
    ("0.0", "5.0", "No Federal Limit on How Long Your Kid Rides the Bus.", "No Federal Limit"),
    ("5.0", "8.0", "How long is your kid on the bus?", "on the bus?"),
    ("8.0", "11.5", "Rides over an hour: 12% absenteeism", "12% absenteeism"),
    ("11.5", "14.0", "Significantly higher than rides of", ""),
    ("14.0", "17.0", "30 minutes or less.", "30 minutes or less"),
    ("17.0", "21.5", "Rides over 45 minutes →", "45 minutes"),
    ("21.5", "27.5", "Higher chronic absenteeism / among district-choice students", "chronic absenteeism"),
    ("27.5", "32.5", "Goal: average rides under 30 minutes.", "under 30 minutes"),
    ("32.5", "35.5", "Merged in a driver shortage.", "driver shortage"),
    ("35.5", "38.0", "Never revisited.", "Never revisited."),
    ("38.0", "43.5", "Does Your District Set a Ride-Time Limit?", "Ride-Time Limit?"),
]

VO = [
    ("0 to 5 s", "There’s no federal limit on how long your kid can ride the bus."),
    ("5 to 8 s", "So how long is your kid on it?"),
    ("8 to 17 s", "In one study, kids riding over an hour had 12% absenteeism, much higher than kids riding 30 minutes or less."),
    ("17 to 27.5 s", "Research supported by the Institute of Education Sciences linked rides over 45 minutes to more chronic absenteeism among district-choice students."),
    ("27.5 to 32.5 s", "Many transportation leaders aim to keep average rides under 30 minutes."),
    ("32.5 to 38 s", "Long rides can hide in routes merged during driver shortages and never revisited."),
    ("38 to 43.5 s", "Some states and districts set their own ride-time limits. Does yours?"),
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
    ("“No federal limit on how long your kid rides the bus”", "Ride times post, FAQ: “There is no federal law setting a maximum school bus ride time, though some states and districts have their own guidelines.”", "y", "Matches"),
    ("“Some states and districts set their own ride-time limits”", "Same line: “some states and districts have their own guidelines.”", "y", "Matches"),
    ("12% absenteeism for rides over an hour, against rides of 30 minutes or less", "Router post: “students with exceptionally long rides, i.e., more than an hour long, experienced a 12 % absenteeism rate, significantly higher than peers with rides of 30 minutes or less.”", "y", "Matches"),
    ("Source line “Study by Sarah A. Cordes et al., via Education Week, 2022”", "The router post links Education Week, June 2022, “Study links longer school bus rides to chronic absenteeism”: “an absenteeism rate of 12 percent among students with exceptionally long rides—those that are more than an hour long”, against “shorter rides (30 minutes or less)”, said Sarah A. Cordes, of Temple University, “who conducted and co-authored the study with two other researchers”. Data: 120,000 New York City bus riders in grades 3 to 6, 2011 to 2017.", "y", "Matches; the article names Cordes only"),
    ("Rides over 45 minutes, higher chronic absenteeism, district-choice students, IES", "Ride times post: “Research supported by the Institute of Education Sciences found that bus rides over 45 minutes were linked to higher chronic absenteeism among district-choice students.” The IES grant page (principal investigator Amy Ellen Schwartz, Syracuse University): “Bus commutes over 45 minutes are deleterious to student outcomes, increasing chronic absenteeism among students who attend district choice school” (Cordes et al., 2022).", "y", "Matches"),
    ("Two findings, one research team", "Both numbers come from the same New York City work by Cordes, Rick and Schwartz (Temple and Syracuse), funded by the IES grant. The voice’s “In one study” and “Research supported by the Institute of Education Sciences” are both true, but a viewer may hear two separate studies.", "c", "Your call: keep as written, or say it is one team"),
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
    ("Voiceover", "The seven lines below. About {sec} s at a natural pace, which is why the cut runs 43.5 s, not 30.", "A person records it, or makes it in ElevenLabs"),
    ("Stock, shots 1, 2, 3 and 5", "The shortlist above. Native vertical or 4K, no readable district or operator lettering, no recognizable children (backs, silhouettes and hands only), a calm lower third for the caption.", "Claude searched Envato through its connector and Freepik through Magnific; a person previews, downloads and registers each clip"),
    ("Music", "A calm, steady bed, human-made stock, about 18 dB under the voice. No sound effects.", "A person auditions and picks"),
    ("Logos", "The white BusPlanner logo from busplanner.com, in hand.", "Done"),
]

CHANGES = [
    ("43.5 s, not 30", "The script’s 109 spoken words need about 45 s at a calm pace; at 30 s the voice runs at 4 words a second, the speed you asked to slow down in video 1. Every shot keeps its order and words; each is longer. Still well under the 58 s limit."),
    ("One line of text per frame", "As in video 1 and video 3’s round 8: one picture, one caption. The on-screen lines are the script’s; the voice is captioned by an SRT file uploaded to YouTube and LinkedIn, so muted viewers get it without a second block of burned-in text."),
    ("The hook is still, not slammed", "House rule: the hook reads on frame 0 and text never bounces. The punch is the cut and the stopwatch starting."),
    ("“Rides over an hour” on screen", "The script’s “12% absenteeism” alone did not say for whom. The stopwatch shows 60:00, but the caption now says “Rides over an hour”, as the post does."),
    ("“Goal: average rides under 30 minutes.”", "The post says leaders aim to keep average ride times under 30 minutes; the caption keeps “goal” and “average” so it reads as a goal, not a rule. “Many transportation leaders” stays in the voice."),
    ("Long lines become two pages", "At 72 px a caption line holds about 22 characters. Lines that ran to three became two pages on the beat, so every page is two lines at most and nothing shrinks below the house size."),
    ("“Can hide”, not “often hide”", "The post lists merged routes among causes that “can all contribute”; “often” claimed more than it says."),
    ("The end card adds one small line", "“Some states and districts set their own.” keeps the watch-out’s point for muted viewers, who do not hear the voice’s last line."),
]

DECISIONS = [
    ("Voice or music only", "The script has a voiceover; videos 1 and 3 went music only. This board keeps the voice, as written. If you want music only, the captions already carry the story."),
    ("The child at the window (shot 2)", "No licensed clip found shows a child from behind on a school bus. Pick: an empty seat by the window (real stock), or one generated silhouette from Magnific, about 2,800 credits at most for 5 s. Nothing is spent until you say which; a generated clip is marked AI."),
    ("Series look", "This video is in video 1’s navy look, as the script asks (“Navy card”, “logo on navy”). Video 3 stays light."),
    ("One team, two findings", "The 12% and the 45-minute findings are from the same research team (Cordes, Rick and Schwartz, New York City data). Keep the voice as written, or make shot 4 say “The same team, with support from the Institute of Education Sciences, linked rides over 45 minutes …”."),
]


CSS4 = r"""
.f.nv{background:#00274C;color:#FFFFFF}
.f .lg.w{left:10%;top:10.4167%;width:33.333cqw;aspect-ratio:1000/182;background:var(--lgW) left top/contain no-repeat}
.f.nv .cap,.f.nv .hk{left:10%;right:10%;bottom:25.625%;text-align:center;font:800 6.667cqw/1.15 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance;color:#FFFFFF}
.f.nv .hk{font-size:6.667cqw;line-height:1.15}
.f.nv .hk span{display:block}
.f.nv .cap b,.f.nv .hk b{font-weight:800;color:#FCBA30;background:none;padding:0}
.f.nv .cap .cs{display:block;margin-top:1.481cqw;font:700 4.074cqw/1.25 Montserrat,Arial,sans-serif;color:#C9D6E5}
.f.nv .srcl{left:10%;right:10%;text-align:center;font:600 2.593cqw/1.25 Montserrat,Arial,sans-serif;color:#C9D6E5;letter-spacing:.01em}
.f.nv .cap,.f.nv .hk,.f.nv .srcl{text-shadow:0 .3cqw 0 rgba(0,24,48,.8),.2cqw .2cqw 0 rgba(0,24,48,.75),-.2cqw .2cqw 0 rgba(0,24,48,.75),.2cqw -.2cqw 0 rgba(0,24,48,.75),-.2cqw -.2cqw 0 rgba(0,24,48,.75)}
.f.nv .arw{position:static;display:inline-block;width:.95em;height:.48em;margin:0 .26em;vertical-align:.12em;overflow:visible;color:#FCBA30}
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

    cards = []
    for fr in FRAMES:
        kind = ("Vector", "var(--vec)") if fr["k"] == "v" else ("Stock footage", "var(--stk)")
        note = f'<div class="flag">{e(fr["note"])}</div>' if fr.get("note") else ""
        cards.append(
            f'<article class="card"><div class="hd">Shot {fr["n"]}&nbsp; {fr["t"]} <span class="chip{" v" if fr["k"] == "v" else ""}" style="--c:{kind[1]}">{kind[0]}</span></div>'
            f'{frame_div(fr)}<dl><dt>Voiceover</dt><dd class="vo">{e(fr["vo"])}</dd><dt>On screen</dt><dd>{e(fr["on"])}</dd>'
            f'<dt>Motion</dt><dd>{e(fr["mo"])}</dd></dl>{note}</article>')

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
    post_cap = ("There’s no federal limit on how long a student can ride the school bus. In one study, rides over an hour came "
                "with a 12% absenteeism rate. Does your district set its own limit?")
    tags = "#StudentTransportation #K12 #SchoolBus"
    ticks = "".join(f"<span>{v}</span>" for v in ["0 s", "11", "22", "33", "43.5 s"])

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How long is your kid on the bus? Storyboard</title>
<meta name="claude:search" content="A storyboard for a 43-second vertical explainer on school bus ride times and absenteeism for parents and school boards. Seven 9:16 frames in a navy look with one stopwatch overlay as the thread, four stock footage shots drawn as stand-ins and three vector frames, each with its voiceover, on-screen text and motion, plus a fact check against two BusPlanner blog posts, an Envato and Freepik stock shortlist, caption pages and an SRT file. Also called a shot list or animatic plan.">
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
<div class="meta">Storyboard for video 4 · Research explainer for parents and school boards · 9:16 · 43.5 s with voiceover · YouTube Shorts and LinkedIn</div>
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
<p class="lede">Each frame shows the moment the shot settles, with the caption page on screen then.</p>
<ul class="rules">
<li><b>The stopwatch.</b> One design throughout, top centre, from y 346 to 628: a white dial, navy ticks, a gold arc for the minutes gone and a navy readout. It runs, races to 60:00, rewinds to 45:00 and 30:00, then climbs again. It is clear of the logo by 81 px and of every caption.</li>
<li><b>Placement.</b> Logo top left at y 200 to 265; the stopwatch; the picture from about y 680 to 1180; one caption, ending at y 1428. Text stays inside x 108 to 972, clear of the Shorts buttons and title.</li>
<li><b>Hierarchy.</b> The picture first, the caption second. A source line, small and grey, sits 24 px above the caption it backs. Key words in gold, as in video 1.</li>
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
<li>Every cut lands on a beat of a 120 BPM bed: 0, 5, 8, 17, 27.5, 32.5 and 38 s.</li>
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
