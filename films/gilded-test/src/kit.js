// Midas test: drawing kit. Flat pigment, firm ink line, white-lead strokes, and leaf that spreads square by square.
const { createCanvas, Path2D, DOMMatrix } = require('@napi-rs/canvas');
const L = require('./vendor/leaf.js'); const { clamp, lerp, seg, eo, ss, TAU, h2, vn, tubePath, catmull, P2 } = L;
const { GRAINC } = L.init(); const W = 1920, H = 1080;
const C = { lap: '#16245e', lapD: '#0b1338', lapL: '#2a3f94', ink: '#1d110b', skin: '#dca57a', skinD: '#b0754b', skinL: '#fff0d2', god: '#e9cdb8', godD: '#b9937c',
  verm: '#c23a22', vermD: '#841f10', vermL: '#ea7a55', tyr: '#742c62', tyrD: '#47183c', tyrL: '#b4659c', verd: '#3f8f7a', verdD: '#235748', verdL: '#8cc9b0',
  bread: '#c9a57a', breadD: '#94724c', stone: '#8d8aa6', stoneD: '#5d5a78', glaze: '#1c1410', terra: '#a8573a', terraD: '#74351f', cream: '#efe2c4', beard: '#38201a', beardL: '#8d6248', lip: '#a8442f', dark: '#2a0f0c' };
const sm = (pts, close = true) => { // smooth closed/open curve; a point with a third value 1 is a corner
  const n = pts.length, p = new Path2D(), at = i => close ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]; p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (close ? n : n - 1); i++) { const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), k = 1 / 6;
    const t1 = b[2] ? [0, 0] : [(c[0] - a[0]) * k, (c[1] - a[1]) * k], t2 = c[2] ? [0, 0] : [(d[0] - b[0]) * k, (d[1] - b[1]) * k];
    p.bezierCurveTo(b[0] + t1[0], b[1] + t1[1], c[0] - t2[0], c[1] - t2[1], c[0], c[1]); }
  if (close) p.closePath(); return p; };
const S = (pts, u, ox = 0, oy = 0) => pts.map(q => [q[0] * u + ox, q[1] * u + oy, q[2]]);
const ink = (g, p, w, col = C.ink) => { g.strokeStyle = col; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.stroke(p); };
const fill = (g, p, col) => { g.fillStyle = col; g.fill(p); };
const rim = (g, p, col, w, dx = 0, dy = 0) => { g.save(); g.clip(p); g.translate(dx, dy); g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.stroke(p); g.restore(); };
const hi = (g, pts, w = 3, a = .85, col = '255,248,228') => { g.strokeStyle = `rgba(${col},${a})`; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.stroke(sm(pts, false)); };
const dot = (g, x, y, r, col = C.skinL) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
const pig = (g, p, col, dark, lw = 5, rw = 14) => { fill(g, p, col); rim(g, p, dark, rw, 0, 0); ink(g, p, lw); };
// several shapes as one silhouette: ink all, then fill all
const union = (g, ps, col, dark, lw = 5, rw = 0) => { ps.forEach(p => ink(g, p, lw * 2)); ps.forEach(p => fill(g, p, col)); if (rw) ps.forEach(p => rim(g, p, dark, rw, 0, 0)); };

// ---------------------------------------------------------------- ground
let GR; function ground(g, cx = 0, cy = 0) {
  if (!GR) { GR = createCanvas(W + 400, H + 300); const q = GR.getContext('2d'); q.fillStyle = C.lap; q.fillRect(0, 0, 2400, 1400);
    const im = q.getImageData(0, 0, GR.width, GR.height), d = im.data, w = GR.width; // ground lapis: coarse powder and slow brush clouds
    for (let y = 0; y < GR.height; y++) for (let x = 0; x < w; x++) { const n = vn(x / 260, y / 180) * .6 + vn(x / 70 + 9, y / 45) * .4 - .5, m = h2(x >> 1, y >> 1) - .5, st = vn(x / 180, y / 5) - .5; const v = 1 + .5 * n + .34 * m + .05 * st, i = (y * w + x) * 4;
      d[i] = 22 * v; d[i + 1] = 36 * v; d[i + 2] = 96 * v; if (h2(x, y + 7) > .9975) { d[i] += 40; d[i + 1] += 55; d[i + 2] += 95; } }
    q.putImageData(im, 0, 0); }
  g.drawImage(GR, -200 - cx * .25, -150 - cy * .25);
}
let VG; function vignette(g) { if (!VG) { VG = createCanvas(W, H); const q = VG.getContext('2d'), r = q.createRadialGradient(960, 540, 420, 960, 540, 1160); r.addColorStop(0, 'rgba(5,8,28,0)'); r.addColorStop(1, 'rgba(5,8,28,.5)'); q.fillStyle = r; q.fillRect(0, 0, W, H); } g.drawImage(VG, 0, 0); }

