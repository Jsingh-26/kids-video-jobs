const K = require('./kit.js'), T = require('./things.js'); const { GlobalFonts } = require('@napi-rs/canvas'); GlobalFonts.registerFromPath(__dirname + '/../fonts/EBGaramond.ttf', 'EBG');
const { L, C, W, H, sm, ink, fill, hi, dot } = K, { clamp, lerp, seg, eo, eio, ss, TAU } = L;
const VO = { l1: .30, l2: 3.72, l3: 7.35, l4: 11.0, l5a: 14.15, l5b: 16.15 }, CUT = [3.5, 7.1, 10.85, 13.95, 18.2], DUR = 20, FPS = 24;
const arr = (t, a, d = .42) => { const x = (t - a) / d; return x <= 0 ? 0 : 1 - Math.exp(-5.2 * x) * Math.cos(3.6 * x); }; // arrives fast, a little past, settles softly
const B = require('./scene.js').backdrop, bump = (t, a, b) => t > a && t < b ? Math.sin(Math.PI * (t - a) / (b - a)) : 0;
// a hand swung from a fixed elbow, so an arm turns at its joint instead of sliding
const swing = (ex, ey, r, deg) => { const a = deg * Math.PI / 180, x = ex + r * Math.cos(a), y = ey + r * Math.sin(a); return { x, y, arm: [ex - x, ey - y] }; };
const TY = [C.tyr, C.tyrD, '214,150,196'], GR = [C.verd, C.verdD, '150,214,190'];
const cam = (g, x, y, z, r = 0) => { g.translate(W / 2, H / 2); g.scale(z, z); g.rotate(r); g.translate(-x, -y); };
const blink = (t, ...ts) => { for (const b of ts) { const x = (t - b) / .17; if (x > 0 && x < 1) return Math.sin(Math.PI * x); } return 0; };
const wob = (t, s, a) => a * (Math.sin(t * 1.9 + s) * .6 + Math.sin(t * 3.1 + s * 2) * .4);
const stamp = (g, txt, x, y, px, k) => { if (k <= 0) return; const s = lerp(1.14, 1, arr(k, 0, .3)); g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = clamp(k / .08); g.font = `800 ${px}px EBG`; g.textAlign = 'left'; g.lineJoin = 'round'; g.fillStyle = '#070c28'; g.fillText(txt, 9, 11); g.strokeStyle = '#070c28'; g.lineWidth = 16; g.strokeText(txt, 0, 0); g.fillStyle = C.cream; g.fillText(txt, 0, 0); g.restore(); };

function s1(g, t) { const z = lerp(1.0, 1.13, ss(t / 3.5)); cam(g, 960 - 60 * ss(t / 3), 560, z);
  const e = arr(t, .55, .62), out = Math.pow(clamp((t - 2.95) / .6), 2.2), lift = arr(t, 2.05, .7), touch = 1.18, press = t > touch ? 10 * Math.exp(-(t - touch) * 7) : 0;
  const e2 = arr(t, .6, .66), sw = swing(1765 + 560 * (1 - e) + 1000 * out + wob(t, 1, 5), 260 - 120 * out + wob(t, 2, 4), 674, 161.8 + 46 * (1 - e2) + 7 * lift + 4 * bump(t, .84, 1.18) - .8 * press + 34 * out), hx = sw.x, hy = sw.y;
  g.save(); g.translate(700, 700); g.scale(1.25, 1.25); g.fillStyle = 'rgba(6,10,36,.5)'; g.beginPath(); g.ellipse(6, 104, 170 * clamp(t * 3 - .6), 20, 0, 0, TAU); g.fill();
  T.pebble(g, { k: seg(t, .08, .72), org: [[58, -92, touch]], t, band: seg(t, 2.0, 3.3) * 1.7 - .2 }); g.restore();
  K.hand(g, hx, hy, 235, { pose: K.mixPose(K.mixPose(K.POSE.curl, K.POSE.reach, seg(t, .62, 1.12)), K.POSE.open, clamp((t - 1.5) / .6)), ang: -26 + 16 * lift + 34 * (1 - arr(t, .72, .7)) + 8 * bump(t, .84, 1.2) + 40 * out, arm: sw.arm, sleeve: TY }); }

