// BOO! (Giffy episode 3): the picture. Giffy tries to win peekaboo against Zip, a baby meerkat with a field of
// burrows. His neck goes in after her, comes out of another hole facing his own bottom, and comes back wearing her
// cousins. Then it is his turn ... and the whole field answers. Every time comes from score.js.
// Cute only: no teeth, no anger, no spiral eyes, no water. Every transformation is shown in stages; every hit touches.
(function () {
  const SC = globalThis.SCORE, B = SC.B, Y = SC.sync, BT = SC.BEAT, F = 1 / SC.FPS;
  const Set = globalThis.Set_, GR = Set.GR, H = Set.HOLES;
  Object.keys(H).forEach((k) => { H[k].id = k; });
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const back = (x) => { const c = 2.2; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const lerp = (a, b, k) => a + (b - a) * k;
  const L2 = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
  const inR = (t, a, b) => t >= a && t < b;
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  const bump01 = (t, t0, d) => (t >= t0 && t < t0 + d ? Math.sin(Math.PI * (t - t0) / d) : 0);
  const blink = (t, t0) => inR(t, t0, t0 + 3 * F);
  const ratchet = (t, a, b, n) => { const k = seg(t, a, b) * n; if (k >= n) return 1; const i = Math.floor(k), f = k - i; return (i + eo(Math.min(1, f / 0.45))) / n; };
  const wob = (t, t0, f = 9, damp = 4) => (t < t0 ? 0 : Math.exp(-(t - t0) * damp) * Math.sin((t - t0) * f));
  // Zip's pop: 3 frames with overshoot (sy 1.3, 0.9, 1), then dead still
  const popS = (t, t0) => (t < t0 ? 0 : t < t0 + F ? 0.55 : t < t0 + 2 * F ? 1.3 : t < t0 + 3 * F ? 0.9 : 1);

  const scratch = G.makeCanvas(8, 8).getContext('2d');
  const I = scratch.getTransform();   // identity (world = canvas)
  const memo = new Map();
  const once = (key, fn) => { if (!memo.has(key)) memo.set(key, fn()); return memo.get(key); };

  // ---------------- the world ----------------
  const GX = 420, GY = 1380;                                   // where Giffy stands
  const SH = [72, -262];                                       // his shoulder (local)
  const rimY = (h) => h.y - h.rx * 0.32 * 1.75;               // back edge of a burrow's mound
  const overJ = (h, dx = -6) => [h.x + dx, rimY(h) + 8];        // his chin resting just behind a burrow, looking in
  const TREE = { x: 1000, y: 1292, r: 172, cy: 1030 };
  const XT = 985, YT = 1262;   // he hides behind it (one step further back than where he stands)                                              // where he stands to hide behind the tree
  Set.avoid = [[TREE.x, TREE.y, 60]];
  // the tunnel his neck takes: into B, back under his own hooves, out of D
  const TUN = [[H.B.x - 18, H.B.y + 30], [585, 1478], [505, 1428], [430, 1412], [355, 1412], [260, 1420], [H.D.x + 12, H.D.y + 26]];
  const polyLen = (P) => { let L = 0; for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return L; };
  const polyAt = (P, k) => { const L = polyLen(P) * cl(k); let d = 0; for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (d + l >= L) return L2(P[i - 1], P[i], (L - d) / (l || 1)); d += l; } return P[P.length - 1].slice(); };
  const polyCut = (P, k) => { const L = polyLen(P) * cl(k), out = [P[0]]; let d = 0; for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (d + l >= L) { out.push(L2(P[i - 1], P[i], (L - d) / (l || 1))); return out; } out.push(P[i]); d += l; } return out; };
  // tunnel fractions where the bump passes under his front and hind hooves
  const P_FORE = 0.36, P_HIND = 0.62;

  // ---------------- neck geometry (world space) ----------------
  const dirA = (a) => [Math.cos(a), Math.sin(a)];
  function bez(P0, P1, P2, P3, n = 40) { const o = []; for (let i = 0; i <= n; i++) { const t = i / n, a = (1 - t) ** 3, b = 3 * (1 - t) ** 2 * t, c = 3 * (1 - t) * t * t, d = t ** 3; o.push([a * P0[0] + b * P1[0] + c * P2[0] + d * P3[0], a * P0[1] + b * P1[1] + c * P2[1] + d * P3[1]]); } return o; }
  // shoulder -> head joint J, leaving the shoulder at lean0 and arriving along angle arr
  function neckCurve(S, J, arr, lean0 = 0.3, k0 = 0.42, k1 = 0.42) {
    const d = Math.hypot(J[0] - S[0], J[1] - S[1]), a0 = dirA(-Math.PI / 2 + lean0), a1 = dirA(arr);
    return bez(S, [S[0] + a0[0] * d * k0, S[1] + a0[1] * d * k0], [J[0] - a1[0] * d * k1, J[1] - a1[1] * d * k1], J);
  }
  // resample a list of parts [{pts, hidden}] by arc length into {x, y, u}; returns pts and hidden u ranges
  function resample(parts, wave) {
    const all = []; const marks = [];
    parts.forEach((p) => { const s = all.length; p.pts.forEach((q, i) => { if (all.length && i === 0) return; all.push(q); }); marks.push({ from: Math.max(0, s - 1), to: all.length - 1, hidden: p.hidden }); });
    const cum = [0]; for (let i = 1; i < all.length; i++) cum.push(cum[i - 1] + Math.hypot(all[i][0] - all[i - 1][0], all[i][1] - all[i - 1][1]));
    const L = cum[cum.length - 1] || 1, N = Math.max(60, Math.round(L / 9)), pts = [];
    let j = 0;
    for (let i = 0; i <= N; i++) {
      const d = (i / N) * L; while (j < all.length - 2 && cum[j + 1] < d) j++;
      const k = (d - cum[j]) / ((cum[j + 1] - cum[j]) || 1);
      pts.push({ x: lerp(all[j][0], all[j + 1][0], k), y: lerp(all[j][1], all[j + 1][1], k), u: i / N });
    }
    const hidden = marks.filter((m) => m.hidden).map((m) => [cum[m.from] / L, cum[m.to] / L]);
    // a sideways wave on the visible part from the shoulder (twang, hose swing)
    if (wave && wave.amp) {
      const end = hidden.length ? hidden[0][0] : 1;
      for (let i = 1; i < pts.length - 1; i++) {
        const p = pts[i]; if (p.u > end) break;
        const a = pts[i - 1], b = pts[i + 1], tx = b.x - a.x, ty = b.y - a.y, l = Math.hypot(tx, ty) || 1, s = p.u / end;
        const w = wave.amp * Math.sin(Math.PI * s) * Math.sin(s * Math.PI * (wave.n ?? 1) * 2 - (wave.ph ?? 0));
        p.x += (-ty / l) * w; p.y += (tx / l) * w;
      }
    }
    return { pts, hidden, L };
  }

  // ---------------- Giffy at time t: a spec, turned into Ch.twigs options by build() ----------------
  // spec.neck: null (his normal neck, from the twigs options) | {J, arr, lean0, k0, k1, clip:[holes], wave, tilt}
  //            | {tun: p (0..1 how far the head has gone), out: J (head out of D) or null, wave, tilt}
  const REST = { x: GX, y: GY, s: 1, eyes: 'normal', lid: 1, mouth: 'smile', bumps: [], lean: 0.2, bend: 0.12, headRot: 0 };
  // the tip of his tail tuft (world), as torso() draws it
  const tailTip = (o) => { const tu = o.tailUp ?? 0, cy = (o.crouch ?? 0) * 30; return [o.x - lerp(168, 205, tu) * (o.s ?? 1), o.y + (lerp(-170, -360, tu) + cy) * (o.s ?? 1) - 4]; };
  const shoulderOf = (o) => [o.x + SH[0] * (o.s ?? 1), o.y - SH[1] * -(o.s ?? 1)];
  const REST_J = [GX + SH[0] + 115, GY + SH[1] - 375];
  const UP_ARR = -Math.PI / 2 + 0.22, DOWN_ARR = Math.PI / 2 - 0.25;
  const GRAZE_J = [H.E.x - 30, rimY(H.E) + 6];
  const POLE_J = (o) => { const S = shoulderOf(o); return [S[0] + 40, S[1] - 470]; };
  // head travel between two targets (eased), with the arrival angle blended
  const go = (a, b, k) => ({ J: L2(a.J, b.J, k), arr: lerp(a.arr, b.arr, k), lean0: lerp(a.lean0 ?? 0.3, b.lean0 ?? 0.3, k), tilt: lerp(a.tilt ?? 0, b.tilt ?? 0, k) });
  const OVER = (h, dx) => ({ J: overJ(h, dx), arr: DOWN_ARR, lean0: 0.5, tilt: 0 });
  const GRAZE = { J: GRAZE_J, arr: DOWN_ARR, lean0: 0.5, tilt: 0.06 };
  const UPN = { J: REST_J, arr: UP_ARR, lean0: 0.3, tilt: 0 };
  const scare = (o, t, tEar, tEye, opts = {}) => {   // every scare: ears up, eyes pop, then the body
    if (t >= tEar) { o.earsUp = 1; o.brows = 'up'; }
    if (t >= tEye) { o.eyes = 'pop'; o.mouth = 'o'; o.look = 0; o.lookY = 0; o.lid = 1; }
  };

  function giffy(t) {
    const o = Object.assign({}, REST, { bumps: [] });
    let nk = null;
    // ===== HOOK (bars 1-2): boo under the chin =====
    if (t < B(3)) {
      nk = Object.assign({}, GRAZE, { J: [GRAZE_J[0], GRAZE_J[1] + 4 * Math.abs(Math.sin(t * 9))], clip: [] });
      Object.assign(o, { eyes: 'closed', mouth: 'munch', brows: 'neutral' });
      if (t >= Y.pop1) o.mouth = 'puff';
      scare(o, t, Y.ear1, Y.eyes1);
      if (t >= Y.jump1) {
        // the body: all four hooves leave the ground, legs pedal, neck ramrod straight; hangs 8 frames
        const k = seg(t, Y.jump1, Y.jump1 + 3 * F), up = 190;
        const fall = seg(t, Y.jump1 + 11 * F, Y.land1);
        const air = up * eo(k) * (1 - fall * fall);
        Object.assign(o, { y: GY - air, air, pedal: t < Y.land1 ? (t - Y.jump1) * 22 : null, eyes: 'pop', mouth: 'o', earsUp: 1, tailUp: 1 });
        nk = Object.assign(go(GRAZE, { J: POLE_J(o), arr: -Math.PI / 2, lean0: 0.04, tilt: 0 }, eo(k)), { clip: [] });
        if (t >= Y.land1) {
          o.y = GY; o.air = 0; o.pedal = null; o.sy = 1 - 0.2 * pulse(t, Y.land1, 0.22); o.sx = 1 + 0.1 * pulse(t, Y.land1, 0.22); o.crouch = pulse(t, Y.land1, 0.3);
          o.tailUp = 1 - seg(t, Y.land1, Y.land1 + 0.3); o.eyes = 'wide'; o.earsUp = lerp(1, 0.3, seg(t, Y.land1, Y.land1 + 0.4));
          nk = Object.assign(go({ J: POLE_J(o), arr: -Math.PI / 2, lean0: 0.04 }, UPN, ss(seg(t, Y.land1, Y.land1 + 0.25))), { wave: { amp: 18 * wob(t, Y.land1, 18, 5), n: 1 } });
          o.look = 0.6; o.lookY = 0.5;
        }
        if (t >= Y.peer1) {
          // he peers into E, then looks to camera, brows tilted up
          nk = Object.assign(go(UPN, OVER(H.E, -20), ss(seg(t, Y.peer1, Y.peer1 + 0.3))), { clip: [] });
          Object.assign(o, { eyes: 'wide', mouth: 'o', brows: 'up', look: 0, lookY: 1, earsUp: 0.3 });
          if (t >= Y.cam1) { o.lookY = 0; o.mouth = 'wobble'; o.eyes = 'normal'; o.earsUp = -0.3; }
        }
      }
      o.neck = nk; return o;
    }
    // ===== WHACK-A-MOLE AND THE TAIL TICKLE (bars 3-6:2) =====
    if (t < Y.stare) {
      Object.assign(o, { eyes: 'wide', mouth: 'o', brows: 'up', lookY: 1 });
      const stops = [[Y.popA1, H.A], [Y.popC1, H.C], [Y.popB1, H.B], [Y.fast[0], H.A], [Y.fast[1], H.C], [Y.fast[2], H.A], [Y.fast[3], H.C]];
      let cur = OVER(H.E, -20);
      for (const [t0, h] of stops) {
        if (t < t0) break;
        const fast = t0 >= Y.fast[0], dur = fast ? 0.5 * BT : BT;
        cur = go(cur, OVER(h, 0), (fast ? eo : ss)(seg(t, t0, t0 + dur)));
        if (fast) cur.wave = { amp: 46 * Math.sin(Math.PI * seg(t, t0, t0 + dur)) * (h === H.A ? 1 : -1), n: 1.5, ph: 0 };
      }
      nk = Object.assign(cur, { clip: [] });
      if (t >= Y.popA1 && t < Y.popA1 + 0.3) o.look = -0.5;
      // the idea: he plugs B with his snout, cheeks puffed, one proud eye to camera
      if (t >= Y.plug - 0.25) {
        const k = eo(seg(t, Y.plug - 0.25, Y.plug));
        nk = Object.assign(go(OVER(H.C, 0), { J: [H.B.x - 4, H.B.y + 40], arr: Math.PI / 2 - 0.1, lean0: 0.5, tilt: 0 }, k), { clip: [H.B] });
        if (t >= Y.plug) Object.assign(o, { eyes: 'normal', lookY: 0, look: 0, cheeks: 0.9, mouth: 'puff', brows: 'neutral', earsUp: 0.2, hsy: 1 - 0.1 * pulse(t, Y.plug, 0.2) });
        if (t >= Y.plug + 0.6) { o.eyes = 'closed'; o.eyes2 = 'normal'; o.look2 = 0; o.flush = 0.4; }   // smug: one eye open to camera
        if (t >= Y.tickle) { o.tailJig = 0.6; o.eyes = 'closed'; o.eyes2 = 'closed'; o.cheeks = 1.1 + 0.1 * Math.sin(t * 40); }
        scare(o, t, Y.ear2, Y.eyes2);
        if (t >= Y.eyes2) { o.cheeks = 0; o.tailUp = 1; o.eyes2 = null; }
      }
      if (t >= Y.jump2) {
        // he shoots up: tail stiff, snout uncorks from B, neck straight as a pole
        const k = seg(t, Y.jump2, Y.jump2 + 3 * F), up = 170, fall = seg(t, Y.jump2 + 7 * F, Y.land2), air = up * eo(k) * (1 - fall * fall);
        Object.assign(o, { y: GY - air, air, pedal: t < Y.land2 ? (t - Y.jump2) * 22 : null, eyes: 'pop', mouth: 'o', earsUp: 1, tailUp: 1, cheeks: 0, eyes2: null });
        nk = Object.assign(go({ J: [H.B.x - 4, H.B.y + 40], arr: Math.PI / 2, lean0: 0.5 }, { J: POLE_J(o), arr: -Math.PI / 2, lean0: 0.04 }, eo(k)), { clip: [H.B] });
        if (t >= Y.land2) {
          o.y = GY; o.air = 0; o.pedal = null; o.sy = 1 - 0.18 * pulse(t, Y.land2, 0.2); o.crouch = pulse(t, Y.land2, 0.25); o.tailUp = 1 - seg(t, Y.land2, Y.land2 + 0.3);
          // whips round to D: only a dust ring
          const w = eo(seg(t, Y.whip2, Y.whip2 + 3 * F));
          nk = Object.assign(go({ J: POLE_J(o), arr: -Math.PI / 2, lean0: 0.04 }, { J: [GX - 40, GY - 640], arr: -Math.PI / 2 - 0.4, lean0: -0.2 }, w), { clip: [] });
          Object.assign(o, { eyes: 'wide', mouth: 'o', look: -1, lookY: 0.4, earsUp: 0.6 });
        }
      }
      o.neck = nk; return o;
    }
    // ===== THE NECK GOES DOWN THE HOLE (6:3-10:2) =====
    if (t < Y.pop3) {
      Object.assign(o, { eyes: 'normal', mouth: 'o', brows: 'up' });
      const BEND = { J: [GX - 40, GY - 640], arr: -Math.PI / 2 - 0.4, lean0: -0.2 };
      nk = Object.assign(go(BEND, OVER(H.B, -4), ss(seg(t, Y.stare - 0.15, Y.stare + 0.25))), { clip: [H.B] });
      o.lookY = 1; o.look = 0;
      if (t >= Y.lookNeck) { o.look = -0.7; o.lookY = 0.5; }                                    // looks at his own neck ...
      if (t >= Y.idea2) { o.eyes = 'wide'; o.look = 0; o.lookY = 0.2; o.mouth = 'smile'; o.flush = 0.5; o.earsUp = 0.8 * pulse(t, Y.idea2, 0.4); }   // ... bright idea
      if (t >= Y.squeeze) {
        // stage 1: head too wide; it squeezes (hsx 0.8) down to the ears, the ears flick up one at a time, then pops in
        const k = eo(seg(t, Y.squeeze, Y.squeeze + 0.3));
        const J0 = overJ(H.B, -4), J1 = [H.B.x - 4, H.B.y + 168], J2 = [H.B.x - 4, H.B.y + 460];
        let J = L2(J0, J1, k);
        if (t >= Y.popIn) J = L2(J1, J2, eo(seg(t, Y.popIn, Y.popIn + 2 * F)));
        nk = { J, arr: Math.PI / 2, lean0: 0.45, tilt: 0, clip: [H.B] };
        Object.assign(o, { hsx: lerp(1, 0.8, k), hsy: lerp(1, 1.06, k), eyes: 'closed', mouth: 'puff', cheeks: 0, earsUp: -0.2, flush: 0 });
        if (t >= Y.flick[0]) o.earsUpL = 1;
        if (t >= Y.flick[1]) o.earsUpR = 1;
        if (t >= Y.popIn + 2 * F) o.noHead = true;
      }
      if (t >= Y.feed[0]) {
        // stage 2: the neck feeds in on four ratchet clicks (thinner), a head-sized bump leaves B under the ground
        let p = 0.32 * ratchet(t, Y.feed[0], Y.feed[3] + BT, 4);
        if (t >= Y.hopF) p = lerp(0.32, P_FORE + 0.06, eo(seg(t, Y.hopF, Y.hopF + 0.3)));       // stage 3: under his own hooves ...
        if (t >= Y.hopH) p = lerp(P_FORE + 0.06, P_HIND + 0.08, eo(seg(t, Y.hopH, Y.hopH + 0.3)));
        if (t >= Y.hopH + 0.3) p = lerp(P_HIND + 0.08, 1, ss(seg(t, Y.hopH + 0.3, Y.popOut)));
        o.footLift = [0, 0, 0, 0];
        const fh = 46 * bump01(t, Y.hopF, 0.32), hh = 46 * bump01(t, Y.hopH, 0.32);
        o.footLift = [hh, hh * 0.9, fh, fh * 0.9];
        o.neckThin = lerp(1, 0.6, seg(t, Y.feed[0], Y.feed[3] + BT));
        o.noHead = true; o.hsx = 1; o.hsy = 1; o.earsUpL = null; o.earsUpR = null;
        nk = { tun: p, out: null, tilt: 0 };
        if (t >= Y.popOut) {
          // stage 4: his head pops out of D, dirt on his knobs, facing right ... at his own bottom
          // v2: the neck comes up leaning a little left, so a clear gap opens between his face and his own rump,
          // and his raised tail hangs right in that gap, at eye height (v1 hid rump and tail behind his ear)
          const k = seg(t, Y.popOut, Y.popOut + 3 * F);
          const Jd = [H.D.x + 8, H.D.y + 60], Ju = [H.D.x - 52, H.D.y - 72];
          let J = k < 1 ? L2(Jd, Ju, back(k)) : Ju;
          // the double take is aimed at it: at L3 the head lurches toward the rump, then settles
          const lurch = t >= Y.L3 ? Math.exp(-(t - Y.L3) * 5) * (t < Y.L3 + 2 * F ? (t - Y.L3) / (2 * F) : 1) : 0;
          J = [J[0] + 26 * lurch, J[1] - 10 * lurch];
          // before Zip's pop the head straightens back over D (the pose the rest of the film uses)
          J = L2(J, [H.D.x + 8, H.D.y - 78], ss(seg(t, Y.camLook3 + 0.2, Y.pop3 - 0.05)));
          nk = { tun: 1, out: J, tilt: -0.1 * ss(seg(t, Y.popOut, Y.popOut + 0.2)) * (1 - ss(seg(t, Y.camLook3 + 0.2, Y.pop3 - 0.05))) + 0.08 * lurch };
          Object.assign(o, { noHead: false, dirt: true, eyes: 'normal', mouth: 'smile', look: 0.9, lookY: 0, brows: 'neutral', earsUp: 0.3, hsy: k < 1 ? lerp(1.15, 1, k) : 1 });
          // his tail (a touch bolder) hangs in the gap and twitches before he notices it, so the eye finds it first
          const tk = ss(seg(t, Y.popOut - 0.3, Y.popOut)) * (1 - ss(seg(t, Y.camLook3 + 0.2, Y.pop3 - 0.05)));
          o.tailS = 1 + 0.5 * tk; o.tailUp = 0.06 * tk;
          o.tailJig = Math.max(bump01(t, Y.popOut + 0.12, 0.3), 0.8 * bump01(t, Y.blinkD + 0.1, 0.25));
          if (blink(t, Y.blinkD)) o.eyes = 'closed';
          // double take: a happy glance away to camera ... then snaps back to it
          if (t >= Y.seeBum) { o.look = 0; o.lookY = 0; o.eyes = 'normal'; o.mouth = 'smile'; }
          if (t >= Y.seeBum + 0.25) { o.look = 1; o.lookY = 0.15; o.eyes = 'wide'; o.mouth = 'o'; o.brows = 'up'; }
          scare(o, t, Y.L3 - 3 * F, Y.L3);
          if (t >= Y.L3) { o.look = 1; o.lookY = 0.15; }
          if (t >= Y.wig1) { o.eyes = 'wide'; o.mouth = 'o'; o.look = 1; o.lookY = 0.15; o.earsUp = 0.6; o.tailJig = Math.max(bump01(t, Y.wig1, 0.35), bump01(t, Y.wig2, 0.25), bump01(t, Y.wig2 + 0.25, 0.25)); }
          if (t >= Y.camLook3) { const k2 = ss(seg(t, Y.camLook3, Y.camLook3 + 0.4)); o.look = lerp(1, 0, k2); o.lookY = 0; o.mouth = 'wobble'; o.brows = 'up'; o.eyes = 'normal'; o.earsUp = lerp(0.6, -0.2, k2); }
        }
      }
      o.neck = nk; return o;
    }
    // ===== ZIP TAKES THE TUNNEL (10:3-14:2) and STUCK, POP (14:3-16:1) =====
    const JD = [H.D.x + 8, H.D.y - 78];
    if (t < Y.POP) {
      Object.assign(o, { dirt: true, neckThin: 0.6, eyes: 'normal', mouth: 'wobble', brows: 'up', look: 0, lookY: 0 });
      nk = { tun: 1, out: JD, tilt: 0 };
      // she taps the neck: a twang runs along it
      if (t >= Y.tap3) nk.wave = { amp: 26 * wob(t, Y.tap3, 30, 3.5), n: 1.5 };
      if (t >= Y.pop3) { o.look = 0.8; o.lookY = 0.3; o.eyes = 'wide'; o.mouth = 'o'; }
      if (t >= Y.tap3) { o.look = 1; o.lookY = 0.1; }
      if (t >= Y.dive) { o.eyes = 'wide'; o.mouth = 'o'; o.brows = 'up'; }
      if (t >= Y.race[0] && t < Y.stretch + 0.2) {
        // her small bump races along the buried neck; ticklish hops as it passes under him; his head watches it come
        const p = zipTunP(t), bp = polyAt(TUN, p);
        o.look = cl((bp[0] - JD[0]) / 260, -1, 1); o.lookY = 0.6; o.brows = 'up';
        const fh = 40 * bump01(t, Y.hopF2, 0.25), hh = 40 * bump01(t, Y.hopH2, 0.25);
        o.footLift = [hh, hh * 0.9, fh, fh * 0.9];
        if (fh > 1 || hh > 1) { o.eyes = 'happy'; o.mouth = 'puff'; o.cheeks = 0.6; }
      }
      if (t >= Y.stretch) { o.look = 0; o.lookY = 1; o.eyes = 'wide'; o.mouth = 'o'; }
      if (t >= Y.squirt) {
        // she lands sitting on his nose: contact held 4 frames, snout squashes
        Object.assign(o, { eyes: 'wide', mouth: 'puff', lookY: -0.4, look: 0, cross: 0.6, hsy: 1 - 0.14 * (t < Y.squirt + 4 * F + 3 * F ? 1 : 0) * (t >= Y.squirt + 3 * F ? 1 : 0), earsUp: 0.2 });
        if (blink(t, Y.blinkG)) o.eyes = 'closed';
      }
      if (t >= Y.whisper) { o.eyes = 'wide'; }
      scare(o, t, Y.ear4, Y.eyes4);
      if (t >= Y.eyes4) { o.cross = 0.3; o.lookY = -0.4; }
      if (t >= Y.jerk) {
        // jerks back: stuck. The head yanks up and twangs back to the hole
        const w = wob(t, Y.jerk, 26, 4);
        nk = { tun: 1, out: [JD[0] - 6 * w, JD[1] - 34 * Math.abs(w)], tilt: 0.06 * w, wave: { amp: 16 * w, n: 1 } };
        o.hsy = 1 + 0.08 * Math.abs(w);
      }
      if (t >= Y.boop) { o.eyes = 'closed'; o.mouth = 'puff'; o.cheeks = 0.3 * pulse(t, Y.boop, 0.3); o.cross = 0; o.hsy = 1 - 0.1 * pulse(t, Y.boop, 0.2); }
      if (t >= Y.hopOff) { o.eyes = 'wide'; o.look = -0.6; o.lookY = 0.6; o.mouth = 'o'; o.cheeks = 0; }
      if (t >= Y.tug) {
        // he tugs: stuck (body leans back, neck stretches; hole rims tent up)
        const tug = (a, d, amt) => amt * bump01(t, a, d);
        const lean = tug(Y.tug, 0.35, 16) + (t >= Y.pull1 ? 30 * ss(seg(t, Y.pull1, Y.pull1 + 0.2)) : 0) + (t >= Y.pull2 ? 22 * ss(seg(t, Y.pull2, Y.pull2 + 0.2)) : 0) + (t >= Y.pull3 ? 18 * ss(seg(t, Y.pull3, Y.pull3 + 0.2)) : 0);
        o.x = GX - lean; o.crouch = cl(lean / 70); o.shake = t >= Y.pull3 ? 3 : t >= Y.pull1 ? 1.5 : 0;
        o.eyes = 'closed'; o.mouth = 'puff'; o.cheeks = 0.7; o.brows = 'up'; o.earsUp = -0.3;
        nk = { tun: 1, out: JD, tilt: 0 };
        if (t >= Y.popE) { o.eyes = 'normal'; o.lookY = 0.2; o.look = 0.3; }
        if (t >= Y.pull1) {
          // pull 1: his head is sucked down into D (so all of the neck past B is underground now)
          const k = eo(seg(t, Y.pull1, Y.pull1 + 4 * F));
          nk = { tun: 1, out: k < 1 ? L2(JD, [JD[0], H.D.y + 420], k) : null, tilt: 0 };
          if (k >= 1) { o.noHead = true; }
        }
        o.neckThin = 0.6 - 0.08 * seg(t, Y.pull1, Y.pull3);
      }
      o.neck = nk; return o;
    }
    // ===== POP, COUSIN BEADS (16:1-18:2) =====
    if (t < Y.idea6) {
      Object.assign(o, { dirt: t < Y.shakeDirt + 0.3, eyes: 'pop', mouth: 'o', brows: 'up', earsUp: 1 });
      // POP: the neck whips out of B in 6 frames; he flies back and lands on his bottom (contact held 4 frames)
      const k = seg(t, Y.POP, Y.POP + 6 * F);
      const land = Y.POP + 6 * F;
      const xB = GX - 86, sitK = eo(seg(t, Y.POP, land));
      o.x = lerp(GX - 86, xB - 40, sitK); o.sit = sitK; o.y = GY - 60 * Math.sin(Math.PI * sitK) * (t < land ? 1 : 0);
      if (t < land) {
        // the head (with three cousins on the neck) comes back through the tunnel and out of B, straightening up
        const S = shoulderOf(o);
        const J = k < 0.5 ? [H.B.x, H.B.y + 300 * (1 - k * 2)] : L2([H.B.x, H.B.y - 60], [S[0] + 30, S[1] - 520], eo((k - 0.5) * 2));
        nk = { J, arr: k < 0.5 ? Math.PI / 2 : lerp(-Math.PI / 2 + 0.6, -Math.PI / 2, (k - 0.5) * 2), lean0: lerp(0.5, 0.05, k), tilt: 0, clip: [H.B] };
        o.noHead = k < 0.5; o.neckThin = lerp(0.52, 0.75, k);
        o.blurNeck = true;
        o.neck = nk; return o;
      }
      // sitting: contact squash, his neck wobbles upright
      Object.assign(o, { x: xB - 40, sit: 1, y: GY, lean: 0.02 + 0.12 * wob(t, land, 11, 2.6), bend: 0.04, neckLen: 470, neckThin: 0.75 });
      o.sy = 1 - 0.2 * (t < land + 4 * F ? 1 : pulse(t, land + 4 * F, 0.2)); o.sx = 1 + 0.12 * (t < land + 4 * F ? 1 : pulse(t, land + 4 * F, 0.2));
      if (t >= Y.reveal) { o.eyes = 'wide'; o.mouth = 'o'; o.lookY = 1; o.look = -0.2; o.earsUp = 0.4; o.headRot = -0.5; }   // looks down at them
      if (t >= Y.wave) { o.lookY = 0.2; o.look = 0.4; }
      if (t >= Y.slide1) { o.lookY = 0.8; o.look = -0.5; }
      if (t >= Y.L5b - 0.25) {
        // the tiniest will not let go: he tips his neck over; one shake; she drops onto Zip's head
        const tip = ss(seg(t, Y.L5b - 0.25, Y.L5b));
        o.lean = lerp(0.02, 1.25, tip); o.bend = lerp(0.04, 0.25, tip); o.headRot = lerp(-0.5, -1.4, tip); o.look = 0.3; o.lookY = 0.9; o.eyes = 'wide'; o.mouth = 'o';
        if (t >= Y.shake5) { o.neckWave = { front: 1.2, phase: t * 40, amp: 22 * bump01(t, Y.shake5, 0.25) }; o.headJig = bump01(t, Y.shake5, 0.25); }
        if (t >= Y.drop5 + 0.2) { o.lean = lerp(1.25, 0.2, ss(seg(t, Y.drop5 + 0.2, Y.giggle4 + 0.2))); o.headRot = lerp(-1.4, 0, ss(seg(t, Y.drop5 + 0.2, Y.giggle4 + 0.2))); o.bend = 0.12; }
      }
      if (t >= Y.giggle4) { o.eyes = 'happy'; o.mouth = 'smile'; o.flush = 0.4; o.lookY = 0; o.look = 0; o.earsUp = 0; o.sit = 1 - ss(seg(t, Y.giggle4, Y.dive3)); o.x = lerp(xB - 40, GX, ss(seg(t, Y.giggle4, Y.dive3))); }
      if (t >= Y.shakeDirt) { o.headJig = bump01(t, Y.shakeDirt, 0.4) * 1.6; o.eyes = 'closed'; o.earJig = bump01(t, Y.shakeDirt, 0.4); }
      if (t >= Y.shakeDirt + 0.4) { o.eyes = 'normal'; o.mouth = 'smile'; }
      o.neck = null; return o;
    }
    // ===== PAYOFF: GIFFY'S TURN (18:3-22:2) =====
    if (t < Y.hopDown) {
      Object.assign(o, { eyes: 'normal', mouth: 'smile', brows: 'up' });
      if (t < Y.tiptoe[0]) { o.eyes = 'wide'; o.flush = 0.5; o.earsUp = 0.8 * pulse(t, Y.idea6, 0.4); o.look = 0.4; o.lookY = 0.5; }   // idea: his turn!
      if (t >= Y.tiptoe[0]) {
        // tiptoes to the little round tree
        const k = ss(seg(t, Y.tiptoe[0], Y.tiptoe[1]));
        o.x = lerp(GX, XT, k); o.lean = lerp(0.2, -0.12, k); o.tiptoe = Math.min(1, seg(t, Y.tiptoe[0], Y.tiptoe[0] + 0.2)) * (1 - seg(t, Y.hidden, Y.hidden + 0.2));
        o.y = lerp(GY, YT, k) - 10 * Math.abs(Math.sin(Math.PI * 4 * seg(t, Y.tiptoe[0], Y.tiptoe[1])));
        o.eyes = 'normal'; o.look = -0.6; o.lookY = 0.3; o.mouth = 'puff'; o.cheeks = 0.3;
      }
      if (t >= Y.hidden) { o.y = YT; o.eyes = 'closed'; o.cheeks = 0.9; o.mouth = 'puff'; o.look = 0; o.lookY = 0; o.lean = -0.12; }   // hidden! (his neck towers over the tree)
      if (t >= Y.lookout) { o.eyes2 = t >= Y.eyeOpen ? 'normal' : null; o.lookY2 = -1; o.look2 = 0; }        // one eye opens and slides up to her
      if (t >= Y.boo6 - 0.1) { o.eyes = 'closed'; o.eyes2 = null; o.cheeks = 0; o.mouth = t >= Y.boo6 ? 'o' : 'smile'; o.lookY2 = null; o.look2 = null; }
      if (t >= Y.ear6) { o.eyes = 'happy'; o.mouth = 'smile'; }
      if (t >= Y.snout6) { o.eyes = 'normal'; o.cross = 0.5; o.lookY = -0.3; o.hsy = 1 - 0.12 * (t < Y.snout6 + 4 * F ? 1 : pulse(t, Y.snout6 + 4 * F, 0.15)); }
      if (t >= Y.happy) { o.eyes = 'happy'; o.mouth = 'bigsmile'; o.flush = 0.9; o.cross = 0; o.headJig = 0.35; o.hsy = 1; }       // the payoff: both giggling, he nuzzles her
      o.neck = null; return o;
    }
    // ===== THE TWIST: THE WHOLE FIELD (22:3-25:4) =====
    Object.assign(o, { eyes: 'happy', mouth: 'smile', brows: 'up', flush: 0.5 });
    // he steps out from behind the tree while the bumps run (hidden by the LOW shot)
    { const k = ss(seg(t, Y.hopDown + 0.25, Y.lookL)); o.x = lerp(XT, GX - 20, k); o.y = lerp(YT, GY, k); o.lean = lerp(-0.12, 0.2, k); }
    if (t >= Y.bumps9[0]) { o.eyes = 'normal'; o.flush = 0; o.mouth = 'smile'; }
    if (t >= Y.lookL) { o.eyes = 'wide'; o.mouth = 'o'; o.look = -0.9; o.lookY = 0.3; }
    if (t >= Y.lookR) { o.look = 0.9; }
    if (t >= Y.hold23) { o.look = 0; o.lookY = 0; o.mouth = 'wobble'; o.eyes = 'normal'; }
    scare(o, t, Y.BOO, Y.ear7 + 0.25 * BT);
    if (t >= Y.BOO) o.earsUp = 1;
    if (t >= Y.folds) {
      // the concertina: folds stack up in 6 frames, then the stack sinks into his shoulders in 4
      const k = seg(t, Y.folds, Y.folds + 6 * F), LF = 0.08;
      Object.assign(o, { neckLen: 430, fc: LF, zf: k, neckThin: lerp(1, 1.1, k), lean: lerp(0.2, 0.04, k), eyes: 'pop', mouth: 'o' });
      o.neckSink = 78 * eo(seg(t, Y.sink, Y.sink + 4 * F));
      if (t >= Y.sink + 4 * F) { o.eyes = 'wide'; o.mouth = 'o'; o.earsUp = 0.8; }
      if (blink(t, Y.blinks7[0]) || blink(t, Y.blinks7[1])) o.eyes = 'closed';
      if (t >= Y.knock) { o.look = 0.9; o.lookY = 0; o.earsUpR = t >= Y.booQ - 0.1 ? 1.3 : null; }
      if (t >= Y.boingOut) {
        // the neck boings out with Zip riding his head; both look to camera
        const u = seg(t, Y.boingOut, Y.boingOut + 5 * F);
        o.zf = 1 - u; o.neckSink = 78 * (1 - eo(u)); o.lean = 0.12 + 0.1 * wob(t, Y.boingOut + 5 * F, 16, 4); o.neckLen = 430;
        o.eyes = 'happy'; o.mouth = 'bigsmile'; o.flush = 0.6; o.earsUpR = null; o.earsUp = 0.2; o.look = 0;
        if (t >= Y.cam7) { o.eyes = 'normal'; o.look = 0; o.lookY = 0; o.mouth = 'smile'; }
        if (t >= Y.allDown) { o.eyes = 'wide'; o.mouth = 'o'; o.earsUp = 0.7; }
      }
    }
    o.neck = null; return o;
  }
  // the tunnel fraction of Zip's racing bump
  function zipTunP(t) { return ss(seg(t, Y.race[0], Y.race[1])); }

  // turn a Giffy spec into Ch.twigs options; M = the world transform of the ctx it will be drawn on
  function build(o, M) {
    const nk = o.neck; const r = Object.assign({}, o);
    if (!nk) return r;
    const S = shoulderOf(o);
    let parts, clipHoles = nk.clip || [];
    if (nk.tun != null) {
      const Bin = [H.B.x - 14, H.B.y + 40];
      const p1 = neckCurve(S, Bin, Math.PI / 2 - 0.05, 0.42, 0.38, 0.55);
      const under = polyCut(TUN, nk.tun);
      parts = [{ pts: p1 }, { pts: [Bin].concat(under), hidden: true }];
      if (nk.out) { const D0 = [H.D.x + 12, H.D.y + 70]; parts.push({ pts: [D0, [nk.out[0] + 2, lerp(D0[1], nk.out[1], 0.5)], nk.out] }); r.noHead = !!o.noHead; }
      else r.noHead = true;
      clipHoles = [H.B, H.D];
    } else {
      parts = [{ pts: neckCurve(S, nk.J, nk.arr, nk.lean0 ?? 0.3, nk.k0 ?? 0.42, nk.k1 ?? 0.42) }];
    }
    const R = resample(parts, nk.wave);
    const hs = holeSt(o.__t ?? 0);
    r.neckW = { pts: R.pts, hidden: R.hidden, M, clip: clipHoles.length ? (ctx) => Set.holeClip(ctx, clipHoles, hs) : null, noSeam: false };
    r.neckWAng = nk.tilt ?? 0;
    r.headRot = 0;
    return r;
  }
  const probeAt = (t) => { const o = giffy(t); o.__t = t; return Ch.twigs(scratch, Object.assign(build(o, I), { shadow: false })); };

  // ---------------- Zip at time t ----------------
  // {x, y, s, pose, ..., hole (clip + depth), z (depth)}; positions on Giffy come from his anchors A
  const ZS = 1.0;
  function inHole(h, out, extra = {}) {   // standing in hole h, `out` 0..1 of her height showing
    return Object.assign({ x: h.x, y: h.y + 16 + (1 - out) * 230, s: ZS, hole: h, z: h.y + 0.2, pose: 'stand', eyes: 'normal', mouth: 'smile', tuft: true }, extra);
  }
  function zip(t, A) {
    const base = { s: ZS, tuft: true, eyes: 'normal', mouth: 'smile', brows: 'none', shadow: true };
    // HOOK: pops out of E under his chin, paws up, a small round "o"
    if (t < Y.popA1 - 0.2) {
      if (t < Y.pop1) return null;
      if (t < Y.drop1) {
        const out = 0.72 * popS(t, Y.pop1);
        const z = inHole(H.E, out, { pose: 'up', eyes: 'wide', mouth: 'o', brows: 'up', sy: t < Y.pop1 + 3 * F ? popS(t, Y.pop1) : 1 });
        if (t >= Y.giggle1) Object.assign(z, { pose: 'giggle', eyes: 'happy', mouth: 'smile', brows: 'none', giggle: 1, tailFlick: 1, blush: 0.6 });
        return z;
      }
      const k = seg(t, Y.drop1, Y.drop1 + 3 * F); if (k >= 1) return null;
      return inHole(H.E, 0.72 * (1 - k), { pose: 'stand', eyes: 'closed', mouth: 'smile' });
    }
    // WHACK-A-MOLE: pops (3 frames), waves, drops before his head arrives
    if (t < Y.plug) {
      const pops = [[Y.popA1, H.A, BT * 0.75], [Y.popC1, H.C, BT * 0.75], [Y.popB1, H.B, BT * 0.75], [Y.fast[0], H.C, BT * 0.4], [Y.fast[1], H.A, BT * 0.4], [Y.fast[2], H.C, BT * 0.4], [Y.fast[3], H.A, BT * 0.4]];
      for (const [t0, h, d] of pops) {
        if (t >= t0 && t < t0 + d + 3 * F) {
          const dk = seg(t, t0 + d, t0 + d + 3 * F);
          return inHole(h, 0.85 * popS(t, t0) * (1 - dk), { pose: t0 >= Y.fast[0] ? 'up' : 'wave', eyes: t0 >= Y.fast[0] ? 'happy' : 'normal', mouth: 'open', sy: t < t0 + 3 * F ? popS(t, t0) : 1, flip: h === H.A ? -1 : 1 });
        }
      }
      return null;
    }
    // THE TAIL TICKLE: rises from D behind him (peek, then stand), tiptoes over, both paws on his tail tuft
    if (t < Y.whip2) {
      if (t < Y.zipD) return null;
      const tail = tailTip(giffy(Y.tickle));
      if (t < Y.tiptoe1[0]) { const out = t < Y.zipD + 0.25 ? 0.35 : 1; return inHole(H.D, out * popS(t, Y.zipD), { pose: 'stand', look: 0.8, eyes: 'normal', mouth: 'smile', brows: 'none' }); }
      if (t < Y.jump2) {
        const k = ss(seg(t, Y.tiptoe1[0], Y.tickle - 2 * F));
        const tx = tail[0] - 2, ty = tail[1] + 186;
        const x = lerp(H.D.x, tx, k), y = lerp(H.D.y + 16, ty, k) - 34 * Math.sin(Math.PI * k);
        const z = Object.assign({}, base, { x, y, z: GY + 8, pose: 'run', run: t * 20, eyes: 'happy', mouth: 'smile', flip: 1 });
        if (t >= Y.tickle - 2 * F) {
          // contact: both paws on the tuft, tickling (held 4 frames, then it keeps going till he goes up)
          Object.assign(z, { x: tx, y: ty, pose: 'reach', eyes: 'happy', mouth: 'open', giggle: 0.4, tailFlick: 1 });
        }
        return z;
      }
      // he shoots up: she dives into D
      const k = seg(t, Y.jump2, Y.jump2 + 6 * F);
      if (k >= 1) return null;
      return Object.assign({}, base, { x: lerp(tail[0], H.D.x, k), y: lerp(GY + 8, H.D.y + 100, k) - 60 * Math.sin(Math.PI * k), z: H.D.y + 0.2, hole: k > 0.5 ? H.D : null, pose: 'up', eyes: 'happy', mouth: 'open', rot: -k * 1.2 });
    }
    // THE NECK GOES DOWN THE HOLE: Zip is underground (offstage) until 10:3
    if (t < Y.pop3) return null;
    // ZIP TAKES THE TUNNEL
    if (t < Y.race[0]) {
      const st = [H.B.x + 120, H.B.y - 10];
      let nb = A.neckAt(0.1); for (let u = 0; u < 0.6; u += 0.01) { const q = A.neckAt(u); if (Math.abs(q[1] - (st[1] - 110)) < Math.abs(nb[1] - (st[1] - 110))) nb = q; }
      nb = [nb[0] + 34, nb[1]];   // her paw on the near edge of the neck at her paw height
      st[0] = nb[0] + 70; st[1] = nb[1] + 110;
      if (t < Y.hop3) return inHole(H.E, 0.9 * popS(t, Y.pop3), { pose: 'stand', look: -0.8, eyes: 'wide', mouth: 'o', brows: 'up', sy: t < Y.pop3 + 3 * F ? popS(t, Y.pop3) : 1 });
      if (t < Y.salute) {
        const k = ss(seg(t, Y.hop3, Y.tap3 - 2 * F));
        const x = lerp(H.E.x, st[0], k), y = lerp(H.E.y + 16, st[1], k) - 70 * Math.sin(Math.PI * k);
        const z = Object.assign({}, base, { x, y, z: y, pose: 'stand', flip: -1, eyes: 'normal', look: 0.8, mouth: 'smile' });
        if (t >= Y.tap3 - 2 * F) { Object.assign(z, { x: nb[0] + 70, y: nb[1] + 110, pose: 'tap', flip: -1, eyes: 'wide', mouth: 'o', tapTo: nb }); }
        if (t >= Y.tap3 + 0.2) { Object.assign(z, { pose: 'stand', eyes: 'normal', look: -0.9, lookY: -0.4, tapTo: null }); }   // eyes follow the neck to his head ...
        if (t >= Y.tap3 + 0.38) { Object.assign(z, { pose: 'giggle', eyes: 'happy', mouth: 'smile', giggle: 1, blush: 0.6, look: 0, lookY: 0 }); }   // ... giggle
        return z;
      }
      // salute, then dives into B beside the neck
      if (t < Y.dive) return Object.assign({}, base, { x: st[0], y: st[1], z: st[1], pose: 'salute', eyes: 'wink', mouth: 'smile', flip: 1 });
      const k = seg(t, Y.dive, Y.race[0]);
      return Object.assign({}, base, { x: lerp(st[0], H.B.x + 52, k), y: lerp(st[1], H.B.y + 240, ei(k)) - 80 * Math.sin(Math.PI * Math.min(1, k * 1.4)), z: H.B.y + 0.2, hole: H.B, pose: 'up', rot: 0.5 * k, eyes: 'closed', mouth: 'smile' });
    }
    if (t < Y.squirt) return null;   // underground: only her bump shows
    // she squirts out of D and lands sitting on his nose; nose to nose; boo; boop; hops off; gone down A
    if (t < Y.pull1 + 0.1) {
      const sn = A.snout, nose = [sn[0], sn[1] + 22];
      if (t < Y.squirt + 3 * F) {
        const k = eo(seg(t, Y.squirt - F, Y.squirt + 3 * F));
        return Object.assign({}, base, { x: lerp(H.D.x + 70, nose[0], k), y: lerp(H.D.y + 20, nose[1], k) - 80 * Math.sin(Math.PI * k), z: H.D.y + 0.3, pose: 'sit', s: 0.82, eyes: 'wide', mouth: 'open', sy: lerp(1.3, 1, k), shadow: false });
      }
      if (t < Y.hopOff) {
        const z = Object.assign({}, base, { x: nose[0], y: nose[1], z: 9e9, pose: 'sit', s: 0.82, eyes: 'wide', mouth: 'smile', sy: t < Y.squirt + 7 * F ? 0.84 : 1, shadow: false, onFace: true });
        if (blink(t, Y.blinkZ)) z.eyes = 'closed';
        if (t >= Y.blinkG && t < Y.whisper) { z.eyes = 'normal'; }
        if (t >= Y.whisper) { z.mouth = 'o'; z.eyes = 'normal'; }
        if (t >= Y.whisper + 0.3) { z.mouth = 'smile'; z.eyes = 'happy'; }
        if (t >= Y.jerk) { const w = wob(t, Y.jerk, 26, 4); Object.assign(z, { pose: 'up', eyes: 'wide', mouth: 'open', rot: 0.3 * w, y: nose[1] - 6 }); }   // rides the wobble, arms out
        if (t >= Y.boop) { Object.assign(z, { pose: 'pat', flip: 1, eyes: 'happy', mouth: 'smile', rot: 0, sy: 1 - 0.1 * pulse(t, Y.boop, 0.2) }); }
        return z;
      }
      if (t < Y.goneA) {
        const k = seg(t, Y.hopOff, Y.goneA);
        return Object.assign({}, base, { x: lerp(nose[0], H.A.x, k), y: lerp(nose[1], H.A.y + 120, ei(k)) - 120 * Math.sin(Math.PI * Math.min(1, k * 1.3)), z: H.A.y + 0.2, hole: k > 0.6 ? H.A : null, pose: 'up', eyes: 'happy', mouth: 'open', rot: -0.6 * k });
      }
      if (t < Y.popE) return null;
      // pops up at A (behind him), paws on cheeks, watching him tug ... then helps: pulls his tail too
      if (t < Y.pull3) return inHole(H.A, 0.9 * popS(t, Y.popE), { pose: 'cheeks', eyes: 'wide', mouth: 'o', brows: 'up', look: 0.6, sy: t < Y.popE + 3 * F ? popS(t, Y.popE) : 1 });
    }
    if (t < Y.POP + 6 * F) {
      if (t < Y.pull3) return inHole(H.A, 0.9, { pose: 'cheeks', eyes: 'wide', mouth: 'o', brows: 'up', look: 0.6 });
      const tail = tailTip(giffy(Y.pull3 + 0.3)), k = eo(seg(t, Y.pull3, Y.pull3 + 0.2));
      const z = Object.assign({}, base, { x: lerp(H.A.x, tail[0] - 4, k), y: lerp(H.A.y + 16, tail[1] + 190, k) - 60 * Math.sin(Math.PI * k), z: GY + 30, pose: 'reach', flip: -1, eyes: 'closed', mouth: 'puff', shake: 2, rot: -0.12 * k });
      if (t >= Y.POP) { const k2 = seg(t, Y.POP, Y.POP + 6 * F); Object.assign(z, { x: z.x - 90 * k2, y: z.y + (GY + 40 - z.y) * k2 - 40 * Math.sin(Math.PI * k2), pose: 'up', eyes: 'pop', mouth: 'O', rot: -0.8 * k2 * (1 - k2) * 4 }); }
      return z;
    }
    // COUSIN BEADS: Zip sits by the hole, watching; cousin 3 drops on her head; the four giggle in a row; she stays
    const ZX = 700, ZY = 1652;
    if (t < Y.idea6) {
      const z = Object.assign({}, base, { x: ZX, y: ZY, z: ZY, pose: 'cheeks', eyes: 'wide', mouth: 'o', brows: 'up', look: -0.8, lookY: -0.6 });
      if (t < Y.reveal + 0.3) { const tl = tailTip(giffy(Y.pull3 + 0.3)), p0 = [tl[0] - 94, GY + 40], k = ss(seg(t, Y.POP + 0.3, Y.reveal + 0.3)); Object.assign(z, { x: lerp(p0[0], ZX, k), y: lerp(p0[1], ZY, k) - 30 * Math.abs(Math.sin(k * Math.PI * 3)), z: lerp(p0[1], ZY, k), pose: k > 0 && k < 1 ? 'run' : 'up', run: t * 20, eyes: 'wide', mouth: 'o' }); }
      if (t >= Y.reveal + 0.3) Object.assign(z, { pose: 'stand', eyes: 'happy', mouth: 'smile', brows: 'none' });
      if (t >= Y.L5b) Object.assign(z, { pose: 'stand', eyes: 'normal', look: -0.6, lookY: -1 });
      if (t >= Y.drop5 + 0.12) Object.assign(z, { eyes: 'closed', mouth: 'puff', sy: 1 - 0.15 * pulse(t, Y.drop5 + 0.12, 0.2) });
      if (t >= Y.giggle4) Object.assign(z, { pose: 'giggle', eyes: 'happy', mouth: 'smile', giggle: 1, blush: 0.6, tailFlick: 1, sy: 1 });
      return z;
    }
    // GIFFY'S TURN: she covers her eyes and counts with her tail; seeks; climbs; lookout; fooled; nose to nose
    if (t < Y.hopDown) {
      const z = Object.assign({}, base, { x: ZX, y: ZY, z: ZY, pose: 'cover', eyes: 'closed', mouth: 'smile', tailFlick: Y.count.some((c) => inR(t, c, c + 0.2)) ? 1 : 0 });
      if (t < Y.count[0]) Object.assign(z, { pose: 'stand', eyes: 'happy', look: -0.5 });
      if (t >= Y.seekL) {
        Object.assign(z, { pose: 'stand', eyes: 'normal', mouth: 'smile', tailFlick: 0, look: t < Y.seekR ? -1 : 1, brows: 'up' });
        if (t >= Y.round[0]) {
          // walks round the tree, taps one of his hooves, shrugs
          const k = ss(seg(t, Y.round[0], Y.tapHoof - 0.1));
          const hoof = [XT + 70, YT + 30];
          Object.assign(z, { x: lerp(ZX, hoof[0] + 70, k), y: lerp(ZY, hoof[1], k) - 18 * Math.abs(Math.sin(k * Math.PI * 4)), z: lerp(ZY, hoof[1], k), pose: 'run', run: t * 18, flip: -1, look: 0 });
          if (t >= Y.tapHoof - 0.1) Object.assign(z, { pose: 'tap', tapTo: [XT + 76, YT - 20], flip: -1, eyes: 'normal' });
          if (t >= Y.shrug) Object.assign(z, { tapTo: null, pose: 'up', pawsUp: 0.35, eyes: 'closed', mouth: 'puff', flip: 1, brows: 'up', headTilt: 0.15 });
        }
      }
      if (t >= Y.climb[0]) {
        // climbs his neck in three hops (hugging it), then stands on his head as a lookout
        const hops = [0.3, 0.62, 0.95];
        let i = 0; for (let j = 0; j < 3; j++) if (t >= Y.climb[j]) i = j;
        const k = eo(seg(t, Y.climb[i], Y.climb[i] + 4 * F));
        const p0 = i === 0 ? [XT + 140, YT + 30] : A.neckAt(hops[i - 1]), p1 = A.neckAt(hops[i]);
        const p = L2(p0, p1, k);
        Object.assign(z, { x: p[0] + 46, y: p[1] + 70 - 40 * Math.sin(Math.PI * k), z: 9e9, onNeck: true, tapTo: null, pawsUp: null, headTilt: 0, pose: 'hug', flip: -1, eyes: 'happy', mouth: 'smile', look: 0, s: ZS, shadow: false });
      }
      if (t >= Y.lookout) {
        const top = A.headTop;
        Object.assign(z, { x: top[0], y: top[1] + 22, z: 9e9, onNeck: false, onFace: true, pose: 'shade', flip: 1, eyes: 'normal', mouth: 'smile', look: t < Y.lookout + 0.25 ? -1 : 1, brows: 'up', s: ZS, shadow: false, sy: t < Y.lookout + 3 * F ? 0.85 : 1 });
        if (t >= Y.sitHead) Object.assign(z, { pose: 'sit', eyes: 'closed', mouth: 'puff', look: 0, brows: 'none', y: top[1] + 30, s: 0.95 });
        if (t >= Y.boo6) Object.assign(z, { eyes: 'normal', mouth: 'smile' });
        if (t >= Y.ear6) Object.assign(z, { earsUp: 1, brows: 'up' });
        if (t >= Y.eyes6) {
          // she shoots up and drops onto his snout (mirror of 12:3)
          const k = seg(t, Y.eyes6, Y.snout6), sn = A.snout;
          Object.assign(z, { eyes: 'pop', mouth: 'O', pose: 'up', x: lerp(top[0], sn[0], k), y: lerp(top[1] + 30, sn[1] + 22, k) - 260 * Math.sin(Math.PI * Math.min(1, k * 1.15)), s: lerp(0.95, 0.82, k) });
        }
        if (t >= Y.snout6) {
          const sn = A.snout;
          Object.assign(z, { x: sn[0], y: sn[1] + 22, pose: 'sit', s: 0.82, eyes: 'wide', mouth: 'open', sy: t < Y.snout6 + 4 * F ? 0.84 : 1 });
        }
        if (t >= Y.happy) Object.assign(z, { eyes: 'happy', mouth: 'smile', pose: 'giggle', giggle: 1, blush: 0.9, earsUp: 0, brows: 'none' });
      }
      return z;
    }
    // THE TWIST: hops down, winks at us, thumps her foot twice; knocks on his shoulder; rides his head
    const SPOT = [GX + 330, GY + 60];
    const z = Object.assign({}, base, { x: SPOT[0], y: SPOT[1], z: SPOT[1], pose: 'stand', eyes: 'happy', mouth: 'smile' });
    if (t < Y.hopDown + 0.25) { const k = seg(t, Y.hopDown, Y.hopDown + 0.25), sn = A.snout; Object.assign(z, { x: lerp(sn[0], SPOT[0], k), y: lerp(sn[1] + 22, SPOT[1], k) - 120 * Math.sin(Math.PI * k), pose: 'up', z: 9e9 }); return z; }
    if (t >= Y.wink && t < Y.bumps9[0]) Object.assign(z, { eyes: 'wink', mouth: 'smile' });
    if (Y.thumps.some((c) => inR(t, c, c + 0.12))) { z.sy = 0.92; z.thump = true; }
    if (t >= Y.bumps9[0]) Object.assign(z, { eyes: 'normal', look: -0.5 });
    if (t >= Y.lookL) Object.assign(z, { eyes: 'happy', mouth: 'smile', look: 0, giggle: 0.3 });
    if (t >= Y.BOO) Object.assign(z, { pose: 'up', eyes: 'happy', mouth: 'open', giggle: 0, pawsUp: 1 });
    if (t >= Y.folds + 0.4) Object.assign(z, { pose: 'giggle', eyes: 'happy', mouth: 'smile', giggle: 1 });
    if (t >= Y.knock - 0.2) {
      // she hops up beside his shoulder and knocks (contact), lifts one of his ears: "boo?"
      const sh = A.neckTop || A.head, k = eo(seg(t, Y.knock - 0.2, Y.knock));
      const P = [A.head[0] + 150, A.head[1] + 140];
      Object.assign(z, { x: lerp(SPOT[0], P[0], k), y: lerp(SPOT[1], P[1], k) - 50 * Math.sin(Math.PI * k), z: 9e9, onFace: true, pose: 'tap', flip: -1, eyes: 'normal', mouth: 'smile', giggle: 0, tapTo: [A.head[0] + 70, A.head[1] + 70], shadow: false });
      if (t >= Y.booQ) Object.assign(z, { tapTo: null, pose: 'up', pawsUp: 0.6, mouth: 'o', eyes: 'normal', headTilt: -0.15 });
    }
    if (t >= Y.boingOut) {
      const top = A.headTop;
      const k = eo(seg(t, Y.boingOut, Y.boingOut + 5 * F));
      Object.assign(z, { tapTo: null, x: top[0] + 4, y: top[1] + 22, z: 9e9, onFace: true, pose: 'up', pawsUp: 1, eyes: 'happy', mouth: 'open', headTilt: 0, sy: k < 1 ? 1.15 : 1 });
      if (t >= Y.cam7) Object.assign(z, { pose: 'stand', pawsUp: null, eyes: 'normal', mouth: 'smile', look: 0 });
      if (t >= Y.allDown) Object.assign(z, { eyes: 'wink', mouth: 'smile' });
    }
    return z;
  }

  // ---------------- cousins ----------------
  // three on the neck (beads) after the POP, and nine in the holes for the twist
  const CU = [{ u: 0.3, side: -1, s: 0.8 }, { u: 0.55, side: 1, s: 0.8 }, { u: 0.82, side: -1, s: 0.66 }];
  function beads(t) {
    if (t < Y.POP + 3 * F || t >= Y.giggle4) return [];
    return CU.map((c, i) => {
      const b = { i, u: c.u, side: c.side, s: c.s, eyes: 'wide', mouth: 'o', on: true, tint: 1 };
      if (t >= Y.reveal) { b.eyes = 'normal'; b.mouth = 'smile'; if (blink(t, Y.cblink[i])) b.eyes = 'closed'; }
      if (i === 2 && t >= Y.wave && t < Y.slide1 + 0.4) b.wave = true;
      const sl = [Y.slide1, Y.slide2][i];
      if (sl != null && t >= sl) {
        // slides down the neck like a pole, then bounces off his back
        const k = seg(t, sl, sl + 0.28);
        b.u = lerp(c.u, 0.02, ei(k)); b.eyes = 'happy'; b.mouth = 'open';
        if (k >= 1) { b.on = false; b.k = seg(t, sl + 0.28, sl + 0.7); b.eyes = 'happy'; }
      }
      if (i === 2 && t >= Y.L5b) { b.hang = true; b.eyes = 'closed'; b.mouth = 'puff'; }
      if (i === 2 && t >= Y.drop5) { b.on = false; b.fall = seg(t, Y.drop5, Y.drop5 + 0.12); }
      return b;
    });
  }
  // the nine field cousins (twist): which hole, and how far out
  const FIELD9 = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I'];
  function field9(t) {
    if (t < Y.BOO || t >= Y.allDown + 3 * F) return null;
    const out = 0.82 * popS(t, Y.BOO) * (t >= Y.allDown ? 1 - seg(t, Y.allDown, Y.allDown + 3 * F) : 1);
    return FIELD9.map((k, i) => ({ h: H[k], out, i, giggle: t >= Y.blinks7[0] ? 1 : 0 }));
  }
  // the four in a row after the beads, three dive
  function row4(t) {
    if (t < Y.giggle4 || t >= Y.dive3 + 0.3) return [];
    const xs = [540, 620, 785], k = seg(t, Y.dive3, Y.dive3 + 0.3);
    const dst = [H.B, H.B, H.C];
    return xs.map((x, i) => ({ x: lerp(x, dst[i].x + (i === 1 ? 50 : -30), k), y: lerp(1652, dst[i].y + 200, ei(k)) - 90 * Math.sin(Math.PI * k), s: CU[i].s, hole: k > 0.5 ? dst[i] : null }));
  }

  // ---------------- the ground: bumps, hole states, dust ----------------
  function bumps(t) {
    const out = [];
    // hook: a bump runs to E (the cause)
    if (t < Y.pop1) { const k = ss(seg(t, 0, Y.pop1 - 2 * F)); const q = polyAt([[1180, 1530], [1010, 1500], [H.E.x + 40, H.E.y + 40]], k); out.push({ x: q[0], y: q[1], w: 62, a: 1 - seg(t, Y.pop1 - 2 * F, Y.pop1), dir: -1 }); }
    // his head under the ground
    if (t >= Y.popIn + 2 * F && t < Y.popOut + 2 * F) { const o = giffy(t); const p = o.neck && o.neck.tun != null ? o.neck.tun : 0; const q = polyAt(TUN, p); out.push({ x: q[0], y: q[1], w: 150, a: cl(seg(t, Y.popIn, Y.feed[0]) * 2) * (t >= Y.popOut ? 1 - seg(t, Y.popOut, Y.popOut + 2 * F) : 1), dir: -1 }); }
    // Zip racing along the buried neck
    if (t >= Y.race[0] && t < Y.squirt) { const q = polyAt(TUN, zipTunP(t)); out.push({ x: q[0], y: q[1] + 8, w: 66, a: t < Y.stretch ? 1 : 1 - seg(t, Y.stretch, Y.stretch + 0.2), dir: -1 }); }
    // three tiny bumps lift along the buried neck, one by one (the cousins)
    if (t >= Y.eeps[0] && t < Y.POP) Y.eeps.forEach((t0, i) => { const q = polyAt(TUN, [0.28, 0.5, 0.74][i]); out.push({ x: q[0], y: q[1] + 6, w: 46 * eo(seg(t, t0, t0 + 3 * F)) * (1 + 0.08 * Math.sin(t * 40 + i)), a: 1, dir: 0 }); });
    // twist: nine small bumps run to nine holes
    if (t >= Y.bumps9[0] && t < Y.BOO) FIELD9.forEach((k, i) => {
      const h = H[k], f = ss(seg(t, Y.bumps9[0] + i * 0.03, Y.bumps9[1] + 0.2)), a = i * 2.1 + 0.5;
      const from = [h.x + Math.cos(a) * 330, h.y + Math.sin(a) * 130 + 60];
      out.push({ x: lerp(from[0], h.x, f), y: lerp(from[1], h.y + 40, f), w: 46, a: 1 - seg(t, Y.bumps9[1] + 0.2, Y.bumps9[1] + 0.35), dir: Math.sign(h.x - from[0]) });
    });
    return out;
  }
  // per-hole state: stretch (rim stretches), tent (rims lift)
  function holeSt(t) {
    const st = {};
    for (const k of Object.keys(H)) st[k] = { stretch: 0, tent: 0 };
    if (t >= Y.dive && t < Y.race[0] + 0.3) st.B.stretch = 0.12 * bump01(t, Y.dive + 0.15, 0.35);   // her dive bulges the rim
    if (t >= Y.stretch - 0.1 && t < Y.squirt + 0.25) st.D.stretch = 0.22 * ss(seg(t, Y.stretch - 0.1, Y.stretch + 0.3)) * (t >= Y.squirt ? 1 - seg(t, Y.squirt, Y.squirt + 0.25) : 1) + 0.03 * Math.sin(t * 50) * (t >= Y.stretch && t < Y.squirt ? 1 : 0);
    if (t >= Y.pull1 && t < Y.POP + 0.3) { const k = (t >= Y.POP ? 1 - seg(t, Y.POP, Y.POP + 0.3) : 1) * (0.5 * ss(seg(t, Y.pull1, Y.pull1 + 0.2)) + 0.25 * ss(seg(t, Y.pull2, Y.pull2 + 0.2)) + 0.25 * ss(seg(t, Y.pull3, Y.pull3 + 0.2))); st.B.tent = k; st.D.tent = k * 0.8; }
    if (t >= Y.jump2 && t < Y.jump2 + 0.3) st.B.stretch = 0.15 * pulse(t, Y.jump2, 0.3);
    if (t >= Y.POP && t < Y.POP + 0.4) st.B.stretch = 0.25 * pulse(t, Y.POP + 2 * F, 0.35);
    return st;
  }
  function dustRings(t) {
    const r = [];
    const add = (h, t0, d = 0.45, big = 1) => { if (t >= t0 && t < t0 + d) r.push([h, seg(t, t0, t0 + d), big]); };
    add(H.E, Y.pop1); add(H.E, Y.drop1);
    [[Y.popA1, H.A, BT * 0.75], [Y.popC1, H.C, BT * 0.75], [Y.popB1, H.B, BT * 0.75], [Y.fast[0], H.C, BT * 0.4], [Y.fast[1], H.A, BT * 0.4], [Y.fast[2], H.C, BT * 0.4], [Y.fast[3], H.A, BT * 0.4]].forEach(([t0, h, d]) => { add(h, t0, 0.3, 0.8); add(h, t0 + d, 0.55); });
    add(H.D, Y.zipD, 0.3, 0.8); add(H.D, Y.jump2 + 5 * F, 0.6); add(H.B, Y.jump2, 0.4, 1.1);
    add(H.B, Y.popIn, 0.4, 1.1); add(H.D, Y.popOut, 0.45, 1.1);
    add(H.E, Y.pop3, 0.3, 0.8); add(H.B, Y.dive + 0.1, 0.4); add(H.D, Y.squirt, 0.4, 1.1); add(H.A, Y.goneA - 0.05, 0.45); add(H.A, Y.popE, 0.3, 0.8);
    add(H.D, Y.pull1, 0.4); add(H.B, Y.POP, 0.5, 1.3);
    add(H.B, Y.dive3 + 0.15, 0.4); add(H.C, Y.dive3 + 0.15, 0.4);
    FIELD9.forEach((k) => { add(H[k], Y.BOO, 0.35, 0.8); add(H[k], Y.allDown, 0.4, 0.8); });
    return r;
  }

  // ---------------- draw the world at time t ----------------
  function drawZip(ctx, z) {
    if (!z) return null;
    const o = Object.assign({}, z);
    if (o.shake) { o.x += Math.sin(G.t * 90) * o.shake; }
    // custom paw targets (tickle the tuft, tap the neck): solved by moving the pose's paws
    if (o.pose === 'tickle') { o.pose = 'up'; o.pawsUp = 1; }
    // a tap: move her so her own tapping paw lands exactly on the target (the contact frame always touches)
    if (o.tapTo && o.pose === 'tap') { const sc = o.s ?? 1; o.x = o.tapTo[0] + (o.flip ?? 1) * -70 * sc; o.y = o.tapTo[1] + 110 * sc; }
    let res;
    if (o.hole) { ctx.save(); Set.holeClip(ctx, [o.hole], holeSt(G.t)); res = Ch.zip(ctx, o); ctx.restore(); }
    else res = Ch.zip(ctx, o);
    for (const tgt of [z.pawsAt]) if (tgt) {
      const sd = z.tapTo ? [1] : [-1, 1];
      for (const s of sd) { const px = tgt[0] + (z.tapTo ? 0 : s * 13), py = tgt[1] + (z.tapTo ? 0 : -4 + 3 * Math.sin(G.t * 40 + s)); const from = res.paws[s < 0 ? 0 : 1];
        G.limb(ctx, [from, [lerp(from[0], px, 0.5), lerp(from[1], py, 0.5)], [px, py]], { color: Ch.ZPAL.fur, lw: 14 * (z.s ?? 1), ink: '#22150F', outline: 4, seed: 2900 + s });
        G.ellipse(ctx, px, py, 10 * (z.s ?? 1), 9 * (z.s ?? 1), { fill: Ch.ZPAL.fur, lw: 4, seed: 2910 + s, stroke: '#22150F' }); }
    }
    return res;
  }
  function drawBead(ctx, b, atU, widthU, phase) {
    // phase 0: the cousin behind the neck; phase 1: her two paws wrapped over the front of it
    const p = atU(b.u), w = widthU(b.u), x = p[0] + b.side * (w + 26 * b.s), y = p[1] + 92 * b.s;
    if (phase === 0) Ch.zip(ctx, { x, y, s: b.s, tint: b.tint, pose: b.wave ? 'wave' : 'hug', flip: -b.side, eyes: b.eyes, mouth: b.mouth, look: -b.side * 0.5, seed: 2300 + b.i * 40, rot: b.hang ? Math.PI * 0.9 : 0 });
    else for (const k of [-1, 1]) { if (b.wave && k === 1) continue; G.ellipse(ctx, p[0] + b.side * (w * 0.35) + k * 4, p[1] - 6 + k * 22 * b.s, 11 * b.s, 10 * b.s, { fill: '#D9C7A6', lw: 4, seed: 2400 + b.i * 5 + k, stroke: '#22150F' }); }
  }
  function drawWorld(ctx, t) {
    const o = giffy(t); o.__t = t;
    const M = ctx.getTransform();
    const A = probeAt(t);
    const z = zip(t, A);
    const hs = holeSt(t);
    Set.sky(ctx, {});
    Set.land(ctx, {});
    const items = [];
    for (const h of Object.values(H)) { Set.holeBack(ctx, h, hs[h.id]); items.push({ z: h.y + 0.5, fn: () => Set.holeFront(ctx, h, hs[h.id]) }); }
    for (const b of bumps(t)) items.push({ z: b.y, fn: () => Set.burrowBump(ctx, b) });
    for (const [h, k, big] of dustRings(t)) items.push({ z: h.y + 0.6, fn: () => Set.dustRing(ctx, h, k, big) });
    // the tree (from the turn on)
    items.push({ z: TREE.y, fn: () => Set.bushTree(ctx, Object.assign({}, TREE, { shake: t >= Y.tapHoof - 0.1 && t < Y.tapHoof + 0.3 ? 3 : 0 })) });
    // Giffy, with the cousin beads threaded on his neck
    const bs = beads(t);
    const gOpts = build(o, M);
    if (bs.some((b) => b.on)) {
      gOpts.beforeNeck = (c, atU, wU) => bs.filter((b) => b.on).forEach((b) => drawBead(c, b, atU, wU, 0));
      gOpts.afterNeck = (c, atU, wU) => bs.filter((b) => b.on).forEach((b) => drawBead(c, b, atU, wU, 1));
    }
    const ZF = z && (z.onFace || z.onNeck);
    // while his neck runs into B it is part of B's depth (drawn after the ground behind B, so no mound sits on it)
    items.push({ z: o.neck && o.neck.tun != null ? H.B.y - 1 : o.y + (o.air || 0), fn: () => {
      if (o.blurNeck) { ctx.save(); ctx.globalAlpha = 0.25; const g2 = build(giffy(t - 2 * F), M); Ch.twigs(ctx, Object.assign(g2, { shadow: false })); ctx.restore(); }
      Ch.twigs(ctx, gOpts);
      if (ZF) drawZip(ctx, z);
    } });
    // cousins that have let go: bounce off his back / drop onto Zip's head
    for (const b of bs) if (!b.on) {
      if (b.fall != null) { const zz = zip(Y.drop5 + 0.13, A); const p0 = A.neckAt(0.82), p1 = [zz.x, zz.y - 190]; const p = L2(p0, p1, ei(b.fall)); items.push({ z: 9e8, fn: () => Ch.zip(ctx, { x: p[0], y: p[1] + (b.fall >= 1 ? 0 : 0), s: b.s, tint: 1, pose: 'up', eyes: 'happy', mouth: 'open', rot: lerp(Math.PI, 0, b.fall), seed: 2380 }) }); }
      else if (b.k != null) { const p0 = A.neckAt(0.02), sh = [o.x - 60, o.y - 330], land = [[540, 1650], [620, 1655]][b.i] || [540, 1650], k = b.k; const p = k < 0.3 ? L2(p0, sh, k / 0.3) : L2(sh, land, (k - 0.3) / 0.7); const y = p[1] - (k < 0.3 ? 0 : 160 * Math.sin(Math.PI * (k - 0.3) / 0.7)); items.push({ z: GY + 40, fn: () => Ch.zip(ctx, { x: p[0], y, s: b.s, tint: 1, pose: 'up', eyes: 'happy', mouth: 'open', rot: k * 4, seed: 2300 + b.i * 40, shadow: k >= 1 }) }); }
    }
    // the giggling row, the nine in the field
    row4(t).forEach((c, i) => items.push({ z: c.hole ? c.hole.y + 0.2 : c.y, fn: () => { const opts = { x: c.x, y: c.y, s: c.s, tint: 1, pose: 'giggle', eyes: 'happy', mouth: 'smile', giggle: 1, seed: 2300 + i * 40, shadow: !c.hole }; if (c.hole) { ctx.save(); Set.holeClip(ctx, [c.hole], hs); Ch.zip(ctx, opts); ctx.restore(); } else Ch.zip(ctx, opts); } }));
    const f9 = field9(t);
    if (f9) f9.forEach((c) => items.push({ z: c.h.y + 0.2, fn: () => { ctx.save(); Set.holeClip(ctx, [c.h], hs); Ch.zip(ctx, { x: c.h.x, y: c.h.y + 16 + (1 - c.out) * 230 * 0.8, s: 0.8, tint: 1, pose: 'up', eyes: c.giggle ? 'happy' : 'normal', mouth: 'O', seed: 2500 + c.i * 30, giggle: c.giggle, sy: t < Y.BOO + 3 * F ? popS(t, Y.BOO) : 1, flip: c.i % 2 ? 1 : -1 }); ctx.restore(); } }));
    // Zip on the ground / in a hole
    if (z && !ZF) items.push({ z: z.z ?? z.y, fn: () => drawZip(ctx, z) });
    items.sort((a, b) => a.z - b.z).forEach((it) => it.fn());
    // contact flashes: a few short impact lines where a hit lands (never circling stars)
    const hit = (p, t0, d = 0.3, big = 0.6, dir = -Math.PI / 2) => { if (p && inR(t, t0, t0 + d)) Set.bonk(ctx, p[0], p[1], seg(t, t0, t0 + d), dir, big); };
    if (z) { hit(A.snout, Y.squirt + 2 * F, 0.3, 0.45); hit(A.snout, Y.boop, 0.25, 0.35); hit(A.snout, Y.snout6, 0.3, 0.45); }
    Set.dust(ctx, o.x, GY, seg(t, Y.land1, Y.land1 + 0.5), 0.9);
    Set.dust(ctx, o.x, GY, seg(t, Y.land2, Y.land2 + 0.5), 0.8);
    Set.dust(ctx, o.x - 60, GY, seg(t, Y.POP + 6 * F, Y.POP + 6 * F + 0.6), 1.1);
    return { A, o, z };
  }

  // ---------------- the shots ----------------
  const camLerp = (a, b, k) => ({ cx: lerp(a.cx, b.cx, k), cy: lerp(a.cy, b.cy, k), z: lerp(a.z, b.z, k) });
  const FIELD = { cx: 500, cy: 1080, z: 0.84 };
  const HOOK = { cx: 800, cy: 1240, z: 1.55 };
  const JUMP = { cx: 660, cy: 930, z: 1.0 };
  const LOW = { cx: 390, cy: 1300, z: 1.2 };
  const DUO_B = { cx: 650, cy: 1300, z: 1.45 };
  // v2 (owner: closer camera): the whack-a-mole and the tunnel race follow the action at phone-readable size
  const W_E = { cx: 515, cy: 1420, z: 1.1 };        // his head at E and burrow A in one frame (Zip pops behind him)
  const W_A = { cx: 345, cy: 1450, z: 1.6 };        // A, his body, his head arriving
  const W_C = { cx: 715, cy: 1450, z: 1.6 };        // C (and B), his body
  const W_B = { cx: 600, cy: 1450, z: 1.6 };
  const W_FAST = { cx: 525, cy: 1400, z: 1.17 };    // the fast round: A and C both in frame
  const W_PLUG = { cx: 610, cy: 1420, z: 1.95 };    // smug face corking B
  const W_TICK = { cx: 430, cy: 1410, z: 1.45 };    // Zip pops at D, tiptoes to his tail, his face at B
  const JUMP2 = { cx: 440, cy: 840, z: 1.45 };      // the leap: hooves to the top of his pole neck
  const BUM = { cx: 228, cy: 1165, z: 1.85 };       // his face, the gap, his tail and rump
  const HOOP = { cx: 480, cy: 1320, z: 1.12 };      // the croquet hoop of neck, D to B, and E where Zip pops
  const HOOP2 = { cx: 405, cy: 1330, z: 1.4 };     // Zip at B, his head at D
  const RACE_END = { cx: 290, cy: 1300, z: 1.8 };   // her bump arriving under his chin
  const camKeys = (t, keys) => { let c = keys[0][2]; for (let i = 1; i < keys.length; i++) { const [a, b, to] = keys[i]; if (t < a) break; c = camLerp(c, to, ss(seg(t, a, b))); } return c; };
  function whackCam(t) {
    return camKeys(t, [
      [0, 0, { cx: 760, cy: 1260, z: 1.35 }],
      [B(3), Y.popA1, W_E],
      [Y.popA1 + 0.15, Y.headA1, W_A],
      [Y.popC1 - 0.05, Y.popC1 + 0.18, W_C],
      [Y.popB1 - 0.05, Y.popB1 + 0.25, W_B],
      [Y.fast[0] - 0.2, Y.fast[0] + 0.05, W_FAST],
      [Y.plug - 0.1, Y.plug + 0.35, W_PLUG],
      [Y.zipD - 0.15, Y.zipD + 0.12, W_TICK],
      [Y.jump2 - 0.02, Y.jump2 + 0.22, JUMP2],
    ]);
  }
  const face = (t, z = 2.2, dy = 30, dx = 0) => { const a = probeAt(t); return { cx: a.head[0] + dx, cy: a.head[1] + dy, z }; };
  function camAt(t) {
    if (t < Y.jump1) return camLerp({ cx: 760, cy: 1330, z: 1.7 }, HOOK, ss(seg(t, 0, Y.pop1)));
    if (t < Y.peer1) return JUMP;
    if (t < B(3)) return camLerp(JUMP, { cx: 760, cy: 1260, z: 1.35 }, ss(seg(t, Y.peer1, Y.peer1 + 0.4)));
    if (t < Y.stare - 0.2) return whackCam(t);
    if (t < Y.feed[0]) return camLerp(JUMP2, DUO_B, ss(seg(t, Y.stare - 0.2, Y.stare + 0.3)));
    if (t < Y.popOut) return camLerp(DUO_B, LOW, ss(seg(t, Y.feed[0], Y.feed[0] + 0.4)));
    if (t < Y.camLook3 + 0.25) return camLerp(LOW, BUM, ss(seg(t, Y.popOut - 0.05, Y.popOut + 0.2)));   // his face and his own bottom
    if (t < Y.race[0]) return camKeys(t, [[0, 0, BUM], [Y.camLook3 + 0.25, Y.pop3 + 0.05, HOOP], [Y.hop3, Y.tap3, HOOP2]]);   // pull back: a croquet hoop of neck, Zip pops at E, hops to B
    if (t < Y.squirt) return camLerp(HOOP2, RACE_END, zipTunP(t));   // follow her bump under his hooves to D
    if (t < Y.tug) { const a = probeAt(Y.blinkG); const ECU = { cx: a.head[0] + 10, cy: a.head[1] + 10, z: 2.4 }; if (t < Y.blinkG) return camLerp(RACE_END, { cx: ECU.cx, cy: ECU.cy + 60, z: 1.7 }, ss(seg(t, Y.squirt - 0.1, Y.squirt + 0.15))); if (t < Y.hopOff) return ECU; return camLerp(ECU, { cx: 260, cy: 1250, z: 1.3 }, ss(seg(t, Y.hopOff, Y.goneA + 0.1))); }
    if (t < Y.POP + 6 * F) return camLerp({ cx: 260, cy: 1250, z: 1.3 }, FIELD, ss(seg(t, Y.tug, Y.tug + 0.4)));
    if (t < Y.idea6) { const C = { cx: 500, cy: 1160, z: 0.9 }, R = { cx: 400, cy: 900, z: 1.25 };
      if (t < Y.slide1 + 0.3) return camLerp(FIELD, R, ss(seg(t, Y.reveal - 0.15, Y.reveal + 0.2)));
      return camLerp(R, C, ss(seg(t, Y.slide1 + 0.3, Y.slide2 + 0.2))); }
    if (t < Y.tiptoe[0]) return camLerp({ cx: 500, cy: 1160, z: 0.9 }, { cx: 560, cy: 1300, z: 1.05 }, ss(seg(t, Y.idea6, Y.idea6 + 0.3)));
    if (t < Y.climb[0]) return camLerp({ cx: 560, cy: 1300, z: 1.05 }, { cx: 790, cy: 1060, z: 0.9 }, ss(seg(t, Y.tiptoe[0], Y.tiptoe[1])));
    if (t < Y.lookout) return camLerp({ cx: 790, cy: 1060, z: 0.9 }, { cx: 920, cy: 900, z: 1.05 }, ss(seg(t, Y.climb[0], Y.lookout)));
    if (t < Y.hopDown) { const a = probeAt(Y.lookout + 0.4); const C = { cx: a.head[0], cy: a.head[1] - 40, z: 1.55 }; return camLerp({ cx: 920, cy: 900, z: 1.05 }, C, ss(seg(t, Y.lookout, Y.lookout + 0.3))); }
    if (t < Y.bumps9[0]) { const a = probeAt(Y.lookout + 0.4); return camLerp({ cx: a.head[0], cy: a.head[1] - 40, z: 1.55 }, { cx: 700, cy: 1150, z: 1.0 }, ss(seg(t, Y.hopDown, Y.bumps9[0]))); }
    if (t < Y.lookL) return { cx: 520, cy: 1330, z: 0.95 };                // LOW: the nine bumps run
    if (t < Y.folds + 10 * F) return FIELD;
    if (t < Y.knock - 0.25) { const a = probeAt(Y.blinks7[0]); return camLerp(FIELD, { cx: a.head[0] + 60, cy: a.head[1] + 60, z: 1.5 }, ss(seg(t, Y.folds + 10 * F, Y.blinks7[0]))); }
    { const a = probeAt(Y.blinks7[0]); const C1 = { cx: a.head[0] + 60, cy: a.head[1] + 60, z: 1.5 }; if (t < Y.boingOut) return C1; const C2 = { cx: 600, cy: 860, z: 1.0 }; if (t < Y.allDown) return camLerp(C1, C2, ss(seg(t, Y.boingOut, Y.boingOut + 0.3))); return camLerp(C2, FIELD, ss(seg(t, Y.allDown - 0.05, Y.allDown + 0.1))); }
  }
  function shake(t) {
    let a = 0;
    a += 8 * pulse(t, Y.land1, 0.12) + 7 * pulse(t, Y.land2, 0.12) + 10 * pulse(t, Y.L3, 0.15) + 12 * pulse(t, Y.POP + 6 * F, 0.15) + 6 * pulse(t, Y.BOO, 0.12) + 5 * pulse(t, Y.popOut, 0.1);
    return [Math.sin(t * 91) * a, Math.cos(t * 77) * a];
  }

  // the series ending: GIFFY (G, I, F are his neck), then Subscribe for more
  function endCard(ctx, t) {
    const lt = t - Y.logo;
    Set.cam(ctx, 540, 960, 1, (c) => { c.save(); c.translate(0, 640); Set.sky(c, { sunset: 0 }); Set.land(c, {}); c.restore(); });
    const s = 0.86, x = (G.W - 1060 * s) / 2 + 26, y = 1010;
    Logo.jiffy(ctx, x, y, lt, s, { eyes: lt > 1.7 && lt < 1.9 ? 'happy' : 'normal', mouth: 'smile', brows: 'up' });
    // Zip peeks up beside the logo
    if (lt > 1.2) Ch.zip(ctx, { x: 905, y: 1060 + 200 * (1 - popS(lt, 1.2)), s: 0.6, pose: 'wave', eyes: 'happy', mouth: 'smile', tuft: true });
    if (t >= Y.subscribe) G.text(ctx, 'Subscribe for more', G.W / 2, 1190, { size: 84, fam: 'Caveat', weight: '700', color: '#FFFFFF', align: 'center', baseline: 'middle', alpha: seg(t, Y.subscribe, Y.subscribe + 0.25), stroke: '#22150F', strokeW: 10 });
  }
  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      if (t >= Y.logo) { endCard(ctx, t); return; }
      const env = typeof process !== 'undefined' ? process.env : {};
      const TH = env.THUMB;
      const tt = TH ? +TH : t;
      const c = TH && env.THUMBCAM ? JSON.parse(env.THUMBCAM) : camAt(tt), sh = TH ? [0, 0] : shake(tt);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, tt));
      ctx.restore();
      if (env.SAFE) { ctx.save(); ctx.strokeStyle = 'rgba(255,0,0,0.8)'; ctx.lineWidth = 4; ctx.strokeRect(60, 230, 880, 1270); ctx.restore(); }
      if (TH) { G.text(ctx, 'BOO!', G.W / 2, 400, { size: 270, fam: 'Bungee', weight: '400', color: '#FFB347', align: 'center', baseline: 'middle', stroke: '#22150F', strokeW: 18, boil: 0 }); return; }
      // Glow Films mark, small, the first 20 frames only
      if (t < 21 / 24) G.text(ctx, 'Glow Films', 80, 300, { size: 64, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: 1 - seg(t, 14 / 24, 21 / 24), stroke: '#22150F', strokeW: 9 });
    },
  });
  globalThis.BOO = { giffy, zip, camAt, probeAt, build, H };
})();
