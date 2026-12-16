/* The planned 47.4 s timeline. drawFrame(t) draws one frame at time t (seconds).
   Captions are paged to the planned voiceover: each page appears whole with a 4-frame fade.
   Page start times are spread by the spoken syllables of each page inside the beat. */
const FPS=30,DUR=47.4;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const glide=x=>{x=clamp(x);return x*(2-x)*.5+x*.5};          /* slow camera moves: almost linear, soft landing */
const fade=(t,t0,frames=4)=>clamp((t-t0)/(frames/FPS));
const rep=(s,a,b)=>{if(!s.includes(a))throw new Error('animatic hook missing: '+a.slice(0,60));return s.replace(a,b)};

function pager(t0,t1,list,a=.1,b=.25){const W=list.reduce((s,p)=>s+p[1],0);let c=0;const lo=t0+a,hi=t1-b;
 return list.map(([txt,w])=>{const s=lo+(c/W)*(hi-lo);c+=w;return{s,txt}})}
function capAt(t,P){let cur=null;for(const p of P)if(t>=p.s)cur=p;if(!cur)return'';
 return rep(cap(cur.txt),'<div class="cap">',`<div class="cap" style="opacity:${fade(t,cur.s).toFixed(3)}">`)}

const monAt=(k,top,w,s)=>rep(mon(k,top,w),'class="mon" style="',`class="mon" style="transform:perspective(120cqw) rotateY(-8deg) rotateX(3deg) scale(${s.toFixed(4)});`);
const zoom=(html,s,ox,oy,tx=0,ty=0)=>rep(html,'<svg class="sc"',`<svg class="sc" style="transform:translate(${tx.toFixed(3)}%,${ty.toFixed(3)}%) scale(${s.toFixed(4)});transform-origin:${ox}% ${oy}%"`);
const ovAt=(o,top,html)=>`<div class="ov" style="top:${top}%;opacity:${o.toFixed(3)}">${html}</div>`;

const RC=263.9;
const ringAt=p=>{const o=(RC*(1-clamp(p))).toFixed(1);let s=ring;
 s=rep(s,'<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8"/>',`<circle cx="50" cy="53.5" r="42" fill="none" stroke="#a36a06" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 53.5)"/>`);
 s=rep(s,'<circle cx="50" cy="50" r="42" fill="#0A3260" stroke="#FCBA30" stroke-width="8"/>',`<circle cx="50" cy="50" r="42" fill="#0A3260"/><circle cx="50" cy="50" r="42" fill="none" stroke="#FCBA30" stroke-width="8" stroke-dasharray="${RC}" stroke-dashoffset="${o}" transform="rotate(-90 50 50)"/>`);
 return s};
const dotsN=n=>`<div class="pan" style="left:31.5%;top:39.8%;width:37cqw;padding:2.6cqw"><svg viewBox="0 0 100 100" style="display:block;width:100%" aria-hidden="true">${Array.from({length:100},(_,i)=>{const x=5+(i%10)*10,y=5+Math.floor(i/10)*10;return i<n?`<circle cx="${x}" cy="${y+.9}" r="3.2" fill="none" stroke="#a36a06" stroke-width="1.5"/><circle cx="${x}" cy="${y}" r="3.2" fill="#0A3260" stroke="#FCBA30" stroke-width="1.5"/>`:`<circle cx="${x}" cy="${y+.9}" r="3.6" fill="#4f7fb5"/><circle cx="${x}" cy="${y}" r="3.6" fill="#fff"/>`}).join('')}</svg></div>`;
const barsN=len=>`<svg style="left:10%;top:49.6%;width:80cqw" viewBox="0 0 864 220" aria-hidden="true"><text x="0" y="74" font-family="Montserrat,Arial" font-weight="700" font-size="32" fill="#fff">Before</text><text x="0" y="184" font-family="Montserrat,Arial" font-weight="700" font-size="32" fill="#fff">After</text>${bar3(150,32,473,['#3E7CB8','#7FB3E6','#1F5C99'])}${bar3(150,142,Math.round(len*10)/10,['#FCBA30','#FFD772','#D99A1E'])}</svg>`;

