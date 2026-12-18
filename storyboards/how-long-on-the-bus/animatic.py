#!/usr/bin/env python3
"""A low-res animatic page for video 4, built from the storyboard's own frames (build.py).

    python3 animatic.py                        writes animatic/animatic.html
    node ../why-school-buses-yellow/render_animatic.js animatic/animatic.html <frames dir>   one JPEG per frame, 540 x 960, 30 fps

The page shows one shot at a time on a 540 x 960 stage and exposes render(t), which draws the frame at t seconds.
Every cut sits on the 120 BPM half-second grid of the storyboard (0, 5, 8, 17, 23, 28 and 33.5 s; 39 s in all).
Captions carry the story in place of the voice. As in video 1, every caption page, shot 4's title and the end card
question come in word by word, one word every 8th note (16ths on a short page), each fading in over 3 frames in its
final place; the hook is whole from frame 0. Text moves by opacity only; shapes may move.
Every shot moves for its whole length: a camera push or a forward drive, a ride's bounce, people walking, a bus
driving the route, rings on the beat. Cuts are hard cuts on the beat, each scene settling in over 12 frames. The stopwatch is the thread: it starts in shot 1,
runs in shot 2, races to 60:00 in shot 3, rewinds to 45:00 and 30:00, and each time lands on the script's own
number and holds it. Shot 6 has no stopwatch: the script gives no ride time there. Shot 7 is end card concept B, the route clock: the gold route draws the long way round the dial with the bus riding its tip toward school, each stop popping as it passes.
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
END = 39.0
STARTS = [0.0, 5.0, 8.0, 17.0, 23.0, 28.0, 33.5]


def caption_pages():
    """The caption pages between the hook and the end card; the hook and the end card are part of their frames,
    and the line above the stopwatch in shot 4 is part of that frame too."""
    pages = []
    for a, b, text, mark in sb.CAPTIONS:
        a, b = float(a), float(b)
        if a == 0 or a >= 33.5 or text.startswith("Above the stopwatch"):
            continue
        main, _, sub = text.partition(" / ")
        t = html.escape(main)
        if mark:
            t = t.replace(html.escape(mark), "<b>" + html.escape(mark).replace(" ", "&nbsp;") + "</b>", 1)
        if sub:
            t += f'<span class="cs">{html.escape(sub)}</span>'
        # the owner's line break: "Higher chronic" on one line, "absenteeism" on the next
        t = t.replace("<b>chronic&nbsp;absenteeism</b>", "<b>chronic</b><br><b>absenteeism</b>")
        pages.append({"s": a, "e": b, "h": t})
    return pages


def layers():
    out = []
    # shot 7 is end card concept B, the route clock (your pick, 2026-12-18)
    for i, fr in enumerate(list(sb.FRAMES[:6]) + [sb.FR7B]):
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
const TAU=2*Math.PI;
// each cut lands on the beat with the new scene settling from 3.5% large over 12 frames (shapes only, never text)
const settle=lt=>1+0.035*(1-out3(prog(lt,0,12/FPS)));
const q=(n,k)=>L[n-1].querySelector(`[data-k="${k}"]`);
const qa=(n,sel)=>L[n-1].querySelector(sel);
// a group moves by dx, dy and scales about its own origin (data-ox, data-oy), optionally rotating
function gT(el,dx,dy,s,r){if(!el)return;const ox=+(el.dataset.ox||540),oy=+(el.dataset.oy||960);
  el.setAttribute('transform',`translate(${dx.toFixed(2)} ${dy.toFixed(2)}) translate(${ox} ${oy}) scale(${s.toFixed(4)})${r?` rotate(${r.toFixed(2)})`:''} translate(${-ox} ${-oy})`);}
function zoomAt(el,ox,oy,s,dy){if(!el)return;el.setAttribute('transform',`translate(0 ${(dy||0).toFixed(2)}) translate(${ox} ${oy}) scale(${s.toFixed(4)}) translate(${-ox} ${-oy})`);}
// text: opacity, and 12 px of rise at most
function textIn(el,lt,t0){if(!el)return;const p=out3(prog(lt,t0,6/FPS));el.style.opacity=p;el.style.transform=`translateY(${((1-p)*12/10.8).toFixed(3)}cqw)`;}
function hide(el){if(el)el.style.opacity=0;}
// words: every text node is split into one span a word, in place, so nothing reflows as they appear
function wordify(el){if(!el)return[];if(el._w)return el._w;const out=[];
  (function walk(n){[...n.childNodes].forEach(c=>{
    if(c.nodeType===3){const parts=c.textContent.split(/([ \u00a0]+)/);const fr=document.createDocumentFragment();
      parts.forEach(x=>{if(!x)return;if(/^[ \u00a0]+$/.test(x)){fr.appendChild(document.createTextNode(x));return;}
        const sp=document.createElement('span');sp.className='w';sp.textContent=x;sp.style.opacity=0;fr.appendChild(sp);out.push(sp);});
      c.replaceWith(fr);}
    else if(c.nodeType===1&&c.tagName!=='BR'&&c.tagName!=='I')walk(c);});})(el);
  return el._w=out;}
// one word every 8th note; 16ths when the 8ths would take more than 60% of the page
const STEP8=0.25;
function wordsIn(ws,lt,t0,len){const n=ws.length;const step=(n-1)*STEP8<=0.6*(len||99)?STEP8:STEP8/2;
  ws.forEach((w,i)=>{w.style.opacity=prog(lt,t0+i*step,3/FPS).toFixed(3);});}
// the stopwatch: readout as mm:ss and the gold arc as the share of an hour
const CIRC=2*Math.PI*92;
function sw(n,min){const g=q(n,'sw');if(!g)return;const tx=g.querySelector('text');
  const m=Math.max(0,min),mm=Math.floor(m),ss=Math.floor((m-mm)*60+1e-6);
  tx.textContent=String(mm).padStart(2,'0')+':'+String(ss).padStart(2,'0');
  const a=g.querySelector('[data-k="arc"]');if(a){a.setAttribute('stroke-dasharray',`${(CIRC*clamp(m/60,0,1)).toFixed(1)} ${CIRC.toFixed(1)}`);
    a.setAttribute('stroke-linecap',m>=60?'butt':'round');a.style.opacity=m>0.05?1:0;}}
// after a fast move the stopwatch keeps running in real time, one second a second
const run=(min,lt,t0)=>min+Math.max(0,lt-t0)/60;
// a ride's gentle bounce: two small sines, so it never loops visibly
const bob=(lt,amp,ph)=>amp*(0.7*Math.sin(TAU*1.7*lt+(ph||0))+0.3*Math.sin(TAU*3.1*lt+1.3*(ph||0)));

// shot 6: the merged route draws itself behind the bus, and the stops pop as the bus reaches them
const route=q(6,'route');const routePaths=route?[...route.querySelectorAll('path')]:[];
routePaths.forEach(p=>{const len=p.getTotalLength();p.dataset.len=len;p.style.strokeDasharray=`${len} ${len}`;});
const guide=routePaths[0], GLEN=guide?guide.getTotalLength():1;
const STOPS=[0,1,2,3].map(k=>{const el=q(6,'stop'+k);if(!el)return null;
  const x=+el.getAttribute('cx'),y=+el.getAttribute('cy');let best=0,bd=1e9;
  for(let i=0;i<=600;i++){const P=guide.getPointAtLength(GLEN*i/600);const d=Math.hypot(P.x-x,P.y-y);if(d<bd){bd=d;best=i/600;}}
  let t=0;while(t<5&&inOut(prog(t,0.3,4.4))<best-0.01)t+=1/300;
  return {el,f:best,t};});
const BUS6={x:520,y:930};
// the line above the caption keeps the house gap to whatever caption page sits under it
let SRC_GAP=null;

const SHOT={
  1:(lt)=>{ // dawn: the camera pushes in on the road while the bus comes on, and the stopwatch starts
    gT(q(1,'scene'),0,0,1+0.07*inOut(prog(lt,0,5)));
    gT(q(1,'bus'),0,bob(lt,1.2),0.78+0.22*inOut(prog(lt,0,5)));
    sw(1,lt*1.0);},
  2:(lt)=>{ // inside: the world outside streams back from the vanishing point, the cabin rocks, the riders sway
    const sc=q(2,'scene');zoomAt(sc,540,860,settle(lt)+0.05*prog(lt,0,3),bob(lt,3));
    zoomAt(q(2,'outside'),540,860,1+0.22*prog(lt,0,3));
    for(let i=0;i<6;i++){const k=q(2,'kid'+i);if(k)k.setAttribute('transform',`translate(${bob(lt,1.2,i*1.9).toFixed(2)} ${bob(lt,2.2,i*1.3+0.7).toFixed(2)})`);}
    sw(2,lerp(5,24,inOut(prog(lt,0,2.6))));},
  3:(lt)=>{ // the windshield: a long steady drive forward, the cab rocking, the clock racing to an hour
    zoomAt(q(3,'scene'),540,860,settle(lt),0);
    zoomAt(q(3,'outside'),540,860,1+0.42*prog(lt,0,9),0);
    const cab=q(3,'cab');if(cab)cab.setAttribute('transform',`translate(0 ${bob(lt,2.5).toFixed(2)})`);
    sw(3,lerp(24,60,inOut(prog(lt,0,1.4))));
    textIn(qa(3,'.srcl'),lt,0.2);},
  4:(lt)=>{ // the finding: the stopwatch grows into the hero, rewinds to 45, runs on and sends out a ring each bar
    const g=q(4,'sw').parentNode;const p=out3(prog(lt,0,16/FPS));const push=0.04*prog(lt,0.6,5.4);
    g.setAttribute('transform',`translate(540 ${lerp(500,836,p).toFixed(1)}) scale(${(lerp(1,1.7,p)+push).toFixed(4)}) translate(-540 -500)`);
    sw(4,lerp(60,45,inOut(prog(lt,0,1.2))));
    for(let k=0;k<3;k++){const c=q(4,'pulse'+k);if(!c)continue;const ph=((lt-1.2)/2+k/3);
      if(lt<1.2){c.setAttribute('opacity',0);continue;}const f=ph-Math.floor(ph);
      c.setAttribute('r',(215+170*out3(f)).toFixed(1));c.setAttribute('opacity',(0.55*(1-f)).toFixed(3));c.setAttribute('stroke-width',(5-3*f).toFixed(2));}
    const tt=qa(4,'.ttl');tt.style.opacity=1;wordsIn(wordify(tt),lt,0.5,1.0);
    const src=qa(4,'.srcl');if(lt<1.5)hide(src);else textIn(src,lt,1.5);},
  5:(lt)=>{ // arrival: the bus pulls in from the right and stops, the students walk up to the school
    gT(q(5,'scene'),0,0,settle(lt)+0.05*inOut(prog(lt,0,5)));
    const pb=out3(prog(lt,0,1.8));gT(q(5,'bus'),340*(1-pb),pb<1?bob(lt,1.5):0,1);
    for(let i=0;i<3;i++){const k=q(5,'walk'+i);if(!k)continue;const w=prog(lt,0.6+0.35*i,4.6-0.35*i);
      const step=Math.abs(Math.sin(TAU*1.0*(lt+i*0.33)))*4*(w>0&&w<1?1:0);
      gT(k,(i-1)*-8*w,-70*w-step,1-0.16*w);}
    sw(5,lerp(45,30,inOut(prog(lt,0,1.0))));},
  6:(lt)=>{ // the merged route: the bus drives it, drawing gold behind it; the old short routes dim
    const p=inOut(prog(lt,0.3,4.4));
    routePaths.forEach(el=>{el.style.strokeDashoffset=(+el.dataset.len*(1-p)).toFixed(1);});
    const b=q(6,'before');if(b)b.setAttribute('opacity',(0.8-0.5*p).toFixed(2));
    const bus=q(6,'bus');
    if(bus&&guide){const L0=GLEN*p,P=guide.getPointAtLength(L0),A=guide.getPointAtLength(Math.max(0,L0-3)),B=guide.getPointAtLength(Math.min(GLEN,L0+3));
      const head=Math.atan2(B.y-A.y,B.x-A.x)*180/Math.PI;
      bus.setAttribute('transform',`translate(${(P.x-BUS6.x).toFixed(2)} ${(P.y-BUS6.y).toFixed(2)}) rotate(${(head-180).toFixed(2)} ${BUS6.x} ${BUS6.y})`);
      bus.style.opacity=1;}
    STOPS.forEach(s=>{if(!s)return;const age=lt-s.t;const reached=age>=0;
      const sc=reached?(age<0.25?lerp(0.4,1.25,age/0.25):lerp(1.25,1,clamp((age-0.25)/0.2,0,1))):0.4;
      s.el.style.opacity=reached?1:0.35;gT(s.el,0,0,sc);});
    },
  7:(lt)=>{ // end card B, the route clock: the gold route draws clockwise from home with the bus at its tip,
    // each stop pops as the bus passes, and the bus stops short of school with the dashed road still ahead
    const RB=q(7,'routeB');if(RB){const cx=540,cy=1075,r=165,p=inOut(prog(lt,0.3,3.0)),a=40+260*p;
      const pt=d=>[cx+r*Math.sin(d*Math.PI/180),cy-r*Math.cos(d*Math.PI/180)];
      [...RB.querySelectorAll('path')].forEach(el=>{const len=el.getTotalLength();el.style.strokeDasharray=`${len} ${len}`;el.style.strokeDashoffset=(len*(1-p)).toFixed(1);});
      RB.style.opacity=p>0.005?1:0;
      const [bx,by]=pt(a),bus=q(7,'bus');const idle=p>=1?bob(lt,0.8):0;
      bus.setAttribute('transform',`translate(${bx.toFixed(2)} ${(by+idle).toFixed(2)}) rotate(${a.toFixed(2)})`);
      for(let k=0;k<8;k++){const st=q(7,'stopB'+k);if(!st)continue;const sa=+st.dataset.a;
        let tr=0;while(tr<4&&40+260*inOut(prog(tr,0.3,3.0))<sa)tr+=1/120;const age=lt-tr;
        const sc=age<0?0.4:(age<0.25?lerp(0.4,1.25,age/0.25):lerp(1.25,1,clamp((age-0.25)/0.2,0,1)));
        st.style.opacity=age<0?0.35:1;gT(st,0,0,sc);}
      const d=q(7,'dashB');if(d)d.style.strokeDashoffset=(-lt*40).toFixed(1);
      const e=qa(7,'.end');e.style.opacity=1;const lg=e.querySelector('.lgb');if(lg)lg.style.opacity=prog(lt,0.2,6/FPS);
      wordsIn(wordify(e),lt,0.45,5);textIn(qa(7,'.endurl'),lt,3.6);return;}
    const pb=out3(prog(lt,0,1.4));gT(q(7,'bus'),620*(1-pb),pb<1?bob(lt,1.5):bob(lt,0.8),1);
    const d=q(7,'dash');if(d)d.style.strokeDashoffset=(lt*80).toFixed(1);
    const e=qa(7,'.end');e.style.opacity=1;const lg=e.querySelector('.lgb');if(lg)lg.style.opacity=prog(lt,0.2,6/FPS);
    wordsIn(wordify(e),lt,0.45,5);textIn(qa(7,'.endurl'),lt,3.6);}
};
function shotAt(t){let k=0;for(let i=0;i<STARTS.length;i++)if(t>=STARTS[i]-1e-6)k=i;return k+1;}
function placeSrc(n){ // keep the source line its gap above the caption page that is up now
  const s=qa(n,'.srcl');if(!s||SRC_GAP===null||!capEl.firstChild)return;
  const st=document.getElementById('stage').getBoundingClientRect(),cr=capEl.getBoundingClientRect();
  s.style.top=(cr.top-st.top-SRC_GAP-s.offsetHeight).toFixed(1)+'px';}
function render(t){
  const n=shotAt(t), lt=t-STARTS[n-1];
  // hard cuts on the beat; the stopwatch holds its place across them
  L.forEach((el,i)=>{el.style.visibility=i+1===n?'visible':'hidden';});
  SHOT[n](lt);
  // captions: a page builds word by word on the beat and never moves
  const c=CAPS.find(c=>t>=c.s-1e-6&&t<c.e-1e-6);
  if(c){if(capEl.dataset.s!==String(c.s)){capEl.innerHTML=c.h;capEl.dataset.s=String(c.s);capEl._w=null;}
    capEl.style.opacity=1;wordsIn(wordify(capEl),t,c.s,c.e-c.s);}
  else{capEl.innerHTML='';capEl.dataset.s='';}
}
// measure the house gap once, on the page the storyboard placed shot 4's source line for
(function(){const c=CAPS.find(c=>c.s===18.5);const s=qa(4,'.srcl');if(!c||!s)return;
  capEl.innerHTML=c.h;const st=document.getElementById('stage').getBoundingClientRect();
  SRC_GAP=capEl.getBoundingClientRect().top-st.top-(s.getBoundingClientRect().bottom-st.top);
  capEl.innerHTML='';})();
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
