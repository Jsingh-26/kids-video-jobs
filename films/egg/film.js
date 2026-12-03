// EGG! (Bola and Pico, episode 2): the picture. One sunny temple clearing (set.js), the pose of everything at
// time t, framed by a few camera positions. Every time comes from score.js, so music and picture share a clock.
// Pico finds a perfect round "egg" and sits on it to hatch it. It is Bola, curled up for a nap.
// Cute only: no teeth, no anger, no spiral eyes, no water. Every hit shows contact on the impact frame.
(function () {
  const SC = globalThis.SCORE, B = SC.B, Y = SC.sync, BT = SC.BEAT, F = 1 / SC.FPS;
  const Set = globalThis.Set_, GR = Set.GR, AR = Set.ARCH;
  const R = Ch.BOLA_R;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const bo = (x) => { const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : x >= 1 ? 1 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };   // back-out: a pop with overshoot
  const lerp = (a, b, k) => a + (b - a) * k;
  const inR = (t, a, b) => t >= a && t < b;
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  const wob = (t, t0, f = 9, damp = 4) => (t < t0 ? 0 : Math.exp(-(t - t0) * damp) * Math.sin((t - t0) * f));
  const blinkAt = (t, t0) => inR(t, t0, t0 + 3 * F);
  // piecewise path through [time, value] keys, eased (ss) between keys
  const path = (t, keys, ease = ss) => { if (t <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], ease(seg(t, keys[i - 1][0], keys[i][0]))); return keys[keys.length - 1][1]; };
  const lin = (x) => x;

  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probeB = (o) => Ch.bola(scratch, Object.assign({}, o, { shadow: false }));
  const probeP = (o) => Ch.pico(scratch, Object.assign({}, o, { shadow: false }));
  // move a pose so its anchor lands on a target point
  const placeP = (o, anchor, tgt) => { const a = probeP(Object.assign({}, o, { x: 0, y: 0 }))[anchor]; return Object.assign(o, { x: tgt[0] - a[0], y: tgt[1] - a[1] }); };
  const placeB = (o, anchor, tgt) => { const a = probeB(Object.assign({}, o, { x: 0, y: 0 }))[anchor]; return Object.assign(o, { x: tgt[0] - a[0], y: tgt[1] - a[1] }); };
  const memo = new Map();
  const once = (key, fn) => { if (!memo.has(key)) memo.set(key, fn()); return memo.get(key); };

  // ---------------- the world ----------------
  const STONE = Set.STONE.x, NAP = 960, HOME = STONE + 2 * R;   // after the roll home the ball rests touching the stone ball
  const STAND = { face: 1, legs: [1, 1, 1, 1], stand: 1, head: 1, dome: 1, tail: 1, eyes: 'normal', mouth: 'smile', earsUp: 0 };
  const BALL = { face: 1, legs: [0, 0, 0, 0], stand: 0, head: 0, dome: 0, tail: 0, eyes: 'closed', mouth: 'sleep' };
  const SLEEPY = { eyes: 'normal', lid: 0.42, mouth: 'smile' };
  const PLANT_X = 1235, FLOP_X = 790, DART_X = 3260;
  // Bola's walk: [time, x]
  const WALK = [[B(10, 2), NAP], [B(11, 3), 1450], [B(11, 4), 1460], [B(12, 2), 1860], [Y.hush, 1905], [Y.bonk1, 1914], [B(13, 2), 2150], [Y.landBack, 2760], [B(14, 3), 3000]];
  const walkX = (t) => path(t, WALK, lin);

  // ---------------- Bola at time t ----------------
  function bola(t) {
    // ===== opening and hook: standing, the yawn, the curl in three stages =====
    if (t < Y.curl[2] + 0.4) {
      const o = Object.assign({ x: NAP, y: GR }, STAND, { tailWag: 0.6 });
      if (t >= Y.yawn) { Object.assign(o, { eyes: 'closed', mouth: 'oo', headRot: -0.18 * (1 - seg(t, Y.curl[0], Y.curl[0] + 0.2)), earsUp: -0.2 }); }
      // stage 1: snout tucks in; stage 2: ears fold, legs pull in; stage 3: perfect ball, rocks once and settles
      const k1 = eo(seg(t, Y.curl[0], Y.curl[0] + 0.25)), k2 = eo(seg(t, Y.curl[1], Y.curl[1] + 0.25)), k3 = eo(seg(t, Y.curl[2], Y.curl[2] + 0.2));
      if (k1 > 0) { o.head = lerp(1, 0.38, k1); o.mouth = 'sleep'; }
      if (k2 > 0) { o.head = lerp(0.38, 0, k2); const l = 1 - k2; o.legs = [l, l, l, l]; o.stand = l; o.tail = l; }
      if (k3 > 0) { o.dome = 1 - k3; o.roll = 0.14 * wob(t, Y.curl[2] + 0.15, 14, 6); }
      return o;
    }
    const o = Object.assign({ x: NAP, y: GR }, BALL);
    // ===== the three tries: the ball turns under Pico, rocks back =====
    if (t < B(7)) {
      o.roll = path(t, [[Y.sit1 + 0.25, 0], [Y.tip[0] + 0.25, 0.12], [Y.tip[1] + 0.25, 0.3], [Y.plant, 0.34], [Y.pedal, 0.34], [Y.pedal + 0.4, 0]]) + 0.06 * wob(t, Y.pedal + 0.4, 12, 5);
      o.roll += path(t, [[Y.sit2 + 0.1, 0], [Y.flop - 0.1, -0.22], [Y.flop + 0.4, 0]]) + 0.1 * Math.sin((t - Y.wobble[0]) * 12.6) * (inR(t, Y.wobble[0], Y.balanced) ? 1 : 0) * (1 - seg(t, Y.wobble[1], Y.balanced));
      o.x = NAP + o.roll * R * 0.3;
      return o;
    }
    // ===== the egg grows legs: twitch, wiggle, four legs one per beat, the snout =====
    if (t < Y.stand) {
      if (inR(t, Y.twitch, Y.twitch + 4 * F)) o.y = GR - 6;
      if (inR(t, Y.wiggle, Y.wiggle + 0.5)) o.roll = 0.07 * Math.sin((t - Y.wiggle) * 40);
      const order = [3, 2, 0, 1];   // front near, front far, back near, back far
      o.legs = [0, 0, 0, 0];
      order.forEach((li, i) => { o.legs[li] = bo(seg(t, Y.legs[i], Y.legs[i] + 4 * F)); });
      const hk = bo(seg(t, Y.snout, Y.snout + 3 * F));
      if (hk > 0) Object.assign(o, SLEEPY, { head: 0.78 * hk, earsUp: 0.5 * hk });
      if (t >= Y.beetle) { o.sniff = 1; o.lookY = 0.3; o.look = 0.6; }
      return o;
    }
    // ===== the ride: stands, walks right after the beetle, under the arch =====
    if (t < Y.landBack + 0.6 && t < B(14)) {
      const k = eo(seg(t, Y.stand, Y.stand + 0.3));
      Object.assign(o, SLEEPY, { head: lerp(0.78, 0.9, k), stand: k, legs: [1, 1, 1, 1], dome: 0.55 * k, tail: k, earsUp: 0.5 });
      o.x = walkX(t);
      o.walk = (o.x - NAP) / 150;
      if (inR(t, Y.snuffle, Y.snuffle + 0.5)) { o.sniff = 1; o.headRot = 0.25; o.headDy = 10; }
      if (t >= Y.underArch - 0.1 && t < Y.landBack) o.earsUp = lerp(0.5, -1.2, ss(seg(t, Y.underArch - 0.1, Y.underArch + 0.1)));   // ears flick down to pass under
      if (t >= Y.landBack) o.earsUp = lerp(-1.2, 0.5, ss(seg(t, Y.landBack, Y.landBack + 0.3)));
      return o;
    }
    // ===== the beetle stop, nose to nose, the startle jump =====
    if (t < Y.grab) {
      Object.assign(o, SLEEPY, { head: 0.9, stand: 1, legs: [1, 1, 1, 1], dome: 0.55, tail: 1, earsUp: 0.5 });
      o.x = walkX(t); o.walk = (o.x - NAP) / 150;
      if (t < B(14, 3)) o.tailWag = 1.5;
      if (t >= B(14, 3)) { o.sniff = t < Y.lean[2] ? 1 : 0; o.lookY = 0.2; }
      if (t >= Y.nose) { o.lid = 1; o.eyes = 'normal'; o.look = 0.7; o.lookY = -0.6; o.mouth = 'puff'; o.sniff = 0; }
      for (const b of Y.blinks) if (blinkAt(t, b)) o.eyes = 'closed';
      if (t >= Y.jump) {
        // startle: ears up (2 frames), eyes pop (2 frames), then straight up, legs rigid
        o.earsUp = 1.2; if (t >= Y.jump + 2 * F) { o.eyes = 'pop'; o.mouth = 'oo'; o.brows = 'high'; o.look = 0; o.lookY = 0; }
        const up = Y.jump + 4 * F, peak = Y.squashP, down = Y.bolaLand;
        if (t >= up) {
          o.legsAir = 1;
          const h = t < peak ? 300 * eo(seg(t, up, peak)) : t < peak + 2 * F ? 300 : 300 * (1 - ei(seg(t, peak + 2 * F, down)));
          o.y = GR - h; o.shadowDy = h; o.shadowS = 1 - h / 600;
        }
        if (t >= down) { o.legsAir = 0; o.y = GR; o.shadowDy = 0; o.shadowS = 1; const sq = pulse(t, down, 0.2); o.sy = 1 - 0.18 * sq; o.sx = 1 + 0.15 * sq; o.eyes = 'normal'; o.brows = 'up'; o.mouth = 'o'; o.look = t < down + 0.25 ? -0.8 : 0.8; o.lookY = 0; }
        if (t >= Y.shadow) { o.look = 0.5; o.lookY = -1; o.earsUp = 0.8; }
        if (t >= Y.dart) { o.eyes = 'wide'; o.lookY = -0.3; o.look = 1; o.earJig = 1.2 * (1 - seg(t, Y.dart, Y.droop)); o.sy = 1 - 0.06 * pulse(t, Y.dart, 0.2); }
        if (t >= Y.droop) { o.eyes = 'normal'; o.look = 0; o.lookY = 0; o.mouth = 'smile'; o.flush = 0.7; o.earJig = 0; o.brows = 'up'; }
      }
      return o;
    }
    // ===== the tug: Bola grabs Pico's tail in his mouth, pulls in three stages, POP, curls and rolls home =====
    if (t < Y.pop) {
      const P = picoDart(t);
      const tail = probeP(P).tailTip;
      Object.assign(o, { head: 1, stand: 1, legs: [1, 1, 1, 1], dome: 0.55, tail: 1, earsUp: 0.3, eyes: 'normal', mouth: 'puff', look: 0.6, lookY: -0.4 });
      const k = eo(seg(t, Y.grab, Y.grab + 0.4));
      const lean = path(t, [[Y.pull[0], 0], [Y.pull[0] + 0.15, -0.08], [Y.pull[1], -0.08], [Y.pull[1] + 0.15, -0.16], [Y.pull[2], -0.16], [Y.pull[2] + 0.15, -0.28]]);
      o.rotAll = lean; o.headRot = -0.35 * k; o.snoutAng = -0.25 * k;
      if (t >= Y.pull[0]) { o.eyes = 'squeeze'; o.flush = 0.5 + 0.5 * seg(t, Y.pull[0], Y.pop); }
      if (t >= Y.pull[2]) { o.x += Math.sin(t * 90) * 2; }
      placeB(o, 'nose', [lerp(DART_X - 260, tail[0], k), lerp(GR - 140, tail[1], k)]);
      o.y = GR;   // feet stay on the ground: only x follows the tail
      o.walk = t < Y.grab + 0.4 ? (o.x - NAP) / 150 : null;
      return o;
    }
    if (t < Y.cut) {
      // POP: tumbles back and curls in 3 stages of 3 frames, then rolls left under the arch
      const x0 = popX();
      const c1 = seg(t, Y.pop, Y.pop + 3 * F), c2 = seg(t, Y.pop + 3 * F, Y.pop + 6 * F), c3 = seg(t, Y.pop + 6 * F, Y.pop + 9 * F);
      Object.assign(o, { head: 1 - c1, stand: 1 - c2, legs: [1 - c2, 1 - c2, 1 - c2, 1 - c2], tail: 1 - c2, dome: 0.55 * (1 - c3), eyes: 'pop', earsUp: 1 });
      o.x = rollX(t, x0); o.roll = -(x0 - o.x) / R;
      return o;
    }
    // ===== home: the ball rolls in and stops against the stone ball; uncurls; the truth; the button =====
    if (t < Y.uncurl[0]) {
      o.x = path(t, [[Y.cut, 1500], [Y.meet, HOME]], eo); o.roll = -(1500 - o.x) / R + 0.12 * wob(t, Y.meet + 3 * F, 16, 6);
      if (inR(t, Y.meet, Y.meet + 3 * F)) o.sx = 0.94;
      return o;
    }
    const u1 = bo(seg(t, Y.uncurl[0], Y.uncurl[0] + 4 * F)), u2 = bo(seg(t, Y.uncurl[1], Y.uncurl[1] + 4 * F)), u3 = eo(seg(t, Y.uncurl[2], Y.uncurl[2] + 0.25));
    o.x = HOME; o.roll = -(1500 - HOME) / R;
    if (u1 > 0) { o.head = 0.4 * u1; o.eyes = 'normal'; o.mouth = 'smile'; }
    if (u2 > 0) { o.head = lerp(0.4, 1, u2); o.earsUp = u2; }
    if (u3 > 0) { o.legs = [u3, u3, u3, u3]; o.stand = u3; o.dome = 0.6 * u3; o.tail = u3; o.roll = lerp(o.roll, 0, u3); o.x = lerp(HOME, HOME + 50, u3); }
    if (t >= Y.uncurl[2] + 0.25) { o.roll = 0; o.rotAll = 0.08 * Math.sin((t - Y.uncurl[2] - 0.25) * 30) * (1 - seg(t, Y.uncurl[2] + 0.25, Y.wave)); o.tailWag = 1.5; o.earsUp = 0.6; }
    if (t >= Y.wave) { o.look = -0.9; o.lookY = -0.2; }
    if (t < Y.bump - 0.4) {
      if (t >= Y.blush + 0.5) { o.eyes = 'happy'; o.mouth = 'giggle'; o.y = GR - 6 * Math.abs(Math.sin(t * 14)); o.rotAll = 0.1; }
      return o;
    }
    // the button: turns, snout bumps the stone ball, gasp, climbs up, broods
    o.face = -1; o.look = 1; o.lookY = 0.2; o.tailWag = 0;
    const bx = once('bumpX', () => { const q = Object.assign({}, STAND, { dome: 0.6, face: -1, x: 0, y: GR }); const n = probeB(q).nose; return STONE + R + 6 - n[0]; });
    o.x = path(t, [[Y.bump - 0.4, HOME + 50], [Y.bump, bx]], eo);
    if (t >= Y.bump) o.x += 8 * pulse(t, Y.bump, 0.15);
    if (t >= Y.squint) { o.lid = 0.45; o.sniff = 1; }
    if (t >= Y.gasp) { o.lid = 1; o.eyes = 'pop'; o.earsUp = 1.2; o.mouth = 'oo'; o.sniff = 0; o.brows = 'high'; }
    if (t >= Y.climbB) {
      // two steps up onto the stone ball, then the brood pose (Pico's pose, on Bola)
      const k1 = eo(seg(t, Y.climbB, Y.climbB + 0.2)), k2 = eo(seg(t, Y.climbB + 0.25, Y.brood2));
      o.x = lerp(bx, lerp(STONE + 60, STONE, k2), k1); o.y = lerp(GR, lerp(GR - 120, GR - 2 * R + 6, k2), k1); o.rotAll = 0.45 * k1 * (1 - k2);
      o.face = k2 > 0.5 ? 1 : -1; o.noShadow = 1;
      if (t >= Y.brood2) Object.assign(o, { eyes: 'closed', mouth: 'smile', brows: 'up', headRot: -0.15, legs: [0.3, 0.3, 0.3, 0.3], stand: 0.4, dome: 1, sx: 1.08, sy: 0.94, flush: 0.8, earsUp: 0.8, look: 0 });
      if (t >= Y.brood2 + 0.2 && t < Y.brood2 + 0.45) o.mouth = 'o';
    }
    return o;
  }
  const popX = () => once('popX', () => bola(Y.pop - 1e-4).x);
  // the rolling ball after the POP: fast left, passes under the arch (the bonk 2 at Pico's x = 2732 at Y.bonk2)
  const rollX = (t, x0) => path(t, [[Y.pop + 6 * F, x0], [Y.bonk2, 2732], [Y.cut, 1900]], lin);

  // ---------------- Pico at time t ----------------
  // sitting on Bola: his seat is Bola's top, a little behind the middle
  function seatOn(bo_, dx = -40) { const a = probeB(bo_); return [a.top[0] + dx * (bo_.face ?? 1), a.top[1] + 8]; }
  const SIT = { sit: 1, pivot: [0, 0] };
  function pico(t) {
    const o = { x: 2300, y: GR, face: -1, eyes: 'normal', crest: 0.3, mouth: 'smile' };
    // ===== hook: hops in, "an egg!", love =====
    if (t < Y.tiptoe) {
      const hops = [[Y.hops[0], 2250, 1780], [Y.hops[1], 1780, 1330]];
      o.x = 2300;
      for (const [t0, a, b] of hops) if (t >= t0) { const k = seg(t, t0, t0 + 0.5); o.x = lerp(a, b, k); o.y = GR - 90 * Math.sin(Math.PI * k); o.hopLegs = k > 0 && k < 1; if (k >= 1) { const sq = pulse(t, t0 + 0.5, 0.15); o.bsy = 1 - 0.12 * sq; } }
      if (t >= Y.take1) { o.crest = 1.1 * bo(seg(t, Y.take1, Y.take1 + 3 * F)); o.eyes = 'pop'; o.beakOpen = 0.45; o.bsy = 1 + 0.08 * (1 - seg(t, Y.take1 + 0.1, Y.take1 + 0.4)); o.brows = 'high'; }
      if (t >= Y.love1) { o.eyes = 'wide'; o.flush = 1; o.wingUp = 0.3; o.beakOpen = 0; o.crest = 0.8; o.brows = 'up'; o.look = t < Y.love1 + 0.17 ? 1 : t < Y.love1 + 0.34 ? -1 : 0; }
      return o;
    }
    // ===== the three tries =====
    if (t < B(7)) {
      if (t < Y.sit1) {
        // tiptoe over, pat pat with the beak tip
        o.x = path(t, [[Y.tiptoe, 1330], [Y.pats[0] - 0.05, 1130]]); o.y = GR - 8 * Math.abs(Math.sin((t - Y.tiptoe) * 18)) * (t < Y.pats[0] ? 1 : 0);
        o.eyes = 'wide'; o.crest = 0.7; o.flush = 0.6;
        for (const p of Y.pats) o.rot = (o.rot || 0) + 0.32 * pulse(t, p, 0.2);
        return o;
      }
      const seat = [NAP, GR - 2 * R + 2];
      if (t < Y.plant) {
        // try 1: hop up, turn to face right, sit proud; tips forward in two stages
        const k = seg(t, Y.sit1, Y.sit1 + 0.3);
        if (k < 1) { o.x = lerp(1130, seat[0], k); o.y = lerp(GR, seat[1], k) - 120 * Math.sin(Math.PI * k); o.face = k < 0.5 ? -1 : 1; o.hopLegs = true; o.sit = ss(seg(k, 0.6, 1)); o.pivot = [0, 0]; return o; }
        Object.assign(o, SIT, { x: seat[0], y: seat[1], face: 1, eyes: 'happy', crest: 1, bsx: 1.05, mouth: 'smile' });
        const r = path(t, [[Y.tip[0], 0], [Y.tip[0] + 0.25, 0.35], [Y.tip[1], 0.35], [Y.tip[1] + 0.25, 0.8]]);
        o.rot = r; o.x = seat[0] + 30 * r;
        if (t >= Y.tip[0]) { o.eyes = 'wide'; o.flap = 1; o.wingUp = 0.5; o.crest = 1; o.brows = 'up'; o.mouth = 'o'; o.sit = 1 - 0.5 * seg(t, Y.tip[1], Y.plant); }
        if (t >= Y.tip[1] + 0.25) {
          // the last 6 frames: the fall, beak first, to the planted pose
          const kk = ei(seg(t, Y.tip[1] + 0.25, Y.plant));
          const from = once('tipFrom', () => probeP(Object.assign({}, o, { rot: 0.8, x: seat[0] + 24, y: seat[1], sit: 0.5 })).beakTip);
          const q = Object.assign({}, o, { rot: lerp(0.8, 1.95, kk), sit: 0.5 * (1 - kk), pivot: [0, -150] });
          return placeP(q, 'beakTip', [lerp(from[0], PLANT_X, kk), lerp(from[1], GR + 6, kk)]);
        }
        return o;
      }
      if (t < Y.unplant + 0.2) {
        // L1: beak planted, feet in the air; contact held 4 frames, then pedal
        const sq = inR(t, Y.plant, Y.plant + 4 * F) ? 1 : 0;
        const q = Object.assign(o, { face: 1, rot: 1.95, pivot: [0, -150], legsUp: 1, pedal: t >= Y.pedal ? 1 : 0, eyes: 'pop', crest: 1, bsy: 1 - 0.15 * sq, bsx: 1 + 0.1 * sq, noShadow: 1, brows: 'high' });
        if (t >= Y.plant + 4 * F) { q.eyes = 'wide'; q.brows = 'up'; }
        if (t >= Y.unplant) { const k = eo(seg(t, Y.unplant, Y.unplant + 0.2)); q.rot = lerp(1.95, 0, k); q.legsUp = k < 0.5 ? 1 : 0; q.pedal = 0; q.wingUp = 0.6; }
        return placeP(q, 'beakTip', [PLANT_X, GR + 6 - (t >= Y.unplant ? 40 * eo(seg(t, Y.unplant, Y.unplant + 0.2)) : 0)]);
      }
      if (t < Y.flop) {
        // try 2, faster: hop on, slides off the back
        const fromX = once('unplantX', () => pico(Y.unplant + 0.199).x);
        const k = seg(t, Y.unplant + 0.2, Y.sit2 + 0.25);
        if (k < 1) { o.x = lerp(fromX, seat[0], k); o.y = lerp(GR, seat[1], k) - 100 * Math.sin(Math.PI * k); o.face = 1; o.hopLegs = true; o.sit = k; o.pivot = [0, 0]; o.eyes = 'normal'; o.crest = 0.6; return o; }
        Object.assign(o, SIT, { x: seat[0], y: seat[1], face: 1, eyes: 'happy', crest: 0.7 });
        const kk = ei(seg(t, Y.sit2 + 0.25, Y.flop));
        o.rot = -1.57 * kk; o.x = lerp(seat[0], FLOP_X + 40, kk); o.y = lerp(seat[1], GR - 60, kk); o.sit = 1 - kk; o.eyes = kk > 0.2 ? 'wide' : 'happy'; o.flap = kk > 0.2 ? 1 : 0; o.legsUp = kk > 0.5 ? 1 : 0;
        return o;
      }
      if (t < Y.climb) {
        // flat on his back: contact held 3 frames; blink; crest pops up (idea)
        const sq = inR(t, Y.flop, Y.flop + 3 * F) ? 1 : 0;
        const q = Object.assign(o, { face: 1, rot: -1.57, legsUp: 1, eyes: 'wide', crest: 0.5, bsy: 1 - 0.14 * sq, bsx: 1 + 0.06 * sq, noShadow: 1, brows: 'up' });
        if (blinkAt(t, Y.idea - 0.25)) q.eyes = 'closed';
        if (t >= Y.idea) { q.crest = 1.1 * bo(seg(t, Y.idea, Y.idea + 3 * F)); q.eyes = 'normal'; q.lookY = -1; q.brows = 'high'; }
        return placeP(q, 'body', [FLOP_X, GR - 74]);
      }
      // try 3: climbs on, wings out like a tightrope walker, balanced, fluffs into the brood pose
      const k = seg(t, Y.climb, Y.climb + 0.3);
      if (k < 1) { o.x = lerp(FLOP_X, seat[0], k); o.y = lerp(GR, seat[1], k) - 110 * Math.sin(Math.PI * k); o.face = 1; o.hopLegs = true; o.crest = 0.8; o.eyes = 'normal'; return o; }
      Object.assign(o, { x: seat[0], y: seat[1], face: 1, wingUp: 0.95, crest: 0.8, eyes: 'wide', pivot: [0, 0] });
      o.rot = 0.28 * Math.sin((t - Y.wobble[0]) * 12.6) * (1 - seg(t, Y.wobble[1], Y.balanced));
      if (t >= Y.balanced) { o.eyes = 'happy'; o.bsx = 1.05; o.crest = 1; o.wingUp = lerp(0.95, 0.2, seg(t, Y.balanced, Y.brood)); }
      if (t >= Y.brood) { const kb = eo(seg(t, Y.brood, Y.brood + 0.25)); Object.assign(o, { sit: kb, bsx: lerp(1.05, 1.16, kb), bsy: lerp(1, 0.92, kb), wingUp: 0, beakOpen: 0.35 * pulse(t, Y.brood + 0.2, 0.25) }); }
      return o;
    }
    // ===== the egg grows legs: brooding, one eye opens, he looks at each leg, the snout =====
    if (t < Y.stand) {
      const b = bola(t);
      const s = seatOn(b, 0);
      Object.assign(o, SIT, { x: s[0], y: s[1], face: 1, eyes: 'closed', crest: 0.6, bsx: 1.16, bsy: 0.92, mouth: 'smile' });
      if (t >= Y.twitch) o.y -= 6 * pulse(t, Y.twitch, 4 * F);
      if (t >= Y.love2 - 0.25) { o.eyes = 'closed'; o.eyes2 = 'normal'; }
      if (t >= Y.love2) { o.eyes = 'wide'; o.eyes2 = null; o.flush = 1; o.crest = 0.7; }
      if (t >= Y.lookDown) { const k = ss(seg(t, Y.lookDown, Y.lookDown + 0.3)); o.rot = 0.25 * k; o.headRot = 0.45 * k; o.lookY = k; }
      // the legs: his head swivels to each one, crest up a step each time
      const lk = [[Y.legs[0], 0.6, 1], [Y.legs[1], 0.35, 0.8], [Y.legs[2], -0.7, 1], [Y.legs[3], -0.9, 0.7]];
      lk.forEach(([t0, lx, ly], i) => { if (t >= t0) { o.look = lx; o.lookY = ly; o.crest = 0.75 + 0.12 * (i + 1); o.eyes = 'wide'; o.flush = 0.3; o.headRot = 0.45 + (lx < 0 ? -0.4 : 0.1); } });
      if (t >= Y.snout) { o.eyes = 'pop'; o.crest = 1.35 * bo(seg(t, Y.snout, Y.snout + 3 * F)) + 0.0; o.beakOpen = 0.9; o.brows = 'high'; o.look = 0.4; o.lookY = 0.6; o.flush = 0; o.headRot = 0.3; o.hsy = 1 + 0.08 * pulse(t, Y.snout, 0.2); }
      if (t >= Y.slideEyes) { o.look = 0; o.lookY = 0; o.headRot = 0; o.rot = 0.1; }
      return o;
    }
    // ===== the ride =====
    if (t < Y.bonk1) {
      const b = bola(t), s = seatOn(b, -40);
      Object.assign(o, SIT, { x: s[0], y: s[1], face: 1, eyes: 'pin', crest: 1.0, bsx: 1.0, bsy: 1.0, wingUp: -0.05, beakOpen: 0.5 });
      o.lookY = Math.sin(t * 9) > 0.6 ? 1 : 0;   // eyes flick down
      if (inR(t, Y.snuffle, Y.snuffle + 0.5)) { o.rot = 0.4 * Math.sin(Math.PI * seg(t, Y.snuffle, Y.snuffle + 0.5)); o.eyes = 'wide'; o.flap = 1; }
      if (t >= Y.proud) { Object.assign(o, { eyes: 'happy', crest: 0.9, wingUp: 0.55, beakOpen: 0, lookY: 0, bsx: 1.05 }); }
      if (t >= Y.uhoh) { o.eyes = 'happy'; o.eyes2 = 'pin'; o.crest = 0.6; o.wingUp = 0.2; o.lookY2 = 0; o.look = 1; }
      if (t >= Y.hush) { o.eyes = 'pin'; o.eyes2 = null; o.crest = 1; o.wingUp = 0; o.look = 1; o.lookY = 0; }
      return o;
    }
    // BONK 1 (contact held 4 frames), hangs by the beak, then up and over the lintel, lands facing backward
    if (t < Y.landBack) {
      const s0 = once('seatBonk', () => { const b = bola(Y.bonk1); return seatOn(b, -40); });
      const base = Object.assign({}, o, SIT, { x: s0[0], y: s0[1], face: 1 });
      const hold = Y.bonk1 + 4 * F;
      if (t < Y.flip[0]) {
        const q = Object.assign(base, { eyes: 'pop', crest: 1.2, brows: 'high', beakS: t < hold ? 0.82 : 1, hsx: t < hold ? 0.9 : 1, hsy: t < hold ? 1.06 : 1 });
        if (t >= hold) { q.sit = lerp(1, 0, seg(t, hold, hold + 0.2)); q.bsy = 1 + 0.15 * seg(t, hold, Y.flip[0]); q.eyes = 'wide'; q.brows = 'up'; }   // hangs, stretches
        return placeP(q, 'beakTip', [AR.lx0 + (t < hold ? 0 : 2), probeP(Object.assign({}, base)).beakTip[1] + (t >= hold ? 14 * seg(t, hold, Y.flip[0]) : 0)]);
      }
      // the flip: a full somersault over the top of the lintel, facing backward by the time he lands
      const start = once('flipStart', () => pico(Y.flip[0] - 1e-4)), b = bola(Y.landBack), land = seatOn(b, 0);
      const k = seg(t, Y.flip[0], Y.landBack), kk = ss(k);
      const ctrl = [AR.lx0 + 260, AR.ly0 - 520];
      const bx = (1 - kk) * (1 - kk) * start.x + 2 * kk * (1 - kk) * ctrl[0] + kk * kk * land[0];
      const by = (1 - kk) * (1 - kk) * start.y + 2 * kk * (1 - kk) * ctrl[1] + kk * kk * land[1];
      return Object.assign(o, { x: bx, y: by, face: kk < 0.5 ? 1 : -1, rot: (kk < 0.5 ? 1 : -1) * kk * Math.PI * 2, pivot: [0, -200], eyes: 'pop', crest: 1, wingUp: 0.7, legsUp: 1, noShadow: 1, sit: 0, blur: Math.sin(Math.PI * k) });
    }
    // ===== backward on Bola, turns round, leans over: nose to nose; launched by the startle jump =====
    if (t < Y.squashP + 3 * F) {
      const b = bola(t), s = seatOn(b, 0);
      Object.assign(o, SIT, { x: s[0], y: s[1], face: -1, eyes: 'normal', crest: 0.7 });
      if (t < Y.landBack + 4 * F) { o.bsy = 0.85; o.bsx = 1.1; }
      if (blinkAt(t, Y.blink)) o.eyes = 'closed';
      if (t >= Y.tailSee) { o.eyes = 'pin'; o.crest = 1; o.lookY = 0.7; o.look = -0.6; }
      if (t >= Y.tailSee + 0.3) { o.look = 0; o.lookY = 0; }
      if (t >= Y.turn) { const k = seg(t, Y.turn, Y.turn + 0.25); o.face = k < 0.5 ? -1 : 1; o.y -= 50 * Math.sin(Math.PI * k); o.eyes = 'normal'; o.crest = 0.6; }
      if (t >= Y.lean[0]) {
        // lean over in three stages until his upside-down face is in front of Bola's snout
        const k = path(t, [[Y.lean[0], 0], [Y.lean[0] + 0.2, 1], [Y.lean[1], 1], [Y.lean[1] + 0.2, 2], [Y.lean[2], 2], [Y.lean[2] + 0.2, 3]]) / 3;
        Object.assign(o, { face: 1, rot: 0.85 * k, headRot: 2.35 * k, eyes: 'wide', crest: 0.8, look: -0.4 * k, lookY: 0.5 * k, sit: 1 });
        // his feet stay on Bola's top; the whole body slides forward along the shell so the upside-down head
        // ends just in front of Bola's snout (the beak tip a hair from his nose)
        const nose = probeB(b).nose, head = probeP(Object.assign({}, o)).head;
        const want = [nose[0] - 20, nose[1] - 175];
        o.x += (want[0] - head[0]) * k; o.y += (want[1] - head[1]) * k;
      }
      if (t >= Y.nose) { o.eyes = 'normal'; o.look = 0.2; o.lookY = 0; }
      for (const bb of Y.blinks) if (blinkAt(t, bb + 0.06)) o.eyes = 'closed';
      if (t >= Y.awk) { o.beakOpen = 0.4 * pulse(t, Y.awk, 0.2); o.eyes = 'wide'; }
      if (t >= Y.jump + 2 * F) { o.eyes = 'pop'; o.crest = 1.2; }
      if (t >= Y.jump + 4 * F) { const k = eo(seg(t, Y.jump + 4 * F, Y.squashP)); o.rot = lerp(0.85, 0, k); o.headRot = lerp(2.35, 0, k); }
      if (t >= Y.squashP) { o.rot = 0; o.headRot = 0; o.bsy = 0.7; o.bsx = 1.25; o.sit = 1; o.eyes = 'pop'; o.crest = 1.3; o.noShadow = 1; }
      return o;
    }
    if (t < Y.dart) {
      // launched out of the top of frame; a shadow grows on the ground; whistle down
      const start = once('launch', () => pico(Y.squashP + 3 * F - 1e-4));
      if (t < Y.shadow) { const k = seg(t, Y.squashP + 3 * F, Y.squashP + 3 * F + 0.4); return Object.assign(o, { x: start.x, y: start.y - 1300 * eo(k), face: 1, eyes: 'pop', crest: 1.3, bsy: 1.3, bsx: 0.85, noShadow: 1, legsUp: 1 }); }
      const k = ei(seg(t, Y.dart - 0.3, Y.dart));
      const q = Object.assign(o, { face: 1, rot: Math.PI, headRot: -1.4, pivot: [0, -200], eyes: 'pop', crest: 1.2, legsUp: 1, noShadow: 1, bsy: 1.15, bsx: 0.9 });
      return placeP(q, 'beakTip', [DART_X, lerp(-900, GR + 46, k)]);
    }
    return picoDart(t);
  }
  // the dart: stuck beak first, twangs, droops sideways (so Bola can reach his tail), pulled, POP, runs backward on the rolling ball
  function picoDart(t) {
    const o = { face: 1, rot: Math.PI, headRot: -1.4, pivot: [0, -200], eyes: 'pin', crest: 1, legsUp: 1, noShadow: 1, mouth: 'none' };
    if (t < Y.pop) {
      const sq = inR(t, Y.dart, Y.dart + 4 * F) ? 1 : 0;
      o.bsy = 1 - 0.2 * sq; o.bsx = 1 + 0.12 * sq;
      o.rot += 0.35 * wob(t, Y.twang[0], 16, 3.2);
      // droop: the body sags sideways toward Bola (the tail comes down to his nose height)
      const d = ss(seg(t, Y.droop, Y.grab + 0.3)); o.rot -= 1.3 * d; o.headRot = lerp(-1.4, -0.6, d);
      o.legsUp = 1; o.pedal = t >= Y.droop && t < Y.grab ? 1 : 0;
      o.eyes = t >= Y.pull[0] ? 'squeeze' : 'pin';
      o.bsy = (o.bsy ?? 1) * path(t, [[Y.pull[0], 1], [Y.pull[0] + 0.15, 1.2], [Y.pull[1], 1.2], [Y.pull[1] + 0.15, 1.4], [Y.pull[2], 1.4]]);
      return placeP(o, 'beakTip', [DART_X, GR + 46]);
    }
    // POP: recoil up and onto the rolling ball, standing, running backward
    const b = bola(t), top = probeB(b).top;
    const k = seg(t, Y.pop, Y.pop + 6 * F);
    if (k < 1) {
      const from = once('popTip', () => [DART_X, GR - 160]);
      return Object.assign(o, { x: lerp(from[0], top[0], k), y: lerp(from[1], top[1], k) - 200 * Math.sin(Math.PI * k), rot: lerp(Math.PI - 1.05, 0, eo(k)), headRot: lerp(-0.6, 0, k), eyes: 'pop', crest: 1.2, legsUp: 0, bsy: 1, pivot: [0, -200] });
    }
    if (t < Y.bonk2) return Object.assign(o, { x: top[0], y: top[1] + 4, rot: 0, headRot: 0, eyes: 'pop', crest: 1, wingUp: 0.9, flap: 1, legsUp: 0, pedal: 1, runLegs: 1, noShadow: 1 });
    // BONK 2: back and head flat on the lintel's far face; contact held 4 frames; slides down; dazed
    const hold = Y.bonk2 + 4 * F;
    const q = Object.assign(o, { x: AR.lx1 + 72, y: once('b2y', () => probeB(bola(Y.bonk2)).top[1] + 4), rot: 0, headRot: 0, eyes: 'pop', crest: 1.2, wingUp: 0.9, legsUp: 0, noShadow: 1, bsx: t < hold ? 0.86 : 1, bsy: t < hold ? 1.08 : 1, brows: 'high' });
    if (t >= hold) { q.eyes = 'wide'; q.brows = 'up'; q.crest = lerp(1.2, -0.4, seg(t, hold, Y.slideDown)); q.wingUp = 0.3; }
    if (t >= Y.slideDown) { const kk = ss(seg(t, Y.slideDown, Y.cut)); q.y = lerp(q.y, GR, kk); q.sit = 0.6 * kk; q.pivot = [0, 0]; q.eyes = 'wide'; q.look = 0; }
    return q;
  }
  // Pico after the cut (home): wobbles in, two eggs, TONK on the stone ball, the truth, the button
  function picoHome(t) {
    const o = { x: -600, y: GR, face: 1, eyes: 'wide', crest: -0.3, mouth: 'smile' };
    const PX = 370;
    if (t < Y.twoEggs) {
      const k = seg(t, Y.wobbleIn - 0.25, Y.twoEggs - 0.1);
      o.x = lerp(-440, PX, k); o.y = GR - 10 * Math.abs(Math.sin(k * 14)); o.rot = 0.12 * Math.sin(k * 14); o.crest = -0.3; o.eyes = 'wide';
      return o;
    }
    o.x = PX; o.crest = 0.4;
    if (t < Y.tonk - 0.3) {
      Object.assign(o, { eyes: 'pop', crest: 1.1 * bo(seg(t, Y.twoEggs, Y.twoEggs + 3 * F)), brows: 'high' });
      if (t >= Y.twoEggs + 0.3) { o.eyes = 'wide'; o.look = 0.8; o.lookY = 0.7; o.headRot = 0.2; }
      if (t >= Y.twoEggs + 0.65) { o.look = 1; o.lookY = 0.3; o.headRot = 0; }
      return o;
    }
    // TONK: leans forward, the beak tip taps the stone ball (contact held 3 frames); the jolt climbs him
    const lean = once('tonkLean', () => { let best = 0, bd = 1e9; for (let r = 0.2; r < 1.2; r += 0.01) { const tip = probeP({ x: PX, y: GR, face: 1, rot: r, pivot: [0, 0] }).beakTip; const d = Math.abs(Math.hypot(tip[0] - STONE, tip[1] - (GR - R)) - R); if (d < bd) { bd = d; best = r; } } return best; });
    const lk = path(t, [[Y.tonk - 0.3, 0], [Y.tonk, 1], [Y.tonk + 3 * F, 1], [Y.tonk + 0.4, 0]], (x) => x);
    Object.assign(o, { rot: lean * lk, pivot: [0, 0], eyes: 'wide', look: 1, lookY: 0.4 });
    if (t >= Y.tonk) {
      const j = (t0) => (t >= t0 && t < t0 + 0.18 ? Math.sin(t * 90) : 0);
      o.wingUp = 0.25 * Math.abs(j(Y.tonk + 0.03)); o.bsx = 1 + 0.06 * j(Y.tonk + 0.12); o.crest = 1.2 + 0.4 * j(Y.tonk + 0.2); o.eyes = t >= Y.tonk + 0.3 ? 'pop' : 'wide'; o.brows = 'high';
      o.hsx = 1 + 0.05 * j(Y.tonk + 0.25);
    }
    if (t >= Y.shiverEnd) { o.look = 0; o.lookY = 0; o.eyes = 'wide'; o.crest = 1; }
    if (t >= Y.uncurl[0]) { o.look = 1; o.lookY = 0.3; o.eyes = 'wide'; o.crest = 0.9; o.brows = 'up'; }
    if (t >= Y.lookAround) { const st = Math.floor((t - Y.lookAround) / (BT / 3)); o.look = st === 1 ? -0.6 : 1; o.lookY = st === 1 ? 1 : 0.2; o.headRot = st === 1 ? 0.6 : 0; }
    if (t >= Y.blush) { Object.assign(o, { flush: 1.3, crest: 0, brows: 'sad', eyes: 'normal', look: 0.5, lookY: 0.4, headRot: 0.15, wingUp: 0.55 + 0.12 * Math.sin(t * 18), mouth: 'smile' }); }
    if (t >= Y.giggle) { Object.assign(o, { eyes: 'happy', beakOpen: 0.25 + 0.2 * Math.abs(Math.sin(t * 16)), rot: 0.12, pivot: [0, 0], wingUp: 0.2, brows: 'up', crest: 0.5 }); }
    if (t >= Y.bump - 0.4) { Object.assign(o, { eyes: 'wide', beakOpen: 0, rot: 0, look: 1, lookY: 0.2, flush: 0.4, wingUp: 0, crest: 0.6, brows: 'up' }); }
    if (t >= Y.gasp) { o.crest = 1; o.eyes = 'pop'; }
    if (t >= Y.brood2) { o.eyes = 'wide'; o.crest = 0.7; o.brows = 'neutral'; }
    if (t >= Y.toCam) { o.look = 0; o.lookY = 0; o.eyes = 'normal'; o.lid = 0.7; if (inR(t, Y.toCam + 0.25, Y.toCam + 0.25 + 4 * F)) o.eyes = 'closed'; }
    if (t >= Y.stack) {
      const bP = bola(t), top = probeB(bP).top;
      const sh = seg(t, Y.stack, Y.stack + 0.2);
      o.wingUp = 0.6 * Math.sin(Math.PI * sh);
      const k = seg(t, Y.stack + 0.2, Y.stack + 0.55);
      if (k > 0) { o.x = lerp(PX, top[0] - 10, k); o.y = lerp(GR, top[1] + 8, k) - 140 * Math.sin(Math.PI * k); o.face = 1; o.hopLegs = k < 1; o.sit = ss(seg(k, 0.6, 1)); o.pivot = [0, 0]; o.lid = 1; o.eyes = k >= 1 ? 'happy' : 'wide'; o.crest = 1; o.noShadow = k > 0.1; }
      if (k >= 1) { o.bsx = 1.12; o.bsy = 0.94; o.flush = 0.6; o.mouth = 'smile'; }
    }
    return o;
  }
  const picoAt = (t) => (t >= Y.cut ? picoHome(t) : pico(t));

  // ---------------- the beetle ----------------
  function beetleAt(t) {
    if (t < Y.beetle - 0.3 || t >= Y.beetleOff + 1.2) return null;
    if (t < Y.beetleOff) {
      const b = bola(t);
      const lead = t < Y.stand ? 1080 + 60 * seg(t, Y.beetle - 0.3, Y.stand) : (probeB(b).nose || [b.x + 230])[0] + 70;
      return { x: lead, y: GR, face: 1, fly: 0 };
    }
    const k = seg(t, Y.beetleOff, Y.beetleOff + 1.2);
    return { x: 3140 + 500 * k, y: GR - 600 * ss(k), face: 1, fly: 1 };
  }

  // ---------------- draw ----------------
  function drawWorld(ctx, t, cam) {
    const b = bola(t), p = picoAt(t);
    Set.sky(ctx, cam);
    if (t < SC.OPEN + 0.5) { Set.sun(ctx, 960, -620, 1); }
    Set.jungle(ctx, cam);
    Set.wall(ctx, cam);
    Set.ground(ctx);
    // light rays from the sun onto the clearing during the opening
    if (t < SC.OPEN + 0.6) {
      const a = 0.32 * (1 - seg(t, SC.OPEN - 0.2, SC.OPEN + 0.6)) * seg(t, 0.1, 0.6);
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#FFF2B0';
      for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(960 + i * 30, -620); ctx.lineTo(960 + i * 260 - 70, GR); ctx.lineTo(960 + i * 260 + 70, GR); ctx.closePath(); ctx.fill(); }
      ctx.restore();
    }
    const archShake = 1 * pulse(t, Y.bonk1, 0.3) + 1 * pulse(t, Y.bonk2, 0.3);
    // the arch's pillars (behind the characters), the stone ball
    const stoneJolt = inR(t, Y.tonk, Y.tonk + 3 * F) ? 1 : 0;
    Ch.stoneBall(ctx, { x: STONE + (inR(t, Y.meet, Y.meet + 3 * F) ? -3 : 0), y: GR, rot: 0.02 * stoneJolt });
    Set.archBack(ctx);
    const bt = beetleAt(t);
    if (bt) Set.beetle(ctx, bt.x, bt.y, bt.face, bt.fly);
    // draw order: Pico behind Bola only when he is the one being ridden past (never); Bola first, then Pico
    if (p.blur > 0.2) { for (const [dx, a] of [[-40, 0.25], [-80, 0.12]]) { ctx.save(); ctx.globalAlpha = a * p.blur; Ch.pico(ctx, Object.assign({}, p, { x: p.x + dx * (p.face ?? 1), noShadow: 1 })); ctx.restore(); } }
    Ch.bola(ctx, b);
    // the lintel sits in front of a passing Bola's ears, behind Pico while he flips over it
    Set.arch(ctx, { shake: archShake });
    // the dart: a little dirt mound over the buried beak tip
    Ch.pico(ctx, p);
    if (inR(t, Y.dart, Y.pop)) { G.ellipse(ctx, DART_X, GR + 4, 46, 16, { fill: '#D9A866', lw: 5, seed: 2001, stroke: '#22150F' }); G.ellipse(ctx, DART_X - 30, GR - 2, 14, 8, { fill: '#EBC487', lw: 4, seed: 2002, stroke: '#22150F' }); }
    if (inR(t, Y.plant, Y.unplant + 0.1)) { G.ellipse(ctx, PLANT_X, GR + 4, 40, 14, { fill: '#D9A866', lw: 5, seed: 2003, stroke: '#22150F' }); }
    // a falling shadow before the dart lands
    if (inR(t, Y.shadow - 0.3, Y.dart)) { const k = seg(t, Y.shadow - 0.3, Y.dart); ctx.save(); ctx.globalAlpha = 0.25 * k; G.ellipse(ctx, DART_X, GR + 6, 30 + 60 * k, 8 + 10 * k, { fill: '#1A1A30', lw: 0, seed: 2010 }); ctx.restore(); }
    // hits: stars and lines at each contact, dust rings
    const P = probeP(p), Bq = probeB(b);
    if (inR(t, Y.plant, Y.plant + 0.7)) Set.bonk(ctx, PLANT_X, GR - 30, seg(t, Y.plant, Y.plant + 0.7), -Math.PI / 2, 0.8);
    if (inR(t, Y.bonk1, Y.bonk1 + 0.7)) Set.bonk(ctx, AR.lx0 - 10, once('b1y', () => probeP(pico(Y.bonk1)).beakTip[1]), seg(t, Y.bonk1, Y.bonk1 + 0.7), Math.PI, 1);
    if (inR(t, Y.squashP, Y.squashP + 0.6)) Set.bonk(ctx, Bq.top[0], Bq.top[1] - 20, seg(t, Y.squashP, Y.squashP + 0.6), -Math.PI / 2, 0.8);
    if (inR(t, Y.dart, Y.dart + 0.7)) Set.bonk(ctx, DART_X, GR - 40, seg(t, Y.dart, Y.dart + 0.7), -Math.PI / 2, 0.9);
    if (inR(t, Y.bonk2, Y.bonk2 + 0.7)) Set.bonk(ctx, AR.lx1 + 10, P.head ? P.head[1] : 400, seg(t, Y.bonk2, Y.bonk2 + 0.7), 0, 1);
    if (inR(t, Y.bonk2 + 0.2, Y.cut)) { for (let i = 0; i < 3; i++) { const k = seg(t, Y.bonk2 + 0.2 + i * 0.12, Y.bonk2 + 0.9 + i * 0.12); if (k > 0 && k < 1) { ctx.save(); ctx.globalAlpha = 1 - k; G.star(ctx, P.headTop[0] - 40 + i * 40, P.headTop[1] - 30 - 30 * k, 16 * (1 - 0.3 * k), { fill: '#FFE04A', seed: 2020 + i, lw: 3 }); ctx.restore(); } } }
    if (inR(t, Y.tonk, Y.tonk + 0.5)) { const tip = P.beakTip, k = seg(t, Y.tonk, Y.tonk + 0.5); ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 6; i++) { const a = -Math.PI / 2 + (i - 2.5) * 0.4; G.line(ctx, [[tip[0] + Math.cos(a) * (20 + 30 * k), tip[1] + Math.sin(a) * (20 + 30 * k)], [tip[0] + Math.cos(a) * (40 + 40 * k), tip[1] + Math.sin(a) * (40 + 40 * k)]], { lw: 6, color: '#22150F', seed: 2030 + i }); } ctx.restore(); }
    Set.dust(ctx, PLANT_X, GR, seg(t, Y.plant, Y.plant + 0.5), 0.8);
    Set.dust(ctx, FLOP_X, GR, seg(t, Y.flop, Y.flop + 0.5), 1.1);
    Set.dust(ctx, b.x, GR, seg(t, Y.bolaLand, Y.bolaLand + 0.5), 1.1);
    Set.dust(ctx, DART_X, GR, seg(t, Y.dart, Y.dart + 0.6), 1);
    Set.dust(ctx, AR.lx1 + 60, AR.ly1 + 20, seg(t, Y.bonk2, Y.bonk2 + 0.5), 0.6);
    if (inR(t, Y.bonk1, Y.bonk1 + 0.8)) { for (let i = 0; i < 5; i++) { const k = seg(t, Y.bonk1 + i * 0.05, Y.bonk1 + 0.8); ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, AR.lx0 + 30 + i * 30, AR.ly1 + 10 + 160 * k * k, 6, 5, { fill: '#E8C88C', lw: 2.5, seed: 2040 + i, stroke: '#22150F' }); ctx.restore(); } }
    // the tiny snore Zs over the sleeping ball
    if (inR(t, Y.curled, Y.take1) || inR(t, Y.balanced + 0.5, Y.twitch)) { for (let i = 0; i < 2; i++) { const k = ((t * 0.7 + i * 0.5) % 1); ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * k) * 0.9; G.text(ctx, 'z', b.x - 150 + 30 * k + i * 20, GR - 2 * R + 10 - 70 * k, { size: 34 + 14 * i, fam: 'Bungee', weight: '400', color: '#FFFFFF', stroke: '#22150F', strokeW: 6, boil: 0 }); ctx.restore(); } }
    return { b, p };
  }

  // ---------------- the camera ----------------
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const A_ = { cx: 960, cy: 540, z: 1 };
  const OPEN0 = { cx: 960, cy: -540, z: 1 };
  const MID1 = { cx: 1100, cy: 600, z: 1.45 };
  const TRY = { cx: 1000, cy: 560, z: 1.32 };
  const LEGS = { cx: 970, cy: 590, z: 1.75 };
  const Bc = { cx: 1960, cy: 540, z: 1 };
  const Cc = { cx: 2960, cy: 540, z: 1 };
  function camAt(t) {
    if (t < SC.OPEN) return camLerp(OPEN0, A_, ss(seg(t, 0.35, SC.OPEN)));
    if (t < Y.take1) return A_;
    if (t < Y.tiptoe) return camLerp(A_, MID1, eo(seg(t, Y.take1, Y.take1 + 0.25)));
    if (t < B(7)) return camLerp(MID1, TRY, ss(seg(t, Y.tiptoe, Y.tiptoe + 0.5)));
    if (t < Y.stand) return camLerp(TRY, LEGS, ss(seg(t, B(7), B(7) + 0.6)));
    if (t < Y.bonk1) { const bx = bola(t).x; const fol = { cx: cl(bx + 100, 960, 1960), cy: 540, z: 1 }; return camLerp(LEGS, fol, ss(seg(t, Y.stand, Y.stand + 0.5))); }
    if (t < Y.landBack + 0.25) return Bc;
    if (t < Y.nose) { const M = { cx: 2980, cy: 560, z: 1.3 }; return camLerp(Cc, M, ss(seg(t, Y.landBack + 0.25, Y.blink + 0.3))); }
    if (t < Y.jump + 4 * F) { const b = probeB(bola(Y.nose)); const CU = { cx: b.nose[0] - 40, cy: b.nose[1] - 120, z: 2.2 }; return camLerp({ cx: 2980, cy: 560, z: 1.3 }, CU, eo(seg(t, Y.nose - 0.15, Y.nose + 0.1))); }
    if (t < Y.cut) return Cc;
    if (t < Y.twoEggs) return A_;
    const MIDH = { cx: 640, cy: 600, z: 1.4 };
    if (t < Y.bump - 0.4) return camLerp(A_, MIDH, ss(seg(t, Y.twoEggs, Y.twoEggs + 0.3)));
    const BUT = { cx: 700, cy: 520, z: 1.12 };
    return camLerp(MIDH, BUT, ss(seg(t, Y.bump - 0.4, Y.bump + 0.2)));
  }
  function shake(t) {
    let a = 0;
    a += 12 * pulse(t, Y.plant, 2 * F + 0.05);
    a += 16 * pulse(t, Y.bonk1, 2 * F + 0.05);
    a += 10 * pulse(t, Y.squashP, 0.1);
    a += 14 * pulse(t, Y.dart, 2 * F + 0.05);
    a += 14 * pulse(t, Y.bonk2, 2 * F + 0.05);
    a += 6 * pulse(t, Y.tonk, 0.1);
    a += 6 * pulse(t, Y.bolaLand, 0.1);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  // ---------------- the end card: "Bola and Pico" (a curled Bola rolls in as the o), then Subscribe for more ----------------
  function endCard(ctx, t) {
    const lt = t - Y.end;
    const g = ctx.createLinearGradient(0, 0, 0, G.H); g.addColorStop(0, '#FFF4D8'); g.addColorStop(1, '#FFE2A8'); ctx.fillStyle = g; ctx.fillRect(0, 0, G.W, G.H);
    ctx.save(); ctx.globalAlpha = 0.25; G.rays(ctx, G.W / 2, 420, { n: 24, r0: 200, r1: 1500, color: '#FFD27A', lw: 30, seed: 2100, spin: lt * 0.05 }); ctx.restore();
    const size = 170, y = 430;
    // layout: B [o] la   and   Pico
    const parts = [['B', '#DC7A40'], ['o', null], ['la', '#DC7A40'], [' and ', '#5A3A22'], ['Pico', '#26336E']];
    const wOf = (s) => (s === 'o' ? size * 0.92 : G.measure(ctx, s, s === ' and ' ? size * 0.55 : size, 'Bungee', '400'));
    const total = parts.reduce((a, [s]) => a + wOf(s), 0);
    let x = (G.W - total) / 2, i = 0;
    for (const [s, col] of parts) {
      const w = wOf(s), t0 = 0.1 + i * 0.16, k = seg(lt, t0, t0 + 0.35), bounce = 1 - bo(k);
      if (s === 'o') {
        // Bola rolls in from the left edge and stops as the o
        const kk = eo(seg(lt, 0.0, 0.7)), cx = lerp(-200, x + w / 2, kk), r = size * 0.42;
        ctx.save(); ctx.translate(cx, y - r * 0.95); ctx.scale(r / R, r / R);
        Ch.bola(ctx, { x: 0, y: R, face: 1, roll: -(1 - kk) * 8, eyes: 'closed', noShadow: 1, head: lt > 1.6 ? 0.55 * eo(seg(lt, 1.6, 1.8)) : 0, ...(lt > 1.6 ? { eyes: 'happy' } : {}) });
        ctx.restore();
      } else if (k > 0) {
        const sz = s === ' and ' ? size * 0.55 : size;
        G.text(ctx, s, x, y - 120 * bounce, { size: sz, fam: 'Bungee', weight: '400', color: col, stroke: '#22150F', strokeW: s === ' and ' ? 9 : 14, alpha: Math.min(1, k * 3), boil: 0 });
      }
      x += w; i++;
    }
    // Pico's beak colours on "Pico": a little toucan peeks up beside the word
    if (lt > 1.1) { const k = bo(seg(lt, 1.1, 1.45)); ctx.save(); ctx.translate(x + 110, y + 70 - 30 * k); ctx.scale(0.42 * k, 0.42 * k); Ch.pico(ctx, { x: 60, y: 0, face: -1, eyes: lt > 2.2 && lt < 2.35 ? 'closed' : 'happy', crest: 1, noShadow: 1, flush: 0.6 }); ctx.restore(); }
    if (t >= Y.subscribe) { const k = bo(seg(t, Y.subscribe, Y.subscribe + 0.35)); G.text(ctx, 'Subscribe for more', G.W / 2, 760 + 30 * (1 - k), { size: 84, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: seg(t, Y.subscribe, Y.subscribe + 0.2), stroke: '#22150F', strokeW: 11, boil: 0 }); }
  }

  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      if (t >= Y.end) { endCard(ctx, t); return; }
      const TH = typeof process !== 'undefined' && process.env.THUMB;
      const tt = TH ? +TH : t;
      const c = TH && process.env.THUMBCAM ? JSON.parse(process.env.THUMBCAM) : camAt(tt), sh = TH ? [0, 0] : shake(tt);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, tt, c));
      ctx.restore();
      if (!TH && tt >= SC.OPEN - 0.2) Set.cornerLeaves(ctx);
      if (TH) { G.text(ctx, 'EGG?', 1560, 240, { size: 230, fam: 'Bungee', weight: '400', color: '#FFD43B', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18, boil: 0 }); return; }
      // the Glow Films opening: the name written in the sun's light, then down to the clearing
      if (t < SC.OPEN) {
        const a = seg(t, 0.15, 0.55) * (1 - seg(t, 1.35, 1.8));
        G.text(ctx, 'Glow Films', G.W / 2, 600 - 380 * ss(seg(t, 0.35, SC.OPEN)), { size: 150, fam: 'Caveat', weight: '700', color: '#FFF8E6', align: 'center', baseline: 'middle', alpha: a, stroke: '#7A4A12', strokeW: 12, boil: 0 });
      }
    },
  });
  globalThis.EGG = { bola, pico: picoAt, camAt, probeB, probeP };
})();
