// one PNG per frame:  node overlay.js <page> <dir> <first> <last+1> <scale>
const {chromium} = require('playwright');
(async () => {
  const [, , file, dir, a, b, s] = process.argv;
  const br = await chromium.launch();
  const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: +s});
  await p.goto('file://' + file); await p.evaluate(() => document.fonts.load('800 80px Montserrat').then(() => document.fonts.ready).then(() => window.ready));
  let last = null, buf = null;
  for (let i = +a; i < +b; i++) {
    const key = await p.evaluate(t => window.render(t), i / 30);
    if (key !== last) { buf = await p.screenshot({type: 'png'}); last = key; }
    require('fs').writeFileSync(`${dir}/o${String(i).padStart(4, '0')}.png`, buf);
  }
  await br.close();
})().catch(e => { console.error(e); process.exit(1); });
