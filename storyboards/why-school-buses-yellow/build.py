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
FLOOR, FLOOR_HI, FLOOR_SH = "#EFDDBB", "#F6EAD3", "#DCC6A0"
B1, B2, B3, B4 = "#E3E9F2", "#D2DCE9", "#C1CFE2", "#AFC0D8"
# 1939: muted, archival
A_FLOOR, A_SH = "#DCCBAC", "#C6B391"
A1, A2, A3 = "#E4DBCB", "#D6CAB5", "#C7B89F"
WOOD_T, WOOD_F, WOOD_L = "#B48E68", "#8F6D4F", "#7C5E44"
RED = "#D64534"


def cq(px):
    """Frame pixels to container-query width units."""
    return f"{px / 10.8:.3f}cqw"


def pct_y(y):
    return f"{y / 19.2:.3f}%"


def pct_x(x):
    return f"{x / 10.8:.3f}%"


# ---------------------------------------------------------------- scenery
def sky(kind="now"):
    return f'<rect width="1080" height="1920" fill="url(#{"gSky" if kind == "now" else "gSkyA"})"/>'


def floor(fy=1150, kind="now"):
    if kind == "now":
        return (f'<rect y="{fy}" width="1080" height="{1920 - fy}" fill="{FLOOR}"/>'
                f'<rect y="{fy}" width="1080" height="44" fill="{FLOOR_HI}"/>')
    return f'<rect y="{fy}" width="1080" height="{1920 - fy}" fill="{A_FLOOR}"/>'


def bushes(fy, items, fill):
    out = [f'<rect x="0" y="{fy - 40}" width="1080" height="40" fill="{fill}"/>']
    for x, r in items:
        out.append(f'<circle cx="{x}" cy="{fy - r * 0.55:.0f}" r="{r}" fill="{fill}"/>')
    return "".join(out)


def lolly(x, fy, r, h, fill, trunk):
    return (f'<rect x="{x - 4}" y="{fy - h}" width="8" height="{h}" fill="{trunk}"/>'
            f'<circle cx="{x}" cy="{fy - h}" r="{r}" fill="{fill}"/>')


def cone(x, fy, w, h, fill, trunk):
    return (f'<rect x="{x - 3}" y="{fy - h * 0.35:.0f}" width="6" height="{h * 0.35:.0f}" fill="{trunk}"/>'
            f'<ellipse cx="{x}" cy="{fy - h * 0.62:.0f}" rx="{w / 2}" ry="{h * 0.45:.0f}" fill="{fill}"/>')


def windows_grid(x0, y0, cols, rows, w, h, gx, gy, fill):
    return "".join(f'<rect x="{x0 + c * (w + gx)}" y="{y0 + r * (h + gy)}" width="{w}" height="{h}" rx="2" fill="{fill}"/>'
                   for r in range(rows) for c in range(cols))


def school(cx, fy, s=1.0, body=B3, win=B1, roof=B4):
    """Soft-blue school, as in references 3 and 7: two wings, a pediment and a clock."""
    g = [f'<g transform="translate({cx} {fy}) scale({s})">']
    g.append(f'<rect x="-300" y="-230" width="190" height="230" fill="{body}"/>')
    g.append(f'<rect x="110" y="-230" width="190" height="230" fill="{body}"/>')
    g.append(f'<rect x="-310" y="-240" width="210" height="14" fill="{roof}"/>')
    g.append(f'<rect x="100" y="-240" width="210" height="14" fill="{roof}"/>')
    g.append(windows_grid(-284, -206, 4, 4, 30, 34, 14, 16, win))
    g.append(windows_grid(126, -206, 4, 4, 30, 34, 14, 16, win))
    g.append(f'<rect x="-120" y="-300" width="240" height="300" fill="{body}"/>')
    g.append(f'<polygon points="-140,-298 0,-372 140,-298" fill="{roof}"/>')
    g.append(f'<circle cx="0" cy="-326" r="22" fill="{win}"/>')
    g.append(f'<path d="M0 -326V-340M0 -326H10" stroke="{roof}" stroke-width="4" stroke-linecap="round"/>')
    g.append(windows_grid(-96, -270, 4, 3, 30, 36, 18, 18, win))
    g.append(f'<rect x="-50" y="-108" width="100" height="108" fill="{roof}"/>')
    g.append(f'<rect x="-36" y="-92" width="30" height="92" fill="{win}"/><rect x="6" y="-92" width="30" height="92" fill="{win}"/>')
    g.append("</g>")
    return "".join(g)


def present_backdrop(fy=1150):
    """Sky, a soft-blue school and bush line, and the beige ground."""
    out = [sky("now")]
    out.append(bushes(fy, [(40, 70), (150, 90), (260, 60), (820, 80), (930, 96), (1050, 70)], B1))
    out.append(school(540, fy, 1.05))
    out.append(cone(130, fy, 70, 180, B3, B4))
    out.append(lolly(960, fy, 46, 120, B3, B4))
    out.append(bushes(fy, [(0, 60), (110, 52), (420, 44), (640, 50), (980, 56), (1080, 60)], B2))
    out.append(floor(fy, "now"))
    return "".join(out)


