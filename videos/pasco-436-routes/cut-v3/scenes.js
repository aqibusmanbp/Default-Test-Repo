// Every shot is one full 1080 x 1920 picture with one thing to look at. The buses and the school are Freepik stock in their own colours,
// the laptop is the brand guide's with a real BusPlanner screen, and the ring is the guide's: one to a frame. This file places and moves them.
const NAVY = '#00274C', GOLD = '#FCBA30', PALE = '#E2ECF4', SKY = '#A7DEF3', ROAD = '#56606B';
const LOGOS = '../../../storyboards/why-school-buses-yellow/assets/logo-';
const NAMES = ['bus_right.png', 'bus_left.png', 'bus_front.png', 'bus_idle.png', 'hub.png', 'laptop.png', 'street_a.jpg'];
const IM = {};
window.ready = Promise.all([...NAMES.map(n => [n.split('.')[0], 'art/' + n]), ...['navy', 'navy-mono', 'white'].map(n => [n, LOGOS + n + '.png'])]
  .map(([k, src]) => { const m = new Image(); m.src = src; IM[k] = m; return m.decode(); }));
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const out = x => 1 - Math.pow(1 - cl(x), 3), inn = x => Math.pow(cl(x), 3), io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const px = v => v.toFixed(2) + 'px';
const im = (n, x, y, w, {r = 0, s = 1, o = '50% 50%'} = {}) => `<img src="${IM[n].src}" style="width:${px(w)};transform-origin:${o};transform:translate(${px(x)},${px(y)}) rotate(${r.toFixed(2)}deg) scale(${s.toFixed(4)})">`;
const hOf = (n, w) => w * IM[n].naturalHeight / IM[n].naturalWidth;
const box = (x, y, w, h, c, css = '') => `<div style="left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)};background:${c};${css}"></div>`;
const fill = c => box(0, 0, 1080, 1920, c);

// a street: sky, one building down to the kerb at KERB, and a plain road for the bus and the words. Nothing in front of it.
const KERB = 1000, GROUND = 1180;
function street(n, off) {
  const m = IM[n], h = m.naturalHeight, dash = Array.from({length: 6}, (_, i) => box(((i * 380 - off * 1.35) % 2280 + 2280) % 2280 - 380, 1560, 210, 20, '#FFFFFF')).join('');
  return fill(SKY) + `<img src="${m.src}" style="transform:translate(${px(-off)},${px(KERB - h)})">` + box(0, KERB, 1080, 920, ROAD) + dash;
}
function bus(side, x, ground, w, travel) {
  const h = hOf('bus_' + side, w), R = side === 'right', y = ground - h * (R ? .967 : .958), d = w * .0637, deg = travel / (w * .0511) * 57.3;
  return `<div style="transform:translate(${px(x)},${px(y)})">` + im('bus_' + side, 0, 0, w) +
    (R ? [[.2332, .797], [.9058, .797]] : [[.0905, .788], [.763, .788]]).map(([a, b]) => im('hub', w * a - d / 2, h * b - d / 2, d, {r: deg})).join('') + '</div>';
}
// the brand ring: one to a frame. ring() is whole, arc() is the part of it from a to b (0 to 1, clockwise from the top)
const ring = (x, y, r, w, c) => `<div style="width:${px(2 * r + w)};height:${px(2 * r + w)};border:${px(w)} solid ${c};border-radius:50%;transform:translate(${px(x - r - w / 2)},${px(y - r - w / 2)})"></div>`;
const arc = (x, y, r, w, c, a, b) => b - a < .001 ? '' : `<svg width="1080" height="1920" viewBox="0 0 1080 1920" fill="none"><circle cx="${x}" cy="${y}" r="${r}" stroke="${c}" stroke-width="${w}" pathLength="1000" stroke-dasharray="${(1000 * (b - a)).toFixed(1)} 1000" transform="rotate(${(360 * a - 90).toFixed(2)} ${x} ${y})"/></svg>`;
const num = (v, y, size, c, css = '') => `<div class="n" style="width:1080px;transform:translate(0,${px(y)});font-size:${size}px;color:${c};${css}">${v}</div>`;

// one bus, face on. 220 drivers for 436 routes is half, so half of the bus has no colour
const HERO = {w: 740, g: 1090};
function hero(t, gone, k = 1) {
  const {g, w} = HERO, cut = 1080 * (1 - gone), one = (n, a, b) => b - a < 1 ? '' : `<div style="width:1080px;height:1920px;clip-path:inset(0 ${px(1080 - b)} 0 ${px(a)})">` + im(n, 540 - w / 2, g - w * .985, w, {o: '50% 98%', s: k}) + '</div>';
  return box(100, 300, 880, 880, '#FEEBC0', 'border-radius:50%') + one('bus_front', 0, cut) + one('bus_idle', cut, 1080) + (gone > 0 && gone < 1 ? `<div style="width:1080px;height:1920px;clip-path:inset(${px(g - w * .95)} ${px(1079 - cut)} ${px(1920 - g + w * .13)} ${px(cut - 1)})">` + im('bus_idle', 540 - w / 2, g - w * .985, w, {o: '50% 98%', s: k}) + '</div>' : '');   // covers the seam
}
// one road line and its stops: 20 crowded, then 3
const LINE = 1062;
const stop = (x, on, r, s = 1) => s <= 0 ? '' : `<div style="width:${2 * r}px;height:${2 * r}px;border-radius:50%;background:${on ? GOLD : '#FFFFFF'};border:${px(r * .3)} solid ${NAVY};transform:translate(${px(x - r)},${px(LINE - r)}) scale(${s.toFixed(3)})"></div>`;
const RC = {x: 540, y: 740, r: 350, w: 84}, OUT = 17713 / 51525;

