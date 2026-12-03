// THE FILM: Makkhan the buffalo calf comes in muddy, the roti shouts "ruk ja!", and the song walks him
// through washing his hands. Every move is keyed to the sung lines in score.js (L[i] = start of line i),
// and the karaoke lyrics sit in a band at the bottom of the safe area.
(function () {
  const U = globalThis.U, G = globalThis.G, Ch = globalThis.Ch, S = globalThis.SCORE, Studio = globalThis.Studio;
  const { clamp, ease } = U;
  const { clock, lines, L } = S;
  const W = G.W, H = G.H;
  const SAFE = S.SAFE;
  const LAST_END = lines[15].end;
  const SPARROW = '#B98A5A';

  const lineAt = (t) => { let k = -1; for (let i = 0; i < L.length; i++) if (t >= L[i] - 0.05) k = i; return k; };
  const since = (t, i) => t - L[i];
  const dur = (i) => lines[i].end - L[i];
  const prog = (t, i) => clamp((t - L[i]) / dur(i));
  const beatPulse = (t) => { const b = clock.beatPos(t); return Math.pow(1 - (b - Math.floor(b)), 3); };
  const bob = (t, amp = 8) => Math.abs(Math.sin(Math.PI * clock.beatPos(t))) * amp;

  // ---------------- sets ----------------
  function kitchen(ctx, t) {
    G.bg(ctx, '#FCE6C4');
    ctx.fillStyle = '#F7D9A8';
    for (let i = 0; i < 12; i++) ctx.fillRect(i * 96, 0, 48, 1100);
    // window with the sun
    G.rrect(ctx, 620, 560, 320, 280, 18, { fill: '#BFE6F7', lw: 8, seed: 201 });
    G.ellipse(ctx, 850, 640, 42, 42, { fill: '#FFD45A', lw: 4, seed: 202 });
    G.line(ctx, [[780, 560], [780, 840]], { lw: 8, seed: 203 });
    G.line(ctx, [[620, 700], [940, 700]], { lw: 8, seed: 204 });
    // floor
    G.poly(ctx, [[0, 1100], [W, 1100], [W, H], [0, H]], { fill: '#E2B27E', lw: 0, seed: 205, step: 60 });
    G.line(ctx, [[0, 1100], [W, 1100]], { lw: 6, seed: 206 });
  }
  function table(ctx, t, roti) {
    G.rrect(ctx, 620, 1010, 380, 40, 10, { fill: '#C27A3E', lw: 5, seed: 210 });
    G.rrect(ctx, 650, 1050, 26, 160, 6, { fill: '#A8642F', lw: 4, seed: 211 });
    G.rrect(ctx, 944, 1050, 26, 160, 6, { fill: '#A8642F', lw: 4, seed: 212 });
    G.ellipse(ctx, 810, 1000, 170, 30, { fill: '#F2F2F2', lw: 4, seed: 213 });
    Ch.roti(ctx, Object.assign({ x: 810, y: 900, s: 0.85 }, roti));
  }
  function sinkBack(ctx, t, zoom) {
    G.bg(ctx, '#DFF1F7');
    // tiles
    ctx.strokeStyle = 'rgba(120,170,190,0.35)'; ctx.lineWidth = 3;
    for (let i = 0; i < 12; i++) { ctx.beginPath(); ctx.moveTo(i * 100, 0); ctx.lineTo(i * 100, 1200); ctx.stroke(); }
    for (let j = 0; j < 12; j++) { ctx.beginPath(); ctx.moveTo(0, j * 100); ctx.lineTo(W, j * 100); ctx.stroke(); }
    // a towel on a hook
    G.ellipse(ctx, 880, 330, 14, 14, { fill: '#B8C3CC', lw: 4, seed: 220 });
    G.rrect(ctx, 810, 340, 140, 230, 24, { fill: '#F7C35A', lw: 6, seed: 221 });
    G.rrect(ctx, 810, 520, 140, 22, 8, { fill: '#E56B6F', lw: 0, seed: 222 });
  }
  function tap(ctx, t, flow, turn, bx = 800, by = 760, len0 = 270) {
    G.rrect(ctx, bx - 20, by + 10, 40, 110, 10, { fill: '#B8C3CC', lw: 5, seed: 230 });
    G.limb(ctx, [[bx, by + 30], [bx - 60, by + 4], [bx - 110, by + 50]], { color: '#B8C3CC', lw: 30 });
    ctx.save(); ctx.translate(bx, by); ctx.rotate(turn * 1.2);
    G.rrect(ctx, -46, -14, 92, 24, 10, { fill: '#E56B6F', lw: 4, seed: 231 });
    ctx.restore();
    if (flow > 0) {
      ctx.save(); ctx.globalAlpha = 0.85;
      const len = len0 * flow, fx = bx - 121;
      G.rrect(ctx, fx, by + 60, 22, len, 10, { fill: '#7CC8F0', lw: 0, seed: 232 });
      for (let k = 0; k < 6; k++) { const yy = by + 60 + ((t * 600 + k * 40) % Math.max(1, len)); ctx.fillStyle = '#E6F6FF'; ctx.fillRect(fx + 4, yy, 6, 14); }
      ctx.restore();
    }
  }
  function sinkFront(ctx) {
    G.rrect(ctx, 0, 1100, W, 400, 0, { fill: '#F2F5F7', lw: 6, seed: 240 });
    G.ellipse(ctx, 560, 1106, 320, 44, { fill: '#C9E7F5', lw: 6, seed: 241 });
    G.rrect(ctx, 0, 1210, W, 18, 0, { fill: '#D3DCE2', lw: 0, seed: 242 });
  }
  function splash(ctx, t, t0, x, y, n = 10, size = 1) {
    const a = t - t0; if (a < 0 || a > 0.6) return;
    for (let k = 0; k < n; k++) {
      const ang = -Math.PI * (0.1 + 0.8 * (k / (n - 1))), v = (380 + 160 * G.rnd(k, t0 * 10)) * size;
      const px = x + Math.cos(ang) * v * a, py = y + Math.sin(ang) * v * a + 900 * a * a;
      ctx.save(); ctx.globalAlpha = clamp(1 - a / 0.6);
      G.ellipse(ctx, px, py, 10 * size, 14 * size, { fill: '#7CC8F0', lw: 2.5, seed: 250 + k });
      ctx.restore();
    }
  }
  function bubbles(ctx, t, t0, t1, n, seed, x0 = 200, x1 = 900, yBase = 1040) {
    if (t < t0) return;
    for (let k = 0; k < n; k++) {
      const born = t0 + (t1 - t0) * (k / n), a = t - born; if (a < 0) continue;
      const life = 2.6 + G.rnd(k, seed) * 1.5; if (a > life) continue;
      const bx = x0 + G.rnd(k, seed + 1) * (x1 - x0) + Math.sin(a * 3 + k) * 26, by = yBase - a * 260;
      const r = 18 + 26 * G.rnd(k, seed + 2), pop = a > life - 0.12;
      if (pop) { G.line(ctx, [[bx - r, by], [bx - r - 12, by]], { color: '#9FD3F0', lw: 4, seed: 260 + k }); continue; }
      ctx.save(); ctx.globalAlpha = 0.9;
      G.ellipse(ctx, bx, by, r, r, { fill: 'rgba(255,255,255,0.35)', stroke: '#8FCBEA', lw: 3.5, seed: 270 + k });
      ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.beginPath(); ctx.ellipse(bx - r * 0.35, by - r * 0.35, r * 0.22, r * 0.14, -0.6, 0, 7); ctx.fill();
      ctx.restore();
    }
  }
  function notes(ctx, t, t0, t1, x, y) {
    if (t < t0 || t > t1 + 1.5) return;
    for (let k = 0; k < 5; k++) {
      const a = t - (t0 + k * 0.45); if (a < 0 || a > 1.6) continue;
      ctx.save(); ctx.globalAlpha = clamp(1 - a / 1.6);
      const nx = x + Math.sin(a * 4 + k) * 30 + k * 18, ny = y - a * 180;
      G.ellipse(ctx, nx, ny, 16, 12, { fill: '#E56B6F', lw: 3, seed: 280 + k });
      G.line(ctx, [[nx + 14, ny], [nx + 14, ny - 56], [nx + 34, ny - 44]], { color: '#E56B6F', lw: 6, seed: 285 + k });
      ctx.restore();
    }
  }
  function bubbleSay(ctx, text, x, y, a, tail) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = clamp(a); ctx.translate(x, y); const s = 0.6 + 0.4 * ease.outBack(clamp(a), 2); ctx.scale(s, s);
    const w = G.measure(ctx, text, 70, 'Inter', 800) + 70;
    G.poly(ctx, [[-20, 40], [tail[0], tail[1]], [20, 40]], { fill: '#FFFFFF', lw: 5, seed: 290, step: 12 });
    G.rrect(ctx, -w / 2, -60, w, 110, 40, { fill: '#FFFFFF', lw: 5, seed: 291 });
    G.text(ctx, text, 0, 18, { size: 70, fam: 'Inter', weight: 800, color: '#D63C3C', align: 'center' });
    ctx.restore();
  }

  // ---------------- dirt critters (verse 2 gag) ----------------
  function critter(ctx, x, y, s, t, k) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    G.ellipse(ctx, 0, 0, 34, 28, { fill: '#7A4E2A', lw: 4, seed: 300 + k });
    G.line(ctx, [[-16, -16], [-4, -10]], { lw: 5, seed: 310 + k }); G.line(ctx, [[16, -16], [4, -10]], { lw: 5, seed: 311 + k });
    ctx.fillStyle = '#FFF'; [[-10, -2], [10, -2]].forEach(([a, b]) => { ctx.beginPath(); ctx.arc(a, b, 7, 0, 7); ctx.fill(); });
    ctx.fillStyle = '#2A2320'; [[-9, -1], [11, -1]].forEach(([a, b]) => { ctx.beginPath(); ctx.arc(a, b, 3.5, 0, 7); ctx.fill(); });
    G.line(ctx, [[-10, 14], [0, 9], [10, 14]], { lw: 4, seed: 312 + k });
    const lg = Math.sin(t * 30 + k) * 10;
    G.line(ctx, [[-12, 24], [-14 + lg, 42]], { lw: 5, seed: 313 + k }); G.line(ctx, [[12, 24], [14 - lg, 42]], { lw: 5, seed: 314 + k });
    ctx.restore();
  }

  // ---------------- the big hand close-up (verse 2) ----------------
  function bigHand(ctx, t, i10, i11) {
    ctx.save(); ctx.translate(540, 820);
    const fx = [-150, -55, 45, 140];
    const fang = [-0.32, -0.1, 0.1, 0.32];
    fang.forEach((a, k) => {
      ctx.save(); ctx.translate(fx[k] * 0.55, -40); ctx.rotate(a);
      G.rrect(ctx, -38, -270, 76, 280, 38, { fill: '#5B6170', lw: 7, seed: 321 + k });
      G.rrect(ctx, -24, -250, 48, 200, 24, { fill: '#8C93A3', lw: 0, seed: 326 + k });
      G.ellipse(ctx, 0, -262, 34, 22, { fill: '#2E3038', lw: 4, seed: 330 + k });
      ctx.restore();
    });
    // thumb
    ctx.save(); ctx.translate(-170, 70); ctx.rotate(-1.0); G.rrect(ctx, -34, -170, 68, 180, 34, { fill: '#5B6170', lw: 7, seed: 336 }); ctx.restore();
    G.ellipse(ctx, 0, 90, 200, 170, { fill: '#5B6170', lw: 7, seed: 320 });
    G.ellipse(ctx, 0, 100, 140, 115, { fill: '#8C93A3', lw: 0, seed: 335 });
    // finger tip and gap positions (for arrows, nails and critters)
    const tips = fang.map((a, k) => [fx[k] * 0.55 + Math.sin(a) * 262, -40 - Math.cos(a) * 262]);
    const gaps = [0, 1, 2].map((k) => [(tips[k][0] + tips[k + 1][0]) / 2, (tips[k][1] + tips[k + 1][1]) / 2 + 120]);
    // soap foam
    const foam = clamp(i10) * (1 - clamp(i11 * 1.4 - 0.4));
    for (let k = 0; k < 12; k++) { const r = 20 + 12 * G.rnd(k, 9); ctx.save(); ctx.globalAlpha = 0.9 * foam; G.ellipse(ctx, -180 + k * 33, 20 + 40 * Math.sin(k * 1.9), r, r, { fill: '#FFFFFF', stroke: '#BFE4F7', lw: 2.5, seed: 340 + k }); ctx.restore(); }
    // arrows: between the fingers, then under the nails
    const ap = clamp(i10 * 2), bp = clamp(i10 * 2 - 1);
    gaps.forEach(([x, y], k) => { if (ap > k / 3) { G.line(ctx, [[x, y - 230], [x, y - 40]], { color: '#E56B6F', lw: 10, seed: 350 + k }); G.poly(ctx, [[x - 22, y - 60], [x + 22, y - 60], [x, y - 18]], { fill: '#E56B6F', lw: 0, seed: 355 + k, step: 10 }); } });
    if (bp > 0) tips.forEach(([x, y], k) => { if (bp > k / 4) G.ellipse(ctx, x, y, 48, 34, { fill: null, stroke: '#FFD45A', lw: 9, seed: 360 + k }); });
    ctx.restore();
    // mud critters on the hand flee during line 11
    for (let k = 0; k < 4; k++) {
      const start = 0.1 + k * 0.12, a = clamp((i11 - start) / 0.5);
      if (i11 <= 0 && i10 < 0.2) { /* hidden before the close-up */ }
      const hx = 540 + [-150, -55, 45, 140][k] * 0.8, hy = 700 + (k % 2) * 160;
      const dir = k % 2 ? 1 : -1;
      const x = hx + dir * ease.inQuad(a) * 700, y = hy - Math.sin(a * Math.PI) * 120 + a * 120;
      if (i10 > 0.05 || i11 > 0) critter(ctx, x, y, 1.1 + 0.2 * (k % 2), t, k);
    }
  }

  // ---------------- karaoke band ----------------
  function karaoke(ctx, t) {
    const i = lineAt(t);
    if (i < 0 || t > LAST_END + 0.2) return;
    const l = lines[i];
    if (t > l.end - 0.05) return;
    const y0 = 1300, h = 190, x0 = SAFE.x - 10, w = SAFE.w + 20;
    const pop = ease.outBack(clamp((t - l.t + 0.05) / 0.22), 2.2);
    ctx.save(); ctx.translate(W / 2 - 40, y0 + h / 2); ctx.scale(0.92 + 0.08 * pop, 0.92 + 0.08 * pop); ctx.translate(-(W / 2 - 40), -(y0 + h / 2));
    G.rrect(ctx, x0, y0, w, h, 34, { fill: 'rgba(255,253,246,0.96)', lw: 6, seed: 400 + i });
    // Gurmukhi words, the sung ones in colour
    const size = 74, gap = 22;
    const ws = l.words.map((wd) => ({ ...wd, wpx: G.measure(ctx, wd.w, size, 'Inter', 700) }));
    let total = ws.reduce((s, wd) => s + wd.wpx, 0) + gap * (ws.length - 1);
    const sc = Math.min(1, (w - 60) / total);
    ctx.save(); ctx.translate(x0 + w / 2, y0 + 92); ctx.scale(sc, sc);
    let cx = -total / 2;
    ws.forEach((wd) => {
      const on = t >= wd.t;
      G.text(ctx, wd.w, cx, 0, { size, fam: 'Inter', weight: 700, color: on ? '#E0464E' : '#3B3340', boil: 0.3 });
      if (on && t - wd.t < 0.25) { ctx.save(); ctx.globalAlpha = 1 - (t - wd.t) / 0.25; G.ellipse(ctx, cx + wd.wpx / 2, 22, wd.wpx / 2, 6, { fill: '#FFD45A', lw: 0, seed: 410 }); ctx.restore(); }
      cx += wd.wpx + gap;
    });
    ctx.restore();
    G.text(ctx, l.roman, x0 + w / 2, y0 + 160, { size: 40, fam: 'Inter', weight: 700, color: '#7A6E80', align: 'center', boil: 0.2 });
    ctx.restore();
  }

  // ---------------- scenes ----------------
  function sceneTable(ctx, t, i) {
    kitchen(ctx, t);
    const intro = i < 0;
    // Makkhan bounces in during the intro, stands for lines 0-2, zooms off on line 3
    const inA = clamp(t / 1.3);
    let x = -220 + 520 * ease.outQuad(inA), hop = intro ? Math.abs(Math.sin(t * Math.PI * 2.2)) * 90 * (1 - inA * 0.6) : bob(t, 12);
    let o = { eyes: 'normal', mouth: 'smile', mudHands: 1, mudBody: 1, armL: [-80, 80], armR: [80, 80], look: 0.4 };
    let roti = { alive: 0, eyes: 'normal', mouth: 'smile', stop: 0, look: -0.6 };
    if (i === 0) { o.eyes = 'happy'; o.mouth = 'grin'; o.armR = [60, -170 + 20 * Math.sin(t * 12)]; }
    if (i === 1) { o.armL = [40, -120]; o.armR = [-40, -120]; o.mouth = 'grin'; o.look = 0; o.lookY = -0.6; }
    if (i >= 2) {
      const p = prog(t, 2), a = clamp(since(t, 2) / 0.3);
      roti = { alive: a, eyes: 'wide', mouth: i === 2 ? 'shout' : 'smile', stop: i === 2 ? ease.outBack(clamp(since(t, 2) / 0.35), 2) : 1, look: -0.8, puff: i === 2 ? 0.3 * Math.sin(t * 20) : 0 };
      roti.y = 900 - 80 * Math.sin(Math.PI * clamp(since(t, 2) / 0.5));
      if (i === 2) { o.eyes = 'wide'; o.mouth = 'o'; o.look = 0.8; o.armL = [-90, -10]; o.armR = [90, -10]; hop = 26 * Math.sin(Math.PI * clamp(since(t, 2) / 0.35)); o.sy = 1 + 0.08 * Math.sin(t * 40) * clamp(1 - p); }
    }
    if (i === 3) {
      const z = ease.inQuad(clamp((since(t, 3) - dur(3) * 0.45) / (dur(3) * 0.5)));
      x = 300 + z * 1200; o.walk = t * 20; o.facing = 1; o.rot = 0.2 * z; o.eyes = 'normal'; o.mouth = 'o';
      roti.stop = 0; roti.mouth = 'grin'; roti.eyes = 'happy';
      if (z > 0) for (let k = 0; k < 4; k++) G.line(ctx, [[x - 160 - k * 30, 760 + k * 60], [x - 320 - k * 40, 760 + k * 60]], { color: '#8A7A6A', lw: 6, seed: 420 + k });
    }
    table(ctx, t, Object.assign({ y: roti.y || 900 }, roti));
    // muddy footprints behind him
    for (let k = 0; k < 4; k++) { const fx = -120 + k * 110; if (fx < x - 80) G.ellipse(ctx, fx, 1180 + (k % 2) * 30, 30, 14, { fill: '#9A6A3A', lw: 0, seed: 430 + k }); }
    Ch.makkhan(ctx, Object.assign({ x, y: 1180, s: 1.15, hop }, o));
    if (i === 2) bubbleSay(ctx, 'ਰੁਕ ਜਾ!', 830, 620, since(t, 2) / 0.2, [10, 140]);
    // a mud splat on the hook
    if (intro && t > 0.4 && t < 1.6) { ctx.save(); ctx.globalAlpha = clamp((1.6 - t) / 0.5); G.ellipse(ctx, 420, 1190, 70 * ease.outBack(clamp((t - 0.4) / 0.2)), 18, { fill: '#7A4E2A', lw: 0, seed: 440 }); ctx.restore(); }
  }

  function sceneSink(ctx, t, i, chorus2) {
    sinkBack(ctx, t);
    ctx.save(); ctx.translate(520, 1120); ctx.scale(1.4, 1.4); ctx.translate(-520, -1120);
    const beat = Math.floor(clock.beatPos(t));
    const first = chorus2 ? 12 : 4;
    let o = { eyes: 'happy', mouth: 'grin', armL: [110, 55], armR: [30, 55], look: 0, mudHands: 0, soap: 0, sparkle: 0 };
    const k = i - first;
    if (!chorus2 && k === 0) o.mudHands = 1 - prog(t, 4) * 0.5;
    if (k === 1) { o.soap = clamp(since(t, first + 1) / 0.6); o.mudHands = chorus2 ? 0 : 0.4; o.armL = [110 + 30 * Math.sin(t * 14), 55]; o.armR = [30 - 30 * Math.sin(t * 14), 55]; }
    if (k === 2) { o.soap = 1; o.armL = [110 + 30 * Math.sin(t * 14), 55]; o.armR = [30 - 30 * Math.sin(t * 14), 55]; }
    if (k === 3) { o.sparkle = chorus2 ? 0 : clamp(since(t, first + 3) / 0.3); o.armL = [-10, -170]; o.armR = [10, -170]; o.eyes = 'happy'; o.mouth = 'grin'; }
    // chorus 2: the foam grows into a beard and a turban; the sparrow sneezes it away
    const sneeze = S.markers.sneeze.t;
    if (chorus2) {
      const grow = clamp((t - L[13]) / (L[15] - L[13]));
      const gone = t >= sneeze;
      o.beard = gone ? 0 : clamp(grow * 1.5);
      o.turban = gone ? 0 : clamp(grow * 1.6 - 0.5);
      if (k >= 1 && !gone) { o.eyes = grow > 0.7 ? 'closed' : 'happy'; o.mouth = 'grin'; }
      if (gone) { o.eyes = 'wide'; o.mouth = 'o'; o.sparkle = clamp((t - sneeze - 0.5) / 0.3); o.armL = [-10, -170]; o.armR = [10, -170]; if (t - sneeze > 0.7) { o.eyes = 'happy'; o.mouth = 'grin'; } }
    }
    Ch.makkhan(ctx, Object.assign({ x: 440, y: 1235, s: 1.15, hop: bob(t, 8) }, o));
    tap(ctx, t, 1, 1, 690, 760, 300);
    sinkFront(ctx);
    // splashes on every beat of "chhap-chhap"
    if (k === 0) { let bt0 = -9; for (const b of S.beats) { if (b <= t) bt0 = b; else break; } splash(ctx, t, bt0, 560, 1090, 12, 1); }
    if (k === 1 || k === 2) bubbles(ctx, t, L[first + 1], L[first + 3], k === 2 ? 26 : 10, 500 + first);
    if (k >= 2) bubbles(ctx, t, L[first + 2], L[first + 3] + 1, 18, 520 + first, 150, 950, 1000);
    // Cheen-Cheen
    if (!chorus2) {
      const a = clamp((t - L[first + 2]) / 0.6);
      if (a > 0) Ch.bird(ctx, { x: 1200 - 560 * ease.outQuad(a), y: 700 - 40 * Math.sin(a * 6), s: 1.5, color: SPARROW, facing: -1, flap: a < 1 ? 1 : 0.2, sing: k === 3 ? 1 : 0 });
    } else {
      const a = clamp((t - L[14]) / 0.7);
      const gone = t >= sneeze;
      if (a > 0) {
        const sx = gone ? 600 + (t - sneeze) * 160 : 1150 - 560 * ease.outQuad(a), sy = gone ? 640 - (t - sneeze) * 120 : 690 - 30 * Math.sin(a * 5);
        const tick = !gone && t > sneeze - 0.45;
        Ch.bird(ctx, { x: sx, y: sy + (tick ? 10 * Math.sin(t * 50) : 0), s: 1.5, color: SPARROW, facing: -1, flap: a < 1 || gone ? 1 : 0.15, sing: tick ? 1 : 0 });
        if (tick) bubbleSay(ctx, 'ਆ... ਆ...', 700, 560, (t - (sneeze - 0.45)) / 0.15, [-40, 120]);
        if (gone && t - sneeze < 0.9) bubbleSay(ctx, 'ਆਛੀਂ!', 700, 560, 1, [-40, 120]);
      }
      // the foam flies apart on the sneeze
      const a2 = t - sneeze;
      if (a2 >= 0 && a2 < 1.1) for (let q = 0; q < 26; q++) {
        const ang = G.rnd(q, 7) * Math.PI * 2, v = 500 + 500 * G.rnd(q, 8);
        const px = 440 + Math.cos(ang) * v * a2, py = 1060 + Math.sin(ang) * v * a2 - 300 + 700 * a2 * a2;
        ctx.save(); ctx.globalAlpha = clamp(1 - a2 / 1.1); const r = 16 + 18 * G.rnd(q, 9);
        G.ellipse(ctx, px, py, r, r, { fill: '#FFFFFF', stroke: '#BFE4F7', lw: 2.5, seed: 560 + q }); ctx.restore();
      }
    }    ctx.restore();
  }

  function sceneClose(ctx, t, i) {
    sinkBack(ctx, t);
    if (i === 8 || i === 9) {
      // the tap, big: the handle turns and the water comes
      ctx.save(); ctx.translate(540, 880); ctx.scale(1.7, 1.7); ctx.translate(-700, -860);
      const turn = ease.outBack(clamp(since(t, 8) / 0.5), 1.5), flow = clamp((since(t, 8) - 0.35) / 0.5);
      tap(ctx, t, i === 8 ? flow : 1, turn);
      ctx.restore();
      if (i === 8 && flow > 0) splash(ctx, t, L[8] + 0.85, 640, 1180, 12, 1.3);
      if (i === 9) {
        // soap bar rubbing and Makkhan singing in the mirror corner
        const r = Math.sin(t * 16) * 60;
        G.rrect(ctx, 470 + r, 1060, 160, 90, 30, { fill: '#F7A8C4', lw: 6, seed: 600 });
        bubbles(ctx, t, L[9], lines[9].end, 16, 610, 300, 800, 1100);
        Ch.makkhan(ctx, { x: 180, y: 1260, s: 0.75, eyes: 'happy', mouth: 'open', armL: [-60, 60], armR: [60, 60], hop: bob(t, 10) });
        notes(ctx, t, L[9], lines[9].end, 240, 860);
      }
    } else {
      bigHand(ctx, t, i === 10 ? prog(t, 10) : 1, i === 11 ? prog(t, 11) : 0);
      if (i === 11) { G.text(ctx, 'ਰਗੜ! ਰਗੜ!', 540, 330, { size: 72, fam: 'Inter', weight: 800, color: '#E56B6F', align: 'center', stroke: '#FFFFFF', strokeW: 12 }); }
    }
  }

  function sceneOutro(ctx, t) {
    kitchen(ctx, t);
    const a = t - LAST_END;
    table(ctx, t, { alive: 1, eyes: 'happy', mouth: 'grin', stop: 1, y: 900 - 30 * Math.abs(Math.sin(a * 6)) });
    Ch.makkhan(ctx, { x: 330, y: 1180, s: 1.15, eyes: 'happy', mouth: 'grin', sparkle: 1, armR: [60, -170 + 20 * Math.sin(t * 12)], armL: [-80, 80], hop: Math.abs(Math.sin(a * 6)) * 30 });
    Ch.bird(ctx, { x: 560, y: 560 + 20 * Math.sin(t * 4), s: 1.4, color: SPARROW, facing: 1, flap: 1, sing: 0.5 });
    const e = clamp((t - S.SONG) / 0.5);
    if (e > 0) {
      ctx.save(); ctx.globalAlpha = e;
      G.rrect(ctx, SAFE.x + 40, 1290, SAFE.w - 80, 160, 40, { fill: '#E0464E', lw: 6, seed: 700 });
      G.text(ctx, 'Subscribe for more', W / 2 - 40, 1392, { size: 72, fam: 'Inter', weight: 800, color: '#FFFFFF', align: 'center' });
      ctx.restore();
    }
  }

  function title(ctx, t) {
    const a = globalThis.FORCE_TITLE ? 1 : clamp((t - 0.5) / 0.35) * (1 - clamp((t - (L[0] - 0.6)) / 0.4));
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a;
    const s = globalThis.FORCE_TITLE ? 1 : ease.outBack(clamp((t - 0.5) / 0.4), 2.5);
    ctx.translate(W / 2 - 40, 400); ctx.scale(s, s);
    G.rrect(ctx, -400, -120, 800, 230, 50, { fill: '#FFFFFF', lw: 7, seed: 720 });
    G.text(ctx, 'ਛਪ-ਛਪ ਹੱਥ ਧੋ', 0, 6, { size: 112, fam: 'Inter', weight: 700, color: '#2C8FD0', align: 'center' });
    G.text(ctx, 'Chhap-chhap hatth dho', 0, 80, { size: 46, fam: 'Inter', weight: 700, color: '#E0464E', align: 'center' });
    ctx.restore();
  }

  Studio.film({
    post: { vignette: 0.2, grain: 0.03, paper: 0.2 },
    fadeOut: 0.6,
    draw(ctx, t) {
      const i = lineAt(t);
      if (t >= LAST_END) sceneOutro(ctx, t);
      else if (i <= 3) sceneTable(ctx, t, i);
      else if (i <= 7) sceneSink(ctx, t, i, false);
      else if (i <= 11) sceneClose(ctx, t, i);
      else sceneSink(ctx, t, i, true);
      // a quick white flash on each scene cut
      for (const c of [L[4], L[8], L[12], LAST_END]) { const d = t - c; if (d >= 0 && d < 0.18) { ctx.fillStyle = `rgba(255,255,255,${0.7 * (1 - d / 0.18)})`; ctx.fillRect(0, 0, W, H); } }
      title(ctx, t);
      if (!globalThis.FORCE_TITLE) karaoke(ctx, t);
    },
  });
})();