def oldtown(fy=1150):
    """1930s town in archival tones: gabled houses, a schoolhouse with a belfry."""
    o = []
    for x, w, h in [(-20, 170, 150), (150, 140, 120), (690, 150, 140), (840, 180, 170), (1010, 120, 130)]:
        o.append(f'<rect x="{x}" y="{fy - h}" width="{w}" height="{h}" fill="{A2}"/>')
        o.append(f'<polygon points="{x - 10},{fy - h} {x + w / 2},{fy - h - 60} {x + w + 10},{fy - h}" fill="{A3}"/>')
        o.append(windows_grid(x + 22, fy - h + 26, max(1, (w - 30) // 50), 2, 26, 30, 24, 22, A1))
    # schoolhouse
    sx = 400
    o.append(f'<rect x="{sx}" y="{fy - 180}" width="260" height="180" fill="{A2}"/>')
    o.append(f'<polygon points="{sx - 16},{fy - 180} {sx + 130},{fy - 270} {sx + 276},{fy - 180}" fill="{A3}"/>')
    o.append(f'<rect x="{sx + 108}" y="{fy - 330}" width="44" height="70" fill="{A2}"/>')
    o.append(f'<polygon points="{sx + 100},{fy - 330} {sx + 130},{fy - 362} {sx + 160},{fy - 330}" fill="{A3}"/>')
    o.append(f'<rect x="{sx + 118}" y="{fy - 318}" width="24" height="30" rx="12" fill="{A1}"/>')
    o.append(f'<rect x="{sx + 108}" y="{fy - 96}" width="44" height="96" fill="{A3}"/>')
    o.append(windows_grid(sx + 26, fy - 150, 2, 1, 40, 56, 22, 0, A1))
    o.append(windows_grid(sx + 172, fy - 150, 2, 1, 40, 56, 22, 0, A1))
    o.append(lolly(330, fy, 52, 130, A2, A3))
    o.append(lolly(1040, fy, 40, 110, A2, A3))
    return "".join(o)


# ---------------------------------------------------------------- vehicles
BUS_BODY = "M26 0H652Q670 0 676 16L710 120H772Q794 120 794 142V216Q794 232 778 232H22Q8 232 8 218V18Q8 0 26 0Z"


def wheel(cx, cy, r=56, tire="#1C2A3E", hub="#D2D9E2", inner="#A8B3C2"):
    bolts = "".join(f'<circle cx="{cx + 19 * math.cos(a):.1f}" cy="{cy + 19 * math.sin(a):.1f}" r="3" fill="{inner}"/>'
                    for a in [i * 2 * math.pi / 5 for i in range(5)])
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}"/><circle cx="{cx}" cy="{cy}" r="{r * 0.54:.0f}" fill="{hub}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.22:.0f}" fill="{inner}"/>{bolts}')


def bus_side(x, y, s=1.0, shadow=FLOOR_SH, pax=True):
    """The reference bus (ref 1): a conventional yellow school bus, side view, facing right.
    Local size about 810 x 300; roof at y 0, wheel bottoms at y 294."""
    o = [f'<g transform="translate({x} {y}) scale({s})">']
    if shadow:
        o.append(f'<ellipse cx="400" cy="298" rx="410" ry="13" fill="{shadow}"/>')
    o.append(f'<rect x="-10" y="200" width="30" height="24" rx="5" fill="{NAVY2}"/>')
    o.append(f'<rect x="778" y="200" width="32" height="24" rx="5" fill="{NAVY2}"/>')
    o.append(f'<path d="{BUS_BODY}" fill="{BUS}"/>')
    o.append(f'<path d="M26 0H652Q670 0 676 16L680 28H8V18Q8 0 26 0Z" fill="{BUS_HI}"/>')
    o.append(f'<path d="M8 204H794V216Q794 232 778 232H22Q8 232 8 218Z" fill="{BUS_LO}"/>')
    o.append(f'<rect x="40" y="34" width="550" height="92" rx="10" fill="{NAVY2}"/>')
    for i in range(7):
        wx = 50 + i * 77
        o.append(f'<rect x="{wx}" y="42" width="68" height="76" rx="6" fill="{WIN}"/>')
        o.append(f'<path d="M{wx + 10} 42H{wx + 30}L{wx + 6} 96V54Z" fill="{WIN_HI}"/>')
        if pax and i in (1, 3, 4, 6):
            o.append(f'<circle cx="{wx + 34}" cy="94" r="13" fill="{PAX}"/>'
                     f'<rect x="{wx + 16}" y="106" width="36" height="12" rx="6" fill="{PAX}"/>')
    o.append(f'<rect x="600" y="30" width="54" height="188" rx="6" fill="{NAVY2}"/>')
    for dx in (606, 630):
        o.append(f'<rect x="{dx}" y="38" width="18" height="84" rx="3" fill="{WIN}"/>'
                 f'<rect x="{dx}" y="128" width="18" height="82" rx="3" fill="{WIN}"/>')
    o.append(f'<polygon points="664,30 678,30 703,112 664,112" fill="{WIN}" stroke="{NAVY2}" stroke-width="6" stroke-linejoin="round"/>')
    o.append(f'<circle cx="676" cy="92" r="11" fill="{PAX}"/>')
    rails = [(138, [(8, 598), (654, 794)]), (160, [(8, 598), (654, 794)]), (182, [(8, 598), (654, 794)])]
    for yy, spans in rails:
        for a, b in spans:
            o.append(f'<rect x="{a}" y="{yy - 3}" width="{b - a}" height="6" fill="{NAVY2}"/>')
    o.append(f'<rect x="722" y="126" width="46" height="5" rx="2" fill="{BUS_LO}"/>')
    o.append(f'<rect x="785" y="146" width="9" height="18" rx="3" fill="#FFF4CC"/>')
    o.append(f'<rect x="8" y="34" width="9" height="36" fill="#D9503F"/><rect x="8" y="74" width="9" height="16" fill="#F0902A"/>')
    o.append(f'<rect x="28" y="-7" width="14" height="9" rx="3" fill="#D9503F"/><rect x="632" y="-7" width="14" height="9" rx="3" fill="#F0902A"/>')
    o.append(f'<path d="M710 116L746 64" stroke="{NAVY2}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<rect x="738" y="30" width="18" height="42" rx="6" fill="{NAVY2}"/>')
    o.append(f'<path d="M90 232A70 70 0 0 1 230 232Z" fill="{NAVY2}"/><path d="M620 232A70 70 0 0 1 760 232Z" fill="{NAVY2}"/>')
    o.append(wheel(160, 238) + wheel(690, 238))
    o.append("</g>")
    return "".join(o)


def bus_silhouette(x, y, tone, hole):
    """The same bus as one darker yellow shape, windows cut out (frame 0)."""
    o = [f'<g transform="translate({x} {y})">']
    o.append(f'<rect x="-10" y="200" width="30" height="24" rx="5" fill="{tone}"/><rect x="778" y="200" width="32" height="24" rx="5" fill="{tone}"/>')
    o.append(f'<path d="{BUS_BODY}" fill="{tone}"/>')
    o.append(f'<path d="M710 116L746 64" stroke="{tone}" stroke-width="6" stroke-linecap="round"/><rect x="738" y="30" width="18" height="42" rx="6" fill="{tone}"/>')
    for i in range(7):
        o.append(f'<rect x="{50 + i * 77}" y="42" width="68" height="76" rx="6" fill="{hole}"/>')
    for dx in (606, 630):
        o.append(f'<rect x="{dx}" y="38" width="18" height="84" rx="3" fill="{hole}"/><rect x="{dx}" y="128" width="18" height="82" rx="3" fill="{hole}"/>')
    o.append(f'<polygon points="666,34 676,34 698,108 666,108" fill="{hole}"/>')
    o.append(f'<circle cx="160" cy="238" r="56" fill="{tone}"/><circle cx="690" cy="238" r="56" fill="{tone}"/>')
    o.append(f'<circle cx="160" cy="238" r="26" fill="{hole}"/><circle cx="690" cy="238" r="26" fill="{hole}"/>')
    o.append("</g>")
    return "".join(o)


def bus_front(x, y, s=1.0, shadow="#8C9196", driver=True):
    """Front view of a conventional school bus. Local box 440 x 432."""
    o = [f'<g transform="translate({x} {y}) scale({s})">']
    if shadow:
        o.append(f'<ellipse cx="220" cy="432" rx="236" ry="12" fill="{shadow}"/>')
    # mirrors
    o.append(f'<path d="M40 118L2 150V214M400 118L438 150V214" stroke="{NAVY2}" stroke-width="6" fill="none" stroke-linejoin="round"/>')
    o.append(f'<rect x="-12" y="146" width="26" height="56" rx="9" fill="{NAVY2}"/><rect x="426" y="146" width="26" height="56" rx="9" fill="{NAVY2}"/>')
    o.append(f'<path d="M40 40Q40 0 80 0H360Q400 0 400 40V300H40Z" fill="{BUS}"/>')
    o.append(f'<path d="M40 40Q40 0 80 0H360Q400 0 400 40V50H40Z" fill="{BUS_HI}"/>')
    for cx, c, r in [(80, "#D9503F", 13), (138, "#F0902A", 11), (302, "#F0902A", 11), (360, "#D9503F", 13)]:
        o.append(f'<circle cx="{cx}" cy="26" r="{r + 5}" fill="{NAVY2}"/><circle cx="{cx}" cy="26" r="{r}" fill="{c}"/>')
    o.append(f'<rect x="168" y="14" width="104" height="26" rx="5" fill="{NAVY2}"/>')
    for wx in (56, 226):
        o.append(f'<rect x="{wx}" y="68" width="158" height="146" rx="12" fill="{WIN}" stroke="{NAVY2}" stroke-width="8"/>')
        o.append(f'<path d="M{wx + 16} 76H{wx + 52}L{wx + 10} 150V88Z" fill="{WIN_HI}"/>')
    if driver:
        o.append(f'<circle cx="306" cy="160" r="24" fill="{PAX}"/><rect x="270" y="186" width="72" height="24" rx="12" fill="{PAX}"/>')
    o.append(f'<rect x="40" y="236" width="360" height="7" fill="{NAVY2}"/><rect x="40" y="262" width="360" height="7" fill="{NAVY2}"/>')
    # hood, grille, lights
    o.append(f'<path d="M104 300V268Q104 248 124 248H316Q336 248 336 268V300Z" fill="{BUS_LO}"/>')
    o.append(f'<rect x="104" y="290" width="232" height="84" fill="{BUS}"/>')
    o.append(f'<rect x="172" y="282" width="96" height="84" rx="8" fill="#2B323C"/>')
    for gy in range(296, 360, 13):
        o.append(f'<rect x="182" y="{gy}" width="76" height="5" rx="2" fill="#4A535F"/>')
    o.append(f'<path d="M58 300H112V380H64Q58 380 58 372Z" fill="#232B36"/><path d="M382 300H328V380H376Q382 380 382 372Z" fill="#232B36"/>')
    for hx in (138, 302):
        o.append(f'<circle cx="{hx}" cy="324" r="22" fill="#D8D0B4"/><circle cx="{hx}" cy="324" r="16" fill="#FFF6D2"/>')
    o.append(f'<rect x="50" y="370" width="340" height="30" rx="7" fill="#1E2733"/>')
    o.append(f'<rect x="66" y="388" width="46" height="44" rx="10" fill="#1C2A3E"/><rect x="328" y="388" width="46" height="44" rx="10" fill="#1C2A3E"/>')
    o.append("</g>")
    return "".join(o)


def spoked(cx, cy, r, tire, rim, spoke):
    sp = "".join(f'<path d="M{cx} {cy}L{cx + (r - 8) * math.cos(a):.1f} {cy + (r - 8) * math.sin(a):.1f}" stroke="{spoke}" stroke-width="4"/>'
                 for a in [i * math.pi / 5 for i in range(10)])
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tire}"/><circle cx="{cx}" cy="{cy}" r="{r - 8}" fill="{rim}"/>{sp}'
            f'<circle cx="{cx}" cy="{cy}" r="7" fill="{spoke}"/>')


def school_wagon(x, y, s, body="#8FA68F", dark="#6F876F"):
    """1920s motor school wagon: a wooden body on a truck chassis. Wheel bottoms at y 200."""
    ink = "#4E4740"
    o = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<ellipse cx="180" cy="204" rx="180" ry="9" fill="{A_SH}"/>',
         f'<rect x="30" y="140" width="300" height="10" fill="{ink}"/>',
         f'<rect x="10" y="22" width="222" height="120" rx="6" fill="{body}"/>',
         f'<rect x="0" y="10" width="262" height="16" rx="5" fill="{dark}"/>',
         windows_grid(26, 40, 4, 1, 36, 44, 14, 0, "#E9E3D5"),
         f'<rect x="10" y="100" width="222" height="4" fill="{dark}"/><rect x="10" y="118" width="222" height="4" fill="{dark}"/>',
         f'<rect x="232" y="26" width="6" height="116" fill="{dark}"/><rect x="256" y="26" width="6" height="116" fill="{dark}"/>',
         f'<path d="M262 76H322Q336 76 336 92V142H262Z" fill="{dark}"/>',
         f'<rect x="332" y="70" width="11" height="74" rx="3" fill="#A79D8C"/>',
         f'<path d="M244 152Q290 104 340 152Z" fill="{ink}"/><path d="M34 152Q80 104 128 152Z" fill="{ink}"/>',
         f'<circle cx="342" cy="90" r="9" fill="#EFE8D6" stroke="{ink}" stroke-width="3"/>',
         spoked(80, 166, 34, ink, "#B9AE9B", ink), spoked(292, 166, 34, ink, "#B9AE9B", ink), "</g>"]
    return "".join(o)


