// each part of the two SVG sets on its own transparent PNG
const {chromium} = require('playwright'), fs = require('fs');
(async () => {
  const [, , bus, blank, cars, out] = process.argv, br = await chromium.launch();
  const cut = async (file, vb, scale, parts) => {
    const p = await br.newPage({viewport: {width: vb[0], height: vb[1]}, deviceScaleFactor: scale});
    await p.setContent(`<body style="margin:0;background:none"><div style="width:${vb[0]}px;height:${vb[1]}px">${fs.readFileSync(file, 'utf8').replace(/<\?xml[^>]*>/, '')}</div>`);
    for (const [name, path, box] of parts) {
      await p.evaluate(path => {
        const sv = document.querySelector('svg'); sv.style.background = 'none';
        [...sv.children].forEach((c, i) => { c.style.display = i === path[0] ? '' : 'none'; });
        sv.querySelectorAll('ellipse').forEach(e => { if (path[1]) e.style.display = 'none'; });
      }, path);
      const [x, y, w, h] = box; await p.screenshot({path: `${out}/${name}.png`, omitBackground: true, clip: {x, y, width: w, height: h}});
    }
    await p.close();
  };
  await cut(bus, [450, 450], 5.5, [['bus_left', [2, 0], [47, 309, 358, 108]], ['bus_right', [3, 0], [47, 45, 358, 108]]]);
  await cut(bus, [450, 450], 8, [['bus_front', [1, 0], [77, 176, 114, 114]]]);
  await cut(blank, [450, 450], 5.5, [['bus_blank', [3, 0], [47, 45, 358, 108]]]);
  await cut(cars, [1500, 1000], 2.4, [1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => ['car' + i, [i, 0],
    [[1010, 680], [560, 700], [75, 660], [1010, 385], [545, 400], [60, 400], [1020, 115], [540, 115], [95, 130]][i - 1].concat([430, 210])]));
  await br.close();
})().catch(e => { console.error(e); process.exit(1); });
