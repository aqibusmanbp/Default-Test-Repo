// Renders animatic/animatic.html to one JPEG per frame at 540 x 960.
//   node render_animatic.js <animatic.html> <frames dir> [first] [last]
const {chromium} = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [, , file, dir, a, b] = process.argv;
  fs.mkdirSync(dir, {recursive: true});
  const browser = await chromium.launch();
  const page = await browser.newPage({viewport: {width: 540, height: 960}, deviceScaleFactor: 1});
  await page.goto('file://' + path.resolve(file), {waitUntil: 'networkidle'});
  await page.evaluate(() => document.fonts.ready);
  const total = await page.evaluate(() => window.FRAMES_TOTAL);
  const first = a ? +a : 0, last = b ? +b : total - 1;
  const stage = await page.$('#stage');
  for (let i = first; i <= last; i++) {
    await page.evaluate(t => window.render(t), i / 30);
    await stage.screenshot({path: path.join(dir, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92});
  }
  console.log(`rendered frames ${first} to ${last} of ${total}`);
  await browser.close();
})();