def old_bus(x, y, s, body="#B0685B", band="#7E4C43", stripe="#E4D6C2"):
    """1930s bus in a colour of its own. Wheel bottoms at y 200."""
    ink = "#403A35"
    o = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<ellipse cx="195" cy="204" rx="195" ry="9" fill="{A_SH}"/>',
         f'<rect x="320" y="86" width="64" height="74" rx="14" fill="{body}"/>',
         f'<rect x="6" y="6" width="334" height="154" rx="28" fill="{body}"/>',
         f'<rect x="20" y="28" width="292" height="58" rx="8" fill="{band}"/>',
         windows_grid(28, 34, 6, 1, 36, 46, 11, 0, "#E9E3D5"),
         f'<rect x="318" y="30" width="18" height="52" rx="4" fill="#E9E3D5"/>',
         f'<rect x="6" y="112" width="378" height="8" fill="{stripe}"/>',
         f'<path d="M36 160Q82 112 128 160Z" fill="{ink}"/><path d="M272 160Q318 112 364 160Z" fill="{ink}"/>',
         f'<rect x="372" y="146" width="20" height="16" rx="4" fill="{ink}"/>',
         f'<circle cx="378" cy="104" r="9" fill="#EFE8D6" stroke="{ink}" stroke-width="3"/>',
         wheel(82, 168, 32, ink, "#BFB4A2", "#8E8576"), wheel(318, 168, 32, ink, "#BFB4A2", "#8E8576"), "</g>"]
    return "".join(o)


def sedan(x, y, s, body="#7088A6", dark="#5B7190"):
    """1930s sedan with separate fenders and white-wall tyres. Wheel bottoms at y 200."""
    ink = "#3E3A36"
    o = [f'<g transform="translate({x} {y}) scale({s})">',
         f'<ellipse cx="170" cy="204" rx="170" ry="9" fill="{A_SH}"/>',
         f'<path d="M10 150Q10 120 40 116L110 110Q140 60 190 58H230Q262 60 282 108L318 116Q332 120 332 140V160H10Z" fill="{body}"/>',
         f'<path d="M128 108Q150 72 190 70H226Q248 72 264 108Z" fill="#E9E3D5"/><rect x="196" y="68" width="7" height="42" fill="{body}"/>',
         f'<path d="M226 164Q236 112 288 116Q330 120 334 164Z" fill="{dark}"/><path d="M8 164Q12 118 60 116Q106 118 114 164Z" fill="{dark}"/>',
         f'<rect x="104" y="156" width="132" height="8" fill="#4B4F57"/>',
         f'<circle cx="324" cy="120" r="9" fill="#EFE8D6" stroke="{ink}" stroke-width="3"/>',
         f'<circle cx="62" cy="170" r="30" fill="{ink}"/><circle cx="62" cy="170" r="20" fill="#EEE8DB"/><circle cx="62" cy="170" r="11" fill="#8F887C"/>',
         f'<circle cx="282" cy="170" r="30" fill="{ink}"/><circle cx="282" cy="170" r="20" fill="#EEE8DB"/><circle cx="282" cy="170" r="11" fill="#8F887C"/>',
         "</g>"]
    return "".join(o)


# ---------------------------------------------------------------- people
SKIN = ["#E2C4A6", "#C9A283", "#A27A5E", "#D8B596", "#8E6A50"]
HAIR = ["#4A3F36", "#6E6257", "#2F2A26", "#9A8E80"]


def hair(cx, top, kind, col):
    if kind == "short":
        return f'<path d="M{cx - 36} {top + 46}Q{cx - 39} {top + 2} {cx} {top}Q{cx + 39} {top + 2} {cx + 36} {top + 46}Q{cx + 30} {top + 20} {cx + 6} {top + 18}Q{cx - 20} {top + 20} {cx - 36} {top + 46}Z" fill="{col}"/>'
    if kind == "part":
        return f'<path d="M{cx - 36} {top + 48}Q{cx - 40} {top + 2} {cx + 2} {top}Q{cx + 40} {top + 2} {cx + 36} {top + 44}Q{cx + 20} {top + 16} {cx - 14} {top + 22}Q{cx - 28} {top + 28} {cx - 36} {top + 48}Z" fill="{col}"/>'
    if kind == "bald":
        return (f'<path d="M{cx - 35} {top + 54}Q{cx - 37} {top + 28} {cx - 25} {top + 20}L{cx - 23} {top + 44}Z" fill="{col}"/>'
                f'<path d="M{cx + 35} {top + 54}Q{cx + 37} {top + 28} {cx + 25} {top + 20}L{cx + 23} {top + 44}Z" fill="{col}"/>')
    if kind == "cap":
        return (f'<path d="M{cx - 36} {top + 40}Q{cx - 36} {top - 2} {cx} {top - 2}Q{cx + 36} {top - 2} {cx + 36} {top + 40}Z" fill="{col}"/>'
                f'<path d="M{cx - 40} {top + 30}H{cx + 54}Q{cx + 60} {top + 38} {cx + 50} {top + 42}H{cx - 40}Z" fill="{shade(col, 0.8)}"/>'
                f'<rect x="{cx - 8}" y="{top + 12}" width="16" height="10" rx="3" fill="#C9B98F"/>')
    # bob
    return f'<path d="M{cx - 42} {top + 80}Q{cx - 48} {top - 4} {cx} {top - 4}Q{cx + 48} {top - 4} {cx + 42} {top + 80}H{cx + 30}Q{cx + 34} {top + 26} {cx} {top + 22}Q{cx - 34} {top + 26} {cx - 30} {top + 80}Z" fill="{col}"/>'


def person(cx, top, base, suit, skin, hcol, hkind, tie="#8C5A4E", woman=False, glasses=False, hands=True, s=1.0):
    """Upper body seen across a table: head at `top`, torso down to `base`.
    With s, the figure is drawn at that scale, standing on the same `base`."""
    if s != 1.0:
        inner = person(cx, base - (base - top) / s, base, suit, skin, hcol, hkind, tie, woman, glasses, hands)
        return f'<g transform="translate({cx} {base}) scale({s}) translate({-cx} {-base})">{inner}</g>'
    dark = shade(suit, 0.82)
    o = []
    o.append(f'<path d="M{cx - 64} {base}V{top + 150}Q{cx - 64} {top + 108} {cx - 24} {top + 104}H{cx + 24}Q{cx + 64} {top + 108} {cx + 64} {top + 150}V{base}Z" fill="{suit}"/>')
    if woman:
        o.append(f'<path d="M{cx - 22} {top + 104}Q{cx} {top + 140} {cx + 22} {top + 104}Z" fill="#F2ECE0"/>')
        o.append(f'<path d="M{cx - 22} {top + 104}L{cx - 34} {top + 122}L{cx - 8} {top + 118}ZM{cx + 22} {top + 104}L{cx + 34} {top + 122}L{cx + 8} {top + 118}Z" fill="#F2ECE0"/>')
    else:
        o.append(f'<polygon points="{cx - 18},{top + 104} {cx + 18},{top + 104} {cx},{top + 152}" fill="#F2ECE0"/>')
        o.append(f'<polygon points="{cx - 6},{top + 112} {cx + 6},{top + 112} {cx + 9},{top + 166} {cx},{top + 178} {cx - 9},{top + 166}" fill="{tie}"/>')
        o.append(f'<polygon points="{cx - 18},{top + 104} {cx - 2},{top + 160} {cx - 32},{top + 128}" fill="{dark}"/>')
        o.append(f'<polygon points="{cx + 18},{top + 104} {cx + 2},{top + 160} {cx + 32},{top + 128}" fill="{dark}"/>')
    o.append(f'<rect x="{cx - 11}" y="{top + 78}" width="22" height="28" fill="{skin}"/>')
    o.append(f'<circle cx="{cx - 34}" cy="{top + 50}" r="7" fill="{skin}"/><circle cx="{cx + 34}" cy="{top + 50}" r="7" fill="{skin}"/>')
    o.append(f'<ellipse cx="{cx}" cy="{top + 46}" rx="34" ry="40" fill="{skin}"/>')
    o.append(hair(cx, top, hkind, hcol))
    o.append(f'<circle cx="{cx - 12}" cy="{top + 50}" r="3.4" fill="#2E2A27"/><circle cx="{cx + 12}" cy="{top + 50}" r="3.4" fill="#2E2A27"/>')
    if glasses:
        o.append(f'<circle cx="{cx - 12}" cy="{top + 50}" r="10" fill="none" stroke="#2E2A27" stroke-width="2.5"/>'
                 f'<circle cx="{cx + 12}" cy="{top + 50}" r="10" fill="none" stroke="#2E2A27" stroke-width="2.5"/>'
                 f'<path d="M{cx - 2} {top + 50}H{cx + 2}" stroke="#2E2A27" stroke-width="2.5"/>')
    o.append(f'<path d="M{cx - 9} {top + 64}Q{cx} {top + 71} {cx + 9} {top + 64}" stroke="#2E2A27" stroke-width="3" fill="none" stroke-linecap="round"/>')
    if hands:
        o.append(f'<rect x="{cx - 74}" y="{base - 40}" width="50" height="40" rx="18" fill="{dark}"/>'
                 f'<rect x="{cx + 24}" y="{base - 40}" width="50" height="40" rx="18" fill="{dark}"/>')
        o.append(f'<ellipse cx="{cx - 22}" cy="{base - 9}" rx="16" ry="10" fill="{skin}"/><ellipse cx="{cx + 22}" cy="{base - 9}" rx="16" ry="10" fill="{skin}"/>')
    return "".join(o)


