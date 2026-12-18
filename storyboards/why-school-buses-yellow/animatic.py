#!/usr/bin/env python3
"""A low-res animatic page for video 3, built from the storyboard's own frames (build.py).

    python3 animatic.py                        writes animatic/animatic.html
    node render_animatic.js animatic/animatic.html <frames dir>    one JPEG per frame at 540 x 960, 30 fps

The page shows one shot at a time on a 540 x 960 stage and exposes render(t), which draws the frame at t seconds.
Captions carry the story in place of the voice. Every shot starts on a beat of a 120 BPM bed (the half-second grid),
so shot 2 starts at 1.5 s, not the script's 1.4 s, and the end card holds to 33 s for the music's fade.
Motion follows each shot's Motion note: text fades by opacity and rises 12 px at most; shapes may move.
"""
import html
import json
import os
import re

import build as sb

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
END = 33.0
# shot starts on the 0.5 s beat grid (script times, with 1.4 moved to 1.5)
STARTS = [0.0, 1.5, 4.0, 6.0, 9.0, 11.5, 14.0, 18.0, 21.0, 22.5, 25.0, 27.0, 29.0]


def caption_pages():
    pages = []
    for a, b, text, mark in sb.CAPTIONS:
        a, b = float(a), float(b)
        a = 1.5 if a == 1.4 else a
        b = 1.5 if b == 1.4 else b
        t = html.escape(text)
        if mark:
            t = t.replace(html.escape(mark), f"<b>{html.escape(mark)}</b>", 1)
        pages.append({"s": a, "e": b, "h": t})
    return pages


def layers():
    out = []
    for i, fr in enumerate(sb.FRAMES):
        body = re.sub(r'<div class="cap">.*?</div>', "", fr["f"]())
        cls = "f" + (" ft" if fr.get("ft") else "")
        out.append(f'<div class="{cls}" data-shot="{i + 1}">{body}</div>')
    return "".join(out)