function s2(g, t) { const a = t - 3.5, sl = 1 - arr(a, -.12, .5); cam(g, 960 + 460 * sl, 540, lerp(1.0, 1.07, ss(a / 3.6)));
  T.ivy(g, ss(seg(t, 4.2, 6.6)), t);
  const nod = arr(t, 5.95, .5) - arr(t, 6.4, .6);
  K.face(g, 1420 + wob(t, 0, 4), 500 + wob(t, 3, 4), 43, { e: .12 * (1 - seg(t, 5.4, 6)), blink: blink(t, 4.55, 6.75), lx: -.05, tilt: -2 + 5 * nod + wob(t, 5, .8) });
  const gi = arr(t, 3.72, .6), go = Math.pow(seg(t, 6.55, 7.25), 2), gx = lerp(-260, 420, gi) - 700 * go, gy = lerp(-160, 330, gi) - 420 * go + wob(t, 7, 6);
  const ri = arr(t, 3.85, .75), mh = swing(1670, 1040 + 460 * (1 - ri) + wob(t, 8, 4), 572, lerp(128, 199.4, ri)), cu = seg(t, 6.45, 6.95); 
  K.hand(g, mh.x, mh.y - 26 * cu, 205, { pose: K.mixPose(K.mixPose(K.POSE.curl, { f: [[-14, 10, 14], [-10, 14, 16], [-4, 18, 20], [4, 22, 24]], th: [60, -22] }, seg(t, 4.0, 4.75)), K.POSE.hold, cu), ang: 6 - 62 * (1 - ri), fy: -1, arm: [mh.arm[0], mh.arm[1] + 26 * cu], sleeve: TY });
  const p = seg(t, 5.35, 6.35); if (p > 0 && p < 1) for (const d of [0, .22]) { const q = clamp((p - d) / .78); if (q > 0 && q < 1) { g.strokeStyle = `rgba(239,226,196,${.85 * (1 - q)})`; g.lineWidth = 7 * (1 - q) + 1; g.beginPath(); g.ellipse(900, 775, 40 + 360 * eo(q), (40 + 360 * eo(q)) * .42, 0, 0, TAU); g.stroke(); } }
  const gr = bump(t, 5.0, 5.9); g.save(); g.translate(gx + 26 * gr, gy + 44 * gr); g.scale(-1, 1); K.hand(g, 0, 0, 235, { pose: K.mixPose(K.mixPose(K.POSE.curl, K.POSE.grant, seg(t, 3.75, 4.5)), K.POSE.reach, gr), ang: 4 - 34 * (1 - gi) - 30 + 6 * Math.sin(t * 1.7) - 12 * gr, arm: [560, -250], god: true, sleeve: GR }); g.restore(); }

function s3(g, t) { const a = t - 7.1, snap = 7.92, sn = t > snap ? arr(t, snap, .34) : 0, turn = ss(seg(t, 9.9, 10.9)), fx = seg(t, 9.7, 10.35);
  cam(g, 940 + 40 * sn + 60 * ss(seg(t, 9.6, 10.5)), 545 - 14 * sn, lerp(1.06, 1.0, ss(a / 3)));
  // the parent bough stays behind
  const bt = L.catmull([[-60, 150], [140, 215], [300, 300], [440, 392]], 10), bough = L.tubePath(bt.map(q => [q[0], q[1] + (t > snap ? 26 * Math.exp(-(t - snap) * 4) * Math.sin((t - snap) * 22) * q[0] / 440 : 0)]), bt.map((_, i) => lerp(54, 30, i / (bt.length - 1)))); fill(g, bough, '#7b5433'); K.rim(g, bough, '#4a2c15', 14); ink(g, bough, 6); hi(g, [[-20, 146], [140, 200], [300, 286]], 4, .5);
  if (t > snap) dot(g, 440, 392 + 26 * Math.exp(-(t - snap) * 4) * Math.sin((t - snap) * 22), 12, '#e6c79a');
  const hi0 = arr(t, 7.12, .5), an = bump(t, 7.7, 7.92), px = lerp(980, 1010, sn) - 26 * an - 60 * turn + wob(t, 2, 4), py = lerp(560, 600, sn) + 150 * turn + wob(t, 4, 4), rot = -0.04 * (1 - sn) + .12 * sn - .12 * turn;
  // chips
  if (t > snap && t < snap + 1.3) for (let i = 0; i < 5; i++) { const q = t - snap, x = 450 + (i - 1) * 60 * q + i * 8, y = 400 - (150 + i * 40) * q + 620 * q * q; g.save(); g.translate(x, y); g.rotate(q * (4 + i)); g.fillStyle = i % 2 ? '#e6c79a' : C.verd; g.fillRect(-9, -5, 18, 10); g.restore(); }
  if (fx > 0) K.face(g, lerp(2350, 1610, arr(t, 9.7, .62)), 425 + wob(t, 1, 4), 42, { e: 0, blink: blink(t, 10.45), tilt: 5 + wob(t, 6, 1), lx: -.1 });
  g.save(); g.translate(px - 6, py - 6); g.rotate(rot); T.twig(g, { t, t0: 8.42, k: clamp((t - 6.95) / .55), wind: t > snap ? Math.exp(-(t - snap) * 3) * Math.sin((t - snap) * 18) * 1.6 : 0, band: seg(t, 9.7, 10.9) * 1.8 - .3 }); g.restore();
  K.hand(g, px + 190 + 700 * (1 - hi0) + 24 * (1 - seg(t, 7.4, 7.68)), py - 90 + 160 * (1 - hi0) - 30 * (1 - seg(t, 7.4, 7.68)), 235, { pose: K.mixPose(K.POSE.reach, K.POSE.pinch, seg(t, 7.36, 7.7)), ang: -4 + rot * 40 - 10 * an + 18 * (1 - hi0), arm: [600 - 90 * turn, 170 + 360 * turn], sleeve: TY }); }

