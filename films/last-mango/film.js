// THE LAST MANGO: the picture. One world (set.js), one state of everything at time t (state()),
// framed by 26 shots. Every time comes from score.js, so the music and the picture share one clock.
(function () {
  const SC = globalThis.SCORE, B = SC.B, Y = SC.sync, BT = SC.BEAT;
  const Set = globalThis.Set_, L = Set.L, U = globalThis.U;
  const SB = 0.556, SP = 1.0, R = L.ballR, GR = L.ground;
  const ST = L.steps.map((s) => s[2]);               // step tops
  const BX = [462, 602, 742];                        // where Bola's ball sits on each tread
  const PX = 885, PY = L.capTop;                      // Pico's perch
  const DISH = L.dish, MANGO_IN_DISH = [DISH[0], DISH[1] - 34];

  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const ss = (x) => x * x * (3 - 2 * x);
  const eo = (x) => 1 - (1 - x) * (1 - x) * (1 - x);
  const ei = (x) => x * x * x;
  const lerp = (a, b, k) => a + (b - a) * k;
  const mix = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
  const hop = (p, q, k, h) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k) - 4 * h * k * (1 - k)];
  const on2 = (t) => Math.floor(t * 12 + 1e-6) / 12;   // animate on twos
  const pulse = (t, t0, d = 0.25) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);
  const inR = (t, a, b) => t >= a && t < b;

  // ---------------- where everything is at time t ----------------
  function bolaState(t) {
    const o = { x: 345, y: GR, s: SB, facing: -1, eyes: 'normal', brows: 'neutral', mouth: 'smile', ears: 0, tail: Math.sin(t * 18) * 0.5, seed: 100 };
    // HOOK
    if (t < B(3)) {
      Object.assign(o, { rear: 1, pawsUp: 1, eyes: 'sparkle', lookY: lerp(-1, 0.4, seg(t, 0, B(2))), look: 0.4, ears: -0.15, tail: Math.sin(t * 30) });
      if (inR(t, B(1, 3), B(1, 4))) o.mouth = 'o';
      if (t >= Y.clap) Object.assign(o, { clap: 1, eyes: 'wide', lookY: 0.3, tail: 0 });
      if (t >= Y.clap + BT) Object.assign(o, { clap: 0.25, eyes: 'dot', mouth: 'o', sy: 1.12, ears: -0.9, lookY: 0.6 });
      return o;
    }
    if (t < B(3, 3)) { // jabs at the tally stone
      const p = pulse(t, Y.jab1, 0.3) + pulse(t, Y.jab2, 0.3);
      return Object.assign(o, { rear: 0.35, pawsUp: 0.5 + 0.5 * p, reach: p, eyes: 'narrow', brows: 'angry', ears: -0.7, mouth: 'grit', rot: 0.05 * p, look: -0.6 });
    }
    if (t < B(6)) return Object.assign(o, { facing: 1, eyes: 'narrow', brows: 'angry', lookY: -1, look: 0.5, ears: -0.7, mouth: 'grit', tail: 0.4 });
    // ATTEMPT 1
    if (t < Y.curl) { // three scrapes
      const p = pulse(t, B(6, 1), 0.2) + pulse(t, B(6, 2), 0.2) + pulse(t, B(6, 3), 0.2);
      return Object.assign(o, { facing: 1, crouch: 1, eyes: 'narrow', brows: 'angry', ears: -0.8, mouth: 'grit', rot: -0.06 * p, x: 345 + 6 * p, tail: 0.8 * p });
    }
    const ballO = (p, spin, extra = {}) => Object.assign(o, { ball: true, x: p[0], y: p[1], spin, facing: 1 }, extra);
    if (t < B(7)) { const k = seg(t, Y.curl, Y.curl + 0.12); return ballO([345, GR], 0, { sy: 1 - 0.2 * (1 - k), sx: 1 + 0.15 * (1 - k) }); }
    if (t < B(8)) { // three hops up the steps
      const P = [[345, GR], [BX[0], ST[0]], [BX[1], ST[1]], [BX[2], ST[2]]];
      const i = Math.min(2, Math.floor((t - B(7)) / BT));
      const k = t >= B(7, 3) + 0 ? 1 : seg(t, B(7) + i * BT - BT * 0.999, B(7) + i * BT);
      // each hop lands ON its beat: hop i runs from beat i-1 (or 6:4) to beat i
      const tt = t - (B(7) - BT);
      const j = Math.min(3, Math.floor(tt / BT)), kk = j >= 3 ? 1 : (tt - j * BT) / BT;
      const a = P[Math.min(j, 3)], b = P[Math.min(j + 1, 3)];
      const pos = j >= 3 ? P[3] : hop(a, b, eo(kk), 70);
      const land = Math.min(...[B(7, 1), B(7, 2), B(7, 3)].map((x) => (t >= x ? t - x : 9)));
      const sq = land < 0.1 ? 0.18 * (1 - land / 0.1) : 0;
      return ballO(pos, (t - B(6, 4)) * 9, { sy: 1 - sq, sx: 1 + sq });
    }
    if (t < B(9)) { // launched up the beak ramp, wall, tree, ground
      const p0 = [BX[2], ST[2]], p1 = [820, 880], tree = [L.tree.x + 15 + R, 1000], wall = [L.stub.x1 + R, 1060], gnd = [150, GR];
      let pos, sq = 0;
      if (t < B(8, 1) + 0.12) pos = mix(p0, p1, ss(seg(t, B(8, 1), B(8, 1) + 0.12)));
      else if (t < Y.tree) { const k = seg(t, B(8, 1) + 0.12, Y.tree); pos = hop(p1, tree, k, 260); }
      else if (t < Y.wall1) { const k = seg(t, Y.tree, Y.wall1); pos = hop(tree, wall, k, 70); sq = pulse(t, Y.tree, 0.08) * 0.25; }
      else if (t < B(8, 4)) { const k = seg(t, Y.wall1, B(8, 4)); pos = mix(wall, gnd, ei(k)); sq = pulse(t, Y.wall1, 0.08) * 0.25; }
      else { const k = seg(t, B(8, 4), B(9, 2)); pos = hop(gnd, [318, GR], ss(k), 30 * (1 - k)); sq = pulse(t, B(8, 4), 0.08) * 0.2; }
      return ballO(pos, (t - B(8)) * -14, { sx: 1 + sq, sy: 1 - sq, sxRot: true });
    }
    if (t < B(11)) { // among the stone balls; the idea
      const extra = { spin: 0.3 };
      if (t >= B(10, 3)) Object.assign(extra, { peek: ss(seg(t, B(10, 3), B(10, 3) + 0.15)), eyes: t < B(10, 3) + 0.25 ? 'dizzy' : 'normal', look: t < B(10, 4) ? 1 : 0, lookY: 0 });
      if (t >= Y.grin) Object.assign(extra, { look: 0.2, lookY: 0.2, peekGrin: true });
      return ballO([318, GR], 0.3, extra);
    }
    // ATTEMPT 2: the creep (musical statues)
    if (t < B(14, 4)) {
      const hops = [[Y.snap1 - BT, [318, GR], [BX[0], ST[0]]], [B(13, 1) - 0.3, [BX[0], ST[0]], [BX[1], ST[1]]], [B(14, 3) - 0.3, [BX[1], ST[1]], [BX[2], ST[2]]]];
      let pos = [318, GR];
      for (const [t0, a, b] of hops) { if (t >= t0 + 0.3) pos = b; else if (t >= t0) pos = hop(a, b, seg(t, t0, t0 + 0.3), 50); }
      const frozen = inR(t, Y.snap1, Y.restart1) || inR(t, Y.snap2, B(14, 2));
      return ballO(pos, 0.3, { tail: frozen ? Math.sin(t * 60) * 0.3 : Math.sin(t * 14) * 0.6, sweat: inR(t, B(13, 4), B(14, 2)) });
    }
    if (t < B(15)) // unrolls on the top step, one paw short
      return Object.assign(o, { x: BX[2], y: ST[2], facing: 1, rear: ss(seg(t, B(14, 4), B(14, 4) + 0.2)), pawsUp: 1, reach: 1, eyes: 'wide', lookY: -1, look: 0.6, mouth: 'grit', ears: -0.2 });
    if (t < B(17)) { // on the stone ball, touch, caught
      const top = ST[2] - 2 * R, x = L.balls[2][0];
      const climb = seg(t, B(15, 1), B(15, 2));
      const pos = hop([BX[2], ST[2]], [x + 6, top], ss(climb), 30);
      const wob = inR(t, B(15, 2), B(15, 3)) ? Math.sin(t * 22) * 0.12 : 0;
      const r = Object.assign(o, { x: pos[0], y: pos[1], facing: 1, rear: 1, pawsUp: 1, reach: t >= Y.touch - 0.1 ? 1 : 0.5, rot: wob, eyes: t >= Y.touch ? 'sparkle' : 'wide', lookY: -0.8, look: 0.8, mouth: 'smile', ears: -0.2, tail: t >= B(15, 4) ? Math.sin(t * 50) : 0.3 });
      if (t >= Y.caught) Object.assign(r, { eyes: 'wide', look: 1, lookY: -0.6, mouth: 'none', tail: 0 });
      if (t >= Y.smile) Object.assign(r, { mouth: 'grit', ears: 0.4, brows: 'sad', eyes: 'normal', wave: (t - Y.smile) * 3, pawsUp: 1, reach: 0 });
      if (t >= B(16, 4)) Object.assign(r, { lookY: 1, look: 0, eyes: 'wide', wave: 0, mouth: 'o' });
      return r;
    }
    if (t < B(18)) { // rides the stone ball backward down the steps and out of frame
      const b = ballPath3(t), r = 2 * R;
      return Object.assign(o, { x: b[0] + 8, y: b[1] - r, facing: 1, step: t * 5, pawsUp: 1, wave: t * 4, eyes: 'wide', lookY: 0.8, mouth: 'open', ears: -0.9, tail: Math.sin(t * 40), rear: 0.3 });
    }
    if (t < B(20)) return Object.assign(o, { x: 300, facing: 1, rear: 0.4, eyes: 'dizzy', mouth: 'open', ears: 0.6, leaf: true, hidden: t < B(19, 4) });
    // THE TURN
    if (t < B(23)) {
      const r = Object.assign(o, { x: 300, facing: 1, rear: 0.5, leaf: true, ears: 0, eyes: 'dizzy', mouth: 'open' });
      if (t >= B(20, 1) + 0.3) Object.assign(r, { eyes: 'normal', mouth: 'o', lookY: 0.8, look: 0.6 });
      if (t >= B(20, 3)) Object.assign(r, { rear: 0.8, pawsUp: 1, clap: 0.6, eyes: 'sparkle', mouth: 'smile', lookY: 0.4, look: 0.8, holds: true });
      if (t >= B(20, 4)) Object.assign(r, { mouth: 'open' });
      if (t >= B(21, 1)) Object.assign(r, { eyes: 'wide', lookY: -1, look: 0.4 });
      if (t >= B(22, 1)) Object.assign(r, { eyes: 'normal', look: 0.8, lookY: 0.6 });
      if (t >= B(22, 2)) Object.assign(r, { look: 1, lookY: -1 });
      if (t >= B(22, 3)) Object.assign(r, { look: 0.8, lookY: 0.6, ears: 0.3 });
      if (t >= B(22, 4)) Object.assign(r, { mouth: 'smile', brows: 'up', look: 1, lookY: -1, ears: -0.1 });
      return r;
    }
    if (t < B(24)) { // pat, then runs up the steps on foot
      if (t < B(23, 2)) return Object.assign(o, { x: 300, facing: 1, rear: 0.2, pawsUp: 0.4 + 0.4 * pulse(t, Y.pat, 0.25), eyes: 'normal', brows: 'up', look: 1, lookY: -1 });
      const P = [[300, GR], [430, ST[0]], [570, ST[1]], [688, ST[2]]];
      const tt = (t - B(23, 2)) / BT, j = Math.min(2, Math.floor(tt)), k = tt - j;
      const pos = hop(P[j], P[j + 1], k, 40);
      return Object.assign(o, { x: pos[0], y: pos[1], facing: 1, step: t * 6, eyes: 'wide', brows: 'up', lookY: -1, look: 0.6, ears: -0.9, mouth: 'grit' });
    }
    if (t < B(25)) { // pulls Pico out
      if (t < Y.pop1) { const k = seg(t, B(24, 1), Y.pop1); return Object.assign(o, { x: 688 - 60 * ss(k), y: ST[2], facing: 1, rear: 0.7, pawsUp: 1, reach: 1, eyes: 'narrow', brows: 'angry', mouth: 'grit', ears: -0.8, rot: -0.15 * k }); }
      const k = seg(t, Y.pop1, Y.pop1 + 0.25);
      const pos = hop([628, ST[2]], [600, ST[1]], k, 60);
      return Object.assign(o, { x: pos[0], y: pos[1], facing: 1, rot: -0.6 * (1 - k), eyes: 'dizzy', mouth: 'o', ears: 0.5 });
    }
    if (t < B(26)) { // helmet
      if (t < B(25, 2)) return Object.assign(o, { x: 640, y: ST[1], facing: -1, eyes: 'wide', lookY: -1, mouth: 'o', ears: -0.5 });
      if (t < B(25, 4)) { const sq = pulse(t, Y.bonk, 0.15) * 0.22; return Object.assign(o, { ball: true, x: 574, y: ST[1] - 70, spin: 0, sx: 1 + sq, sy: 1 - sq }); }
      return Object.assign(o, { x: 650, y: ST[1], facing: -1, eyes: (t - B(25, 4)) % 0.5 < 0.1 ? 'closed' : 'normal', mouth: 'smile', look: 0.5 });
    }
    if (t < B(29)) { // watches the dish, then the bite that does not happen
      const r = Object.assign(o, { x: 650, y: ST[1], facing: -1, eyes: 'wide', look: 1, lookY: 0.6, mouth: 'o' });
      if (t >= B(27, 2)) Object.assign(r, { facing: 1, eyes: 'half', eyes: 'normal', look: -1, lookY: 0.8, ears: 1, mouth: 'frown', brows: 'sad', crouch: 1 });
      return r;
    }
    if (t < B(31)) {
      const r = Object.assign(o, { x: 650, y: ST[1], facing: 1, look: -1, lookY: 0.8, ears: 1, mouth: 'frown', brows: 'sad', crouch: 1 });
      if (t >= B(29, 3)) Object.assign(r, { facing: -1, look: 0.5, ears: lerp(1, 0, seg(t, B(29, 3), B(30, 1))), mouth: 'o', brows: 'up' });
      if (t >= B(30, 3)) { const k = seg(t, B(30, 3), Y.pop2 - 0.05); const p = hop([650, ST[1]], [470, GR], k, 80); Object.assign(r, { x: p[0], y: p[1], mouth: 'smile', eyes: 'happy', brows: 'neutral', ears: -0.1, crouch: 0 }); }
      if (t >= Y.pop2 - 0.15) Object.assign(r, { rear: 0.6, pawsUp: 1, reach: 1, eyes: 'happy' });
      if (t >= Y.pop2 + 0.12) Object.assign(r, { rear: 0.2, pawsUp: 0.3, reach: 0, rot: -0.1 });
      return r;
    }
    if (t < B(32)) { // CHOP and munch
      const r = Object.assign(o, { x: 430, y: GR, facing: -1, rear: 0.4, pawsUp: 0.6, eyes: 'normal', look: 0.6, lookY: 0.6, mouth: 'smile' });
      if (t >= Y.chop + 0.25) Object.assign(r, { eyes: 'happy', cheeks: 1 + 0.12 * Math.sin(t * 20), mouth: 'none', tail: Math.sin(t * 30), holdsHalf: true });
      return r;
    }
    if (t < B(34)) { // button: dig, mark, the last tug
      const r = Object.assign(o, { x: 330, y: GR, facing: -1, rear: 0.2, eyes: 'normal', lookY: 0.8, mouth: 'smile' });
      const dig = pulse(t, B(32, 1), 0.3) + pulse(t, B(32, 2), 0.3);
      if (t < B(32, 3)) Object.assign(r, { pawsUp: 0.5 * dig, reach: dig, crouch: 1, rot: 0.12 * dig });
      if (t >= Y.mark - 0.2) Object.assign(r, { x: 230, rear: 0.5, pawsUp: 1, reach: 1 - pulse(t, Y.mark, 0.25), look: -0.4, lookY: 0.2, mouth: 'smile' });
      if (t >= Y.pop3 - 0.15) Object.assign(r, { reach: 0, wave: 0.25, pawsUp: 1, eyes: 'happy' });
      return r;
    }
    return Object.assign(o, { hidden: true });
  }
  // the top-step stone ball rolling away with Bola on it (bars 16:4-18)
  function ballPath3(t) {
    const P = [[L.balls[2][0], ST[2]], [575, ST[1]], [435, ST[0]], [300, GR], [-220, GR]];
    if (t < B(16, 4)) return P[0];
    if (t < B(17, 1)) return hop(P[0], P[1], seg(t, B(16, 4), B(17, 1)), 30);
    if (t < B(17, 2)) return hop(P[1], P[2], seg(t, B(17, 1), B(17, 2)), 30);
    if (t < B(17, 3)) return hop(P[2], P[3], seg(t, B(17, 2), B(17, 3)), 30);
    return mix(P[3], P[4], seg(t, B(17, 3), B(17, 4) + 0.2));
  }

  function picoState(t) {
    const o = { x: PX, y: PY, s: SP, facing: -1, eyes: 'normal', brows: 'neutral', seed: 300, beakOpen: 0, headRot: 0 };
    const ritual = (k) => ({ headRot: 1.05 * k, beakOpen: k, eyes: k > 0.5 ? 'closed' : 'normal', wingsHug: 1 });
    if (t < B(4)) {
      if (inR(t, Y.snatch - 0.08, Y.snatch + 0.1)) return Object.assign(o, { smear: true, pose: 'fly', mango: t >= Y.snatch });
      return Object.assign(o, { hidden: true });
    }
    if (t < B(6)) { // arrival, tip-over, the gate
      if (t < Y.tip1 - 0.1) { const k = seg(t, B(4, 1), Y.tip1 - 0.1); const p = hop([700, 1260], [PX, PY], ss(k), 40); return Object.assign(o, { x: p[0], y: p[1] - 30 * (1 - k), pose: 'fly', flap: t * 9, mango: true, eyes: 'wide', brows: 'up' }); }
      if (t < B(5, 1)) return Object.assign(o, { lean: lerp(0, 1.25, eo(seg(t, Y.tip1 - 0.1, Y.tip1))), mango: true, eyes: (t - Y.tip1) % 0.6 < 0.08 && t > B(4, 4) ? 'closed' : 'wide', legsKick: t >= Y.tip1 ? t * 3 : null });
      if (t < B(5, 2)) return Object.assign(o, { mango: true, look: Math.sin((t - B(5, 1)) * 15) > 0 ? 1 : -1, eyes: 'narrow', brows: 'smug' });
      if (t < Y.gate) return Object.assign(o, { headRot: -0.5 * ss(seg(t, B(5, 2), B(5, 2) + 0.2)), lean: 0.25, beakOpen: 0.3 * pulse(t, B(5, 2) + 0.15, 0.2), mango: t < B(5, 2) + 0.17, eyes: 'narrow' });
      return Object.assign(o, { headRot: -0.42, lean: 0.32, eyes: 'narrow', brows: 'smug', lookY: 1, chestPuff: 1 });
    }
    if (t < B(7, 4)) { // polish, then the bite ritual (the clock)
      if (t < B(6, 3)) return Object.assign(o, { wingsHug: 1, chestPuff: 1, eyes: 'happy', headRot: 0.1 * Math.sin(t * 20), holds: true });
      return Object.assign(o, ritual(ss(seg(t, B(6, 3), B(6, 4)))), { holds: true });
    }
    if (t < B(8, 2)) // beak laid down as a ramp (without looking)
      return Object.assign(o, { ...ritual(1), lean: lerp(0, 1.2, ss(seg(t, B(7, 4), B(7, 4) + 0.18))), headRot: lerp(1.05, 0.2, ss(seg(t, B(7, 4), B(7, 4) + 0.18))), beakOpen: 0, holds: true, eyes: 'closed' });
    if (t < B(10, 1)) { // steadies the mango when the wall shakes
      const r = Object.assign(o, { lean: lerp(1.2, 0, ss(seg(t, B(8, 1) + 0.15, Y.wall1))), wingsHug: 1, holds: true, eyes: 'wide', look: -1 });
      if (t >= Y.wall1) Object.assign(r, { lean: 0.15 * pulse(t, Y.wall1, 0.3), eyes: 'wide', brows: 'up', look: -1, lookY: 0.4 });
      return r;
    }
    if (t < B(11)) { // leans down, sees only stone balls, shrugs, polishes again
      if (t < B(10, 3)) return Object.assign(o, { lean: 0.5 * Math.sin(Math.PI * seg(t, B(10, 1), B(10, 3))), headRot: -0.5, eyes: 'narrow', look: -1, lookY: 1, wingsHug: 1, holds: true, wingUp: t > B(10, 2) + 0.1 ? 0.3 : 0 });
      return Object.assign(o, { wingsHug: 1, chestPuff: 1, eyes: 'happy', holds: true });
    }
    if (t < B(15)) { // musical statues
      const r = Object.assign(o, ritual(1), { holds: true });
      const snapped = (a, b) => inR(t, a, b);
      if (snapped(Y.snap1, Y.restart1)) {
        Object.assign(r, { headRot: -0.45, beakOpen: 0, eyes: 'wide', look: -1, lookY: 1, lean: 0.1 });
        if (inR(t, B(12, 1), B(12, 3))) r.headRot = -0.45 - 0.2 * Math.abs(Math.sin((t - B(12, 1)) * Math.PI / BT));
        if (inR(t, B(12, 3), B(12, 4))) Object.assign(r, { eyes: 'narrow', wingUp: 0.35 });
      }
      if (snapped(Y.snap2, B(14, 2))) {
        Object.assign(r, { headRot: -0.6, beakOpen: 0, eyes: 'wide', look: -1, lookY: 1, lean: 0.5 });
        if (t >= Y.tok - 0.08) Object.assign(r, { lean: 0.95, headRot: -0.5, neck: 40 * pulse(t, Y.tok - 0.08, 0.3) });
        if (t >= B(13, 4)) Object.assign(r, { lean: 0.85, headRot: -0.4, eyes: 'narrow' });
      }
      return r;
    }
    if (t < B(17)) { // the touch and the stare
      const r = Object.assign(o, ritual(1), { holds: false });
      if (t >= Y.caught) Object.assign(r, { headRot: -0.75, beakOpen: 0, eyes: 'wide', brows: 'up', look: -1, lookY: 1, lean: 0.2 });
      return r;
    }
    if (t < B(18)) return Object.assign(o, { headRot: -0.5 + 0.5 * seg(t, B(17), B(17, 4)), eyes: 'wide', look: -1, lookY: 0.6 * (1 - seg(t, B(17), B(18))) });
    if (t < B(19)) { // the crash shakes him off
      const r = Object.assign(o, { eyes: 'closed', sy: 0.88, sx: 1.08 });
      if (t >= B(18, 2)) Object.assign(r, { eyes: 'wide', brows: 'up', sy: 1, sx: 1 });
      if (t >= Y.jolt) Object.assign(r, { wings: 1, eyes: 'wide', lookY: -1 });
      if (t >= B(18, 4)) Object.assign(r, { lean: lerp(0, 1.2, ei(seg(t, B(18, 4), B(19, 1)))), wings: 1, eyes: 'wide' });
      return r;
    }
    // stuck beak-first in the crack, feet pedalling
    const stuck = { x: L.crackX + 261 * SP, y: ST[2] + 6, tip: 1, legsKick: t * 2.2, eyes: 'wide', brows: 'up' };
    if (t < B(19, 1) + 0.0) return Object.assign(o, stuck);
    if (t < Y.pop1) {
      const k = t >= B(24, 2) ? ss(seg(t, B(24, 2), Y.pop1)) : 0;
      return Object.assign(o, stuck, { beakStretch: 1 + 0.9 * k, x: stuck.x - 0 * k, eyes: k > 0 ? 'closed' : 'wide' });
    }
    if (t < B(25)) { const k = seg(t, Y.pop1, Y.pop1 + 0.25); const p = hop([L.crackX + 120, ST[2]], [560, ST[1]], k, 60); return Object.assign(o, { x: p[0], y: p[1], facing: 1, rot: -0.8 * (1 - k), eyes: 'dizzy' }); }
    if (t < B(26)) {
      const r = Object.assign(o, { x: 560, y: ST[1], facing: 1, eyes: 'wide', brows: 'up' });
      if (t < B(25, 2)) Object.assign(r, { wingUp: 1, lookY: -1 });
      else if (t < B(25, 4)) Object.assign(r, { sy: 0.72, sx: 1.1, eyes: 'closed', headRot: -0.3 });
      else Object.assign(r, { sy: 0.85, eyes: 'wide', look: 1, lookY: -1 });
      return r;
    }
    if (t < B(27)) { // the save
      if (t < Y.save - 0.25) return Object.assign(o, { x: 560, y: ST[1], facing: 1, eyes: 'wide', look: -1, lookY: 1 });
      if (t < Y.save + 0.1) return Object.assign(o, { smear: true, pose: 'fly', mango: t >= Y.save, facing: -1 });
      return Object.assign(o, { x: 190, y: GR - 40, facing: 1, pose: 'fly', flap: t * 8, mango: true });
    }
    if (t < B(29)) { // the bite that does not happen
      const r = Object.assign(o, { x: 190, y: GR, facing: 1, mango: t < B(27, 3), eyes: 'normal' });
      if (t >= B(27, 3)) Object.assign(r, { wingsHug: 1, holds: true, eyes: 'happy' });
      if (t >= B(27, 4)) Object.assign(r, ritual(ss(seg(t, B(27, 4), B(28, 1)))), { holds: true });
      if (t >= B(28, 2)) Object.assign(r, { eyes: 'normal', look: -1, lookY: 0.2 });
      if (t >= B(28, 3)) Object.assign(r, { look: 1, lookY: 0.8 });
      if (t >= Y.close) Object.assign(r, { beakOpen: 0, headRot: 0.1, look: 0.6, lookY: 0.4, brows: 'sad' });
      return r;
    }
    if (t < B(31)) { // gives it back
      const r = Object.assign(o, { x: 190, y: GR, facing: 1, headRot: -0.2, lean: 0.25, eyes: 'normal', brows: 'sad' });
      if (t >= B(29, 3)) { const k = seg(t, B(29, 3), Y.bow); Object.assign(r, { x: lerp(190, 120 + 0, 0) + 40 * k, step: t * 5, lean: 0.4, headRot: -0.5 }); }
      if (t >= Y.bow - 0.08) Object.assign(r, { x: 230, tip: ss(seg(t, Y.bow - 0.08, Y.bow)), legsKick: t * 2, eyes: 'wide', headRot: 0, lean: 0 });
      if (t >= Y.pop2) { const k = seg(t, Y.pop2, Y.pop2 + 0.15); Object.assign(r, { tip: 1 - k, legsKick: null, eyes: k < 1 ? 'dizzy' : 'happy' }); }
      return r;
    }
    if (t < B(32)) { // CHOP, munch
      const r = Object.assign(o, { x: 170, y: GR, facing: 1, eyes: 'normal' });
      if (t >= Y.chop - 0.2) Object.assign(r, { headRot: lerp(0.4, -0.55, ei(seg(t, Y.chop - 0.2, Y.chop))), lean: 0.35 * seg(t, Y.chop - 0.2, Y.chop) });
      if (t >= Y.chop + 0.25) Object.assign(r, { headRot: 0.15, lean: 0, eyes: 'happy', cheeks: 1 + 0.12 * Math.sin(t * 22 + 1), holdsHalf: true });
      return r;
    }
    if (t < B(34)) { // button
      const r = Object.assign(o, { x: 470, y: GR, facing: -1, eyes: 'normal', look: 1, lookY: 0.6 });
      if (t >= B(32, 3)) Object.assign(r, { lean: 0.6, headRot: -0.4 });
      if (t >= B(32, 4)) Object.assign(r, { lean: 0.7 + 0.1 * Math.sin((t - B(32, 4)) * 30), headRot: -0.5 });
      if (t >= B(33, 2)) Object.assign(r, { lean: 0.3, headRot: -0.35, eyes: 'narrow', brows: 'smug', lookY: 1 });
      if (t >= B(33, 2) + 0.2) Object.assign(r, { eyes: 'closed' });
      if (t >= B(33, 3)) Object.assign(r, { lean: 0, headRot: 0, tip: ss(seg(t, B(33, 3), B(33, 3) + 0.12)), legsKick: null, eyes: 'closed' });
      if (t >= Y.pop3) Object.assign(r, { tip: 1 - seg(t, Y.pop3, Y.pop3 + 0.12), eyes: 'wide' });
      return r;
    }
    return Object.assign(o, { hidden: true });
  }

  // the mango: in the world, or held (then drawn at a character's anchor)
  function mangoState(t) {
    if (t < Y.snatch) { const k = eo(seg(t, 0, Y.snatch)); return { at: 'bolaPaw', fall: 1 - k, glow: 1, rot: Math.sin(t * 3) * 0.3 }; }
    if (t < B(5, 2) + 0.17) return { at: 'picoBeak' };
    if (t < B(6)) return { pos: MANGO_IN_DISH, glow: 1 };
    if (t < B(6, 3)) return { at: 'picoChest' };
    if (t < Y.touch) return { pos: MANGO_IN_DISH, glow: 1 };
    if (t < Y.jolt) return { pos: [MANGO_IN_DISH[0] - 8 * Math.sin(Math.min(1, (t - Y.touch) * 4) * Math.PI), MANGO_IN_DISH[1]], rot: -0.25 * Math.sin((t - Y.touch) * 9) * Math.exp(-(t - Y.touch) * 1.5), glow: 1 };
    if (t < B(20, 2)) { // squirts up, bounces down the steps, rolls to Bola's toe
      const P = [MANGO_IN_DISH, [740, 760], [700, ST[2] - 38], [560, ST[1] - 38], [420, ST[0] - 38], [365, GR - 38]];
      const K = [Y.jolt, B(18, 4) + 0.1, Y.plip1, Y.plip2, Y.plip3, Y.toe];
      for (let i = 0; i < 5; i++) if (t < K[i + 1]) {
        const k = seg(t, K[i], K[i + 1]);
        const p = i === 0 ? mix(P[0], P[1], eo(k)) : i === 1 ? mix(P[1], P[2], ei(k)) : i < 4 ? hop(P[i], P[i + 1], k, 40) : mix(P[4], P[5], k);
        return { pos: p, rot: (t - Y.jolt) * -8, glow: 1, squash: pulse(t, K[i], 0.08) * 0.2 };
      }
    }
    if (t < B(20, 3)) return { pos: [365, GR - 38], glow: 1 };
    if (t < Y.pat) return { at: 'bolaPaw', glow: 1, lift: 1 };
    if (t < Y.save) return { pos: [370, GR - 38], glow: 1 };
    if (t < B(27, 3)) return { at: 'picoBeak' };
    if (t < B(29, 1) + 0.2) return { at: 'picoChest' };
    if (t < Y.chop) { const d = dishState(t); return { pos: [d.x, d.y - 34], glow: 1 }; }
    if (t < Y.chop + 0.25) { const d = dishState(t); return { pos: [d.x, d.y - 34], half: ss(seg(t, Y.chop, Y.chop + 0.2)), glow: 0.6 }; }
    if (t < B(32)) return { halves: true };
    if (t < B(32, 3)) { const d = dishState(t); return { seed: [d.x, d.y - 20] }; }
    if (t < B(32, 3) + 0.25) return { seed: mix([360, 1300], [290, GR - 6], seg(t, B(32, 3), B(32, 3) + 0.25)) };
    return { hidden: true };
  }
  function dishState(t) {
    if (t < Y.jolt) {
      const sh = pulse(t, Y.wall1, 0.3) * Math.sin(t * 60) * 0.06;
      return { x: DISH[0], y: DISH[1], rot: sh };
    }
    if (t < B(25, 1)) { // hops to the edge, rocks above the stuck bird
      const x = lerp(DISH[0], 768, seg(t, Y.jolt, Y.jolt + 0.15));
      const rock = t > B(19) ? 0.22 * Math.sin((t - B(19)) * Math.PI / BT) : 0;
      return { x, y: DISH[1], rot: rock };
    }
    if (t < Y.bonk) { const k = seg(t, B(25, 1), Y.bonk); const p = mix([768, DISH[1]], [574, ST[1] - 160], ei(k)); return { x: p[0], y: p[1], rot: k * 2 }; }
    if (t < B(26)) { const k = seg(t, Y.bonk, B(26)); const p = hop([574, ST[1] - 160], [470, ST[0] - 30], k, 140); return { x: p[0], y: p[1], rot: 2 + k * 3 }; }
    if (t < B(27)) { // rolls like a coin down the steps and through the frame, spins down flat
      const k = seg(t, B(26), B(27) - 0.1);
      const x = lerp(470, 250, k), y = lerp(ST[0] - 30, GR - 40, Math.min(1, k * 1.6));
      if (t > B(27) - 0.3) return { x: 300, y: GR - 14, rot: 0, coin: 0.3 + 0.7 * Math.abs(Math.sin(t * 30)) };
      return { x, y, rot: 0, coin: 1 - 0.8 * seg(t, Y.save + 0.05, B(27)) };
    }
    if (t < B(29, 3)) return { x: 300, y: GR - 14, rot: 0 };
    if (t < Y.bow) return { x: lerp(300, 330, seg(t, B(29, 3), Y.bow)), y: GR - 14, rot: 0 };
    if (t < B(31)) return { x: 330, y: GR - 14, rot: 0 };
    return { x: lerp(330, 300, seg(t, B(31), B(31, 1) + 0.25)), y: GR - 14, rot: 0 };
  }
  function ballsState(t) {
    const b = L.balls.map(([x, y]) => ({ x, y, spin: 0, sq: 0 }));
    if (t >= B(16, 4)) {
      const p = t < B(18, 1) ? ballPath3(t) : [-40, GR];
      b[2] = { x: p[0], y: p[1], spin: (L.balls[2][0] - p[0]) / -R, sq: 0 };
      if (t >= B(18, 1)) b[2] = { x: 210 - 100, y: GR, spin: 0, sq: 0 };
    }
    if (inR(t, Y.tok, Y.tok + 0.15)) b[1].sq = 0.06;
    return b;
  }
  const ripple = (t) => (x) => {
    let d = 0;
    for (const [t0, amp] of [[Y.wall1, 14], [B(18, 2), 26]]) {
      const front = (t - t0) * 2200; // the wave runs left to right
      if (t >= t0 && x < front + 40) d += amp * Math.exp(-Math.pow((x - front) / 90, 2)) * Math.exp(-(t - t0) * 2);
    }
    return d;
  };
  const jolt = (t) => pulse(t, Y.wall1 + 0.08, 0.25) * Math.sin((t - Y.wall1) * 70) * 0.6 + pulse(t, Y.jolt, 0.35) * Math.sin((t - Y.jolt) * 60) * 1.4;
  const leafJump = (t) => 1 - Math.min(1, Math.abs(t - Y.tree - 0.08) / 0.18);
  const shake = (t) => {
    for (const k of [Y.wall1, Y.crash, Y.thunk, Y.bonk]) if (t >= k && t < k + 2 / 24) return [((Math.floor(t * 24) % 2) ? 1 : -1) * 12, 4];
    return [0, 0];
  };

  // ---------------- drawing the world ----------------
  function drawWorld(ctx, t) {
    const tq = on2(t);
    Set.back(ctx, { ripple: ripple(t), jolt: jolt(t), leafJump: leafJump(t), bare: t >= Y.snatch - 0.5 });
    Set.tallyStone(ctx, seg(t, Y.mark - 0.1, Y.mark + 0.1));
    // the mound (button)
    if (t >= B(32, 1)) {
      const hole = seg(t, B(32, 1), B(32, 2) + 0.2), fill = seg(t, B(32, 4), B(32, 4) + 0.3);
      if (fill > 0) G.ellipse(ctx, 290, GR - 6 * fill, 46, 12 * fill + 2, { fill: '#9A6E42', lw: 3.5, seed: 960 });
      else G.ellipse(ctx, 290, GR + 2, 34 * hole, 8 * hole, { fill: '#5A3E22', lw: 3, seed: 961 });
    }
    const balls = ballsState(t);
    balls.forEach((b, i) => { if (i !== 2 || t < B(16, 4) || t >= B(18)) Set.stoneBall(ctx, b.x, b.y, 400 + i * 5, b.spin, b.sq); });
    const d = dishState(t);
    const drawDish = () => {
      if (d.coin) { ctx.save(); ctx.translate(d.x, d.y); ctx.scale(d.coin, 1); ctx.rotate(Math.PI / 2 * (1 - d.coin)); Set.dish(ctx, 0, 0, d.rot); ctx.restore(); }
      else Set.dish(ctx, d.x, d.y, d.rot);
    };
    const mg = mangoState(t);
    const ps = picoState(tq), bs = bolaState(t < B(2, 1) ? tq : t);
    // world-placed mango behind characters when in the dish
    let anchors = {};
    const drawMangoAt = (p, o = {}) => Ch.mango(ctx, p[0], p[1], 0.62, 900, { glow: o.glow || 0, rot: o.rot || 0, squash: o.squash || 0, half: o.half || 0 });
    // Pico behind the dish when he's on the pillar
    const picoFirst = !ps.hidden && !ps.smear && t < B(19);
    if (picoFirst) anchors.pico = Ch.pico(ctx, ps);
    drawDish();
    if (mg.pos) drawMangoAt(mg.pos, mg);
    if (mg.seed) G.ellipse(ctx, mg.seed[0], mg.seed[1], 10, 18, { fill: '#F3E4B0', lw: 3, seed: 961 });
    if (ballVisible(t)) Set.stoneBall(ctx, balls[2].x, balls[2].y, 410, balls[2].spin, 0);
    if (!ps.hidden && !ps.smear && !picoFirst) anchors.pico = Ch.pico(ctx, ps);
    if (!bs.hidden) anchors.bola = Ch.bola(ctx, bs);
    if (globalThis.DEBUG_ANCH && anchors.bola) for (const k in anchors.bola) { ctx.fillStyle = 'red'; ctx.beginPath(); ctx.arc(anchors.bola[k][0], anchors.bola[k][1], 5, 0, 7); ctx.fill(); }
    // held mango
    if (mg.at === 'bolaPaw' && anchors.bola && anchors.bola.paw) {
      const p = anchors.bola.paw;
      if (mg.fall !== undefined) drawMangoAt([p[0], p[1] - 34 - mg.fall * 420], mg);
      else drawMangoAt([p[0] - 4, p[1] - 30], mg);
    }
    if (mg.at === 'picoBeak' && anchors.pico && anchors.pico.beakTip) drawMangoAt([anchors.pico.beakTip[0], anchors.pico.beakTip[1] + 18], {});
    if (mg.at === 'picoChest' && anchors.pico && anchors.pico.chest) drawMangoAt([anchors.pico.chest[0], anchors.pico.chest[1] + 10], { glow: 0.6 });
    if (mg.halves) {
      if (anchors.bola) { const h = anchors.bola.paw; Ch.mango(ctx, h[0], h[1] - 20, 0.45, 905, { half: 0.4 }); }
      if (anchors.pico) { const h = anchors.pico.chest; Ch.mango(ctx, h[0], h[1] + 10, 0.45, 906, { half: 0.4 }); }
    }
    // smears: the snatch (hook) and the save (bar 26), same move, same angle
    for (const t0 of [Y.snatch, Y.save]) if (inR(t, t0 - 0.09, t0 + 0.1)) smear(ctx, t, t0);
    // the blue feather (hook)
    if (inR(t, Y.snatch, B(3, 3))) {
      const k = seg(t, Y.snatch, B(2, 4));
      const p = bs.hidden || !anchors.bola ? [300, 1200] : mix([300, 1150], anchors.bola.nose, ss(k));
      ctx.save(); ctx.translate(p[0], p[1] - 6); ctx.rotate(Math.sin(t * 8) * 0.5);
      G.poly(ctx, [[-4, -18], [6, -16], [4, 16], [-4, 14]], { fill: '#2C4A8A', lw: 2.5, seed: 970, step: 6 });
      ctx.restore();
    }
    // stone chip (bar 9)
    if (inR(t, B(8, 4), Y.chip + 0.4)) {
      let p;
      if (t < Y.chip) { const k = seg(t, B(8, 4), Y.chip); p = [318, lerp(640, GR - 2 * R + 6, k * k)]; }
      else { const k = seg(t, Y.chip, Y.chip + 0.4); p = hop([318, GR - 2 * R + 6], [380, GR - 6], k, 60); }
      G.poly(ctx, [[p[0] - 8, p[1] - 6], [p[0] + 9, p[1] - 4], [p[0] + 5, p[1] + 7], [p[0] - 7, p[1] + 5]], { fill: '#C9C2AE', lw: 2.5, seed: 971, step: 5 });
      if (inR(t, Y.chip, Y.chip + 0.12)) G.line(ctx, [[p[0] - 20, p[1] - 20], [p[0] - 32, p[1] - 32]], { lw: 3, seed: 972 });
    }
    // dust puffs: scrapes, landings, the crash, the pop, the dig
    const puffs = [[B(6, 1), 280, GR], [B(6, 2), 280, GR], [B(6, 3), 280, GR], [Y.hop1, BX[0], ST[0]], [Y.hop2, BX[1], ST[1]], [Y.hop3, BX[2], ST[2]],
      [Y.wall1, L.stub.x1 + 10, 1060], [B(8, 4), 150, GR], [Y.pop1, 650, ST[2]], [B(32, 1), 290, GR], [B(32, 2), 290, GR], [Y.thunk, L.crackX, ST[2]]];
    for (const [t0, x, y] of puffs) if (inR(t, t0, t0 + 0.4)) dust(ctx, x, y, seg(t, t0, t0 + 0.4), Math.round(t0 * 10));
    // the off-screen crash comes in from the left edge as dust and leaves (shot 13)
    if (inR(t, Y.crash, B(19))) { const k = seg(t, Y.crash, B(19)); for (let i = 0; i < 3; i++) leaf(ctx, 470 + k * 220 + i * 40, 700 + i * 90 + Math.sin(t * 6 + i) * 20, t + i, 980 + i); }
    // impact lines
    for (const [t0, x, y] of [[Y.wall1, L.stub.x1, 1060], [Y.tree, L.tree.x + 16, 1000], [Y.bonk, 574, ST[1] - 150], [Y.thunk, L.crackX, ST[2]], [Y.tok, 540, 1140]]) if (inR(t, t0, t0 + 0.12)) bang(ctx, x, y, 991);
    // music notes as zzz while Pico sleeps on guard (bar 33)
    if (inR(t, B(33, 2) + 0.2, Y.pop3)) G.text(ctx, 'z', 420 + 20 * Math.sin(t * 3), 1180 - (t - B(33, 2)) * 60, { size: 40, color: '#3A2A22' });
    return anchors;
  }
  function ballVisible(t) { return t >= B(16, 4) && t < B(18); }
  function smear(ctx, t, t0) {
    const k = seg(t, t0 - 0.09, t0 + 0.1);
    const a = [80, 1040], b = [560, 1300];
    const p = mix(a, b, k);
    ctx.save();
    for (let i = 0; i < 6; i++) {
      const q = mix(a, b, Math.max(0, k - i * 0.05));
      ctx.globalAlpha = 0.5 - i * 0.07;
      G.line(ctx, [[q[0] - 120, q[1] - 70], [q[0], q[1]]], { lw: 26 - i * 3, color: ['#7BC043', '#FF9A1F', '#E63B2E'][i % 3], seed: 993 + i });
    }
    ctx.restore();
    Ch.pico(ctx, { x: p[0] - 40, y: p[1] + 120, s: SP, facing: 1, pose: 'fly', flap: t * 12, eyes: 'narrow', brows: 'smug', rot: 0.35, mango: t >= t0, sx: 1.25, sy: 0.85, shadow: false });
  }
  function dust(ctx, x, y, k, seed) {
    ctx.save(); ctx.globalAlpha = 0.6 * (1 - k);
    for (let i = 0; i < 5; i++) G.ellipse(ctx, x + (i - 2) * 22 * (0.5 + k), y - 10 - k * 30 - (i % 2) * 10, 14 + 20 * k, 10 + 14 * k, { fill: '#E6D3B0', lw: 2, seed: seed + i, stroke: '#B79C70' });
    ctx.restore();
  }
  function leaf(ctx, x, y, t, seed) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 5) * 0.8);
    G.poly(ctx, [[-20, 0], [0, -10], [20, 0], [0, 9]], { fill: '#6CBF6A', lw: 3, seed, step: 7 });
    ctx.restore();
  }
  function bang(ctx, x, y, seed) {
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; G.line(ctx, [[x + Math.cos(a) * 30, y + Math.sin(a) * 30], [x + Math.cos(a) * 58, y + Math.sin(a) * 58]], { lw: 5, color: '#3A2A22', seed: seed + i }); }
  }

  // ---------------- the shots (camera framings of the one world) ----------------
  const shot = (t0, cam) => ({ t0, cam });
  const C = (cx, cy, z) => () => ({ cx, cy, z });
  const SHOTS = [
    shot(0, C(300, 1240, 3.2)),                                                       // 1 hook
    shot(B(3), (t) => { const k = ss(seg(t, B(3, 3), B(4))); return { cx: lerp(300, 820, k), cy: lerp(1240, 900, k), z: lerp(3.2, 1.8, k) }; }), // 2 jab + whip-tilt
    shot(B(4), C(810, 960, 2.0)),                                                     // 3 Pico lands
    shot(B(6), C(600, 1090, 1.5)),                                                   // 4 two levels
    shot(B(7), C(640, 1150, 1.8)),                                                    // 5 hops
    shot(B(8), C(480, 1050, 1.15)),                                                    // 6 TALL pinball
    shot(B(9), C(560, 1110, 1.55)),                                                   // 7 four balls
    shot(B(11), C(600, 1110, 1.55)),                                                   // 8-9 statues
    shot(B(15), C(760, 1040, 2.2)),                                                   // 10-11 touch, silent bar
    shot(B(17), C(480, 1050, 1.15)),                                                   // 12 TALL ride
    shot(B(18), C(800, 950, 1.6)),                                                    // 13 crash heard
    shot(B(19), C(650, 1120, 1.7)),                                                   // 14 stuck
    shot(B(20), C(340, 1230, 2.6)),                                                   // 15 dizzy, mango arrives
    shot(B(21, 2), C(760, 1060, 1.8)),                                                // 16 dish rocks
    shot(B(22), C(340, 1230, 2.6)),                                                   // 17 the choice
    shot(B(23), (t) => ({ cx: lerp(400, 620, ss(seg(t, B(23, 2), B(24)))), cy: lerp(1240, 1130, ss(seg(t, B(23, 2), B(24)))), z: 1.8 })), // 18 runs up
    shot(B(24), C(680, 1080, 2.2)),                                                   // 19 the pull
    shot(B(25), C(640, 1150, 1.9)),                                                   // 20 helmet
    shot(B(26), C(480, 1050, 1.15)),                                                   // 21a TALL dish rolls
    shot(B(26, 3), C(330, 1240, 2.8)),                                                // 21b the save, hook framing
    shot(B(27), C(420, 1180, 1.8)),                                                   // 22 the bite
    shot(B(29), C(360, 1230, 2.0)),                                                   // 23 gives it back
    shot(B(31), C(300, 1290, 2.5)),                                                   // 24 CHOP
    shot(B(32), C(340, 1240, 2.1)),                                                   // 25 button
  ];
  function camAt(t) { let s = SHOTS[0]; for (const x of SHOTS) if (t >= x.t0 - 1e-6) s = x; return s.cam(t); }

  function endCard(ctx, t) {
    ctx.fillStyle = '#FFF3C9'; ctx.fillRect(0, 0, G.W, G.H);
    const k = seg(t, B(34), B(34) + 0.12), bounce = 1 + 0.12 * Math.sin(Math.PI * k) * (k < 1 ? 1 : 0);
    ctx.save(); ctx.translate(G.W / 2, 880); ctx.scale(bounce, bounce);
    G.text(ctx, 'The Last Mango', 0, 0, { size: 132, fam: 'Caveat', weight: '700', color: '#3A2A22', align: 'center', baseline: 'middle' });
    ctx.restore();
    Ch.mango(ctx, G.W / 2 + 330, 760, 0.9, 950, { glow: 0.8 });
    G.text(ctx, 'Glow Films', G.W / 2, 1110, { size: 46, fam: 'Caveat', weight: '700', color: '#B07028', align: 'center', baseline: 'middle' });
    G.ellipse(ctx, G.W / 2 - 40, 1310, 60, 16, { fill: '#9A6E42', lw: 3.5, seed: 951 });
    G.line(ctx, [[G.W / 2 + 70, 1250], [G.W / 2 + 72, 1290]], { lw: 6, color: '#6F6A5C', seed: 952 });
  }

  Studio.film({
    fadeOut: 0,
    draw(ctx, t) {
      if (t >= B(34)) { endCard(ctx, t); return; }
      const c = camAt(t), sh = shake(t);
      ctx.save(); ctx.translate(sh[0], sh[1]);
      Set.cam(ctx, c.cx, c.cy, c.z, (cx) => drawWorld(cx, t));
      ctx.restore();
      // warm overlay in the tender stretches
      const warm = (inR(t, B(20), B(23)) ? 1 : 0) + (inR(t, B(27), B(29)) ? 1 : 0);
      if (warm) { ctx.fillStyle = 'rgba(255,217,138,0.15)'; ctx.fillRect(0, 0, G.W, G.H); }
      // Glow Films mark, small, bar 3 only
      if (inR(t, B(3), B(4))) {
        const a = Math.min(seg(t, B(3), B(3) + 0.2), 1 - seg(t, B(4) - 0.25, B(4)));
        G.text(ctx, 'Glow Films', 90, 270, { size: 76, fam: 'Caveat', weight: '700', color: '#FFF8E6', alpha: a, stroke: '#7A4A14', strokeW: 9 });
      }
      // iris out on the last POP
      if (t >= Y.pop3) {
        const k = ss(seg(t, Y.pop3, B(34))), c2 = camAt(t);
        const cx = (290 - c2.cx) * c2.z + G.W / 2, cy = (GR - 60 - c2.cy) * c2.z + G.H / 2;
        const r = lerp(1400, 0, k);
        ctx.save(); ctx.fillStyle = '#1B140F'; ctx.beginPath(); ctx.rect(0, 0, G.W, G.H); ctx.arc(cx, cy, Math.max(0.1, r), 0, Math.PI * 2, true); ctx.fill('evenodd'); ctx.restore();
      }
    },
  });
  globalThis.LM = { bolaState, picoState, mangoState, dishState, camAt, SHOTS };
})();
