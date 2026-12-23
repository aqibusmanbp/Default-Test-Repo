// Every shot is one full 1080 x 1920 picture with one thing to look at. The buses and the school are Freepik stock in their own colours,
// the laptop is the brand guide's with a real BusPlanner screen, and the ring is the guide's: one to a frame. This file places and moves them.
const NAVY = '#00274C', GOLD = '#FCBA30', PALE = '#E2ECF4', SKY = '#A7DEF3', ROAD = '#56606B';
const LOGOS = '../../../storyboards/why-school-buses-yellow/assets/logo-';
const NAMES = ['bus_right.png', 'bus_left.png', 'bus_front.png', 'bus_idle.png', 'hub.png', 'laptop.png', 'bus_right_idle.png', 'ui_stops.png', 'ui_gps0.png', 'ui_gps.png', 'ui_chart0.png', 'ui_chart.png', 'street_a.jpg'];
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
function bus(side, x, ground, w, travel, idle = '') {
  const h = hOf('bus_' + side, w), R = side === 'right', y = ground - h * (R ? .967 : .958), d = w * .0637, deg = travel / (w * .0511) * 57.3;
  return `<div style="transform:translate(${px(x)},${px(y)})">` + im('bus_' + side + idle, 0, 0, w) +
    (R ? [[.2332, .797], [.9058, .797]] : [[.0905, .788], [.763, .788]]).map(([a, b]) => im('hub', w * a - d / 2, h * b - d / 2, d, {r: deg})).join('') + '</div>';
}
// the brand ring: one to a frame. ring() is whole, arc() is the part of it from a to b (0 to 1, clockwise from the top)
const ring = (x, y, r, w, c) => `<div style="width:${px(2 * r + w)};height:${px(2 * r + w)};border:${px(w)} solid ${c};border-radius:50%;transform:translate(${px(x - r - w / 2)},${px(y - r - w / 2)})"></div>`;
const arc = (x, y, r, w, c, a, b) => b - a < .001 ? '' : `<svg width="1080" height="1920" viewBox="0 0 1080 1920" fill="none"><circle cx="${x}" cy="${y}" r="${r}" stroke="${c}" stroke-width="${w}" pathLength="1000" stroke-dasharray="${(1000 * (b - a)).toFixed(1)} 1000" transform="rotate(${(360 * a - 90).toFixed(2)} ${x} ${y})"/></svg>`;
const num = (v, y, size, c, css = '') => `<div class="n" style="width:1080px;transform:translate(0,${px(y)});font-size:${size}px;color:${c};${css}">${v}</div>`;

// shot 11: the driverless bus from the opening again, close up, losing the last of its colour
function hero(t, gone, k) {
  const g = 1140, w = 760, cut = 1080 * (1 - gone), one = (n, a, b) => b - a < 1 ? '' : `<div style="width:1080px;height:1920px;clip-path:inset(0 ${px(1080 - b)} 0 ${px(a)})">` + im(n, 540 - w / 2, g - w * .985, w, {o: '50% 98%', s: k}) + '</div>';
  return fill(NAVY) + box(0, 1120, 1080, 800, GOLD) + one('bus_front', 0, cut) + one('bus_idle', cut, 1080);
}
// the brand guide's laptop with a live screen: html in the screenshot's own pixels, W wide. The laptop is 1240 wide, its screen 884 x 544 at 177, 21
const laptop = (html, W, cy, w, s = 1) => { const k = w / 1240 * s; return `<div style="width:1240px;height:627px;transform-origin:0 0;transform:translate(${px(540 - 620 * k)},${px(cy - 313 * k)}) scale(${k.toFixed(5)})">` + im('laptop', 0, 0, 1240) +
  `<div style="left:177px;top:21px;width:884px;height:544px;overflow:hidden"><div style="width:${W}px;height:${W}px;transform-origin:0 0;transform:scale(${(884 / W).toFixed(5)})">${html}</div></div></div>`; };
const at = (n, w) => `<img src="${IM[n].src}" style="width:${w}px">`;
const cursor = (P, t, press = []) => { let i = 0; while (i < P.length - 1 && t > P[i + 1][0]) i++; const a = P[i], b = P[i + 1] || a, p = b === a ? 0 : io((t - a[0]) / (b[0] - a[0])), s = 1.9 - (press.some(c => t > c && t < c + .13) ? .35 : 0);
  return `<svg width="20" height="26" viewBox="0 0 20 26" style="transform-origin:0 0;transform:translate(${px(a[1] + (b[1] - a[1]) * p)},${px(a[2] + (b[2] - a[2]) * p)}) scale(${s})"><path d="M1.5 1.5V20L6 16L9 23.5L12.5 22L9.5 14.7H16Z" fill="#FFFFFF" stroke="#111111" stroke-width="1.6" stroke-linejoin="round"/></svg>`; };