def shade(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


# ---------------------------------------------------------------- 1939 room and table
def room():
    o = [sky("1939")]
    o.append(f'<rect y="952" width="1080" height="10" fill="#D5C6AC"/><rect y="962" width="1080" height="190" fill="#E8DCC7"/>')
    # window, left
    o.append(f'<rect x="150" y="640" width="250" height="300" fill="#D3C6AF"/>')
    o.append(windows_grid(164, 654, 2, 3, 104, 82, 14, 12, "#DEE2DE"))
    o.append(f'<rect x="138" y="936" width="274" height="12" fill="#C9BBA2"/>')
    # chalkboard, right
    o.append(f'<rect x="590" y="652" width="360" height="252" rx="4" fill="#A88663"/>')
    o.append(f'<rect x="604" y="666" width="332" height="224" fill="#6F7B71"/>')
    o.append(f'<path d="M640 712Q700 696 760 716M640 748Q690 740 720 752M780 740Q830 724 880 742" stroke="#8D978E" stroke-width="5" fill="none" stroke-linecap="round"/>')
    o.append(f'<rect x="596" y="898" width="348" height="10" fill="#93744F"/>')
    o.append(floor(1150, "1939"))
    return "".join(o)


def long_table():
    o = [f'<ellipse cx="540" cy="1192" rx="450" ry="12" fill="{A_SH}"/>',
         f'<rect x="170" y="1062" width="26" height="126" fill="{WOOD_L}"/><rect x="884" y="1062" width="26" height="126" fill="{WOOD_L}"/>',
         f'<rect x="140" y="1018" width="800" height="48" fill="{WOOD_F}"/>',
         f'<rect x="128" y="1002" width="824" height="18" rx="4" fill="{WOOD_T}"/>']
    # papers, a small swatch deck, paint cans
    o.append(f'<rect x="470" y="994" width="96" height="9" rx="2" fill="#F1EBDF"/><rect x="478" y="986" width="84" height="9" rx="2" fill="#E6DFD0"/>')
    for i, c in enumerate(["#9AA79B", "#B7998C", "#8E9DB0", "#A9A08C", "#C2B39A"]):
        o.append(f'<rect x="628" y="952" width="16" height="52" rx="4" fill="{c}" transform="rotate({-34 + i * 17} 636 1000)"/>')
    for cxn, h in ((800, 46), (880, 36)):
        o.append(f'<rect x="{cxn - 20}" y="{1002 - h}" width="40" height="{h}" rx="4" fill="#A39C8E"/>'
                 f'<rect x="{cxn - 20}" y="{1002 - h + 12}" width="40" height="14" fill="#CBC2B0"/>'
                 f'<ellipse cx="{cxn}" cy="{1002 - h}" rx="20" ry="6" fill="#BDB5A6"/>')
    return "".join(o)


def table_closeup():
    return (f'<rect x="0" y="1096" width="1080" height="58" fill="{WOOD_T}"/>'
            f'<rect x="0" y="1096" width="1080" height="7" fill="#C49E77"/>'
            f'<rect x="0" y="1154" width="1080" height="42" fill="{WOOD_F}"/>'
            f'<rect x="0" y="1196" width="1080" height="10" fill="{A_SH}"/>')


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


def fan(cx=540, cy=1132, length=446, spread=70, n=50):
    cols = muted_colours(n)
    cols[PICK] = PICK_MUTED
    o = []
    for i in range(n):
        a = -spread + i * (2 * spread / (n - 1))
        o.append(f'<rect x="{cx - 22}" y="{cy - length - 40}" width="44" height="{length}" rx="9" fill="{cols[i]}" '
                 f'stroke="#F7F1E6" stroke-width="2" transform="rotate({a:.2f} {cx} {cy})"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="#6B5848"/><circle cx="{cx}" cy="{cy}" r="8" fill="#D8CBB5"/>')
    return "".join(o)


def strip(x, y, ang, col, h=300):
    return f'<rect x="{x - 22}" y="{y - h / 2}" width="44" height="{h}" rx="9" fill="{col}" stroke="#F7F1E6" stroke-width="2" transform="rotate({ang} {x} {y})"/>'


CARD = dict(x=240, y=616, w=600, h=528, label=185)


def swatch_card(colour, gloss=False, base_shadow=A_SH):
    x, y, w, h, lab = CARD["x"], CARD["y"], CARD["w"], CARD["h"], CARD["label"]
    top = h - lab
    o = [f'<rect x="{x + 16}" y="{y + 16}" width="{w}" height="{h}" rx="22" fill="{base_shadow}"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#FFFDF7"/>',
         f'<path d="M{x} {y + top}V{y + 22}Q{x} {y} {x + 22} {y}H{x + w - 22}Q{x + w} {y} {x + w} {y + 22}V{y + top}Z" fill="{colour}"/>']
    if gloss:
        o.append(f'<polygon points="{x + 150},{y} {x + 290},{y} {x + 60},{y + top} {x},{y + top} {x},{y + 170}" fill="#FFFFFF" fill-opacity=".30"/>')
        o.append(f'<polygon points="{x + 330},{y} {x + 370},{y} {x + 140},{y + top} {x + 100},{y + top}" fill="#FFFFFF" fill-opacity=".22"/>')
    o.append(f'<rect x="{x}" y="{y + top}" width="{w}" height="4" fill="#E9E1D0"/>')
    return "".join(o)


def card_label(main, sub=None):
    """HTML over the card's white label area."""
    x, y, w, h, lab = CARD["x"], CARD["y"], CARD["w"], CARD["h"], CARD["label"]
    top = y + h - lab
    inner = f'<span class="cm">{main}</span>' + (f'<span class="cs">{sub}</span>' if sub else "")
    return (f'<div class="cl" style="left:{pct_x(x + 28)};width:{pct_x(w - 56)};top:{pct_y(top + 6)};height:{pct_y(lab - 12)}">'
            f'{inner}</div>')


def stamp(cx, cy, text, rot=-6, w=430, h=200, col=NAVY):
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="14" fill="none" stroke="{col}" stroke-width="12"/>'
            f'<rect x="{cx - w / 2 + 20}" y="{cy - h / 2 + 20}" width="{w - 40}" height="{h - 40}" rx="6" fill="none" stroke="{col}" stroke-width="4"/>'
            f'<text x="{cx}" y="{cy + 54}" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" font-weight="800" '
            f'font-size="150" letter-spacing="4" fill="{col}">{text}</text></g>')


def red_tag(cx, cy, rot=-7, opacity=1):
    w, h = 560, 116
    x0, y0 = cx - w / 2, cy - h / 2
    return (f'<g transform="rotate({rot} {cx} {cy})" opacity="{opacity}">'
            f'<path d="M{x0 + 30} {y0}H{x0 + w - 10}Q{x0 + w} {y0} {x0 + w} {y0 + 10}V{y0 + h - 10}Q{x0 + w} {y0 + h} {x0 + w - 10} {y0 + h}H{x0 + 30}L{x0} {y0 + h - 30}V{y0 + 30}Z" fill="{RED}"/>'
            f'<path d="M{x0 + 30} {y0 + h}H{x0 + w - 10}Q{x0 + w} {y0 + h} {x0 + w} {y0 + h - 10}V{y0 + h - 2}Q{x0 + w} {y0 + h + 8} {x0 + w - 10} {y0 + h + 8}H{x0 + 30}Z" fill="#A6301F"/>'
            f'<circle cx="{x0 + 34}" cy="{cy}" r="11" fill="#F4E9DA"/>'
            f'<polygon points="{x0 + 92},{cy - 26} {x0 + 120},{cy + 24} {x0 + 64},{cy + 24}" fill="#FFFFFF"/>'
            f'<rect x="{x0 + 89}" y="{cy - 8}" width="6" height="18" rx="2" fill="{RED}"/><circle cx="{x0 + 92}" cy="{cy + 16}" r="3.5" fill="{RED}"/>'
            f'<text x="{x0 + 140}" y="{cy + 15}" font-family="Montserrat, Arial, sans-serif" font-weight="800" font-size="42" fill="#FFFFFF">Lead-Based Paint</text>'
            f'</g>')


def pin(cx, cy, s=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({s})"><path d="M0 0C-34 -40 -40 -58 -40 -74A40 40 0 0 1 40 -74C40 -58 34 -40 0 0Z" fill="{GOLD}"/>'
            f'<circle cx="0" cy="-74" r="15" fill="{NAVY}"/></g>')


# ---------------------------------------------------------------- frames
def frame_svg(body):
    return f'<svg class="sc" viewBox="0 0 1080 1920" aria-hidden="true">{body}</svg>'


def logo(kind="n"):
    return f'<i class="lg {kind}"></i>'


def eyebrow(y, text):
    return f'<div class="eb" style="top:{pct_y(y)}">{text}</div>'


def title(y, text, size=64, cls="tt"):
    return f'<div class="{cls}" style="top:{pct_y(y)};--fs:{cq(size)}">{text}</div>'


def cap(text):
    return f'<div class="cap">{text}</div>'


def standin():
    return '<div class="si">Stock clip, drawn stand-in</div>'


def f01():
    body = f'<rect width="1080" height="1920" fill="{GOLD}"/>' + bus_silhouette(140, 880, "#EEA61C", GOLD)
    return frame_svg(body) + logo("m") + title(400, "<span>Why Are</span><span>School Buses</span><span>Yellow?</span>", 104, "tt hook") + cap("It’s not random.")


def f02():
    body = present_backdrop() + bus_side(140, 880) + stamp(540, 470, "1939")
    return frame_svg(body) + logo() + cap("It was decided in one meeting in <b>1939</b>.")


def f03():
    body = [sky("1939"), oldtown(1150), floor(1150, "1939"),
            f'<rect y="1150" width="1080" height="64" fill="#D0BE9D"/>',
            old_bus(-300, 970, 1.05, "#CFC7B6", "#5F8A88", "#6F9C9A"),
            school_wagon(118, 970, 1.05),
            old_bus(520, 970, 1.05),
            sedan(952, 970, 1.05)]
    return frame_svg("".join(body)) + logo() + cap("With no <b>national standard</b>,")


