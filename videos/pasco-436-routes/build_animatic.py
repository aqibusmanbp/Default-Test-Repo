"""Build animatic.html: the approved storyboard's scenes, animated on the planned 47.4 s timeline.

Reads the storyboard page, reuses its styles, logos and scene drawings, adds animation hooks,
and appends the timeline. render.js then captures it frame by frame.
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SB = HERE.parent.parent / "storyboards" / "pasco-436-routes" / "index.html"

src = SB.read_text(encoding="utf-8")
style = src[src.index("<style>"):src.index("</style>") + len("</style>")]
code = src[src.index("let uid=0;"):src.index("const C={G:")]

hooks = [
    # route-map floor drifts toward the camera
    ("function depthBg(){", "function depthBg(){const DR=ANIM.drift||0;"),
    ("[1.04,1.26,1.52,1.84,2.24,2.75,3.4,4.2,5.3,6.8,9,12,17,25].forEach(Z=>{const y=f1(yh+920/Z);",
     "[1.04,1.26,1.52,1.84,2.24,2.75,3.4,4.2,5.3,6.8,9,12,17,25].forEach(Z0=>{const Z=Z0-DR;if(Z<.4)return;const y=f1(yh+920/Z);"),
    ("const q=pts.map(([X,Z])=>pr(X,Z));", "const q=pts.map(([X,Z])=>pr(X,Math.max(.4,Z-DR)));"),
    # sunrise tracking shot: road dashes, bus and foreground palms move
    ('stroke-dasharray="70 50"', 'stroke-dasharray="70 50" stroke-dashoffset="${ANIM.road||0}"'),
    ("s+=busSide(110,1218,.92);", "s+=`<g transform=\"translate(${ANIM.bus||0} 0)\">`+busSide(110,1218,.92)+'</g>';"),
    ("s+=palm(40,1720,620,P.n2,.9)+palm(1000,1740,700,P.n2,1)+'</g>';",
     "s+=`<g transform=\"translate(${ANIM.fg||0} 0)\">`+palm(40,1720,620,P.n2,.9)+palm(1000,1740,700,P.n2,1)+palm(1420,1730,660,P.n2,.95)+'</g></g>';"),
    ("s+=`<path d=\"M0 1920V1810 ${Array.from({length:36}",
     "s+=`<path transform=\"translate(${ANIM.fg||0} 0)\" d=\"M0 1920V1810 ${Array.from({length:60}"),
    # screens: 3-stop version, moving GPS markers, filling bars
    ("if(k==='stops'){", "if(k==='stops'||k==='stops3'){"),
    ("s+=st.slice(0,20).map(", "s+=(k==='stops3'?[pts[2],pts[6],pts[10]]:st.slice(0,20)).map("),
    ("const e=tr[tr.length-1];", "const e=along(tr,ANIM.gps??1);"),
    ("const h=120+R(i+40)*300;", "const h=(120+R(i+40)*300)*(i>8?(ANIM.dash??1):1);"),
    # 3D scenes: the camera moves
    ("camera([0.1,1.62,-1.25],[0.05,1.62,10],760,540,700)",
     "camera([0.1,1.62,-1.25+(ANIM.dolly||0)],[0.05,1.62,10+(ANIM.dolly||0)],760,540,700)"),
    ("camera([5.0,1.3,9.5],[0.2,1.3,-1.5],1750,590,960)",
     "camera([5.0-.45*(ANIM.push||0),1.3,9.5-.9*(ANIM.push||0)],[0.2,1.3,-1.5],1750,590,960)"),
]
for old, new in hooks:
    n = code.count(old)
    if n != 1:
        raise SystemExit(f"hook not found exactly once ({n}): {old[:70]}")
    code = code.replace(old, new)

timeline = (HERE / "timeline.js").read_text(encoding="utf-8")

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Pasco Short animatic</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
{style}
<style>html,body{{margin:0;background:#000}}.f{{border-radius:0!important;width:var(--w,540px)}}.f .big,.f .tt{{font-variant-numeric:tabular-nums}}</style>
</head><body>
<div class="f" id="frame"></div>
<div id="fontwarm" style="position:absolute;left:-9999px;font-family:Montserrat"><b style="font-weight:500">a</b><b style="font-weight:600">a</b><b style="font-weight:700">a</b><b style="font-weight:800">a</b></div>
<script>
let ANIM={{}};
function along(tr,p){{let L=0;const seg=[];for(let i=0;i<tr.length-1;i++){{const d=Math.hypot(tr[i+1][0]-tr[i][0],tr[i+1][1]-tr[i][1]);seg.push(d);L+=d}}
 let r=Math.max(0,Math.min(1,p))*L;for(let i=0;i<seg.length;i++){{if(r<=seg[i]){{const t=seg[i]?r/seg[i]:0;return[tr[i][0]+(tr[i+1][0]-tr[i][0])*t,tr[i][1]+(tr[i+1][1]-tr[i][1])*t]}}r-=seg[i]}}return tr[tr.length-1]}}
{code}
{timeline}
</script></body></html>"""
out = HERE / "animatic.html"
out.write_text(page, encoding="utf-8")
print(out, len(page))
