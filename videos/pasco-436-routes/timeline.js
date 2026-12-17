/* The planned 47.4 s timeline. drawFrame(t) draws one frame at time t (seconds).
   Shots come from the storyboard's own builders (shot3, shot9, endCard...), so the video and the frames match.
   Captions and the lines over scenes appear word by word, by opacity only: every word holds its place from
   the start, so nothing reflows or slides. Word times are spread by spoken syllables. */
const FPS=30,DUR=47.4;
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
/* Page times follow spoken syllables, but every page holds at least MIN_PAGE seconds so it can be read:
   short pages get the floor and the rest of the time is shared by syllables (2026-12-17, "That was" in shot 2
   was on screen for 0.4 s). */
const MIN_PAGE=1.0;
function pager(t0,t1,list,a=.1,b=.25){const lo=t0+a,hi=t1-b,T=hi-lo;
 if(list.length*MIN_PAGE>T+1e-9)throw new Error('pages cannot each hold '+MIN_PAGE+' s: '+list.map(l=>l[0]).join(' / '));
 const fix=new Set();let d;
 for(;;){const free=list.filter((_,i)=>!fix.has(i)),W=free.reduce((s,p)=>s+p[1],0),left=T-fix.size*MIN_PAGE;
  d=list.map((p,i)=>fix.has(i)?MIN_PAGE:left*p[1]/W);const lowI=d.findIndex((x,i)=>!fix.has(i)&&x<MIN_PAGE-1e-9);if(lowI<0)break;
  d.forEach((x,i)=>{if(!fix.has(i)&&x<MIN_PAGE)fix.add(i)})}
 let c=lo;const P=list.map(([txt],i)=>{const s=c;c+=d[i];return{s,txt}});P.forEach((p,i)=>{p.e=i+1<P.length?P[i+1].s:hi});return P}
function times(p){if(p.tm)return p.tm;const tk=tokens(p.txt),W=tk.reduce((a,k)=>a+syl(k.w),0),span=(p.e-p.s)*.85;let c=0;
 return p.tm=tk.map(k=>{const t=p.s+span*c/W;c+=syl(k.w);return t})}
function capAt(t,P){let cur=null;for(const p of P)if(t>=p.s)cur=p;if(!cur)return'';const tm=times(cur);
 return `<div class="cap">${tokens(cur.txt).map((k,i)=>{const o=op(fade(t,tm[i]));return k.em?`<b style="opacity:${o}">${k.w}</b>`:`<span style="opacity:${o}">${k.w}</span>`}).join(' ')}</div>`}
const wordsAt=(t,t0,txt,per=.14)=>tokens(txt).map((k,i)=>{const o=op(fade(t,t0+i*per));return `<span${k.em?' class="g"':''} style="opacity:${o}">${k.w}</span>`}).join(' ');

const zoom=(html,s,ox,oy,tx=0,ty=0)=>rep(html,'<svg class="sc"',`<svg class="sc" style="transform:translate(${tx.toFixed(3)}%,${ty.toFixed(3)}%) scale(${s.toFixed(4)});transform-origin:${ox}% ${oy}%"`);
const RC=263.9;
const ringAt=p=>{const o=(RC*(1-clamp(p))).toFixed(1);let s=ring;
 s=rep(s,'<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8"/>',`<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 53.5)"/>`);
 s=rep(s,'<circle cx="50" cy="50" r="42" fill="#0A3260" stroke="#FCBA30" stroke-width="8"/>',`<circle cx="50" cy="50" r="42" fill="#0A3260"/><circle cx="50" cy="50" r="42" fill="none" stroke="#FCBA30" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 50)"/>`);
 return s};

/* caption pages: [text, spoken syllables] */
const P2=pager(3,5.6,[['That was',2],['Pasco County Schools’ *reality*.',9]]);
const P3=pager(5.6,11.4,[['The data showed some buses',7],['stopping *20 times*',5],['in one neighborhood,',5],['where *3 stops* would do.',5]]);
const P4=pager(11.4,15.4,[['Then GPS showed something *bigger*.',9],['Of *51,525*',12],['eligible students,',6]]);
const P5=pager(15.4,19.8,[['*17,713* weren’t riding the bus at all.',10]]);
const P7=pager(22,25.2,[['So they rebuilt',4],['the plan around who *actually rides*.',10]]);
const P8=pager(25.2,30,[['Average load went',5],['from 77.5',8],['to *111.3* students per bus.',13]]);
const P9=pager(30,35.4,[['Routes dropped',2],['from 436 to *273*.',15],['That’s *163 fewer*.',10]]);
const P10=pager(35.4,38,[['They did it mid-year,',5],['over *winter break*.',5]]);
const P11=pager(38,40.8,[['When students',3],['came back in January, it *worked*.',9]]);
const P12=pager(40.8,42.6,[['Short on *drivers*?',4]]);
const P13=pager(42.6,45.4,[['The answer might already be',8],['in *your data*.',4]]);

