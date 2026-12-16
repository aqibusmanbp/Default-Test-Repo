// Render animatic.html to numbered JPEG frames with Playwright's Chromium.
// node render.js <animatic.html> <outDir> [--width 540] [--workers 3] [--frames 0,90,180] [--from 0 --to 1422]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const html = path.resolve(args[0]);
const out = path.resolve(args[1]);
const width = +opt('width', 540);
const workers = +opt('workers', 3);
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const probe = await browser.newPage();
  await probe.goto('file://' + html);
  const total = await probe.evaluate(() => window.TIMELINE.frames);
  await probe.close();
  const list = opt('frames') ? opt('frames').split(',').map(Number)
    : Array.from({ length: +opt('to', total) - +opt('from', 0) }, (_, i) => i + +opt('from', 0));
  const errors = [];
  const t0 = Date.now();
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const ctx = await browser.newContext({ viewport: { width, height: Math.round(width * 16 / 9) }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    page.on('pageerror', e => errors.push(`worker ${w}: ${e.message}`));
    await page.goto('file://' + html);
    await page.addStyleTag({ content: `.f{width:${width}px!important}` });
    const fontsOk = await page.evaluate(async () => {
      await document.fonts.ready;
      for (const wt of [500, 600, 700, 800]) await document.fonts.load(`${wt} 40px Montserrat`);
      return [500, 600, 700, 800].every(wt => document.fonts.check(`${wt} 40px Montserrat`));
    });
    if (!fontsOk) errors.push(`worker ${w}: Montserrat did not load`);
    const el = await page.$('#frame');
    for (let j = w; j < list.length; j += workers) {
      const n = list[j];
      await page.evaluate(t => window.drawFrame(t), n / 30);
      await el.screenshot({ path: path.join(out, String(n).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 92 });
    }
    await ctx.close();
  }));
  await browser.close();
  console.log(JSON.stringify({ frames: list.length, seconds: (Date.now() - t0) / 1000, errors }));
  if (errors.length) process.exit(1);
})();
