// the stills for the storyboard, no video:  node frames.js <_overlay.html written by cut.py> <out dir>
const {chromium} = require('playwright');
const T = [[0, 3.8, 4.9], [5.75, 6.5, 8.2], [9.2, 10.1, 11.3], [12.9, 13.9, 16.3], [17.5, 18, 18.7], [19.6, 20.8, 21.5], [22.7, 24.4, 27.2],
  [28.2, 29.1, 31.2], [32.6, 33.75, 35], [35.95, 36.9, 37.2], [38.05, 38.35, 38.9], [40, 41.1, 42.1], [42.95, 43.5, 46]];
(async () => {
  const br = await chromium.launch(), page = process.argv[2], out = process.argv[3];
  await Promise.all([0, 1, 2].map(async k => {
    const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: .5});
    await p.goto('file://' + page); await p.evaluate(() => document.fonts.load('800 80px Montserrat').then(() => document.fonts.ready).then(() => window.ready));
    for (let i = 0; i < T.length; i++) { await p.evaluate(t => window.render(t), T[i][k]); await p.screenshot({path: `${out}/s${String(i + 1).padStart(2, '0')}${'abc'[k]}.jpg`, type: 'jpeg', quality: 88}); }
  }));
  await br.close();
})();