// ---------------------------------------------------------------- leaf that spreads from a touch
// path/box in local units; org = touch points [[x,y,t0],...]; t = now; dur = time to cross `far`; S = square size
function leafSpread(g, path, box, org, t, o = {}) {
  const Sq = o.s || 44, sc = Sq / 100, far = o.far || Math.hypot(box[2], box[3]), dur = o.dur || 1.1; if (!org.some(q => t > q[2])) return 0;
  const j0 = Math.floor(box[1] / Sq), j1 = Math.floor((box[1] + box[3]) / Sq), on = new Path2D(), bole = new Path2D(), fl = []; let n = 0, tot = 0;
  for (let j = j0; j <= j1; j++) { const ox = L.rowOff(j) * sc; for (let i = Math.floor((box[0] + ox) / Sq); i <= Math.floor((box[0] + box[2] + ox) / Sq); i++) {
    const x = i * Sq - ox, y = j * Sq, cx = x + Sq / 2, cy = y + Sq / 2; let ta = 1e9;
    for (const q of org) { const d = Math.hypot(cx - q[0], cy - q[1]) / far + (h2(i * 5 + 1, j * 9 + 4) - .5) * .7 * Sq / far; ta = Math.min(ta, q[2] + dur * (1 - Math.cbrt(clamp(1 - Math.max(0, d), 0, 1)))); }
    tot++; const a = t - ta; if (a > 0) { n++; const k = lerp(.82, 1, eo(a / .125)), m = Sq * (1 - k) / 2; on.rect(x + m - .4, y + m - .4, Sq * k + .8, Sq * k + .8); if (a < .4) fl.push([x, y, 1 - a / .4, i, j]); }
    else if (a > -.07 && h2(i * 3 + 2, j * 5 + 1) > .35) { const m = Sq * (.12 + .2 * h2(i, j + 3)); bole.rect(x + m, y + m * .7, Sq - m * 1.6, Sq - m * 1.5); } } }
  g.save(); g.clip(path); g.fillStyle = 'rgba(122,44,24,.62)'; g.fill(bole); g.clip(on); L.setZoom(1.2);
  L.leaf(g, path, box, { scale: sc, line: false, rimW: 9, dim: o.dim || 0, nomask: true });
  g.globalCompositeOperation = 'multiply'; { const q = g.createLinearGradient(box[0], box[1], box[0] + box[2] * .7, box[1] + box[3]); q.addColorStop(0, '#fff3c4'); q.addColorStop(.45, '#fcd878'); q.addColorStop(1, '#e9ac45'); g.fillStyle = q; g.fillRect(box[0] - 4, box[1] - 4, box[2] + 8, box[3] + 8); }
  // light: a band crossing the leaf, answered square by square according to each square's tilt
  g.globalCompositeOperation = 'screen';
  for (let j = j0; j <= j1; j++) { const ox = L.rowOff(j) * sc; for (let i = Math.floor((box[0] + ox) / Sq); i <= Math.floor((box[0] + box[2] + ox) / Sq); i++) { const x = i * Sq - ox, y = j * Sq;
    const u = (x - box[0]) / box[2] + .35 * (y - box[1]) / box[3], b = o.band == null ? 0 : Math.exp(-Math.pow((u - o.band) / .2, 2)), tl = .5 + .5 * Math.cos(L.leafTilt(i, j) + (o.band || 0) * 2.2), v = .10 * tl + b * (.18 + .5 * tl);
    if (v > .02) { g.fillStyle = `rgba(255,214,120,${v.toFixed(3)})`; g.fillRect(x, y, Sq, Sq); } } }
  for (const f of fl) { g.fillStyle = `rgba(255,225,150,${(.55 * f[2]).toFixed(3)})`; g.fillRect(f[0], f[1], Sq, Sq); }
  g.globalCompositeOperation = 'source-over';
  g.restore();
  let st = 0; for (const f of fl) if (st < 3 && h2(f[3] * 3, f[4] * 7) > .8 && f[2] > .3 && g.isPointInPath && inside(g, path, f[0] + Sq / 2, f[1] + Sq / 2)) { st++; star(g, f[0] + Sq / 2, f[1] + Sq / 2, Sq * .62 * f[2]); }
  return n / tot;
}
const inside = (g, p, x, y) => { g.save(); g.resetTransform(); const r = g.isPointInPath(p, x, y); g.restore(); return r; };
function star(g, x, y, r) { g.fillStyle = '#ffeab0'; g.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, q = k % 2 ? r * .16 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.fill(); }

