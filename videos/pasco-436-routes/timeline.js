/* The music-only, beat-locked timeline. drawFrame(t) draws one frame at time t (seconds).
   BG (beat_grid.json, inlined by build_animatic.py) holds the tempo and every shot's start and end: the cut the
   approver sent back (47.4 s, no voiceover), with each cut moved to the nearest beat of a 120 BPM track, so every
   cut, every caption page and every count lands on the music.
   Caption pages start on a beat and hold at least two beats (one second); their words appear one by one on the
   music's grid: one every 8th note, or every 16th when that would take more than half the page. Shots come from the storyboard's own builders (shot3, shot9, endCard...),
   so the video and the frames match. Captions and the lines over scenes appear by opacity only: every word holds
   its place from the start, so nothing reflows or slides. */
const FPS=BG.fps,DUR=BG.dur,BEAT=60/BG.bpm,STEP=BEAT/4;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const glide=x=>{x=clamp(x);return x*(2-x)*.5+x*.5};          /* slow camera moves: almost linear, soft landing */
const fade=(t,t0,frames=3)=>clamp((t-t0)/(frames/FPS));
const rep=(s,a,b)=>{if(!s.includes(a))throw new Error('animatic hook missing: '+a.slice(0,60));return s.replace(a,b)};
const op=o=>o.toFixed(3);
const q16=t=>Math.round(t/STEP)*STEP;                         /* the nearest 16th note */
const S=i=>BG.shots[i-1],L=i=>S(i)[1]-S(i)[0];
BG.shots.forEach(([a,b],i)=>{if(Math.abs(a/BEAT-Math.round(a/BEAT))>1e-6||b<=a)throw new Error('shot '+(i+1)+' is off the beat')});

/* ---------- words ---------- */
function tokens(txt){const out=[];let em=false;
 txt.split(' ').forEach(w=>{let x=w,on=em,close=false;if(x.startsWith('*')){x=x.slice(1);on=em=true}if(x.includes('*')){x=x.replace('*','');close=true}out.push({w:x,em:on});if(close)em=false});return out}
/* Pages on the beat. A shot's beats are shared among its pages by syllables (the cumulative share is rounded to a
   whole beat, so the split stays close to the old one), and every page holds at least two beats, one second
   (2026-12-17: "That was" in shot 2 was on screen for 0.4 s). The first page starts on the cut. */
const MIN_PAGE=1.0,MIN_BEATS=Math.round(MIN_PAGE/BEAT);
/* A page may give its own word times, in beats from its start ([text, syllables, at]): used where a caption
   word lands with a counter (shots 8 and 9). */
function pager(shot,list){const [t0,t1]=S(shot),N=Math.round((t1-t0)/BEAT),W=list.reduce((a,p)=>a+p[1],0);
 if(list.length*MIN_BEATS>N)throw new Error('shot '+shot+': pages cannot each hold '+MIN_PAGE+' s');
 let c=0;const cum=[0,...list.map(p=>Math.round((c+=p[1])*N/W))];cum[cum.length-1]=N;
 const d=list.map((_,i)=>cum[i+1]-cum[i]);
 for(;;){const lo=d.findIndex(x=>x<MIN_BEATS);if(lo<0)break;const hi=d.indexOf(Math.max(...d));d[hi]--;d[lo]++}
 let b=0;return list.map(([txt,,at],i)=>{const s=t0+b*BEAT;b+=d[i];return{txt,s,e:t0+b*BEAT,at}})}
function times(p){if(p.tm)return p.tm;const n=tokens(p.txt).length;
 if(p.at){if(p.at.length!==n)throw new Error('word times do not match: '+p.txt);return p.tm=p.at.map(x=>p.s+x*BEAT)}
 const step=(n-1)*2*STEP<=.6*(p.e-p.s)+1e-9?2*STEP:STEP;   /* 8th notes; 16ths only when a page is short */
 return p.tm=Array.from({length:n},(_,i)=>p.s+i*step)}
