// YUM! (Giffy episode 2): the picture. One bright world (set.js), the state of everything at time t, framed by a few shots.
// Every time comes from score.js, so music and picture share one clock. Hungry Giffy wants the one red fruit a
// nose-length out of reach; three clever neck tries backfire; when he gives up it falls on his head; he eats it,
// and the seed grows him a new tree that is even taller. Cute only: no teeth, no anger, no spiral eyes, no water.
(function () {
  const SC = globalThis.SCORE, B = SC.B, Y = SC.sync, BT = SC.BEAT, F = 1 / SC.FPS;
  const Set = globalThis.Set_, GR = Set.GR, TR = Set.TREE;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const lerp = (a, b, k) => a + (b - a) * k;
  const inR = (t, a, b) => t >= a && t < b;
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  const blink = (t, t0) => inR(t, t0, t0 + 3 * F);
  // n clicks: each a quick ease then a hold (synced to the ticks in the music)
  const ratchet = (t, a, b, n) => { const k = seg(t, a, b) * n; if (k >= n) return 1; const i = Math.floor(k), f = k - i; return (i + eo(Math.min(1, f / 0.45))) / n; };
  // staged: stage i (0-based) starts at times[i] and eases in over d; returns the eased count of stages done
  const staged = (t, times, d) => { let k = 0; times.forEach((t0) => { k += eo(seg(t, t0, t0 + d)); }); return k; };
  const wob = (t, t0, f = 9, damp = 4) => (t < t0 ? 0 : Math.exp(-(t - t0) * damp) * Math.sin((t - t0) * f));
  const solve = (fn, lo, hi, target, n = 24) => { let a = lo, b = hi; const fa = fn(a) - target; for (let i = 0; i < n; i++) { const m = (a + b) / 2, fm = fn(m) - target; if ((fm > 0) === (fa > 0)) a = m; else b = m; } return (a + b) / 2; };

  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probe = (o) => Ch.twigs(scratch, Object.assign({}, o, { shadow: false }));
  const memo = new Map();
  const once = (key, fn) => { if (!memo.has(key)) memo.set(key, fn()); return memo.get(key); };

  // ---------------- the world ----------------
  const FR = { x: 630, y: 770, r: 58 };        // THE fruit, hanging from the long branch of the first tree
  const X_A = 70;                             // where Giffy stands for the hook and the tiptoe
  const REST = { x: X_A, y: GR, s: 1, eyes: 'normal', lid: 1, mouth: 'smile', bumps: [], lean: 0.2, bend: 0.12, headRot: 0 };
  const HEAD_TILT = -1.9;                      // reaching pose: head tipped toward the fruit, lips out
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);

  // pucker the lips toward target so the lip tip stops `gap` px short of its edge (the running gag: a hair short)
  function reach(o, target, gap, amt = 1) {
    const a = probe(o), m = a.snout, d = dist(m, [target.x, target.y]);
    const wa = Math.atan2(target.y - m[1], target.x - m[0]);
    const la = wa - a.headAng, edge = Math.hypot(Math.cos(la) * 56, Math.sin(la) * 36 + 6);
    o.puckerAng = la;
    const want = ((d - target.r - gap) / 1.25 - 18 - edge) / 62;
    o.pucker = cl(want, 0, 2.6) * amt;
    return o;
  }
  // the head lean that puts his mouth distance D from the fruit (for a given body pose)
  const leanFor = (base, D) => solve((l) => dist(probe(Object.assign({}, base, { lean: l })).mouth, [FR.x, FR.y]), -0.2, 0.75, D);

  // attempt 1 (hook): neck 560, lips 20 px short
  const A1 = once('a1', () => { const b = Object.assign({}, REST, { neckLen: 560, headRot: HEAD_TILT, earsUp: 0.5 }); b.lean = leanFor(b, 300); return b; });
  // attempt 2 (tiptoe): thin neck 620, on hoof-tips, hooves off the ground; lips 5 px short
  const AIR2 = 26;
  const A2 = once('a2', () => { const b = Object.assign({}, REST, { neckLen: 620, neckThin: 0.55, tiptoe: 1, y: GR - AIR2, air: AIR2, headRot: HEAD_TILT, earsUp: 0.5 }); b.lean = leanFor(b, 200); return b; });

  // ---------------- Giffy at time t ----------------
  function giffy(t) {
    const o = Object.assign({}, REST, { bumps: [] });
    // ===== HOOK (bars 1-2): hungry tummy, the fruit, a hair short =====
    if (t < B(3)) {
      o.bellyBump = (0.45 + 0.45 * Math.sin(t * 15)) * (1 - seg(t, 0.7, 1.1)); o.rot = 0.012 * Math.sin(t * 15) * (1 - seg(t, 0.7, 1.1));
      o.eyes = 'wide'; o.lookY = 1; o.brows = 'up'; o.mouth = 'o';
      if (t >= Y.tilt[0]) { o.lookY = -0.7; o.look = 0.7; o.mouth = 'smile'; o.eyes = 'wide'; o.brows = 'up'; o.flush = 0.3; }
      if (inR(t, Y.lick, Y.lick + 0.35)) o.mouth = 'blep';
      if (t >= Y.stretch1[0]) {
        const k = ss(seg(t, Y.stretch1[0], Y.stretch1[1]));
        Object.assign(o, { neckLen: lerp(390, A1.neckLen, k), lean: lerp(REST.lean, A1.lean, k), headRot: lerp(0, HEAD_TILT, k), earsUp: 0.5 * k, look: 0.9, lookY: -0.5, eyes: 'wide', brows: 'up' });
        reach(o, FR, 20, ss(seg(t, Y.stretch1[0] + 0.5, Y.miss1)));
      }
      if (t >= Y.miss1) {
        // the kiss lands on air: the lips smack twice, a hair short
        reach(o, FR, 20 + 10 * Math.abs(Math.sin((t - Y.miss1) * 18)) * (1 - seg(t, Y.miss1, Y.miss1 + 0.4)), 1);
        o.cheeks = 0.3;
      }
      if (t >= Y.worry1) { o.look = 0; o.lookY = 0; o.brows = 'sad'; o.eyes = 'normal'; o.earsUp = 0; o.pucker *= 1 - seg(t, Y.worry1, Y.worry1 + 0.25); o.cheeks = 0; o.mouth = 'wobble'; o.headRot = lerp(HEAD_TILT, -0.6, ss(seg(t, Y.worry1, B(3)))); }
      return o;
    }
    // ===== TIPTOE AND THE CONCERTINA (bars 3-6) =====
    if (t < B(7)) {
      Object.assign(o, { neckLen: A1.neckLen, lean: A1.lean, headRot: -0.6, brows: 'neutral' });
      if (t < Y.idea1) { o.lookY = 1; o.look = -0.3; o.eyes = 'normal'; o.mouth = 'o'; o.headRot = lerp(-0.6, 0.3, ss(seg(t, B(3), B(3, 1.5)))); }   // looks at his hooves ...
      if (t >= Y.idea1) { o.eyes = 'wide'; o.brows = 'up'; o.mouth = 'smile'; o.look = 0.2; o.lookY = 0; o.earsUp = 0.8 * pulse(t, Y.idea1, 0.4); o.headRot = 0.3 * (1 - seg(t, Y.idea1, Y.idea1 + 0.2)); }   // ... idea!
      if (t >= Y.tip1[0] && t < Y.snap) {
        const k1 = ratchet(t, Y.tip1[0], Y.tip1[1], 2);                                  // stage 1: legs straighten, hooves onto their tips
        const k2 = ss(seg(t, Y.tip2[0], Y.tip2[1]));                                     // stage 2: the neck stretches longer and thinner
        const k3 = eo(seg(t, Y.tip3[0], Y.tip3[1]));                                     // stage 3: hooves leave the ground
        Object.assign(o, { tiptoe: k1, neckLen: lerp(A1.neckLen, A2.neckLen, k2), neckThin: lerp(1, 0.55, k2), lean: lerp(A1.lean, A2.lean, k2),
          headRot: lerp(0, HEAD_TILT, ss(seg(t, Y.tip1[0], Y.tip2[1]))), air: AIR2 * k3, y: GR - AIR2 * k3, look: 0.9, lookY: -0.4, eyes: 'normal', brows: 'up', mouth: 'smile', cheeks: 0.3 * k2, earsUp: 0.5 });
        reach(o, FR, k3 >= 1 ? 10 : 10 + 60 * (1 - k2), ss(seg(t, Y.tip2[0], Y.tip3[1])));
        if (t >= Y.tip3[0]) o.shake = 1.5 * k3;                                          // trembling at full stretch
        if (t >= Y.eyeCam1) { o.look2 = 0; o.lookY2 = 0; }                                // one eye slides to camera
      }
      if (t >= Y.snap) {
        // SNAP: the folds stack up from the bottom in 6 frames, the head lands on his shoulders, hooves slam down
        const k = seg(t, Y.snap, Y.snap + 6 * F), LF = 0.36, H = A2.neckLen * LF;
        Object.assign(o, { tiptoe: 1 - k, air: AIR2 * (1 - k), y: GR - AIR2 * (1 - k), neckLen: A2.neckLen, fc: LF, zf: k, neckThin: lerp(0.55, 1.12, k), lean: lerp(A2.lean, 0.1, k), headRot: lerp(HEAD_TILT, 0, eo(k)),
          eyes: 'pop', mouth: 'o', brows: 'up', earsUp: 1, pucker: 0, look: 0, lookY: 0, look2: null, lookY2: null });
        o.hsy = 1 - 0.22 * pulse(t, Y.snap + 5 * F, 0.3); o.hsx = 1 + 0.12 * pulse(t, Y.snap + 5 * F, 0.3);
        if (k >= 1) { // folded: from here the neck is his normal 390 long, still all folded (same height)
          o.neckLen = 390; o.fc = H / 390; o.neckThin = 1.12; o.lean = 0.1;
          if (blink(t, Y.blinks1[0]) || blink(t, Y.blinks1[1])) o.eyes = 'closed';
        }
        if (t >= Y.unfold[0]) {
          // unfolds one fold at a time (5 clicks), wobbles back to normal, sheepish smile
          const u = ratchet(t, Y.unfold[0], Y.unfold[1] - 0.1, 5);
          o.zf = 1 - u; o.neckThin = lerp(1.12, 1, u); o.lean = lerp(0.1, REST.lean, u) + 0.05 * wob(t, Y.unfold[1] - 0.1, 14, 5);
          o.eyes = 'normal'; o.mouth = 'smile'; o.brows = 'up'; o.earsUp = lerp(1, -0.3, u); o.flush = 0.6 * u; o.look = 0; o.lookY = 0;
        }
      }
      return o;
    }
    // ===== BOW-BACK BONK AND THE JIGGLE (bars 7-11) =====
    if (t < B(12)) {
      Object.assign(o, { eyes: 'normal', mouth: 'smile', brows: 'neutral' });
      const L = Y.looks;
      if (t < L[1]) { o.look = 0.9; o.lookY = 0.1; }                                          // the trunk ...
      else if (t < L[2]) { o.look = 0.7; o.lookY = -0.8; }                                     // ... the fruit ...
      else { o.look = 0.9; o.lookY = 0.1; o.eyes = 'wide'; o.brows = 'up'; }                   // ... the trunk: idea
      const xB = bowX();
      o.x = lerp(X_A, xB, ss(seg(t, Y.step[0], Y.step[1]))); o.y = GR - 14 * Math.abs(Math.sin(Math.PI * 2 * seg(t, Y.step[0], Y.step[1])));
      if (t >= Y.bow[0] && t < Y.bonk - 2 * F) {
        // the bow: the neck bends back in 3 visible stages, the head ends behind his rump, cheeks puffed
        const k = staged(t, Y.bow, 0.3) / 3;
        Object.assign(o, BOW(k), { cheeks: 0.9 * k, mouth: 'puff', eyes: 'normal', lid: 1, brows: 'up', look: 0.9, lookY: 0 });
        if (t >= Y.quiver) o.shake = 2;
      }
      if (t >= Y.bonk - 2 * F && t < Y.bonk) { Object.assign(o, BOW(1 - 0.5 * seg(t, Y.bonk - 2 * F, Y.bonk)), { cheeks: 0.9, mouth: 'puff', eyes: 'closed', blur: 1 }); }   // the 2-frame smear
      if (t >= Y.bonk) {
        const k = seg(t, Y.bonk + 4 * F, Y.peel);
        Object.assign(o, BONK(), { eyes: 'closed', mouth: 'puff', cheeks: 0.6, brows: 'up', earsUp: 1 });
        // contact held 4 frames, then the head peels off the bark and settles
        if (t >= Y.bonk + 4 * F) { const R = BONK(); Object.assign(o, { lean: lerp(R.lean, REST.lean, eo(k)), neckLen: lerp(R.neckLen, 390, eo(k)), headRot: lerp(R.headRot, 0, eo(k)), hsx: lerp(R.hsx, 1, eo(seg(t, Y.bonk + 4 * F, Y.bonk + 8 * F))), hsy: lerp(R.hsy, 1, eo(seg(t, Y.bonk + 4 * F, Y.bonk + 8 * F))) }); }
        if (t >= Y.peel) { Object.assign(o, { eyes: 'wide', mouth: 'o', cheeks: 0, earsUp: 0.6, look: 0, lookY: 0, lean: REST.lean + 0.05 * wob(t, Y.peel, 10, 4), hsx: 1, hsy: 1 }); }
        if (t >= Y.tiltUp[0]) { o.lookY = -0.9; o.look = 0.6; o.mouth = 'o'; }              // looks up: the fruit only wobbles
      }
      if (t >= Y.jig[0]) {
        // the jiggle wave climbs him: legs, body, neck (bottom to top), head, ears, eyeballs last
        const f = seg(t, Y.jig[0], Y.jig[1]) * 1.25, d = (a, b) => cl((f - a) / (b - a)) * Math.exp(-Math.max(0, f - b) * 3);
        o.legJig = d(0, 0.12); o.bodyJig = d(0.1, 0.28); o.neckWave = { front: cl((f - 0.25) / 0.45, 0, 1.3), phase: t * 26, amp: 40 * Math.exp(-Math.max(0, f - 0.75) * 3) * (f > 0.25 ? 1 : 0) };
        o.headJig = d(0.7, 0.82); o.earJig = d(0.78, 0.9); o.eyeJig = d(0.88, 1.0); o.eyes = 'wide'; o.mouth = 'wobble'; o.brows = 'up'; o.look = 0; o.lookY = 0;
        if (t >= Y.tailJig) { o.tailJig = Math.exp(-(t - Y.tailJig) * 2.5); o.look = -0.8; o.lookY = 0.3; }       // the tail tip, one beat late
        if (t >= Y.jigCam) { o.look = 0; o.lookY = 0; o.cheeks = 0.25 + 0.1 * Math.sin(t * 40); o.mouth = 'puff'; o.brows = 'sad'; }
      }
      return o;
    }
    // ===== COIL SPRING AND THE CLOUD BEARD (bars 12-16) =====
    if (t < B(17)) {
      Object.assign(o, { eyes: 'normal', mouth: 'smile', brows: 'up' });
      const xC = coilX();
      o.x = lerp(bowX(), xC, ss(seg(t, B(12), Y.turns[0][0]))); o.y = GR - 12 * Math.abs(Math.sin(Math.PI * 2 * seg(t, B(12), Y.turns[0][0])));
      if (t < Y.turns[0][0]) { o.lookY = 1; o.look = 0.2; o.eyes = 'wide'; }                  // looks at his own neck: bright idea
      if (t >= Y.turns[0][0] && t < Y.boing) {
        // winding the spring: one open ring per two beats, his head circling round and down, ending on top
        let k = 0; Y.turns.forEach(([a, b]) => { k += ss(seg(t, a, b)); });
        Object.assign(o, COIL(k), { look: Math.sin(k * Math.PI * 2) * 0.6, lookY: 0.4, eyes: 'normal', mouth: 'smile', brows: 'up' });
        if (t >= Y.press[0]) { const p = ss(seg(t, Y.press[0], Y.press[1])); o.coilPitch = lerp(112, 66, p); o.crouch = p; o.shake = 1.2 * p; o.look = 0.4; o.lookY = -0.6; o.cheeks = 0.6 * p; o.mouth = 'puff'; }
      }
      if (t >= Y.boing) {
        // BOING: rings open to a straight long neck in 3 frames and he launches straight up
        const k = seg(t, Y.boing, Y.boing + 3 * F);
        const c = COIL(3 * (1 - k)); Object.assign(o, c, { coil: 3 * (1 - k), coilPitch: lerp(66, 150, k) });
        if (k >= 1) { o.coil = 0; o.neckLen = 640; o.lean = 0.02; o.bend = 0.04; o.neckThin = 0.8; }
        const fl = flightY(t); o.y = fl.y; o.air = GR - fl.y; o.pedal = fl.up ? null : (t - Y.boing) * 14;
        o.eyes = 'wide'; o.mouth = 'o'; o.brows = 'up'; o.earsUp = 1; o.look = 0.9; o.lookY = lerp(-0.6, 0.6, seg(t, Y.boing + 0.15, Y.boing + 0.5)); o.cheeks = 0;
        if (t >= Y.boing + 0.5) { o.look = 0; o.lookY = -1; }
        if (t >= Y.cloudHit) { o.eyes = 'closed'; o.mouth = 'puff'; o.hsy = 1 - 0.2 * pulse(t, Y.cloudHit, 0.25); o.hsx = 1 + 0.1 * pulse(t, Y.cloudHit, 0.25); o.pedal = (t - Y.boing) * 18; }
        if (t >= Y.drop) { o.eyes = 'wide'; o.mouth = 'o'; o.pedal = null; o.neckLen = lerp(640, 390, seg(t, Y.drop, Y.land)); o.neckThin = lerp(0.8, 1, seg(t, Y.drop, Y.land)); o.lean = lerp(0.02, REST.lean, seg(t, Y.drop, Y.land)); o.bend = REST.bend; }
        if (t >= Y.land) {
          o.y = GR; o.air = 0; o.sy = 1 - 0.18 * pulse(t, Y.land, 0.25); o.sx = 1 + 0.1 * pulse(t, Y.land, 0.25); o.crouch = pulse(t, Y.land, 0.3);
          o.neckLen = 390; o.lean = REST.lean + 0.06 * wob(t, Y.land, 12, 5); o.neckThin = 1; o.eyes = 'closed'; o.mouth = 'o'; o.earsUp = 0;
        }
        if (t >= Y.beard) {
          // the reveal: a wise old giraffe with a white cloud beard, two slow blinks
          Object.assign(o, { eyes: 'normal', lid: 1, mouth: 'smile', brows: 'up', look: 0, lookY: 0, earsUp: 0.35, flush: 0.4 });
          for (const tb of Y.blinks3) if (inR(t, tb, tb + 0.3)) o.lid = lerp(1, 0, Math.sin(Math.PI * seg(t, tb, tb + 0.3)));
        }
        if (t >= Y.ah[0]) { const a = t < Y.pff ? 1 : 0; o.lid = 1; o.eyes = a ? 'closed' : 'wide'; o.mouth = 'o'; o.headRot = a ? -0.25 * seg(t, Y.ah[0], Y.pff) : 0.35 * pulse(t, Y.pff, 0.3); o.brows = 'up'; o.cheeks = a ? 0.3 : 0; }
        if (t >= Y.pff + 0.3) { o.eyes = 'normal'; o.lid = 0.8; o.mouth = 'wobble'; o.brows = 'sad'; o.earsUp = -0.6; o.sy = 1 - 0.04 * seg(t, Y.pff + 0.3, B(17)); }   // sags
      }
      return o;
    }
    // ===== GIVE UP: THE FRUIT FALLS, GULP, THE FAKE-OUT, PTING (bars 17-21) =====
    if (t < B(22)) {
      const xD = sitX();
      const k = ss(seg(t, Y.flop[0], Y.flop[1]));
      Object.assign(o, SIT(k), { x: lerp(coilX(), xD, k), y: GR - 50 * Math.sin(Math.PI * seg(t, Y.flop[0], Y.flop[0] + 0.35)) * (t < Y.flop[0] + 0.35 ? 1 : 0),
        eyes: 'normal', lid: 0.75, mouth: 'wobble', brows: 'sad', earsUp: -0.7 });
      if (t >= Y.growl2) { o.bellyBump = 0.4 * pulse(t, Y.growl2, 0.5); o.lookY = 1; o.look = -0.2; }
      if (t >= Y.tiks[0]) { o.lookY = 0.6; o.look = -0.3; }
      if (t >= Y.fruitHit) {
        Object.assign(o, { eyes: 'pop', mouth: 'o', brows: 'up', earsUp: 1, lid: 1, look: 0, lookY: 0 });
        o.hsy = 1 - 0.25 * pulse(t, Y.fruitHit, 4 * F + 0.15); o.hsx = 1 + 0.12 * pulse(t, Y.fruitHit, 4 * F + 0.15);
      }
      if (t >= Y.fruitHit + 0.3) { o.eyes = 'wide'; o.lookY = -1; o.look = 0.1; o.mouth = 'boo'; o.earsUp = 0.6; }     // looks up, round open mouth
      if (t >= Y.plop) { o.eyes = 'happy'; o.mouth = 'puff'; o.cheeks = 1.3; o.lookY = 0; o.look = 0; o.earsUp = 0.3; }  // it drops in: cheeks bulge
      if (t >= Y.gulp) {
        const g = seg(t, Y.gulpDown[0], Y.gulpDown[1]);
        o.cheeks = lerp(1.3, 0, seg(t, Y.gulp, Y.gulp + 0.12)); o.mouth = 'puff'; o.eyes = 'wide'; o.brows = 'up';
        if (g < 1) o.bumps.push({ u: lerp(0.95, 0.02, ss(g)), r: 44, spread: 0.06 });
        o.bellyBump = 0.5 * eo(seg(t, Y.gulpDown[1] - 0.1, Y.gulpDown[1] + 0.1)) + 0.4 * pulse(t, Y.gulpDown[1], 0.3);
        o.lookY = lerp(0.2, 1, g); o.look = -0.3 * g;
      }
      if (t >= Y.relief) { Object.assign(o, { eyes: 'happy', mouth: 'bigsmile', flush: 0.9, brows: 'up', earsUp: -0.3, lookY: 0, look: 0, lid: 1 }); }   // the payoff: yum!
      if (t >= Y.gurgle) { o.bellyBump = 0.5 + 0.5 * eo(seg(t, Y.gurgle, Y.gurgle + 0.15)) + 0.08 * Math.sin(t * 40); o.eyes = 'wide'; o.mouth = 'o'; o.brows = 'up'; o.flush = 0.3; o.lookY = 1; o.look = -0.2; }   // uh oh
      if (t >= Y.slideBack[0]) {
        // the fake-out: the bulge slides back along his body to his rump; tail up, he braces
        const s = ss(seg(t, Y.slideBack[0], Y.slideBack[1]));
        o.bellyBump = 1 - s; o.slide = { k: s, r: 0.9 * (1 - seg(s, 0.85, 1)) }; o.rumpBump = eo(seg(s, 0.8, 1)); o.tailUp = s;
        o.eyes = s > 0.5 ? 'closed' : 'wide'; o.cheeks = 1.2 * s; o.mouth = 'puff'; o.brows = 'up'; o.look = -0.8; o.lookY = 0.4; o.flush = 0.4 * s;
      }
      if (t >= Y.hold21) { o.rumpBump = 1; o.rumpJig = 1; o.tailUp = 1; o.eyes = 'closed'; o.eyes2 = t >= Y.hold21 + 0.2 ? 'normal' : null; o.look2 = 0; o.lookY2 = 0; o.cheeks = 1.2; }   // one eye opens to camera
      if (t >= Y.zip[0]) {
        // the bump reverses: zips forward through the body and up the neck in 4 frames, then lips purse
        const z = seg(t, Y.zip[0], Y.zip[1]);
        o.rumpBump = 1 - eo(seg(z, 0, 0.3)); o.rumpJig = 0; o.eyes = 'wide'; o.eyes2 = null; o.look2 = null; o.lookY2 = null; o.look = 0; o.lookY = 0;
        if (z < 0.45) o.slide = { k: 1 - z / 0.45, r: 0.8 }; else if (z < 1) { o.slide = null; o.bumps.push({ u: lerp(0.02, 0.95, (z - 0.45) / 0.55), r: 30, spread: 0.05 }); } else o.slide = null;
        o.tailUp = 1 - z; o.cheeks = z >= 1 ? 0.9 : 0.4; o.pucker = z >= 1 ? 0.35 : 0; o.puckerAng = -0.6;
      }
      if (t >= Y.pting) {
        // PTING: the seed pops out; rump deflated, tail droops; eyes follow its arc
        const k2 = seg(t, Y.pting, Y.pting + 0.12);
        o.pucker = 0.55 * (1 - k2); o.cheeks = 0.9 * (1 - k2); o.eyes = 'wide'; o.brows = 'up'; o.tailUp = 0; o.earsUp = 0.8 * (1 - seg(t, Y.pting, Y.pting + 0.5));
        if (t >= Y.pting + 0.15) { o.mouth = 'o'; const s = seedAt(t); if (s) { const a = probe(o).head; o.look = cl((s.x - a[0]) / 300, -1, 1); o.lookY = cl((s.y - a[1]) / 300, -1, 1); } }
        if (blink(t, Y.pting + 0.5)) o.eyes = 'closed';
        if (t >= Y.pting + 0.25) { const u = ss(seg(t, Y.pting + 0.25, Y.seedLand)); Object.assign(o, SIT(1 - u), { x: lerp(xD, X_E, u), pucker: 0, cheeks: 0, mouth: 'o', earsUp: 0.3 }); }
      }
      return o;
    }
    // ===== BUTTON: THE SAPLING (bars 22-25) =====
    Object.assign(o, { x: X_E, eyes: 'wide', mouth: 'o', brows: 'up', look: 0.9, lookY: 0.8 });
    const sp = saplingAt(t);
    if (t >= Y.sap[3]) {
      // pull back: delight at the new fruit; he leans in; lips pucker a hair away
      Object.assign(o, { eyes: 'wide', mouth: 'smile', brows: 'up', flush: 0.5, look: 0.9, lookY: -0.2 });
      if (t >= Y.leanIn[0] && sp && sp.fruit) {
        const L = ss(seg(t, Y.leanIn[0], Y.leanIn[1]));
        Object.assign(o, { lean: lerp(REST.lean, LEAN_E, L), headRot: lerp(0, HEAD_TILT, L), earsUp: 0.5 * L, eyes: 'normal', brows: 'up', look: 0.9, lookY: -0.3 });
        reach(o, sp.fruit, 4, L);
      }
    }
    if (t >= Y.whoosh) {
      // WHOOSH: the tree shoots up; his head follows, the neck stretching and stretching ... short again
      const f = ss(seg(t, Y.follow[0], Y.follow[1] + 0.25));
      Object.assign(o, { x: X_E, eyes: 'wide', mouth: 'o', brows: 'up', earsUp: 1, look: 0.4, lookY: -1, pucker: 0, headRot: lerp(HEAD_TILT, HEAD_TILT, f) });
      o.neckLen = lerp(390, FINAL.neckLen, f); o.neckThin = lerp(1, 0.5, f); o.lean = lerp(LEAN_E, FINAL.lean, f); o.bend = lerp(REST.bend, FINAL.bend, f);
      if (t < Y.follow[0]) { o.headRot = HEAD_TILT; o.lean = LEAN_E; }
      if (sp && sp.fruit && t >= Y.follow[0]) { o.eyes = 'normal'; reach(o, sp.fruit, 18, ss(seg(t, Y.follow[0] + 0.3, Y.follow[1] + 0.25))); }
      if (t >= Y.lookCam6) {
        // slow look to camera, ears droop, hold ... tummy growl, sheepish smile ... and up onto his tiptoes again
        const k = ss(seg(t, Y.lookCam6, Y.lookCam6 + 0.5));
        o.pucker *= 1 - k; o.look = lerp(0.9, 0, k); o.lookY = lerp(-0.3, 0, k); o.headRot = lerp(HEAD_TILT, -0.3, k); o.earsUp = lerp(0.5, -0.8, k); o.brows = 'sad'; o.mouth = 'wobble'; o.eyes = 'normal';
        if (t >= Y.growl3) { o.bellyBump = 0.6 * pulse(t, Y.growl3, 0.5); o.mouth = 'smile'; o.flush = 0.7; o.eyes = blink(t, Y.growl3 + 0.6) ? 'closed' : 'normal'; }
        if (t >= Y.tiptoe2) { o.tiptoe = ss(seg(t, Y.tiptoe2, Y.tiptoe2 + 0.35)); o.mouth = 'smile'; o.brows = 'up'; o.earsUp = 0.4; o.eyes = 'wide'; o.look = 0.6; o.lookY = -0.6; }
      }
    }
    return o;
  }

  // ---------------- poses and places, solved once from the real character ----------------
  // the bow: neck arched back over his rump in stages; k 0..1
  function BOW(k) { return { neckLen: lerp(390, 440, k), lean: lerp(REST.lean, -0.45, k), bend: lerp(REST.bend, -0.7, k), tipBend: lerp(0, -1.0, k), headRot: lerp(0, 2.6, k) }; }
  // the bonk contact pose (neck whipped forward, forehead flat on the bark)
  function BONK() { return { neckLen: 560, lean: 1.0, bend: 0.12, tipBend: 0.1, headRot: 2.7, hsx: 1.1, hsy: 0.8 }; }
  // where he stands for the bonk: the forehead touches the trunk exactly
  function bowX() {
    return once('bowX', () => {
      const trunkL = TR.x - 6 - 38;       // left edge of the bark at the contact height
      const xs = solve((x) => { const a = probe(Object.assign({}, REST, BONK(), { x })); return a.headTip[0]; }, 0, 700, trunkL);
      return xs;
    });
  }
  // the coil: k rings
  function COIL(k) { return { coil: Math.max(0.0011, k), coilR: 96, coilPitch: 112, coilTilt: 0.3, coilX: 100, coilRest: lerp(240, 40, k / 3), neckThin: lerp(1, 0.42, Math.min(1, k * 2)), lean: 0 }; }
  // he stands for the coil so his head passes the fruit with a hair to spare
  function coilX() { return once('coilX', () => FR.x - FR.r - 236 - 20 - 188); }
  const CLOUD = { x: 0, y: -420, s: 1.05 };
  // the flight: up from the ground to the cloud (contact at cloudHit), hang 1 beat, drop, land
  function flightY(t) {
    const top = once('flightTop', () => { // how high the body must go so his head pokes into the cloud bottom
      const a = probe(Object.assign({}, REST, { x: coilX(), neckLen: 640, lean: 0.02, bend: 0.04, neckThin: 0.8, earsUp: 1 }));
      return (a.headTop[1] - (CLOUD.y + 40));
    });
    if (t < Y.cloudHit) { const k = seg(t, Y.boing + F, Y.cloudHit); return { y: GR - top * (1 - Math.pow(1 - k, 2.2)), up: true }; }
    if (t < Y.drop) return { y: GR - top + 10 * Math.sin((t - Y.cloudHit) * 12) * (1 - seg(t, Y.cloudHit, Y.drop)), up: false };
    const k = seg(t, Y.drop, Y.land); return { y: GR - top * (1 - k * k), up: false };
  }
  // sitting under the fruit, head drooping forward right under it
  function SIT(k) { return { sit: k, lean: lerp(REST.lean, 0.95, k), bend: lerp(REST.bend, 0.55, k), tipBend: lerp(0, 0.7, k), headRot: lerp(0, -1.6, k), neckLen: 390 }; }
  function sitX() { return once('sitX', () => solve((x) => probe(Object.assign({}, REST, SIT(1), { x })).headTop[0], -200, 900, FR.x + 6)); }
  // after the seed: where he stands for the sapling, and the final long-neck stretch
  const SEED_X = 770, SAP_FY = 900;            // the sapling, and its fruit at nose height
  const SAP_H0 = GR - (SAP_FY - 64);
  const SAP_H1 = 1680;
  const LEAN_E = 0.45;
  const X_E = once('xE', () => solve((x) => probe(Object.assign({}, REST, { x, lean: LEAN_E, headRot: HEAD_TILT })).snout[0], -300, 800, SEED_X - 70 - 235));
  const FINAL = once('final', () => {
    const fy = GR - SAP_H1 + 64, target = [SEED_X - 70, fy];
    const base = Object.assign({}, REST, { x: X_E, neckThin: 0.5, headRot: HEAD_TILT, bend: 0.06 });
    // longest neck that still leaves his mouth below-left of the new fruit
    const L = solve((n) => probe(Object.assign({}, base, { neckLen: n, lean: 0.2 })).mouth[1], 600, 2200, fy + 110);
    const lean = solve((l) => probe(Object.assign({}, base, { neckLen: L, lean: l })).mouth[0], -0.2, 0.6, target[0] - 150);
    return { neckLen: L, lean, bend: 0.06 };
  });

  // ---------------- props at time t ----------------
  // the fruit: hanging (wobbles after the bonk, sways in the jiggle, spins after the boing, stem stretches), falls, bounces, gets eaten
  function fruitAt(t, hang) {
    if (t >= Y.plop) return null;
    const stemL = FR.y - FR.r * 0.95 - hang[1];
    let rot = 0.25 * wob(t, Y.peel, 7, 1.4) + 0.12 * wob(t, Y.sway, 6, 1.2);
    let spin = 0;
    if (t >= Y.boing + 0.2) spin = 3.5 * Math.PI * eo(seg(t, Y.boing + 0.2, Y.boing + 2.2));
    let L = stemL;
    if (t >= Y.tiks[0]) L = stemL + 46 * ratchet(t, Y.tiks[0], Y.stemSnap, 2);       // the stem stretches ... tik ... tik
    if (t < Y.stemSnap) { const x = hang[0] + Math.sin(rot) * (L + FR.r * 0.95), y = hang[1] + Math.cos(rot) * (L + FR.r * 0.95); return { x, y, r: FR.r, rot: rot + spin, stem: [hang, L], sparkle: t < Y.stretch1[0] ? seg(t, Y.ting, Y.ting + 0.2) : 0, glow: t < Y.stretch1[0] ? seg(t, Y.ting, Y.ting + 0.3) * (1 - seg(t, Y.stretch1[0] - 0.2, Y.stretch1[0])) : 0 }; }
    const o = giffy(Y.fruitHit), a = probe(o), top = a.headTop, x0 = hang[0], y0 = hang[1] + L + FR.r * 0.95;
    if (t < Y.fruitHit) { const k = seg(t, Y.stemSnap, Y.fruitHit); return { x: lerp(x0, top[0], k), y: lerp(y0, top[1] - FR.r * 0.75, k * k), r: FR.r, rot: 0, squash: -0.12 * k }; }
    if (t < Y.fruitHit + 4 * F) return { x: top[0], y: top[1] - FR.r * 0.62, r: FR.r, rot: 0, squash: 0.32 };     // contact: flat on his head
    // bounces straight up, then drops into his open mouth
    const k = seg(t, Y.fruitHit + 4 * F, Y.plop), m = probe(giffy(Y.plop - 0.01)).mouth, peak = top[1] - 420;
    const yUp = lerp(top[1] - FR.r * 0.7, peak, eo(seg(k, 0, 0.45))), yDn = lerp(peak, m[1] - 10, ei(seg(k, 0.45, 1)));
    return { x: lerp(top[0], m[0], seg(k, 0.4, 1)), y: k < 0.45 ? yUp : yDn, r: FR.r * lerp(1, 0.6, seg(k, 0.85, 1)), rot: k * 2, squash: k < 0.1 ? 0.3 * (1 - k / 0.1) : -0.1 };
  }
  function seedAt(t) {
    if (t < Y.pting || t >= Y.seedLand + 0.6) return null;
    const lip = once('lip', () => { const o = giffy(Y.pting - 0.01); return probe(o).lip || probe(o).mouth; });
    const k = seg(t, Y.pting, Y.seedLand), x = lerp(lip[0] + 20, SEED_X, k), y = lerp(lip[1], GR - 18, k) - 520 * Math.sin(Math.PI * k);
    if (t >= Y.seedLand) { const d = seg(t, Y.seedLand, Y.seedLand + 0.4); return { x: SEED_X, y: GR - 18 + 30 * eo(d), rot: Math.PI / 2, landed: true, a: 1 - d }; }
    return { x, y, rot: k * 9, landed: false };
  }
  function saplingAt(t) {
    if (t < Y.seedLand) return null;
    const g = t < Y.sap[0] ? 0.02 + 0.1 * seg(t, Y.seedLand, Y.seedLand + 0.3) : staged(t, Y.sap, 0.22);
    let H = SAP_H0;
    if (t >= Y.whoosh) { const w = ratchet(t, Y.whoosh, Y.whoosh + 6 * F, 3); H = lerp(SAP_H0, SAP_H1, w); }
    const topY = GR - lerp(90 * Math.min(1, g), H, cl(g - 2)), k4 = cl(g - 3);
    return { g, H, fruit: k4 > 0 ? { x: SEED_X - 70, y: topY + 64, r: FR.r * Math.max(0.2, k4) } : null };
  }

  // ---------------- draw the world at time t ----------------
  const dent = (t) => (inR(t, Y.bonk, Y.peel) ? 1 - seg(t, Y.bonk + 4 * F, Y.peel) : 0);
  function drawWorld(ctx, t) {
    const o = giffy(t);
    const A = probe(o);
    Set.sky(ctx, {});
    // THE cloud (bitten after the hit)
    const ch = inR(t, Y.cloudHit, Y.drop + 0.3), bitten = t >= Y.drop;
    Set.cloud(ctx, Object.assign({}, CLOUD, { x: coilX() + 80, squash: ch ? 0.25 * pulse(t, Y.cloudHit, 0.4) : 0, bite: bitten ? { x: -80, y: 52, r: 62 } : null, seed: 1300 }));
    Set.land(ctx, {});
    // the sapling and its fruit (behind the first tree, so the grown one stands behind it)
    const sp = saplingAt(t);
    if (sp) Set.sapling(ctx, { x: SEED_X, g: sp.g, H: sp.H });
    if (sp && sp.fruit) Set.fruit(ctx, Object.assign({}, sp.fruit, { sparkle: t >= Y.sap[3] && t < Y.whoosh ? 1 : 0 }));
    // the first tree
    const sway = t >= Y.sway && t < Y.jig[1] ? 0.06 * Math.sin((t - Y.sway) * 10) * Math.exp(-(t - Y.sway) * 1.2) : 0;
    const bul = inR(t, Y.bulge[0], Y.bulge[1]) ? { k: seg(t, Y.bulge[0], Y.bulge[1]), a: 1 } : null;
    const hang = Set.tree(ctx, { treeShake: 10 * pulse(t, Y.bonk, 0.35), dent: { y: BONK_Y(), k: dent(t) }, bulge: bul, sway });
    if (inR(t, Y.ripple[0], Y.ripple[1] + 0.1)) Set.ripple(ctx, TR.x - 60, o.x + 120, seg(t, Y.ripple[0], Y.ripple[1]));
    // the fruit and its stem
    const fr = fruitAt(t, hang);
    if (fr && fr.stem) Set.stem(ctx, hang[0], hang[1], fr.x - Math.sin(fr.rot - (fr.rot % (Math.PI * 2)) * 0) * 0, fr.y - FR.r * 0.95, t >= Y.tiks[0] ? lerp(1, 0.55, seg(t, Y.tiks[0], Y.stemSnap)) : 1);
    if (t >= Y.stemSnap && t < Y.stemSnap + 0.5) { const k = seg(t, Y.stemSnap, Y.stemSnap + 0.5); Set.stem(ctx, hang[0], hang[1], hang[0] + 6, hang[1] + 40 * (1 - k) + 14, 0.6); }   // the snapped stem curls back up
    // Giffy (ghost copies in the 2-frame smear)
    if (o.blur) { for (const [dx, a] of [[-60, 0.3], [-120, 0.15]]) { ctx.save(); ctx.globalAlpha = a; ctx.translate(dx, 30); Ch.twigs(ctx, Object.assign({}, o, { shadow: false })); ctx.restore(); } }
    Ch.twigs(ctx, o);
    // the fruit in front of him once it falls
    if (fr) Set.fruit(ctx, fr);
    // the cloud beard: a cloud chunk round his chin, then sneezed off in three puffs
    if (t >= Y.cloudHit + 4 * F && t < Y.pff + 0.8) {
      const c = A.chin, k = seg(t, Y.pff, Y.pff + 0.8);
      if (t < Y.pff) Set.cloud(ctx, { x: c[0] + 4, y: c[1] + 50, s: 0.6, seed: 1310, squash: 0.03 * Math.sin(t * 6) });
      else for (let i = 0; i < 3; i++) { ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, c[0] - 60 - 260 * k * (1 + i * 0.4), c[1] + 30 + (i - 1) * 50 - 80 * k, 44 * (1 - 0.3 * k), 36 * (1 - 0.3 * k), { fill: '#FFFFFF', lw: 5, seed: 1320 + i, stroke: '#22150F' }); ctx.restore(); }
    }
    // the seed
    const sd = seedAt(t);
    if (sd && t < Y.seedLand) {
      for (let i = 1; i <= 5; i++) { const q = seedAt(t - i * 0.03); if (q) { ctx.save(); ctx.globalAlpha = 0.8 - i * 0.14; G.star(ctx, q.x, q.y, 9 - i, { fill: '#FFF6A0', seed: 1330 + i, lw: 2 }); ctx.restore(); } }
      Set.seed(ctx, sd.x, sd.y, sd.rot, 1.15);
    } else if (sd && sd.landed) { ctx.save(); ctx.globalAlpha = sd.a; Set.seed(ctx, sd.x, sd.y, sd.rot, 1.15); ctx.restore(); }
    // hits: stars and lines at each contact
    if (inR(t, Y.bonk, Y.bonk + 0.7)) Set.bonk(ctx, A.headTip[0] + 10, A.headTip[1], seg(t, Y.bonk, Y.bonk + 0.7), Math.PI, 1);
    if (inR(t, Y.fruitHit, Y.fruitHit + 0.7)) Set.bonk(ctx, A.headTop[0], A.headTop[1] - 20, seg(t, Y.fruitHit, Y.fruitHit + 0.7), -Math.PI / 2, 0.9);
    if (inR(t, Y.cloudHit, Y.cloudHit + 0.6)) for (let i = 0; i < 6; i++) { const k = seg(t, Y.cloudHit, Y.cloudHit + 0.6), a = -Math.PI + i * Math.PI / 5; ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, A.headTop[0] + Math.cos(a) * (120 + 200 * k), A.headTop[1] - 20 + Math.sin(a) * (60 + 140 * k), 30, 24, { fill: '#FFFFFF', lw: 4, seed: 1340 + i, stroke: '#22150F' }); ctx.restore(); }
    // tummy growl lines (hook, and the growls later)
    for (const [t0, d] of [[0, 1.0], [Y.growl2, 0.5], [Y.growl3, 0.5]]) if (inR(t, t0, t0 + d)) { const b = A.belly, k = ((t - t0) * 3) % 1; ctx.save(); ctx.globalAlpha = 1 - seg(t, t0 + d - 0.2, t0 + d); for (let i = 0; i < 3; i++) { const a = 0.5 + i * 0.5; G.line(ctx, [[b[0] + Math.cos(a) * (120 + 20 * k), b[1] + Math.sin(a) * (70 + 14 * k)], [b[0] + Math.cos(a) * (160 + 20 * k), b[1] + Math.sin(a) * (96 + 14 * k)]], { lw: 7, color: '#22150F', seed: 1360 + i }); } ctx.restore(); }
    // dust
    Set.dust(ctx, o.x, GR, seg(t, Y.snap + 5 * F, Y.snap + 0.6));
    Set.dust(ctx, o.x, GR, seg(t, Y.land, Y.land + 0.6), 1.2);
    Set.dust(ctx, SEED_X, GR, seg(t, Y.seedLand, Y.seedLand + 0.4), 0.4);
    // the PTING sparkle at his lips
    if (inR(t, Y.pting, Y.pting + 0.3) && A.mouth) { const k = seg(t, Y.pting, Y.pting + 0.3); ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; G.line(ctx, [[A.mouth[0] + 60 + Math.cos(a) * 30, A.mouth[1] + Math.sin(a) * 30], [A.mouth[0] + 60 + Math.cos(a) * (60 + 40 * k), A.mouth[1] + Math.sin(a) * (60 + 40 * k)]], { lw: 6, color: '#22150F', seed: 1350 + i }); } ctx.restore(); }
    return { A, o, fr, sp };
  }
  const BONK_Y = () => once('bonkY', () => probe(Object.assign({}, REST, BONK(), { x: bowX() })).headTip[1]);

  // ---------------- the shots ----------------
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const ECU_TUM = { cx: X_A + 20, cy: GR - 230, z: 2.5 };
  const TOP = once('top', () => { const a = probe(A1), x0 = a.head[0] - 250, x1 = FR.x + 90; return { cx: (x0 + x1) / 2, cy: (a.head[1] + FR.y) / 2 + 60, z: Math.min(1.45, 880 / (x1 - x0)) }; });
  const BODY = { cx: 450, cy: 1110, z: 0.98 };
  const BODY_B = { cx: 365, cy: 1150, z: 0.78 };
  const TALL = { cx: 560, cy: 820, z: 0.7 };
  function camAt(t) {
    if (t < Y.tilt[0]) return ECU_TUM;
    if (t < Y.stretch1[0]) return camLerp(ECU_TUM, TOP, ss(seg(t, Y.tilt[0], Y.tilt[1])));
    if (t < B(3)) return TOP;
    if (t < B(7)) return BODY;
    if (t < Y.jig[0] - 1.0) {
      if (t < Y.bonk) return camLerp(BODY, BODY_B, ss(seg(t, Y.step[0], Y.bow[0])));
      if (t < Y.tiltUp[0]) return BODY_B;
      return camLerp(BODY_B, TALL, ss(seg(t, Y.tiltUp[0], Y.sway)));
    }
    const JIG = { cx: 420, cy: 1080, z: 1.0 };
    if (t < Y.jig[0] - 0.1) return TALL;
    if (t < B(12)) return camLerp(TALL, JIG, ss(seg(t, Y.jig[0] - 0.1, Y.jig[0] + 0.25)));
    if (t < Y.boing) return camLerp(JIG, BODY, ss(seg(t, B(12), B(12, 3))));
    if (t < Y.land + 0.5) {
      // follow him up to the cloud and back down (never an empty frame)
      const a = probe(giffy(t)), hy = a.head[1];
      return { cx: 560, cy: Math.min(BODY.cy, hy + 300), z: lerp(BODY.z, 0.9, seg(t, Y.boing, Y.boing + 0.3)) };
    }
    if (t < B(17)) { const k = ss(seg(t, Y.beard - 0.1, Y.beard + 0.4)); const a = probe(giffy(Y.beard)); return camLerp({ cx: 560, cy: BODY.cy, z: 0.9 }, { cx: a.head[0] + 20, cy: a.head[1] + 160, z: 1.5 }, k); }   // push in on the beard
    if (t < Y.pting + 0.15) { const k = ss(seg(t, B(17), B(17, 2))); const a = probe(giffy(Y.beard)); return camLerp({ cx: a.head[0] + 20, cy: a.head[1] + 160, z: 1.5 }, { cx: 560, cy: 1080, z: 1.05 }, k); }
    if (t < Y.seedLand) { const k = ss(seg(t, Y.pting + 0.15, Y.seedLand - 0.2)), k2 = ss(seg(t, Y.seedLand - 0.3, Y.seedLand)); return camLerp({ cx: lerp(560, 640, k), cy: lerp(1080, 1050, k), z: 1.05 }, { cx: SEED_X + 30, cy: GR - 100, z: 2.4 }, k2); }   // follow the seed's arc, then down to it
    const ECU_SEED = { cx: SEED_X + 30, cy: GR - 100, z: 2.4 };
    if (t < Y.sap[3]) return camLerp(ECU_SEED, { cx: SEED_X - 60, cy: GR - 300, z: 1.6 }, ss(seg(t, Y.sap[1], Y.sap[3])));
    if (t < Y.whoosh) return camLerp({ cx: SEED_X - 60, cy: GR - 300, z: 1.6 }, { cx: 600, cy: 1110, z: 0.98 }, ss(seg(t, Y.sap[3], Y.leanIn[0])));
    const FIN = { cx: 600, cy: 760, z: 0.56 };
    if (t < Y.lookCam6) return camLerp({ cx: 600, cy: 1110, z: 0.98 }, FIN, ss(seg(t, Y.whoosh, Y.whoosh + 0.4)));
    const a = probe(giffy(Y.growl3)); const FACE = { cx: a.head[0] + 40, cy: a.head[1] + 360, z: 0.95 };
    if (t < Y.tiptoe2) return camLerp(FIN, FACE, ss(seg(t, Y.lookCam6, Y.growl3)));
    return FACE;
  }
  function shake(t) {
    let a = 0;
    a += 16 * pulse(t, Y.bonk, 2 * F + 0.05);
    a += 10 * pulse(t, Y.snap + 5 * F, 0.12);
    a += 10 * pulse(t, Y.fruitHit, 0.15);
    a += 8 * pulse(t, Y.cloudHit, 0.12);
    a += 8 * pulse(t, Y.land, 0.12);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  // the series ending: GIFFY (G, I, F are his neck), then Subscribe for more
  function endCard(ctx, t) {
    const lt = t - Y.logo;
    Set.cam(ctx, 540, 960, 1, (c) => { Set.sky(c, { sunset: 0 }); Set.land(c, {}); });
    const s = 0.86, x = (G.W - 1060 * s) / 2 + 26, y = 1010;
    Logo.jiffy(ctx, x, y, lt, s, { eyes: lt > 1.7 && lt < 1.9 ? 'happy' : 'normal', mouth: 'smile', brows: 'up' });
    if (t >= Y.subscribe) G.text(ctx, 'Subscribe for more', G.W / 2, 1190, { size: 84, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: seg(t, Y.subscribe, Y.subscribe + 0.25), stroke: '#22150F', strokeW: 10 });
  }
  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      if (t >= Y.logo) { endCard(ctx, t); return; }
      const TH = typeof process !== 'undefined' && process.env.THUMB;
      const tt = TH ? +TH : t;
      const c = TH && process.env.THUMBCAM ? JSON.parse(process.env.THUMBCAM) : camAt(tt), sh = TH ? [0, 0] : shake(tt);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, tt));
      ctx.restore();
      if (TH) { G.text(ctx, 'YUM!', G.W / 2, 400, { size: 250, fam: 'Bungee', weight: '400', color: '#FF5A4E', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18, boil: 0 }); return; }
      // Glow Films mark, small, the first 20 frames only
      if (t < 21 / 24) G.text(ctx, 'Glow Films', 80, 300, { size: 64, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: 1 - seg(t, 14 / 24, 21 / 24), stroke: '#22150F', strokeW: 9 });
    },
  });
  globalThis.YUM = { giffy, camAt, probe, fruitAt, seedAt, saplingAt, bowX, coilX, sitX, FINAL, A1, A2, SAP_H0 };
})();