// ---------------------------------------------------------------- the face, profile to the left. u = unit, e: 0 delight, 1 dread
function face(g, x, y, u, o = {}) {
  const e = o.e || 0, eb = o.eb ?? e, em = o.em ?? e, bl = o.blink || 0, lx = lerp(0, -.14, e) + (o.lx || 0), ly = lerp(-.02, .12, e) + (o.ly || 0), lw = Math.max(3, u * .11);
  g.save(); g.translate(x, y); g.rotate((o.tilt ?? lerp(4, -3, e)) * Math.PI / 180); const s = pts => S(pts, u);
  const jaw = .55 * em;
  // cloak and shoulders
  const cloak = sm(s([[1.9, 7.6, 1], [4.6, 9.2], [8.6, 11.2], [11.5, 15], [12, 22, 1], [-7.5, 22, 1], [-6.4, 16], [-4.2, 12.6], [-1.2, 10.8]]));
  const neck = sm(s([[-1.5, 4.8, 1], [-1.3, 8.2], [-2.6, 11.4], [-1.2, 13.4], [3.2, 12.6], [4.2, 9.4], [3.6, 6.6], [3.6, 2, 1]]));
  pig(g, neck, C.skin, C.skinD, lw, u * .5);
  hi(g, s([[2.4, 7.2], [1.5, 9.4], [-.4, 11.4]]), lw * .7, .35, '120,70,40');
  pig(g, cloak, C.tyr, C.tyrD, lw, u * .55);
  g.save(); g.clip(cloak); for (const f of [[[2.4, 9.2], [1.2, 13], [-1.2, 17], [-2.2, 22]], [[4.6, 9.8], [4.4, 14], [3, 18], [2.6, 22]], [[7.6, 11.2], [8, 15], [7.2, 19], [7.2, 22]], [[-2.4, 12.4], [-3.8, 15.6], [-4.6, 22]]]) { hi(g, s(f), lw * .9, .9, '60,18,50'); hi(g, s(f.map(q => [q[0] + .28, q[1]])), lw * .45, .5, '214,150,196'); }
  // cream meander-dash hem along the neckline
  const hem = s([[1.9, 7.9], [.6, 10], [-1.2, 11.3], [-4.2, 13.2], [-6.2, 16.4]]); g.restore(); ink(g, sm(hem, false), u * .62); ink(g, sm(hem, false), u * .42, C.cream);
  g.setLineDash([u * .34, u * .3]); g.lineCap = 'butt'; g.strokeStyle = C.vermD; g.lineWidth = u * .16; g.stroke(sm(hem, false)); g.setLineDash([]);
  // head: one skin silhouette, Greek line from brow to nose
  const prof = [[-3.3, -3.2, 1], [-4.1, -1.9], [-4.3, -.6], [-4.35, .1], [-4.85, 1.2], [-5.65, 2.3], [-5.62, 2.72], [-5.1, 2.98], [-4.45, 3.02], [-4.42, 3.35, 1], [-4.85, 3.75], [-4.72, 4.06 + jaw * .2], [-4.3, 4.12 + jaw * .4, 1], [-4.62, 4.5 + jaw], [-4.3, 4.95 + jaw], [-4.2, 5.4 + jaw], [-4.4, 5.9 + jaw], [-3.7, 6.7 + jaw], [-1.6, 6.3 + jaw * .5], [.8, 4.7], [2.6, 3.4], [3.9, .4], [3.4, -2.6, 1]];
  const skin = sm(s(prof)); fill(g, skin, C.skin);
  g.save(); g.clip(skin); // planes: cheek and brow in darker flat bands, light on the edge that faces the picture
  fill(g, sm(s([[-3.0, 2.6], [-1.7, 2.1], [-.5, 1.5], [.6, 1.2], [.6, 5], [-2.2, 5]])), 'rgba(176,117,75,.55)');
  g.restore(); rim(g, skin, C.skinD, u * .42, 0, 0); ink(g, skin, lw);
  hi(g, s([[-3.95, -1.2], [-4.07, -.2], [-4.45, 1.0], [-5.1, 2.1]]), lw * .75, .9);
  // nostril and nose wing
  hi(g, s([[-4.5, 2.05], [-4.1, 2.35], [-4.2, 2.85], [-4.6, 2.9]]), lw * .75, 1, '80,36,20'); fill(g, sm(s([[-5.05, 2.78], [-4.75, 2.6], [-4.55, 2.82]])), C.dark);
  hi(g, s([[-4.15, 2.6], [-3.6, 3.0], [lerp(-3.05, -3.3, em), lerp(3.3, 3.9, em)]]), lw * .55, .7, '120,66,38');
  // ear
  const ear = sm(s([[.2, .1], [1.0, -.5], [1.75, .1], [1.5, 1.4], [.8, 2.2], [.3, 1.7]])); 
  // beard: one dark mass with combed cream-brown strokes, front lock curls
  const by = jaw, beard = sm(s([[.35, .4, 1], [.1, 1.8], [-.7, 2.9], [-1.7, 3.25 + by * .2], [-2.6, 3.2 + by * .2], [-3.4, 3.05 + by * .1], [-4.25, 3.12], [-4.7, 3.42], [-4.1, 3.75], [-3.55, 4.0 + by * .5], [-3.5, 4.6 + by], [-4.05, 4.85 + by], [-4.75, 5.3 + by], [-5.05, 6.4 + by], [-5.3, 7.7 + by], [-4.9, 9.1 + by], [-3.9, 9.5 + by], [-2.6, 8.9 + by], [-.8, 7.6 + by], [.9, 6.1 + by * .5], [2.0, 4.2], [1.9, 2.2], [1.3, 1.0]]));
  fill(g, beard, C.beard); ink(g, beard, lw);
  g.save(); g.clip(beard); for (let k = 0; k < 11; k++) { const f = k / 10, a = [lerp(-3.7, 1.3, f), lerp(4.9, 2.4, f) + by * (1 - f)], b = [lerp(-4.8, .2, f), lerp(8.9, 6.4, f) + by]; const w = .28 * Math.sin(k * 2.1);
    hi(g, s([a, [lerp(a[0], b[0], .33) + .3, lerp(a[1], b[1], .33)], [lerp(a[0], b[0], .66) - .25 + w, lerp(a[1], b[1], .66)], [b[0] + .25, b[1]]]), lw * .62, .8, '146,98,70'); }
  for (let k = 0; k < 4; k++) hi(g, s([[-4.35 + k * .55, 3.35 + k * .02], [-3.9 + k * .6, 3.42 + k * .06], [-3.3 + k * .62, 3.75 + by * .3 + k * .02]]), lw * .5, .75, '146,98,70'); g.restore();
  // mouth
  if (em < .35) { const k = 1 - em / .35, m = sm(s([[-4.62, 4.02, 1], [-4.1, 4.08], [-3.4, 3.98], [-2.85, 3.62 - .12 * k, 1], [-3.2, 4.25 + .15 * k], [-3.9, 4.5 + .12 * k], [-4.4, 4.38]])); fill(g, m, C.dark); g.save(); g.clip(m); fill(g, sm(s([[-4.6, 3.95], [-3.0, 3.7], [-3.1, 4.08], [-4.3, 4.24]])), '#f4e6cb'); g.restore(); ink(g, m, lw * .6); }
  else { const k = (em - .35) / .65, m = sm(s([[-4.55, 4.02], [-4.0, 3.88], [-3.45, 4.1 + .1 * k], [-3.3, 4.45 + .25 * k], [-3.65, 4.62 + jaw], [-4.25, 4.6 + jaw]])); fill(g, m, C.dark); ink(g, m, lw * .6); hi(g, s([[-4.4, 4.72 + jaw], [-4.0, 4.82 + jaw], [-3.6, 4.72 + jaw]]), lw * .9, 1, '178,84,62'); }
  pig(g, ear, C.skin, C.skinD, lw * .8, u * .28); hi(g, s([[.75, .3], [1.2, .15], [1.3, .9], [.85, 1.35]]), lw * .55, .9, '120,66,38');
  // eye: the frontal almond of vase painting
  const op = lerp(.74, 1.12, e) * (1 - bl), ex = -2.75, ey = .55, up = op * .95, dn = op * lerp(.5, .72, e);
  const eye = sm(s([[ex - 1.18, ey + .18, 1], [ex - .5, ey - up * .82], [ex + .2, ey - up], [ex + .9, ey - up * .55], [ex + 1.5, ey + .12, 1], [ex + .6, ey + dn * .8], [ex - .3, ey + dn]]));
  if (op > .08) { fill(g, eye, '#f7ecd4'); g.save(); g.clip(eye); const ir = lerp(.6, .47, e), ix = ex - .22 + lx, iy = ey - .06 + ly * .8; dot(g, ix * u, iy * u, ir * u, '#3a2214'); dot(g, ix * u, iy * u, ir * u * .55, '#0e0705'); dot(g, (ix - .16) * u, (iy - .18) * u, .13 * u, '#fffaf0'); hi(g, s([[ex - 1.1, ey - up * .35], [ex + .1, ey - up * .86], [ex + 1.4, ey - up * .3]]), lw * 1.5, .22, '60,20,10'); g.restore(); }
  hi(g, s([[ex - 1.18, ey + .18], [ex - .5, ey - up * .82], [ex + .2, ey - up], [ex + .9, ey - up * .55], [ex + 1.5, ey + .12], [ex + 2.0, ey + .3]]), lw * 1.35, 1, '29,17,11'); hi(g, s([[ex - 1.18, ey + .18], [ex - .3, ey + dn], [ex + .6, ey + dn * .8], [ex + 1.5, ey + .12]]), lw * .7, 1, '29,17,11');
  hi(g, s([[ex - .8, ey - up * .82 - .3], [ex + .2, ey - up - .32], [ex + 1.2, ey - up * .55 - .24]]), lw * .5, .7, '120,66,38'); if (e < .6) hi(g, s([[ex + 1.75, ey + .5], [ex + 2.25, ey + .8]]), lw * .5, .8 * (1 - e), '120,66,38'), hi(g, s([[ex + 1.8, ey + .1], [ex + 2.4, ey + .15]]), lw * .5, .8 * (1 - e), '120,66,38');
  // brow
  const bf = lerp(-.62, -1.55, eb), bm = lerp(-1.25, -1.5, eb), bb = lerp(-.62, -.42, eb); g.fillStyle = C.beard; g.fill(tubePath(S(catmull([[ex - 1.35, bf], [ex - .5, lerp(bf, bm, .75) - .1], [ex + .5, bm], [ex + 1.7, bb]], 5), u), Array.from({ length: 16 }, (_, i) => u * lerp(.52, .2, i / 15))));
  if (eb > .3) { hi(g, s([[ex - .9, -1.98], [ex - .1, -2.08], [ex + .8, -1.98]]), lw * .55, eb * .7, '120,66,38'); }
  // hair at the temple, then the Phrygian cap
  const hair = sm(s([[-.4, -2.2, 1], [-.5, -.6], [.0, .7], [.45, .5], [.9, -.4], [1.3, -1.6, 1]])); fill(g, hair, C.beard); ink(g, hair, lw * .8); hi(g, s([[-.1, -1.2], [-.1, -.2], [.15, .4]]), lw * .5, .8, '146,98,70');
  const cap = sm(s([[-3.95, -2.15, 1], [-4.15, -3.4], [-3.85, -4.7], [-3.9, -5.7], [-4.9, -6.3], [-5.9, -6.9], [-6.1, -7.9], [-5.1, -8.7], [-3.2, -8.7], [-.8, -7.7], [1.8, -5.9], [3.7, -3.2], [4.2, -.4], [4.3, 2.6], [4.7, 5.6], [4.2, 7.4], [3.1, 7.7], [2.4, 6.2], [2.35, 3.6], [2.1, 1.2], [1.6, -1.3, 1], [-1.2, -2.15]]));
  pig(g, cap, C.verm, C.vermD, lw, u * .55);
  g.save(); g.clip(cap); hi(g, s([[-3.6, -5.5], [-2.8, -4.9], [-1.6, -4.7]]), lw * .8, .9, '110,24,12'); hi(g, s([[-4.4, -6.2], [-3.4, -6.5], [-2.0, -6.0]]), lw * .8, .9, '110,24,12'); hi(g, s([[2.0, -4.6], [2.9, -2], [3.2, 1.5], [3.4, 5]]), lw * .8, .8, '110,24,12');
  hi(g, s([[-5.2, -8.2], [-3.4, -8.25], [-1.2, -7.3], [1.2, -5.7]]), lw * .9, .75, '244,150,116'); hi(g, s([[-3.6, -3.4], [-3.35, -4.5]]), lw * .8, .7, '244,150,116');
  for (const q of [[-1.6, -3.9], [.6, -3.9], [2.0, -2.2], [-.4, -5.5], [3.3, 3.4], [-4.8, -7.5], [3.1, .3]]) for (let k = 0; k < 3; k++) dot(g, (q[0] + Math.cos(k * 2.09 - 1.57) * .2) * u, (q[1] + Math.sin(k * 2.09 - 1.57) * .2) * u, .1 * u, C.cream); g.restore();
  const band = s([[-4.0, -2.5], [-2.6, -2.75], [-.8, -2.65], [1.0, -2.0], [1.95, -.7]]); ink(g, sm(band, false), u * .86); ink(g, sm(band, false), u * .66, C.cream);
  { const bp = L.catmull(band, 8), al = L.arclen(bp); for (let d = .3 * u; d < al[al.length - 1]; d += .62 * u) { const q = L.alongPath(bp, al, d); dot(g, q.x, q.y, .17 * u, C.lap); } }
  g.restore();
}

