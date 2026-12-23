// Every shot is one full 1080 x 1920 picture. The buses and streets are Freepik stock in their own colours, the laptop is a real
// BusPlanner screen, and the lines and rings come from the BusPlanner mark. This file only places and moves them.
const NAVY = '#00274C', GOLD = '#FCBA30', PALE = '#E2ECF4', SKY = '#A7DEF3', ROAD = '#56606B', GRASS = '#B3D246';
const LOGOS = '../../../storyboards/why-school-buses-yellow/assets/logo-';
const NAMES = ['bus_right.png', 'bus_left.png', 'bus_front.png', 'bus_idle.png', 'hub.png', 'laptop.png', 'street_a.jpg', 'street_b.jpg', 'bush.png', 'shrub.png'];
const IM = {};
window.ready = Promise.all([...NAMES.map(n => [n.split('.')[0], 'art/' + n]), ...['navy', 'navy-mono', 'white'].map(n => [n, LOGOS + n + '.png'])]
  .map(([k, src]) => { const m = new Image(); m.src = src; IM[k] = m; return m.decode(); }));
const MARK = document.querySelector('#mark').innerHTML;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const out = x => 1 - Math.pow(1 - cl(x), 3), inn = x => Math.pow(cl(x), 3), io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const px = v => v.toFixed(2) + 'px';
const im = (n, x, y, w, {r = 0, s = 1, o = '50% 50%'} = {}) => `<img src="${IM[n].src}" style="width:${px(w)};transform-origin:${o};transform:translate(${px(x)},${px(y)}) rotate(${r.toFixed(2)}deg) scale(${s.toFixed(4)})">`;
const hOf = (n, w) => w * IM[n].naturalHeight / IM[n].naturalWidth;
const box = (x, y, w, h, c, css = '') => `<div style="left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)};background:${c};${css}"></div>`;
const fill = c => box(0, 0, 1080, 1920, c);
const hop = t => -Math.abs(Math.sin(Math.PI * t / B));

// a street: sky, houses down to the kerb at KERB, the road the bus drives on with room for the words, then the near verge
const KERB = 1000, GROUND = 1180, VERGE = 1500;
const HEDGE = [['bush', 40, 300, 1668], ['shrub', 372, 116, 1676], ['bush', 560, 350, 1690], ['shrub', 960, 124, 1672], ['bush', 1130, 290, 1660], ['shrub', 1480, 118, 1680], ['bush', 1650, 330, 1684], ['shrub', 2030, 120, 1670]];
const NEAR = [['bush', 250, 470, 1950], ['shrub', 860, 190, 1935], ['bush', 1180, 500, 1965], ['shrub', 1830, 196, 1940]];
const verge = off => box(0, VERGE, 1080, 18, '#FFFFFF') + box(0, VERGE + 18, 1080, 402, GRASS) + [[HEDGE, 1.35, 2220], [NEAR, 1.7, 2100]].map(([row, k, W]) =>
  row.map(([n, x, w, g]) => { const X = ((x - off * k + 600) % W + W) % W - 600; return X < 1080 && X > -w ? im(n, X, g - hOf(n, w), w) : ''; }).join('')).join('');
function street(n, off) {
  const m = IM[n], h = m.naturalHeight, dash = Array.from({length: 9}, (_, i) => box(((i * 210 - off * 1.35) % 1890 + 1890) % 1890 - 210, 1452, 120, 12, '#FFFFFF')).join('');
  return fill(SKY) + `<img src="${m.src}" style="transform:translate(${px(-off)},${px(KERB - h)})">` + box(0, KERB, 1080, 920, ROAD) + dash + verge(off);
}
function bus(side, x, ground, w, travel) {
  const h = hOf('bus_' + side, w), R = side === 'right', y = ground - h * (R ? .967 : .958), d = w * .0637, deg = travel / (w * .0511) * 57.3;
  return `<div style="transform:translate(${px(x)},${px(y)})">` + im('bus_' + side, 0, 0, w) +
    (R ? [[.2332, .797], [.9058, .797]] : [[.0905, .788], [.763, .788]]).map(([a, b]) => im('hub', w * a - d / 2, h * b - d / 2, d, {r: deg})).join('') + '</div>';
}
const pin = (x, y, n, d, s = 1) => `<div style="transform:translate(${px(x - d / 2)},${px(y)}) scale(${s});transform-origin:${px(d / 2)} ${px(d / 2 + KERB + 30 - y)}">` +
  box(d / 2 - 7, d - 6, 14, KERB + 30 - y - d + 6, NAVY) + `<div class="pin" style="width:${d}px;height:${d}px;font-size:${d * .5}px;line-height:${d - 16}px">${n}</div></div>`;