def f04():
    body = [room()]
    S = 1.15
    # a transport official (cap), a school leader (glasses), a paint expert (paint cans in front)
    seated = [(476, "#4F5A66", SKIN[1], "#46505C", "cap", "#7A5148", False, False),
              (656, "#7B7064", SKIN[0], HAIR[3], "bald", "#55606E", False, True),
              (836, "#6A6270", SKIN[2], HAIR[2], "bob", None, True, False)]
    for cx, suit, skin, hc, hk, tie, woman, gl in seated:
        body.append(person(cx, 1004 - 170 * S, 1004, suit, skin, hc, hk, tie or "#8C5A4E", woman, gl, s=S))
    # Dr. Cyr: a generic standing figure, one hand open toward the table
    cx, top = 268, 1004 - 230 * S
    body.append(person(cx, top, 1004, "#3F4B5C", SKIN[3], HAIR[0], "part", "#7A3F38", hands=False, s=S))
    body.append(f'<path d="M{cx + 60} {top + 150}Q{cx + 92} {top + 196} {cx + 120} {top + 176}" stroke="#36414F" stroke-width="38" fill="none" stroke-linecap="round"/>')
    body.append(f'<ellipse cx="{cx + 132}" cy="{top + 168}" rx="17" ry="14" fill="{SKIN[3]}"/>')
    body.append(long_table())
    # name card with its pointer
    body.append(f'<rect x="108" y="588" width="440" height="132" rx="16" fill="{NAVY}"/><polygon points="244,718 292,718 268,738" fill="{NAVY}"/>')
    ov = (logo() + eyebrow(332, "1939 Conference") + title(392, "Teachers College, Columbia University", 60)
          + f'<div class="nc" style="left:{pct_x(108)};top:{pct_y(588)};width:{pct_x(440)};height:{pct_y(132)}"><span class="n1">Dr. Frank Cyr</span><span class="n2">Educator from Nebraska</span></div>'
          + cap("<b>Dr. Frank Cyr</b> brought"))
    return frame_svg("".join(body)) + ov


def f05():
    body = room() + table_closeup() + fan()
    return frame_svg(body) + logo() + title(330, "50", 220, "tt num") + cap("They went through <b>50 paint samples</b>")


def f06():
    cols = muted_colours()
    body = [room(), table_closeup(),
            strip(150, 1010, -38, cols[3]), strip(930, 860, 22, cols[41]), strip(1010, 1110, 64, cols[17], 260),
            strip(80, 760, -14, cols[28], 260),
            swatch_card("#F5A523")]
    return frame_svg("".join(body)) + logo() + title(330, "1", 220, "tt num") + card_label("Warm Orange-Yellow") + cap("that stood out <b>in any light</b>.")


def fog_scene():
    o = ['<rect width="1080" height="1920" fill="url(#gFog)"/>']
    for x, r in [(60, 90), (200, 70), (880, 80), (1020, 100)]:
        o.append(f'<circle cx="{x}" cy="{960 - r * 0.4:.0f}" r="{r}" fill="#B9BFC2"/>')
    o.append('<rect y="930" width="1080" height="70" fill="#B9BFC2"/>')
    o.append('<rect y="1000" width="1080" height="920" fill="#A3A7A6"/>')
    o.append('<polygon points="420,1000 660,1000 1080,1560 1080,1920 0,1920 0,1560" fill="#7E8384"/>')
    for i, (y, h) in enumerate([(1040, 30), (1110, 44), (1210, 62), (1350, 86)]):
        w = 10 + i * 6
        o.append(f'<rect x="{540 - w / 2}" y="{y}" width="{w}" height="{h}" fill="#E7E3D6"/>')
    o.append(bus_front(320, 610, 1.0, "#6E7273"))
    o.append('<polygon points="436,934 480,934 300,1420 120,1420" fill="url(#gBeam)"/>')
    o.append('<polygon points="600,934 644,934 960,1420 780,1420" fill="url(#gBeam)"/>')
    for y, h, a in [(560, 120, .55), (700, 70, .38), (790, 40, .30), (1020, 50, .28), (1120, 90, .34)]:
        o.append(f'<rect y="{y}" width="1080" height="{h}" fill="#F2F3F1" fill-opacity="{a}"/>')
    return "".join(o)


def f07():
    return (frame_svg(fog_scene()) + logo() + title(330, "Stands Out in Rain, Fog, Snow and Low Light", 58)
            + cap("Yellow is one of the <b>easiest colours</b>") + standin())


def f08():
    body = room() + table_closeup() + swatch_card("#EB9C1A") + red_tag(676, 610)
    return frame_svg(body) + logo() + card_label("National School Bus Chrome") + cap("was <b>lead-based paint</b>.")


def f09():
    body = room() + table_closeup() + swatch_card("#EB9C1A") + stamp(540, 436, "1978", rot=-5, w=410, h=184)
    return frame_svg(body) + logo() + card_label("National School Bus Chrome") + cap("After the <b>1978</b> lead paint ban,")


def f10():
    body = present_backdrop() + swatch_card("#FBBE1E", gloss=True, base_shadow=FLOOR_SH)
    return (frame_svg(body) + logo() + card_label("National School Bus Glossy Yellow", "Colour 13432")
            + cap("<b>colour 13432</b>."))


def morning_street():
    o = ['<rect width="1080" height="1920" fill="url(#gMorn)"/>',
         '<circle cx="880" cy="720" r="58" fill="#FFE9B0"/>']
    for x, w, h in [(0, 200, 150), (220, 180, 120), (600, 220, 140), (840, 240, 160)]:
        o.append(f'<rect x="{x}" y="{1100 - h}" width="{w}" height="{h}" fill="#C9D6E3"/>'
                 f'<polygon points="{x - 10},{1100 - h} {x + w / 2},{1100 - h - 56} {x + w + 10},{1100 - h}" fill="#B6C6D8"/>')
    o.append(lolly(470, 1100, 70, 150, "#A9C29B", "#8C7A66"))
    o.append(lolly(560, 1100, 50, 110, "#B8CDA9", "#8C7A66"))
    o.append('<rect y="1100" width="1080" height="56" fill="#E6E1D6"/><rect y="1150" width="1080" height="8" fill="#C9C3B6"/>')
    o.append('<rect y="1158" width="1080" height="762" fill="#959BA1"/>')
    o.append('<rect x="896" y="836" width="9" height="270" fill="#6C7580"/>'
             '<rect x="852" y="800" width="96" height="104" rx="8" fill="#FFFFFF" stroke="#6C7580" stroke-width="5"/>'
             f'<rect x="878" y="826" width="44" height="34" rx="6" fill="{BUS}"/><rect x="884" y="832" width="32" height="12" rx="2" fill="{WIN}"/>'
             '<rect x="872" y="872" width="56" height="8" rx="3" fill="#6C7580"/>')
    o.append(bus_side(60, 900, 0.95, "#80868C"))
    return "".join(o)


def f11():
    return (frame_svg(morning_street()) + logo() + title(330, "Still Yellow Today", 72)
            + cap("Today, <b>millions of kids</b>") + standin())


def bus_row():
    o = ['<rect width="1080" height="1920" fill="url(#gMorn)"/>',
         '<rect x="-20" y="700" width="1120" height="390" fill="#D6B9A2"/>',
         '<rect x="-20" y="684" width="1120" height="22" fill="#BFA08A"/>',
         windows_grid(30, 730, 9, 2, 76, 84, 40, 40, "#E8EEF4"),
         '<rect x="440" y="960" width="200" height="130" fill="#BFA08A"/><rect x="460" y="980" width="70" height="110" fill="#E8EEF4"/><rect x="550" y="980" width="70" height="110" fill="#E8EEF4"/>',
         '<rect y="1088" width="1080" height="832" fill="#A7ABAF"/>']
    for x, y, s in [(30, 948, 0.34), (190, 928, 0.42), (390, 900, 0.52), (640, 866, 0.66)]:
        o.append(bus_front(x, y, s, "#8E9297", driver=False))
    return "".join(o)


def f12():
    return (frame_svg(bus_row()) + logo() + title(330, "Still Yellow Today", 72)
            + cap("still ride to school in that <b>yellow</b>.") + standin())


def f13():
    o = ['<rect width="1080" height="1920" fill="url(#gNavy)"/>',
         '<circle cx="540" cy="760" r="430" fill="#FFFFFF" fill-opacity=".03"/>',
         '<circle cx="540" cy="760" r="300" fill="#FFFFFF" fill-opacity=".03"/>']
    # route: school, dashed path, small bus, stop pin
    o.append(f'<g transform="translate(250 1362) scale(.5)">{school(0, 0, 1, "#4D6E99", "#8FA9CB", "#3B5A85")}</g>')
    o.append(f'<path d="M360 1350Q600 1162 872 1328" stroke="{GOLD}" stroke-width="10" stroke-dasharray="24 18" fill="none" stroke-linecap="round"/>')
    o.append(f'<g transform="rotate(-14 560 1228)">{bus_side(466, 1182, 0.24, None, pax=False)}</g>')
    o.append(pin(880, 1338, 1.05))
    return (frame_svg("".join(o)) + '<i class="lg w c"></i>'
            + '<div class="ec" style="top:36%"><span>We Didn’t Pick the Colour.</span><span class="g">We Plan Where It Goes.</span></div>'
            + '<div class="ef" style="top:55.7%">Follow for more school bus stories.</div>')


