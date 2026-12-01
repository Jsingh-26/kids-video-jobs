// Bola the armadillo and Pico the toucan, built from G.* primitives (side view, origin at the feet).
// Every pose and expression is a parameter, driven from the score in film.js.
(function () {
  const G = globalThis.G, Ch = globalThis.Ch, C = G.C;
  const INK = '#2A1A14';
  const P = {
    shell: '#C8673E', shellDark: '#9C4A2A', shellLight: '#E08A5C', skin: '#E8B48E', skinDark: '#C98E6C',
    ear: '#F2A1A8', earIn: '#E57A88', nose: '#4A2A22',
    navy: '#1F2B5E', navyDark: '#141C42', cream: '#FFF3D6', eyeRing: '#7FD1F0',
    beakG: '#6CC04A', beakO: '#F7A12B', beakR: '#E5413A', beakTip: '#1A1A1A', foot: '#7E8CB8',
    mango: '#F7B52C', mangoBlush: '#F0712C', leaf: '#3E9B4F',
  };
  Ch.PAL = P;
  const hatchW = { color: 'rgba(80,30,10,0.18)', gap: 7 };

  // anchors: where a local point of a character lands in the caller's (world) coordinates
  function anchorer(ctx) { const M0inv = ctx.getTransform().inverse(); return (x, y) => { const p = M0inv.multiply(ctx.getTransform()).transformPoint({ x, y }); return [p.x, p.y]; }; }
  // ---------- shared face bits ----------
  function eye(ctx, ex, ey, r, kind, look, lookY, seed, ring) {
    if (ring) G.ellipse(ctx, ex, ey, r * 1.55, r * 1.55, { fill: ring, lw: 3, seed: seed + 9, amp: 0.5 });
    if (kind === 'happy') { G.line(ctx, [[ex - r, ey + r * 0.35], [ex, ey - r * 0.6], [ex + r, ey + r * 0.35]], { lw: 5, color: INK, seed }); return; }
    if (kind === 'closed') { G.line(ctx, [[ex - r, ey], [ex, ey + r * 0.45], [ex + r, ey]], { lw: 4.5, color: INK, seed }); return; }
    if (kind === 'dizzy') {
      const pts = []; for (let i = 0; i <= 28; i++) { const a = i * 0.62 + G.t * 9, rr = r * 1.15 * (i / 28); pts.push([ex + Math.cos(a) * rr, ey + Math.sin(a) * rr]); }
      G.line(ctx, pts, { lw: 3.5, color: INK, seed, step: 4 }); return;
    }
    if (kind === 'dot') { G.ellipse(ctx, ex, ey, r * 1.2, r * 1.25, { fill: '#FFFFFF', lw: 3, seed: seed + 1, amp: 0.4 }); ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(ex + look * 2, ey + lookY * 2, r * 0.16, 0, Math.PI * 2); ctx.fill(); return; }
    const big = kind === 'wide' || kind === 'sparkle' ? 1.45 : 1;
    const ry = kind === 'narrow' ? r * 0.55 : r * big;
    G.ellipse(ctx, ex, ey, r * big, ry, { fill: '#FFFFFF', lw: 3, seed: seed + 1, amp: 0.4 });
    const px = ex + look * r * 0.45 * big, py = ey + lookY * r * 0.35;
    G.ellipse(ctx, px, py, r * 0.55 * big, Math.min(ry, r * 0.62 * big), { fill: INK, lw: 0, seed: seed + 2, amp: 0.3, second: false });
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(px - r * 0.18, py - r * 0.22, r * 0.17 * big, 0, Math.PI * 2); ctx.fill();
    if (kind === 'sparkle') { ctx.beginPath(); ctx.arc(px + r * 0.2, py + r * 0.15, r * 0.1 * big, 0, Math.PI * 2); ctx.fill(); G.star(ctx, px + r * 0.05, py - r * 0.05, r * 0.16, { fill: '#FFFFFF' }); }

  }
  function brow(ctx, ex, ey, w, kind, side, seed) {
    // side: +1 = brow on the front eye; kinds: neutral | angry | sad | up | smug
    const k = { neutral: [0, 0], angry: [0.5, 6], sad: [-0.45, 2], up: [0, -14], smug: [0.25, -4] }[kind] || [0, 0];
    const a = k[0], lift = k[1];
    G.line(ctx, [[ex - w, ey - 4 + lift - a * w * side * -1], [ex + w, ey - 4 + lift + a * w * side * -1]].map(([x, y], i) => [x, y]), { lw: 6.5, color: INK, seed });
  }

  // ---------- Bola the armadillo ----------
  // o: x, y, s, sx, sy, rot, facing (+1 right), seed,
  //    ball (bool) + spin (radians) | rear (0..1 stands up on hind legs) | crouch (0..1)
  //    eyes normal|wide|happy|closed|dizzy|narrow, look, lookY, brows, mouth smile|open|o|frown|grin|grit|none,
  //    ears (0 up .. 1 droop), tail (twitch -1..1), pawsUp (0..1 front paws raised and cupped), step (walk phase),
  //    blush, leaf (a leaf on his head)
  Ch.bola = (ctx, o) => {
    const { x, y, s = 1, sx = 1, sy = 1, rot = 0, facing = 1, seed = 100, ball = false, spin = 0, rear = 0, crouch = 0,
      eyes = 'normal', look = 0, lookY = 0, brows = 'neutral', mouth = 'smile', ears = 0, tail = 0, pawsUp = 0, step = null,
      blush = 0, leaf = false, shadow = true, tailOut = true, reach = 0, clap = 0, wave = 0, cheeks = 0 } = o;
    const A = anchorer(ctx), out = {};
    ctx.save();
    ctx.translate(x, y);
    if (shadow) { ctx.fillStyle = 'rgba(30,20,10,0.22)'; ctx.beginPath(); ctx.ellipse(0, 4, (ball ? 70 : 115) * s, 12 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * facing, s * sy);
    ctx.rotate(rot * facing);
    if (ball) { out.center = A(0, -72); out.top = A(0, -144); bolaBall(ctx, spin, tail, seed, tailOut, o); ctx.restore(); return out; }

    const ph = step == null ? 0 : step * Math.PI * 2;
    const legK = (k) => (step == null ? 0 : Math.sin(ph + k * Math.PI) * 10);
    const lift = (k) => (step == null ? 0 : Math.max(0, Math.sin(ph + k * Math.PI)) * 8);
    const cy = crouch * 12;
    // back legs (always on the ground)
    for (const [lx, k, sd] of [[-62, 0, 1], [-40, 1, -1]]) {
      G.limb(ctx, [[lx, -32 + cy], [lx + legK(k), -lift(k)]], { color: P.skinDark, lw: 20, seed: seed + 3 + sd });
      G.ellipse(ctx, lx + legK(k) + 8, -4 - lift(k), 16, 7, { fill: P.skinDark, lw: 3, seed: seed + 5 + sd });
    }
    // tail
    const tw = tail;
    G.limb(ctx, [[-92, -40 + cy], [-128, -30 + cy - tw * 4], [-158, -16 + cy - tw * 18]], { color: P.shellDark, lw: 16, seed: seed + 8 });
    G.line(ctx, [[-120, -38 + cy], [-118, -24 + cy]], { lw: 3, color: INK, seed: seed + 9 });
    G.line(ctx, [[-140, -30 + cy - tw * 8], [-136, -18 + cy - tw * 8]], { lw: 3, color: INK, seed: seed + 10 });
    // everything above the hips tilts up when he rears onto his hind legs
    const hipX = -50, hipY = -30 + cy;
    ctx.save();
    ctx.translate(hipX, hipY);
    ctx.rotate(-rear * 0.85);
    ctx.translate(-hipX, -hipY);
    const drawFront = () => {
    // front legs (or raised paws)
    const fLegs = [[42, 0.5, 1], [62, 1.5, -1]];
    for (const [lx, k, sd] of fLegs) {
      if (pawsUp > 0 || rear > 0.5) {
        const up = Math.max(pawsUp, rear > 0.5 ? 0.6 : 0);
        let hx = 112 + 30 * up + reach * 44 + (sd === 1 ? -14 : 0), hy = -26 + cy - up * 22 - reach * 22 + sd * 7 + rear * 58;
        if (clap > 0) { hx = U.lerp(hx, 108, clap); hy = U.lerp(hy, -78 + cy, clap); }
        if (wave > 0 && sd === -1) { hx = lx + 30; hy = -96 + cy - 18 * Math.sin(wave * Math.PI * 2); }
        G.limb(ctx, [[lx, -38 + cy], [(lx + hx) / 2, (hy - 38 + cy) / 2 + 8], [hx, hy]], { color: P.skinDark, lw: 18, seed: seed + 12 + sd });
        G.ellipse(ctx, hx + 4, hy - 2, 12, 10, { fill: P.skin, lw: 3, seed: seed + 14 + sd });
        if (sd === -1) out.paw = A(hx + 4, hy - 8);
      } else {
        G.limb(ctx, [[lx, -32 + cy], [lx + legK(k), -lift(k)]], { color: P.skinDark, lw: 20, seed: seed + 12 + sd });
        G.ellipse(ctx, lx + legK(k) + 9, -4 - lift(k), 16, 7, { fill: P.skinDark, lw: 3, seed: seed + 14 + sd });
      }
    }
    };
    const raised = pawsUp > 0 || rear > 0.5;
    if (!raised) drawFront();
    // belly skin under the shell
    G.ellipse(ctx, 0, -38 + cy, 96, 22, { fill: P.skin, lw: 4, seed: seed + 16 });
    // shell dome with bands
    const dome = [];
    for (let i = 0; i <= 24; i++) { const a = Math.PI + (i / 24) * Math.PI; dome.push([Math.cos(a) * 104, -42 + cy + Math.sin(a) * 74]); }
    dome.push([104, -32 + cy], [-104, -32 + cy]);
    const shell = G.shape(ctx, dome, { fill: P.shell, lw: 5, seed: seed + 20, hatch: hatchW });
    ctx.save(); ctx.beginPath(); G.path(ctx, shell); ctx.clip();
    for (let b = -3; b <= 3; b++) {
      const bx = b * 26;
      G.line(ctx, [[bx - 6, -118 + cy], [bx, -78 + cy], [bx + 3, -34 + cy]], { lw: 4, color: P.shellDark, seed: seed + 22 + b, step: 10 });
      for (let d = 0; d < 3; d++) { ctx.fillStyle = P.shellLight; ctx.beginPath(); ctx.ellipse(bx + 13, -96 + cy + d * 22, 4, 6, 0, 0, Math.PI * 2); ctx.fill(); }
    }
    G.line(ctx, [[-104, -48 + cy], [0, -54 + cy], [104, -48 + cy]], { lw: 4, color: P.shellDark, seed: seed + 30, step: 12 });
    ctx.restore();
    // head
    const hx = 116, hy = -70 + cy;
    // ear (behind the head), droops when sad
    ctx.save(); ctx.translate(hx - 18, hy - 22); ctx.rotate(-0.5 + ears * 1.5 + tail * 0.05);
    G.ellipse(ctx, 0, -30, 18, 34, { fill: P.ear, lw: 4, seed: seed + 40 });
    G.ellipse(ctx, 0, -28, 9, 22, { fill: P.earIn, lw: 0, seed: seed + 41, second: false });
    ctx.restore();
    G.ellipse(ctx, hx, hy, 50, 42, { fill: P.skin, lw: 4.5, seed: seed + 42 });
    // head plate
    G.ellipse(ctx, hx - 8, hy - 28, 32, 14, { fill: P.shell, lw: 3.5, seed: seed + 43 });
    // snout
    G.poly(ctx, [[hx + 30, hy - 18], [hx + 94, hy - 2], [hx + 96, hy + 16], [hx + 34, hy + 28]], { fill: P.skin, lw: 4.5, seed: seed + 44, step: 10 });
    G.ellipse(ctx, hx + 98, hy + 7, 13, 12, { fill: P.nose, lw: 3, seed: seed + 45 });
    out.nose = A(hx + 98, hy + 7); out.head = A(hx - 6, hy - 46); out.eye = A(hx + 16, hy - 8);
    if (raised) drawFront();
    if (!out.paw) out.paw = A(hx + 40, hy + 50);
    // second ear in front
    ctx.save(); ctx.translate(hx - 4, hy - 26); ctx.rotate(-0.25 + ears * 1.4);
    G.ellipse(ctx, 0, -32, 19, 36, { fill: P.ear, lw: 4, seed: seed + 46 });
    G.ellipse(ctx, 0, -30, 10, 24, { fill: P.earIn, lw: 0, seed: seed + 47, second: false });
    ctx.restore();
    // eye, brow, mouth
    eye(ctx, hx + 16, hy - 8, 18, eyes, look, lookY, seed + 50);
    if (!['closed', 'happy', 'dizzy'].includes(eyes)) brow(ctx, hx + 16, hy - 34, 18, brows, 1, seed + 55);
    if (blush > 0) { ctx.save(); ctx.globalAlpha *= blush; ctx.fillStyle = '#F08A90'; ctx.beginPath(); ctx.ellipse(hx + 8, hy + 14, 12, 7, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    const mx = hx + 52, my = hy + 24;
    if (mouth === 'smile') G.line(ctx, [[mx - 16, my - 2], [mx - 4, my + 6], [mx + 10, my + 2]], { lw: 3.5, color: INK, seed: seed + 60 });
    else if (mouth === 'grin') { G.poly(ctx, [[mx - 22, my - 4], [mx + 14, my - 2], [mx, my + 12]], { fill: '#FFFFFF', lw: 3.5, seed: seed + 61, step: 6 }); }
    else if (mouth === 'frown') G.line(ctx, [[mx - 16, my + 6], [mx - 4, my - 1], [mx + 10, my + 5]], { lw: 3.5, color: INK, seed: seed + 62 });
    else if (mouth === 'grit') { G.rrect(ctx, mx - 18, my - 4, 30, 12, 4, { fill: '#FFFFFF', lw: 3, seed: seed + 63 }); G.line(ctx, [[mx - 18, my + 2], [mx + 12, my + 2]], { lw: 2, color: INK, seed: seed + 64 }); }
    else if (mouth === 'open' || mouth === 'o') {
      const r = mouth === 'o' ? 8 : 13;
      G.ellipse(ctx, mx - 4, my + 4, r, r * 1.1, { fill: '#5A2020', lw: 3, seed: seed + 65 });
    }
    if (cheeks > 0) G.ellipse(ctx, hx + 30, hy + 18, 20 * cheeks, 16 * cheeks, { fill: P.skin, lw: 3.5, seed: seed + 68 });
    if (leaf) {
      ctx.save(); ctx.translate(hx - 10, hy - 34); ctx.rotate(-0.4);
      G.poly(ctx, [[-26, 0], [0, -14], [26, 0], [0, 12]], { fill: P.leaf, lw: 3.5, seed: seed + 70, step: 8 });
      G.line(ctx, [[-22, 0], [22, 0]], { lw: 2.5, color: '#21542B', seed: seed + 71 });
      ctx.restore();
    }
    ctx.restore(); // rear tilt
    ctx.restore();
    return out;
  };

  function bolaBall(ctx, spin, tail, seed, tailOut, o) {
    const R = 72, cy = -R;
    ctx.save(); ctx.translate(0, cy); ctx.rotate(spin);
    // tail tip sticking out (rolls with the ball)
    if (tailOut) G.limb(ctx, [[-R + 6, 10], [-R - 22, 18 - tail * 10], [-R - 40, 8 - tail * 22]], { color: P.shellDark, lw: 14, seed: seed + 80 });
    const body = G.ellipse(ctx, 0, 0, R, R, { fill: P.shell, lw: 5, seed: seed + 81, hatch: hatchW });
    ctx.save(); ctx.beginPath(); G.path(ctx, body); ctx.clip();
    for (let b = -3; b <= 3; b++) {
      const bx = b * 24;
      G.line(ctx, [[bx - 10, -R], [bx + 4, 0], [bx - 10, R]], { lw: 4, color: P.shellDark, seed: seed + 82 + b, step: 12 });
      for (let d = -2; d <= 2; d++) { ctx.fillStyle = P.shellLight; ctx.beginPath(); ctx.ellipse(bx + 12, d * 22, 4, 6, 0, 0, Math.PI * 2); ctx.fill(); }
    }
    ctx.restore();
    // a curl line where head meets tail
    G.line(ctx, [[R * 0.2, R * 0.55], [R * 0.55, R * 0.35], [R * 0.62, -R * 0.05]], { lw: 3.5, color: P.shellDark, seed: seed + 90 });
    // peeking eye (only when asked: peek 0..1)
    if (o.peek) {
      ctx.save(); ctx.rotate(-spin);
      G.ellipse(ctx, R * 0.35, R * 0.1, 22 * o.peek, 14 * o.peek, { fill: P.skin, lw: 3, seed: seed + 92 });
      eye(ctx, R * 0.36, R * 0.1, 9 * o.peek, o.eyes || 'normal', o.look || 0, o.lookY || 0, seed + 93);
      if (o.peekGrin) G.line(ctx, [[R * 0.2, R * 0.38], [R * 0.38, R * 0.48], [R * 0.58, R * 0.34]], { lw: 4, color: INK, seed: seed + 95 });
      if (o.sweat) G.poly(ctx, [[-R * 0.3, -R * 0.62], [-R * 0.22, -R * 0.4], [-R * 0.38, -R * 0.4]], { fill: '#9ED8F5', lw: 2.5, seed: seed + 96, step: 5 });
      ctx.restore();
    }
    ctx.restore();
  }

  // ---------- Pico the toucan ----------
  // o: x, y, s, sx, sy, rot, facing, seed, pose stand|fly|lie (on his back), tip (0..1 tipped forward onto the beak),
  //    headRot (radians, + = beak up), beakOpen (0..1), eyes, look, lookY, brows, wings (0 folded .. 1 spread), flap (phase),
  //    wingsHug (0..1 wings wrapped forward), mango (draw a mango held in the beak tip), legsKick (phase while stuck)
  Ch.pico = (ctx, o) => {
    const { x, y, s = 1, sx = 1, sy = 1, rot = 0, facing = 1, seed = 300, pose = 'stand', tip = 0, headRot = 0, beakOpen = 0,
      eyes = 'normal', look = 0, lookY = 0, brows = 'neutral', wings = 0, flap = 0, wingsHug = 0, mango = false, legsKick = null,
      shadow = true, chestPuff = 0, lean = 0, neck = 0, beakStretch = 1, wingUp = 0, cheeks = 0, stretchBody = 1 } = o;
    const A = anchorer(ctx), out = {};
    ctx.save();
    ctx.translate(x, y);
    if (shadow && pose !== 'fly') { ctx.fillStyle = 'rgba(20,20,40,0.22)'; ctx.beginPath(); ctx.ellipse(0, 4, 70 * s, 10 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * facing, s * sy);
    // tip forward around the toes, so the beak lands on the ground
    ctx.rotate(rot + lean);
    if (tip > 0) {
      const a1 = Math.min(tip / 0.5, 1) * 0.70, a2 = Math.max(0, (tip - 0.5) / 0.5) * 0.62;
      const P1x = 200 * Math.cos(0.70) + 168 * Math.sin(0.70), P1y = 200 * Math.sin(0.70) - 168 * Math.cos(0.70);
      if (a2 > 0) { ctx.translate(P1x, P1y); ctx.rotate(a2); ctx.translate(-P1x, -P1y); }
      ctx.rotate(a1);
    }
    out.feet = A(0, 0);
    ctx.scale(1, stretchBody);
    // legs
    if (pose !== 'fly') {
      for (const [lx, k] of [[-10, 0], [10, 1]]) {
        const kick = legsKick == null ? 0 : Math.sin(legsKick * Math.PI * 2 + k * Math.PI) * 16;
        G.line(ctx, [[lx, -44], [lx + kick * 0.5, -18], [lx + kick, 0]], { lw: 6, color: P.foot, seed: seed + 1 + k });
        G.line(ctx, [[lx + kick - 10, 0], [lx + kick + 14, 0]], { lw: 6, color: P.foot, seed: seed + 3 + k });
      }
    } else {
      G.line(ctx, [[-14, -46], [-34, -30]], { lw: 6, color: P.foot, seed: seed + 1 });
    }
    // tail
    G.poly(ctx, [[-30, -66], [-92, -18], [-80, -6], [-20, -52]], { fill: P.navyDark, lw: 4, seed: seed + 5, step: 10 });
    out.tail = A(-84, -14); out.chest = A(30, -110);
    // far wing (only when spread)
    const flapA = pose === 'fly' ? Math.sin(flap * Math.PI * 2) * 0.9 : 0;
    if (wings > 0 || pose === 'fly') wing(ctx, -8, -112, Math.max(wings, pose === 'fly' ? 1 : 0), flapA, seed + 6, true);
    // body
    const bodyPts = [];
    for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2; bodyPts.push([Math.cos(a) * 46 * (1 + chestPuff * 0.1), -100 + Math.sin(a) * 64 + (Math.sin(a) > 0 ? Math.sin(a) * 4 : 0)]); }
    const body = G.shape(ctx, bodyPts, { fill: P.navy, lw: 5, seed: seed + 8 });
    ctx.save(); ctx.beginPath(); G.path(ctx, body); ctx.clip();
    G.ellipse(ctx, 34, -118, 34, 44, { fill: P.cream, lw: 0, seed: seed + 9, second: false });
    G.ellipse(ctx, 18, -54, 30, 14, { fill: '#E24B3B', lw: 0, seed: seed + 10, second: false });
    ctx.restore();
    // near wing
    if (wingsHug > 0) {
      ctx.save(); ctx.translate(-6, -100); ctx.rotate(-0.9 * wingsHug);
      G.ellipse(ctx, 20 + wingsHug * 26, 0, 34, 52, { fill: P.navyDark, lw: 4, seed: seed + 12 });
      ctx.restore();
    } else if (wingUp > 0) {
      ctx.save(); ctx.translate(-2, -118); ctx.rotate(-2.4 * wingUp);
      G.poly(ctx, [[0, -12], [56, -18], [92, 0], [56, 16], [0, 12]], { fill: P.navyDark, lw: 4, seed: seed + 13, step: 10 });
      ctx.restore();
    } else wing(ctx, -6, -104, wings, flapA, seed + 13, false, pose === 'fly');
    // head + beak, rotating about the neck
    ctx.save();
    ctx.translate(14 + neck, -150 - neck * 0.3);
    if (neck > 0) G.limb(ctx, [[-neck, neck * 0.3], [0, 0]], { color: P.navy, lw: 40, seed: seed + 19 });
    ctx.rotate(-headRot);
    out.head = A(6, -16);
    G.ellipse(ctx, 6, -16, 36, 34, { fill: P.navy, lw: 5, seed: seed + 20 });
    G.ellipse(ctx, 22, -4, 20, 18, { fill: P.cream, lw: 0, seed: seed + 21, second: false });
    ctx.save(); ctx.translate(30, -18); ctx.scale(beakStretch, 1); ctx.translate(-30, 18);
    beak(ctx, 30, -18, beakOpen, seed + 30, mango);
    out.beakTip = A(30 + 150, -14); out.beakMid = A(30 + 80, -30);
    ctx.restore();
    if (cheeks > 0) G.ellipse(ctx, 26, 4, 18 * cheeks, 14 * cheeks, { fill: P.navy, lw: 3.5, seed: seed + 22 });
    eye(ctx, 8, -24, 12, eyes, look, lookY, seed + 40, P.eyeRing);
    if (!['closed', 'happy', 'dizzy'].includes(eyes)) brow(ctx, 8, -50, 15, brows, 1, seed + 45);
    ctx.restore();
    ctx.restore();
    return out;
  };

  function wing(ctx, wx, wy, spread, flapA, seed, far, flying) {
    ctx.save(); ctx.translate(wx, wy);
    const a = -spread * 1.6 - flapA * (flying ? 1 : 0) + (far ? -0.25 : 0);
    ctx.rotate(a);
    const pts = [[0, -10], [34, -4], [40, 36], [18, 66], [-8, 40]];
    G.poly(ctx, spread > 0.2 || flying ? [[0, -14], [60, -26], [104, -4], [84, 16], [40, 20], [0, 14]] : pts,
      { fill: far ? '#18214A' : P.navyDark, lw: 4, seed, step: 10 });
    ctx.restore();
  }

  function beak(ctx, bx, by, open, seed, mango) {
    // lower mandible (hinged at bx, by + 8)
    ctx.save(); ctx.translate(bx, by + 10); ctx.rotate(open * 0.45);
    G.poly(ctx, [[0, -2], [118, -4], [132, 2], [96, 10], [0, 12]], { fill: P.beakO, lw: 4, seed: seed + 1, step: 10 });
    ctx.restore();
    // upper mandible: huge banana curve
    ctx.save(); ctx.translate(bx, by); ctx.rotate(-open * 0.18);
    const up = [[0, -24], [40, -34], [96, -30], [140, -14], [156, 4], [142, 8], [90, 8], [0, 10]];
    const sh = G.poly(ctx, up, { fill: P.beakG, lw: 5, seed: seed + 2, step: 10 });
    ctx.save(); ctx.beginPath(); G.path(ctx, sh); ctx.clip();
    ctx.fillStyle = P.beakO; ctx.fillRect(46, -40, 70, 60);
    ctx.fillStyle = P.beakR; ctx.beginPath(); ctx.moveTo(0, -40); ctx.lineTo(160, -40); ctx.lineTo(160, -20); ctx.quadraticCurveTo(80, -24, 0, -22); ctx.fill();
    ctx.fillStyle = P.beakTip; ctx.fillRect(128, -40, 40, 60);
    ctx.restore();
    G.shape(ctx, sh, { lw: 5, seed: seed + 2, amp: 0 });
    G.ellipse(ctx, 16, -10, 3, 2, { fill: INK, lw: 0, seed: seed + 3, second: false });
    if (mango) Ch.mango(ctx, 128, 16, 0.7, seed + 9);
    ctx.restore();
  }

  // the mango (origin at its centre)
  Ch.mango = (ctx, x, y, s = 1, seed = 900, o = {}) => {
    const { rot = 0, ripe = 1, glow = 0, half = 0, squash = 0 } = o;
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(rot);
    if (glow > 0) { ctx.save(); ctx.globalAlpha = glow * 0.5; const g = ctx.createRadialGradient(0, 0, 10, 0, 0, 120); g.addColorStop(0, 'rgba(255,220,120,0.9)'); g.addColorStop(1, 'rgba(255,220,120,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 120, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    ctx.scale(1 + squash, 1 - squash);
    const col = ripe >= 1 ? '#FFC21A' : ripe > 0.5 ? '#D7C83A' : '#8DBB45';
    if (half > 0) {
      for (const sd of [-1, 1]) {
        ctx.save(); ctx.translate(sd * half * 34, 6); ctx.rotate(sd * half * 0.5);
        G.poly(ctx, sd < 0 ? [[-2, -40], [-30, -14], [-32, 20], [-14, 40], [-2, 40]] : [[2, -40], [30, -16], [34, 14], [14, 38], [2, 40]], { fill: '#FFC21A', lw: 4, seed: seed + 10 + sd, step: 9 });
        ctx.restore();
      }
      G.ellipse(ctx, 0, 6, 12, 24, { fill: '#F3E4B0', lw: 3.5, seed: seed + 13 });
      ctx.restore(); return;
    }
    G.line(ctx, [[-4, -40], [2, -56]], { lw: 5, color: '#5B3A1E', seed: seed + 1 });
    G.poly(ctx, [[2, -50], [30, -66], [40, -54], [10, -46]], { fill: P.leaf, lw: 3, seed: seed + 2, step: 8 });
    G.poly(ctx, [[-30, -10], [-18, -38], [8, -42], [32, -20], [34, 12], [14, 38], [-14, 40], [-32, 20]], { fill: col, lw: 4.5, seed: seed + 3, step: 9 });
    if (ripe >= 1) { ctx.save(); ctx.globalAlpha = 0.55; ctx.fillStyle = '#FF7A1A'; ctx.beginPath(); ctx.ellipse(-14, -12, 14, 16, 0.4, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.ellipse(12, -22, 5, 9, 0.5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  };
})();