// Stop Sets: the cursor goes down the list and each set lights up on the map
const SETS = [['#00D600', [[252, 47], [617, 11], [600, 49], [710, 27], [501, 85], [408, 142], [390, 199], [426, 221], [492, 290]]],
  ['#8000FF', [[31, 157], [125, 194], [67, 221], [182, 232], [124, 325], [280, 307], [221, 349], [275, 387], [259, 419], [314, 450], [49, 461], [38, 476]]],
  ['#800040', [[115, 561], [188, 553], [252, 596], [152, 634], [253, 634], [356, 630], [430, 602], [529, 602]]],
  ['#D7D700', [[472, 425], [267, 488], [377, 484], [438, 483], [424, 494], [349, 509], [408, 523]]]];
const pin = (x, y, c, s) => `<svg width="16" height="22" viewBox="0 0 16 22" style="transform-origin:8px 21px;transform:translate(${x - 8}px,${y - 21}px) scale(${s.toFixed(3)})"><path d="M8 21C7.4 15.5 1.5 12.6 1.5 7.5A6.5 6.5 0 0 1 14.5 7.5C14.5 12.6 8.6 15.5 8 21Z" fill="${c}" stroke="#222222" stroke-width="1"/></svg>`;
const TS = [.75, 1.3, 1.85, 2.4];
function stops(t) {
  let k = -1; TS.forEach((v, i) => { if (t >= v) k = i; });
  const on = k < 0 ? 0 : cl((t - TS[k]) / .12), crop = (x, y, w, h) => `<div style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden"><img src="${IM.ui_stops.src}" style="width:1078px;left:${-x}px;top:${-y}px"></div>`;
  return at('ui_stops', 1078) + (k < 0 ? '' : box(0, 0, 1078, 662, `rgba(255,255,255,${(.72 * (k ? 1 : on)).toFixed(2)})`) + SETS[k][1].map(([x, y], i) => pin(x, y, SETS[k][0], 1 + 1.15 * out((t - TS[k] - .012 * i) / .22))).join('') +
    crop(546, 134, 507, 406) + `<div style="left:646px;top:${195 + 20 * k}px;width:326px;height:20px;background:#CCE8FF;mix-blend-mode:multiply"></div><div style="left:558px;top:${194 + 20 * k}px;width:415px;height:22px;border:2px solid #0078D7"></div>`) +
    cursor([[0, 820, 420], [.2, 820, 420], ...TS.flatMap((v, i) => [[v - .08, 612, 206 + 20 * i], [v + .2, 612, 206 + 20 * i]])], t, TS.map(v => v - .04));
}
// GPS, planned against actual: a click, and the path the bus really took draws over the plan
const PATH = 'M880 60L805 53L718 50L585 47L505 42L503 100L498 178L489 231L530 244L590 262L640 284L680 309L723 345L775 373L806 388L808 402L750 416L700 440L650 476L622 496L570 491L510 476L449 462L300 460L200 460L95 449';
function compare(t) {
  const c = .8, p = io((t - c - .05) / 1.25);
  return at('ui_gps0', 874) + `<svg width="874" height="538" viewBox="0 0 874 538"><defs><mask id="pm" maskUnits="userSpaceOnUse" x="0" y="0" width="874" height="538"><path d="${PATH}" fill="none" stroke="#fff" stroke-width="20" pathLength="1000" stroke-dasharray="${(1000 * p).toFixed(1)} 2000"/></mask></defs><image href="${IM.ui_gps.src}" width="874" height="538" mask="url(#pm)"/></svg>` +
    (p < 1 ? box(124, 287, 170, 17, '#F0F0F0') : '') + (t > c && t < c + .16 ? box(129, 88, 100, 18, 'rgba(0,120,215,.35)') : '') + cursor([[0, 300, 230], [.2, 300, 230], [c - .1, 196, 99], [c + .3, 196, 99], [c + .9, 262, 215]], t, [c - .03]);
}
// the eligibility chart fills in, slice by slice, then its counts
function chart(t) {
  const p = io((t - .3) / 1.3), a = 2 * Math.PI * Math.min(p, .9999), R = 260, x = 670 + R * Math.sin(a + .05), y = 239 - R * Math.cos(a + .05), x0 = 670 + R * Math.sin(.05), y0 = 239 - R * Math.cos(.05);
  const rows = [.8, 1, 1.2, 1.4].map((v, i) => t > v + .3 ? `<rect x="868" y="${185 + 20 * i}" width="235" height="20" fill="#fff"/>` : '').join('');
  return at('ui_chart0', 1176) + `<svg width="1176" height="723" viewBox="0 0 1176 723"><defs><clipPath id="pc"><path d="M670 239L${x0} ${y0}A${R} ${R} 0 ${a > Math.PI ? 1 : 0} 1 ${x} ${y}Z"/></clipPath><clipPath id="pb"><rect x="480" y="100" width="378" height="282"/></clipPath><mask id="pr" maskUnits="userSpaceOnUse" x="0" y="0" width="1176" height="723">${rows}</mask></defs>` +
    (p > 0 ? `<g clip-path="url(#pb)"><image href="${IM.ui_chart.src}" width="1176" height="723" clip-path="url(#pc)"/></g>` : '') + `<image href="${IM.ui_chart.src}" width="1176" height="723" mask="url(#pr)"/></svg>` + cursor([[0, 1000, 470], [1.3, 1000, 470], [1.9, 985, 300]], t);
}
// one road line and its stops: 20 crowded, then 3
const LINE = 1062;
const stop = (x, on, r, s = 1) => s <= 0 ? '' : `<div style="width:${2 * r}px;height:${2 * r}px;border-radius:50%;background:${on ? GOLD : '#FFFFFF'};border:${px(r * .3)} solid ${NAVY};transform:translate(${px(x - r)},${px(LINE - r)}) scale(${s.toFixed(3)})"></div>`;
const RC = {x: 540, y: 740, r: 350, w: 84}, OUT = 17713 / 51525;