FRAMES = [
    dict(n=1, t="0.0 to 1.4 s", d=1.4, k="v", f=f01, ft=False,
         vo="It’s not random.",
         on="Full-screen school-bus yellow. “Why Are School Buses Yellow?” in navy, centred. The bus already sits low in the frame as a darker yellow shape with its windows cut out.",
         mo="Still from frame 0, so the question reads before anything moves.",
         note="The question is readable on frame 0, as the production notes ask."),
    dict(n=2, t="1.4 to 4.0 s", d=2.6, k="v", f=f02,
         vo="It was decided in one meeting in 1939.",
         on="The yellow falls away around the bus: cream sky, a soft-blue school, beige ground. “1939” stamps in where the question was.",
         mo="On the beat at 1.4 s the field wipes out from the bus in 8 frames and the question fades in place. The stamp’s border presses down with no overshoot; the year appears with it by opacity."),
    dict(n=3, t="4.0 to 6.0 s", d=2.0, k="v", f=f03,
         vo="With no national standard,",
         on="A road in 1930s tones. A motor school wagon, two buses and a sedan, each a different colour, roll past.",
         mo="The palette cross-fades to sepia in 6 frames as the first vehicle enters; the vehicles slide left to right at one steady speed, bodies bobbing on their springs."),
    dict(n=4, t="6.0 to 9.0 s", d=3.0, k="v", f=f04,
         vo="Dr. Frank Cyr brought transport officials, school leaders and paint experts to one table.",
         on="A 1930s room at a long table. Eyebrow “1939 Conference”, title “Teachers College, Columbia University”. Name card: “Dr. Frank Cyr” / “Educator from Nebraska”. Paint cans and a swatch deck on the table hint at who is there.",
         mo="Cut on the beat. The labels fade in (6 frames, 12 px rise at most); his arm opens toward the table as “to one table” lands.",
         note="Dr. Cyr is a generic figure with a name card, not a likeness (production notes)."),
    dict(n=5, t="9.0 to 11.5 s", d=2.5, k="v", f=f05,
         vo="They went through 50 paint samples",
         on="Close on the table. Fifty muted paint strips fan out from one rivet. A counter reads 50.",
         mo="The fan opens in 12 frames; shapes may spring. The counter holds at 50."),
    dict(n=6, t="11.5 to 14.0 s", d=2.5, k="v", f=f06,
         vo="and kept the one that stood out in any light.",
         on="The strips drop away one by one and the counter ticks 50 to 1. The last one grows into a card in full warm orange-yellow, labelled “Warm Orange-Yellow”: the only saturated colour on screen.",
         mo="Strips fall in quick groups, then slower, so the count lands on 1 with “stood out”. The card’s colour saturates in 6 frames; its label fades in."),
    dict(n=7, t="14.0 to 18.0 s", d=4.0, k="s", f=f07, ft=True,
         vo="Yellow is one of the easiest colours to spot, especially at dawn and dusk.",
         on="Stock: a real yellow school bus coming out of morning fog, headlights on. Text: “Stands Out in Rain, Fog, Snow and Low Light”.",
         mo="The clip plays at its own speed; the line fades in 9 frames after the cut and holds.",
         note="Drawn stand-in. The final is a licensed clip with no readable lettering and no children."),
    dict(n=8, t="18.0 to 21.0 s", d=3.0, k="v", f=f08,
         vo="The catch? The original “school bus chrome” was lead-based paint.",
         on="Back to the card on the table, now a deeper chrome yellow, labelled “National School Bus Chrome”. A red tag: “Lead-Based Paint”.",
         mo="The label cross-fades. The tag lands on “lead-based paint”: it drops 16 px into place at its angle in 4 frames, with no overshoot and no sound."),
    dict(n=9, t="21.0 to 22.5 s", d=1.5, k="v", f=f09,
         vo="After the 1978 lead paint ban,",
         on="“1978” stamps in above the card. The red tag is gone.",
         mo="Same stamp move as 1939, on the beat of “1978”; the tag fades out as it lands."),
    dict(n=10, t="22.5 to 25.0 s", d=2.5, k="v", f=f10,
         vo="it became glossy yellow, colour 13432.",
         on="A diagonal wipe turns the card glossy yellow and the room back into the present: cream sky, soft-blue school. New label: “National School Bus Glossy Yellow” / “Colour 13432”.",
         mo="One hard-edged wipe, 10 frames, crosses card and background together; the gloss bands ride in with it. The label cross-fades."),
    dict(n=11, t="25.0 to 27.0 s", d=2.0, k="s", f=f11, ft=True,
         vo="Today, millions of kids",
         on="Stock: a yellow school bus pulling up to a stop on a bright morning. Text: “Still Yellow Today”.",
         mo="The line fades in after the cut and holds into shot 12.",
         note="Drawn stand-in. No recognizable children; no district lettering."),
    dict(n=12, t="27.0 to 29.0 s", d=2.0, k="s", f=f12, ft=True,
         vo="still ride to school in that yellow.",
         on="Stock: a row of yellow buses outside a school. “Still Yellow Today” stays.",
         mo="A slow push along the row, if the clip has one.",
         note="Drawn stand-in. No readable school name."),
    dict(n=13, t="29.0 to 32.0 s", d=3.0, k="v", f=f13, ft=True,
         vo="We didn’t pick the colour. We plan where it goes.",
         on="Navy. The BusPlanner logo, “We Didn’t Pick the Colour.” / “We Plan Where It Goes.”, and the small line “Follow for more school bus stories.” A small bus rides a dashed gold route from a school to a stop.",
         mo="Logo and lines fade in; the bus drives the route and stops at the pin; hold to the end.",
         note="The line is the voiceover, so the end card carries no caption under it. No demo ask."),
]


CAPTIONS = [
    ("0.0", "1.4", "It’s not random.", ""),
    ("1.4", "4.0", "It was decided in one meeting in 1939.", "1939"),
    ("4.0", "5.6", "With no national standard,", "national standard"),
    ("5.6", "6.6", "Dr. Frank Cyr brought", "Dr. Frank Cyr"),
    ("6.6", "7.8", "transport officials, school leaders", ""),
    ("7.8", "9.0", "and paint experts to one table.", "paint experts"),
    ("9.0", "11.5", "They went through 50 paint samples", "50 paint samples"),
    ("11.5", "12.9", "and kept the one", ""),
    ("12.9", "14.0", "that stood out in any light.", "in any light"),
    ("14.0", "15.7", "Yellow is one of the easiest colours", "easiest colours"),
    ("15.7", "18.0", "to spot, especially at dawn and dusk.", "dawn and dusk"),
    ("18.0", "19.0", "The catch?", ""),
    ("19.0", "20.0", "The original “school bus chrome”", "“school bus chrome”"),
    ("20.0", "21.0", "was lead-based paint.", "lead-based paint"),
    ("21.0", "22.5", "After the 1978 lead paint ban,", "1978"),
    ("22.5", "23.7", "it became glossy yellow,", "glossy yellow"),
    ("23.7", "25.0", "colour 13432.", "colour 13432"),
    ("25.0", "27.0", "Today, millions of kids", "millions of kids"),
    ("27.0", "29.0", "still ride to school in that yellow.", "yellow"),
]

VO = [
    ("0 to 4 s", "It’s not random. It was decided in one meeting in 1939."),
    ("4 to 9 s", "With no national standard, Dr. Frank Cyr brought transport officials, school leaders and paint experts to one table."),
    ("9 to 14 s", "They went through 50 paint samples and kept the one that stood out in any light."),
    ("14 to 18 s", "Yellow is one of the easiest colours to spot, especially at dawn and dusk."),
    ("18 to 21 s", "The catch? The original “school bus chrome” was lead-based paint."),
    ("21 to 25 s", "After the 1978 lead paint ban, it became glossy yellow, colour 13432."),
    ("25 to 29 s", "Today, millions of kids still ride to school in that yellow."),
    ("29 to 32 s", "We didn’t pick the colour. We plan where it goes."),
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
    ("“Decided in one meeting in 1939”", "“In 1939, Dr. Frank Cyr … brought together transportation officials, school administrators, and paint specialists” at “the historic conference at the Teachers College of Columbia University.”", "c", "Close: the post says conference"),
    ("Dr. Frank Cyr, educator from Nebraska", "“Dr. Frank Cyr, an educator from Nebraska”", "y", "Matches"),
    ("1939 conference, Teachers College, Columbia University", "“the historic conference at the Teachers College of Columbia University”", "y", "Matches"),
    ("“With no national standard”", "“School transportation lacked universal safety standards and consistent colors.”", "y", "Matches"),
    ("Transport officials, school leaders and paint experts", "“transportation officials, school administrators, and paint specialists”", "y", "Matches"),
    ("50 paint samples, the one that stood out in any light", "“participants reviewed 50 paint samples before selecting one that stood out under all lighting conditions”", "y", "Matches"),
    ("Warm orange-yellow", "“a warm orange-yellow hue”", "y", "Matches"),
    ("Stands out in rain, fog, snow and low light", "“School buses stand out clearly in rain, fog, snow, or low light.”", "y", "Matches"),
    ("“One of the easiest colours to spot, especially at dawn and dusk”", "“one of the easiest colors for the human eye to notice, especially in early morning and late afternoon”", "c", "Close: the post says early morning and late afternoon"),
    ("School bus chrome was lead-based paint", "“Originally, the color was called national school bus chrome; it contained lead-based paint with hexavalent chromium.”", "y", "Matches"),
    ("1978 ban, glossy yellow, colour 13432", "“After the 1978 lead paint ban, it became the national school bus glossy yellow, also known as color 13432 in the federal standard 595a.”", "y", "Matches"),
    ("Millions of kids still ride", "“shaping how millions of children travel each day”", "y", "Matches"),
    ("Left out on purpose", "The post’s claims that federal standards require yellow paint, and that yellow is “the most visible color”.", "y", "Left out, as the script notes ask"),
]

