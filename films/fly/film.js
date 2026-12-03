// FLY! (Bola and Pico, episode 3): the picture. One sunny temple clearing (set.js), framed by a few camera
// windows; every time comes from score.js (fly-plan.md section 6), so music and picture share one clock.
// Bola wants to fly like Pico. Ears, a lift and borrowed feathers all fail; a friendly push down the slab
// shows him the one way he can. Cute only: no teeth, no anger, no spiral eyes, no water. Every hit touches.
(function () {
  const SC = globalThis.SCORE, Y = SC.sync, BT = SC.BEAT, F = 1 / SC.FPS, fr = SC.fr;
  const Set = globalThis.Set_, GR = Set.GR, SL = Set.SLAB;
  const R = Ch.BOLA_R;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const bo = (x) => { const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : x >= 1 ? 1 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const lerp = (a, b, k) => a + (b - a) * k;
  const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
  const inR = (t, a, b) => t >= a && t < b;
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  const wob = (t, t0, f = 9, damp = 4) => (t < t0 ? 0 : Math.exp(-(t - t0) * damp) * Math.sin((t - t0) * f));
  const path = (t, keys, ease = ss) => { if (t <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], ease(seg(t, keys[i - 1][0], keys[i][0]))); return keys[keys.length - 1][1]; };
  const path2 = (t, keys, ease = ss) => [path(t, keys.map((k) => [k[0], k[1][0]]), ease), path(t, keys.map((k) => [k[0], k[1][1]]), ease)];
  const lin = (x) => x;
  // an arc between two points with a peak height h above the higher end
  const arc = (a, b, k, h) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k) - h * 4 * k * (1 - k)];
  // a parabola through three points (launch, peak, landing) by x: used for the hop and the flight so they match
  const hopPt = (k) => { const P0 = [880, 640], P1 = [1130, 440], P2 = [1380, 710]; const a = (1 - k) * (1 - k), b = 2 * k * (1 - k), c = k * k; const C = [2 * P1[0] - (P0[0] + P2[0]) / 2, 2 * P1[1] - (P0[1] + P2[1]) / 2]; return [a * P0[0] + b * C[0] + c * P2[0], a * P0[1] + b * C[1] + c * P2[1]]; };

  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const probeB = (o) => Ch.bola(scratch, Object.assign({}, o, { shadow: false }));
  const probeP = (o) => Ch.pico(scratch, Object.assign({}, o, { shadow: false }));
  const placeP = (o, anchor, tgt) => { const a = probeP(Object.assign({}, o, { x: 0, y: 0 }))[anchor]; return Object.assign(o, { x: tgt[0] - a[0], y: tgt[1] - a[1] }); };
  const groundB = (o, floor) => { const q = probeB(o); let mx = -1e9; for (const k of ['center', 'bottom', 'front', 'back', 'top', 'nose', 'head', 'paw', 'tailTip', 'headTop']) if (q[k]) mx = Math.max(mx, q[k][1] + (k === 'head' ? 40 : 0)); o.y += floor - mx; return o; };
  const placeB = (o, anchor, tgt) => { const a = probeB(Object.assign({}, o, { x: 0, y: 0 }))[anchor]; return Object.assign(o, { x: tgt[0] - a[0], y: tgt[1] - a[1] }); };

  // ---------------- the world ----------------
  const STONE = Set.STONE.x, STONE_TOP = GR - 2 * R;
  const SPOT = 1320, LIFTX = 1400, PERCH = SL.perch, BPERCH = [1640, PERCH.top], PPERCH = [1700, PERCH.top];
  const REST = Set.slabAt(0.9, R);               // a ball at rest against the lip
  const TOPC = [215, SL.y0 - R];                  // a ball on the pillar top
  const ballOnSlab = (u) => Set.slabAt(u, R);
  const LANDY = Set.slabY(470) - 100;
  const HEART = [1075, GR];       // Bola's feet when he lands on flat Pico
  const HUMPU = (470 - SL.x0) / (SL.x1 - SL.x0);
  const slabFeet = (u) => Set.slabAt(u, 0);
  const STAND = { face: 1, legs: [1, 1, 1, 1], stand: 1, head: 1, dome: 1, tail: 1, eyes: 'normal', mouth: 'smile', earsUp: 0 };
  const BALL = { legs: [0, 0, 0, 0], stand: 0, head: 0, dome: 0, tail: 0, eyes: 'closed', mouth: 'sleep' };
  const ball = (c, roll = 0, face = 1) => Object.assign({ x: c[0], y: c[1] + R, face, roll }, BALL);
  const stand = (x, y, face = 1, extra = {}) => Object.assign({ x, y }, STAND, { face }, extra);
  // three-stage curl (head, legs, dome) between t0 and t0 + 9 frames; uncurl when rev
  const curlInto = (o, t, t0, rev = false) => {
    const k = (i) => { const v = seg(t, t0 + i * 3 * F, t0 + (i + 1) * 3 * F); return rev ? 1 - v : v; };
    if (!rev) { const a = k(0), b = k(1), c = k(2); o.head = lerp(o.head ?? 1, 0, a); const l = 1 - b; o.legs = [l, l, l, l]; o.stand = l; o.tail = l; o.dome = lerp(o.dome ?? 1, 0, c); if (c > 0.5) { o.eyes = 'closed'; o.mouth = 'sleep'; } }
    return o;
  };
  const walkPh = (t, rate = 3) => (t * rate) % 1;

  // ---------------- Bola at time t ----------------
  function bola(t) {
    // ===== hook: sniffing at his spot; the fly-past spins him, he sits down with a bump =====
    if (t < Y.arms) {
      const o = stand(SPOT, GR, 1, { sniff: t < Y.pass ? 1 : 0, lookY: -0.2, tailWag: 0.5 });
      if (inR(t, Y.pass, Y.bump)) {
        const k = seg(t, Y.pass, Y.bump), a = k * 3 * Math.PI * 2, c = Math.cos(a);
        o.face = c >= 0 ? 1 : -1; o.sx = Math.max(0.22, Math.abs(c)); o.y = GR - 30 * Math.sin(Math.PI * k); o.earsUp = -0.6; o.eyes = 'pop'; o.mouth = 'o';
      }
      if (t >= Y.bump) { const sq = inR(t, Y.bump, Y.bump + 3 * F) ? 1 : 0; Object.assign(o, { sx: 1 + 0.12 * sq, sy: 1 - 0.15 * sq, eyes: 'pop', earsOut: 0.6, mouth: 'o', look: 0.2 }); }
      if (t >= Y.push1) Object.assign(o, { eyes: 'wide', look: 0.9, lookY: -0.9, mouth: 'o', earsOut: 0, earsUp: 0.3 });
      return o;
    }
    // ===== try 1: arms are too short, the ears have an idea, two hops onto the stone ball =====
    if (t < Y.onStone) {
      const o = stand(SPOT, GR, 1, { eyes: 'wide', mouth: 'o' });
      if (t < Y.pawFlap) { const left = t < Y.arms + 0.25; Object.assign(o, { look: left ? -0.5 : 0.7, lookY: 1 }); }
      else if (t < Y.earIdea) { o.y = GR - 16 * Math.abs(Math.sin((t - Y.pawFlap) * Math.PI / 0.25)); o.legs = [1, 1, 1, 1]; o.look = 0; o.lookY = 0.2; o.brows = 'up'; }
      else if (t < Y.hops) { o.earJig = inR(t, Y.earIdea, Y.earIdea + 0.25) ? 1 : 0; o.lookY = -1; o.look = 0.3; o.earsOut = 0.5 * eo(seg(t, Y.earIdea + 0.2, Y.earIdea + 0.4)); o.mouth = 'smile'; }
      else {
        o.face = -1; o.earsOut = 0.5; o.look = 0.5; o.mouth = 'smile';
        const k1 = seg(t, Y.hops, Y.hops + 6 * F), k2 = seg(t, Y.hops + 6 * F, Y.onStone);
        const p = k2 > 0 ? arc([1230, GR], [STONE, STONE_TOP], k2, 70) : arc([SPOT, GR], [1230, GR], k1, 50);
        o.x = p[0]; o.y = p[1];
      }
      return o;
    }
    // ===== on the stone ball: ears out, flap slow, fast, a blur; one inch up; they tire; he drops =====
    if (t < Y.drop) {
      const o = stand(STONE, STONE_TOP, 1, { earsOut: 0.55, earsUp: 0.6 });
      o.earS = path(t, [[Y.onStone, 1.3], [Y.fastFlap, 1.6], [Y.tire, 1.6], [Y.tire + 0.35, 1.0]]);
      if (t < Y.slowFlap) Object.assign(o, { eyes: 'closed', mouth: 'puff', sy: 1 + 0.06 * Math.sin(Math.PI * seg(t, Y.onStone, Y.slowFlap)) });
      else if (t < Y.fastFlap) Object.assign(o, { earFlap: 0.8, earFlapF: 12, eyes: 'wide', mouth: 'o' });
      else if (t < Y.tire) Object.assign(o, { earFlap: 1, earFlapF: t < Y.feetOff ? 34 : 44, eyes: 'closed', mouth: 'puff', brows: 'up' });
      else { const k = seg(t, Y.tire, Y.tire + 0.35); Object.assign(o, { earFlap: 1 - k, earFlapF: lerp(16, 6, k), eyes: 'normal', lid: 0.5, mouth: 'wobble', brows: 'sad', earsUp: lerp(0.6, -0.3, k), earsOut: lerp(0.55, 0.2, k) }); if (t > Y.tire + 0.25) { o.look = 0; o.lookY = 0; } }
      if (inR(t, Y.peek, Y.tire)) { o.eyes = 'wide'; o.lookY = 1; o.mouth = 'smile'; }
      const air = t < Y.feetOff ? 0 : t < Y.tire ? 24 * eo(seg(t, Y.feetOff, Y.feetOff + 0.2)) : t < Y.tire + 4 * F ? 24 : t < Y.tire + 8 * F ? 16 : t < Y.tire + 12 * F ? 8 : 4;
      o.y -= air; o.shadowDy = air; o.shadowS = 1 - air / 120;
      return o;
    }
    // ===== the drop: contact on the stone, curl in three stages, bounce, roll and BONK into the perch =====
    if (t < Y.uncurl) {
      if (t < Y.drop + 3 * F) return stand(STONE, STONE_TOP, 1, { sx: 1.14, sy: 0.84, eyes: 'pop', mouth: 'o', earsUp: 1 });
      if (t < Y.ground) {
        const k = seg(t, Y.drop + 3 * F, Y.ground);
        const c = k < 0.45 ? arc([STONE, STONE_TOP - R], [1230, 470], k / 0.45, 0) : arc([1230, 470], [1330, GR - R], (k - 0.45) / 0.55, 0);
        const yb = k < 0.45 ? lerp(STONE_TOP - R, 470, eo(k / 0.45)) : lerp(470, GR - R, ei((k - 0.45) / 0.55));
        const o = curlInto(stand(c[0], yb + R, 1, { eyes: 'pop', mouth: 'o' }), t, Y.drop + 3 * F);
        o.roll = (c[0] - STONE) / R * 0.6; return o;
      }
      if (t < Y.bonk) {
        const k = seg(t, Y.ground, Y.bonk), x = lerp(1330, 1460, k), sq = inR(t, Y.ground, Y.ground + 2 * F) ? 1 : 0;
        const o = ball([x, GR - R - 40 * Math.sin(Math.PI * seg(t, Y.ground + 2 * F, Y.bonk))], (x - 1130) / R);
        o.sx = 1 + 0.2 * sq; o.sy = 1 - 0.2 * sq; return o;
      }
      if (t < Y.bonk + 4 * F) { const o = ball([PERCH.s0 - R * 0.75, GR - R], (1460 - 1130) / R); o.sx = 0.75; o.sy = 1.15; return o; }
      const o = ball([1460, GR - R], (1460 - 1130) / R + 0.05 * wob(t, Y.bonk + 4 * F, 12, 5));
      if (inR(t, Y.picoLand, Y.picoLand + 3 * F)) { o.sy = 0.88; o.sx = 1.08; }
      if (t >= Y.picoLand + 3 * F) { const k = bo(seg(t, Y.picoLand + 3 * F, Y.picoLand + 6 * F)); Object.assign(o, { head: 0.55 * k, eyes: 'pop', mouth: 'o', look: 0.2, lookY: -1, face: -1, roll: 0 }); if (inR(t, Y.picoLand + 0.4, Y.picoLand + 0.4 + 3 * F)) o.eyes = 'closed'; }
      return o;
    }
    // ===== uncurl facing Pico; "please?"; then he turns to face the perch and Pico takes his tail =====
    if (t < Y.lift1) {
      const o = stand(1460, GR, -1, { eyes: 'wide', mouth: 'o' });
      if (t < Y.yearn) { const k = seg(t, Y.uncurl, Y.uncurl + 9 * F); o.head = lerp(0.55, 1, k); o.earsUp = k; const l = seg(t, Y.uncurl + 3 * F, Y.uncurl + 9 * F); o.legs = [l, l, l, l]; o.stand = l; o.dome = l; o.tail = l; o.look = 0.4; }
      else if (t < Y.think) Object.assign(o, { brows: 'up', earFlap: 0.6, earFlapF: 9, earsOut: 0.4, look: 0.6, lookY: -0.6, headRot: -0.1 });
      else Object.assign(o, { brows: 'up', look: 0.8, lookY: -0.2 });
      // he walks a step left and turns to face the perch as Pico hops behind him
      const tx = path(t, [[Y.idea, 1460], [Y.tail - 0.2, LIFTX]]);
      o.x = tx; if (inR(t, Y.idea, Y.tail - 0.2)) o.walk = walkPh(t);
      if (t >= Y.tail - 0.25) { o.face = 1; o.look = -0.8; o.lookY = 0.2; o.tailWag = t < Y.brace ? 3 : 0.3; }
      if (t >= Y.brace) Object.assign(o, { look: 0.6, lookY: -1, eyes: 'wide', mouth: 'smile', brows: 'up', earsUp: 0.8 });
      return o;
    }
    // ===== the lift: tipped up by the tail in three stages, then hanging; POP; he drops and sits =====
    if (t < Y.pop) {
      const ang = t < Y.lift2 ? 0.52 * eo(seg(t, Y.lift1, Y.lift1 + 0.3)) : t < Y.lift3 ? lerp(0.52, 1.22, eo(seg(t, Y.lift2, Y.lift2 + 0.3))) : lerp(1.22, 1.6, eo(seg(t, Y.lift3, Y.lift3 + 0.25)));
      const air = t < Y.lift3 ? 0 : 40 * eo(seg(t, Y.lift3, Y.lift3 + 0.3));
      const q = t >= Y.lift3 + 0.3 ? 2 * Math.sin(t * 80) : 0;
      const o = stand(LIFTX, GR, 1, { rotAll: ang, tailUp: Math.min(1, ang), eyes: 'wide', mouth: 'smile', look: 0.8, lookY: 0.6, earsUp: 0.8, noShadow: 1, legs: [1, 1, 1, 1], stand: 1 - Math.min(1, air / 40) * 0.6 });
      placeB(o, 'paw', [LIFTX + 90 + q, GR - air]); groundB(o, GR - air);
      return o;
    }
    // drop: rights himself and sits with a bump, looks up at the pink bird
    if (t < Y.fl1) {
      const k = seg(t, Y.pop, Y.bolaSit), o = stand(LIFTX, GR - 40 * (1 - k), -1, { rotAll: 1.6 * (1 - k), eyes: 'wide', mouth: 'o', earsUp: 0.8, look: 0.4, lookY: -1 });
      if (inR(t, Y.bolaSit, Y.bolaSit + 3 * F)) { o.sx = 1.12; o.sy = 0.86; o.eyes = 'pop'; }
      if (t >= Y.pinkLand) { o.look = 0.6; o.lookY = 0; }
      if (t >= Y.blush) { o.look = 0.9; o.lookY = -0.2; o.mouth = 'smile'; }
      return o;
    }
    // ===== the feathers land on him one per beat; he looks; wings!; strut, chest puff, squeak, deflate =====
    if (t < Y.cutL) {
      const o = stand(LIFTX, GR, -1, { eyes: 'wide', mouth: 'o' });
      if (t < Y.fl2) Object.assign(o, { look: 1, lookY: 0.8 });
      else if (t < Y.fl3) Object.assign(o, { look: -1, lookY: 0.8 });
      else if (t < Y.fl4) Object.assign(o, { look: 1, lookY: 0.2, headRot: 0.15 });
      else if (t < Y.wings) Object.assign(o, { look: 0, lookY: -1, mouth: 'smile' });
      else if (t < Y.strut) Object.assign(o, { eyes: 'wide', mouth: 'bigsmile', look: 0.3, lookY: 0.3, earsUp: 1 });
      else if (t < Y.squeak) {
        const k = t < Y.puff[0] ? 0 : t < Y.puff[1] ? 1.15 : t < Y.puff[2] ? 1.3 : 1.5;
        Object.assign(o, { eyes: 'closed', mouth: 'puff', headRot: -0.22, sx: Math.max(1, k), sy: Math.max(1, k), earsUp: 0.6, walk: t < Y.puff[0] ? walkPh(t, 4) : null });
        o.x = path(t, [[Y.strut, LIFTX], [Y.puff[0], LIFTX - 40]]);
      } else if (t < Y.march) {
        const k = seg(t, Y.squeak, Y.squeak + 8 * F), s = lerp(1.5, 0.8, eo(k)), back = seg(t, Y.squeak, Y.squeak + 0.4), spin = Math.cos(Math.PI * back);
        Object.assign(o, { sx: s * Math.max(0.3, Math.abs(spin)), sy: s, face: spin >= 0 ? -1 : 1, eyes: 'pop', mouth: 'o', earsUp: 1 });
        o.x = LIFTX - 40 + 50 * eo(back);
        if (t >= Y.squeak + 0.45) { const r = seg(t, Y.squeak + 0.45, Y.blowCrest); Object.assign(o, { sx: lerp(0.8, 1, r), sy: lerp(0.8, 1, r), face: -1, eyes: 'normal', lid: 0.6, mouth: 'wobble' }); }
        if (t >= Y.blowCrest) Object.assign(o, { mouth: 'oo', eyes: 'wide', lookY: -1, sx: 1, sy: 1 });
      } else { const k = seg(t, Y.march, Y.cutL); o.x = lerp(LIFTX + 10, 1080, k); o.walk = walkPh(t, 4); Object.assign(o, { eyes: 'closed', mouth: 'smile', headRot: -0.2, sx: 1.08, sy: 1.08 }); }
      return o;
    }
    // ===== MID-L: up the slab onto the pillar; the leap; hanging in the air while the feathers peel =====
    if (t < Y.whump) {
      if (t < Y.edge) { const k = seg(t, Y.cutL, Y.edge), u = lerp(0.22, 0, k), p = k < 0.8 ? slabFeet(u / 0.8 * 0.8 + 0) : [lerp(SL.x0, 270, (k - 0.8) / 0.2), SL.y0]; const pp = k < 0.8 ? slabFeet(lerp(0.22, 0, k / 0.8)) : p; return stand(pp[0], pp[1], -1, { walk: walkPh(t, 4), rotAll: k < 0.8 ? -Set.SLOPE : 0, eyes: 'closed', mouth: 'smile', headRot: -0.2 }); }
      if (t < Y.leap) { const o = stand(270, SL.y0, 1, { eyes: 'wide', mouth: 'bigsmile', earsUp: 1, look: 0.6, lookY: -0.5 }); if (t >= Y.wiggle) { o.rotAll = 0.08 * Math.sin((t - Y.wiggle) * 50); o.x += 4 * Math.sin((t - Y.wiggle) * 50); } return o; }
      const HANG = [470, 275];
      const o = stand(HANG[0], HANG[1], 1, { eyes: 'closed', mouth: 'bigsmile', headRot: -0.15, earsUp: 0.8, legs: [1, 1, 1, 1], stand: 0.3, noShadow: 1, legsSpread: 0.6 });
      if (t < Y.pip[0]) { const k = seg(t, Y.leap, Y.pip[0]), p = arc([270, SL.y0], HANG, k, 60); o.x = p[0]; o.y = p[1]; o.eyes = 'wide'; }
      else { o.y += 6 * Math.sin((t - Y.pip[0]) * 10); }
      if (t >= Y.eyeOpen) Object.assign(o, { eyes: 'normal', eyes2: 'closed', look: -1, lookY: 0.7, mouth: 'smile' });
      if (t >= Y.cu2) Object.assign(o, { eyes: 'wide', eyes2: null, look: 0, lookY: 0, mouth: 'wobble', headRot: 0, brows: 'up' });
      if (t >= Y.fall) { const k = seg(t, Y.fall, Y.whump); o.y = lerp(HANG[1], LANDY, ei(k)); o.eyes = 'pop'; o.mouth = 'o'; o.earsUp = 1; }
      return o;
    }
    // ===== WHUMP on Pico; curl; the ball rolls slowly down to the lip: tick, tock, settles =====
    if (t < Y.unc[0]) {
      if (t < Y.curl) return stand(470, LANDY, 1, { sx: 1.22, sy: 0.8, eyes: 'pop', mouth: 'o', earsUp: 1, noShadow: 1 });
      if (t < Y.rollDown) { const o = curlInto(stand(470, LANDY, 1, { eyes: 'pop' }), t, Y.curl); o.noShadow = 1; return o; }
      if (t < Y.tick) { const k = ss(seg(t, Y.rollDown, Y.tick)), c0 = [470, LANDY - R], c1 = ballOnSlab(0.84), c = lerp2(c0, c1, k); return ball(c, (c[0] - 430) / R); }
      const c = t < Y.tock ? lerp2(ballOnSlab(0.84), [REST[0] + 14, REST[1] - 10], Math.sin(Math.PI * 0.5 * seg(t, Y.tick, Y.tock))) : lerp2([REST[0] + 14, REST[1] - 10], REST, eo(seg(t, Y.tock, Y.tock + 0.3)));
      return ball(c, (c[0] - 430) / R);
    }
    // ===== the low point: sad uncurl, the crest in his paw, a sniff; Pico tucks it behind his ear =====
    const SITX = REST[0] + 12, SITY = REST[1] + R + 6;
    if (t < Y.nudge) {
      const o = ball(REST, (REST[0] - 430) / R);
      const k1 = eo(seg(t, Y.unc[0], Y.unc[0] + 4 * F)), k2 = eo(seg(t, Y.unc[1], Y.unc[1] + 4 * F)), k3 = eo(seg(t, Y.unc[2], Y.unc[2] + 5 * F));
      Object.assign(o, { roll: o.roll * (1 - k3), head: 0.6 * k1 + 0.4 * k2, earsUp: -0.7 * k2, eyes: k1 > 0.5 ? 'normal' : 'closed', lid: 0.5, lookY: 0.7, brows: 'sad', mouth: 'smile', face: 1 });
      const l = k3; o.legs = [l, l, l, l]; o.stand = 0.55 * l; o.dome = l; o.tail = l; o.x = lerp(REST[0], SITX, k3); o.y = lerp(REST[1] + R, SITY, k3); o.rotAll = -0.12 * k3;
      if (t >= Y.sniff) { o.mouth = 'wobble'; o.headDy = 4 * pulse(t, Y.sniff, 0.3); o.earsUp = -0.9; o.lookY = 0.9; }
      if (t >= Y.tuck) Object.assign(o, { look: 0.9, lookY: -0.5, mouth: 'smile', brows: 'up', earsUp: 0.1 });
      if (t >= Y.smile) Object.assign(o, { eyes: 'wide', lid: 1, earsUp: 0.3, flush: 0.5 });
      return o;
    }
    // ===== the nudge: he rocks up and back (bump, a first giggle); the big push rolls him up the slab =====
    if (t < Y.splat) {
      if (t < Y.push) {
        const roll = path(t, [[Y.nudge, 0], [Y.nudge + 0.25, -0.5], [Y.bumpBack, 0.05], [Y.bumpBack + 0.2, 0]]);
        const o = stand(SITX - 40 * Math.max(0, -roll / 0.5), SITY - 16 * Math.max(0, -roll / 0.5), 1, { legs: [1, 1, 1, 1], stand: 0.55, eyes: 'wide', mouth: 'o', earsUp: 0.3, rotAll: -0.12 + roll * 0.6, look: 0.6 });
        if (t >= Y.bumpBack) { o.eyes = t < Y.bumpBack + 0.15 ? 'pop' : 'happy'; o.mouth = t < Y.bumpBack + 0.15 ? 'o' : 'giggle'; }
        return o;
      }
      if (t < Y.push + 9 * F) { const o = curlInto(stand(SITX, SITY, 1, { eyes: 'happy', mouth: 'giggle' }), t, Y.push); return o; }
      if (t < Y.tipBack) { const k = ss(seg(t, Y.push + 9 * F, Y.top)); const c = k < 0.8 ? ballOnSlab(lerp(0.9, 0.03, k / 0.8)) : lerp2(ballOnSlab(0.03), TOPC, (k - 0.8) / 0.2); return ball(c, (c[0] - REST[0]) / R); }
      const k = ei(seg(t, Y.tipBack, Y.splat)), c = k < 0.12 ? lerp2(TOPC, ballOnSlab(0.03), k / 0.12) : ballOnSlab(lerp(0.03, 0.97, (k - 0.12) / 0.88));
      return ball(c, (c[0] - REST[0]) / R);
    }
    // ===== SPLAT at the lip with Pico on the front; the hop over the stone ball; lands on Pico; rolls on =====
    if (t < Y.again) {
      if (t < Y.splat + 3 * F) { const o = ball(ballOnSlab(0.97), 3.5); o.sx = 0.86; o.sy = 1.1; return o; }
      if (t < Y.land) {
        const k = seg(t, Y.splat + 3 * F, Y.land), c = hopPt(k), o = ball(c, 3.5 + k * 3);
        if (inR(t, Y.hopTop - 0.1, Y.hopTop + 0.35)) Object.assign(o, { head: 0.35, eyes: t < Y.hopTop + 0.12 ? 'pop' : 'wide', mouth: 'o', lookY: 1, roll: 0, face: 1 });
        return o;
      }
      if (t < Y.land + 3 * F) { const o = ball([1380, GR - R - 40], 0); o.sy = 0.8; o.sx = 1.15; return o; }
      // bounces back off Pico and lands on top of the stone ball (where try 1 began)
      if (t < Y.rollStop) { const k = seg(t, Y.land + 3 * F, Y.rollStop), c = arc([1380, GR - R - 40], [STONE, STONE_TOP - R], k, 110); return ball(c, -k * 2.4); }
      if (t < Y.rollStop + 2 * F) { const o = ball([STONE, STONE_TOP - R], 0); o.sy = 0.88; o.sx = 1.1; return o; }
      const o = stand(STONE, STONE_TOP, -1, { eyes: 'wide', mouth: 'o' });
      const k = (i) => seg(t, Y.rollStop + 2 * F + i * 3 * F, Y.rollStop + 2 * F + (i + 1) * 3 * F);
      o.head = k(0); o.dome = k(2); const l = k(1); o.legs = [l, l, l, l]; o.stand = l; o.tail = l;
      return o;
    }
    // ===== "again!"; Pico wants to roll; MID-L: Bola sits at the foot of the slab and watches =====
    if (t < Y.rights) {
      if (t < Y.cutL2) {
        const o = stand(STONE, STONE_TOP, -1, { eyes: 'wide', mouth: 'bigsmile', earsUp: 1 });
        const st = Math.floor((t - Y.again) / (BT / 2));
        if (st === 0) Object.assign(o, { look: 0.6, lookY: 0.1 }); else if (st === 1) Object.assign(o, { look: 0.2, lookY: -1 }); else Object.assign(o, { look: 0, lookY: 1 });
        if (t >= Y.again + 0.25) o.y = STONE_TOP - 26 * Math.abs(Math.sin((t - Y.again - 0.25) * Math.PI / 0.25));
        if (t >= Y.wow) { o.look = -0.6; o.lookY = 0; o.y = STONE_TOP; o.face = 1; }
        return o;
      }
      const o = stand(lerp(1120, 1000, ss(seg(t, Y.cutL2, Y.cutL2 + 0.4))), GR, -1, { legs: [1, 1, 1, 1], stand: t > Y.cutL2 + 0.45 ? 0.55 : 1, eyes: 'wide', mouth: 'smile', look: 0.6, lookY: -0.6, walk: t < Y.cutL2 + 0.4 ? walkPh(t, 4) : null });
      if (t >= Y.tip) { o.lookY = -0.2; o.mouth = 'o'; }
      if (t >= Y.stall) { o.mouth = 'o'; o.eyes = 'pop'; }
      if (t >= Y.pedal) { o.eyes = 'happy'; o.mouth = 'giggle'; o.rotAll = 0.1 * Math.sin((t - Y.pedal) * 14); }
      return o;
    }
    // ===== he pads up the slab, rights Pico with his snout, climbs to the top: watch this =====
    if (t < Y.run) {
      const k = seg(t, Y.rights - 0.4, Y.salute), u = k < 0.9 ? lerp(0.95, 0.0, k / 0.9) : 0;
      const p = t < Y.salute ? slabFeet(u) : [250, SL.y0];
      const o = stand(p[0], p[1], -1, { walk: t < Y.salute ? walkPh(t, 4) : null, rotAll: t < Y.salute ? -Set.SLOPE : 0, eyes: 'wide', mouth: 'smile' });
      if (t < Y.rights - 0.4) { o.x = 1000; o.y = GR; o.rotAll = 0; o.walk = null; }
      if (inR(t, Y.rights, Y.rights + 2 * F)) o.head = 1.12;
      if (t >= Y.salute) { o.face = 1; o.earJig = inR(t, Y.salute, Y.salute + 0.3) ? 1 : 0; o.earsOut = 0.3; o.look = 0.8; o.lookY = 0.3; o.mouth = 'bigsmile'; }
      return o;
    }
    // ===== the run-up, the roll, the lip, the launch: he opens and flies; flare; sits on the perch =====
    if (t < Y.lip) {
      if (t < Y.run + 0.25) { const o = stand(lerp(150, 285, seg(t, Y.run, Y.run + 0.25)), SL.y0, 1, { walk: walkPh(t, 6), eyes: 'wide', mouth: 'bigsmile', earsUp: 1 }); return o; }
      if (t < Y.roll) { const o = curlInto(stand(285, SL.y0, 1, { eyes: 'wide' }), t, Y.run + 0.25); return o; }
      const k = ei(seg(t, Y.roll, Y.lip)) * 0.75 + seg(t, Y.roll, Y.lip) * 0.25, c = k < 0.1 ? lerp2(TOPC, ballOnSlab(0.03), k / 0.1) : ballOnSlab(lerp(0.03, 0.97, (k - 0.1) / 0.9));
      const o = ball(c, (c[0] - 215) / R); o.blur = 1; return o;
    }
    if (t < Y.lip + 2 * F) { const o = ball(ballOnSlab(0.97), 6); o.sx = 1.15; o.sy = 0.8; return o; }
    if (t < Y.open[0]) { const k = seg(t, Y.lip + 2 * F, Y.open[0]) * 0.5, c = hopPt(k), o = ball(c, 6 + k * 4); o.blur = 1; return o; }
    // in the air: opens in three stages, kite lift, a level glide to the perch, flare, sit
    const GL = { legs: [1, 1, 1, 1], stand: 0, legsSpread: 1, head: 1, headFront: 1, dome: 0.4, tail: 1, eyes: 'wide', mouth: 'bigsmile', earsUp: 1, noShadow: 1, face: 1 };
    const k1 = eo(seg(t, Y.open[0], Y.open[0] + 3 * F)), k2 = eo(seg(t, Y.open[1], Y.open[1] + 3 * F)), k3 = eo(seg(t, Y.open[2], Y.open[2] + 3 * F));
    const o = Object.assign({}, GL);
    o.head = k1; o.earsBack = 0.55 * k2; o.earS = lerp(1, lerp(1.3, 1.6, k2), k1); const l = k3; o.legs = [l, l, l, l]; o.legsSpread = l; o.dome = 0.4 * k3; o.tail = k3;
    if (k1 < 1) { o.eyes = 'closed'; o.mouth = 'sleep'; }
    const CEN = path2(t, [[Y.open[0], hopPt(0.5)], [Y.kite, [1185, 436]], [Y.track, [1250, 360]], [Y.wide2, [1460, 372]], [Y.perch, [BPERCH[0], BPERCH[1] - 150]]], lin);
    o.rotAll = path(t, [[Y.open[0], 0], [Y.kite, -0.17], [Y.wide2 - 0.1, -0.17], [Y.perch - 4 * F, -0.4], [Y.perch, 0]]) + 0.07 * Math.sin(t * 5) * seg(t, Y.kite, Y.kite + 0.2) * (1 - seg(t, Y.wide2, Y.wide2 + 0.1));
    o.earFlap = 0.18 * (t >= Y.kite ? 1 : 0); o.earFlapF = 14;
    if (t >= Y.wide2) { const f = eo(seg(t, Y.wide2 + 0.1, Y.perch - 2 * F)); o.earsBack = 0.55 * (1 - f); o.legsSpread = 1 - f; o.stand = f; o.headFront = f < 0.5 ? 1 : 0; o.eyes = 'wide'; o.mouth = 'o'; }
    if (t < Y.perch) { const g = probeB(Object.assign({}, o, { x: 0, y: 0 })).center; o.x = CEN[0] - g[0]; o.y = CEN[1] - g[1]; o.shadowDy = GR - o.y; o.noShadow = 1; return o; }
    // on the perch
    const p = stand(BPERCH[0], BPERCH[1], 1, { stand: 0.55, eyes: 'wide', mouth: 'bigsmile', earsUp: 0.7, shadow: false });
    if (inR(t, Y.perch, Y.perch + 3 * F)) { p.sy = 0.9; p.sx = 1.06; }
    if (t >= Y.proud) Object.assign(p, { eyes: 'closed', mouth: 'smile', headRot: -0.2, sx: 1.06, sy: 1.06 });
    if (t >= Y.eye) Object.assign(p, { eyes: 'pop', mouth: 'o', headRot: 0, look: 1, lookY: 0.2, sx: 1, sy: 1 });
    if (t >= Y.eye + 0.3) Object.assign(p, { eyes: 'wide', mouth: 'smile', flush: 0.4 });
    if (inR(t, Y.leaf - 0.5, Y.leaf)) Object.assign(p, { look: 1, lookY: -1, sy: 1.12, headDy: -10 });
    if (t >= Y.toCam) Object.assign(p, { look: 0, lookY: 0, eyes: 'happy', mouth: 'giggle' });
    return p;
  }

  // ---------------- Pico at time t ----------------
  const PICO = { eyes: 'normal', crest: 0.3, face: 1 };
  const bareAt = (t) => seg(t, Y.pop, Y.pop + 4 * F);
  function picoBase(t) { const b = bareAt(t); return Object.assign({}, PICO, { bare: b, tailGone: b }); }
  function pico(t) {
    const o = picoBase(t);
    // ===== the hook: the glide in from the top left, low over Bola, up onto the perch =====
    if (t < Y.perchLand) {
      const p = path2(t, [[Y.glide - 0.3, [-260, 260]], [Y.pass, [SPOT - 40, 470]], [Y.perchLand, PPERCH]], (x) => x);
      Object.assign(o, { x: p[0], y: p[1], spread: 1, flap: t < Y.pass ? 0.4 : 1, flapF: 18, hopLegs: 1, eyes: 'happy', crest: 0.9, noShadow: 0, shadowDy: GR - p[1], rot: 0.12, pivot: [0, -200] });
      if (t > Y.perchLand - 0.15) { o.rot = 0; o.flap = 0.6; }
      return o;
    }
    // ===== on the perch: proud, preening, an eye pops open, BONK: pops up, drops onto the ball =====
    if (t < Y.bonk) {
      Object.assign(o, { x: PPERCH[0], y: PPERCH[1], face: -1, eyes: 'closed', crest: 1, bsx: 1.05 });
      if (inR(t, Y.perchLand, Y.perchLand + 3 * F)) { o.bsy = 0.9; o.bsx = 1.1; }
      if (t >= Y.arms) Object.assign(o, { eyes: 'closed', crest: 0.4, headRot: 0.5, wingUp: 0.4 + 0.1 * Math.sin(t * 14), bsx: 1 });
      if (t >= Y.feetOff) Object.assign(o, { headRot: 0.3, eyes: 'normal', eyes2: 'closed', look: -1, lookY: 0.5, wingUp: 0.3 });
      if (t >= Y.feetOff + 0.5) Object.assign(o, { eyes: 'wide', eyes2: null, crest: 0.8, beakOpen: 0.3, headRot: 0 });
      return o;
    }
    if (t < Y.picoLand) {
      const k = seg(t, Y.bonk, Y.picoLand), top = [1460, GR - 2 * R];
      const up = PPERCH[1] - 30 * Math.sin(Math.PI * cl(k / 0.35));
      Object.assign(o, { face: -1, eyes: 'pop', crest: 1.2, beakOpen: 0.4, legsUp: 1, pedal: 1, wingUp: 1 });
      if (k < 0.35) { o.x = PPERCH[0]; o.y = up; } else { const kk = (k - 0.35) / 0.65; o.x = lerp(PPERCH[0], top[0] + 20, kk); o.y = lerp(PPERCH[1], top[1], ei(kk)) - 60 * Math.sin(Math.PI * kk); o.sit = kk; o.legsUp = 0; }
      return o;
    }
    // sitting on the ball, slides off the back, stands; thinks; the idea; takes the tail
    if (t < Y.tail) {
      if (t < Y.uncurl + 0.3) {
        Object.assign(o, { x: 1480, y: GR - 2 * R + 4, sit: 1, face: -1, eyes: 'pop', crest: 1, noShadow: 1 });
        if (inR(t, Y.picoLand, Y.picoLand + 3 * F)) { o.bsy = 0.86; o.bsx = 1.1; }
        if (t >= Y.uncurl) { const k = seg(t, Y.uncurl, Y.uncurl + 0.3); o.x = lerp(1480, 1300, k); o.y = lerp(GR - 2 * R + 4, GR, ei(k)); o.sit = 1 - k; o.eyes = 'wide'; o.noShadow = 0; }
        return o;
      }
      Object.assign(o, { x: 1300, y: GR, face: 1, eyes: 'wide', crest: 0.4, look: 0.6 });
      if (t >= Y.think) Object.assign(o, { wingUp: 0.9, headRot: -0.1, eyes: 'normal', look: -0.5, lookY: 0.5, crest: 0.3 });
      if (t >= Y.think + 0.3) Object.assign(o, { look: 1, lookY: 0.3 });
      if (t >= Y.idea) { const k = t < Y.idea + 3 * F ? 1.08 : 1.15; Object.assign(o, { crest: 1.3, eyes: 'wide', wingUp: t < Y.idea + 0.3 ? 0.6 : 1.3, bsx: k, bsy: k, look: 1, lookY: t < Y.idea + 0.3 ? 0.3 : -1 }); }
      if (t >= Y.tail - 0.25) { const k = seg(t, Y.tail - 0.25, Y.tail); o.x = lerp(1300, 1150, k); o.y = GR - 50 * Math.sin(Math.PI * k); o.hopLegs = k < 1; }
      return o;
    }
    // ===== the lift: tail in beak, flaps, rises; pings; silence and quiver; POP; pink; hangs; drops =====
    if (t < Y.pinkLand) {
      const b = bola(Math.min(t, Y.pop - F)), tip = probeB(b).tailTip;
      Object.assign(o, { face: 1, beakAng: 0.35, eyes: 'closed', crest: 1, spread: t >= Y.brace ? 1 : 0, flap: t >= Y.brace && t < Y.lift3 ? 1 : 0, flapF: 34, wingUp: t < Y.brace ? 0.2 : 1.2, noShadow: 1 });
      if (t < Y.lift1) { o.eyes = 'wide'; o.headRot = 0.1 * Math.sin((t - Y.tail) * 20) * (t < Y.brace ? 1 : 0); }
      if (t >= Y.ping1) o.crest = 0.8;
      if (t >= Y.lift3) { o.bsx = 1.06 + 0.02 * Math.sin(t * 80); o.bsy = 1.06; o.crest = 1.4; }
      if (t < Y.pop) { placeP(o, 'beakTip', [tip[0] + 6, tip[1] - 4]); return o; }
      // after the pop: hangs where he was, tiny wings going, look to us, then drops beside Bola
      const at = placeP(Object.assign({}, o), 'beakTip', [tip[0] + 6, tip[1] - 4]);
      Object.assign(o, { x: at.x, y: at.y, eyes: 'pop', crest: 1, beakAng: 0.1, spread: 1, flap: t < Y.toCam1 ? 1 : 0, flapF: 40, bsx: 1.1, bsy: 1.1 });
      if (t >= Y.toCam1) Object.assign(o, { eyes: 'wide', look: 0, lookY: 0, flap: 0 });
      if (t >= Y.pinkLand - 0.25) { const k = ei(seg(t, Y.pinkLand - 0.25, Y.pinkLand)); o.y = lerp(at.y, GR, k); o.x = lerp(at.x, 1000, k); }
      return o;
    }
    // ===== pink: lands, blush, zips for two leaves, hides; no-no; tiptoes after Bola =====
    if (t < Y.cutL) {
      Object.assign(o, { x: 1000, y: GR, face: 1, eyes: 'wide', crest: 0.6, flush: 0, bsx: 1.1, bsy: 1.1 });
      if (inR(t, Y.pinkLand, Y.pinkLand + 3 * F)) { o.bsy = 0.92; o.bsx = 1.2; }
      if (t >= Y.blush) Object.assign(o, { look: -0.6, lookY: 0.6, flush: 1.4 * seg(t, Y.blush, Y.blush + 0.3) });
      if (t >= Y.blush + 0.25) o.lookY = 1;
      if (t >= Y.blush + 0.4) { const k = seg(t, Y.blush + 0.4, Y.cu1), x = k < 0.5 ? lerp(1000, 900, k * 2) : lerp(900, 960, (k - 0.5) * 2); o.x = x; o.face = k < 0.5 ? -1 : 1; o.walk = 1; }
      if (t >= Y.cu1) Object.assign(o, { x: 960, leaves: 1, look: 0, lookY: 0, flush: 1.4, eyes: 'wide', wingUp: 0.6 });
      if (inR(t, Y.cu1 + 0.25, Y.cu1 + 0.25 + 3 * F)) o.eyes = 'closed';
      if (t >= Y.fl1) Object.assign(o, { look: 0.8, lookY: -0.2 });
      if (t >= Y.blowCrest) Object.assign(o, { brows: 'up', headRot: 0.2 * Math.sin((t - Y.blowCrest) * 18), look: 0.8 });
      if (t >= Y.march) { o.headRot = 0; o.x = lerp(960, 860, seg(t, Y.march + 0.15, Y.cutL)); o.face = -1; o.look = 0.4; }
      return o;
    }
    // ===== MID-L: under Bola on the slab with a leaf net, feet slipping; the pips drift past; WHUMP =====
    const netX = (t) => (t < Y.leap ? lerp(700, 505, ss(seg(t, Y.cutL, Y.leap))) : 505) + 16 * Math.sin((t - Y.cutL) * 7);
    if (t < Y.whump) {
      const x = netX(t), y = Set.slabY(x);
      Object.assign(o, { x, y, face: 1, leaves: 1, eyes: 'wide', look: 0.3, lookY: -1, crest: 0.6, flush: 0.8, wingUp: 0.6, beakAng: -0.25, rot: Math.sin((t - Y.cutL) * 14) * 0.05 });
      if (t >= Y.pip[0]) { o.beakOpen = 0.5; const pi = t < Y.pip[1] ? 0 : t < Y.pip[2] ? 1 : 2; o.lookY = lerp(-1, 0.6, seg(t, Y.pip[pi], Y.pip[pi] + 0.3)); }
      if (t >= Y.eyeOpen) { o.lookY = -1; o.beakOpen = 0.6; }
      if (t >= Y.fall) { o.eyes = 'pop'; o.crest = 1.3; }
      return o;
    }
    // flat along the slab under Bola, peels off top half first, pops round dazed; pats the fallen feathers on
    if (t < Y.unc[0]) {
      const flatRot = -Math.PI / 2 + Set.SLOPE;
      const flat = Object.assign({}, o, { face: 1, eyes: 'pin', crest: 1, legsUp: 1, rot: flatRot, pivot: [0, 0], bsx: 1.12, bsy: 0.75 });
      placeP(flat, 'body', Set.slabAt(HUMPU, 52));
      const k = ss(seg(t, Y.peel, Y.dazed)), stand0 = Set.slabAt(0.4, 0);
      Object.assign(o, flat, { rot: flatRot * (1 - k), bsy: 0.75 + 0.35 * k, x: lerp(flat.x, stand0[0], k), y: lerp(flat.y, stand0[1], k) });
      if (t >= Y.dazed) Object.assign(o, { legsUp: 0, rot: 0, bsx: 1.1, bsy: 1.1, eyes: 'wide', dazed: 1, x: stand0[0], y: stand0[1] });
      return o;
    }
    if (t < Y.nudge) {
      const base = Set.slabAt(0.4, 0);
      Object.assign(o, { x: base[0], y: base[1], face: 1, eyes: 'normal', crest: 0.4, look: -0.5, lookY: 0.5, wingUp: 0.5 + 0.3 * Math.sin(t * 12), bsx: 1.1, bsy: 1.1 });
      if (t >= Y.hears) Object.assign(o, { look: 1, lookY: 0.5, brows: 'up', wingUp: 0.1, eyes: 'wide', crest: 0.1, headRot: 0.12 });
      if (t >= Y.pads) { const k = seg(t, Y.pads, Y.tuck), p = k < 0.75 ? Set.slabAt(lerp(0.4, 0.95, k / 0.75), 0) : arc(Set.slabAt(0.95, 0), HEART, (k - 0.75) / 0.25, 60); o.x = p[0]; o.y = p[1]; o.walk = k < 0.75 ? 1 : null; o.hopLegs = k >= 0.75 && k < 1; }
      if (t >= Y.tuck) Object.assign(o, { x: HEART[0], y: HEART[1], face: -1, eyes: 'wide', look: 0.6, lookY: 0.4, wingUp: inR(t, Y.tuck, Y.tuck + 0.4) ? 1.0 : 0.2, crest: 0.4, brows: 'up', headRot: 0.15 });
      return o;
    }
    // the nudge, the bump, the big push like a swing; waits; the ball comes back: SPLAT
    if (t < Y.splat) {
      Object.assign(o, { x: HEART[0], y: HEART[1], face: -1, eyes: 'wide', crest: 0.5, wingUp: 0.2 });
      if (inR(t, Y.nudge, Y.nudge + 0.2)) { o.rot = -0.2; o.pivot = [0, 0]; }
      if (t >= Y.bumpBack) { o.eyes = t < Y.bumpBack + 0.2 ? 'pop' : 'happy'; o.crest = t < Y.bumpBack + 0.2 ? 1.2 : 0.6; }
      if (t >= Y.bumpBack + 0.2) { const k = seg(t, Y.bumpBack + 0.2, Y.push - 0.05), p = arc(HEART, [985, GR], k, 30); o.x = p[0]; o.y = p[1]; o.hopLegs = k < 1; o.rot = k >= 1 ? 0.15 : 0; o.pivot = [0, 0]; o.eyes = 'happy'; }
      if (t >= Y.push) { Object.assign(o, { x: 985, y: GR, rot: -0.3, wingUp: 1.0, eyes: 'closed', crest: 1, pivot: [0, 0] }); }
      if (t >= Y.push + 0.25) Object.assign(o, { rot: 0, wingUp: 0.9, spread: 0.6, eyes: 'happy', crest: 0.6 });
      if (t >= Y.glance) Object.assign(o, { eyes: 'normal', look: 0, lookY: 0, face: -1 });
      if (t >= Y.turnBack) Object.assign(o, { eyes: 'pop', crest: 1.3, look: -1, lookY: -0.4, beakOpen: 0.4, spread: 1, wingUp: 1.2 });
      return o;
    }
    // plastered on the front of the ball through the hop; flat under the landing; peels up; wow
    if (t < Y.cutL2) {
      const B_ = bola(t);
      if (t < Y.land + 3 * F) { const c = probeB(B_).center; Object.assign(o, { face: -1, eyes: 'pop', crest: 1.3, spread: 1, wingUp: 1.4, legsUp: 1, rot: -0.25, pivot: [0, -200], noShadow: 1 }); placeP(o, 'body', [c[0] + R * 0.78, c[1] - 10]); return o; }
      if (t < Y.again) { Object.assign(o, { face: 1, eyes: 'pin', crest: 1, legsUp: 1, rot: Math.PI / 2, pivot: [0, 0], x: 1250, y: GR - 6, bsy: 0.75, bsx: 1.12 }); return o; }
      if (t < Y.again + 6 * F) { const k = ss(seg(t, Y.again, Y.again + 6 * F)); Object.assign(o, { face: 1, eyes: 'pin', crest: 1, rot: Math.PI / 2 * (1 - k), pivot: [0, 0], x: lerp(1250, 1340, k), y: GR, bsy: lerp(0.75, 1.1, k), bsx: 1.1 }); return o; }
      Object.assign(o, { x: 1340, y: GR, face: -1, eyes: 'wide', dazed: t < Y.again + 12 * F ? 1 : 0, crest: 0.6, bsx: 1.1, bsy: 1.1 });
      if (t >= Y.wow) { const st = Math.floor((t - Y.wow) / 0.17) % 3; Object.assign(o, { eyes: 'wide', beakOpen: 0.4, crest: 1.2, look: st === 1 ? -1 : 1, face: st === 1 ? 1 : -1, wingUp: 0.6 + 0.5 * Math.abs(Math.sin((t - Y.wow) * 18)), flush: 0.6 }); }
      return o;
    }
    // ===== MID-L: zips up the slab, tucks in three stages, the flat-tyre roll: thunk, thunk, stall =====
    if (t < Y.rights + 9 * F) {
      if (t < Y.tuckP[0]) { const k = seg(t, Y.cutL2, Y.tuckP[0]), p = k < 0.75 ? Set.slabAt(lerp(0.95, 0, k / 0.75), 0) : [lerp(SL.x0, 230, (k - 0.75) / 0.25), SL.y0]; Object.assign(o, { x: p[0], y: p[1], face: -1, walk: 1, eyes: 'happy', crest: 1, rot: k < 0.75 ? Set.SLOPE * 0.5 : 0, pivot: [0, 0] }); return o; }
      // tucked into a lumpy ball (the beak sticks out); rolls like a wheel with a flat
      const k1 = seg(t, Y.tuckP[0], Y.tuckP[0] + 2 * F), k2 = seg(t, Y.tuckP[1], Y.tuckP[1] + 2 * F), k3 = seg(t, Y.tuckP[2], Y.tuckP[2] + 2 * F);
      Object.assign(o, { face: 1, eyes: 'closed', crest: 0.2, headDy: 60 * k1, headRot: 0.5 * k1, wingUp: -0.2 * k2, sit: k3, bsx: 1.1, bsy: 1.1, pivot: [0, -150], noShadow: 1 });
      const H = Math.PI / 2, keys = [[Y.tip, 0, 0.0], [Y.thunk1, H, 0.16], [Y.thunk2, H + 2 * Math.PI, 0.3], [Y.creak, H + 3.5 * Math.PI, 0.4], [Y.stall, H + 4 * Math.PI, 0.46]];
      let rot = 0, u = 0;
      if (t < Y.tip) { rot = 0.12 * Math.sin((t - Y.tuckP[2]) * 20) * seg(t, Y.tuckP[2], Y.tip); u = -0.02; }
      else if (t < Y.stall) { for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const k = seg(t, keys[i - 1][0], keys[i][0]); const e = i === 4 ? eo(k) : lin(k); rot = lerp(keys[i - 1][1], keys[i][1], e); u = lerp(keys[i - 1][2], keys[i][2], k); break; } }
      else { rot = H + 4 * Math.PI; u = 0.46; }
      o.rot = rot;
      // rest the lowest point (the beak tip, the round body or the head) on the slab surface
      const base = u < 0 ? [250, SL.y0] : Set.slabAt(u, 0), nx = Math.sin(Set.SLOPE), ny = -Math.cos(Set.SLOPE);
      const q = probeP(Object.assign({}, o, { x: 0, y: 0 }));
      let mn = 1e9; for (const [k, r] of [['beakTip', 0], ['body', 92], ['headTop', 0], ['head', 56]]) if (q[k]) mn = Math.min(mn, q[k][0] * nx + q[k][1] * ny - r);
      o.x = base[0] - nx * mn; o.y = base[1] - ny * mn;
      if (t >= Y.stall) { o.legsUp = 1; o.sit = 0; o.eyes = 'pin'; o.crest = 1; o.x += inR(t, Y.stall, Y.stall + 4 * F) ? 2 * Math.sin(t * 90) : 0; }
      if (t >= Y.pedal) { o.pedal = 1; o.eyes = 'wide'; o.look = 0; o.lookY = 0; }
      if (t >= Y.rights) { const k = ss(seg(t, Y.rights, Y.rights + 6 * F)); o.rot = lerp(Math.PI * 1.5, Math.PI * 2, k); o.sit = 1 - seg(t, Y.rights + 3 * F, Y.rights + 9 * F); o.headDy = 60 * (1 - k); o.legsUp = k < 0.5 ? 1 : 0; o.eyes = 'wide'; }
      return o;
    }
    // hops off by the lip and watches; takes off beside the lip as Bola launches; flies beside him
    if (t < Y.lip) {
      const k = seg(t, Y.rights + 9 * F, Y.salute), p = arc(Set.slabAt(0.44, 0), [985, GR], k, 80);
      Object.assign(o, { x: p[0], y: p[1], face: -1, eyes: 'wide', crest: 0.8, look: 0.4, lookY: -0.6, hopLegs: k < 1 });
      if (t >= Y.salute) Object.assign(o, { x: 985, y: GR, eyes: 'wide', wingUp: 0.4 + 0.3 * Math.sin(t * 10), flush: 0.5 });
      if (t >= Y.roll) Object.assign(o, { look: -0.5, lookY: -0.3, eyes: 'pop', crest: 1.2 });
      return o;
    }
    // flying beside Bola: below him, wing tip to paw from Y.touch; then he lands sitting on Bola's back
    const seatAt = once('seat', () => { const q = probeB(bola(Y.perch + 0.2)); return [q.top[0] - 6, q.top[1] + 10]; });
    if (t < Y.picoPerch) {
      const b = bola(t), Bq = probeB(b), paw = Bq.paw || Bq.center;
      Object.assign(o, { face: 1, spread: 1, flap: 1, flapF: 22, hopLegs: 1, eyes: 'happy', crest: 1, noShadow: 1, rot: 0.1, pivot: [0, -200] });
      const fly = [paw[0] + 40, paw[1] + 380];
      const tgt = t < Y.open[2] + 0.2 ? lerp2([985, GR], fly, ss(seg(t, Y.open[0], Y.open[2] + 0.2))) : fly; if (t < Y.open[0]) Object.assign(o, { spread: 0.5, flap: 1, eyes: 'pop', rot: 0 });
      o.x = tgt[0]; o.y = tgt[1];
      if (inR(t, Y.touch, Y.wide2 + 0.2)) { o.flap = 0.15; o.eyes = 'wide'; o.look = -0.2; o.lookY = -1; }
      if (t >= Y.wide2 + 0.2) { const k = ss(seg(t, Y.wide2 + 0.2, Y.picoPerch)), seat = placeP(Object.assign({}, o, { sit: 1, spread: 0, rot: 0 }), 'bottom', seatAt); o.x = lerp(o.x, seat.x, k); o.y = lerp(o.y, seat.y, k); o.rot = 0.1 * (1 - k); o.sit = k; }
      return o;
    }
    // ===== on Bola's back on the perch: proud; "pff"; one eye; wings crossed; the leaf; a slow blink =====
    Object.assign(o, { face: 1, sit: 1, eyes: 'closed', crest: 1, bsx: 1.12, bsy: 1.12, shadow: false, noShadow: 1 });
    placeP(o, 'bottom', seatAt);
    if (inR(t, Y.picoPerch, Y.picoPerch + 2 * F)) { o.bsy = 0.95; o.bsx = 1.18; }
    if (t >= Y.eye) Object.assign(o, { eyes: 'normal', eyes2: 'closed', look: -0.2, lookY: 1 });
    if (t >= Y.eye + 0.3) Object.assign(o, { eyes: 'wide', eyes2: null, flush: 1.4, wingUp: 0.55, brows: 'up', crest: 0.3 });
    if (t >= Y.leaf) Object.assign(o, { leaves: 1, look: 0.6, lookY: 0.4 });
    if (t >= Y.toCam) { o.look = 0; o.lookY = 0; o.eyes = inR(t, Y.toCam + 0.2, Y.toCam + 0.4) ? 'closed' : 'normal'; o.lid = 0.7; }
    return o;
  }

  // ---------------- feathers ----------------
  // pings: four feathers fly off Pico during the lift (one per ping), out of frame
  const PINGS = [[Y.ping1, 'tailTip', [-260, -380]], [Y.ping2, 'wingTip', [-200, -460]], [Y.ping3, 'wingTip', [260, -420]], [Y.ping4, 'headTop', [60, -520]]];
  // the POP ring: 12 feathers; the first seven land on Bola in order (two wings, three tail fan, the crest group)
  const RING = Array.from({ length: 12 }, (_, i) => ({ a: -Math.PI / 2 + i * Math.PI * 2 / 12, seed: 4800 + i * 5 }));
  const BOLA_SLOTS = [['wingL', Y.fl1], ['wingR', Y.fl2], ['tail0', Y.fl3], ['tail1', Y.fl3 + 2 * F], ['tail2', Y.fl3 + 4 * F], ['crest', Y.fl4]];
  // attachment points on Bola for his borrowed feathers (from his probe): [point, rotation]
  function bolaSlot(Bq, b, name, t) {
    const c = Bq.center, f = b.face ?? 1, top = Bq.top;
    const fl = Math.sin(t * 22) * (inR(t, Y.wings, Y.wings + 0.5) || inR(t, Y.leap, Y.eyeOpen) ? 0.35 : 0);
    if (name === 'wingL') return [[c[0] - f * 30, top[1] + 30], -f * (0.9 + fl)];
    if (name === 'wingR') return [[c[0] + f * 50, top[1] + 34], f * (0.7 + fl)];
    if (name.startsWith('tail')) { const i = +name[4], tp = Bq.tailTip || Bq.back; return [[tp[0] + f * 6, tp[1] - 6], -f * (1.2 + i * 0.35)]; }
    if (name === 'crest') { const h = Bq.headTop || Bq.top; return [[h[0], h[1] + 6], 0.1]; }
    return [c, 0];
  }
  function drawFeathers(ctx, t, b, p) {
    const Bq = probeB(b), Pq = probeP(p);
    // pings
    for (const [t0, anc, v] of PINGS) {
      if (t < t0 || t > t0 + 1.6) continue;
      const k = t - t0, src = once('ping' + t0, () => probeP(pico(t0))[anc] || [1300, 500]);
      const x = src[0] + v[0] * k, y = src[1] + v[1] * k + 260 * k * k;
      if (k < 0.15) { ctx.save(); ctx.globalAlpha = 1 - k / 0.15; G.ellipse(ctx, src[0], src[1], 20 + 60 * k, 20 + 60 * k, { lw: 4, seed: 4900, stroke: '#FFFFFF' }); ctx.restore(); }
      Ch.feather(ctx, x, y, k * 9, { seed: 4910 + t0 * 10 });
    }
    // the ring and its fall
    if (t >= Y.pop && t < Y.cutL) {
      const ctr = once('popC', () => probeP(pico(Y.pop)).body);
      RING.forEach((r, i) => {
        const rr = 170 * eo(seg(t, Y.pop, Y.pop + 4 * F));
        const ringPt = [ctr[0] + Math.cos(r.a) * rr, ctr[1] + Math.sin(r.a) * rr * 0.85];
        const hold = Y.pop + 8 * F;
        if (t < hold) { Ch.feather(ctx, ringPt[0], ringPt[1], r.a + Math.PI / 2, { seed: r.seed }); return; }
        const slot = BOLA_SLOTS[i];
        if (slot) {
          const [name, tl] = slot; if (t >= tl) return;  // landed: drawn on Bola
          const k = seg(t, hold, tl), tgt = bolaSlot(Bq, b, name, t);
          const x = lerp(ringPt[0], tgt[0][0], ss(k)) + 40 * Math.sin(k * 9 + i) * (1 - k), y = lerp(ringPt[1], tgt[0][1], k);
          Ch.feather(ctx, x, y, lerp(r.a + Math.PI / 2, tgt[1], k) + 0.4 * Math.sin(k * 9 + i) * (1 - k), { seed: r.seed });
        } else {
          const k = seg(t, hold, hold + 3.2), gy = GR - 4;
          const x = ringPt[0] + 50 * Math.sin(k * 8 + i), y = lerp(ringPt[1], gy, k);
          Ch.feather(ctx, x, y, k >= 1 ? Math.PI / 2 + 0.2 * i : r.a + Math.PI / 2 + 0.5 * Math.sin(k * 8 + i), { seed: r.seed });
        }
      });
    }
    // the ground feathers stay where they fell (stage area) through the end
    if (t >= Y.cutL) RING.slice(6).forEach((r, i) => { const ctr = once('popC', () => probeP(pico(Y.pop)).body); Ch.feather(ctx, ctr[0] + Math.cos(r.a) * 170 + 50 * Math.sin(8 + i + 6), GR - 4, Math.PI / 2 + 0.2 * (i + 6), { seed: r.seed }); });
    // feathers on Bola: wings and tail until the pips; the crest until it slides off into his paw, then behind his ear
    const onB = (name, from, to) => t >= from && t < to;
    const pipT = { wingL: Y.pip[0], wingR: Y.pip[1], tail0: Y.pip[2], tail1: Y.pip[2], tail2: Y.pip[2] };
    for (const [name, tl] of BOLA_SLOTS) {
      if (name === 'crest') continue;
      if (onB(name, tl, pipT[name])) { const [pt, rot] = bolaSlot(Bq, b, name, t); Ch.feather(ctx, pt[0], pt[1], rot, { seed: 4800 + BOLA_SLOTS.findIndex((s) => s[0] === name) * 5 }); }
      // the pip: peels off and drifts down past Pico onto the slab
      if (t >= pipT[name] && t < Y.unc[0]) {
        const k = seg(t, pipT[name], pipT[name] + 1.2), src = once('pip' + name, () => { const bb = bola(pipT[name]); return bolaSlot(probeB(bb), bb, name, pipT[name])[0]; });
        const x = src[0] + 60 * Math.sin(k * 7) + 30 * k, y = lerp(src[1], Set.slabY(src[0] + 30) - 4, k);
        Ch.feather(ctx, x, y, k >= 1 ? Set.SLOPE + Math.PI / 2 : 0.5 * Math.sin(k * 7), { seed: 4950 + name.length });
      }
    }
    // the crest: on his head (flops over his eyes at the squeak), then on his head through the fall, slides into his paw, then behind his ear
    if (t >= Y.fl4 && t < Y.end) {
      let pt, rot;
      if (t < Y.unc[1]) { const s = bolaSlot(Bq, b, 'crest', t); pt = s[0]; rot = s[1]; if (inR(t, Y.squeak, Y.blowCrest + 0.15)) { rot = (b.face ?? 1) * 2.6; const e = Bq.eye || Bq.top; pt = [e[0], e[1] - 10]; } }
      else if (t < Y.tuck) { const k = ss(seg(t, Y.unc[1], Y.unc[2])), a = Bq.headTop, pw = Bq.paw || Bq.center; pt = lerp2([a[0], a[1] + 6], [pw[0], pw[1] - 30], k); rot = lerp(0.1, 0.6, k); }
      else { const k = ss(seg(t, Y.tuck, Y.tuck + 0.35)), pw = once('pawAtTuck', () => { const bb = bola(Y.tuck - F); const q = probeB(bb); return (q.paw || q.center); }); const ear = Bq.ear || Bq.top; pt = lerp2([pw[0], pw[1] - 30], [ear[0] - 6, ear[1] + 10], k); rot = lerp(0.6, -0.5, k); if (t >= Y.lip && t < Y.perch) rot += 0.3 * Math.sin(t * 30); }
      Ch.feather(ctx, pt[0], pt[1], rot, { seed: 4830, s: 0.8 });
    }
    // Pico's patched-on feathers (patchy, from the low point) until "pff"
    const patch = [[Y.unc[0], 'tailTip', Math.PI + 0.4, [0, -4]], [Y.unc[1], 'body', -1.9, [-50, -10]], [Y.unc[2], 'body', 2.3, [40, 20]], [Y.unc[0], 'tailTip', Math.PI + 0.9, [6, 6]], [Y.unc[1], 'body', -1.5, [-56, 30]]];
    patch.forEach(([t0, anc, rot, d], i) => {
      if (t < t0) return;
      const a = Pq[anc] || Pq.body, f = p.face ?? 1;
      if (t < Y.pff) { Ch.feather(ctx, a[0] + d[0] * f, a[1] + d[1], rot * f + (p.rot ?? 0), { seed: 4970 + i * 3, s: 0.9 }); return; }
      const k = seg(t, Y.pff + i * 0.05, Y.pff + 0.5 + i * 0.05), x = a[0] + d[0] * f + 20 * Math.sin(k * 6), y = lerp(a[1] + d[1], PERCH.top - 6, ei(k));
      Ch.feather(ctx, x, y, k >= 1 ? Math.PI / 2 + i * 0.3 : rot * f + k * 1.5, { seed: 4970 + i * 3, s: 0.9 });
    });
  }
  const memo = new Map();
  const once = (key, fn) => { if (!memo.has(key)) memo.set(key, fn()); return memo.get(key); };

  // Pico's leaves: two like a towel (pink, embarrassed), or one held up as a net
  function drawLeaves(ctx, p, t) {
    if (!p.leaves) return;
    const Pq = probeP(p), b = Pq.body, f = p.face ?? 1;
    if (p.leaves === 2) { const w = Pq.wingTip || b; Set.leaf(ctx, b[0] + f * 30, b[1] - 120, f * 0.3, 1.0, 2470); Set.leaf(ctx, b[0] + f * 50, b[1] + 70, f * 0.15, 0.8, 2474); return; }
    Set.leaf(ctx, b[0] + f * 40, b[1] + 92, f * 0.12, 0.95, 2470); Set.leaf(ctx, b[0] + f * 10, b[1] + 96, -f * 0.18, 0.95, 2474);
  }
  // the leaf Bola hands over at the end
  function drawHandLeaf(ctx, t, b, p) {
    if (t < Y.leaf - 0.5 || t >= Y.leaf) return;
    const Bq = probeB(b), m = Bq.nose || Bq.center, k = seg(t, Y.leaf - 0.5, Y.leaf - 0.2), k2 = seg(t, Y.leaf - 0.2, Y.leaf);
    const src = [1880, 640], at = k2 > 0 ? lerp2([m[0], m[1]], probeP(p).body, ss(k2)) : lerp2(src, [m[0], m[1]], ss(k));
    Set.leaf(ctx, at[0], at[1] + 80, 0.3 - 0.5 * k2, 0.7, 2480);
  }

  // ---------------- draw ----------------
  function drawWorld(ctx, t, cam) {
    const b = bola(t), p = pico(t);
    Set.sky(ctx, cam);
    if (t < SC.OPEN + 0.5) Set.sun(ctx, 960, -620, 1);
    Set.jungle(ctx, cam);
    Set.wall(ctx, cam);
    Set.ground(ctx);
    if (t < SC.OPEN + 0.6) {
      const a = 0.32 * (1 - seg(t, SC.OPEN - 0.2, SC.OPEN + 0.6)) * seg(t, 0.1, 0.6);
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#FFF2B0';
      for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(960 + i * 30, -620); ctx.lineTo(960 + i * 260 - 70, GR); ctx.lineTo(960 + i * 260 + 70, GR); ctx.closePath(); ctx.fill(); }
      ctx.restore();
    }
    const plantTaken = t >= Y.cu1 - 0.1 ? 2 : 0;
    Set.leafPlant(ctx, 860, 230, plantTaken, 2500);
    Set.leafPlant(ctx, 1900, 300, t >= Y.leaf - 0.5 ? 1 : 0, 2520);
    Set.launch(ctx);
    Ch.stoneBall(ctx, { x: STONE, y: GR });
    Set.perch(ctx, pulse(t, Y.bonk, 0.35));
    // ground shadow for the flight (Bola's shadow travels along the ground)
    if (inR(t, Y.lip, Y.perch)) { const c = probeB(b).center; ctx.save(); ctx.globalAlpha = 0.16; G.ellipse(ctx, c[0], GR + 2, 90, 14, { fill: '#3A2A10', lw: 0, seed: 2600 }); ctx.restore(); }
    // speed ghosts on the fast roll and launch
    if (b.blur) for (const [dx, a] of [[-50, 0.25], [-100, 0.12]]) { ctx.save(); ctx.globalAlpha = a; Ch.bola(ctx, Object.assign({}, b, { x: b.x + dx, y: b.y + dx * 0.44, noShadow: 1 })); ctx.restore(); }
    // draw order: Pico is under Bola when squashed or flat under him; otherwise Bola first
    const picoUnder = inR(t, Y.whump, Y.dazed) || inR(t, Y.land, Y.again);
    if (picoUnder) { Ch.pico(ctx, p); Ch.bola(ctx, b); }
    else if (inR(t, Y.picoLand, Y.uncurl + 0.3) || inR(t, Y.splat, Y.land) || inR(t, Y.lip, Y.picoPerch)) { Ch.bola(ctx, b); Ch.pico(ctx, p); }
    else if (inR(t, Y.tail - 0.25, Y.pop)) { Ch.pico(ctx, p); Ch.bola(ctx, b); }
    else { Ch.bola(ctx, b); Ch.pico(ctx, p); }
    drawLeaves(ctx, p, t);
    drawFeathers(ctx, t, b, p);
    drawHandLeaf(ctx, t, b, p);
    // fluff motes off pink Pico when he lands
    for (const t0 of [Y.pinkLand, Y.picoPerch]) if (inR(t, t0, t0 + 0.6)) { const k = seg(t, t0, t0 + 0.6), Pq = probeP(p); ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 3; i++) G.ellipse(ctx, Pq.body[0] - 50 + i * 50, Pq.body[1] - 60 - 60 * k - i * 10, 10, 9, { fill: '#FFD9E6', lw: 3, seed: 2610 + i, stroke: '#22150F' }); ctx.restore(); }
    // dazed stars over Pico
    if (p.dazed) { const Pq = probeP(p); for (let i = 0; i < 3; i++) { const k = ((t * 1.4 + i / 3) % 1); ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * k); G.star(ctx, Pq.headTop[0] - 40 + i * 40, Pq.headTop[1] - 20 - 26 * k, 15, { fill: '#FFE04A', seed: 2620 + i, lw: 3 }); ctx.restore(); } }
    // hits
    const Pq = probeP(p), Bq = probeB(b);
    if (inR(t, Y.bonk, Y.bonk + 0.7)) Set.bonk(ctx, PERCH.s0, GR - R, seg(t, Y.bonk, Y.bonk + 0.7), Math.PI, 1);
    if (inR(t, Y.bonk, Y.bonk + 0.8)) { for (let i = 0; i < 5; i++) { const k = seg(t, Y.bonk + i * 0.05, Y.bonk + 0.8); ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, PERCH.c0 + 40 + i * 50, PERCH.top + 40 + 240 * k * k, 6, 5, { fill: '#E8C88C', lw: 2.5, seed: 2640 + i, stroke: '#22150F' }); ctx.restore(); } }
    if (inR(t, Y.pop, Y.pop + 0.4)) { const k = seg(t, Y.pop, Y.pop + 0.4), c = Pq.body; ctx.save(); ctx.globalAlpha = 1 - k; G.ellipse(ctx, c[0], c[1], 60 + 220 * k, 60 + 200 * k, { lw: 8, seed: 2650, stroke: '#FFFFFF' }); ctx.restore(); }
    if (inR(t, Y.whump, Y.whump + 0.7)) Set.bonk(ctx, 430, Set.slabY(430) - 40, seg(t, Y.whump, Y.whump + 0.7), -Math.PI / 2, 0.9);
    if (inR(t, Y.splat, Y.splat + 0.6)) Set.bonk(ctx, Bq.front[0], Bq.front[1] - 40, seg(t, Y.splat, Y.splat + 0.6), 0, 0.9);
    if (inR(t, Y.stall, Y.stall + 0.6) && Pq.beakTip) Set.bonk(ctx, Pq.beakTip[0], Pq.beakTip[1], seg(t, Y.stall, Y.stall + 0.6), -Math.PI / 2, 0.6);
    for (const t0 of [Y.thunk1, Y.thunk2]) if (inR(t, t0, t0 + 0.3) && Pq.beakTip) { const k = seg(t, t0, t0 + 0.3); ctx.save(); ctx.globalAlpha = 1 - k; for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * 0.5; G.line(ctx, [[Pq.beakTip[0] + Math.cos(a) * (14 + 20 * k), Pq.beakTip[1] + Math.sin(a) * (14 + 20 * k)], [Pq.beakTip[0] + Math.cos(a) * (32 + 26 * k), Pq.beakTip[1] + Math.sin(a) * (32 + 26 * k)]], { lw: 5, color: '#22150F', seed: 2660 + i }); } ctx.restore(); }
    Set.dust(ctx, SPOT, GR, seg(t, Y.bump, Y.bump + 0.5), 0.6);
    Set.dust(ctx, 1330, GR, seg(t, Y.ground, Y.ground + 0.5), 0.8);
    Set.dust(ctx, LIFTX, GR, seg(t, Y.bolaSit, Y.bolaSit + 0.5), 0.7);
    Set.dust(ctx, 430, Set.slabY(430), seg(t, Y.whump, Y.whump + 0.5), 0.9);
    Set.dust(ctx, 1380, GR, seg(t, Y.land, Y.land + 0.5), 1);
    Set.dust(ctx, BPERCH[0], PERCH.top, seg(t, Y.perch, Y.perch + 0.4), 0.5);
    // speed lines on the glide
    if (inR(t, Y.kite, Y.wide2 + 0.2)) { const c = Bq.center; ctx.save(); ctx.globalAlpha = 0.7; for (let i = 0; i < 4; i++) { const y = c[1] - 60 + i * 40, x = c[0] - 190 - (i % 2) * 40; G.line(ctx, [[x, y], [x - 90, y + 4]], { lw: 5, color: '#FFFFFF', seed: 2680 + i }); } ctx.restore(); }
    return { b, p };
  }

  // ---------------- the camera ----------------
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const WIDE = { cx: 960, cy: 540, z: 1 };
  const OPEN0 = { cx: 960, cy: -540, z: 1 };
  const MIDR = { cx: 1225, cy: 445, z: 1.4 };
  const MIDL = { cx: 640, cy: 440, z: 1.2 };
  const MIDP = { cx: 1560, cy: 330, z: 1.5 };
  const cuOn = (pt, dy = 0) => ({ cx: pt[0], cy: pt[1] + dy, z: 2.6 });
  function camAt(t) {
    if (t < SC.OPEN) return camLerp(OPEN0, WIDE, ss(seg(t, 0.35, SC.OPEN)));
    if (t < Y.push1) return WIDE;
    if (t < Y.cu1) return camLerp(WIDE, MIDR, eo(seg(t, Y.push1, Y.push1 + 0.25)));
    if (t < Y.fl1) return once('cu1', () => cuOn(probeP(pico(Y.cu1 + 0.1)).head, 60));
    if (t < Y.cutL) return MIDR;
    if (inR(t, Y.cu2, Y.fall)) return once('cu2', () => cuOn(probeB(bola(Y.cu2 + 0.1)).head, 30));
    if (inR(t, Y.tuck, Y.nudge)) return once('cu3', () => { const a = probeB(bola(Y.tuck + 0.2)).head; return { cx: a[0] + 60, cy: a[1] + 10, z: 2.4 }; });
    if (t < Y.splat + 3 * F) return MIDL;
    if (t < Y.cutL2) return WIDE;
    if (t < Y.run) return MIDL;
    if (t < Y.track) return WIDE;
    if (t < Y.wide2) { const c = probeB(bola(t)).center; return camLerp(WIDE, { cx: cl(c[0] + 60, 600, 1400), cy: cl(c[1] + 150, 340, 700), z: 1.5 }, eo(seg(t, Y.track, Y.track + 0.2))); }
    if (t < Y.proud) return WIDE;
    return camLerp(WIDE, MIDP, ss(seg(t, Y.proud, Y.proud + 8 * F)));
  }
  function shake(t) {
    let a = 0;
    a += 14 * pulse(t, Y.bonk, 2 * F + 0.05);
    a += 10 * pulse(t, Y.whump, 2 * F + 0.05);
    a += 8 * pulse(t, Y.splat, 0.1);
    a += 6 * pulse(t, Y.land, 0.1);
    a += 5 * pulse(t, Y.stall, 0.1);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  // ---------------- the end card: "Bola and Pico" (EGG's card), then Subscribe for more ----------------
  function endCard(ctx, t) {
    const lt = t - Y.end;
    const g = ctx.createLinearGradient(0, 0, 0, G.H); g.addColorStop(0, '#FFF4D8'); g.addColorStop(1, '#FFE2A8'); ctx.fillStyle = g; ctx.fillRect(0, 0, G.W, G.H);
    ctx.save(); ctx.globalAlpha = 0.25; G.rays(ctx, G.W / 2, 420, { n: 24, r0: 200, r1: 1500, color: '#FFD27A', lw: 30, seed: 2100, spin: lt * 0.05 }); ctx.restore();
    const size = 170, y = 430;
    const parts = [['B', '#DC7A40'], ['o', null], ['la', '#DC7A40'], [' and ', '#5A3A22'], ['Pico', '#26336E']];
    const wOf = (s) => (s === 'o' ? size * 0.92 : G.measure(ctx, s, s === ' and ' ? size * 0.55 : size, 'Bungee', '400'));
    const total = parts.reduce((a, [s]) => a + wOf(s), 0);
    let x = (G.W - total) / 2, i = 0;
    for (const [s, col] of parts) {
      const w = wOf(s), t0 = 0.1 + i * 0.16, k = seg(lt, t0, t0 + 0.35), bounce = 1 - bo(k);
      if (s === 'o') {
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
      if (TH) { G.text(ctx, 'FLY?', 330, 210, { size: 230, fam: 'Bungee', weight: '400', color: '#FFD43B', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18, boil: 0 }); return; }
      if (t < SC.OPEN) {
        const a = seg(t, 0.15, 0.55) * (1 - seg(t, 1.35, 1.8));
        G.text(ctx, 'Glow Films', G.W / 2, 600 - 380 * ss(seg(t, 0.35, SC.OPEN)), { size: 150, fam: 'Caveat', weight: '700', color: '#FFF8E6', align: 'center', baseline: 'middle', alpha: a, stroke: '#7A4A12', strokeW: 12, boil: 0 });
      }
    },
  });
  globalThis.FLY = { bola, pico, camAt, probeB, probeP };
})();
