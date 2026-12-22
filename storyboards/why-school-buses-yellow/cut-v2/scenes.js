// The pictures. Every shape is Freepik stock cut up by prep.py; this file only moves it. x, y and sizes are in 1080 x 1920 pixels.
const SKY = '#E2ECF4', SAND = '#FEEBC0', NAVY = '#00274C', GOLD = '#FCBA30';
const NAMES = ['bus_right.png', 'bus_left.png', 'bus_front.png', 'hub.png', 'bus_blank.png', 'bus_navy.png', 'bus_cream.png', 'fan.png', 'roller.png', 'brush.png', 'bucket.png', 'bucket_y.png', 
  'can.png', 'gun.png', 'spray.png', 'road.jpg', 'town_day.jpg', 'town_grey.jpg', 'town_dawn.jpg', 'town_dusk.jpg', ...[1, 2, 3, 5, 7, 9].map(i => `car${i}.png`)];
const IM = {};
window.ready = Promise.all(NAMES.map(n => { const m = new Image(); m.src = 'art/' + n; IM[n.split('.')[0]] = m; return m.decode(); }));
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const out = x => 1 - Math.pow(1 - cl(x), 3), io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const px = v => v.toFixed(2) + 'px';
// a picture by its left, top and width; extra css and rotation optional
const im = (n, x, y, w, {r = 0, css = ''} = {}) => `<img src="${IM[n].src}" style="left:0;top:0;width:${px(w)};transform:translate(${px(x)},${px(y)}) rotate(${r.toFixed(2)}deg);${css}">`;
const hOf = (n, w) => w * IM[n].naturalHeight / IM[n].naturalWidth;
const fill = c => `<div style="inset:0;background:${c}"></div>`;
const town = (n, off, y = 0) => `<img src="${IM[n].src}" style="left:0;top:0;height:1180px;transform:translate(${px(-off)},${px(y)})">`;
const road = () => im('road', 0, 940, 1157);
// a bus standing on y = ground; travel turns the hubs
function bus(side, x, ground, w, travel, css = '', skin = 'bus_' + side) {
  const h = hOf('bus_' + side, w), R = side === 'right', y = ground - h * (R ? .967 : .958), d = w * .0637, deg = travel / (w * .0511) * 57.3;
  return `<div style="left:0;top:0;transform:translate(${px(x)},${px(y)});${css}">` + im(skin, 0, 0, w) +
    (R ? [[.2332, .797], [.9058, .797]] : [[.0905, .788], [.763, .788]]).map(([a, b]) => im('hub', w * a - d / 2, h * b - d / 2, d, {r: deg})).join('') + '</div>';
}
const SCENES = {
  hook: t => town('town_day', 690 + 170 * t) + bus('right', 108 + 6 * t, 1152, 850, 176 * t, '', t < .47 ? 'bus_right' : t < .71 ? 'bus_navy' : t < .95 ? 'bus_blank' : t < 1.43 ? 'bus_cream' : 'bus_right'),
  y1939: (t, d) => { const x = 1080 - 1010 * out(t / 1.5) - 14 * Math.max(0, t - 1.5); return fill(SAND) + road() + im('car7', x, 688, 960); },
  nostandard: (t, d) => fill(SAND) + ['car9', 'car3', 'car5', 'car2', 'car7', 'car1'].map((c, i) =>
    im(c, (i % 2 ? 540 : 34) + 640 * (1 - out((t - i * .11) / .55)) + (t < i * .11 ? 2000 : 0) - 8 * t, 335 + Math.floor(i / 2) * 272, 545)).join(''),
  type: () => fill(GOLD),
  tools: (t, d) => fill(SKY) + im('roller', 90 - 8 * t, 400 + 900 * (1 - out(t / .6)), 480, {r: -14}) + im('brush', 730 + 6 * t, 380 + 900 * (1 - out((t - .25) / .6)), 226, {r: 16}) +
    im('bucket', 250, 690 + 700 * (1 - out((t - .5) / .6)), 600),
  fan: (t, d) => fill(SKY) + im('fan', 100, 560 - 14 * t, 880 + 14 * t, {r: -40 * (1 - out(t / .9)), css: 'transform-origin:42% 86%'}),
  roller: (t, d) => { const y = 1010 - 660 * io(t / 2.3), w = 1010; return fill(SKY) + `<div style="left:174px;top:${px(y + 60)};width:858px;height:1400px;background:${GOLD}"></div>` + im('roller', 30, y, w); },
  spot: (t, d) => town('town_grey', 60 + 34 * t) + bus('right', -900 + 975 * out(t / 1.5) + 14 * t, 1138, 916, 975 * out(t / 1.5) + 48 * t),
  morning: (t, d) => town('town_dawn', 200 - 26 * t) + bus('left', 1080 - 990 * out(t / 1.3) - 20 * t, 1144, 916, -990 * out(t / 1.3) - 46 * t),
  evening: (t, d) => town('town_dusk', 20 + 26 * t) + bus('right', -920 + 990 * out(t / 1.3) + 20 * t, 1144, 916, 990 * out(t / 1.3) + 46 * t),
  can: (t, d) => { const w = 700 + 12 * t; return fill(NAVY) + im('can', 560 - w * .56, 1130 - hOf('can', w) + 1000 * (1 - out(t / .6)), w); },
  can2: (t, d) => { const w = 736 + 8 * t; return fill(GOLD) + im('can', 560 - w * .56, 1130 - hOf('can', w), w); },
  y1978: (t, d) => { const k = io((t - .55) / .8); return fill(SKY) + im('can', 200 - 1100 * k, 570, 540) + im('bucket_y', 210 + 1100 * (1 - k) - 12 * Math.max(0, t - 1.35), 640, 660); },
  spray: (t, d) => { const k = io((t - .2) / 3), nx = 150 + 1180 * k, cut = cl((nx - 130 - 50) / 980, 0, 1), dr = Math.max(0, t - 3.1) * 16;
    return fill(SKY) + road() + im('bus_blank', 50 + dr, 1130 - hOf('bus_blank', 980) * .967, 980) +
      `<div style="left:0;top:0;width:${px(50 + dr + 980 * cut)};height:1180px;overflow:hidden">` + bus('right', 50 + dr, 1130, 980, dr) + '</div>' +
      (k < .99 ? im('spray', nx - 178, 800 - 6, 150, {css: `opacity:${Math.floor(t * 10) % 2 ? 1 : .55}`}) : '') + im('gun', nx, 800, 470); },
  row: (t, d) => { const s = i => out((t - i * .14) / .5); return town('town_day', 1960 + 10 * t) + [0, 2, 1].map((c, i) => { const w = (c === 1 ? 420 : 330) * (.9 + .1 * s(i)) + 8 * t, cx = [205, 540, 875][c];
    return im('bus_front', cx - w / 2, (c === 1 ? 1172 : 1120) - w * .97, w); }).join(''); },
  school: (t, d) => town('town_day', 905 - 10 * t) + bus('left', 1090 - 975 * out(t / 1.7), 1152, 850, -975 * out(t / 1.7)),
  end: (t, d) => town('town_day', 640 - 90 * t, -170) + bus('left', 90 - 6 * t, 968, 900, -96 * t),
};
let lastPic = '';
function picture(name, t, d) { const h = SCENES[name](Math.max(0, t), d); if (h !== lastPic) document.querySelector('#pic').innerHTML = lastPic = h; return h; }