// the yard: rows of buses to the front. 18 buses; 9 without a driver is 220 for 436, and 11 left is 273 of 436
const ROWS = [[700, 150, 6, 184, 5], [800, 192, 5, 220, 4], [942, 254, 4, 282, -10], [1152, 340, 3, 356, 14]];
const YARD = ROWS.flatMap(([g, w, n, gap, x], r) => Array.from({length: n}, (_, i) => ({g, w, x: x + i * gap, r, i})));
const IDLE = [1, 4, 6, 8, 10, 12, 13, 15, 17], GONE = [1, 4, 6, 8, 12, 13, 15];
function yard(f, t, cam = 0) {
  const h = IM.street_a.naturalHeight * .46, w = IM.street_a.naturalWidth * .46;
  const back = fill(SKY) + `<img src="${IM.street_a.src}" style="width:${px(w)};transform:translate(${px(-190 - 5 * t)},${px(620 - h)})">` + box(0, 618, 1080, 1302, ROAD);
  return back + `<div style="width:1080px;height:1920px;transform-origin:540px 1152px;transform:scale(${(1 + cam).toFixed(4)})">` + YARD.map((b, k) => {
    const s = f(k, b); if (!s) return ''; return im(s.n, b.x, b.g - b.w * .985 + (s.y || 0) * b.w / 14, b.w, {s: s.s ?? 1, o: '50% 98%'}); }).join('') + '</div>' + verge(0);
}
// brand field: the lines of the BusPlanner mark, drawn large, and rings
const lines = (c, x, y, s, r = 0) => `<div style="transform-origin:0 0;transform:translate(${px(x)},${px(y)}) scale(${s}) rotate(${r}deg);color:${c}" class="mk">${MARK}</div>`;
const ring = (x, y, r, w, c) => `<div style="width:${px(2 * r)};height:${px(2 * r)};border:${px(w)} solid ${c};border-radius:50%;transform:translate(${px(x - r)},${px(y - r)})"></div>`;
const rings = (x, y, t, cs, r0 = 190, gap = 150, w = 54) => cs.map((c, i) => { const s = out((t + .25 - i * .09) / .6); return s > 0 ? ring(x, y, (r0 + i * gap) * (.55 + .45 * s) + 10 * Math.sin(Math.PI * t / (2 * B) - i), w, c) : ''; }).join('');