const SCENES = {
  // the question as a poster: routes on navy, drivers on yellow, two buses between them. On "220" one of the two loses its colour
  hook: t => { const T = SAID.hook, g = cl((t - T + .1) / .3), L = 1120;
    const q = (y, c, a, n, b) => `<div class="po" style="transform:translate(108px,${y}px);color:${c}">${a}<b${y < 600 ? ` style="color:${GOLD}"` : ''}>${n} <i>${b}</i></b></div>`, words = q(332, '#FFFFFF', 'What would you do with', 436, 'routes') + q(L + 40, NAVY, 'and only', 220, 'drivers?');
    const base = fill(NAVY) + box(0, L, 1080, 800, GOLD);
    if (window.V === 'drive') {                                               // the other option: a line of buses drives past and stops
      const w = 800, pitch = 860, stopAt = T + .1, tr = t < stopAt - .9 ? t : stopAt - .9 + .45 * (1 - Math.pow(1 - cl((t - stopAt + .9) / .9), 2)), off = 700 * (tr - stopAt + .45); let h = base;
      for (let i = -8; i < 3; i++) { const x = 240 + i * pitch + off; if (x > -w && x < 1080) h += bus('right', x, L + 8, w, off + i * pitch) + (i % 2 === 0 && g > 0 ? `<div style="opacity:${g.toFixed(2)}">` + bus('right', x, L + 8, w, off + i * pitch, '_idle') + '</div>' : ''); }
      return h + words; }
    const k = .86 + .14 * out(t / .5) + .004 * t, hop = (x, d, on) => { const b = on ? 12 * Math.abs(Math.sin(Math.PI * (t / B + d))) : 0; return px(L + 14 - 484 * .985 * 1.02 - b); };
    const one = (n, x, d, on) => im(n, x, parseFloat(hop(x, d, on)), 494, {s: k, o: '50% 98%'});
    return base + one('bus_front', 34, 0, 1) + one('bus_front', 552, .5, g < 1) + (g > 0 ? `<div style="opacity:${g.toFixed(2)}">` + one('bus_idle', 552, .5, g < 1) + '</div>' : '') + words; },
  pasco: t => street('street_a', 960 + 34 * t) + bus('right', -1000 + 1070 * out(t / 1.3) + 10 * t, GROUND, 930, 1070 * out(t / 1.3) + 50 * t),
  data: t => fill('#FFFFFF') + laptop(stops(t), 1078, 800 + 900 * (1 - out((t + .1) / .6)), 1000 + 330 * io((t - .35) / 1)),
  twenty: t => { const T = SAID.twenty, n = Math.max(0, Math.min(20, Math.floor(20 * t / T + .001))), nose = 27 + 54 * 20 * Math.min(t, T) / T - 27;
    return fill(PALE) + num(n || 1, 335, 600, NAVY) + bus('right', nose - 800, LINE - 6, 800, nose) + box(0, LINE - 7, 1080, 14, NAVY) + Array.from({length: 20}, (_, i) => stop(27 + 54 * i, i < n, 21)).join(''); },
  three: t => { const nose = 1010 * io((t + .1) / 1.7) + 14 * t; return fill(PALE) + num(3, 335, 600, NAVY) + bus('right', nose - 800, LINE - 6, 800, nose) + box(0, LINE - 7, 1080, 14, NAVY) + [180, 540, 900].map(x => stop(x, nose >= x, 38)).join(''); },
  gps: t => fill(NAVY) + ring(1080, 200, 330, 84, '#0D3459') + laptop(compare(t), 874, 800, 1000 + 330 * io((t - .2) / 1)),
  // the ring is all eligible students; the navy part is the 17,713 of 51,525 who were not riding
  third: t => { const no = t > SAID.third, a = OUT * io((t - SAID.third + .15) / .9), s = .9 + .1 * out(t / .5); return fill(PALE) + `<div style="width:1080px;height:1920px;transform-origin:540px 740px;transform:scale(${s.toFixed(4)})">` +
    ring(RC.x, RC.y, RC.r, RC.w, '#FFFFFF') + arc(RC.x, RC.y, RC.r, RC.w, NAVY, 0, a) + '</div>' + num(no ? '17K' : '51K', 602, 236, NAVY, 'letter-spacing:-3px') + num(no ? 'of 51K' : 'Eligible', 830, 62, NAVY, 'letter-spacing:-1px;font-weight:800'); },
  // the navy part leaves and the ring closes in yellow around the bus: the plan is drawn again, around the students who ride
  school: t => { const p = io(t / 1), q = io((t - .55) / 1.1), s = out((t - .7) / .35); return fill(PALE) + ring(RC.x, RC.y, RC.r, RC.w, '#FFFFFF') + arc(RC.x, RC.y, RC.r, RC.w, NAVY, OUT * p, OUT) + arc(RC.x, RC.y, RC.r, RC.w, GOLD, 0, q) +
    (s > 0 ? im('bus_front', 540 - 215, 740 - 222, 430, {s, o: '50% 50%'}) : num('17K', 602, 236, NAVY, `letter-spacing:-3px;opacity:${(1 - cl(t / .3)).toFixed(2)}`) + num('of 51K', 830, 62, NAVY, `letter-spacing:-1px;font-weight:800;opacity:${(1 - cl(t / .3)).toFixed(2)}`)); },
  routes: t => { const p = io((t - SAID.routes + .15) / .8), v = 436 - 163 * p, n = Math.round(v); return fill(NAVY) + ring(1080, 200, 330, 84, '#0D3459') +
    `<div class="lft" style="transform:translate(108px,620px)"><b>${n}</b><i>Routes</i></div>` + box(108, 1170, 864, 56, '#0D3459', 'border-radius:28px') + box(108, 1170, 864 * v / 436, 56, GOLD, 'border-radius:28px'); },
  mid: t => { const p = .5 * io((t - SAID.mid + .25) / .7); return fill(GOLD) + ring(540, 1240, 265, 84, '#FDD27A') + arc(540, 1240, 265, 84, NAVY, 0, p); },
  short: t => hero(t, io((t - SAID.short + .3) / .55), 1 + .012 * t),
  answer: t => fill(PALE) + laptop(chart(t - .4), 1176, 1390 + 860 * (1 - out((t + .1) / .6)), 1040 + 200 * io((t - .6) / 1.2)),
  end: t => fill('#FFFFFF') + ring(1080, 0, 330 * (.8 + .2 * out(t / .6)) + 6 * t, 84, GOLD) + ring(0, 1920, 330 * (.8 + .2 * out(t / .6)) + 6 * t, 84, GOLD),
};
const TYPE = {mid: 1, answer: 1}, LOGO = {hook: 'white', short: 'white', mid: 'navy-mono', gps: 'white', routes: 'white'};
const WIPE = {data: 'circle', gps: 'circle', third: 'circle', mid: 'circle', answer: 'circle', end: 'circle'};   // the others: a gold bar crosses
const FLOW = {school: 1};                                                                                           // no hand-over: the ring carries on
