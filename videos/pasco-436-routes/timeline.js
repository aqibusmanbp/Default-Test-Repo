/* The voice-timed timeline. drawFrame(t) draws one frame at time t (seconds).
   VT (voice_timing.json, written by scratch_audio.py timing and inlined by build_animatic.py) gives every shot's
   start and end and every caption page's times: a page appears just before its phrase is spoken and holds at least
   one second, and its words appear one by one, spread by syllables over the phrase as it is spoken.
   Shots come from the storyboard's own builders (shot3, shot9, endCard...), so the video and the frames match.
   Captions and the lines over scenes appear by opacity only: every word holds its place from the start, so
   nothing reflows or slides. */
const FPS=VT.FPS,DUR=VT.DUR;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const glide=x=>{x=clamp(x);return x*(2-x)*.5+x*.5};          /* slow camera moves: almost linear, soft landing */
const fade=(t,t0,frames=3)=>clamp((t-t0)/(frames/FPS));
const rep=(s,a,b)=>{if(!s.includes(a))throw new Error('animatic hook missing: '+a.slice(0,60));return s.replace(a,b)};
const op=o=>o.toFixed(3);

/* ---------- words ---------- */
const SYL={'20':2,'3':1,'4':1,'51,525':12,'17,713':10,'77.5':6,'111.3':8,'436':6,'273':7,'163':6,'GPS':3};
const syl=w=>{const k=w.replace(/^[^\w]+|[^\w]+$/g,'');if(SYL[k])return SYL[k];
 return Math.max(1,(k.toLowerCase().replace(/’.*$/,'').replace(/([^aeiouy])e$/,'$1').match(/[aeiouy]+/g)||[]).length)};
function tokens(txt){const out=[];let em=false;
 txt.split(' ').forEach(w=>{let x=w,on=em,close=false;if(x.startsWith('*')){x=x.slice(1);on=em=true}if(x.includes('*')){x=x.replace('*','');close=true}out.push({w:x,em:on});if(close)em=false});return out}
/* Page times come from the voice (VT.pages): s and e are when the page is on screen, v and d when its phrase
   is spoken. Every page holds at least one second (2026-12-17: "That was" in shot 2 was on screen for 0.4 s). */
const MIN_PAGE=1.0;
function times(p){if(p.tm)return p.tm;const tk=tokens(p.txt),W=tk.reduce((a,k)=>a+syl(k.w),0),span=p.d*.9;let c=0;
 return p.tm=tk.map(k=>{const t=p.v+span*c/W;c+=syl(k.w);return t})}
function capAt(t,P){let cur=null;for(const p of P)if(t>=p.s)cur=p;if(!cur)return'';const tm=times(cur);
 return `<div class="cap">${tokens(cur.txt).map((k,i)=>{const o=op(fade(t,tm[i]));return k.em?`<b style="opacity:${o}">${k.w}</b>`:`<span style="opacity:${o}">${k.w}</span>`}).join(' ')}</div>`}
const wordsAt=(t,t0,txt,per=.14)=>tokens(txt).map((k,i)=>{const o=op(fade(t,t0+i*per));return `<span${k.em?' class="g"':''} style="opacity:${o}">${k.w}</span>`}).join(' ');

const zoom=(html,s,ox,oy,tx=0,ty=0)=>rep(html,'<svg class="sc"',`<svg class="sc" style="transform:translate(${tx.toFixed(3)}%,${ty.toFixed(3)}%) scale(${s.toFixed(4)});transform-origin:${ox}% ${oy}%"`);
const RC=263.9;
const ringAt=p=>{const o=(RC*(1-clamp(p))).toFixed(1);let s=ring;
 s=rep(s,'<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8"/>',`<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 53.5)"/>`);
 s=rep(s,'<circle cx="50" cy="50" r="42" fill="#0A3260" stroke="#FCBA30" stroke-width="8"/>',`<circle cx="50" cy="50" r="42" fill="#0A3260"/><circle cx="50" cy="50" r="42" fill="none" stroke="#FCBA30" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 50)"/>`);
 return s};

/* caption pages, from the voice */
const {P2,P3,P4,P5,P7,P8,P9,P10,P11,P12,P13}=VT.pages;
Object.values(VT.pages).flat().forEach(p=>{if(p.e-p.s<MIN_PAGE-1e-6)throw new Error('page under '+MIN_PAGE+' s: '+p.txt)});
const S=i=>VT.shots[i-1],L=i=>S(i)[1]-S(i)[0];

