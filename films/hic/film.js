// HIC! (v2): the picture. One bright world (set.js), the state of everything at time t, framed by a few shots.
// Every time comes from score.js, so music and picture share one clock. His face carries the comedy:
// no nightcap, no falling leaves, no night (owner's review of v1).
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
  const PUD = { x: 830, y: 1750 };                  // the puddle (scare only)
  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probe = (o) => Ch.twigs(scratch, Object.assign({}, o, { shadow: false }));

  // ---------------- Twigs at time t ----------------
  const REST = { x: X0, y: GR, s: 1, eyes: 'closed', lid: 1, mouth: 'snore', cap: 'off', bumps: [], lean: 0.2, headRot: 0.3 };
  const KNOTU = 0.5;
  function twigs(t) {
    const o = Object.assign({}, REST, { bumps: [] });
    const pops = [];
    const stretch = (tp) => pops.push(tp);
    // ---- HOOK ----
    if (t < B(3)) {
      if (t < Y.pop1) {
        const k = ratchet(t, Y.climb1[0], Y.climb1[1], 4);
        o.bumps.push({ u: lerp(0.42, 0.9, k), r: 42 });
        if (t >= Y.climb1[1]) { o.cheeks = seg(t, Y.climb1[1], Y.climb1[1] + 0.15); if (inR(t, B(1, 3) + 0.2, B(1, 3) + 0.32)) o.eyes = 'normal', o.lid = 0.15; }
      } else {
        stretch(Y.pop1);
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop1, Y.pop1 + 0.12)) });
        o.headRot = lerp(-0.3, 0.0, ss(seg(t, Y.pop1, Y.capNose)));
        o.eyes = 'wide'; o.mouth = 'hic'; o.brows = 'up'; o.earsUp = 1;
        if (t >= Y.capNose) { o.mouth = 'o'; }                                       // 2:1 frozen, eyes huge
        if (t >= B(2, 2)) { o.eyes = 'normal'; o.mouth = 'flat'; o.earsUp = 0.3; o.brows = 'neutral'; o.look = t < B(2, 2) + BT / 2 ? -1 : 1; }   // who did that?
        if (t >= B(2, 3)) { o.look = 0; o.mouth = 'smile'; o.cheeks = 0; o.brows = 'up'; o.earsUp = 0; }   // sheepish smile to us
        if (t >= Y.blow) { o.eyes = 'normal'; o.lid = lerp(1, 0.3, seg(t, Y.blow, B(3))); o.mouth = 'o'; o.headRot = lerp(0, REST.headRot, ss(seg(t, Y.blow + 0.1, B(3) + 0.2))); }   // yawn
      }
      return finish(o, pops, t);
    }
    // ---- PLAIN HICCUP ----
    if (t < B(5)) {
      o.headRot = REST.headRot;
      if (t < Y.pop2) {
        const a = Y.climb2[0], b = Y.climb2[1];
        if (t >= a) { const k = ratchet(t, a, b, 6); o.bumps.push({ u: lerp(0.02, 0.9, k), r: 40 }); o.bellyBump = 1 - seg(t, a, a + 0.2); }
        else if (t >= a - 0.25) o.bellyBump = seg(t, a - 0.25, a);
        if (t >= Y.eye2) { o.eyes = 'normal'; o.lid = 0.5; o.lookY = lerp(1, -0.6, seg(t, Y.eye2, b)); o.look = 0.3; o.brows = 'sad'; o.mouth = 'flat'; }
        if (t >= b) { o.cheeks = seg(t, b, b + 0.15); o.lid = 1; o.eyes = 'wide'; o.lookY = -0.2; }
      } else {
        stretch(Y.pop2);
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop2, Y.pop2 + 0.12)) });
        o.headRot = lerp(-0.3, 0.1, ss(seg(t, Y.pop2, Y.pop2 + 0.4)));
        o.eyes = 'wide'; o.mouth = 'hic'; o.earsUp = pulse(t, Y.pop2, 0.4);
        if (t >= Y.pop2 + 0.25) { o.eyes = 'narrow'; o.lid = 0.5; o.mouth = 'frown'; o.brows = 'angry'; o.look = 0; }
        if (t >= Y.idea) { o.eyes = 'normal'; o.lid = 1; o.lookY = 1; o.look = -0.2; o.brows = 'up'; o.mouth = 'smile'; }
      }
      return finish(o, pops, t);
    }
    // ---- THE KNOT ----
    if (t < B(9)) {
      o.headRot = 0.1; o.eyes = 'narrow'; o.lid = 0.9; o.mouth = 'grit'; o.brows = 'angry';
      const kt = ss(seg(t, Y.tie[0], Y.tie[1]));
      o.knot = t < Y.trip[0] ? kt : 1 - eo(seg(t, Y.trip[0], Y.trip[0] + 2 * F));
      o.knotU = KNOTU;
      if (t < Y.tie[1]) o.headRot = 0.1 + 0.5 * Math.sin(kt * Math.PI * 2);
      if (t >= Y.smug) { o.eyes = 'happy'; o.mouth = 'smile'; o.brows = 'neutral'; }
      const Q = [Y.q1, Y.q2, Y.q3], stop = [KNOTU - 0.07, KNOTU - 0.15, KNOTU - 0.23];
      let arrived = 0;
      Q.forEach(([a, b], i) => {
        if (t < a || t >= Y.swell[0] + 0.3) return;
        const k = ratchet(t, a, b, 3);
        const fade = 1 - seg(t, Y.swell[0], Y.swell[0] + 0.3);
        o.bumps.push({ u: lerp(0.02, stop[i], k), r: 34 * fade, spread: 0.05 });
        if (t >= b) arrived++;
      });
      if (arrived >= 1) { o.eyes = 'normal'; o.lid = 0.45; o.mouth = 'flat'; o.brows = 'neutral'; o.lookY = 1; }
      if (arrived >= 2) { o.lid = 0.85; o.brows = 'sad'; }
      if (arrived >= 3) { o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.mouth = 'o'; o.lookY = 0; }
      if (t >= Y.swell[0] && t < Y.trip[0]) {
        o.swell = 48 * eo(seg(t, Y.swell[0], Y.swell[1])); o.eyes = 'wide'; o.cheeks = 1; o.mouth = 'grit'; o.flush = 0.6 * seg(t, Y.swell[0], Y.swell[1]); o.shake = 2 + 3 * seg(t, Y.swell[0], Y.swell[1]);
        if (t >= Y.creak) o.shake = 1, o.swell += Math.sin(t * 40) * 2;
      }
      if (t >= Y.trip[0]) {
        Y.trip.forEach(stretch);
        o.eyes = 'closed'; o.mouth = 'grit'; o.brows = 'angry';
        // each hiccup throws the head into the trunk: bonk, bonk, bonk
        const hit = Y.trip.reduce((s, tp) => s + Math.max(0, 1 - Math.abs(t - tp - 0.04) / 0.09), 0);
        o.lean = 0.2 + 0.36 * Math.min(1, hit); o.headRot = 0.1 + 0.3 * Math.min(1, hit);
        if (t >= Y.leaf1) { // 8:3 neck twangs like a struck spring
          const d = t - Y.leaf1; o.bend = 0.12 + 0.5 * Math.exp(-d * 4) * Math.sin(d * 30); o.eyes = 'dizzy'; o.mouth = 'flat'; o.brows = 'neutral'; o.lean = 0.2;
        }
        if (t >= Y.flump) { // 8:4 the bump has moved to his head
          o.bend = 0.12; o.lump = t < B(9) + 0.1 ? eo(seg(t, Y.flump, Y.flump + 0.1)) : 1;
          o.eyes = 'normal'; o.lookY = -1; o.look = 0; o.brows = 'up'; o.mouth = 'o';
          if (t >= Y.flump + 0.5) { o.lookY = lerp(-1, 0, seg(t, Y.flump + 0.5, B(9))); o.mouth = 'frown'; o.cheeks = 0.5; o.brows = 'sad'; }
        }
      }
      return finish(o, pops, t);
    }
    // ---- THE SCARE (the puddle) ----
    if (t < B(14)) {
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 1; o.mouth = 'frown'; o.brows = 'sad';
      if (t < B(9) + 0.25) { o.lump = 1 - seg(t, B(9), B(9) + 0.25); }
      const BEND = { lean: 1.4, headRot: -0.55, tipBend: 1.2 };                     // head down over the puddle
      const bendK = t < Y.peek ? 0 : t < Y.scribble[0] ? ss(seg(t, Y.peek, Y.peek + 0.3)) : t < Y.check ? 1 - ss(seg(t, Y.scribble[0], Y.scribble[0] + 0.25)) : ss(seg(t, Y.check, Y.check + 0.25));
      if (t < Y.rocket) { o.lean = lerp(0.2, BEND.lean, bendK); o.headRot = lerp(0.1, BEND.headRot, bendK); o.tipBend = BEND.tipBend * bendK; }
      if (t >= Y.peek && t < Y.scribble[0]) { o.mouth = 'smile'; o.brows = 'neutral'; o.lookY = 1; o.look = 0.3; }
      if (t >= Y.scribble[0]) { o.brows = 'up'; o.mouth = 'smile'; }
      if (t >= Y.scribble[0] + 0.15) { o.eyes = 'narrow'; o.brows = 'angry'; o.mouth = 'grit'; o.look = 0; o.lookY = 0; }            // try one: still cute
      if (t >= B(9, 4)) { o.mouth = 'scary'; o.eyes = 'narrow'; o.lid = 0.7; o.shake = 1.5; }                                         // try two
      if (t >= Y.show) { o.mouth = 'scary'; o.eyes = 'pin'; o.brows = 'angry'; o.shake = 2.5; o.earsUp = 0.6; }                     // the real one, to camera
      if (t >= Y.check) { o.lookY = 1; o.look = 0.4; }
      if (t >= Y.take) { o.eyes = 'pin'; o.mouth = 'o'; o.brows = 'up'; o.earsUp = 1; o.sy = 1 + 0.08 * pulse(t, Y.take, 0.25); o.shake = 3; }
      if (t >= Y.rocket && t < Y.crash) { o.y = GR - 2600 * ei(seg(t, Y.rocket, Y.rocket + 0.35)); o.sy = 1.15; o.lean = 0.2; o.headRot = 0.1; o.eyes = 'pin'; o.mouth = 'o'; }
      if (t >= Y.crash) {
        const k = seg(t, Y.crash - 0.12, Y.crash);
        o.y = t < Y.crash ? lerp(GR - 1800, GR, k * k) : GR;
        o.zig = 1; o.neckSquash = 0.66; o.lean = 0.12; o.headRot = 0.1; o.eyes = 'dizzy'; o.mouth = 'o'; o.brows = 'neutral'; o.earsUp = 0;
        o.sy = 1 - 0.18 * pulse(t, Y.crash, 0.2);
        if (t >= Y.dazed) { o.eyes = inR(t, Y.dazed + 0.3, Y.dazed + 0.38) ? 'closed' : 'normal'; o.lid = 0.6; o.mouth = 'flat'; }
        if (t >= Y.climb4[0] && t < Y.pop4) {
          const k4 = ratchet(t, Y.climb4[0], Y.climb4[1], 5); o.bumps.push({ u: lerp(0.05, 0.9, k4), r: 34 });
          o.lookY = lerp(1, -0.2, k4); o.brows = 'sad';
          if (t >= Y.climb4[1]) o.cheeks = 1;
        }
        if (t >= Y.pop4) {
          stretch(Y.pop4); o.zig = lerp(1, 0.5, eo(seg(t, Y.pop4, Y.pop4 + 0.12))); o.neckSquash = lerp(0.66, 0.83, eo(seg(t, Y.pop4, Y.pop4 + 0.12)));
          o.mouth = 'hic'; o.eyes = 'wide';
          o.y = GR - 60 * Math.sin(Math.PI * seg(t, Y.pop4, Y.pop4 + 0.3));
          const a = Y.pop4 + 0.1;
          if (t >= a && t < Y.pop4b) { const k5 = ratchet(t, a, Y.pop4b - 0.1, 3); o.bumps.push({ u: lerp(0.1, 0.92, k5), r: 30 }); o.lookY = 0.8; o.look = -0.3; o.brows = 'angry'; o.eyes = 'narrow'; o.lid = 0.7; o.mouth = 'frown'; }
        }
        if (t >= Y.pop4b) {
          stretch(Y.pop4b); o.zig = lerp(0.5, 0, eo(seg(t, Y.pop4b, Y.pop4b + 0.15))); o.neckSquash = lerp(0.83, 1, eo(seg(t, Y.pop4b, Y.pop4b + 0.15)));
          o.y = GR - 90 * Math.sin(Math.PI * seg(t, Y.pop4b, Y.pop4b + 0.35)); o.eyes = 'wide'; o.mouth = 'hic';
          if (t >= Y.pop4b + 0.3) { o.eyes = 'narrow'; o.lid = 0.55; o.brows = 'angry'; o.mouth = 'frown'; o.look = 0; o.lookY = 0; }
        }
      }
      return finish(o, pops, t);
    }
    // ---- THE PLUG (holding his breath) ----
    if (t < B(20)) {
      o.headRot = 0.1; o.eyes = 'narrow'; o.lid = 0.55; o.brows = 'angry'; o.mouth = 'flat'; o.look = 0; o.lookY = 0;
      if (t >= Y.catch - 0.15) { o.mouth = 'o'; o.cheeks = 0.3; o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.sy = 1 + 0.05 * seg(t, Y.catch - 0.15, Y.catch); }   // huge gulp of air
      if (t >= Y.catch) { o.mouth = 'clamp'; o.cheeks = 1; o.eyes = 'narrow'; o.lid = 0.55; o.brows = 'neutral'; o.sy = 1; }
      if (t >= B(14, 3)) { o.brows = 'up'; o.lid = 0.5; }                 // smug
      if (t >= Y.climb5[0]) {
        o.eyes = 'normal'; o.lid = 0.7; o.brows = 'neutral';
        if (t < Y.turn) {
          const k = ratchet(t, Y.climb5[0], Y.climb5[1], 8); o.bumps.push({ u: lerp(0.02, 0.93, k), r: 40 }); o.lookY = lerp(1, 0.4, k); o.look = 0;
          o.flush = 0.25 * k;
          if (t >= Y.boing) { o.cheeks = 1.7 + 0.12 * Math.sin(t * 50); o.bumps[0].u = 0.93 + 0.012 * Math.sin(t * 60); o.brows = 'up'; o.eyes = 'wide'; o.lid = 1; o.sy = 1 + 0.05 * pulse(t, Y.boing, 0.25); }
          if (t >= Y.boing + BT) { o.eyes = 'normal'; o.brows = Math.floor(t * 8) % 2 ? 'up' : 'neutral'; o.flush = 0.35; }   // proud eyebrow wiggle
        } else if (t < Y.pomp) {
          const k = ratchet(t, Y.down5[0], Y.down5[1], 6);
          o.cheeks = lerp(1.7, 1, seg(t, Y.turn, Y.turn + 0.3)); o.eyes = 'wide'; o.brows = 'sad'; o.lookY = 1; o.look = lerp(0, -1, k); o.flush = 0.4;
          if (k < 0.82) o.bumps.push({ u: lerp(0.93, 0.0, k / 0.82), r: 40 });
          else o.rumpBump = (k - 0.82) / 0.18;
          if (t >= Y.down5[1]) { o.rumpBump = 1; o.tailUp = 0.35 * seg(t, Y.down5[1], Y.pomp); o.shake = 1.5; }
        }
      }
      if (t >= Y.pomp) {
        const k = seg(t, Y.pomp, Y.pomp + 0.3);
        o.rumpBump = 1 - eo(seg(t, Y.pomp, Y.pomp + 0.06)); o.tailUp = 1; o.rot = -0.07 * Math.sin(Math.PI * k); o.y = GR - 40 * Math.sin(Math.PI * k);
        o.eyes = 'pin'; o.brows = 'up'; o.cheeks = 1; o.mouth = 'clamp'; o.earsUp = 1; o.flush = 0.4;
        if (t >= Y.lookBack) { o.eyes = 'normal'; o.lid = 1; o.look = -1; o.lookY = 0.6; o.brows = 'sad'; o.earsUp = 0; }
        if (t >= Y.lookCam) { o.look = 0; o.lookY = 0; o.lid = 0.55; o.eyes = 'narrow'; o.brows = 'neutral'; }
      }
      if (t >= Y.ping[0]) {
        // ping-pong: top hit (cheeks) / bottom hit (tail + hop), faster and faster; he gets redder
        const P = Y.pings; let i = 0; while (i < P.length - 1 && t >= P[i + 1]) i++;
        const top = i % 2 === 0, k = seg(t, P[i], P[i + 1] ?? Y.ping[1]);
        o.eyes = 'wide'; o.brows = 'up'; o.tailUp = 1; o.mouth = 'clamp'; o.look = 0; o.lookY = 0;
        o.flush = lerp(0.45, 1, seg(t, Y.ping[0], Y.ping[1]));
        if (t < Y.ping[1]) {
          const u = top ? lerp(0.93, 0.05, k) : lerp(0.05, 0.93, k);
          o.bumps.push({ u, r: 34 });
          const hitTop = pulse(t, P[i], 0.12) * (top ? 1 : 0), hitBot = pulse(t, P[i], 0.12) * (top ? 0 : 1);
          o.cheeks = 1 + 0.9 * hitTop + 0.3 * seg(t, Y.ping[0], Y.ping[1]); o.y = GR - 30 * hitBot; o.rot = -0.05 * hitBot; o.rumpBump = 0.7 * hitBot;
          o.shake = t > B(19) ? 4 : 0; o.blur = t > B(19, 3) ? 1 : 0;
        } else { o.eyes = 'pin'; o.sweat = 1; o.cheeks = 1.4; o.tailUp = 1; o.flush = 1; }
      }
      return finish(o, pops, t);
    }
    // ---- THE GIANT ----
    if (t < B(24)) {
      o.mouth = 'o'; o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.headRot = 0; o.look = 0; o.lookY = 0;
      if (t < Y.pop6) {
        if (t < Y.climb6[0] + 0.3) { o.cheeks = lerp(1.4, 0, seg(t, Y.climb6[0], Y.climb6[0] + 0.15)); o.flush = lerp(1, 0, seg(t, Y.climb6[0], Y.climb6[0] + 0.3)); }   // PAAH
        const k = ratchet(t, Y.climb6[0], Y.climb6[1], 6);
        o.bellyBump = t < Y.climb6[0] + 0.5 ? 2 * seg(t, Y.climb6[0] + 0.2, Y.climb6[0] + 0.5) : 0;
        if (t >= Y.climb6[0] + 0.5) o.bumps.push({ u: lerp(0.02, 0.84, k), r: 74, spread: 0.075 });
        if (t >= B(20, 2)) { o.lookY = lerp(1, -0.4, k); o.look = 0; o.mouth = 'frown'; o.brows = 'sad'; o.headRot = 0.12 * Math.sin((t - Y.climb6[0]) * 7); }   // shaking "no"
        if (t >= Y.hush[0]) { o.headRot = 0; o.cheeks = 1.7; o.mouth = 'clamp'; o.look = 0; o.lookY = 0; o.lid = 1; o.eyes = 'wide'; o.flush = 0.5; o.shake = 1.2; }
      } else {
        stretch(Y.pop6);
        o.bumps.push({ u: lerp(0.84, 1, seg(t, Y.pop6 - 3 * F, Y.pop6)), r: 74 * (1 - seg(t, Y.pop6, Y.pop6 + 0.1)), spread: 0.075 });
        o.mouth = 'hic'; o.cheeks = 0; o.eyes = 'closed'; o.earsUp = -0.6; o.headRot = lerp(-0.85, -0.2, ss(seg(t, Y.pop6, Y.pop6 + 0.8)));
        if (t >= Y.clonk) { o.eyes = 'normal'; o.lid = 1; o.mouth = 'o'; o.earsUp = 0; o.lookY = -0.8; o.look = 0.6; o.brows = 'up'; }   // winces at the CLONK
        if (t >= Y.night + 0.2) { o.eyes = 'wide'; o.look = 0; o.lookY = 0; o.mouth = 'flat'; o.brows = 'sad'; }   // guilty
        if (t >= Y.stars[0] + BT) { o.eyes = 'normal'; o.mouth = 'grin'; o.brows = 'neutral'; }                    // small grin to us
      }
      return finish(o, pops, t);
    }
    // ---- BUTTON ----
    o.eyes = 'normal'; o.lid = 0.6; o.mouth = 'smile'; o.headRot = 0.0;
    if (t >= Y.moon[0]) { o.lookY = 0.6; o.look = 0.5; }
    if (t >= Y.snore) { o.headRot = lerp(0, REST.headRot, ss(seg(t, Y.snore, Y.snore + 0.4))); o.eyes = 'closed'; o.mouth = 'snore'; }
    if (t >= Y.tick) { const k = ratchet(t, Y.tick, B(26), 6); o.bumps.push({ u: lerp(0.2, 0.47, k), r: 24 + 12 * seg(t, Y.tick, Y.eyeCam) }); }
    if (t >= Y.eyeOpen) { o.eyes = 'normal'; o.lid = 0.45; o.look = 0.6; o.lookY = 0.6; o.mouth = 'flat'; }
    if (t >= Y.eyeCam) { o.look = 0; o.lookY = 0; o.brows = 'sad'; }
    return finish(o, pops, t);
  }
  function finish(o, pops, t) {
    let k = 0; for (const tp of pops) k += popK(t, tp);
    o.neckSquash = (o.neckSquash ?? 1) * (1 + k);
    if (k < 0) o.headRot = (o.headRot ?? 0) + k * 2;
    return o;
  }

  // ---------------- props and world at time t ----------------
  const restA = probe(REST), HEAD0 = restA.head, CHIN0 = restA.mouth;
  // his cloud pillow: under his chin while he sleeps; bursts into a fluffy collar at the first pop
  function cloudAt(t) {
    const base = { x: HEAD0[0] + 30, y: HEAD0[1] + 200, s: 1.0 };
    if (t < B(5)) {
      let split = 0;
      if (t >= Y.pop1 && t < B(3)) split = eo(seg(t, Y.pop1, Y.pop1 + 0.1)) * (1 - ss(seg(t, Y.blow, B(3))));
      if (t >= Y.pop2) split = eo(seg(t, Y.pop2, Y.pop2 + 0.1));
      const a = t >= Y.pop2 ? 1 - seg(t, Y.pop2 + 0.4, B(5)) : 1;
      return Object.assign(base, { split, a, squash: 0.06 * Math.sin(t * 2) });
    }
    if (t >= Y.moon[0]) { // the pink sunset cloud drifts over and parks under his chin again
      const k = eo(seg(t, Y.moon[0], Y.moon[1]));
      return Object.assign(base, { x: lerp(base.x + 700, base.x, k), split: 0, a: 1, tint: 1, squash: 0.06 * Math.sin(t * 2) });
    }
    return null;
  }
  const SUN = { x: 800, y: 320 };
  function sunAt(t) {
    if (t < Y.clonk) return { x: SUN.x, y: SUN.y, face: 'sleepy' };
    if (t >= Y.night) return null;
    const k = seg(t, Y.clonk, Y.night);
    return { x: SUN.x + 140 * k, y: SUN.y + 1500 * k * k, face: 'ow', squash: 0.35 * (1 - k), rot: k * 4 };
  }

  function drawWorld(ctx, t) {
    const sunset = t >= Y.night ? 1 : 0;
    const o = twigs(t);
    const A = probe(o);
    Set.sky(ctx, { sunset, sun: sunAt(t) });
    Set.land(ctx, { sunset });
    const treeHit = Y.trip.reduce((s, tp) => s + pulse(t, tp + 0.04, 0.15), 0);
    Set.tree(ctx, { sunset, treeShake: 7 * treeHit });
    // the puddle: there from 9:2 until he lands in it at 12:1
    if (t >= B(9) && t < Y.crash) {
      Set.puddle(ctx, PUD.x, PUD.y, (c) => {
        // the reflection: his own face, upside down, as big as his head
        if (!(t >= Y.peek && t < Y.rocket)) return;
        const mon = t >= Y.take;   // the reflection is the monster
        const ro = mon ? { eyes: 'pin', mouth: 'scary', brows: 'angry', earsUp: 0.6 } : { eyes: o.eyes, lid: o.lid, mouth: o.mouth === 'scary' ? 'scary' : o.mouth, brows: o.brows, look: o.look, lookY: -(o.lookY ?? 0), cheeks: o.cheeks };
        c.save(); c.translate(PUD.x, PUD.y); c.scale(1, -0.6); Ch.twigsHead(c, ro, 0, -30, 0.92 + (mon ? 0.12 * pulse(t, Y.take, 0.3) : 0)); c.restore();
      });
    }
    if (inR(t, Y.rocket, Y.crash)) { // one ripple ring settles on the puddle
      const k = seg(t, Y.rocket + 0.2, Y.crash - 0.3); ctx.save(); ctx.globalAlpha = 0.7 * (1 - k); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(PUD.x, PUD.y, 40 + 100 * k, 10 + 26 * k, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
    }
    if (inR(t, Y.crash, Y.crash + 0.4)) { // splash: the puddle is gone for good
      const k = seg(t, Y.crash, Y.crash + 0.4);
      ctx.save(); ctx.globalAlpha = 1 - k;
      for (let i = 0; i < 9; i++) { const a = -Math.PI + (i / 8) * Math.PI; G.ellipse(ctx, X0 + Math.cos(a) * (60 + 260 * k), GR - 20 + Math.sin(a) * (40 + 220 * k) + 300 * k * k, 18, 24, { fill: '#7CCBF0', lw: 4, seed: 1030 + i, stroke: '#22150F' }); }
      ctx.restore();
    }
    // the cloud pillow (behind his head; in front of the neck when it bursts into a collar)
    const cloud = cloudAt(t);
    if (cloud && !cloud.split) Set.cloud(ctx, cloud);
    // Twigs (with ghost copies when he's a blur)
    if (o.blur) { for (const [dx, a] of [[-22, 0.25], [22, 0.25], [-44, 0.12]]) { ctx.save(); ctx.globalAlpha = a; ctx.translate(dx, 0); Ch.twigs(ctx, Object.assign({}, o, { shadow: false })); ctx.restore(); } }
    const hide = t >= Y.rocket + 0.32 && t < Y.crash - 0.12;
    if (!hide) Ch.twigs(ctx, o);
    if (cloud && cloud.split) Set.cloud(ctx, cloud);
    // the giant HIIIC: three thick white rings in a straight line from his mouth to the sun
    if (inR(t, Y.pop6, Y.clonk + 0.15)) {
      for (let i = 0; i < 3; i++) {
        const k = seg(t, Y.pop6 + i * 2 * F, Y.pop6 + i * 2 * F + 5 * F);
        if (k <= 0 || (k >= 1 && t > Y.clonk)) continue;
        const p = mix(A.mouth, [SUN.x - 40, SUN.y + 40], eo(k)), r = 60 + 70 * k;
        const ang = Math.atan2(SUN.y - A.mouth[1], SUN.x - A.mouth[0]);
        ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(ang + Math.PI / 2);
        ctx.lineWidth = 40; ctx.strokeStyle = '#22150F'; ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.42, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.lineWidth = 28; ctx.strokeStyle = '#FFFFFF'; ctx.stroke();
        ctx.restore();
      }
    }
    if (t >= Y.clonk && t < Y.clonk + 0.2) for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; G.line(ctx, [[SUN.x - 40 + Math.cos(a) * 80, SUN.y + 40 + Math.sin(a) * 80], [SUN.x - 40 + Math.cos(a) * 160, SUN.y + 40 + Math.sin(a) * 160]], { lw: 10, color: '#FFF3B0', seed: 935 + i }); }
    // hiccup burst lines at every pop
    for (const tp of [Y.pop1, Y.pop2, ...Y.trip, Y.pop4, Y.pop4b, Y.pop6]) {
      if (!inR(t, tp, tp + 0.2)) continue;
      const k = seg(t, tp, tp + 0.2), c = A.mouth, big = tp === Y.pop6 ? 2 : 1;
      ctx.save(); ctx.globalAlpha = 1 - k;
      for (let i = 0; i < 7; i++) { const a = -0.3 + i * 0.6; G.line(ctx, [[c[0] + Math.cos(a) * (60 + 60 * k) * big, c[1] + Math.sin(a) * (60 + 60 * k) * big], [c[0] + Math.cos(a) * (100 + 90 * k) * big, c[1] + Math.sin(a) * (100 + 90 * k) * big]], { lw: 8, color: '#22150F', seed: 1000 + i }); }
      ctx.restore();
    }
    // bonk stars on the trunk
    for (const tp of Y.trip) if (inR(t, tp + 0.04, tp + 0.3)) { const k = seg(t, tp + 0.04, tp + 0.3); for (let i = 0; i < 3; i++) { const a = -1.2 + i * 1.2; G.star(ctx, A.head[0] + 120 + Math.cos(a) * 90 * (0.5 + k), A.head[1] - 40 + Math.sin(a) * 90 * (0.5 + k), 22, { fill: '#FFE04A', seed: 1020 + i }); } }
    // the bottom POMP: a puff behind
    for (const tp of [Y.pomp, ...Y.pings.filter((_, i) => i % 2 === 1)]) {
      if (!inR(t, tp, tp + 0.3)) continue;
      const k = seg(t, tp, tp + 0.3), r = A.rump;
      ctx.save(); ctx.globalAlpha = 0.85 * (1 - k);
      for (let i = 0; i < 4; i++) G.ellipse(ctx, r[0] - 40 - 80 * k - i * 18, r[1] - 20 + (i - 1.5) * 26, 22 + 30 * k, 18 + 24 * k, { fill: '#FFFFFF', lw: 4, seed: 1010 + i, stroke: '#22150F' });
      ctx.restore();
    }
    return { A, o };
  }

  // ---------------- the shots ----------------
  const NECK = { cx: HEAD0[0] - 30, cy: HEAD0[1] + 300, z: 1.6 };
  const BODY = { cx: 560, cy: 1180, z: 1.15 };
  const MID = { cx: 640, cy: 1040, z: 1.42 };
  const WIDE = { cx: 600, cy: 1010, z: 0.95 };
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const ecuOn = (o, u) => { const p = probe(o).neckAt(u); return { cx: p[0] - 10, cy: p[1], z: 4.0 }; };
  const ECU0 = ecuOn(Object.assign({}, REST, { bumps: [{ u: 0.42, r: 42 }] }), 0.42);
  function camAt(t) {
    if (t < B(1, 3)) return camLerp(ECU0, NECK, ss(seg(t, B(1, 1) + 0.25, B(1, 3))));
    if (t < B(5)) return NECK;
    if (t < B(9)) return MID;
    if (t < B(14)) {
      // the monster face: push in until his face fills a third of the frame, then back out to see the puddle
      const FACE = { cx: probe(twigs(Y.show + 0.2)).head[0], cy: probe(twigs(Y.show + 0.2)).head[1] + 60, z: 2.3 };
      if (t >= Y.show - 0.08 && t < Y.check) return camLerp(BODY, FACE, eo(seg(t, Y.show - 0.08, Y.show + 0.08)));
      if (t >= Y.check && t < Y.check + 0.3) return camLerp(FACE, BODY, ss(seg(t, Y.check, Y.check + 0.2)));
      return BODY;
    }
    if (t < Y.turn) return NECK;
    if (t < Y.down5[1]) { // tilt down with the bump going the wrong way
      const k = ss(seg(t, Y.turn, Y.down5[1]));
      return { cx: lerp(NECK.cx, X0 - 20, k), cy: lerp(NECK.cy, GR - 380, k), z: 1.6 };
    }
    if (t < B(20)) return { cx: 470, cy: 1130, z: 1.15 };
    if (t < Y.moon[0]) return WIDE;
    if (t < Y.push[0]) return camLerp(WIDE, { cx: CHIN0[0] - 40, cy: CHIN0[1] + 260, z: 1.45 }, ss(seg(t, Y.tick, Y.eyeCam)));
    const end = ecuOn(twigs(B(26) - 0.01), twigs(B(26) - 0.01).bumps[0].u);
    return camLerp({ cx: CHIN0[0] - 40, cy: CHIN0[1] + 260, z: 1.45 }, end, eo(seg(t, Y.push[0], Y.push[0] + 0.35)));
  }
  function shake(t) {
    let a = 0;
    for (const tp of [Y.pop6]) a += 26 * pulse(t, tp, 0.12);
    for (const tp of [Y.clonk]) a += 14 * pulse(t, tp, 0.15);
    for (const tp of [Y.crash]) a += 16 * pulse(t, tp, 0.15);
    for (const tp of Y.trip) a += 6 * pulse(t, tp + 0.04, 0.1);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      const TH = typeof process !== 'undefined' && process.env.THUMB;
      const c = TH ? { cx: HEAD0[0] - 60, cy: HEAD0[1] + 170, z: 1.3 } : camAt(t), sh = TH ? [0, 0] : shake(t);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, t));
      ctx.restore();
      if (TH) { G.text(ctx, 'HIC!', G.W / 2, 300, { size: 260, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18 }); return; }
      // Glow Films mark, small, the first 20 frames only
      if (t < 21 / 24) G.text(ctx, 'Glow Films', 80, 300, { size: 64, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: 1 - seg(t, 14 / 24, 21 / 24), stroke: '#22150F', strokeW: 9 });
      // title in the empty sky where the sun was, then Subscribe; both gone by 25:2
      if (t >= Y.title && t < Y.eyeOpen) {
        const a = 1 - seg(t, Y.tick, Y.eyeOpen), k = seg(t, Y.title, Y.title + 0.15), bounce = 1 + 0.25 * Math.sin(Math.PI * k) * (k < 1 ? 1 : 0);
        ctx.save(); ctx.translate(G.W / 2 + 60, 380); ctx.scale(bounce, bounce);
        G.text(ctx, 'HIC!', 0, 0, { size: 210, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', alpha: a, stroke: '#22150F', strokeW: 14 });
        ctx.restore();
        if (t >= Y.snore) G.text(ctx, 'Subscribe for more', G.W / 2 + 60, 525, { size: 58, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: a * seg(t, Y.snore, Y.snore + 0.3), stroke: '#22150F', strokeW: 8 });
      }
    },
  });
  globalThis.HIC = { twigs, camAt, probe };
})();
