#!/usr/bin/env python3
"""A low-res animatic page for video 4, built from the storyboard's own frames (build.py).

    python3 animatic.py                        writes animatic/animatic.html
    node ../why-school-buses-yellow/render_animatic.js animatic/animatic.html <frames dir>   one JPEG per frame, 540 x 960, 30 fps

The page shows one shot at a time on a 540 x 960 stage and exposes render(t), which draws the frame at t seconds.
Every cut sits on the 120 BPM half-second grid of the storyboard (0, 5, 8, 17, 27.5, 32.5 and 38 s; 43.5 s in all).
Captions carry the story in place of the voice. Text fades by opacity and rises 12 px at most; shapes may move.
The stopwatch is the thread: it ticks in shot 1, runs in shot 2, races to 60:00 in shot 3, rewinds to 45:00 and
30:00, then climbs to 50:00 in shot 6. Shot 7 uses end card concept A until a concept is picked.
"""
import html
import json
import os
import re
import sys

sys.dont_write_bytecode = True
import build as sb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
END = 43.5
STARTS = [0.0, 5.0, 8.0, 17.0, 27.5, 32.5, 38.0]


def caption_pages():
    """The caption pages between the hook and the end card; the hook and the end card are part of their frames,
    and the line above the stopwatch in shot 4 is part of that frame too."""
    pages = []
    for a, b, text, mark in sb.CAPTIONS:
        a, b = float(a), float(b)
        if a == 0 or a >= 38 or text.startswith("Above the stopwatch"):
            continue
        main, _, sub = text.partition(" / ")
        t = html.escape(main)
        if mark:
            t = t.replace(html.escape(mark), "<b>" + html.escape(mark).replace(" ", "&nbsp;") + "</b>", 1)
        if sub:
            t += f'<span class="cs">{html.escape(sub)}</span>'
        pages.append({"s": a, "e": b, "h": t})
    return pages


def layers():
    out = []
    for i, fr in enumerate(sb.FRAMES):
        body = fr["f"]()
        body = re.sub(r'<div class="cap"[^>]*>.*?</div>', "", body)   # captions come from the caption layer
        body = re.sub(r'<div class="si">.*?</div>', "", body)          # no stand-in labels in the cut
        out.append(f'<div class="f nv" data-shot="{i + 1}">{body}</div>')
    return "".join(out)