SOURCE = [
    ("Voiceover", "The eight lines below, once the wording is settled. About {sec} s at a natural pace.", "A person records it, or makes it in ElevenLabs"),
    ("Stock A, shot 7", "A real North American yellow school bus coming out of morning fog toward camera, headlights on. At least 5 s, with room to crop to 9:16. No readable district or operator lettering, no children.", "Envato through its connector, or Freepik; a person downloads and registers it"),
    ("Stock B, shot 11", "A yellow school bus pulling up to a stop on a bright morning. At least 3 s. No recognizable children, no lettering.", "Same"),
    ("Stock C, shot 12", "A row of yellow buses outside a school. At least 3 s. No readable school or district name.", "Same"),
    ("Music", "A light, curious bed, human-made stock, sitting about 18 dB under the voice. No sound effects.", "A person auditions and picks"),
    ("Logos", "In hand from busplanner.com: navy, white, and a one-colour navy made from the navy file for the yellow frame.", "Done"),
]

CHANGES = [
    ("On-screen headings in Title Case", "House rule V108: “Why Are School Buses Yellow?”, “Stands Out in Rain, Fog, Snow and Low Light” (no full stop), “Still Yellow Today”, the swatch labels and the end card."),
    ("The bus is on frame 0", "As a darker yellow shape with its windows cut out, so frame 0 is not an empty field and the cut-out reveals a bus that was already there."),
    ("Captions in navy, key words on a yellow marker", "Gold type cannot be read on cream (about 1.6:1). Navy on the marker keeps the series’ gold word on every page."),
    ("No caption on the end card", "Its line is the voiceover word for word; showing both says it twice."),
]

DECISIONS = [
    ("Voice timing", "The {w} spoken words fit 32 s only at about {need} words a minute. At a natural Shorts pace, about 165, they run about {sec} s. I recommend the timeline follows the recorded voice, as the Pasco Short did; the other way is to cut about {cut} words."),
    ("A new look for the series?", "Video 1 is in the navy look; this one follows your light references. The house rule keeps one look per series, so confirm video 3 starts this light look, or that the history explainers are a series of their own."),
    ("Two lines against the post", "The post says conference, not meeting, and early morning and late afternoon, not dawn and dusk. Keep the script, or say “at one conference in 1939” and “especially early and late in the day”."),
    ("Colour or color", "The script writes colour; the post and the federal standard’s name write color (color 13432). I would use color on screen and in the captions."),
]


CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#FFFDF8,#0B1A2B);--ink:light-dark(#0D1B2A,#E8EDF3);--mute:light-dark(#536273,#A3B3C5);--line:light-dark(#E8E1D3,#213650);--card:light-dark(#FFFFFF,#0F2238);--soft:light-dark(#FBF5EA,#122A44);--navy:#00274C;--gold:#FCBA30;--vec:#F4B544;--stk:#7DB2E5;--warn:light-dark(#B4432A,#FF9A7D);--ok:light-dark(#2F7D4E,#7FD3A0)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Montserrat,"Helvetica Neue",Arial,sans-serif;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,60px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
h1{font-size:clamp(34px,5vw,52px);line-height:1.05;margin:0 0 12px;font-weight:800;letter-spacing:-.02em}
h2{font-size:clamp(24px,3vw,32px);line-height:1.1;margin:0 0 8px;font-weight:800;letter-spacing:-.01em}
h3{font-size:17px;margin:0 0 6px;font-weight:700}
p{margin:0 0 12px;max-width:70ch}
.lede{color:var(--mute);margin-bottom:20px}
header.band{background:#FCBA30;color:#00274C}
header .hlogo{width:190px;aspect-ratio:1024/186;background:var(--lgM) left/contain no-repeat;margin-bottom:22px}
.hero .f{box-shadow:0 0 0 3px #00274C,0 12px 0 rgba(0,39,76,.22)}
header .meta{font-weight:600;margin-bottom:18px}
header p{color:#14304F}
.status{display:inline-block;background:#00274C;color:#fff;font-weight:700;font-size:14px;border-radius:6px;padding:4px 10px;margin-bottom:16px}
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,300px);gap:clamp(20px,4vw,56px);align-items:start}
@media(max-width:760px){.top{grid-template-columns:minmax(0,1fr)}.top .hero{max-width:300px}}
.hero figcaption{font-size:14px;font-weight:600;margin-top:8px}
.dec{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.dec li{background:rgba(255,255,255,.42);border:1px solid rgba(0,39,76,.18);border-radius:10px;padding:12px 14px;font-size:15px;color:#14304F}
.dec b{display:block;color:#00274C;font-size:16px}
nav.scroll{display:flex;gap:6px;white-space:nowrap;overflow-x:auto;border-bottom:1px solid var(--line);padding:10px max(5vw,16px);background:var(--bg)}
nav.scroll a{flex:none;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px;padding:10px 12px;border-radius:8px}
nav.scroll a:hover,nav.scroll a:focus-visible{background:var(--soft);outline:2px solid var(--gold)}
@media(min-width:900px){nav.scroll{position:sticky;top:0;z-index:5}}
.alt{background:var(--soft)}
.tl{display:flex;height:46px;border-radius:8px;overflow:hidden;margin:16px 0 6px}
.tl i{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:12px;font-weight:700;color:#0D1B2A;border-right:2px solid var(--bg)}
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
.card dl{margin:0;display:grid;gap:8px;font-size:14px;line-height:1.45}
.card dt{font-size:12px;font-weight:700;color:var(--mute)}
.card dd{margin:0}
.card dd.vo{font-style:italic}
.flag{font-size:13px;border-left:3px solid var(--gold);padding:6px 10px;background:var(--soft);border-radius:0 6px 6px 0}
/* frames: 1080 x 1920 geometry; 1 px = 1/10.8 cqw */
.f{position:relative;aspect-ratio:9/16;container-type:inline-size;overflow:hidden;border-radius:8px;background:#FFFDF8;font-family:Montserrat,Arial,sans-serif;color:#00274C}
.f>*{position:absolute}
.f .sc{inset:0;width:100%;height:100%}
.f .lg{left:10%;top:10.4167%;width:33.333cqw;aspect-ratio:1024/186;background:var(--lgN) left top/contain no-repeat}
.f .lg.m{background-image:var(--lgM)}
.f .lg.w{background-image:var(--lgW);aspect-ratio:1000/182}
.f .lg.c{left:24.07%;top:27.08%;width:51.85cqw}
.f .eb{left:10%;right:10%;text-align:center;font:700 2.593cqw/1.2 Montserrat,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#2C5A8C}
.f .tt{left:10%;right:10%;text-align:center;font:800 var(--fs)/1.08 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance}
.f .tt.hook{line-height:1.04;letter-spacing:-.02em}.f .tt.hook span{display:block}
.f .tt.num{line-height:1;letter-spacing:-.03em}
.f .cap{left:10%;right:10%;bottom:25.625%;text-align:center;font:800 6.667cqw/1.15 Montserrat,Arial,sans-serif;letter-spacing:-.01em;text-wrap:balance}
.f .cap b{font-weight:800;background:#FCBA30;color:#00274C;padding:0 .12em;border-radius:.12em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.f.ft .cap,.f.ft .tt{color:#fff;text-shadow:0 .3cqw 0 #00274C,.28cqw 0 0 #00274C,-.28cqw 0 0 #00274C,0 -.28cqw 0 #00274C,.2cqw .2cqw 0 #00274C,-.2cqw .2cqw 0 #00274C,.2cqw -.2cqw 0 #00274C,-.2cqw -.2cqw 0 #00274C}
.f.ft .cap b{text-shadow:none}
.f .nc{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;color:#fff}
.f .nc .n1{font:800 4.074cqw/1.15 Montserrat,Arial,sans-serif}
.f .nc .n2{font:500 2.87cqw/1.3 Montserrat,Arial,sans-serif;color:#C9D6E5}
.f .cl{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#00274C}
.f .cl .cm{font:800 4.074cqw/1.12 Montserrat,Arial,sans-serif;text-wrap:balance}
.f .cl .cs{font:600 3.148cqw/1.3 Montserrat,Arial,sans-serif;color:#4A5C72;margin-top:1.2cqw}
.f .ec{left:10%;right:10%;text-align:center;font:800 6.667cqw/1.12 Montserrat,Arial,sans-serif;color:#fff;text-wrap:balance}
.f .ec span{display:block}.f .ec span+span{margin-top:2.2cqw;color:#FCBA30}
.f .ef{left:10%;right:10%;text-align:center;font:500 3.333cqw/1.3 Montserrat,Arial,sans-serif;color:#C9D6E5}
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
mark{background:#FCBA30;color:#0D1B2A;border-radius:3px;padding:0 3px}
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
.notes{padding-left:20px;display:grid;gap:8px;max-width:82ch}
footer{color:var(--mute);font-size:13px}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute);font-weight:700}.stack td:empty{display:none}}
"""

DEFS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<linearGradient id="gSky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#FFFBF3"/><stop offset="1" stop-color="#FCEACB"/></linearGradient>
<linearGradient id="gSkyA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6F1E7"/><stop offset=".55" stop-color="#EFE6D5"/><stop offset="1" stop-color="#E4D5BB"/></linearGradient>
<linearGradient id="gFog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BCC4CC"/><stop offset=".5" stop-color="#DADDDC"/><stop offset="1" stop-color="#CFCBC2"/></linearGradient>
<linearGradient id="gMorn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9CDEE"/><stop offset=".55" stop-color="#DDEBF6"/><stop offset="1" stop-color="#FFF1D6"/></linearGradient>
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
        '<rect x="108" y="330" width="864" height="230" rx="8" fill="#2C5A8C" fill-opacity=".18" stroke="#2C5A8C" stroke-width="4" stroke-dasharray="14 10"/>',
        '<rect x="108" y="600" width="864" height="600" rx="8" fill="#F4B544" fill-opacity=".22" stroke="#C98A12" stroke-width="4" stroke-dasharray="14 10"/>',
        '<rect x="108" y="1265" width="864" height="163" rx="8" fill="#00274C" fill-opacity=".16" stroke="#00274C" stroke-width="4"/>',
        '<path d="M108 0V1920M972 0V1920" stroke="#C0392B" stroke-width="3" stroke-dasharray="10 12"/>',
    ]
    labels = [(232, "Logo", "#00274C", 500), (450, "Eyebrow, title, counter", "#14304F", 540), (900, "Scene · y 600 to 1200", "#7A520A", 540),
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
            f'<article class="card"><div class="hd">Shot {fr["n"]}&nbsp; {fr["t"]} <span class="chip" style="--c:{kind[1]}">{kind[0]}</span></div>'
            f'{frame_div(fr)}<dl><dt>Voiceover</dt><dd class="vo">{e(fr["vo"])}</dd><dt>On screen</dt><dd>{e(fr["on"])}</dd>'
            f'<dt>Motion</dt><dd>{e(fr["mo"])}</dd></dl>{note}</article>')

    refs = "".join(f'<img src="data:image/jpeg;base64,{b64(f"assets/refs/ref{i}.jpg")}" alt="Style reference {i}">' for i in range(1, 8))
    pal_now = [("#FFFFFF", "Sky", "white to cream"), ("#FCEACB", "Sky, far corner", "#FCEACB"), (FLOOR, "Ground", FLOOR),
               (B2, "Far blue", B2), (B4, "Near blue", B4), (NAVY, "Navy", "type, windows, rails"), (BUS, "Bus yellow", BUS), (GOLD, "Marker gold", GOLD)]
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

    hero = frame_div(FRAMES[0])
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>School bus yellow storyboard</title>
<meta name="claude:search" content="A storyboard for a 32-second vertical history explainer on why school buses are yellow. Thirteen 9:16 frames drawn as flat vector illustrations in cream, beige, soft blue, navy and school-bus yellow, with 1939 scenes in muted archival tones, each with its voiceover, on-screen text and motion, plus a fact check, a sourcing list, caption pages and build notes. Also called a shot list or animatic plan.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>:root{{--lgN:url(data:image/png;base64,{lg['N']});--lgM:url(data:image/png;base64,{lg['M']});--lgW:url(data:image/png;base64,{lg['W']})}}{CSS}</style>
</head>
<body>
{DEFS}
<header class="band"><div class="wrap top">
<div>
<div class="hlogo" role="img" aria-label="BusPlanner"></div>
<span class="status">Draft for review: storyboard</span>
<h1>Why are school buses yellow?</h1>
<div class="meta">Storyboard for video 3 · History explainer · 9:16 · 32 s in the script · voiceover · YouTube Shorts</div>
<p>Thirteen frames, one per shot, drawn on the real 1080 × 1920 Shorts grid in the flat vector style of your seven references. The story and every line are the script’s, and every fact matches the BusPlanner post; two lines drift from its wording. Nothing has been searched, downloaded or spent beyond the BusPlanner logos.</p>
<h3>Decide before the build</h3>
<ul class="dec">{dec_html}</ul>
</div>
<figure class="hero" style="margin:0">{hero}<figcaption>Frame 0: the question on full yellow</figcaption></figure>
</div></header>
<nav class="scroll" aria-label="Sections"><a href="#mix">Mix</a><a href="#frames">Frames</a><a href="#changes">Changes from the script</a><a href="#look">Look and grid</a><a href="#facts">Fact check</a><a href="#source">What to source</a><a href="#script">Script and captions</a><a href="#build">Build notes</a></nav>

<section class="band" id="mix"><div class="wrap">
<h2>Vector {vec:.0f} s, stock {total - vec:.0f} s: the plan’s 75 / 25 split</h2>
<p class="lede">Thirteen shots in script time. Vector carries the story; the three stock shots carry the real buses. The house audit’s 70% footage rule for Shorts (V103) flags this mix by design, so the build needs the owner’s written accept, as the illustrated Pasco Short did.</p>
<div class="tl" role="img" aria-label="Timeline of thirteen shots, vector in gold, stock in blue">{tl}</div>
<div class="ticks"><span>0 s</span><span>8</span><span>16</span><span>24</span><span>32 s</span></div>
<div class="split"><span style="--c:var(--vec)">Vector {vec:.0f} s ({vec / total * 100:.0f}%)</span><span style="--c:var(--stk)">Stock footage {total - vec:.0f} s ({(total - vec) / total * 100:.0f}%)</span></div>
</div></section>

<section class="band alt" id="frames"><div class="wrap">
<h2>Thirteen frames, one per shot</h2>
<p class="lede">Each frame shows the moment the shot settles, with the caption page on screen then.</p>
<ul class="rules">
<li><b>Colour tells the time.</b> Today is cream, soft blue and full yellow; 1939 is sepia and muted, so the chosen yellow is the one strong colour in the room. The wipe in shot 10 brings the present back.</li>
<li><b>Placement.</b> Logo top left at y 200; eyebrows, titles and counters between y 330 and 560; the scene from y 600 to 1200; captions end at y 1428. Text stays inside x 108 to 972, clear of the Shorts buttons.</li>
<li><b>Edges.</b> Flat shapes with hard edges, as in the references: no blur, glow or soft shadow. Shadows are flat shapes on the ground.</li>
<li><b>Motion.</b> Text appears by opacity and moves 16 px at most; shapes, wipes, counters and cuts carry the punch.</li>
<li><b>Captions.</b> At most two lines, navy on the light ground (white with a hard navy outline over footage), the key words on a yellow marker.</li>
</ul>
<div class="grid">{''.join(cards)}</div>
</div></section>

<section class="band" id="changes"><div class="wrap">
<h2>What changed from the script, and why</h2>
<p class="lede">The story, timing and words are the script’s. These are the only changes.</p>
<div class="chg">{chg}</div>
</div></section>

<section class="band alt" id="look"><div class="wrap">
<h2>The look comes from your seven references</h2>
<p class="lede">Your references are 4:5. The frames keep their make-up (a white-to-cream sky, a beige ground, soft-blue buildings behind, navy and yellow up front) and add height for the text above and the captions below.</p>
<div class="look"><div>
<div class="refs">{refs}</div>
<h3>Today</h3><div class="pal">{pal(pal_now)}</div>
<h3>1939</h3><div class="pal">{pal(pal_old)}</div>
<p><b>Type:</b> Montserrat, the BusPlanner face. Hook 104 px 800, titles 58 to 72 px 800, counters 220 px, captions 72 px 800 at line height 1.15, labels 44 px 800, small lines 31 to 36 px 500 to 600. Headings in Title Case.</p>
</div>
<figure class="gridf" style="margin:0">{grid_diagram()}<figcaption style="font-size:13px;color:var(--mute);margin-top:6px">The grid, to scale. Red dashes: the 108 px margins. Shaded: what YouTube covers.</figcaption></figure>
</div>
</div></section>

<section class="band" id="facts"><div class="wrap">
<h2>Every fact matches the post; two lines drift from its wording</h2>
<p class="lede">Source: <a href="https://busplanner.com/resources/blog/why-school-buses-yellow/">“Why Are School Buses Yellow?”</a> on busplanner.com, by Team BusPlanner, January 13, 2026, read December 17, 2026.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>In the video</th><th>What the post says</th><th>Status</th></tr></thead><tbody>{facts}</tbody></table></div>
</div></section>

<section class="band alt" id="source"><div class="wrap">
<h2>What to source before the build</h2>
<p class="lede">Three stock clips, a voice and a music bed. Claude searches Envato only through its official connector, and a person downloads and registers every item.</p>
<div class="scrollx"><table class="stack"><thead><tr><th>Item</th><th>What it needs</th><th>Who</th></tr></thead><tbody>{src}</tbody></table></div>
</div></section>

<section class="band" id="script"><div class="wrap two">
<div>
<h2>Voiceover</h2>
<p class="lede">As the script has it; the decisions above may change two lines.</p>
<button class="copy" id="copyVo" type="button">Copy voiceover</button>
<div class="scrollx"><table class="vo" style="margin-top:12px"><tbody>{vo_rows}</tbody></table></div>
<h3 style="margin-top:22px">Post caption</h3>
<div class="box"><p id="postCap">Why are school buses yellow? One meeting in 1939, 50 paint samples, and a paint that once contained lead.</p><p>#SchoolBus #History #Shorts</p></div>
<button class="copy" id="copyCap" type="button">Copy post caption</button>
</div>
<div>
<h2>Caption pages</h2>
<p class="lede">Nineteen pages, each two lines at most, the marked words on the yellow marker. Times move with the recorded voice.</p>
<div class="scrollx"><table><thead><tr><th>Script time</th><th>Page</th></tr></thead><tbody>{caps}</tbody></table></div>
</div>
</div></section>

<section class="band alt" id="build"><div class="wrap">
<h2>Build notes</h2>
<ul class="notes">
<li>Built in Remotion at 1080 × 1920, 30 fps, one component per vector scene; the three stock clips conformed to 9:16 with <code>prep_clip.py</code>.</li>
<li>No sound effects anywhere: the stamps and the red tag land silently, on a beat of the music.</li>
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