// ---------------------------------------------------------------- the hand. Origin wrist, fingers toward -x, thumb side to the viewer, palm down (+y). fy=-1 turns the palm up.
const FL = [[.44, .29, .23], [.49, .32, .24], [.45, .30, .23], [.35, .22, .20]], FW = [.215, .215, .205, .175], KN = [[-1.02, -.06], [-1.08, -.17], [-1.02, -.16], [-.90, -.08]];
const POSE = { // per finger: base lift and flexion at three joints (degrees, toward the palm); th = thumb angle(s)
  reach: { f: [[2, 6, 10], [10, 26, 20], [18, 36, 26], [26, 42, 30]], th: [40, -14] }, open: { f: [[-10, 8, 8], [-4, 12, 10], [2, 16, 14], [8, 22, 18]], th: [52, -10] },
  pinch: { f: [[30, 42, 24], [38, 46, 30], [46, 50, 34], [54, 52, 36]], th: [30, 6] }, hold: { f: [[-6, 26, 34], [-2, 30, 36], [4, 32, 38], [10, 36, 40]], th: [58, -34] },
  grant: { f: [[-4, 10, 10], [6, 16, 14], [15, 22, 18], [25, 28, 22]], th: [36, -10] }, curl: { f: [[30, 50, 40], [36, 56, 44], [42, 60, 46], [48, 62, 48]], th: [30, 14] } };