function s4(g, t) { const a = t - 10.85; cam(g, 960 + 200 * (1 - arr(a, -.1, .5)), 540 - 10 * ss(a / 3), lerp(1.0, 1.05, ss(a / 3.1)));
  const eyesDown = seg(t, 13.0, 13.12), lean = eio(seg(t, 13.1, 14.1)); K.face(g, 1435 - 40 * lean + wob(t, 0, 5), 450 + 10 * lean + wob(t, 2, 5) - 14 * Math.abs(Math.sin((t - 11.75) * 7)) * (t > 11.75 && t < 12.65 ? 1 : 0), 43, { e: 0, blink: blink(t, 11.5, 12.96), ly: .22 * Math.max(eyesDown, .8 * bump(t, 11.0, 11.7), .8 * bump(t, 11.9, 12.7)), lx: -.12 * eyesDown - .1 * bump(t, 11.0, 12.7), tilt: 7 - 9 * bump(t, 10.95, 11.7) - 6 * seg(t, 12.6, 13.2) - 5 * lean + wob(t, 3, 1) });
  const ts = arr(t, 11.35, .55), ox = -1250 * (1 - ts); g.save(); g.translate(ox, 0); T.table(g, 60, 1130, 850); g.restore();
  const put = (x, y, t0, f, s = 1) => { g.save(); g.translate(x, y); const d = arr(t, t0, .6); g.translate(0, -70 * (1 - d)); g.scale(s, s); f(clamp((t - t0) / .6)); g.restore(); };
  put(590, 806, 11.9, k => T.grapes(g, { k }), 1.25); put(910, 758, 12.35, k => T.loaf(g, { k }), .92);
  // the gold twig, laid down as he calls for the feast
  const tw = arr(t, 10.8, .85); g.save(); g.translate(lerp(860, 462, tw), lerp(640, 838, clamp(tw)) - 90 * Math.sin(Math.PI * clamp(tw))); { const k = lerp(1, .62, clamp(tw)); g.scale(k, k); } g.rotate(lerp(.5, .06, tw)); T.twig(g, { t, t0: 0, band: ((t - 11.2) % 2.6) / 2.6 * 2.2 - .4 }); g.restore();
  // the same near hand that lifts the loaf in the next shot: palm up, thumb in front, coming in from his own sleeve
  const h = eio(seg(t, 12.8, 13.95)), s = swing(1960 - 0 * h, 1010 + 330 * (1 - h), 540, lerp(150, 202, h)); if (h > 0) K.hand(g, s.x, s.y, 225, { pose: K.mixPose(K.POSE.curl, K.POSE.hold, seg(t, 13.05, 13.6)), ang: lerp(-34, 6, h), fy: -1, arm: s.arm, sleeve: TY }); }

