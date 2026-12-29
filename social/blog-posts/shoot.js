// every frame as a picture:  node shoot.js <out dir> [scale] [ids...]   (PAGE=carousel.html for the carousels)
const {chromium}=require('playwright');(async()=>{const [out,sc='1',...ids]=process.argv.slice(2),b=await chromium.launch();
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:+sc});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+__dirname+'/'+(process.env.PAGE||'posts.html'));await p.evaluate(()=>document.fonts.load('800 80px Montserrat').then(()=>document.fonts.ready));return p};
const P=await Promise.all([0,1,2,3].map(mk)),L=ids.length?ids:await P[0].evaluate(()=>window.IDS);
await Promise.all(P.map(async(p,i)=>{for(let k=i;k<L.length;k+=4){await p.evaluate(k=>window.show(k),L[k]);await p.locator('#f').screenshot({path:`${out}/${L[k]}.png`})}}));await b.close()})();