function capAt(t,P){let cur=null;for(const p of P)if(t>=p.s)cur=p;if(!cur)return'';const tm=times(cur);
 return `<div class="cap">${tokens(cur.txt).map((k,i)=>{const o=op(fade(t,tm[i]));return k.em?`<b style="opacity:${o}">${k.w}</b>`:`<span style="opacity:${o}">${k.w}</span>`}).join(' ')}</div>`}
const wordsAt=(t,t0,txt,per=2*STEP)=>tokens(txt).map((k,i)=>{const o=op(fade(t,t0+i*per));return `<span${k.em?' class="g"':''} style="opacity:${o}">${k.w}</span>`}).join(' ');

const zoom=(html,s,ox,oy,tx=0,ty=0)=>rep(html,'<svg class="sc"',`<svg class="sc" style="transform:translate(${tx.toFixed(3)}%,${ty.toFixed(3)}%) scale(${s.toFixed(4)});transform-origin:${ox}% ${oy}%"`);
const RC=263.9;
const ringAt=p=>{const o=(RC*(1-clamp(p))).toFixed(1);let s=ring;
 s=rep(s,'<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8"/>',`<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 53.5)"/>`);
 s=rep(s,'<circle cx="50" cy="50" r="42" fill="#0A3260" stroke="#FCBA30" stroke-width="8"/>',`<circle cx="50" cy="50" r="42" fill="#0A3260"/><circle cx="50" cy="50" r="42" fill="none" stroke="#FCBA30" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 50)"/>`);
 return s};

/* caption pages: [text, spoken syllables] */
const P2=pager(2,[['That *was*',2],['Pasco County Schools’ *reality*.',9]]);
const P3=pager(3,[['The *data* showed some buses',5],['stopping *20 times*',4],['in *one neighborhood*,',4],['where *3 stops* would do.',5]]);   /* weights by reading time, not syllables */
const P4=pager(4,[['Then GPS showed something *bigger*.',6],['Of *51,525*',5],['*eligible students*,',4]]);
const P5=pager(5,[['*17,713* weren’t riding the bus at all.',10]]);
const P7=pager(7,[['So they *rebuilt*',5],['the plan around who *actually rides*.',10]]);
const P8=pager(8,[['*Average load* went',7],['from *77.5*',8],['to *111.3* students per bus.',13,[0,2,2.5,3,3.5]]]);
const P9=pager(9,[['Routes *dropped*',2],['from 436 to *273*.',15,[0,1,2,3]],['That’s *163 fewer*.',10]]);
const P10=pager(10,[['They did it *mid-year*,',5],['over *winter break*.',5]]);
const P11=pager(11,[['When *students* came back,',5],['it *worked*.',2]]);   /* "January" is in the line over the scene, so the caption no longer repeats it */
const P12=pager(12,[['Short on *drivers*?',4]]);
const P13=pager(13,[['The *answer* might already be',8],['in *your data*.',4]]);

/* Everything that moves on a count lands on the grid: the ring draws on beat 3 of the hook, the GPS markers step
   once a beat, the counters start on a beat and land on the next caption's downbeat. */