JS = r"""
const FPS=__FPS__, END=__END__, STARTS=__STARTS__, CAPS=__CAPS__;
const L=[...document.querySelectorAll('#stage>.f[data-shot]')];
const capEl=document.getElementById('cap');
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const prog=(t,t0,d)=>clamp((t-t0)/d,0,1);
const out3=p=>1-Math.pow(1-p,3);
const inOut=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const backOut=p=>{const c1=1.5,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);};   // shapes only
const q=(n,k)=>L[n-1].querySelector(`[data-k="${k}"]`);
const qa=(n,sel)=>L[n-1].querySelector(sel);
function gT(el,dx,dy,s){if(!el)return;const ox=+(el.dataset.ox||0),oy=+(el.dataset.oy||0);
  el.setAttribute('transform',`translate(${dx} ${dy}) translate(${ox} ${oy}) scale(${s}) translate(${-ox} ${-oy})`);}
function textIn(el,t,t0){if(!el)return;const p=out3(prog(t,t0,6/FPS));el.style.opacity=p;el.style.transform=`translateY(${((1-p)*12/10.8).toFixed(3)}cqw)`;}
function fadeIn(el,t,t0,frames){if(!el)return;el.style.opacity=prog(t,t0,frames/FPS);}
function push(n,s,dx){const sc=qa(n,'svg.sc');sc.style.transformOrigin='50% 60%';sc.style.transform=`translateX(${dx||0}cqw) scale(${s})`;}
// the fan's strips open from the rivet: scale each rotate() angle
const fan=q(5,'fan');const fanEls=[...fan.querySelectorAll('[transform^="rotate("]')].map(el=>{const m=el.getAttribute('transform').match(/rotate\(([-\d.]+) ([-\d.]+) ([-\d.]+)\)/);return {el,a:+m[1],cx:m[2],cy:m[3]};});
const counter5=qa(5,'.tt.num'), counter6=qa(6,'.tt.num');
function shotAt(t){let k=0;for(let i=0;i<STARTS.length;i++)if(t>=STARTS[i]-1e-6)k=i;return k+1;}
function render(t){
  const n=shotAt(t), lt=t-STARTS[n-1];
  L.forEach((el,i)=>{el.classList.toggle('on',i+1===n);el.style.opacity='';el.style.clipPath='';el.style.zIndex='';});
  // shot 1 to 2: a 6-frame cross-fade (same bus, same ground): the question fades as the town comes in
  if(n===2&&lt<6/FPS){L[0].classList.add('on');L[1].style.opacity=lt/(6/FPS);L[1].style.zIndex=2;}
  // shot 9 to 10: one hard-edged diagonal wipe, 10 frames
  if(n===10&&lt<10/FPS){L[8].classList.add('on');const p=inOut(lt/(10/FPS));const top=(p*1.6-0.3)*100,bot=top-30;
    L[9].style.clipPath=`polygon(0 0, ${top}% 0, ${bot}% 100%, 0 100%)`;L[9].style.zIndex=2;}
  // shot 1 and 2: a slow push on the scene, continuous across the cross-fade
  if(n<=2){const s=1+0.04*clamp(t/4,0,1);push(1,s);push(2,s);}
  if(n===2){gT(q(2,'town'),0,140*(1-out3(prog(lt,0,8/FPS))),1);
    const sb=q(2,'stampb'),st=q(2,'stampt'),p=prog(lt,0.5,4/FPS);gT(sb,0,0,1.18-0.18*out3(p));sb.style.opacity=p>0?1:0;st.style.opacity=p;}
  if(n===3){[['veh0',0],['veh1',1.3],['veh2',2.6]].forEach(([k,ph])=>{gT(q(3,k),-110+110*lt,2*Math.sin(2*Math.PI*3.5*lt+ph),1);});}
  if(n===4){textIn(qa(4,'.eb'),t,STARTS[3]);textIn(qa(4,'.tt'),t,STARTS[3]+3/FPS);}
  if(n===5){const p=out3(prog(lt,0,12/FPS));fanEls.forEach(o=>o.el.setAttribute('transform',`rotate(${(o.a*p).toFixed(2)} ${o.cx} ${o.cy})`));
    counter5.textContent=String(Math.round(50*out3(prog(lt,0,18/FPS))));}
  if(n===6){counter6.textContent=String(Math.round(50-49*out3(prog(lt,0,1.5))));
    const c=q(6,'check'),p=prog(lt,1.5,8/FPS);gT(c,0,0,p>0?backOut(p):0.001);fadeIn(qa(6,'.cl'),t,STARTS[5]+1.5,6);}
  if(n===7){gT(q(7,'fogbus'),0,0,0.78+0.22*inOut(prog(lt,0,4)));textIn(qa(7,'.tt'),t,STARTS[6]+9/FPS);}
  if(n>=8&&n<=10){textIn(qa(n,'.tt'),t,STARTS[n-1]+(n===10?10:3)/FPS);}
  if(n===8){const g=q(8,'tag'),p=out3(prog(lt,2.0,4/FPS));gT(g,0,-16*(1-p),1);g.style.opacity=p;}
  if(n===9){const sb=q(9,'stampb'),st=q(9,'stampt'),p=prog(lt,0,4/FPS);gT(sb,0,0,1.18-0.18*out3(p));sb.style.opacity=p>0?1:0;st.style.opacity=p;}
  if(n===11){gT(q(11,'bus'),560*(1-out3(prog(lt,0,1.3))),0,1);textIn(qa(11,'.tt'),t,STARTS[10]+9/FPS);}
  if(n===12){const p=inOut(prog(lt,0,2));push(12,1+0.04*p,-2.2*p);}
  if(n===13){textIn(qa(13,'.ph'),t,STARTS[12]);gT(q(13,'bus'),700*(1-out3(prog(lt,0.3,1.4))),0,1);
    textIn(qa(13,'.ef'),t,STARTS[12]+1.0);textIn(qa(13,'.url'),t,STARTS[12]+1.2);}
  // captions: a page appears whole with a 4-frame fade and never moves
  const c=CAPS.find(c=>t>=c.s-1e-6&&t<c.e-1e-6);
  if(c){if(capEl.dataset.s!==String(c.s)){capEl.innerHTML=c.h;capEl.dataset.s=String(c.s);}capEl.style.opacity=prog(t,c.s,4/FPS);}
  else{capEl.innerHTML='';capEl.dataset.s='';}
}
window.render=render;window.FRAMES_TOTAL=Math.round(END*FPS);
render(0);
"""


def page():
    lg = dict(N=sb.b64("assets/logo-navy.png"), M=sb.b64("assets/logo-navy-mono.png"), W=sb.b64("assets/logo-white.png"))
    js = (JS.replace("__FPS__", str(FPS)).replace("__END__", str(END)).replace("__STARTS__", json.dumps(STARTS))
          .replace("__CAPS__", json.dumps(caption_pages(), ensure_ascii=False)))
    defs = sb.DEFS.replace("</defs>", sb.side_symbol() + sb.front_symbol() + "</defs>")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Why are school buses yellow? Animatic</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>:root{{--lgN:url(data:image/png;base64,{lg['N']});--lgM:url(data:image/png;base64,{lg['M']});--lgW:url(data:image/png;base64,{lg['W']})}}{sb.CSS}
html,body{{margin:0;background:#FFFDF8}}
#stage{{position:relative;width:540px;height:960px;overflow:hidden}}
#stage>.f{{position:absolute;left:0;top:0;width:540px;border-radius:0;visibility:hidden}}
#stage>.f.on{{visibility:visible}}
#stage>.f.capl{{visibility:visible;background:none;z-index:5}}
</style></head><body>
{defs}
<div id="stage">{layers()}<div class="f capl"><div class="cap" id="cap"></div></div></div>
<script>{js}</script>
</body></html>
"""


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "animatic"), exist_ok=True)
    out = os.path.join(HERE, "animatic", "animatic.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page())
    print(f"wrote {out}: {round(END * FPS)} frames at {FPS} fps")