const mixPose = (a, b, k) => ({ f: a.f.map((q, i) => { const kk = clamp((k * 1.25 - i * .08), 0, 1); return q.map((v, j) => lerp(v, b.f[i][j], kk)); }), th: a.th.map((v, i) => lerp(v, b.th[i], clamp(k * 1.1))) });
function handParts(p, pose) { const P = typeof pose === 'string' ? POSE[pose] : pose, out = { f: [], tips: [] };
  for (let i = 0; i < 4; i++) { let a = Math.PI, x = KN[i][0] * p, y = KN[i][1] * p; const pts = [[x + .22 * p, y + .0 * p], [x, y]], w = FW[i] * p, ws = [w * 1.05, w * 1.12]; const js = [];
    for (let j = 0; j < 3; j++) { a -= P.f[i][j] * Math.PI / 180; const l = FL[i][j] * p, mx = x + Math.cos(a) * l / 2, my = y + Math.sin(a) * l / 2; x += Math.cos(a) * l; y += Math.sin(a) * l; pts.push([mx, my], [x, y]); const k = [.98, .88, .76][j]; ws.push(w * (k + .02), w * (k + (j < 2 ? .05 : -.04))); js.push([x, y, a]); }
    out.f.push({ path: tubePath(L.catmull(pts, 4), L.catmull(ws.map(v => [v, 0]), 4).map(v => v[0])), pts, js, w }); out.tips.push([x, y, a]); }
  let a = Math.PI - P.th[0] * Math.PI / 180, x = -.30 * p, y = .13 * p; const pts = [[.02 * p, .05 * p], [x, y]], ws = [.40 * p, .37 * p]; for (const [l, d, w] of [[.40, 0, .27], [.33, P.th[1], .235], [.0, 0, .2]]) { if (!l) break; a -= d * Math.PI / 180; pts.push([x + Math.cos(a) * l * p / 2, y + Math.sin(a) * l * p / 2]); x += Math.cos(a) * l * p; y += Math.sin(a) * l * p; pts.push([x, y]); ws.push(w * p * 1.08, w * p); }
  ws[ws.length - 1] = .185 * p; out.th = { path: tubePath(L.catmull(pts, 4), L.catmull(ws.map(v => [v, 0]), 4).map(v => v[0])), pts, a }; out.tips.push([x, y, a]);
  out.palm = sm(S([[.30, -.27], [-.2, -.34], [-.7, -.34], [-1.06, -.22], [-1.16, -.05], [-1.02, .12], [-.7, .30], [-.3, .34], [.1, .25], [.45, .16]], p)); return out; }
