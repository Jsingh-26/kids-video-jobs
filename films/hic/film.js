// HIC!: the picture. One world (set.js), the state of everything at time t, framed by a few shots.
// Every time comes from score.js, so music and picture share one clock.
(function () {
  const SC = globalThis.SCORE, B = SC.B, Y = SC.sync, BT = SC.BEAT, F = 1 / SC.FPS;
  const Set = globalThis.Set_, GR = Set.GR, TR = Set.TREE;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const lerp = (a, b, k) => a + (b - a) * k;
  const mix = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
  const inR = (t, a, b) => t >= a && t < b;
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  // a bump climbs like a roller-coaster chain: n clicks, each one a quick ease then a hold (synced to the ticks)
  const ratchet = (t, a, b, n) => { const k = seg(t, a, b) * n; if (k >= n) return 1; const i = Math.floor(k), f = k - i; return (i + eo(Math.min(1, f / 0.45))) / n; };
  // the hiccup itself: a 3-frame squash, a 1-frame stretch, an overshoot, a wobbly settle
  function popK(t, tp) {
    if (t < tp - 3 * F) return 0;
    if (t < tp) return -0.07 * seg(t, tp - 3 * F, tp);
    if (t < tp + F) return 0.26;
    const d = t - tp - F;
    return 0.26 * Math.exp(-d * 7) * Math.cos(d * 21);
  }
  const X0 = 330;                                   // where Twigs stands
  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probe = (o) => Ch.twigs(scratch, Object.assign({}, o, { shadow: false }));

  // ---------------- Twigs at time t ----------------
  const REST = { x: X0, y: GR, s: 1, eyes: 'closed', lid: 1, mouth: 'snore', cap: 'on', bumps: [], lean: 0.2, headRot: 0.32, neckLen: 560 };
  const KNOTU = 0.5;
  function twigs(t) {
    const o = Object.assign({}, REST, { bumps: [] });
    const pops = [];
    const stretch = (tp) => pops.push(tp);
    // ---- HOOK ----
    if (t < B(3)) {
      if (t < Y.pop1) {
        const k = ratchet(t, Y.climb1[0], Y.climb1[1], 4);
        o.bumps.push({ u: lerp(0.42, 0.9, k), r: 40 });
        if (t >= Y.climb1[1]) { o.cheeks = seg(t, Y.climb1[1], Y.climb1[1] + 0.15); o.lid = 1; if (inR(t, B(1, 3) + 0.2, B(1, 3) + 0.32)) o.eyes = 'normal', o.lid = 0.15; }
      } else {
        stretch(Y.pop1);
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop1, Y.pop1 + 0.12)) });
        o.headRot = lerp(-0.25, 0.05, ss(seg(t, Y.pop1, B(2, 2))));
        o.eyes = 'wide'; o.mouth = 'hic'; o.lid = 1; o.cap = 'off'; o.brows = 'up';
        if (t >= Y.pop1 + 0.3) { o.mouth = 'o'; }
        if (t >= Y.capNose) { o.cap = 'nose'; o.eyes = 'normal'; o.look = 1; o.lookY = 0.5; o.mouth = 'flat'; o.brows = 'neutral'; }
        if (t >= B(2, 3)) { o.look = -0.15; o.lookY = 0; o.lid = 0.5; }
        if (t >= Y.blow) { o.cap = 'off'; o.cheeks = pulse(t, Y.blow, 0.25); o.mouth = 'o'; o.lid = 0.6; }
      }
      return finish(o, pops, t);
    }
    // ---- PLAIN HICCUP ----
    if (t < B(5)) {
      o.headRot = lerp(0.05, 0.32, ss(seg(t, B(3), B(3, 2))));
      if (t < Y.pop2) {
        const a = Y.climb2[0], b = Y.climb2[1];
        if (t >= a) { const k = ratchet(t, a, b, 6); o.bumps.push({ u: lerp(0.02, 0.9, k), r: 38 }); o.bellyBump = 1 - seg(t, a, a + 0.2); }
        else if (t >= a - 0.25) o.bellyBump = seg(t, a - 0.25, a);
        if (t >= Y.eye2) { o.eyes = 'normal'; o.lid = 0.55; o.lookY = lerp(1, -0.3, seg(t, Y.eye2, b)); o.look = 0.1; o.brows = 'sad'; o.mouth = 'flat'; }
        if (t >= b) { o.cheeks = seg(t, b, b + 0.15); o.lid = 0.9; o.eyes = 'wide'; }
      } else {
        stretch(Y.pop2);
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop2, Y.pop2 + 0.12)) });
        o.headRot = lerp(-0.3, 0.1, ss(seg(t, Y.pop2, Y.pop2 + 0.4)));
        o.eyes = 'wide'; o.mouth = 'hic'; o.capFlop = pulse(t, Y.pop2, 0.4);
        if (t >= Y.pop2 + 0.25) { o.eyes = 'normal'; o.lid = 0.55; o.mouth = 'flat'; o.brows = 'angry'; o.look = -0.1; }
        if (t >= Y.idea) { o.lookY = 1; o.look = -0.4; o.brows = 'up'; o.lid = 0.9; }
      }
      return finish(o, pops, t);
    }
    // ---- THE KNOT ----
    if (t < B(9)) {
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 0.9; o.mouth = 'grit'; o.brows = 'angry';
      const kt = ss(seg(t, Y.tie[0], Y.tie[1]));
      o.knot = t < Y.trip[0] ? kt : 1 - eo(seg(t, Y.trip[0], Y.trip[0] + 2 * F));
      o.knotU = KNOTU;
      if (t < Y.tie[1]) o.headRot = 0.1 + 0.5 * Math.sin(kt * Math.PI * 2);
      if (t >= Y.smug) { o.eyes = 'closed'; o.mouth = 'smile'; o.brows = 'neutral'; }
      const Q = [Y.q1, Y.q2, Y.q3], stop = [KNOTU - 0.07, KNOTU - 0.15, KNOTU - 0.23];
      let arrived = 0;
      Q.forEach(([a, b], i) => {
        if (t < a || t >= Y.swell[0] + 0.3) return;
        const k = ratchet(t, a, b, 3);
        const fade = 1 - seg(t, Y.swell[0], Y.swell[0] + 0.3);
        o.bumps.push({ u: lerp(0.02, stop[i], k), r: 34 * fade, spread: 0.05 });
        if (t >= b) arrived++;
      });
      if (arrived >= 1) { o.eyes = 'normal'; o.lid = 0.35; o.mouth = 'flat'; o.brows = 'neutral'; }
      if (arrived >= 2) { o.lid = 0.8; o.brows = 'sad'; }
      if (arrived >= 3) { o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.mouth = 'o'; }
      if (t >= Y.swell[0] && t < Y.trip[0]) {
        o.swell = 48 * eo(seg(t, Y.swell[0], Y.swell[1])); o.eyes = 'wide'; o.cheeks = 1; o.mouth = 'grit'; o.shake = 2 + 3 * seg(t, Y.swell[0], Y.swell[1]);
        if (t >= Y.creak) o.shake = 1, o.swell += Math.sin(t * 40) * 2;
      }
      if (t >= Y.trip[0]) {
        Y.trip.forEach(stretch);
        o.eyes = 'wide'; o.mouth = 'hic'; o.brows = 'up';
        // each hiccup throws the head into the trunk
        const hit = Y.trip.reduce((s, tp) => s + Math.max(0, 1 - Math.abs(t - tp - 0.04) / 0.09), 0);
        o.lean = 0.2 + 0.36 * Math.min(1, hit); o.headRot = 0.1 + 0.3 * Math.min(1, hit);
        if (t >= Y.trip[2] + 0.2) { o.eyes = 'dizzy'; o.mouth = 'o'; o.lean = 0.2; }
        if (t >= Y.flump) { o.eyes = 'normal'; o.lid = 0.7; o.lookY = -1; o.mouth = 'flat'; }
      }
      return finish(o, pops, t);
    }
    // ---- THE SCARE ----
    if (t < B(14)) {
      o.headRot = 0.15; o.eyes = 'normal'; o.lid = 0.9; o.mouth = 'flat';
      if (t < Y.peek) { o.eyes = 'normal'; o.lid = 0.6; }
      if (t >= Y.scribble[0] && t < Y.show) { o.mouth = 'twig'; o.headRot = 0.55 + 0.12 * Math.sin(t * 38); o.lean = 0.32; o.eyes = 'narrow'; o.lid = 0.6; o.brows = 'angry'; }
      if (t >= Y.show) { o.mouth = 'smile'; o.eyes = 'closed'; o.headRot = -0.1; o.lean = 0.1; }
      if (t >= Y.check) { o.eyes = 'normal'; o.lid = 0.8; o.lean = lerp(0.1, 0.34, ss(seg(t, Y.check, Y.check + 0.3))); o.headRot = lerp(-0.1, 0.75, ss(seg(t, Y.check, Y.check + 0.3))); o.lookY = 0.6; o.look = 0.6; o.mouth = 'flat'; }
      if (t >= Y.take) { o.eyes = 'pin'; o.mouth = 'o'; o.brows = 'up'; o.cap = 'off'; o.sy = 1 + 0.08 * pulse(t, Y.take, 0.25); o.shake = 3; }
      if (t >= Y.rocket && t < Y.crash) { o.y = GR - 2600 * ei(seg(t, Y.rocket, Y.rocket + 0.35)); o.sy = 1.15; o.eyes = 'pin'; }
      if (t >= Y.crash) {
        const k = seg(t, Y.crash - 0.12, Y.crash);
        o.y = t < Y.crash ? lerp(GR - 1800, GR, k * k) : GR; o.cap = 'on';
        o.zig = 1; o.neckSquash = 0.66; o.lean = 0.12; o.headRot = 0.1; o.eyes = 'dizzy'; o.mouth = 'o'; o.brows = 'neutral';
        o.sy = 1 - 0.18 * pulse(t, Y.crash, 0.2);
        if (t >= Y.dazed) { o.eyes = inR(t, Y.dazed + 0.3, Y.dazed + 0.38) ? 'closed' : 'normal'; o.lid = 0.6; o.mouth = 'flat'; }
        if (t >= Y.climb4[0] && t < Y.pop4) {
          const k4 = ratchet(t, Y.climb4[0], Y.climb4[1], 5); o.bumps.push({ u: lerp(0.05, 0.9, k4), r: 34 });
          o.lookY = lerp(1, -0.2, k4); o.brows = 'sad';
          if (t >= Y.climb4[1]) o.cheeks = 1;
        }
        if (t >= Y.pop4) {
          stretch(Y.pop4); o.zig = lerp(1, 0.5, eo(seg(t, Y.pop4, Y.pop4 + 0.12))); o.neckSquash = lerp(0.66, 0.83, eo(seg(t, Y.pop4, Y.pop4 + 0.12)));
          o.mouth = 'o'; o.eyes = 'wide';
          o.y = GR - 60 * Math.sin(Math.PI * seg(t, Y.pop4, Y.pop4 + 0.3));
          const a = Y.pop4 + 0.1;
          if (t >= a && t < Y.pop4b) { const k5 = ratchet(t, a, Y.pop4b - 0.1, 3); o.bumps.push({ u: lerp(0.1, 0.92, k5), r: 30 }); o.lookY = 0.6; o.look = -0.4; o.brows = 'angry'; o.eyes = 'normal'; o.lid = 0.7; o.mouth = 'flat'; }
        }
        if (t >= Y.pop4b) {
          stretch(Y.pop4b); o.zig = lerp(0.5, 0, eo(seg(t, Y.pop4b, Y.pop4b + 0.15))); o.neckSquash = lerp(0.83, 1, eo(seg(t, Y.pop4b, Y.pop4b + 0.15)));
          o.y = GR - 90 * Math.sin(Math.PI * seg(t, Y.pop4b, Y.pop4b + 0.35)); o.eyes = 'wide'; o.mouth = 'hic';
          if (t >= Y.pop4b + 0.3) { o.eyes = 'normal'; o.lid = 0.55; o.brows = 'angry'; o.mouth = 'frown'; o.lookY = 0.8; o.look = -0.3; }
        }
      }
      return finish(o, pops, t);
    }
    // ---- THE PLUG ----
    if (t < B(20)) {
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 0.55; o.brows = 'angry'; o.mouth = 'frown';
      if (t >= Y.flick) { o.cap = 'off'; o.headRot = lerp(0.1, -0.5, pulse(t, Y.flick + 0.15, 0.3)); }
      if (t >= Y.catch) { o.mouth = 'stuffed'; o.cheeks = 0.6; o.eyes = 'closed'; o.brows = 'up'; o.headRot = -0.05; }
      if (t >= Y.climb5[0]) {
        o.eyes = 'normal'; o.lid = 0.75; o.brows = 'neutral';
        if (t < Y.turn) {
          const k = ratchet(t, Y.climb5[0], Y.climb5[1], 8); o.bumps.push({ u: lerp(0.02, 0.93, k), r: 38 }); o.lookY = lerp(1, -0.2, k); o.look = 0.2;
          if (t >= Y.boing) { o.cheeks = 1.5 + 0.15 * Math.sin(t * 50); o.bumps[0].u = 0.93 + 0.012 * Math.sin(t * 60); o.brows = 'up'; o.eyes = 'normal'; o.lid = 0.9; o.sy = 1 + 0.05 * pulse(t, Y.boing, 0.25); }
        } else if (t < Y.pomp) {
          const k = ratchet(t, Y.down5[0], Y.down5[1], 6);
          o.cheeks = lerp(1.5, 0.6, seg(t, Y.turn, Y.turn + 0.3)); o.eyes = 'wide'; o.brows = 'sad'; o.lookY = lerp(-0.2, 1, k); o.look = lerp(0.2, -0.8, k);
          if (k < 0.82) o.bumps.push({ u: lerp(0.93, 0.0, k / 0.82), r: 38 });
          else o.rumpBump = (k - 0.82) / 0.18;
          if (t >= Y.down5[1]) { o.rumpBump = 1; o.tailUp = 0.35 * seg(t, Y.down5[1], Y.pomp); o.shake = 1.5; }
        }
      }
      if (t >= Y.pomp) {
        const k = seg(t, Y.pomp, Y.pomp + 0.3);
        o.rumpBump = 1 - eo(seg(t, Y.pomp, Y.pomp + 0.06)); o.tailUp = 1; o.rot = -0.07 * Math.sin(Math.PI * k); o.y = GR - 40 * Math.sin(Math.PI * k);
        o.eyes = 'pin'; o.brows = 'up'; o.cheeks = 0.6;
        if (t >= Y.lookBack) { o.eyes = 'normal'; o.lid = 0.8; o.look = -1; o.lookY = 0.3; o.brows = 'sad'; o.tailUp = 1; }
        if (t >= Y.lookCam) { o.look = -0.05; o.lookY = 0; o.lid = 0.55; o.brows = 'neutral'; }
      }
      if (t >= Y.ping[0]) {
        // ping-pong: top hit (cheeks) / bottom hit (tail + hop), faster and faster
        const P = Y.pings; let i = 0; while (i < P.length - 1 && t >= P[i + 1]) i++;
        const top = i % 2 === 0, k = seg(t, P[i], P[i + 1] ?? Y.ping[1]);
        o.eyes = 'wide'; o.brows = 'up'; o.tailUp = 1;
        if (t < Y.ping[1]) {
          const u = top ? lerp(0.93, 0.05, k) : lerp(0.05, 0.93, k);
          o.bumps.push({ u, r: 32 });
          const hitTop = pulse(t, P[i], 0.12) * (top ? 1 : 0), hitBot = pulse(t, P[i], 0.12) * (top ? 0 : 1);
          o.cheeks = 0.6 + 0.9 * hitTop; o.y = GR - 30 * hitBot; o.rot = -0.05 * hitBot; o.rumpBump = 0.7 * hitBot;
          o.shake = t > B(19) ? 4 : 0; o.blur = t > B(19, 3) ? 1 : 0;
        } else { o.eyes = 'pin'; o.sweat = 1; o.cheeks = 0.6; o.tailUp = 1; }
      }
      return finish(o, pops, t);
    }
    // ---- THE GIANT ----
    if (t < B(24)) {
      o.mouth = 'stuffed'; o.cheeks = 0.6; o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.headRot = 0;
      if (t < Y.pop6) {
        const k = ratchet(t, Y.climb6[0], Y.climb6[1], 6);
        o.bellyBump = t < Y.climb6[0] + 0.3 ? 2 * seg(t, Y.climb6[0], Y.climb6[0] + 0.3) : 0;
        if (t >= Y.climb6[0] + 0.3) o.bumps.push({ u: lerp(0.02, 0.84, k), r: 74, spread: 0.075 });
        o.lookY = lerp(1, -0.3, k); o.look = 0.1;
        o.headRot = 0.12 * Math.sin((t - Y.climb6[0]) * 7);            // shaking "no"
        if (t >= Y.hush[0]) { o.headRot = 0; o.cheeks = 1.6; o.look = -0.1; o.lookY = 0; o.lid = 1; o.shake = 1.2; }
      } else {
        stretch(Y.pop6);
        o.bumps.push({ u: lerp(0.84, 1, seg(t, Y.pop6 - 3 * F, Y.pop6)), r: 74 * (1 - seg(t, Y.pop6, Y.pop6 + 0.1)), spread: 0.075 });
        o.mouth = 'hic'; o.cheeks = 0; o.eyes = 'wide'; o.headRot = lerp(-0.85, -0.2, ss(seg(t, Y.pop6, Y.pop6 + 0.8)));
        if (t >= Y.pop6 + 0.15) o.lean = 0.2;
        if (t >= Y.night) { o.eyes = 'normal'; o.lid = 0.6; o.mouth = 'o'; o.headRot = -0.2; o.look = -0.1; o.brows = 'neutral'; }
        if (t >= Y.stars[0]) { o.lookY = -0.6; o.look = 0.3; o.mouth = 'smile'; o.lid = 0.7; }
      }
      o.cap = 'off';
      return finish(o, pops, t);
    }
    // ---- BUTTON ----
    o.cap = 'off'; o.eyes = 'normal'; o.lid = 0.6; o.mouth = 'smile'; o.headRot = 0.0;
    if (t >= Y.moon[0]) o.lookY = 0.6;
    if (t >= Y.snore) { o.headRot = lerp(0, REST.headRot, ss(seg(t, Y.snore, Y.snore + 0.4))); o.eyes = 'closed'; o.mouth = 'snore'; }
    if (t >= Y.tick) { const k = ratchet(t, Y.tick, B(26), 6); o.bumps.push({ u: lerp(0.2, 0.47, k), r: 22 + 12 * seg(t, Y.tick, Y.eyeCam) }); }
    if (t >= Y.eyeOpen) { o.eyes = 'normal'; o.lid = 0.45; o.look = 0.6; o.lookY = 0.6; o.mouth = 'flat'; }
    if (t >= Y.eyeCam) { o.look = -0.05; o.lookY = 0; o.brows = 'sad'; }
    return finish(o, pops, t);
  }
  function finish(o, pops, t) {
    let k = 0; for (const tp of pops) k += popK(t, tp);
    o.neckSquash = (o.neckSquash ?? 1) * (1 + k);
    if (k < 0) o.headRot = (o.headRot ?? 0) + k * 2;
    return o;
  }

  // ---------------- props and world at time t ----------------
  const restA = probe(REST), HEAD0 = restA.eye, CHIN0 = restA.mouth;
  function cloudAt(t) {
    const base = { x: HEAD0[0] + 30, y: HEAD0[1] + 150, s: 1.05 };
    if (t >= B(5)) return null;
    let split = 0;
    if (t >= Y.pop1 && t < B(3)) split = eo(seg(t, Y.pop1, Y.pop1 + 0.1)) * (1 - ss(seg(t, B(2, 4), B(3))));
    if (t >= Y.pop2) split = eo(seg(t, Y.pop2, Y.pop2 + 0.1));
    const a = t >= Y.pop2 ? 1 - seg(t, Y.pop2 + 0.4, B(5)) : 1;
    return Object.assign(base, { split, a, squash: 0.08 * Math.sin(t * 2) });
  }
  // the scary leaf: drawn by Twigs, shown to us, then it rocks down to the ground
  function scaryLeaf(ctx, t, x, y, s, rot, faceShown) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.limb(ctx, [[0, 120], [0, 175]], { color: '#5E8A36', lw: 12, seed: 901 });
    G.shape(ctx, [[0, -170], [90, -110], [120, -10], [90, 90], [0, 130], [-90, 90], [-120, -10], [-90, -110]], { fill: '#86C05A', lw: 6, seed: 902, stroke: '#3E6A2A' });
    G.line(ctx, [[0, 120], [0, -150]], { lw: 4, color: '#5E8A36', seed: 903 });
    if (faceShown) {
      for (const sx of [-1, 1]) {
        G.ellipse(ctx, sx * 45, -50, 30, 26, { fill: '#FFFFFF', lw: 6, seed: 904 + sx, stroke: '#1B1B1B' });
        G.ellipse(ctx, sx * 45 + 6 * sx, -44, 12, 12, { fill: '#1B1B1B', lw: 0, seed: 906 + sx });
        G.line(ctx, [[sx * 15, -78], [sx * 80, -98]], { lw: 9, color: '#1B1B1B', seed: 908 + sx });
      }
      const teeth = []; for (let i = 0; i <= 8; i++) teeth.push([-80 + i * 20, i % 2 ? 30 : 60]);
      G.line(ctx, teeth, { lw: 7, color: '#1B1B1B', seed: 910, step: 8 });
      G.line(ctx, [[-84, 30], [84, 30]], { lw: 5, color: '#1B1B1B', seed: 911 });
    } else for (let i = 0; i < 8; i++) G.line(ctx, [[-60 + (i % 4) * 30, -90 + Math.floor(i / 4) * 70], [-40 + (i % 4) * 30, -70 + Math.floor(i / 4) * 70]], { lw: 3, color: '#4E7A2E', seed: 920 + i, alpha: 0.5 });
    ctx.restore();
  }
  // the leaf pile that buries him (8:4) and bursts when he rockets out (11:1)
  function leafPile(ctx, t, A) {
    if (t < Y.flump || t >= Y.rocket + 0.6) return;
    const burst = seg(t, Y.rocket, Y.rocket + 0.6), drop = eo(seg(t, Y.flump - 0.12, Y.flump));
    const head = t >= Y.peek;
    // blobs along his silhouette: body, neck, head
    const spots = [];
    for (let i = 0; i < 14; i++) spots.push([X0 - 150 + i * 24, GR - 150 - (i % 3) * 60, 110]);
    for (let i = 0; i <= 10; i++) { const u = i / 10; if (head && u > 0.75) continue; const p = A.neckAt(u); spots.push([p[0], p[1], 90 - u * 20]); }
    if (!head) spots.push([A.eye[0] + 20, A.eye[1], 120], [A.eye[0] - 60, A.eye[1] - 20, 100]);
    ctx.save();
    spots.forEach(([x, y, r], i) => {
      const fy = lerp(y - 700, y, drop), bx = (G.rnd(950, i) - 0.5) * 1400 * burst, by = -900 * burst + 1600 * burst * burst;
      ctx.globalAlpha = 1 - burst * 0.6;
      G.ellipse(ctx, x + bx, fy + by, r, r * 0.8, { fill: i % 2 ? '#7DB852' : '#6FA84A', lw: 4.5, seed: 960 + i, stroke: '#3E6A2A' });
      for (let j = 0; j < 3; j++) Set.leaf(ctx, x + bx + (G.rnd(970, i, j) - 0.5) * r, fy + by + (G.rnd(971, i, j) - 0.5) * r * 0.6, G.rnd(972, i, j) * 6, 980 + i * 3 + j);
    });
    ctx.restore();
    if (!head && t >= Y.flump + 0.1) { // two blinking eyes in the heap, the cap's tip poking out
      const bl = (Math.floor(t * 3) % 4) === 0;
      for (const dx of [-24, 24]) G.ellipse(ctx, A.eye[0] + dx, A.eye[1] + 10, 14, bl ? 2 : 16, { fill: '#FFFFFF', lw: 3.5, seed: 990 + dx });
      if (!bl) for (const dx of [-24, 24]) G.ellipse(ctx, A.eye[0] + dx + 3, A.eye[1] + 12, 6, 7, { fill: '#2A1A14', lw: 0, seed: 993 + dx });
      ctx.save(); ctx.translate(A.eye[0] - 90, A.eye[1] - 120); ctx.rotate(-0.4);
      G.poly(ctx, [[-20, 30], [20, 30], [0, -40]], { fill: Ch.TPAL.cap, lw: 4, seed: 996, step: 12 }); G.ellipse(ctx, 0, -44, 14, 14, { fill: '#FFFFFF', lw: 4, seed: 997 });
      ctx.restore();
    }
  }
  function flyingCap(ctx, x, y, rot, s = 1) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.poly(ctx, [[-40, 26], [40, 26], [10, -70]], { fill: Ch.TPAL.cap, lw: 4.5, seed: 930, step: 12 });
    G.rrect(ctx, -46, 18, 92, 22, 11, { fill: Ch.TPAL.capDark, lw: 4, seed: 931 });
    G.star(ctx, 2, -6, 9, { fill: Ch.TPAL.capStar, seed: 932 });
    G.ellipse(ctx, 10, -76, 16, 16, { fill: '#FFFFFF', lw: 4, seed: 933 });
    ctx.restore();
  }
  const SUN = { x: 790, y: 300 };
  function sunAt(t) {
    if (t < Y.clonk) return { x: SUN.x, y: SUN.y, face: 'sleepy' };
    if (t >= Y.night) return null;
    const k = seg(t, Y.clonk, Y.night);
    return { x: SUN.x + 120 * k, y: SUN.y + 1500 * k * k, face: 'ow', squash: 0.35 * (1 - k), rot: k * 3 };
  }
  function moonAt(t, A) {
    if (t < Y.moon[0]) return null;
    const k = eo(seg(t, Y.moon[0], Y.moon[1]));
    const tx = CHIN0[0] + 60, ty = CHIN0[1] + 175;
    return { x: tx, y: lerp(GR + 300, ty, k), rot: -0.35, a: 1 };
  }

  function drawWorld(ctx, t) {
    const night = t >= Y.night ? 1 : 0;
    const stars = t >= Y.stars[0] ? seg(t, Y.stars[0], Y.stars[1]) : 0;
    const o = twigs(t);
    const A = probe(o);
    const sun = sunAt(t), moon = moonAt(t, A);
    Set.sky(ctx, { night, sun, stars, moon: null });
    Set.land(ctx, { night });
    // tree: full until the flump, bare after; shakes when hit
    const treeHit = Y.trip.reduce((s, tp) => s + pulse(t, tp + 0.04, 0.15), 0);
    Set.tree(ctx, { night, leaves: t < Y.flump - 0.1 ? 1 : 0, treeShake: 9 * treeHit });
    if (inR(t, Y.flump - 0.12, Y.flump + 0.05)) { // the canopy falls as one mass
      const k = seg(t, Y.flump - 0.12, Y.flump + 0.05);
      ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, lerp(TR.x, X0 + 100, k), lerp(TR.top, GR - 600, k), 300, 100, { fill: '#6FA84A', lw: 5, seed: 853, stroke: '#3E6A2A' }); ctx.restore();
    }
    // first lone leaf (8:3) and leaves littering the ground after the burst
    if (inR(t, Y.leaf1, Y.flump)) { const k = seg(t, Y.leaf1, Y.flump); Set.leaf(ctx, lerp(TR.x - 120, A.eye[0] + 30, k) + Math.sin(k * 9) * 30, lerp(TR.top + 40, A.eye[1] - 60, k), Math.sin(k * 9), 940); }
    if (t >= Y.rocket + 0.5) for (let i = 0; i < 18; i++) Set.leaf(ctx, 60 + i * 55 + G.rnd(941, i) * 30, GR + 10 + G.rnd(942, i) * 60, G.rnd(943, i) * 5, 944 + i, night);
    // the cloud pillow (behind his head, in front when split into a ring)
    const cloud = cloudAt(t);
    if (cloud && !cloud.split) Set.cloud(ctx, cloud);
    if (moon) Set.moon(ctx, moon); // moon sits in front of the hills, behind him
    if (moon && t >= Y.moon[0]) flyingCap(ctx, moon.x + 160 * Math.cos(-0.35 - 1.2), moon.y - 150, -0.6, 0.9);
    // Twigs (with ghost copies when he's a blur)
    if (o.blur) { for (const [dx, a] of [[-22, 0.25], [22, 0.25], [-44, 0.12]]) { ctx.save(); ctx.globalAlpha = a; ctx.translate(dx, 0); Ch.twigs(ctx, Object.assign({}, o, { shadow: false })); ctx.restore(); } }
    const hide = t >= Y.rocket + 0.32 && t < Y.crash - 0.12;
    if (!hide) Ch.twigs(ctx, o);
    if (cloud && cloud.split) Set.cloud(ctx, cloud);
    leafPile(ctx, t, A);
    // the scary leaf
    if (t >= Y.peek && t < B(14)) {
      const lx = 700, ly = HEAD0[1] + 300;
      if (t < Y.show) scaryLeaf(ctx, t, lx + 10, ly + 30, 0.9, 0.25, false);
      else if (t < Y.rocket + 0.1) scaryLeaf(ctx, t, lx, ly - 40 * eo(seg(t, Y.show, Y.show + 0.15)), 1.15 + 0.1 * pulse(t, Y.show, 0.2), -0.05, true);
      else { // rocks down like a falling leaf
        const k = seg(t, Y.rocket + 0.1, Y.crash);
        scaryLeaf(ctx, t, lx + Math.sin(k * 10) * 80, lerp(ly - 40, GR - 60, ss(k)), 1.15, Math.sin(k * 10) * 0.5 + k * 1.3, true);
      }
    }
    // flying cap moments
    if (inR(t, Y.pop1, Y.capNose)) { const k = seg(t, Y.pop1, Y.capNose); flyingCap(ctx, lerp(A.headTop[0], A.snout[0] + 20, k), lerp(A.headTop[1], A.snout[1] - 40, k) - 260 * Math.sin(Math.PI * k), k * 6.3); }
    if (inR(t, Y.blow, B(3))) { const k = seg(t, Y.blow, B(3)); flyingCap(ctx, lerp(A.snout[0] + 20, A.headTop[0], k), lerp(A.snout[1] - 40, A.headTop[1], k) - 200 * Math.sin(Math.PI * k), -k * 6.3); }
    if (inR(t, Y.take, Y.crash)) flyingCap(ctx, A.headTop[0] - 10, A.headTop[1] - 70 - (t >= Y.rocket ? 2000 * ei(seg(t, Y.rocket, Y.rocket + 0.5)) : 0), -0.2 + 0.1 * Math.sin(t * 30));
    if (inR(t, Y.flick, Y.catch)) { const k = seg(t, Y.flick, Y.catch); flyingCap(ctx, lerp(A.headTop[0], A.mouth[0] + 20, k), lerp(A.headTop[1], A.mouth[1], k) - 220 * Math.sin(Math.PI * k), k * 6.3); }
    if (inR(t, Y.pop6, Y.night)) { // the cannonball cap: a thick white streak into the sun, then it bounces away
      const k = seg(t, Y.pop6, Y.clonk);
      const p = k < 1 ? mix(A.mouth, [SUN.x - 60, SUN.y + 60], eo(k)) : [SUN.x - 60 - 600 * seg(t, Y.clonk, Y.night), SUN.y + 60 - 500 * seg(t, Y.clonk, Y.night)];
      if (k < 1) { ctx.save(); ctx.globalAlpha = 0.85; G.line(ctx, [A.mouth, p], { lw: 46, color: '#FFFFFF', seed: 934 }); ctx.restore(); }
      flyingCap(ctx, p[0], p[1], -0.8 + t * 20, 1.1);
      if (t >= Y.clonk && t < Y.clonk + 0.2) for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; G.line(ctx, [[SUN.x - 60 + Math.cos(a) * 80, SUN.y + 60 + Math.sin(a) * 80], [SUN.x - 60 + Math.cos(a) * 150, SUN.y + 60 + Math.sin(a) * 150]], { lw: 8, color: '#FFF3B0', seed: 935 + i }); }
    }
    // hiccup burst lines at every pop
    for (const tp of [Y.pop1, Y.pop2, ...Y.trip, Y.pop4, Y.pop4b, Y.pop6]) {
      if (!inR(t, tp, tp + 0.2)) continue;
      const k = seg(t, tp, tp + 0.2), c = A.mouth, big = tp === Y.pop6 ? 2 : 1;
      ctx.save(); ctx.globalAlpha = 1 - k;
      for (let i = 0; i < 6; i++) { const a = -1.3 + i * 0.5; G.line(ctx, [[c[0] + Math.cos(a) * (40 + 60 * k) * big, c[1] + Math.sin(a) * (40 + 60 * k) * big], [c[0] + Math.cos(a) * (80 + 90 * k) * big, c[1] + Math.sin(a) * (80 + 90 * k) * big]], { lw: 7, color: '#2A1A14', seed: 1000 + i }); }
      ctx.restore();
    }
    // the bottom POMP: a puff behind
    for (const tp of [Y.pomp, ...Y.pings.filter((_, i) => i % 2 === 1)]) {
      if (!inR(t, tp, tp + 0.3)) continue;
      const k = seg(t, tp, tp + 0.3), r = A.rump;
      ctx.save(); ctx.globalAlpha = 0.8 * (1 - k);
      for (let i = 0; i < 4; i++) G.ellipse(ctx, r[0] - 40 - 80 * k - i * 18, r[1] - 20 + (i - 1.5) * 26, 22 + 30 * k, 18 + 24 * k, { fill: '#FFFFFF', lw: 3, seed: 1010 + i, stroke: '#B9B0A0' });
      ctx.restore();
    }
    return { A, o };
  }

  // ---------------- the shots ----------------
  const NECK = { cx: HEAD0[0] - 30, cy: HEAD0[1] + 250, z: 1.7 };
  const BODY = { cx: 560, cy: 1060, z: 1.05 };
  const MID = { cx: 640, cy: 990, z: 1.42 };
  const WIDE = { cx: 600, cy: 990, z: 0.95 };
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const ecuOn = (o, u) => { const p = probe(o).neckAt(u); return { cx: p[0] - 10, cy: p[1], z: 4.2 }; };
  const ECU0 = ecuOn(Object.assign({}, REST, { bumps: [{ u: 0.42, r: 40 }] }), 0.42);
  function camAt(t) {
    if (t < B(1, 3)) return camLerp(ECU0, NECK, ss(seg(t, B(1, 1) + 0.25, B(1, 3))));
    if (t < B(5)) return NECK;
    if (t < B(9)) return MID;
    if (t < B(14)) return BODY;
    if (t < Y.turn) return NECK;
    if (t < Y.down5[1]) { // tilt down with the bump going the wrong way
      const k = ss(seg(t, Y.turn, Y.down5[1]));
      return { cx: lerp(NECK.cx, X0 - 20, k), cy: lerp(NECK.cy, GR - 420, k), z: 1.7 };
    }
    if (t < B(20)) return MID.cx ? { cx: 470, cy: 1130, z: 1.15 } : MID;
    if (t < Y.tick) return WIDE;
    if (t < Y.push[0]) return camLerp(WIDE, { cx: CHIN0[0] - 40, cy: CHIN0[1] + 260, z: 1.55 }, ss(seg(t, Y.tick, Y.eyeCam)));
    const end = ecuOn(twigs(B(26) - 0.01), twigs(B(26) - 0.01).bumps[0].u);
    return camLerp({ cx: CHIN0[0] - 40, cy: CHIN0[1] + 260, z: 1.55 }, end, eo(seg(t, Y.push[0], Y.push[0] + 0.35)));
  }
  function shake(t) {
    let a = 0;
    for (const tp of [Y.pop6]) a += 26 * pulse(t, tp, 0.12);
    for (const tp of [Y.clonk]) a += 14 * pulse(t, tp, 0.15);
    for (const tp of [Y.crash, Y.flump]) a += 16 * pulse(t, tp, 0.15);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      const TH = typeof process !== 'undefined' && process.env.THUMB;
      const c = TH ? { cx: HEAD0[0] - 120, cy: HEAD0[1] + 170, z: 1.45 } : camAt(t), sh = TH ? [0, 0] : shake(t);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, t));
      ctx.restore();
      if (TH) { G.text(ctx, 'HIC!', G.W / 2, 330, { size: 260, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', stroke: '#5B2E10', strokeW: 18 }); return; }
      // Glow Films mark, small, the first 20 frames only
      if (t < 21 / 24) G.text(ctx, 'Glow Films', 80, 300, { size: 64, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: 1 - seg(t, 14 / 24, 21 / 24), stroke: '#5B2E10', strokeW: 9 });
      // title in the night sky, then Subscribe, both gone by 25:2
      if (t >= Y.title && t < Y.eyeOpen) {
        const a = 1 - seg(t, Y.tick, Y.eyeOpen), k = seg(t, Y.title, Y.title + 0.15), bounce = 1 + 0.25 * Math.sin(Math.PI * k) * (k < 1 ? 1 : 0);
        ctx.save(); ctx.translate(G.W / 2 - 40, 400); ctx.scale(bounce, bounce);
        G.text(ctx, 'HIC!', 0, 0, { size: 210, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', alpha: a, stroke: '#2A2457', strokeW: 14 });
        ctx.restore();
        if (t >= Y.snore) G.text(ctx, 'Subscribe for more', G.W / 2 - 40, 545, { size: 58, fam: 'Caveat', weight: '700', color: '#FFF8E6', align: 'center', baseline: 'middle', alpha: a * seg(t, Y.snore, Y.snore + 0.3), stroke: '#2A2457', strokeW: 8 });
      }
    },
  });
  globalThis.HIC = { twigs, camAt, probe };
})();