/* caption pages: [text, spoken syllables] */
const P2=pager(3,5.6,[['That was',2],['Pasco County Schools’ *reality*.',9]]);
const P3=pager(5.6,11.4,[['The data showed some buses',7],['stopping *20 times*',5],['in one neighborhood,',5],['where *3 stops* would do.',5]]);
const P4=pager(11.4,15.4,[['Then GPS showed',5],['something *bigger*.',4],['Of *51,525*',12],['eligible students,',6]]);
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
   const o=1-clamp((lt-2.7)/.3);
   return gfxCo(vs+ringAt(ease((lt-1.5)/.5))+`<div class="hk" style="opacity:${o.toFixed(3)}"><span>Not Enough Drivers</span><span>What Would You Do?</span></div>`)}},
 {t:[3,5.6],f:(lt,t)=>{const p=glide(lt/2.6);
   return zoom(foot(aerial(),capAt(t,P2)),1+.06*p,55,45,-1.2*p,-.4*p)}},
 {t:[5.6,11.4],f:(lt,t)=>{ANIM.drift=.05*lt;
   const k=t>=P3[3].s?'stops3':'stops';
   return gfx(eb('Stop Placement')+'<div class="tt x2w" style="top:32.3%">20 Stops, Same Neighborhood</div>'+monAt(k,43.4,66,1+.04*glide(lt/5.8))+capAt(t,P3))}},
 {t:[11.4,15.4],f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.gps=.15+.85*Math.min(1,Math.floor(lt/.4)/9);
   return gfx(eb('GPS Data')+monAt('gps',34.5,76,1+.035*glide(lt/4))+capAt(t,P4))}},
 {t:[15.4,19.8],f:(lt,t)=>{ANIM.drift=.05*lt;
   const o=fade(lt,.25,8),n=Math.round(34*ease((lt-.25)/1));
   return gfx(eb('Eligible Students Not Riding')+`<div class="tt x2w" style="top:31.8%;font-size:7.8cqw"><span style="opacity:${o.toFixed(3)}"><span class="x2g">17,713</span> of </span>51,525</div>`+dotsN(n)+capAt(t,P5))}},
 {t:[19.8,22],f:(lt)=>{ANIM.dolly=.3*glide(lt/2.2);
   return foot(interior(false),ovAt(fade(lt,.3,6),40,'Routes Planned for Students <span class="g">Who Weren’t Riding</span>'))}},
 {t:[22,25.2],f:(lt,t)=>{ANIM.dolly=.3*glide(lt/3.2);
   return foot(interior(true),capAt(t,P7))}},
 {t:[25.2,30],f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P8[2].s,p=ease((t-a)/.9),v=77.5+(111.3-77.5)*p;
   return gfx(eb('Average Students per Bus')+`<div class="big x3g" style="top:31.5%">${v.toFixed(1)}</div><div class="sub" style="top:44.6%;font-size:5.2cqw;opacity:${fade(t,a+1,6).toFixed(3)}">Up From 77.5</div>`+barsN(473+207*p)+capAt(t,P8))}},
 {t:[30,35.4],f:(lt,t)=>{ANIM.drift=.05*lt;
   const a=P9[1].s+.3,b=P9[2].s-.15,v=Math.round(436-163*ease((t-a)/(b-a)));
   return gfx(eb('Total Routes')+`<div class="tt x2w" style="top:31.6%;font-size:9cqw">436 → <span class="x2g" style="opacity:${fade(t,a).toFixed(3)}">${v}</span></div><div class="sub" style="top:38.4%;opacity:${fade(t,P9[2].s,6).toFixed(3)}">163 Fewer Routes</div>`+monAt('clean',43.2,64,1+.035*glide(lt/5.4))+capAt(t,P9))}},
 {t:[35.4,38],f:(lt,t)=>{const p=lt/2.6;ANIM.bus=30*glide(p);ANIM.fg=-320*p;ANIM.road=220*p;
   return foot(sunrise(),ovAt(fade(lt,.3,6),31,'Planned in 4 Months')+capAt(t,P10))}},
 {t:[38,40.8],f:(lt,t)=>zoom(foot(busStop(),ovAt(fade(lt,.3,6),23,'Live in <span class="g">January</span>')+capAt(t,P11)),1+.05*glide(lt/2.8),94,52)},
 {t:[40.8,42.6],f:(lt,t)=>zoom(foot(depot(),capAt(t,P12)),1+.08*glide(lt/1.8),50,61)},
 {t:[42.6,45.3],f:(lt,t)=>{ANIM.drift=.05*lt;ANIM.dash=ease(lt/1.2);
   return gfx(monAt('dash',35,80,1+.04*glide(lt/2.7))+capAt(t,P13))}},
 {t:[45.3,DUR+1],f:(lt)=>{ANIM.drift=.04*lt;
   return depthBg()+'<div class="end"><div class="lock"><div class="lgb" role="img" aria-label="BusPlanner logo"></div><div class="lgq" role="img" aria-label="Pasco County Schools logo"></div></div><b>Short on Drivers?</b><span>Start With Your Data</span><em>busplanner.com</em></div>'}},
];

const frameEl=document.getElementById('frame');
window.drawFrame=t=>{ANIM={};uid=0;
 const g=SEG.find(s=>t>=s.t[0]-1e-9&&t<s.t[1]-1e-9)||SEG[SEG.length-1];
 frameEl.innerHTML=g.f(t-g.t[0],t);
 return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))};
window.TIMELINE={FPS,DUR,frames:Math.round(DUR*FPS),cuts:SEG.map(s=>s.t[0])};