const SEG=[
 {t:S(1),f:(lt)=>{ANIM.drift=.05*lt;
   const o=1-clamp((lt-(L(1)-.3))/.3);  /* the hook is whole and still from frame 0, then fades out in place */
   return gfxCo(vs+ringAt(ease((lt-3*BEAT)/BEAT))+`<div class="hk" style="opacity:${op(o)}"><span>Not Enough Drivers</span><span>What Would You Do?</span></div>`)}},
 {t:S(2),f:(lt,t)=>{const p=glide(lt/L(2));
   return zoom(foot(aerial(),capAt(t,P2)),1+.06*p,55,45,-1.2*p,-.4*p)}},
 {t:S(3),f:(lt,t)=>{ANIM.drift=.05*lt;
   return gfx(shot3(t>=P3[3].s?'stops3':'stops',1+.02*glide(lt/L(3)))+capAt(t,P3))}},
 {t:S(4),f:(lt,t)=>{ANIM.drift=.05*lt;const n=Math.round(L(4)/BEAT)-1;ANIM.gps=.15+.85*Math.min(1,Math.floor(lt/BEAT+1e-6)/n);
   return gfx(shot4(1+.02*glide(lt/L(4)))+capAt(t,P4))}},
 {t:S(5),f:(lt,t)=>{ANIM.drift=.05*lt;
   const head=`<span class="x2g" style="opacity:${op(fade(lt,BEAT))}">17,713</span> <span style="opacity:${op(fade(lt,BEAT+2*STEP))}">of</span> <span style="opacity:${op(fade(lt,BEAT+4*STEP))}">51,525</span>`;
   return gfx(shot5(head,Math.round(34*ease((lt-BEAT)/(2*BEAT))))+capAt(t,P5))}},
 {t:S(6),f:(lt,t)=>{ANIM.dolly=.3*glide(lt/L(6));
   return foot(interior(false),`<div class="cap">${wordsAt(t,S(6)[0]+2*STEP,'Routes Planned for Students *Not Riding*')}</div>`)}},
 {t:S(7),f:(lt,t)=>{ANIM.dolly=.3*glide(lt/L(7));
   return foot(interior(true),capAt(t,P7))}},
 {t:S(8),f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P8[2].s,b=times(P8[2])[1],p=ease((t-a)/(b-a)),v=77.5+(111.3-77.5)*p;   /* lands as "111.3" appears */
   return gfx(shot8(v.toFixed(1),473+207*p,wordsAt(t,b+BEAT,'Up From 77.5'))+capAt(t,P8))}},
 {t:S(9),f:(lt,t)=>{ANIM.drift=.05*lt;
   const [,a,,b]=times(P9[1]),v=Math.round(436-163*ease((t-a)/(b-a))),few=times(P9[2])[2];   /* "436" to "273" */
   return gfx(shot9(`<span class="x2g" style="opacity:${op(fade(t,P9[1].s))}">${v}</span>`,wordsAt(t,few,'163 Fewer Routes'),1+.02*glide(lt/L(9)))+capAt(t,P9))}},
 {t:S(10),f:(lt,t)=>{const p=lt/L(10);ANIM.bus=30*glide(p);ANIM.fg=-320*p;ANIM.road=220*p;
   return foot(sunrise(),ovl(wordsAt(t,S(10)[0]+BEAT,'Planned in *4 Months*'))+capAt(t,P10))}},
 {t:S(11),f:(lt,t)=>zoom(foot(busStop(),ovl(wordsAt(t,S(11)[0]+BEAT,'Live in *January*'))+capAt(t,P11)),1+.04*glide(lt/L(11)),50,55)},
 {t:S(12),f:(lt,t)=>zoom(foot(depot(),capAt(t,P12)),1+.08*glide(lt/L(12)),50,61)},
 {t:S(13),f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.dash=ease(lt/(2*BEAT));
   return gfx(shot13(1+.02*glide(lt/L(13)))+capAt(t,P13))}},
 {t:[S(14)[0],DUR+1],f:(lt)=>{ANIM.drift=.04*lt;return endCard()}},
];

const frameEl=document.getElementById('frame');
window.drawFrame=t=>{ANIM={};uid=0;
 const g=SEG.find(s=>t>=s.t[0]-1e-9&&t<s.t[1]-1e-9)||SEG[SEG.length-1];
 frameEl.innerHTML=g.f(t-g.t[0],t);
 return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))};
window.TIMELINE={FPS,DUR,BPM:BG.bpm,frames:Math.round(DUR*FPS),cuts:SEG.map(s=>s.t[0]),pages:{P2,P3,P4,P5,P7,P8,P9,P10,P11,P12,P13}};