function hand(g, x, y, p, o = {}) { // o.pose, ang, fy, col, arm:[dx,dy] elbow offset (screen), sleeve colour, mid(): drawn between fingers and thumb
  const god = o.god, col = god ? C.god : C.skin, dk = god ? C.godD : C.skinD, h = handParts(p, o.pose || 'reach'), lw = Math.max(3.4, p * .02), fy = o.fy || 1;
  const loc = f => { g.save(); g.translate(x, y); g.rotate((o.ang || 0) * Math.PI / 180); g.scale(1, fy); f(); g.restore(); };
  const finger = i => { const f = h.f[i]; ink(g, f.path, lw * 2); fill(g, f.path, col); rim(g, f.path, dk, p * .05); };
  const detail = i => { const f = h.f[i]; for (let j = 0; j < 2; j++) { const q = f.js[j], n = q[2] + Math.PI / 2, r = f.w * .3; hi(g, [[q[0] + Math.cos(n) * r * .2, q[1] + Math.sin(n) * r * .2], [q[0] + Math.cos(n) * r * 1.1, q[1] + Math.sin(n) * r * 1.1]], lw * .5, .55, '110,60,36'); } };
  const nail = q => { g.save(); g.translate(q[0], q[1]); g.rotate(q[2]); g.fillStyle = god ? '#f8e6d8' : '#f3cfa6'; g.beginPath(); g.ellipse(-p * .005, p * .035, p * .06, p * .038, 0, 0, TAU); g.fill(); ink(g, P2(k => k.ellipse(-p * .005, p * .035, p * .06, p * .038, 0, 0, TAU)), lw * .45, dk); g.restore(); };
  // arm behind the palm
  const el = o.arm || [p * 2.4, -p * .4], ca = Math.cos(-(o.ang || 0) * Math.PI / 180), sa = Math.sin(-(o.ang || 0) * Math.PI / 180), ex = (el[0] * ca - el[1] * sa), ey = (el[0] * sa + el[1] * ca) * fy;
  const armP = tubePath(L.catmull([[-.12 * p, -.01 * p], [.25 * p + ex * .0, 0 + ey * .06], [ex * .5, ey * .5 + p * .05], [ex, ey]], 5), Array.from({ length: 16 }, (_, i) => p * (i < 4 ? lerp(.56, .53, i / 4) : lerp(.53, .86, (i - 4) / 11))), false, true);
  loc(() => { for (const i of [3, 2, 1]) { finger(i); detail(i); } });
  if (o.mid && o.midUnder) { }
  loc(() => { union(g, [armP, h.palm, h.f[0].path], col, dk, lw); g.save(); g.clip(P2(k => { k.addPath(armP); k.addPath(h.palm); k.addPath(h.f[0].path); }));
    // shaded underside, one flat band; light on the upper edge
    fill(g, sm(S([[-1.0, .1], [-.6, .22], [0, .2], [.6, .22], [2.8, .4], [2.8, 1], [-1, .6]], p)), god ? 'rgba(185,147,124,.6)' : 'rgba(176,117,75,.6)'); g.restore();
    hi(g, S([[-.95, -.2], [-.55, -.27], [-.1, -.25]], p), lw * .8, .85); hi(g, [h.f[0].pts[1], h.f[0].pts[2], h.f[0].pts[3], h.f[0].pts[4]].map(q => [q[0], q[1] - FW[0] * p * .28]), lw * .7, .8); detail(0); nail(h.tips[0]); });
  if (o.mid) o.mid(h);
  loc(() => { g.save(); g.clip(P2(k => { k.moveTo(-.12 * p, -9 * p); k.lineTo(-.12 * p, 9 * p); k.lineTo(-9 * p, 9 * p); k.lineTo(-9 * p, -9 * p); k.closePath(); })); ink(g, h.th.path, lw * 2); g.restore(); fill(g, h.th.path, col); g.save(); g.clip(P2(k => k.rect(-9 * p, -9 * p, 8.72 * p, 18 * p))); rim(g, h.th.path, dk, p * .045); g.restore(); g.save(); const inn = P2(k => { k.addPath(armP); k.addPath(h.palm); }); g.clip(inn); fill(g, sm(S([[-.52, .03], [-.3, -.11], [.0, -.16], [.3, -.08], [.36, .1], [.3, .4], [-.05, .4], [-.36, .22]], p)), col); rim(g, h.palm, 'rgba(0,0,0,0)', 1); g.restore(); hi(g, S([[-.25, .335], [-.14, .325], [-.02, .295], [.06, .28]], p), lw, 1, '29,17,11'); hi(g, S([[-.52, .0], [-.34, -.06], [-.1, -.04]], p), lw * .5, .55, '110,60,36'); const q = h.tips[4]; g.save(); g.translate(q[0], q[1]); g.rotate(q[2]); g.fillStyle = god ? '#f8e6d8' : '#f3cfa6'; g.beginPath(); g.ellipse(0, p * .025, p * .068, p * .045, 0, 0, TAU); g.fill(); ink(g, P2(k => k.ellipse(0, p * .025, p * .068, p * .045, 0, 0, TAU)), lw * .45, dk); g.restore();
    if (o.sleeve) { const a = Math.atan2(ey, ex), sl = sm([[ex * .52, ey * .52 - p * .42], [ex * .6, ey * .6], [ex * .54, ey * .54 + p * .5, 1], [ex * 1.4, ey * 1.4 + p * .95, 1], [ex * 1.4, ey * 1.4 - p * .8, 1]]); pig(g, sl, o.sleeve[0], o.sleeve[1], lw, p * .08); hi(g, [[ex * .7, ey * .7 - p * .2], [ex * 1.0, ey * 1.0 - p * .1], [ex * 1.4, ey * 1.4 - p * .2]], lw * .8, .6, o.sleeve[2]); hi(g, [[ex * .7, ey * .7 + p * .25], [ex * 1.0, ey * 1.0 + p * .35], [ex * 1.4, ey * 1.4 + p * .35]], lw * .8, .6, o.sleeve[2]);
      const he = [[ex * .525, ey * .525 - p * .40], [ex * .605, ey * .605], [ex * .55, ey * .55 + p * .49]]; ink(g, sm(he, false), p * .15); ink(g, sm(he, false), p * .11, C.cream); g.setLineDash([p * .06, p * .055]); g.lineCap = 'butt'; g.strokeStyle = C.vermD; g.lineWidth = p * .04; g.stroke(sm(he, false)); g.setLineDash([]); } });
  const T = q => { const a = (o.ang || 0) * Math.PI / 180, yy = q[1] * fy; return [x + q[0] * Math.cos(a) - yy * Math.sin(a), y + q[0] * Math.sin(a) + yy * Math.cos(a)]; }; return { tips: h.tips.map(T), T };
}
module.exports = { L, C, W, H, sm, S, ink, fill, rim, hi, dot, pig, union, ground, vignette, leafSpread, star, face, hand, handParts, POSE, mixPose, Path2D, DOMMatrix, createCanvas };