const SCENES = {
  hook: t => yard((k, b) => { const no = IDLE.includes(k) && t > SAID.hook + IDLE.indexOf(k) * B / 8; return {n: no ? 'bus_idle' : 'bus_front', y: no ? 0 : .9 * hop(t + .12 + b.r * B / 5)}; }, t, .022 * t),
  pasco: t => street('street_a', 960 + 34 * t) + bus('right', -1000 + 1070 * out(t / 1.3) + 10 * t, GROUND, 930, 1070 * out(t / 1.3) + 50 * t),
  data: t => fill(GOLD) + rings(540, 820, t, ['#FFFFFF', '#FEEBC0'], 425, 100, 50) + lines('rgba(0,39,76,.16)', -420 - 10 * t, -260, 1.75) +
    im('laptop', 0, 0, 1010, {}).replace('translate(0.00px,0.00px)', `translate(35px,${px(515 + 900 * (1 - out((t + .1) / .5)))}) scale(${(1 + .02 * t).toFixed(4)})`),
  // a stop every 190 px; the bus reaches the 20th as "20 times" is said
  twenty: (t, d) => { const T = SAID.twenty, v = 20 * 190 / T, s = v * Math.min(t, T) + 60 * Math.max(0, t - T);
    return street('street_a', 1130 + s * .27) + Array.from({length: 20}, (_, i) => { const x = 850 + (i + 1) * 190 - s; return x < 1180 && x > -100 ? pin(x, 716, i + 1, 128) : ''; }).join('') + bus('right', 60, GROUND, 930, s); },
  three: t => { const x = 1080 * out(t / 1.5); return street('street_b', 18) + [0, 1, 2].map(i => { const s = out((t + .05 - i * B) / .25); return s > 0 ? pin(200 + i * 340, 640, i + 1, 200, s) : ''; }).join('') + bus('right', -1000 + x + 12 * t, GROUND, 930, x + 12 * t); },
  gps: t => fill(NAVY) + lines('rgba(255,255,255,.14)', -420 - 10 * t, -260, 1.75) +
    [0, 1, 2, 3].map(i => { const p = ((t + .6) / (4 * B) + i / 4) % 1; return ring(540, 1430, 130 + 400 * p, 26 * (1 - p) + 3, GOLD).replace('border:', `opacity:${(1 - p).toFixed(3)};border:`); }).join('') +
    `<div style="width:300px;height:300px;border-radius:50%;background:#FFFFFF;transform:translate(390px,1280px)"></div>` + im('bus_front', 440, 1328 + 6 * hop(t), 200),
  third: t => { const no = t > SAID.third; return fill(PALE) + rings(540, 890, t, ['#FFFFFF', '#FFFFFF', '#FFFFFF'], 230, 150, 66) + lines('rgba(0,39,76,.10)', -420 - 8 * t, -260, 1.75) +
    (no ? `<div class="huge" style="width:1080px;transform:translate(0,330px)">17K</div><div class="of" style="width:1080px;transform:translate(0,676px)">of 51K Eligible Students</div>` : '') +
    [0, 1, 2].map(i => { const s = out((t + .1 - i * B / 2) / .4); return s > 0 ? im(i === 2 && no ? 'bus_idle' : 'bus_front', 42 + i * 338, 820 + (i === 2 && no ? 0 : 12 * hop(t)), 320, {s, o: '50% 98%'}) : ''; }).join(''); },
  school: t => street('street_a', 560 + 130 * (1 - io(t / 3.2)) * -4 + 0) + bus('left', 1090 - 1010 * out(t / 1.6) - 6 * t, GROUND, 930, -1010 * out(t / 1.6) - 60 * t),
  routes: (t, d) => { const k0 = SAID.routes, n = Math.round(436 - 163 * io((t - k0 + .15) / .8));
    return yard((k, b) => { const g = GONE.indexOf(k); if (g < 0) return {n: 'bus_front', y: .9 * hop(t + b.r * B / 5)}; const s = 1 - inn((t - k0 + .25 - g * .08) / .28); return s > 0 ? {n: 'bus_idle', s} : null; }, t, .01 * t) +
      `<div class="num" style="transform:translate(0,1160px)">${n}</div><div class="rt" style="transform:translate(0,1372px)">Routes</div>`; },
  mid: t => fill(GOLD) + [['#FDD27A', 650], ['#FEEBC0', 560], ['#FFFFFF', 470]].map(([c, r], i) => { const R = r * out((t + .3 - (2 - i) * .1) / .5) + 10 * Math.sin(Math.PI * t / (2 * B) - i); return R > 0 ? `<div style="width:${px(2 * R)};height:${px(2 * R)};border-radius:50%;background:${c};transform:translate(${px(540 - R)},${px(1420 - R)})"></div>` : ''; }).join('') +
    lines('rgba(0,39,76,.16)', -420 - 10 * t, -260, 1.75) + bus('right', -980 + 1070 * out((t + .1) / 1.1) + 14 * t, 1530, 880, 1070 * out((t + .1) / 1.1) + 14 * t),
  short: t => { const no = t > SAID.short, w = 780 + 14 * t; return fill(SKY) + `<img src="${IM.street_b.src}" style="transform:translate(-18px,${850 - 867}px)">` + box(0, 848, 1080, 1072, ROAD) + im(no ? 'bus_idle' : 'bus_front', 540 - w / 2, 1160 - w * .985 + (no ? 0 : 10 * hop(t)), w) + verge(0); },
  answer: t => fill('#FFFFFF') + rings(1010, 1560, t, [GOLD, '#FEEBC0', PALE, '#FEEBC0'], 170, 160, 70) + lines('rgba(0,39,76,.12)', -420 - 10 * t, -260, 1.75),
  end: t => fill('#FFFFFF') + rings(540, 1560, t + 2, [PALE, '#FEEBC0', PALE, '#FEEBC0'], 250, 170, 74) + lines('rgba(0,39,76,.12)', -440, -260, 1.75) + bus('right', -1000 + 1070 * out(t / 1.3) + 12 * t, 1700, 930, 1070 * out(t / 1.3) + 12 * t),
};
const TYPE = {gps: 1, mid: 1, answer: 1}, LOGO = {data: 'navy-mono', mid: 'navy-mono', gps: 'white'};
const WIPE = {data: 'circle', gps: 'circle', third: 'circle', mid: 'circle', answer: 'circle', end: 'circle'};   // the others: a gold bar crosses