const SEG=[
 {t:S(1),f:(lt)=>{ANIM.drift=.05*lt;
   const o=1-clamp((lt-(L(1)-.3))/.3);  /* the hook is whole and still from frame 0, then fades out in place */
   return gfxCo(vs+ringAt(ease((lt-1.5)/.5))+`<div class="hk" style="opacity:${op(o)}"><span>Not Enough Drivers</span><span>What Would You Do?</span></div>`)}},
 {t:S(2),f:(lt,t)=>{const p=glide(lt/L(2));
   return zoom(foot(aerial(),capAt(t,P2)),1+.06*p,55,45,-1.2*p,-.4*p)}},
 {t:S(3),f:(lt,t)=>{ANIM.drift=.05*lt;
   return gfx(shot3(t>=P3[3].s?'stops3':'stops',1+.02*glide(lt/L(3)))+capAt(t,P3))}},
 {t:S(4),f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.gps=.15+.85*Math.min(1,Math.floor(lt/(L(4)/10))/9);
   return gfx(shot4(1+.02*glide(lt/L(4)))+capAt(t,P4))}},
 {t:S(5),f:(lt,t)=>{ANIM.drift=.05*lt;
   const head=`<span class="x2g" style="opacity:${op(fade(lt,.25))}">17,713</span> <span style="opacity:${op(fade(lt,.39))}">of</span> <span style="opacity:${op(fade(lt,.53))}">51,525</span>`;
   return gfx(shot5(head,Math.round(34*ease((lt-.25)/1)))+capAt(t,P5))}},
 {t:S(6),f:(lt,t)=>{ANIM.dolly=.3*glide(lt/L(6));
   return foot(interior(false),`<div class="cap">${wordsAt(t,S(6)[0]+.3,'Routes Planned for Students *Not Riding*',.2)}</div>`)}},
 {t:S(7),f:(lt,t)=>{ANIM.dolly=.3*glide(lt/L(7));
   return foot(interior(true),capAt(t,P7))}},
 {t:S(8),f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P8[2].v,p=ease((t-a)/1.2),v=77.5+(111.3-77.5)*p;
   return gfx(shot8(v.toFixed(1),473+207*p,wordsAt(t,a+1.4,'Up From 77.5',.16))+capAt(t,P8))}},
 {t:S(9),f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P9[1].v+.3,b=P9[1].v+P9[1].d,v=Math.round(436-163*ease((t-a)/(b-a))),few=times(P9[2])[2];
   return gfx(shot9(`<span class="x2g" style="opacity:${op(fade(t,a))}">${v}</span>`,wordsAt(t,few,'163 Fewer Routes',.16),1+.02*glide(lt/L(9)))+capAt(t,P9))}},
 {t:S(10),f:(lt,t)=>{const p=lt/L(10);ANIM.bus=30*glide(p);ANIM.fg=-320*p;ANIM.road=220*p;
   return foot(sunrise(),ovl(wordsAt(t,S(10)[0]+.3,'Planned in *4 Months*',.2))+capAt(t,P10))}},
 {t:S(11),f:(lt,t)=>zoom(foot(busStop(),ovl(wordsAt(t,S(11)[0]+.3,'Live in *January*',.2))+capAt(t,P11)),1+.04*glide(lt/L(11)),50,55)},
 {t:S(12),f:(lt,t)=>zoom(foot(depot(),capAt(t,P12)),1+.08*glide(lt/L(12)),50,61)},
 {t:S(13),f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.dash=ease(lt/1.2);
   return gfx(shot13(1+.02*glide(lt/L(13)))+capAt(t,P13))}},
 {t:[S(14)[0],DUR+1],f:(lt)=>{ANIM.drift=.04*lt;return endCard()}},
];

const frameEl=document.getElementById('frame');
window.drawFrame=t=>{ANIM={};uid=0;
 const g=SEG.find(s=>t>=s.t[0]-1e-9&&t<s.t[1]-1e-9)||SEG[SEG.length-1];
 frameEl.innerHTML=g.f(t-g.t[0],t);
 return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))};
window.TIMELINE={FPS,DUR,frames:Math.round(DUR*FPS),cuts:SEG.map(s=>s.t[0]),pages:{P2,P3,P4,P5,P7,P8,P9,P10,P11,P12,P13}};
