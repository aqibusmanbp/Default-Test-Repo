// The pictures. The vehicles and streets are Freepik stock in BusPlanner colours; this file only moves them. Pixels are 1080 x 1920.
const SKY = '#E2ECF4', SAND = '#FEEBC0', NAVY = '#00274C', GOLD = '#FCBA30';
const NAMES = ['bus_right.png', 'bus_left.png', 'bus_front.png', 'bus_parked.png', 'hub.png', 'town_day.jpg', 'town_dawn.jpg'];
const IM = {};
window.ready = Promise.all(NAMES.map(n => { const m = new Image(); m.src = 'art/' + n; IM[n.split('.')[0]] = m; return m.decode(); }));
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const out = x => 1 - Math.pow(1 - cl(x), 3), inn = x => Math.pow(cl(x), 3), io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const px = v => v.toFixed(2) + 'px';
const im = (n, x, y, w, {r = 0, css = ''} = {}) => `<img src="${IM[n].src}" style="left:0;top:0;width:${px(w)};transform:translate(${px(x)},${px(y)}) rotate(${r.toFixed(2)}deg);${css}">`;
const hOf = (n, w) => w * IM[n].naturalHeight / IM[n].naturalWidth;
const fill = c => `<div style="inset:0;background:${c}"></div>`;
const town = (n, off, y = 0) => `<img src="${IM[n].src}" style="left:0;top:0;height:1180px;transform:translate(${px(-off)},${px(y)})">`;
function bus(side, x, ground, w, travel) {
  const h = hOf('bus_' + side, w), R = side === 'right', y = ground - h * (R ? .967 : .958), d = w * .0637, deg = travel / (w * .0511) * 57.3;
  return `<div style="left:0;top:0;transform:translate(${px(x)},${px(y)})">` + im('bus_' + side, 0, 0, w) +
    (R ? [[.2332, .797], [.9058, .797]] : [[.0905, .788], [.763, .788]]).map(([a, b]) => im('hub', w * a - d / 2, h * b - d / 2, d, {r: deg})).join('') + '</div>';
}
// 16 buses. 220 drivers for 436 routes leaves 8 of 16 without one; 273 routes of 436 leaves 10 of 16.
const IDLE = [1, 4, 6, 7, 9, 10, 12, 15], GONE = [1, 4, 7, 9, 12, 15];
const cell = i => [108 + (i % 4) * 222, 338 + Math.floor(i / 4) * 206];
const grid = f => fill(SKY) + Array.from({length: 16}, (_, i) => { const [x, y] = cell(i), s = f(i); return s ? im(s.n, x + (s.x || 0), y + (s.y || 0), 198) : ''; }).join('');
const hop = t => -14 * Math.abs(Math.sin(Math.PI * t / B));
const stopTag = (x, n) => `<div class="stop" style="left:0;top:0;transform:translate(${px(x)},790px)">${n}</div>`;
const SCENES = {
  drivers: t => grid(i => { const idle = IDLE.includes(i) && t > B + IDLE.indexOf(i) * B / 4 - .01; return {n: idle ? 'bus_parked' : 'bus_front', y: idle ? 0 : hop(t + .1)}; }),
  drivers2: t => grid(i => ({n: IDLE.includes(i) ? 'bus_parked' : 'bus_front', y: IDLE.includes(i) ? 0 : hop(t)})),
  pasco: t => town('town_day', 640 + 60 * t) + bus('right', -880 + 990 * out(t / 1.3) + 8 * t, 1152, 850, 990 * out(t / 1.3) + 68 * t),
  gold: () => fill(GOLD),
  navy: () => fill(NAVY),
  // the street runs past the bus; a stop every 150 px, the 20th as "20 times" is said
  twenty: (t, d) => { const T = Math.max(1, SAID.twenty || d), v = 20 * 150 / T, s = v * Math.min(t, T) + 90 * Math.max(0, t - T), at = 850;
    return townLoop(s * .55) + Array.from({length: 20}, (_, i) => { const x = at + (i + 1) * 150 - s; return x < 1080 && x > -150 ? stopTag(x, i + 1) : ''; }).join('') + bus('right', 150, 1152, 800, s); },
  three: (t, d) => { const x = -820 + 1180 * out(t / 1.8); return town('town_day', 1960 + 10 * t) + [0, 1, 2].map(i => t > i * B - .01 ? `<div class="stop big" style="left:0;top:0;transform:translate(${px(150 + i * 300)},640px)">${i + 1}</div>` : '').join('') + bus('right', x * .6 + 14 * t, 1152, 800, x); },
  third: (t, d) => { const k = SAID.third || 1.6, w = 288, off = t > k; return fill(SAND) +
    `<div class="huge" style="left:0;right:0;top:300px"><span style="position:static;opacity:${t > k ? 1 : 0}">17K</span></div><div class="of" style="left:0;right:0;top:${off ? 640 : 640}px">of 51K Eligible Students</div>` +
    [0, 1, 2].map(i => { const s = out((t - i * B / 2) / .4); return im(i === 2 && off ? 'bus_parked' : 'bus_front', 96 + i * 300, 790 + 500 * (1 - s), w); }).join(''); },
  school: t => town('town_day', 330 - 60 * t) + bus('left', 1090 - 975 * out(t / 1.7), 1152, 850, -975 * out(t / 1.7)),
  routes: (t, d) => { const k0 = SAID.routes || 1; return grid(i => { const g = GONE.indexOf(i); if (g < 0) return {n: 'bus_front', y: hop(t)}; const q = inn((t - k0 + .35 - g * .07) / .5); return q >= 1 ? null : {n: 'bus_parked', x: 0, y: 1100 * q}; }) +
    `<div style="left:0;right:0;top:0;height:300px;background:${SKY}"></div>`; },
  midyear: t => town('town_dawn', 200 - 26 * t) + bus('left', 1080 - 990 * out(t / 1.3) - 20 * t, 1144, 916, -990 * out(t / 1.3) - 46 * t),
  parked: t => { const w = 760 + 14 * t, off = t > (SAID.parked || .6); return fill(SKY) + im(off ? 'bus_parked' : 'bus_front', 540 - w / 2, 1152 - w * .985 + (off ? 0 : hop(t)), w); },
  end: t => town('town_day', 640 - 90 * t, -170) + bus('left', 90 - 6 * t, 968, 900, -96 * t),
};
// the day street, end to end, for a long run
function townLoop(off) { const w = 1180 * IM.town_day.naturalWidth / IM.town_day.naturalHeight; return town('town_day', Math.min(off + 20, w - 1080)); }
let lastPic = '';
function picture(name, t, d) { const h = SCENES[name](Math.max(0, t), d); if (h !== lastPic) document.querySelector('#pic').innerHTML = lastPic = h; return h; }