function s5(g, t) { const up = arr(t, 13.97, .75), near = ss(seg(t, 14.8, 16.0)), tg = 16.12, dread = ss(seg(t, 16.75, 17.4)), rec = arr(t, 17.45, .6);
  cam(g, 960 + 30 * near, 540, lerp(1.0, 1.1, ss(seg(t, 14, 18.3))));
  g.save(); g.translate(500, 1010); g.scale(.6, .6); g.rotate(.2); T.twig(g, { t, t0: 0, band: ((t - 14.2) % 3) / 3 * 2.2 - .4 }); g.restore();
  g.save(); T.table(g, -60, 900, 985); g.restore();
  K.face(g, 1560 + 26 * rec - 24 * near + wob(t, 1, 4), 430 - 6 * rec + wob(t, 2, 4), 56, { e: dread, eb: ss(seg(t, 16.8, 17.35)), em: ss(seg(t, 16.95, 17.6)), blink: blink(t, 14.6, 16.55), ly: .14 * (1 - dread), lx: -.1, tilt: 3 - 7 * rec + wob(t, 4, .8) });
  const x = lerp(640, 760, near) + 40 * near - 46 * rec + wob(t, 5, 4) + (t > tg ? 1.6 * Math.sin(t * 60) * (1 - seg(t, 17.3, 17.8)) : 0), y = lerp(860, 640, up) - 30 * near + 14 * rec + wob(t, 6, 4);
  held(g, t, x, y, 1.12, 250, tg, seg(t, 17.1, 18.6) * 1.5 - .2, undefined, [1590 - 20 * rec + 10 * near, 1036]);
  for (let i = 0; i < 3; i++) { const t0 = 14.5 + i * .5, q = t - t0; if (q > 0 && q < 1.1) { dot(g, x - 100 + i * 70, y + 110 + 700 * q * q, 6 - i, C.bread); } } }
// the hand cradles the loaf: fingers and palm below, loaf, then the thumb over it
function held(g, t, x, y, s, p, tg, band, dur, elbow) { const H0 = K.handParts(p, 'hold'); K.hand(g, x + 1.02 * p, y + .52 * p, p, { pose: 'hold', ang: 2, fy: -1, arm: elbow ? [elbow[0] - x - 1.02 * p, elbow[1] - y - .52 * p] : [560, 260], sleeve: TY, mid: h => { g.save(); g.translate(x, y); g.scale(s, s); T.loaf(g, { t, dur, org: tg == null ? null : [[120, 40, tg], [-150, 60, tg + .16], [10, 84, tg + .08]], band }); g.restore(); } }); }

function s6(g, t) { const a = t - 18.2, look = ss(seg(t, 18.55, 18.75)) - ss(seg(t, 19.15, 19.35)), sh = seg(t, 18.9, 19.9), shake = Math.sin(sh * TAU * 1.5) * Math.sin(Math.PI * sh), low = eio(seg(t, 18.7, 19.8));
  cam(g, 1000 + 40 * ss(a / 1.8), 545 + 8 * a, lerp(1.1, 1.0, arr(a, 0, .5)) + .07 * ss(a / 1.8));
  K.face(g, 1475 + 26 * shake + wob(t, 1, 3), 468 + 8 * look + wob(t, 2, 3), 49, { e: 1, em: 1 - .45 * low, blink: blink(t, 18.42, 19.62), tilt: -4 + 4 * look + 3.5 * shake + wob(t, 3, .8), lx: -.04 - .1 * look, ly: .26 * look });
  held(g, t, 880 + 2.2 * Math.sin(t * 50) * (1 - low), 760 + 44 * low + wob(t, 5, 4), 1.02, 225, 10, seg(t, 18.4, 19.9) * 1.7 - .3, undefined, [1625, 1130]);
}

function render(g, t) { g.resetTransform(); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; const i = CUT.filter(c => t >= c).length; K.ground(g, i * 90 + t * 8, 0); B(g, ['hills', 'vine', 'grove', 'hall', 'hall', 'hall'][i], t, [-60 * ss(t / 3) - 14 * t, -330 * (1 - arr(t, 3.38, .5)) - 16 * (t - 3.5), -70 * ss(seg(t, 9.6, 10.5)) - 22 * (t - 7.1), -180 * (1 - arr(t, 10.75, .5)) - 16 * (t - 10.85), -120 - 18 * (t - 14), -190 - 12 * (t - 18.2)][i], [1 + .03 * t / 3.5, 1.02, 1.04, 1.02, 1.02 + .07 * ss(seg(t, 14, 18.3)), 1.05][i]); g.save(); [s1, s2, s3, s4, s5, s6][i](g, t); g.restore(); K.vignette(g); if (i == 5 && process.env.WORDS) { /* words only for the thumbnail still */ stamp(g, 'CAN’T', 104, 372, 296, t - 18.5); stamp(g, 'EAT', 104, 624, 296, t - 18.72); } T.border(g, i ? 1 : ss(seg(t, 0, 2.3)), ((t + 1) % 5) / 5); }
module.exports = { render, DUR, FPS, VO, CUT };