JS = r"""
const FPS=__FPS__, END=__END__, STARTS=__STARTS__, CAPS=__CAPS__;
const L=[...document.querySelectorAll('#stage>.f[data-shot]')];
const capEl=document.getElementById('cap');
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const prog=(t,t0,d)=>clamp((t-t0)/d,0,1);
const out3=p=>1-Math.pow(1-p,3);
const inOut=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const lerp=(a,b,p)=>a+(b-a)*p;
const q=(n,k)=>L[n-1].querySelector(`[data-k="${k}"]`);
const qa=(n,sel)=>L[n-1].querySelector(sel);
function gT(el,dx,dy,s){if(!el)return;const ox=+(el.dataset.ox||0),oy=+(el.dataset.oy||0);
  el.setAttribute('transform',`translate(${dx} ${dy}) translate(${ox} ${oy}) scale(${s}) translate(${-ox} ${-oy})`);}
function textIn(el,t,t0){if(!el)return;const p=out3(prog(t,t0,6/FPS));el.style.opacity=p;el.style.transform=`translateY(${((1-p)*12/10.8).toFixed(3)}cqw)`;}
function hide(el){if(el){el.style.opacity=0;}}
// the stopwatch: readout as mm:ss and the gold arc as the share of an hour
const CIRC=2*Math.PI*92;
function sw(n,min){const g=q(n,'sw');if(!g)return;const tx=g.querySelector('text');
  const m=Math.max(0,min),mm=Math.floor(m),ss=Math.floor((m-mm)*60);
  tx.textContent=String(mm).padStart(2,'0')+':'+String(ss).padStart(2,'0');
  const a=g.querySelector('[data-k="arc"]');if(a){a.setAttribute('stroke-dasharray',`${(CIRC*clamp(m/60,0,1)).toFixed(1)} ${CIRC.toFixed(1)}`);
    a.setAttribute('stroke-linecap',m>=60?'butt':'round');a.style.opacity=m>0.05?1:0;}}
// shot 6: the merged route draws itself
const route=q(6,'route');const routePaths=route?[...route.querySelectorAll('path')]:[];
routePaths.forEach(p=>{const len=p.getTotalLength();p.dataset.len=len;p.style.strokeDasharray=`${len} ${len}`;});
function shotAt(t){let k=0;for(let i=0;i<STARTS.length;i++)if(t>=STARTS[i]-1e-6)k=i;return k+1;}
function render(t){
  const n=shotAt(t), lt=t-STARTS[n-1];
  L.forEach((el,i)=>el.classList.toggle('on',i+1===n));
  if(n===1){gT(q(1,'bus'),0,0,0.86+0.14*inOut(prog(lt,0,5)));sw(1,lt*0.6);}
  if(n===2){sw(2,lerp(16,24,inOut(prog(lt,0,3))));}
  if(n===3){sw(3,lerp(24,60,out3(prog(lt,0,0.8))));textIn(qa(3,'.srcl'),t,STARTS[2]);}
  if(n===4){const g=q(4,'sw').parentNode;const p=out3(prog(lt,0,16/FPS));
    g.setAttribute('transform',`translate(540 ${lerp(500,836,p)}) scale(${lerp(1,1.7,p)}) translate(-540 -500)`);
    sw(4,lerp(60,45,inOut(prog(lt,0,1.2))));textIn(qa(4,'.ttl'),t,STARTS[3]+0.5);
    const src=qa(4,'.srcl');if(t<21.5)hide(src);else textIn(src,t,21.5);}
  if(n===5){sw(5,lerp(45,30,inOut(prog(lt,0,1.0))));gT(q(5,'bus'),-260*(1-out3(prog(lt,0,1.5))),0,1);}
  if(n===6){sw(6,lerp(30,50,prog(lt,0,5.5)));const p=inOut(prog(lt,0.2,1.6));
    routePaths.forEach(el=>{el.style.strokeDashoffset=(+el.dataset.len*(1-p)).toFixed(1);});
    const b=q(6,'before');if(b)b.setAttribute('opacity',(0.8-0.45*p).toFixed(2));
    const bus=q(6,'bus');if(bus)bus.style.opacity=p>=1?1:0;}
  if(n===7){gT(q(7,'bus'),620*(1-out3(prog(lt,0,1.4))),0,1);
    textIn(qa(7,'.end'),t,STARTS[6]+0.2);textIn(qa(7,'.endurl'),t,STARTS[6]+1.0);}
  // captions: a page appears whole with a 4-frame fade and never moves
  const c=CAPS.find(c=>t>=c.s-1e-6&&t<c.e-1e-6);
  if(c){if(capEl.dataset.s!==String(c.s)){capEl.innerHTML=c.h;capEl.dataset.s=String(c.s);}capEl.style.opacity=prog(t,c.s,4/FPS);}
  else{capEl.innerHTML='';capEl.dataset.s='';}
}
window.render=render;window.FRAMES_TOTAL=Math.round(END*FPS);
render(0);
"""


def page():
    lg = dict(N=sb.b64(os.path.join(HERE, "assets/logo-navy.png")), W=sb.b64(os.path.join(HERE, "assets/logo-white.png")))
    js = (JS.replace("__FPS__", str(FPS)).replace("__END__", str(END)).replace("__STARTS__", json.dumps(STARTS))
          .replace("__CAPS__", json.dumps(caption_pages(), ensure_ascii=False)))
    defs = sb.DEFS4.replace("</defs>", sb.v3.side_symbol() + sb.v3.front_symbol() + "</defs>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>How long is your kid on the bus? Animatic</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>:root{{--lgN:url(data:image/png;base64,{lg['N']});--lgW:url(data:image/png;base64,{lg['W']})}}{sb.v3.CSS}{sb.CSS4}
html,body{{margin:0;background:#00274C}}
#stage{{position:relative;width:540px;height:960px;overflow:hidden}}
#stage>.f{{position:absolute;left:0;top:0;width:540px;border-radius:0;visibility:hidden}}
#stage>.f.on{{visibility:visible}}
#stage>.f.capl{{visibility:visible;background:none;z-index:5}}
</style></head><body>
{defs}
<div id="stage">{layers()}<div class="f nv capl"><div class="cap" id="cap"></div></div></div>
<script>{js}</script>
</body></html>
"""


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "animatic"), exist_ok=True)
    out = os.path.join(HERE, "animatic", "animatic.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page())
    print(f"wrote {out}: {round(END * FPS)} frames at {FPS} fps")