const SCENES = {
  hook: t => fill('#FFFFFF') + hero(t, .5 * io((t - SAID.hook + .1) / .7), .94 + .06 * out(t / .7) + .006 * t),
  pasco: t => street('street_a', 960 + 34 * t) + bus('right', -1000 + 1070 * out(t / 1.3) + 10 * t, GROUND, 930, 1070 * out(t / 1.3) + 50 * t),
  data: t => { const k = 1 + .035 * io(t / 3.2), y = 500 + 900 * (1 - out((t + .1) / .6)); return fill('#FFFFFF') + im('laptop', 40, y, 1000, {s: k, o: '50% 45%'}); },
  twenty: t => { const T = SAID.twenty, n = Math.max(0, Math.min(20, Math.floor(20 * t / T + .001))), nose = 27 + 54 * 20 * Math.min(t, T) / T - 27;
    return fill(PALE) + num(n || 1, 335, 600, NAVY) + bus('right', nose - 800, LINE - 6, 800, nose) + box(0, LINE - 7, 1080, 14, NAVY) + Array.from({length: 20}, (_, i) => stop(27 + 54 * i, i < n, 21)).join(''); },
  three: t => { const nose = 1010 * io((t + .1) / 1.7) + 14 * t; return fill(PALE) + num(3, 335, 600, NAVY) + bus('right', nose - 800, LINE - 6, 800, nose) + box(0, LINE - 7, 1080, 14, NAVY) + [180, 540, 900].map(x => stop(x, nose >= x, 38)).join(''); },
  gps: t => { const g = io((t - SAID.gps + .1) / .7); return fill(NAVY) + ring(1080, 1920, 330 + 12 * t + 330 * g, 84 + 40 * g, GOLD); },
  // the ring is all eligible students; the navy part is the 17,713 of 51,525 who were not riding
  third: t => { const no = t > SAID.third, a = OUT * io((t - SAID.third + .15) / .9), s = .9 + .1 * out(t / .5); return fill(PALE) + `<div style="width:1080px;height:1920px;transform-origin:540px 740px;transform:scale(${s.toFixed(4)})">` +
    ring(RC.x, RC.y, RC.r, RC.w, '#FFFFFF') + arc(RC.x, RC.y, RC.r, RC.w, NAVY, 0, a) + '</div>' + num(no ? '17K' : '51K', 602, 236, NAVY, 'letter-spacing:-3px') + num(no ? 'of 51K' : 'Eligible', 830, 62, NAVY, 'letter-spacing:-1px;font-weight:800'); },
  // the navy part leaves and the ring closes in yellow around the bus: the plan is drawn again, around the students who ride
  school: t => { const p = io(t / 1), q = io((t - .55) / 1.1), s = out((t - .7) / .35); return fill(PALE) + ring(RC.x, RC.y, RC.r, RC.w, '#FFFFFF') + arc(RC.x, RC.y, RC.r, RC.w, NAVY, OUT * p, OUT) + arc(RC.x, RC.y, RC.r, RC.w, GOLD, 0, q) +
    (s > 0 ? im('bus_front', 540 - 215, 740 - 222, 430, {s, o: '50% 50%'}) : num('17K', 602, 236, NAVY, `letter-spacing:-3px;opacity:${(1 - cl(t / .3)).toFixed(2)}`) + num('of 51K', 830, 62, NAVY, `letter-spacing:-1px;font-weight:800;opacity:${(1 - cl(t / .3)).toFixed(2)}`)); },
  routes: t => { const p = io((t - SAID.routes + .15) / .8), v = 436 - 163 * p, n = Math.round(v); return fill(NAVY) + ring(1080, 200, 330, 84, '#0D3459') +
    `<div class="lft" style="transform:translate(108px,620px)"><b>${n}</b><i>Routes</i></div>` + box(108, 1170, 864, 56, '#0D3459', 'border-radius:28px') + box(108, 1170, 864 * v / 436, 56, GOLD, 'border-radius:28px'); },
  mid: t => { const p = .5 * io((t - SAID.mid + .25) / .7); return fill(GOLD) + ring(540, 1240, 265, 84, '#FDD27A') + arc(540, 1240, 265, 84, NAVY, 0, p); },
  short: t => fill('#FFFFFF') + hero(t, .5 + .5 * io((t - SAID.short + .15) / .4), 1 + .012 * t),
  answer: t => fill(PALE) + ring(540, 1390, 420, 84, '#F1F6FA') + im('laptop', 20, 1100 + 860 * (1 - out((t + .1) / .6)), 1040, {s: 1 + .012 * t, o: '50% 45%'}),
  end: t => fill('#FFFFFF') + ring(1080, 0, 330 * (.8 + .2 * out(t / .6)) + 6 * t, 84, GOLD) + ring(0, 1920, 330 * (.8 + .2 * out(t / .6)) + 6 * t, 84, GOLD),
};
const TYPE = {gps: 1, mid: 1, answer: 1}, LOGO = {mid: 'navy-mono', gps: 'white', routes: 'white'};
const WIPE = {data: 'circle', gps: 'circle', third: 'circle', mid: 'circle', answer: 'circle', end: 'circle'};   // the others: a gold bar crosses
const FLOW = {school: 1};                                                                                           // no hand-over: the ring carries on
