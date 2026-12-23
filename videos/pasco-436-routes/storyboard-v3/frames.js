// the stills for the storyboard, no video:  node frames.js <_overlay.html written by cut.py> <out dir>
const {chromium} = require('playwright');
const T = [[0, 3.8, 4.8], [5.75, 6.45, 8.2], [9.2, 10, 11.3], [12.9, 14.9, 16.3], [17.25, 17.8, 18.7], [19.5, 20.55, 21.4], [22.6, 24, 27.2],
  [28.6, 29.6, 31.2], [32.6, 33.9, 35], [35.95, 36.4, 37.2], [38.1, 38.4, 38.9], [40, 41.1, 42.1], [42.95, 43.5, 46]];
(async () => {
  const br = await chromium.launch(), page = process.argv[2], out = process.argv[3];
  await Promise.all([0, 1, 2].map(async k => {
    const p = await br.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: .5});
    await p.goto('file://' + page); await p.evaluate(() => document.fonts.load('800 80px Montserrat').then(() => document.fonts.ready).then(() => window.ready));
    for (let i = 0; i < T.length; i++) { await p.evaluate(t => window.render(t), T[i][k]); await p.screenshot({path: `${out}/s${String(i + 1).padStart(2, '0')}${'abc'[k]}.jpg`, type: 'jpeg', quality: 88}); }
  }));
  await br.close();
})();
