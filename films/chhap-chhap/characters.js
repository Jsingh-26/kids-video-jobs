// The cast of "Chhap-chhap hatth dho", drawn from G.* primitives.
//   Ch.makkhan  a round buffalo calf who stands on two legs, with mitten hands (mud, soap, beard, turban)
//   Ch.roti     a roti with a face and one tiny hand
//   Cheen-Cheen is Ch.bird in sparrow colours (see film.js)
(function () {
  const G = globalThis.G, Ch = globalThis.Ch, U = globalThis.U;
  const INK = '#2A2320';
  const BODY = '#5B6170', BELLY = '#8C93A3', MUZZLE = '#E8CDB5', NOSE = '#E79A9A', HOOF = '#2E3038';
  const MUD = '#7A4E2A';

  function eye(ctx, x, y, r, kind, look, lookY, blink) {
    if (kind === 'happy') { G.line(ctx, [[x - r * 0.8, y + 2], [x, y - r * 0.7], [x + r * 0.8, y + 2]], { color: INK, lw: 6, seed: 3 }); return; }
    if (kind === 'closed' || blink) { G.line(ctx, [[x - r * 0.8, y], [x + r * 0.8, y]], { color: INK, lw: 6, seed: 4 }); return; }
    const R = kind === 'wide' ? r * 1.45 : r;
    G.ellipse(ctx, x, y, R, R * 1.08, { fill: '#FFFFFF', lw: 4, seed: 5 });
    const pr = kind === 'wide' ? R * 0.32 : R * 0.5;
    ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x + look * R * 0.35, y + lookY * R * 0.35, pr, 0, 7); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(x + look * R * 0.35 + pr * 0.35, y + lookY * R * 0.35 - pr * 0.35, pr * 0.32, 0, 7); ctx.fill();
  }

  // a mitten hand at (hx, hy): mud 0..1, soap 0..1, sparkle 0..1
  function hand(ctx, hx, hy, o) {
    G.ellipse(ctx, hx, hy, 30, 28, { fill: BODY, lw: 4, seed: 61 + hx });
    G.ellipse(ctx, hx, hy + 14, 24, 12, { fill: HOOF, lw: 3, seed: 62 });
    if (o.mud > 0) {
      ctx.save(); ctx.globalAlpha = o.mud;
      for (let k = 0; k < 4; k++) G.ellipse(ctx, hx - 14 + k * 9, hy - 4 + (k % 2) * 10, 11, 9, { fill: MUD, lw: 0, seed: 63 + k });
      ctx.restore();
    }
    if (o.soap > 0) {
      ctx.save(); ctx.globalAlpha = Math.min(1, o.soap);
      for (let k = 0; k < 6; k++) {
        const a = k * 1.05 + G.t * 0.8, r = 12 + 6 * Math.sin(k * 2.1);
        G.ellipse(ctx, hx + Math.cos(a) * 26, hy + Math.sin(a) * 20, r, r, { fill: 'rgba(255,255,255,0.92)', stroke: '#9FD3F0', lw: 2.5, seed: 64 + k });
      }
      ctx.restore();
    }
    if (o.sparkle > 0) {
      ctx.save(); ctx.globalAlpha = o.sparkle;
      G.star(ctx, hx + 30, hy - 30, 14 * o.sparkle, { fill: '#FFE27A' });
      G.star(ctx, hx - 26, hy - 18, 9 * o.sparkle, { fill: '#FFFFFF' });
      ctx.restore();
    }
  }

  // feet origin at (x, y). armL/armR: [dx, dy] hand position relative to the shoulder.
  Ch.makkhan = (ctx, o) => {
    const { x, y, s = 1, sx = 1, sy = 1, rot = 0, facing = 1, eyes = 'normal', look = 0, lookY = 0, blink = 0,
      mouth = 'smile', mudHands = 0, mudBody = 0, soap = 0, sparkle = 0, beard = 0, turban = 0, walk = 0, hop = 0,
      armL = [-70, 90], armR = [70, 90], blush = 0, tail = 0 } = o;
    ctx.save();
    ctx.translate(x, y);
    ctx.fillStyle = 'rgba(40,30,20,0.18)'; ctx.beginPath(); ctx.ellipse(0, 4, 110 * s, 16 * s, 0, 0, 7); ctx.fill();
    ctx.translate(0, -hop);
    ctx.rotate(rot);
    ctx.scale(s * facing * sx, s * sy);
    // legs
    const lg = Math.sin(walk) * 22;
    G.limb(ctx, [[-40, -120], [-42 + lg, -60], [-44 + lg * 1.3, -14]], { color: BODY, lw: 40 });
    G.limb(ctx, [[40, -120], [42 - lg, -60], [44 - lg * 1.3, -14]], { color: BODY, lw: 40 });
    G.ellipse(ctx, -44 + lg * 1.3, -6, 30, 14, { fill: HOOF, lw: 3.5, seed: 11 });
    G.ellipse(ctx, 44 - lg * 1.3, -6, 30, 14, { fill: HOOF, lw: 3.5, seed: 12 });
    // tail
    const tw = Math.sin(G.t * 6 + tail) * 0.5;
    G.line(ctx, [[-78, -160], [-118, -150 + tw * 20], [-140, -120 + tw * 30]], { color: BODY, lw: 9, seed: 13 });
    G.ellipse(ctx, -142, -114 + tw * 30, 10, 14, { fill: HOOF, lw: 3, seed: 14 });
    // body
    G.ellipse(ctx, 0, -190, 100, 110, { fill: BODY, lw: 5, seed: 15 });
    G.ellipse(ctx, 0, -172, 62, 72, { fill: BELLY, lw: 0, seed: 16 });
    if (mudBody > 0) { ctx.save(); ctx.globalAlpha = mudBody; [[-50, -150, 22], [40, -210, 18], [10, -120, 15], [-20, -240, 12]].forEach(([a, b, r], k) => G.ellipse(ctx, a, b, r, r * 0.8, { fill: MUD, lw: 0, seed: 17 + k })); ctx.restore(); }
    // arms (shoulders at ±72, -230)
    const sh = [[-72, -235], [72, -235]];
    [[sh[0], armL], [sh[1], armR]].forEach(([S, d], k) => {
      const hx = S[0] + d[0], hy = S[1] + d[1];
      G.limb(ctx, [S, [S[0] + d[0] * 0.5 + (k ? 10 : -10), S[1] + d[1] * 0.5 + 10], [hx, hy]], { color: BODY, lw: 30 });
      hand(ctx, hx, hy, { mud: mudHands, soap, sparkle });
    });
    // head
    ctx.save(); ctx.translate(0, -330);
    // ears
    G.ellipse(ctx, -108, -20, 46, 20, { fill: BODY, lw: 4, seed: 21 });
    G.ellipse(ctx, 108, -20, 46, 20, { fill: BODY, lw: 4, seed: 22 });
    G.ellipse(ctx, -108, -20, 30, 10, { fill: NOSE, lw: 0, seed: 23 });
    G.ellipse(ctx, 108, -20, 30, 10, { fill: NOSE, lw: 0, seed: 24 });
    // horn nubs
    G.poly(ctx, [[-52, -88], [-74, -128], [-34, -100]], { fill: '#EFE2C6', lw: 3.5, seed: 25, step: 10 });
    G.poly(ctx, [[52, -88], [74, -128], [34, -100]], { fill: '#EFE2C6', lw: 3.5, seed: 26, step: 10 });
    G.ellipse(ctx, 0, -20, 92, 84, { fill: BODY, lw: 5, seed: 27 });
    // tuft
    G.line(ctx, [[-14, -100], [0, -126], [10, -98], [24, -118]], { color: HOOF, lw: 8, seed: 28 });
    // muzzle
    G.ellipse(ctx, 0, 36, 66, 44, { fill: MUZZLE, lw: 4, seed: 29 });
    ctx.fillStyle = NOSE; [[-20, 26], [20, 26]].forEach(([a, b]) => { ctx.beginPath(); ctx.ellipse(a, b, 9, 12, 0, 0, 7); ctx.fill(); });
    // mouth
    if (mouth === 'open') G.ellipse(ctx, 0, 58, 22, 16, { fill: '#7A2E33', lw: 3.5, seed: 30 });
    else if (mouth === 'o') G.ellipse(ctx, 0, 58, 11, 13, { fill: '#7A2E33', lw: 3.5, seed: 31 });
    else if (mouth === 'grin') { G.shape(ctx, [[-30, 50], [30, 50], [0, 74]], { fill: '#7A2E33', lw: 3.5, seed: 32 }); }
    else G.line(ctx, [[-22, 52], [0, 62], [22, 52]], { color: INK, lw: 5, seed: 33 });
    if (typeof mouth === 'object') G.ellipse(ctx, 0, 58, 10 + 14 * mouth.open, 4 + 14 * mouth.open, { fill: '#7A2E33', lw: 3.5, seed: 34 });
    // eyes
    eye(ctx, -36, -34, 22, eyes, look, lookY, blink);
    eye(ctx, 36, -34, 22, eyes, look, lookY, blink);
    if (blush > 0) { ctx.save(); ctx.globalAlpha = 0.45 * blush; ctx.fillStyle = '#F08A8A'; [[-66, 6], [66, 6]].forEach(([a, b]) => { ctx.beginPath(); ctx.ellipse(a, b, 16, 9, 0, 0, 7); ctx.fill(); }); ctx.restore(); }
    // the foam beard and turban (chorus 2 gag)
    if (beard > 0) {
      for (let k = 0; k < 14; k++) {
        const a = Math.PI * (0.1 + 0.8 * (k / 13)), r = 70 * beard;
        const bx = Math.cos(a) * (60 + 30 * beard), by = 40 + Math.sin(a) * (40 + r);
        const rr = (18 + 10 * Math.sin(k * 1.7)) * Math.min(1, beard * 1.4);
        G.ellipse(ctx, bx, by, rr, rr, { fill: '#FFFFFF', stroke: '#BFE4F7', lw: 2.5, seed: 40 + k });
      }
    }
    if (turban > 0) {
      ctx.save(); ctx.translate(0, -70); ctx.scale(1, Math.min(1, turban));
      for (let k = 0; k < 12; k++) {
        const a = Math.PI * (1.05 + 0.9 * (k / 11)), rr = 26 + 6 * Math.sin(k * 2.3);
        G.ellipse(ctx, Math.cos(a) * 82, Math.sin(a) * 60 * turban, rr, rr, { fill: '#FFFFFF', stroke: '#BFE4F7', lw: 2.5, seed: 52 + k });
      }
      G.ellipse(ctx, 0, -64 * turban, 34, 30, { fill: '#FFFFFF', stroke: '#BFE4F7', lw: 2.5, seed: 70 });
      ctx.restore();
    }
    ctx.restore();
    ctx.restore();
  };

  // a roti with a face. y = centre. stop: 0..1 raises its tiny hand. eyes appear with `alive`.
  Ch.roti = (ctx, o) => {
    const { x, y, s = 1, rot = 0, alive = 1, eyes = 'normal', mouth = 'smile', stop = 0, puff = 0, look = 0 } = o;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s * (1 - 0.1 * puff));
    G.ellipse(ctx, 0, 0, 120, 112 + puff * 10, { fill: '#E9C27E', lw: 5, seed: 80 });
    [[-60, -40, 14], [40, -62, 10], [62, 30, 16], [-30, 54, 12], [10, 10, 8], [-80, 20, 9]].forEach(([a, b, r], k) =>
      G.ellipse(ctx, a, b, r, r * 0.75, { fill: '#B97A3E', lw: 0, seed: 81 + k }));
    if (alive > 0) {
      ctx.save(); ctx.globalAlpha = Math.min(1, alive);
      eye(ctx, -34, -18, 18, eyes, look, 0, 0); eye(ctx, 34, -18, 18, eyes, look, 0, 0);
      if (mouth === 'shout') G.ellipse(ctx, 0, 40, 26, 22, { fill: '#7A2E33', lw: 4, seed: 90 });
      else if (mouth === 'grin') G.shape(ctx, [[-30, 32], [30, 32], [0, 58]], { fill: '#7A2E33', lw: 4, seed: 91 });
      else G.line(ctx, [[-22, 34], [0, 46], [22, 34]], { color: INK, lw: 5, seed: 92 });
      if (stop > 0) {
        // a tiny arm with an open palm held up: STOP
        const hx = 150, hy = -60 - 60 * stop;
        G.limb(ctx, [[104, 10], [140, -20], [hx, hy]], { color: '#E9C27E', lw: 18 });
        G.ellipse(ctx, hx, hy - 10, 26, 30, { fill: '#E9C27E', lw: 4, seed: 93 });
        for (let k = 0; k < 4; k++) G.line(ctx, [[hx - 18 + k * 12, hy - 30], [hx - 20 + k * 13, hy - 52]], { color: INK, lw: 5, seed: 94 + k });
      }
      ctx.restore();
    }
    ctx.restore();
  };

  globalThis.CAST = Object.assign(globalThis.CAST || {}, { makkhan: Ch.makkhan, roti: Ch.roti });
})();
