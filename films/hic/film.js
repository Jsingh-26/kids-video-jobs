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
    const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probe = (o) => Ch.twigs(scratch, Object.assign({}, o, { shadow: false }));

  // ---------------- Twigs at time t ----------------
  const REST = { x: X0, y: GR, s: 1, eyes: 'normal', lid: 1, mouth: 'smile', cap: 'off', bumps: [], lean: 0.2, headRot: 0 };
  const SLEEP_ROT = 0.3;
  const KNOTU = 0.5;
  // after the uncork: the long neck springs back down like a slinky (squash, overshoot, settle); big eyes, ears droop
  function slinky(t) {
    const d = t - Y.slinky;
    return { neckLen: 390 + 290 * Math.exp(-d * 5) * Math.cos(d * 12), lean: lerp(0.04, 0.2, seg(d, 0, 0.6)), bend: lerp(0.02, 0.12, seg(d, 0, 0.6)), headRot: 0.1,
      eyes: 'pop', mouth: 'o', brows: 'up', earsUp: lerp(1, -0.6, seg(d, 0, 0.3)), cheeks: 0 };
  }
  function twigs(t) {
    const o = Object.assign({}, REST, { bumps: [] });
    const pops = [];
    const stretch = (tp) => pops.push(tp);
    // ---- HOOK: a greedy leaf gulp (the cause), the lump goes DOWN, the tummy rumbles, the first HIC comes UP ----
    if (t < B(3)) {
      o.headRot = 0;
      if (t < Y.gulp) { o.mouth = 'munch'; o.cheeks = 0.9 + 0.2 * Math.abs(Math.sin(t * 16)); o.eyes = 'happy'; }
      else if (t < Y.lumpDown[0]) { o.mouth = 'o'; o.eyes = 'wide'; o.cheeks = lerp(1, 0, seg(t, Y.gulp, Y.gulp + 0.1)); o.brows = 'up'; o.earsUp = 0.6; }
      else if (t < Y.land) {
        const k = ss(seg(t, Y.lumpDown[0], Y.lumpDown[1]));
        o.leafLump = lerp(0.92, 0.02, k); o.bumps.push({ u: o.leafLump, r: 30, spread: 0.05 });
        o.mouth = 'blep'; o.eyes = 'happy'; o.brows = 'neutral';
      } else if (t < Y.rumble[0]) { o.bellyBump = 1.2 * pulse(t, Y.land, 0.35) + 0.3; o.mouth = 'smile'; o.eyes = 'happy'; }
      else if (t < Y.climb1[0]) { o.bellyBump = 0.6 + 0.6 * Math.abs(Math.sin((t - Y.rumble[0]) * 18)); o.rot = 0.025 * Math.sin((t - Y.rumble[0]) * 18); o.eyes = 'normal'; o.lookY = 1; o.brows = 'sad'; o.mouth = 'o'; }
      else if (t < Y.pop1) { const k = ratchet(t, Y.climb1[0], Y.climb1[1] - 0.04, 4); o.bumps.push({ u: lerp(0.02, 0.92, k), r: 40 }); o.eyes = 'normal'; o.cross = 0.8 * k; o.lookY = lerp(1, -0.2, k); o.brows = 'sad'; o.mouth = 'o'; o.cheeks = k > 0.9 ? 0.8 : 0; }
      else {
        stretch(Y.pop1);
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop1, Y.pop1 + 0.12)) });
        o.headRot = lerp(-0.3, 0, ss(seg(t, Y.pop1, B(3))));
        o.eyes = 'wide'; o.mouth = 'hic'; o.brows = 'up'; o.earsUp = 1;
      }
      return finish(o, pops, t);
    }
    // ---- PLAIN HICCUP: a sheepish smile, a second leaf, and HUC takes it away ----
    if (t < B(5)) {
      o.headRot = 0; o.eyes = 'normal'; o.mouth = 'smile'; o.brows = 'up'; o.cheeks = 0;
      if (t >= Y.reach) { o.lean = lerp(0.2, 0.42, ss(seg(t, Y.reach, Y.reach + 0.3))); o.headRot = lerp(0, -0.25, ss(seg(t, Y.reach, Y.reach + 0.3))); o.lookY = -0.8; o.look = 0.6; o.mouth = 'o'; o.brows = 'neutral'; }
      if (t >= Y.reach + 0.35) { o.lean = 0.3; o.headRot = 0; o.leafInMouth = 1; o.mouth = 'smile'; o.eyes = 'happy'; }
      if (t < Y.pop2) {
        const a = Y.climb2[0], b = Y.climb2[1];
        if (t >= a) { const k = ratchet(t, a, b, 6); o.bumps.push({ u: lerp(0.02, 0.9, k), r: 40 }); o.bellyBump = 1 - seg(t, a, a + 0.2); }
        else if (t >= a - 0.25) o.bellyBump = seg(t, a - 0.25, a);
        if (t >= Y.eye2) { o.eyes = 'normal'; o.lid = 1; o.lookY = lerp(1, -0.4, seg(t, Y.eye2, b)); o.look = 0.2; o.brows = 'sad'; o.mouth = 'puff'; }
        if (t >= b) { o.cheeks = seg(t, b, b + 0.15); o.eyes = 'wide'; o.lookY = -0.2; }
      } else {
        stretch(Y.pop2);
        o.leafInMouth = 0;
        o.bumps.push({ u: 0.97, r: 30 * (1 - seg(t, Y.pop2, Y.pop2 + 0.12)) });
        o.headRot = lerp(-0.3, 0.05, ss(seg(t, Y.pop2, Y.pop2 + 0.4)));
        o.eyes = 'wide'; o.mouth = 'hic'; o.earsUp = pulse(t, Y.pop2, 0.4); o.brows = 'up';
        if (t >= Y.pop2 + 0.25) { o.eyes = 'normal'; o.mouth = 'o'; o.look = 0.8; o.lookY = -0.8; o.brows = 'sad'; }   // watches the leaf fly off
        if (t >= Y.idea) { o.eyes = 'normal'; o.lookY = 1; o.look = -0.2; o.brows = 'up'; o.mouth = 'smile'; }        // looks at his neck: idea
      }
      return finish(o, pops, t);
    }
    // ---- THE KNOT (Dec 2 fix: tied on screen: stretch up, head goes round his own neck, pokes through, pulls tight) ----
    if (t < B(9)) {
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 1; o.mouth = 'smile'; o.brows = 'up'; o.knotU = KNOTU;
      const LONG = 560, [s0, s1] = Y.stretchUp, [w0, w1] = Y.wrap, [t0, t1] = Y.tie;
      if (t < s1) {                       // 1. stretches up tall, chin up, determined
        const k = ss(seg(t, s0, s1));
        o.neckLen = lerp(390, LONG, k); o.lean = lerp(0.2, 0.06, k); o.bend = lerp(0.12, 0.02, k); o.lookY = -0.7 * k; o.look = 0.2;
        o.headRot = lerp(0.1, -0.15, k); o.cheeks = 0.3 * k;
      } else if (t < t0) {                // 2. his head goes all the way round his own neck
        const k = ss(seg(t, w0, w1));
        o.neckLen = LONG; o.lean = 0.06; o.bend = 0.02; o.knot = 1; o.knotR = 120; o.loopArc = k;
        o.mouth = 'o'; o.brows = 'up'; o.eyes = 'wide'; o.look = -0.3; o.lookY = 0.5;
      } else if (t < Y.trip[0]) {         // 3. pokes back up through the loop and pulls it tight
        const k = ss(seg(t, t0, t1));
        o.knot = 1; o.loopArc = 1; o.pullUp = eo(seg(t, t0, t0 + 0.35)); o.knotR = lerp(120, 70, k); o.neckLen = lerp(LONG, 390, k);
        o.lean = lerp(0.06, 0.2, k); o.bend = lerp(0.02, 0.12, k);
        if (t < t1) { o.mouth = 'puff'; o.cheeks = 0.8; o.eyes = 'narrow'; o.lid = 0.7; o.headRot = 0.1 - 0.25 * Math.sin(Math.PI * k); }
        if (t >= Y.smug) { o.eyes = 'happy'; o.mouth = 'smile'; o.brows = 'neutral'; o.cheeks = 0; o.lid = 1; o.headRot = 0.1 + 0.08 * Math.sin((t - Y.smug) * 12) * (1 - seg(t, Y.smug, Y.smug + 0.5)); }
      }
      const Q = [Y.q1, Y.q2, Y.q3], stop = [KNOTU - 0.07, KNOTU - 0.15, KNOTU - 0.23];
      let arrived = 0;
      Q.forEach(([a, b], i) => {
        if (t < a || t >= Y.swell[0] + 0.3) return;
        const k = ratchet(t, a, b, 3);
        const fade = 1 - seg(t, Y.swell[0], Y.swell[0] + 0.3);
        o.bumps.push({ u: lerp(0.02, stop[i], k), r: 34 * fade, spread: 0.05 });
        if (t >= b) arrived++;
      });
      if (arrived >= 1) { o.eyes = 'normal'; o.lid = 1; o.mouth = 'o'; o.brows = 'up'; o.lookY = 1; o.look = 0.2; }
      if (arrived >= 2) { o.eyes = 'wide'; o.brows = 'up'; }
      if (arrived >= 3) { o.eyes = 'wide'; o.lid = 1; o.brows = 'sad'; o.mouth = 'wobble'; o.lookY = 0; o.look = 0; }
      if (t >= Y.swell[0] && t < Y.trip[0]) {
        o.swell = 48 * eo(seg(t, Y.swell[0], Y.swell[1])); o.eyes = 'wide'; o.cheeks = 1; o.mouth = 'puff'; o.flush = 0.6 * seg(t, Y.swell[0], Y.swell[1]); o.shake = 2 + 3 * seg(t, Y.swell[0], Y.swell[1]);
        if (t >= Y.creak) { o.shake = 1; o.swell += Math.sin(t * 40) * 2; o.eyes = 'pop'; }
      }
      // 4. the knot pops open like a cork: three hiccups, each one shoots his head higher
      if (t >= Y.trip[0]) {
        Y.trip.forEach(stretch);
        const H = [470, 570, 680];
        let len = 390; Y.trip.forEach((tp, i) => { if (t >= tp) len = lerp(i ? H[i - 1] : 390, H[i], eo(seg(t, tp, tp + 0.08))); });
        o.neckLen = len; o.lean = 0.04; o.bend = 0.02; o.headRot = -0.1;
        o.eyes = t >= Y.trip[2] ? 'pop' : 'wide'; o.mouth = 'hic'; o.brows = 'up'; o.earsUp = 1; o.cheeks = 0;
        if (t >= Y.slinky) Object.assign(o, slinky(t));
      }
      return finish(o, pops, t);
    }
    // ---- THE SNEAKY ONE (Dec 2 fix: no water): false calm; a hiccup creeps up, freezes when he looks, then HIC! sends him sky-high ----
    if (t < B(14)) {
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 1; o.mouth = 'smile'; o.brows = 'neutral';
      if (t < Y.slinky + 1.4) Object.assign(o, slinky(t));
      if (t >= Y.calm && t < Y.sigh) { o.eyes = inR(t, Y.calm, Y.calm + 0.1) ? 'closed' : 'normal'; o.lookY = t > Y.calm + 0.15 ? 1 : 0; o.look = 0.2; o.mouth = 'o'; o.brows = 'up'; }
      if (t >= Y.sigh && t < Y.sneak1[0]) { o.eyes = 'happy'; o.mouth = 'bigsmile'; o.brows = 'up'; o.sy = 1 - 0.03 * Math.sin(Math.PI * seg(t, Y.sigh, Y.sigh + 0.5)); }
      if (t >= Y.sneak1[0] && t < Y.take) {
        // humming, eyes shut, head swaying: he doesn't see the little bump tiptoeing up behind
        o.eyes = 'closed'; o.mouth = 'smile'; o.brows = 'neutral'; o.headRot = 0.1 + 0.08 * Math.sin((t - Y.sneak1[0]) * Math.PI * 2);
        if (t < Y.glance) { const k = ratchet(t, Y.sneak1[0], Y.sneak1[1], 3); o.bumps.push({ u: lerp(0.02, 0.35, k), r: 22 }); }
        else if (t < Y.sneak2[0]) {
          // he glances down: the bump goes flat (red light!); he shrugs and looks away
          const flat = eo(seg(t, Y.glance, Y.glance + 0.06));
          o.bumps.push({ u: 0.35, r: 22 * (1 - flat) });
          o.eyes = 'normal'; o.lookY = t < Y.glance + 0.3 ? 1 : -0.4; o.look = t < Y.glance + 0.3 ? -0.2 : 0.6; o.brows = 'up'; o.mouth = 'o';
          if (t >= Y.glance + 0.3) { o.mouth = 'smile'; o.headRot = 0.1 + 0.12 * Math.sin(Math.PI * seg(t, Y.glance + 0.3, Y.sneak2[0])); }
        } else {
          const k = ratchet(t, Y.sneak2[0], Y.sneak2[1], 3); o.bumps.push({ u: lerp(0.35, 0.92, k), r: lerp(22, 40, k) });
        }
      }
      if (t >= Y.take && t < Y.rocket) { o.bumps.push({ u: 0.93, r: 40 }); o.eyes = 'pop'; o.cheeks = 1.7; o.mouth = 'puff'; o.earsUp = 1; o.brows = 'up'; o.shake = 3; o.headRot = 0.1; }
      if (t >= Y.rocket && t < Y.crash) { stretch(Y.rocket); o.y = GR - 2600 * ei(seg(t, Y.rocket, Y.rocket + 0.35)); o.sy = 1.15; o.lean = 0.2; o.headRot = 0.1; o.eyes = 'pop'; o.mouth = 'hic'; o.earsUp = 1; o.cheeks = 0; }
      if (t >= Y.crash) {
        const k = seg(t, Y.crash - 0.12, Y.crash);
        o.y = t < Y.crash ? lerp(GR - 1800, GR, k * k) : GR;
        o.zig = 1; o.neckSquash = 0.66; o.lean = 0.12; o.headRot = 0.1; o.eyes = 'pop'; o.mouth = 'o'; o.brows = 'up'; o.earsUp = -0.6;
        o.sy = 1 - 0.18 * pulse(t, Y.crash, 0.2);
        if (t >= Y.dazed) { o.eyes = inR(t, Y.dazed + 0.3, Y.dazed + 0.38) ? 'closed' : 'normal'; o.lid = 0.6; o.mouth = 'flat'; o.earsUp = 0; }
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
      o.headRot = 0.1; o.eyes = 'normal'; o.lid = 1; o.brows = 'up'; o.mouth = 'smile'; o.look = 0; o.lookY = 0;   // idea: determined little smile
      if (t >= Y.catch - 0.15) { o.mouth = 'o'; o.cheeks = 0.3; o.eyes = 'wide'; o.lid = 1; o.brows = 'up'; o.sy = 1 + 0.05 * seg(t, Y.catch - 0.15, Y.catch); }   // huge gulp of air
      if (t >= Y.catch) { o.mouth = 'puff'; o.cheeks = 1; o.eyes = 'normal'; o.lid = 1; o.brows = 'up'; o.sy = 1; }
      if (t >= B(14, 3)) { o.eyes = 'happy'; o.headRot = -0.12; }          // proud, chin up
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
        o.eyes = 'wide'; o.brows = 'up'; o.cheeks = 1; o.mouth = 'puff'; o.earsUp = 1; o.flush = 0.4;
        if (t >= Y.lookBack) { o.eyes = 'normal'; o.lid = 1; o.look = -1; o.lookY = 0.6; o.brows = 'sad'; o.earsUp = 0; }
        if (t >= Y.lookCam) { o.look = 0; o.lookY = 0; o.lid = 1; o.eyes = 'wide'; o.brows = 'up'; }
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
        } else { o.eyes = 'wide'; o.brows = 'sad'; o.sweat = 1; o.cheeks = 1.4; o.tailUp = 1; o.flush = 1; }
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
        if (t >= B(20, 2)) { o.lookY = lerp(1, -0.4, k); o.look = 0; o.mouth = 'wobble'; o.brows = 'sad'; o.headRot = 0.12 * Math.sin((t - Y.climb6[0]) * 7); }   // worried "no no no"
        if (t >= Y.hush[0]) { o.headRot = 0; o.cheeks = 1.7; o.mouth = 'puff'; o.look = 0; o.lookY = 0; o.lid = 1; o.eyes = 'wide'; o.brows = 'sad'; o.shake = 1.2; }
      } else {
        stretch(Y.pop6);
        o.bumps.push({ u: lerp(0.84, 1, seg(t, Y.pop6 - 3 * F, Y.pop6)), r: 74 * (1 - seg(t, Y.pop6, Y.pop6 + 0.1)), spread: 0.075 });
        o.mouth = 'hic'; o.cheeks = 0; o.eyes = 'closed'; o.earsUp = -0.6; o.headRot = lerp(-0.85, -0.2, ss(seg(t, Y.pop6, Y.pop6 + 0.8)));
        if (t >= Y.clonk) { o.eyes = 'wide'; o.mouth = 'o'; o.earsUp = 1; o.lookY = -0.8; o.look = 0.6; o.brows = 'up'; o.headRot = -0.2; }   // surprise freeze
        if (t >= Y.night) { o.eyes = 'normal'; o.mouth = 'wobble'; o.brows = 'sad'; o.earsUp = 0; o.look = 0; o.lookY = 0; o.headRot = 0; }  // oops
        // listening for hiccups: tummy, mid-neck, throat ... nothing!
        const L = Y.listen;
        if (t >= L[0]) { o.lookY = 1; o.look = -0.3; o.headRot = 0.25; o.mouth = 'o'; }
        if (t >= L[1]) { o.lookY = 0.8; o.look = -0.6; o.headRot = 0.15; o.brows = 'neutral'; }
        if (t >= L[2]) { o.lookY = 0.5; o.look = -0.8; o.headRot = 0.05; o.eyes = 'wide'; o.brows = 'up'; }
        if (t >= Y.phew) { o.eyes = 'happy'; o.mouth = 'bigsmile'; o.brows = 'up'; o.flush = 0.6; o.look = 0; o.lookY = 0; o.headRot = 0.1 * Math.sin((t - Y.phew) * 14) * (1 - seg(t, Y.phew, Y.phew + 0.6)); o.earsUp = -0.4; }
      }
      return finish(o, pops, t);
    }
    // ---- BUTTON: asleep on the pink cloud; one tiny hic pops the sun right back up ----
    o.eyes = 'normal'; o.lid = 0.6; o.mouth = 'smile'; o.headRot = 0.0;
    if (t >= Y.moon[0]) { o.lookY = 0.6; o.look = 0.5; o.lid = lerp(0.6, 0.3, seg(t, Y.moon[0], Y.snore)); }
    if (t >= Y.snore) { o.headRot = lerp(0, SLEEP_ROT, ss(seg(t, Y.snore, Y.snore + 0.4))); o.eyes = 'closed'; o.mouth = 'smile'; }
    if (t >= Y.tick && t < Y.eyeOpen) { const k = ratchet(t, Y.tick, Y.eyeOpen - 0.05, 2); o.bumps.push({ u: lerp(0.7, 0.94, k), r: 18 }); o.cheeks = 0.5 * k; }
    if (t >= Y.eyeOpen) {
      stretch(Y.eyeOpen);
      o.eyes = 'wide'; o.lid = 1; o.mouth = 'o'; o.brows = 'up'; o.earsUp = 0.6; o.headRot = lerp(-0.15, 0.05, seg(t, Y.eyeOpen, Y.eyeOpen + 0.3));
      if (t >= Y.sunUp + 0.08) { o.look = 1; o.lookY = -0.3; }                     // looks at the sun ...
      if (t >= Y.eyeCam) { o.look = 0; o.lookY = 0; o.eyes = 'normal'; o.mouth = 'smile'; o.flush = 0.7; o.earsUp = 0; o.y = GR - 18 * Math.abs(Math.sin((t - Y.eyeCam) * 12)) * (1 - seg(t, Y.eyeCam, B(26))); }   // ... then a sheepish smile at us
    }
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
    if (t >= Y.moon[0]) { // the pink sunset cloud drifts over and parks under his chin again
      const k = eo(seg(t, Y.moon[0], Y.moon[1]));
      return Object.assign(base, { x: lerp(base.x + 700, base.x, k), split: 0, a: 1, tint: 1, squash: 0.06 * Math.sin(t * 2) });
    }
    return null;
  }
  const SUN = { x: 800, y: 320 };
  const SUN_UP = { x: 745, y: 1200 };                // where the tiny hic pops it back up: right beside his face
  function sunAt(t) {
    if (t < Y.clonk) return { x: SUN.x, y: SUN.y, face: 'sleepy' };
    if (t < Y.night) { const k = seg(t, Y.clonk, Y.night); return { x: SUN.x + 140 * k, y: SUN.y + 1500 * k * k, face: 'ow', squash: 0.35 * (1 - k), rot: k * 4 }; }
    if (t < Y.sunUp) return null;
    const k = seg(t, Y.sunUp, Y.sunUp + 4 * F);       // up like toast in 4 frames
    return { x: SUN_UP.x, y: lerp(1900, SUN_UP.y, eo(k)) - 30 * Math.sin(Math.PI * seg(t, Y.sunUp + 4 * F, Y.sunUp + 0.4)), face: t < Y.eyeCam ? 'peek' : 'sleepy', squash: -0.1 * pulse(t, Y.sunUp + 4 * F, 0.2) };
  }

  function bigLeaf(ctx, x, y, rot, k = 1) {
    if (k <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k);
    G.limb(ctx, [[-70, 0], [-46, 0]], { color: '#5E9A36', lw: 10, ink: '#22150F', outline: 4, seed: 1101 });
    G.shape(ctx, [[-48, 0], [-20, -26], [30, -30], [70, 0], [30, 30], [-20, 26]], { fill: '#7CC64A', lw: 5, seed: 1102, stroke: '#22150F', amp: 0.2 });
    G.line(ctx, [[-44, 0], [62, 0]], { lw: 4, color: '#4E8A2E', seed: 1103 });
    for (const dx of [-10, 14, 38]) { G.line(ctx, [[dx, 0], [dx + 14, -16]], { lw: 3, color: '#4E8A2E', seed: 1104 + dx }); G.line(ctx, [[dx, 0], [dx + 14, 16]], { lw: 3, color: '#4E8A2E', seed: 1105 + dx }); }
    ctx.restore();
  }
  function drawWorld(ctx, t) {
    const sunset = t >= Y.night && t < Y.sunUp + 4 * F ? 1 : 0;
    const o = twigs(t);
    const A = probe(o);
    Set.sky(ctx, { sunset, sun: sunAt(t) });
    Set.land(ctx, { sunset });
    Set.tree(ctx, { sunset, treeShake: 0 });
    if (inR(t, Y.crash, Y.crash + 0.5)) { // he lands in a puff of dust (no water anywhere: owner, Dec 2)
      const k = seg(t, Y.crash, Y.crash + 0.5);
      ctx.save(); ctx.globalAlpha = 0.9 * (1 - k);
      for (let i = 0; i < 7; i++) { const sd = i < 3.5 ? -1 : 1, j = i % 4; G.ellipse(ctx, X0 + sd * (90 + 70 * j + 160 * k), GR - 30 - 26 * j - 60 * k, 34 + 30 * k, 26 + 22 * k, { fill: '#F3E7C9', lw: 4, seed: 1030 + i, stroke: '#22150F' }); }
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
    // the leaf: munched, slurped in, sliding down his neck (we see it through him), a second one in his lips, then HUC sends it flying
    const M = A.mouth;
    if (t < Y.gulp) bigLeaf(ctx, M[0] + 86, M[1] + 6, -0.15 + 0.12 * Math.sin(t * 16), 1.7);
    else if (t < Y.lumpDown[0]) { const k = seg(t, Y.gulp, Y.gulp + 0.18); bigLeaf(ctx, M[0] + 70 * (1 - k), M[1] + 6, -0.15, 1.25 * (1 - k)); }
    if (o.leafLump != null) { const p = A.neckAt(o.leafLump); bigLeaf(ctx, p[0], p[1], 1.4, 0.45); }
    if (o.leafInMouth) bigLeaf(ctx, M[0] + 70, M[1] + 6, -0.2, 1.1);
    if (inR(t, Y.pop2, Y.pop2 + 0.9)) { const k = seg(t, Y.pop2, Y.pop2 + 0.9); bigLeaf(ctx, M[0] + 70 + 420 * k, M[1] - 700 * k + 300 * k * k, -0.2 + k * 9, 1.1); }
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
    // hiccup burst lines: EVERY hiccup that comes out of his mouth gets the same lines (owner, Dec 2: consistent)
    for (const tp of [Y.pop1, Y.pop2, ...Y.trip, Y.rocket, Y.pop4, Y.pop4b, Y.pop6, Y.eyeOpen]) {
      if (!inR(t, tp, tp + 0.2)) continue;
      const k = seg(t, tp, tp + 0.2), c = A.mouth, big = tp === Y.pop6 ? 2 : tp === Y.eyeOpen ? 0.6 : 1;
      ctx.save(); ctx.globalAlpha = 1 - k;
      for (let i = 0; i < 7; i++) { const a = -0.3 + i * 0.6; G.line(ctx, [[c[0] + Math.cos(a) * (60 + 60 * k) * big, c[1] + Math.sin(a) * (60 + 60 * k) * big], [c[0] + Math.cos(a) * (100 + 90 * k) * big, c[1] + Math.sin(a) * (100 + 90 * k) * big]], { lw: 8, color: '#22150F', seed: 1000 + i }); }
      ctx.restore();
    }
    // blocked hiccups (stopped by the knot, or by his shut mouth): three small lines where they hit
    const blocked = [];
    for (const [, b] of [Y.q1, Y.q2, Y.q3]) blocked.push([b, 'knot']);
    blocked.push([Y.trip[0], 'knot']);   // the knot bursts open
    blocked.push([Y.boing, 'cheek']);
    Y.pings.forEach((tp, i) => { if (i % 2 === 0 && tp < B(19, 3)) blocked.push([tp, 'cheek']); });
    for (const [tp, where] of blocked) {
      if (!inR(t, tp, tp + 0.18)) continue;
      const k = seg(t, tp, tp + 0.18);
      const c = where === 'knot' ? A.neckAt(KNOTU - 0.04) : [A.mouth[0] - 10, A.mouth[1] - 40];
      ctx.save(); ctx.globalAlpha = 1 - k;
      for (let i = 0; i < 3; i++) { const a = -1.1 + i * 0.55; G.line(ctx, [[c[0] + Math.cos(a) * (70 + 30 * k), c[1] + Math.sin(a) * (70 + 30 * k)], [c[0] + Math.cos(a) * (100 + 45 * k), c[1] + Math.sin(a) * (100 + 45 * k)]], { lw: 6, color: '#22150F', seed: 1040 + i }); }
      ctx.restore();
    }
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
  const BODY = { cx: 600, cy: 1270, z: 1.05 };
  const MID = { cx: 640, cy: 1040, z: 1.42 };
  const WIDE = { cx: 600, cy: 1010, z: 0.95 };
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const ecuOn = (o, u) => { const p = probe(o).neckAt(u); return { cx: p[0] - 10, cy: p[1], z: 4.0 }; };
  const ECU0 = ecuOn(Object.assign({}, REST, { bumps: [{ u: 0.42, r: 42 }] }), 0.42);
  function camAt(t) {
    const FACE0 = { cx: HEAD0[0] + 30, cy: HEAD0[1] + 40, z: 2.6 };
    const HOOKBODY = { cx: 520, cy: 1150, z: 1.25 };
    if (t < B(1, 3)) return FACE0;
    if (t < Y.land) return camLerp(FACE0, HOOKBODY, ss(seg(t, B(1, 3), Y.land)));
    if (t < Y.climb1[0]) return HOOKBODY;
    if (t < Y.pop1) return camLerp(HOOKBODY, NECK, ss(seg(t, Y.climb1[0], Y.pop1 - 0.05)));
    if (t < B(5)) return NECK;
    if (t < Y.trip[0]) return MID;
    if (t < B(9, 1.5)) return WIDE;                                     // the uncork: his head shoots up, keep it in frame
    if (t < B(14)) {
      const SNEAK = { cx: 450, cy: 1120, z: 1.45 };   // close enough that the little sneaky bump reads on a phone
      // the sneaky one: push in on his face as the hiccup arrives at his throat, cut back out for the launch
      if (t < B(9, 2)) return camLerp(WIDE, SNEAK, ss(seg(t, B(9, 1.5), B(9, 2))));
      if (t >= Y.take - 0.05 && t < Y.rocket) {
        const hp = probe(twigs(Y.take + 0.1)).head, FACE = { cx: hp[0], cy: hp[1] + 80, z: 2.0 };
        return camLerp(SNEAK, FACE, eo(seg(t, Y.take - 0.05, Y.take + 0.12)));
      }
      return SNEAK;
    }
    if (t < Y.turn) return NECK;
    if (t < Y.down5[1]) { // tilt down with the bump going the wrong way
      const k = ss(seg(t, Y.turn, Y.down5[1]));
      return { cx: lerp(NECK.cx, X0 - 20, k), cy: lerp(NECK.cy, GR - 380, k), z: 1.6 };
    }
    if (t < B(20)) return { cx: 470, cy: 1130, z: 1.15 };
    const k = ss(seg(t, B(24), B(26)));
    return { cx: lerp(WIDE.cx, 640, k), cy: lerp(WIDE.cy, 1040, k), z: lerp(WIDE.z, 1.05, k) };
  }
  function shake(t) {
    let a = 0;
    for (const tp of [Y.pop6]) a += 26 * pulse(t, tp, 0.12);
    for (const tp of [Y.clonk]) a += 14 * pulse(t, tp, 0.15);
    for (const tp of [Y.crash]) a += 16 * pulse(t, tp, 0.15);
    for (const tp of Y.trip) a += 6 * pulse(t, tp, 0.1);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  // the series ending: GIFFY (G, I, F are his neck), then Subscribe for more
  function endCard(ctx, t) {
    const lt = t - Y.logo;
    Set.cam(ctx, 540, 960, 1, (c) => { Set.sky(c, { sunset: 0 }); Set.land(c, {}); });
    const s = 0.86, x = (G.W - 1060 * s) / 2 + 26, y = 1010;
    Logo.jiffy(ctx, x, y, lt, s, { eyes: lt > 1.7 && lt < 1.9 ? 'happy' : 'normal', mouth: 'grin', brows: 'up' });
    if (t >= Y.subscribe) G.text(ctx, 'Subscribe for more', G.W / 2, 1190, { size: 84, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: seg(t, Y.subscribe, Y.subscribe + 0.25), stroke: '#22150F', strokeW: 10 });
  }
  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      if (t >= Y.logo) { endCard(ctx, t); return; }
      const TH = typeof process !== 'undefined' && process.env.THUMB;
      const c = TH ? { cx: HEAD0[0] - 60, cy: HEAD0[1] + 170, z: 1.3 } : camAt(t), sh = TH ? [0, 0] : shake(t);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, t));
      ctx.restore();
      if (TH) { G.text(ctx, 'HIC!', G.W / 2, 300, { size: 260, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18 }); return; }
      // Glow Films mark, small, the first 20 frames only
      if (t < 21 / 24) G.text(ctx, 'Glow Films', 80, 300, { size: 64, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: 1 - seg(t, 14 / 24, 21 / 24), stroke: '#22150F', strokeW: 9 });
      // title in the empty sky where the sun was, then Subscribe; both gone by 25:2
      if (false) {
        const a = 1 - seg(t, Y.tick, Y.eyeOpen), k = seg(t, Y.title, Y.title + 0.15), bounce = 1 + 0.25 * Math.sin(Math.PI * k) * (k < 1 ? 1 : 0);
        ctx.save(); ctx.translate(G.W / 2 + 60, 380); ctx.scale(bounce, bounce);
        G.text(ctx, 'HIC!', 0, 0, { size: 210, fam: 'Caveat', weight: '700', color: '#FFE27A', align: 'center', baseline: 'middle', alpha: a, stroke: '#22150F', strokeW: 14 });
        ctx.restore();
        if (false) G.text(ctx, 'Subscribe for more', G.W / 2 + 60, 525, { size: 58, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: a * seg(t, Y.snore, Y.snore + 0.3), stroke: '#22150F', strokeW: 8 });
      }
    },
  });
  globalThis.HIC = { twigs, camAt, probe };
})();