const SEG=[
 {t:[0,3],f:(lt)=>{ANIM.drift=.05*lt;
   const o=1-clamp((lt-2.7)/.3);          /* the hook is whole and still from frame 0, then fades out in place */
   return gfxCo(vs+ringAt(ease((lt-1.5)/.5))+`<div class="hk" style="opacity:${op(o)}"><span>Not Enough Drivers</span><span>What Would You Do?</span></div>`)}},
 {t:[3,5.6],f:(lt,t)=>{const p=glide(lt/2.6);
   return zoom(foot(aerial(),capAt(t,P2)),1+.06*p,55,45,-1.2*p,-.4*p)}},
 {t:[5.6,11.4],f:(lt,t)=>{ANIM.drift=.05*lt;
   return gfx(shot3(t>=P3[3].s?'stops3':'stops',1+.02*glide(lt/5.8))+capAt(t,P3))}},
 {t:[11.4,15.4],f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.gps=.15+.85*Math.min(1,Math.floor(lt/.4)/9);
   return gfx(shot4(1+.02*glide(lt/4))+capAt(t,P4))}},
 {t:[15.4,19.8],f:(lt,t)=>{ANIM.drift=.05*lt;
   const head=`<span class="x2g" style="opacity:${op(fade(lt,.25))}">17,713</span> <span style="opacity:${op(fade(lt,.39))}">of</span> <span style="opacity:${op(fade(lt,.53))}">51,525</span>`;
   return gfx(shot5(head,Math.round(34*ease((lt-.25)/1)))+capAt(t,P5))}},
 {t:[19.8,22],f:(lt,t)=>{ANIM.dolly=.3*glide(lt/2.2);
   return foot(interior(false),`<div class="cap">${wordsAt(t,20.1,'Routes Planned for Students *Who Weren’t Riding*')}</div>`)}},
 {t:[22,25.2],f:(lt,t)=>{ANIM.dolly=.3*glide(lt/3.2);
   return foot(interior(true),capAt(t,P7))}},
 {t:[25.2,30],f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P8[2].s,p=ease((t-a)/.9),v=77.5+(111.3-77.5)*p;
   return gfx(shot8(v.toFixed(1),473+207*p,wordsAt(t,a+1,'Up From 77.5',.12))+capAt(t,P8))}},
 {t:[30,35.4],f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P9[1].s+.3,b=P9[2].s-.15,v=Math.round(436-163*ease((t-a)/(b-a))),few=times(P9[2])[2];
   return gfx(shot9(`<span class="x2g" style="opacity:${op(fade(t,a))}">${v}</span>`,wordsAt(t,few,'163 Fewer Routes',.12),1+.02*glide(lt/5.4))+capAt(t,P9))}},
 {t:[35.4,38],f:(lt,t)=>{const p=lt/2.6;ANIM.bus=30*glide(p);ANIM.fg=-320*p;ANIM.road=220*p;
   return foot(sunrise(),ovl(wordsAt(t,35.7,'Planned in 4 Months'),op(fade(t,35.7)))+capAt(t,P10))}},
 {t:[38,40.8],f:(lt,t)=>zoom(foot(busStop(),ovl(wordsAt(t,38.3,'Live in *January*'),op(fade(t,38.3)))+capAt(t,P11)),1+.04*glide(lt/2.8),50,55)},
 {t:[40.8,42.6],f:(lt,t)=>zoom(foot(depot(),capAt(t,P12)),1+.08*glide(lt/1.8),50,61)},
 {t:[42.6,45.3],f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.dash=ease(lt/1.2);
   return gfx(shot13(1+.02*glide(lt/2.7))+capAt(t,P13))}},
 {t:[45.3,DUR+1],f:(lt)=>{ANIM.drift=.04*lt;return endCard()}},
];

const frameEl=document.getElementById('frame');
window.drawFrame=t=>{ANIM={};uid=0;
 const g=SEG.find(s=>t>=s.t[0]-1e-9&&t<s.t[1]-1e-9)||SEG[SEG.length-1];
 frameEl.innerHTML=g.f(t-g.t[0],t);
 return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))};
window.TIMELINE={FPS,DUR,frames:Math.round(DUR*FPS),cuts:SEG.map(s=>s.t[0]),pages:{P2,P3,P4,P5,P7,P8,P9,P10,P11,P12,P13}};
