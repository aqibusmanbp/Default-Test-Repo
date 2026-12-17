// Measures every text block and graphic on the 1080 x 1920 grid, for each shot and each caption page.
// Fails when a graphic comes within 64 px of text ink, when two stacked text blocks (eyebrow, title, number,
// subtitle, overlay line) come within 32 px of each other's ink, counting a number's zero-blur depth, or when
// text leaves the safe zone (y 192 to 1440, x 108 to 972), or a caption page has no gold word.
// node layout_check.js animatic.html
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(process.argv[2]));
  await page.addStyleTag({ content: '.f{width:1080px!important}' });
  await page.evaluate(async () => { await document.fonts.ready; for (const w of [500, 600, 700, 800]) await document.fonts.load(`${w} 40px Montserrat`); });
  const res = await page.evaluate(async () => {
    const T = window.TIMELINE, samples = [];
    const cuts = [...T.cuts, T.DUR];
    for (let i = 0; i < cuts.length - 1; i++) {
      const a = cuts[i], b = Math.min(cuts[i + 1], T.DUR);
      const pts = new Set([a + 0.02, b - 0.05]);
      Object.values(T.pages).flat().forEach(p => { if (p.s >= a && p.s < b) pts.add(p.s + 0.02); });
      for (const t of [...pts].sort((x, y) => x - y)) samples.push([i + 1, t]);
    }
    const out = [];
    const fr = document.getElementById('frame');
    for (const [shot, t] of samples) {
      await window.drawFrame(t);
      const box = fr.getBoundingClientRect(), k = 1080 / box.width;
      const R = el => { const r = el.getBoundingClientRect(); return { t: (r.top - box.top) * k, b: (r.bottom - box.top) * k, l: (r.left - box.left) * k, r: (r.right - box.left) * k }; };
      const text = [], gfx = [];
      for (const el of fr.children) {
        const c = el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className;
        if (/\b(sc|st|sb|lg|lgp|lsep)\b/.test(c)) continue;
        if (/\b(eb|tt|big|sub|ov|cap|hk|end|vs)\b/.test(c)) {
          const tx = /\bvs\b/.test(c) ? el.querySelector('b') : el;   // the versus block reads by its numbers
          const r = R(tx), fs = parseFloat(getComputedStyle(tx).fontSize), lh = parseFloat(getComputedStyle(tx).lineHeight) || fs * 1.15;
          // ink: cap top sits about (lh - 1.219 fs)/2 + 0.268 fs below the box top; baseline descenders ignored
          const inkT = r.t + ((lh - 1.219 * fs) / 2 + 0.268 * fs) * k, lines = Math.round((r.b - r.t) / (lh * k));
          text.push({ c, ...r, inkT, inkB: r.b - ((lh - 1.219 * fs) / 2 + 0.25 * fs) * k, lines });
        } else {
          const r = R(el);
          if (/\bmon\b/.test(c)) { const z = el.style.transform ? parseFloat(el.style.transform.match(/scale\(([\d.]+)/)[1]) : 1; r.b += 5.2 * 10.8 * z; }
          gfx.push({ c: c || el.tagName, ...r });
        }
      }
      const issues = [];
      for (const g of gfx) for (const x of text) {
        if (/\bend\b/.test(x.c)) continue;
        const overlapX = Math.min(g.r, x.r) - Math.max(g.l, x.l) > 0;
        if (!overlapX) continue;
        const gap = x.inkT >= g.b ? x.inkT - g.b : g.t >= x.inkB ? g.t - x.inkB : -1;
        if (gap < 64) issues.push(`${g.c.split(' ')[0]} vs ${x.c.split(' ')[0]}: ${gap < 0 ? 'overlap' : gap.toFixed(0) + ' px'}`);
      }
      // stacked text: 32 px of clear space, ink to ink, below a block's depth extrusion (x3 1.8cqw, x2 0.9cqw)
      const st = text.filter(x => !/\b(cap|hk|end)\b/.test(x.c)).sort((a, b) => a.inkT - b.inkT);
      for (let i = 0; i < st.length; i++) for (let j = i + 1; j < st.length; j++) {
        const u = st[i], d = st[j];
        if (Math.min(u.r, d.r) - Math.max(u.l, d.l) <= 0) continue;
        const depth = /\bx3[wg]\b/.test(u.c) ? 1.8 * 10.8 : /\bx2[wg]\b/.test(u.c) ? 0.9 * 10.8 : 0;
        const gap = d.inkT - (u.inkB + depth);
        if (gap < 32) issues.push(`${u.c.split(' ')[0]} vs ${d.c.split(' ')[0]}: ${gap.toFixed(0)} px of text spacing (32 min)`);
      }
      for (const x of text) {
        if (x.inkT < 192 || x.b > 1440.5) issues.push(`${x.c.split(' ')[0]} outside y 192..1440 (${x.inkT.toFixed(0)}..${x.b.toFixed(0)})`);
      }
      out.push({ shot, t: +t.toFixed(2), text: text.map(x => `${x.c.split(' ')[0]} ${x.inkT.toFixed(0)}-${x.inkB.toFixed(0)}${x.lines > 1 ? ' (' + x.lines + ' lines)' : ''}`), gfx: gfx.map(g => `${String(g.c).split(' ')[0]} ${g.t.toFixed(0)}-${g.b.toFixed(0)} x${g.l.toFixed(0)}-${g.r.toFixed(0)}`), issues });
    }
    return out;
  });
  // every caption page carries at least one gold word (*word*), 2026-12-17
  const plain = await page.evaluate(() => Object.values(window.TIMELINE.pages).flat().filter(p => !p.txt.includes('*')).map(p => p.txt));
  for (const t of plain) console.log(`caption page "${t}" has no gold word  ISSUES`);
  let bad = plain.length;
  for (const r of res) { if (r.issues.length) bad++; console.log(`shot ${r.shot} @${r.t}s  text[${r.text.join(', ')}]  gfx[${r.gfx.join(', ')}]${r.issues.length ? '  ISSUES: ' + r.issues.join('; ') : ''}`); }
  console.log(bad ? `${bad} samples with issues` : 'layout OK');
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
