// the side-view bus big enough to fill a post:  node bus.js <bus/a.svg>
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:450,height:450},deviceScaleFactor:11});
await p.setContent(`<body style="margin:0;background:none"><div style="width:450px;height:450px">${fs.readFileSync(process.argv[2],'utf8').replace(/<\?xml[^>]*>/,'')}</div>`);
await p.evaluate(()=>{const s=document.querySelector('svg');s.style.background='none';[...s.children].forEach((c,i)=>c.style.display=i===3?'':'none')});
await p.screenshot({path:__dirname+'/art/bus_big.png',omitBackground:true,clip:{x:47,y:45,width:358,height:108}});await b.close()})()
