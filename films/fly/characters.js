// EGG! (Bola and Pico): the two characters, drawn from G.* primitives in the clean, cute Giffy style
// (thick dark outlines, flat warm colours, huge glossy eyes with two highlights, blush). Cute only:
// no teeth, no anger, no spiral eyes. Both face right by default (o.face = -1 flips), origin at the feet.
//
// Bola, the armadillo: one shell that is a PERFECT BALL (radius R, the same as the carved stone ball) when
// everything is tucked in. Legs, head and tail come out from under the shell one by one (each 0..1), and
// `dome` relaxes the ball into a standing dome. The shell's bands are drawn as meridians of a sphere so a
// roll (o.roll) turns them, and a ball reads as a ball.
// Pico, the toucan: an upright egg-shaped navy body, cream bib, a round head turned three-quarters to us
// with two big eyes inside a lime face patch, a crest that shoots up with surprise, and the huge beak
// (lime base, orange middle, red tip) whose lower half opens. o.rot tips the whole bird about o.pivot.
(function () {
  const G = globalThis.G, Ch = globalThis.Ch;
  const INK = '#22150F';
  G.setStyle('paper', { amp: 0.35, second: false, hatch: false, post: { paper: 0, grain: 0.012, vignette: 0.08 } });
  const OL = 6;
  const lerp = (a, b, k) => a + (b - a) * k;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  function anchorer(ctx) { const M0inv = ctx.getTransform().inverse(); return (x, y) => { const p = M0inv.multiply(ctx.getTransform()).transformPoint({ x, y }); return [p.x, p.y]; }; }

  // ---------- shared cute eye (Giffy's, scaled) ----------
  function eyeOne(ctx, ex, ey, sd, o, seed, sc, lidCol) {
    const eyes = (sd > 0 && o.eyes2) ? o.eyes2 : (o.eyes ?? 'normal'), lid = (sd > 0 && o.lid2 != null) ? o.lid2 : (o.lid ?? 1);
    const look = o.look ?? 0, lookY = o.lookY ?? 0;
    const rx = 36 * sc, ry = 42 * sc;
    const lw = Math.max(3.5, 5 * sc);
    if (eyes === 'closed') { G.line(ctx, [[ex - 26 * sc, ey - 2 * sc], [ex, ey + 12 * sc], [ex + 26 * sc, ey - 2 * sc]], { lw, color: INK, seed }); return; }
    if (eyes === 'happy') { G.line(ctx, [[ex - 26 * sc, ey + 8 * sc], [ex, ey - 12 * sc], [ex + 26 * sc, ey + 8 * sc]], { lw, color: INK, seed }); return; }
    if (eyes === 'squeeze') { G.line(ctx, [[ex - 24 * sc, ey - 12 * sc], [ex + 6 * sc, ey], [ex - 24 * sc, ey + 12 * sc]].map((p) => [ex + (p[0] - ex) * sd * -1, p[1]]), { lw, color: INK, seed }); return; }
    // the funny face is big eyes: 'wide' bigger, 'pop' huge with tiny pupils, 'pin' tiny pupils
    const big = eyes === 'pop' ? 1.5 : eyes === 'wide' || eyes === 'pin' ? 1.18 : 1;
    G.ellipse(ctx, ex, ey, rx * big, ry * big, { fill: '#FFFFFF', lw, seed: seed + 2, amp: 0.2, stroke: INK });
    const pin = eyes === 'pin';
    const ir = (pin ? 10 : eyes === 'pop' ? 11 : eyes === 'wide' ? 25 : 29) * sc;
    const px = ex + look * (rx * big - ir - 3) * 0.9, py = ey + lookY * (ry * big - ir * 1.15 - 3) * 0.9;
    ctx.save(); ctx.beginPath(); ctx.ellipse(ex, ey, Math.max(1, rx * big - 2), Math.max(1, ry * big - 2), 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, px, py, ir, ir * 1.14, { fill: INK, lw: 0, seed: seed + 4, amp: 0.1 });
    if (!pin) {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(px - ir * 0.38, py - ir * 0.42, ir * 0.36, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + ir * 0.34, py + ir * 0.38, ir * 0.16, 0, Math.PI * 2); ctx.fill();
    }
    if (lid < 0.98) {
      const top = ey - ry * big - 4, yl = lerp(ey + ry * big, top, lid);
      ctx.fillStyle = lidCol; ctx.fillRect(ex - 60 * sc, top - 10, 120 * sc, yl - top + 10);
      ctx.restore();
      G.line(ctx, [[ex - rx * big, yl + 4 * sc], [ex, yl - 3 * sc], [ex + rx * big, yl + 4 * sc]], { lw, color: INK, seed: seed + 5 });
    } else ctx.restore();
    // two lashes on the outer corner
    G.line(ctx, [[ex + sd * rx * 0.7 * big, ey - ry * 0.75 * big], [ex + sd * rx * 1.12 * big, ey - ry * 1.02 * big]], { lw: lw * 0.85, color: INK, seed: seed + 6 });
    G.line(ctx, [[ex + sd * rx * 0.92 * big, ey - ry * 0.45 * big], [ex + sd * rx * 1.32 * big, ey - ry * 0.62 * big]], { lw: lw * 0.85, color: INK, seed: seed + 7 });
  }
  function brows(ctx, x0, x1, y, br, sc, seed) {
    if (!br || br === 'none') return;
    const lift = ({ neutral: 0, up: -14, high: -26, sad: -4 }[br] ?? 0) * sc, tilt = ({ sad: -8 }[br] ?? 0) * sc;
    for (const [x, sd] of [[x0, -1], [x1, 1]]) G.line(ctx, [[x - 18 * sc, y + lift - sd * tilt * 0], [x + 18 * sc, y + lift - 4 * sc]].map((p, i) => [p[0], p[1] + (i === 0 ? -sd * tilt : sd * tilt)]), { lw: 6 * sc + 1, color: INK, seed: seed + sd });
  }
  // a cute mouth (no teeth): smile, bigsmile (open, pink tongue), o, wobble, puff, giggle
  function mouth(ctx, mx, mY, m, sc, seed) {
    const lw = Math.max(3.5, 5 * sc);
    if (m === 'smile') G.line(ctx, [[mx - 18 * sc, mY - 3 * sc], [mx, mY + 8 * sc], [mx + 18 * sc, mY - 3 * sc]], { lw, color: INK, seed });
    else if (m === 'bigsmile' || m === 'giggle') {
      const k = m === 'giggle' ? 0.6 + 0.4 * Math.abs(Math.sin(G.t * 18)) : 1;
      G.shape(ctx, [[mx - 20 * sc, mY - 5 * sc], [mx + 20 * sc, mY - 5 * sc], [mx + 12 * sc, mY + 9 * sc * k], [mx, mY + 14 * sc * k], [mx - 12 * sc, mY + 9 * sc * k]], { fill: '#8E2A22', lw: lw * 0.9, seed, stroke: INK });
      G.ellipse(ctx, mx, mY + 8 * sc * k, 9 * sc, 4.5 * sc * k, { fill: '#FF7F8F', lw: 0, seed: seed + 1 });
    } else if (m === 'o' || m === 'oo') { const r = (m === 'oo' ? 14 : 9) * sc; G.ellipse(ctx, mx, mY + 3 * sc, r, r * 1.15, { fill: '#8E2A22', lw: lw * 0.9, seed, stroke: INK }); if (r > 9) G.ellipse(ctx, mx, mY + 3 * sc + r * 0.55, r * 0.6, r * 0.35, { fill: '#FF7F8F', lw: 0, seed: seed + 1 }); }
    else if (m === 'wobble') G.line(ctx, [[mx - 16 * sc, mY + 3 * sc], [mx - 8 * sc, mY - 1 * sc], [mx, mY + 3 * sc], [mx + 8 * sc, mY - 1 * sc], [mx + 16 * sc, mY + 3 * sc]], { lw, color: INK, seed, step: 5 });
    else if (m === 'puff') G.line(ctx, [[mx - 9 * sc, mY], [mx, mY + 5 * sc], [mx + 9 * sc, mY]], { lw, color: INK, seed });
    else if (m === 'sleep') G.line(ctx, [[mx - 8 * sc, mY + 2 * sc], [mx + 8 * sc, mY + 2 * sc]], { lw, color: INK, seed });
  }

  // =====================================================================================
  // BOLA the armadillo
  // =====================================================================================
  const BP = { shell: '#DC7A40', shellLt: '#F29D63', band: '#A9501F', face: '#F6CDA0', cap: '#DC7A40', ear: '#E9905A', earIn: '#FF9FAE', nose: '#FF8FA6', leg: '#C9693A', claw: '#5A2E1A', belly: '#FBE3C2', cheek: '#FF8FA0', lid: '#F6CDA0' };
  Ch.BPAL = BP;
  const R = 110, LL = 40;   // ball radius (the stone ball is the same), leg length
  Ch.BOLA_R = R;
  function bolaGeom(o) {
    const legs = o.legs || [0, 0, 0, 0], lm = Math.max(...legs.map((v, i) => v * (i < 2 ? 1 : 1)));
    const dome = o.dome ?? 0, sx = o.sx ?? 1, sy = o.sy ?? 1;
    const rx = R * lerp(1, 1.16, dome) * sx, ry = R * lerp(1, 0.86, dome) * sy;
    const lift = LL * (o.stand ?? lm) * lerp(1, 0.7, dome);
    const cy = -lift - ry;
    return { rx, ry, cx: 0, cy, lift, dome };
  }
  function bolaHead(ctx, o, g, seed, A, out) {
    const h = o.head ?? 0;
    if (h <= 0.01) return;
    // head centre slides out from inside the shell's front rim
    const k = cl(h);
    const hx0 = g.rx * 0.3, hy0 = g.cy + g.ry * 0.2, hx1 = g.rx * 0.92 + 44, hy1 = g.cy + g.ry * lerp(0.12, 0.3, g.dome) - 6;
    const hx = lerp(hx0, hx1, k), hy = lerp(hy0, hy1, k) + (o.headDy ?? 0);
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(o.headRot ?? 0); ctx.scale(1.32, 1.32);
    const sc = 0.62;
    // ears (behind the head): big pink ears, shoot up with surprise
    const eu = o.earsUp ?? 0, eo = cl((k - 0.55) / 0.35);
    if (eo > 0) for (const [ex, sd] of [[-14, -1], [20, 1]]) {
      ctx.save(); ctx.translate(ex, -40); ctx.rotate(sd * 0.3 - 0.3 + eu * 0.22 * -sd * 0.5 + Math.sin(G.t * 2.4 + sd) * 0.03 + (o.earJig ?? 0) * 0.3 * Math.sin(G.t * 30 + sd) + (o.earFlap ?? 0) * 0.95 * sd * Math.sin(G.t * (o.earFlapF ?? 26)) + (o.earsOut ?? 0) * sd * 1.15 - (o.earsBack ?? 0) * (sd > 0 ? 1.75 : 1.2));
      ctx.scale(eo * (o.earS ?? 1) ** 0.5, eo * (1 + 0.25 * eu) * (o.earS ?? 1));
      G.ellipse(ctx, 0, -30, 22, 40, { fill: BP.ear, lw: OL, seed: seed + 1 + sd, stroke: INK });
      G.ellipse(ctx, 0, -28, 12, 28, { fill: BP.earIn, lw: 0, seed: seed + 3 + sd });
      ctx.restore();
    }
    out.ear = A(20, -60);
    // the head: tan face with a terracotta cap (the head shield)
    G.ellipse(ctx, 0, 0, 58, 52, { fill: BP.face, lw: OL, seed: seed + 5, stroke: INK });
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 56, 50, 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, -10, -50, 62, 30, { fill: BP.cap, lw: 4.5, seed: seed + 6, stroke: INK });
    ctx.restore();
    // snout: a tapered pink-tipped nose that reaches forward, sniffs (o.sniff)
    const sn = cl((k - 0.0) / 0.4), sl = 64 * sn * (1 + 0.08 * (o.sniff ?? 0) * Math.sin(G.t * 40));
    if (sn > 0.02) {
      const a = (o.snoutAng ?? 0.12), x0 = 34, y0 = 12, x1 = x0 + Math.cos(a) * sl, y1 = y0 + Math.sin(a) * sl;
      G.limb(ctx, [[x0, y0], [lerp(x0, x1, 0.6), lerp(y0, y1, 0.6) - 3], [x1, y1]], { color: BP.face, lw: 30, ink: INK, outline: 5, seed: seed + 7 });
      ctx.save(); ctx.translate(x1 + 4, y1); ctx.rotate(a);
      G.ellipse(ctx, 0, 0, 15, 13, { fill: BP.nose, lw: 5, seed: seed + 8, stroke: INK });
      G.ellipse(ctx, 6, -2, 3, 4, { fill: INK, lw: 0, seed: seed + 9 });
      ctx.restore();
      out.nose = A(x1 + 10, y1);
    }
    // eyes, brows, blush, mouth (eyes only once the head is far enough out)
    if (k > 0.45) {
      const ek = cl((k - 0.45) / 0.25);
      ctx.save(); ctx.globalAlpha *= ek;
      const lidCol = BP.face;
      eyeOne(ctx, -16, -10, -1, o, seed + 30, sc, lidCol);
      eyeOne(ctx, 24, -12, 1, o, seed + 40, sc * 0.92, lidCol);
      brows(ctx, -16, 24, -44, o.brows, 0.62, seed + 50);
      const fl = o.flush ?? 0; ctx.save(); ctx.globalAlpha *= Math.min(0.95, 0.55 + 0.4 * fl); for (const [bx, by] of [[-38, 18], [36, 16]]) G.ellipse(ctx, bx, by, 13 + 6 * fl, 8 + 4 * fl, { fill: BP.cheek, lw: 0, seed: seed + 60 + bx }); ctx.restore();
      mouth(ctx, 26, 32, o.mouth ?? 'smile', 0.7, seed + 70);
      ctx.restore();
    }
    out.head = A(0, 0); out.headTop = A(-6, -52); out.eye = A(4, -10);
    ctx.restore();
  }
  function bolaLeg(ctx, o, g, i, seed) {
    const v = (o.legs || [0, 0, 0, 0])[i];
    if (v <= 0.01) return;
    const lx = [-0.62, -0.26, 0.26, 0.62][i] * g.rx;
    const top = [lx, g.cy + g.ry * 0.62];
    const w = o.walk;
    let fx = lx * 1.04, fy = 0, lift = 0;
    if (w != null) { const ph = w * Math.PI * 2 + (i % 2 ? Math.PI : 0) + (i > 1 ? 0.4 : 0); fx += Math.sin(ph) * 16; lift = Math.max(0, -Math.cos(ph)) * 12; }
    if (o.pedal) { const ph = G.t * 22 + i * 1.7; fx += Math.sin(ph) * 14; lift = 10 + Math.cos(ph) * 10; }
    // standing: the foot is on the ground; tucked ball (stand 0): the legs stick out sideways, splayed
    const st = o.stand ?? 1, sg = lx < 0 ? -1 : 1;
    const ls = o.legsSpread ?? 0, down = [fx, fy - lift], splay = [top[0] + sg * (52 + 50 * ls), top[1] + 8 - 46 * ls];
    let full = [lerp(splay[0], down[0], st), lerp(splay[1], down[1], st)];
    if (o.legsAir) full = [top[0] + sg * 6, top[1] + LL * 1.05];
    const ft = [lerp(top[0], full[0], v), lerp(top[1], full[1], v)];
    G.limb(ctx, [top, ft], { color: BP.leg, lw: 30, ink: INK, outline: 5, seed: seed + i });
    G.ellipse(ctx, ft[0] + 6, ft[1] - 4, 20, 10, { fill: BP.leg, lw: 5, seed: seed + 40 + i, stroke: INK });
    // little dark claws
    for (let c = -1; c <= 1; c++) G.ellipse(ctx, ft[0] + 8 + c * 7, ft[1] + 3, 4, 3.5, { fill: BP.claw, lw: 0, seed: seed + 10 + i * 3 + c });
    return ft;
  }
  // the band pattern Bola and the stone ball share: four bands across the middle, a rim plate at each end
  Ch.ballBands = (ctx, col, seed, lw) => {
    for (const x of [-42, -14, 14, 42]) {
      const pts = []; for (let j = 0; j <= 14; j++) { const v = -1 + (2 * j) / 14; const r = Math.sqrt(Math.max(0, 1 - v * v)); pts.push([x * (0.55 + 0.45 * r), v * (R - 2)]); }
      G.line(ctx, pts, { lw, color: col, seed: seed + 50 + x, amp: 0.3, step: 14 });
    }
    for (const sd of [-1, 1]) { const pts = []; for (let j = 0; j <= 14; j++) { const v = -0.82 + (1.64 * j) / 14; pts.push([sd * (R * 0.78) * Math.sqrt(1 - v * v * 0.55) , v * R * 0.92]); } G.line(ctx, pts, { lw: lw * 0.8, color: col, seed: seed + 60 + sd, amp: 0.3, step: 14 }); }
  };
  Ch.bola = (ctx, o) => {
    const A = anchorer(ctx), out = {};
    const seed = o.seed ?? 3100;
    ctx.save();
    ctx.translate(o.x ?? 0, o.y ?? 0);
    const g0 = bolaGeom(o);
    if (o.shadow !== false && !o.noShadow) { ctx.save(); ctx.globalAlpha = 0.18 * (o.shadowA ?? 1); G.ellipse(ctx, 0, 0 - (o.air ?? 0) * -1 + (o.shadowDy ?? 0), g0.rx * 0.95 * (o.shadowS ?? 1), 16 * (o.shadowS ?? 1), { fill: '#3A2A10', lw: 0, seed: seed + 99 }); ctx.restore(); }
    ctx.scale(o.face ?? 1, 1);
    if (o.rotAll) { ctx.translate(0, g0.cy); ctx.rotate(o.rotAll); ctx.translate(0, -g0.cy); }
    const g = g0;
    // tail (behind): a short tapered tail out of the back
    const tl = o.tail ?? 0;
    const tUp = o.tailUp ?? 0, tTip = [-g.rx * 0.8 - 52 * tl, g.cy + g.ry * 0.7 + 12 * tl + 4 * Math.sin(G.t * 6) * (o.tailWag ?? 0) - tUp * 70];
    if (tl > 0.02) G.limb(ctx, [[-g.rx * 0.8, g.cy + g.ry * 0.5], [-g.rx * 0.8 - 30 * tl, g.cy + g.ry * 0.62 + 6 - tUp * 30], tTip], { color: BP.leg, lw: 16, ink: INK, outline: 5, seed: seed + 80 });
    out.tailTip = A(tTip[0], tTip[1]);
    // back legs then front legs, head, all behind the shell
    for (const i of [0, 2]) bolaLeg(ctx, o, g, i, seed + 20);
    for (const i of [1, 3]) { const ft = bolaLeg(ctx, o, g, i, seed + 30); if (i === 3 && ft) out.paw = A(ft[0], ft[1]); }
    if (!o.headFront) bolaHead(ctx, o, g, seed + 200, A, out);
    // belly peek when standing
    if (g.dome > 0.2) G.ellipse(ctx, g.rx * 0.2, g.cy + g.ry * 0.72, g.rx * 0.62, g.ry * 0.28 * g.dome, { fill: BP.belly, lw: 5, seed: seed + 40, stroke: INK });
    // the shell
    G.ellipse(ctx, 0, g.cy, g.rx, g.ry, { fill: BP.shell, lw: OL, seed: seed + 41, stroke: INK });
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, g.cy, g.rx - 3, g.ry - 3, 0, 0, Math.PI * 2); ctx.clip();
    // soft highlight, top-left
    ctx.globalAlpha = 0.55; G.ellipse(ctx, -g.rx * 0.32, g.cy - g.ry * 0.48, g.rx * 0.42, g.ry * 0.24, { fill: BP.shellLt, lw: 0, seed: seed + 42 }); ctx.globalAlpha = 1;
    // the pattern: a belt of bands across the middle, scale plates front and back. A roll turns it (2D).
    const roll = o.roll ?? 0;
    ctx.translate(0, g.cy); ctx.rotate(roll); ctx.scale(g.rx / R, g.ry / R);
    Ch.ballBands(ctx, BP.band, seed, 5.5);
    ctx.restore();
    // re-stroke the rim so it is clean
    G.ellipse(ctx, 0, g.cy, g.rx, g.ry, { lw: OL, seed: seed + 41, stroke: INK });
    if (o.headFront) bolaHead(ctx, o, g, seed + 200, A, out);
    out.center = A(0, g.cy); out.top = A(0, g.cy - g.ry); out.bottom = A(0, g.cy + g.ry); out.front = A(g.rx, g.cy); out.back = A(-g.rx, g.cy);
    out.feet = A(0, 0);
    ctx.restore();
    return out;
  };

  // the carved stone ball (same size as a curled Bola): grey, with a carved sun ring, a crack and moss
  Ch.stoneBall = (ctx, o) => {
    const x = o.x, y = o.y, r = (o.r ?? R);
    const seed = o.seed ?? 3500;
    ctx.save(); ctx.globalAlpha = 0.18; G.ellipse(ctx, x, y + 2, r * 0.95, 16, { fill: '#3A2A10', lw: 0, seed: seed + 9 }); ctx.restore();
    ctx.save(); ctx.translate(x, y - r); ctx.rotate(o.rot ?? 0);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#B9B2A2', lw: OL, seed, stroke: INK });
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, r - 3, r - 3, 0, 0, Math.PI * 2); ctx.clip();
    ctx.globalAlpha = 0.5; G.ellipse(ctx, -r * 0.32, -r * 0.48, r * 0.42, r * 0.24, { fill: '#D9D3C4', lw: 0, seed: seed + 1 }); ctx.globalAlpha = 1;
    ctx.save(); ctx.scale(r / R, r / R); Ch.ballBands(ctx, '#857E6E', seed, 5); ctx.restore();
    for (const [cx, cy] of [[-40, 30], [50, -20], [20, 60]]) G.ellipse(ctx, cx, cy, 6, 4, { fill: '#9C9585', lw: 0, seed: seed + 30 + cx });
    // moss on top
    G.shape(ctx, [[-r * 0.7, -r * 0.62], [-r * 0.35, -r * 0.95], [r * 0.15, -r * 1.02], [r * 0.55, -r * 0.82], [r * 0.3, -r * 0.7], [-r * 0.1, -r * 0.78], [-r * 0.45, -r * 0.6]], { fill: '#7FBF4D', lw: 0, seed: seed + 13 });
    ctx.restore();
    G.ellipse(ctx, 0, 0, r, r, { lw: OL, seed, stroke: INK });
    ctx.restore();
    if (o.sparkle) G.star(ctx, x + r * 0.55, y - r * 1.55, 18 * o.sparkle, { fill: '#FFF6A0', seed: seed + 20, lw: 3 });
  };

  // =====================================================================================
  // PICO the toucan
  // =====================================================================================
  // a feather: a soft navy leaf shape with a light quill (flies off Pico, lands on Bola)
  Ch.feather = (ctx, x, y, rot, o = {}) => {
    const s = o.s ?? 1; ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.shape(ctx, [[0, 0], [10, -16], [12, -40], [4, -62], [-6, -42], [-8, -16]], { fill: o.col ?? '#26336E', lw: 4, seed: o.seed ?? 4700, stroke: '#22150F' });
    G.line(ctx, [[2, 2], [3, -54]], { lw: 2.5, color: '#6F7FC8', seed: (o.seed ?? 4700) + 1 });
    ctx.restore();
  };
  const PP = { body: '#26336E', bodyDk: '#1A2452', bib: '#FFF3CF', face: '#C8F05A', leg: '#8796C4', beakA: '#9BE04A', beakB: '#FF9A2E', beakC: '#E8472F', cheek: '#FF8FA0', crest: '#26336E', under: '#E8472F' };
  Ch.PPAL = PP;
  const BODY_C = [0, -196], NECK = [14, -262], HEAD = [22, -318];
  Ch.PICO_BEAK = 190;
  function picoBeak(ctx, o, seed, A, out) {
    // drawn in head space; beak base at (36, 6)
    const L = 190 * (o.beakS ?? 1), bx = 34, by = 4, op = cl(o.beakOpen ?? 0) * 0.42, ang = o.beakAng ?? 0.1;
    ctx.save(); ctx.translate(bx, by); ctx.rotate(ang);
    // lower mandible first (opens down)
    ctx.save(); ctx.rotate(op);
    const low = [[0, 6], [L * 0.45, 12], [L * 0.86, 14], [L * 0.96, 8], [L * 0.6, 22], [L * 0.25, 26], [0, 22]];
    if (op > 0.02) G.shape(ctx, [[2, 4], [L * 0.6, 8], [L * 0.6, 20], [2, 22]], { fill: '#8E2A22', lw: 0, seed: seed + 1 });
    G.shape(ctx, low, { fill: PP.beakB, lw: 5, seed: seed + 2, stroke: INK });
    ctx.save(); ctx.beginPath(); G.path(ctx, low, true); ctx.clip();
    ctx.fillStyle = PP.beakA; ctx.fillRect(-10, -10, L * 0.28, 50); ctx.fillStyle = PP.beakC; ctx.fillRect(L * 0.74, -10, L * 0.4, 60);
    ctx.restore(); G.shape(ctx, low, { lw: 5, seed: seed + 2, stroke: INK });
    ctx.restore();
    // upper mandible: big curved banana with a red tip that hooks down
    const up = [[0, -26], [L * 0.3, -34], [L * 0.62, -30], [L * 0.86, -16], [L * 1.0, 2], [L * 0.98, 14], [L * 0.86, 10], [L * 0.5, 8], [0, 8]];
    G.shape(ctx, up, { fill: PP.beakB, lw: OL, seed: seed + 3, stroke: INK });
    ctx.save(); ctx.beginPath(); G.path(ctx, up, true); ctx.clip();
    ctx.fillStyle = PP.beakA; ctx.beginPath(); ctx.moveTo(-10, -40); ctx.lineTo(L * 0.3, -40); ctx.lineTo(L * 0.22, 20); ctx.lineTo(-10, 20); ctx.fill();
    ctx.fillStyle = PP.beakC; ctx.beginPath(); ctx.moveTo(L * 0.8, -40); ctx.lineTo(L * 1.2, -40); ctx.lineTo(L * 1.2, 30); ctx.lineTo(L * 0.74, 30); ctx.fill();
    ctx.globalAlpha = 0.35; G.ellipse(ctx, L * 0.42, -20, L * 0.2, 5, { fill: '#FFFFFF', lw: 0, seed: seed + 4 }); ctx.globalAlpha = 1;
    ctx.restore();
    G.shape(ctx, up, { lw: OL, seed: seed + 3, stroke: INK });
    G.ellipse(ctx, 18, -16, 3.5, 2.5, { fill: INK, lw: 0, seed: seed + 5 });
    out.beakTip = A(L * 0.99, 10); out.beakMid = A(L * 0.5, -6); out.beakBase = A(0, -4);
    ctx.restore();
  }
  function picoHead(ctx, o, seed, A, out) {
    const sc = 0.64;
    // crest feathers: flat-ish at rest, straight up with surprise (o.crest 0..1)
    const cr = o.crest ?? 0, crB = 1 - 0.65 * cl(o.bare ?? 0);
    for (let i = 0; i < 3; i++) {
      const a = -Math.PI / 2 - 0.9 + i * 0.28 + (1 - cr) * -0.55 + cr * 0.55 + Math.sin(G.t * 3 + i) * 0.04, Lc = (26 + 10 * cr + i * 3) * crB;
      G.limb(ctx, [[-14 + i * 10, -50], [-14 + i * 10 + Math.cos(a) * Lc, -50 + Math.sin(a) * Lc]], { color: PP.crest, lw: 9, ink: INK, outline: 4, seed: seed + 60 + i });
    }
    G.ellipse(ctx, 0, 0, 58, 56, { fill: PP.body, lw: OL, seed: seed + 10, stroke: INK });
    // throat bib up to the beak
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 55, 53, 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, 26, 40, 42, 30, { fill: PP.bib, lw: 4.5, seed: seed + 11, stroke: INK });
    G.ellipse(ctx, 8, -6, 46, 34, { fill: PP.face, lw: 4.5, seed: seed + 12, stroke: INK });
    ctx.restore();
    G.ellipse(ctx, 0, 0, 58, 56, { lw: OL, seed: seed + 10, stroke: INK });
    // eyes, brows, blush
    eyeOne(ctx, -10, -8, -1, o, seed + 30, sc, PP.face);
    eyeOne(ctx, 26, -10, 1, o, seed + 40, sc * 0.9, PP.face);
    brows(ctx, -10, 26, -42, o.brows, 0.64, seed + 50);
    const fl = o.flush ?? 0; ctx.save(); ctx.globalAlpha *= Math.min(0.95, 0.5 + 0.45 * fl); G.ellipse(ctx, -30, 22, 12 + 7 * fl, 7 + 4 * fl, { fill: PP.cheek, lw: 0, seed: seed + 55 }); ctx.restore();
    picoBeak(ctx, o, seed + 100, A, out);
    // smile corner at the beak base (cute, no teeth)
    if ((o.mouth ?? 'smile') === 'smile' || o.mouth === 'bigsmile') G.line(ctx, [[30, 14], [36, 18], [44, 14]], { lw: 4, color: INK, seed: seed + 70 });
    out.head = A(0, 0); out.eye = A(8, -8); out.headTop = A(0, -56);
  }
  function picoLeg(ctx, o, sd, seed) {
    const sit = o.sit ?? 0;
    if (sit > 0.95) return;
    const hip = [sd * 18 + 6, BODY_C[1] + 84];
    let foot = [sd * 22 + 8, 0];
    if (o.legsUp) foot = [hip[0] - 30 + sd * 8 + Math.sin(G.t * 24 + sd) * 10 * (o.pedal ? 1 : 0), hip[1] + 60 + Math.cos(G.t * 24 + sd) * 8 * (o.pedal ? 1 : 0)];
    if (o.hopLegs) foot = [hip[0] - 4, hip[1] + 70];
    const k = 1 - sit;
    const knee = [lerp(hip[0], foot[0], 0.5) - 10, lerp(hip[1], foot[1], 0.5)];
    G.limb(ctx, [hip, [knee[0], lerp(hip[1], knee[1], k)], [foot[0], lerp(hip[1], foot[1], k)]], { color: PP.leg, lw: 11, ink: INK, outline: 4, seed: seed + sd });
    const fy = lerp(hip[1], foot[1], k), fx = foot[0];
    for (const a of [-0.5, 0.1, 0.7]) G.limb(ctx, [[fx, fy], [fx + Math.cos(a) * 22, fy + Math.sin(a) * 6 + 2]], { color: PP.leg, lw: 7, ink: INK, outline: 3.5, seed: seed + 5 + a * 10 });
  }
  const mix = (a, b, k) => { const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16)); return '#' + pa.map((v, i) => Math.round(lerp(v, pb[i], k)).toString(16).padStart(2, '0')).join(''); };
  Ch.pico = (ctx, o) => {
    const A = anchorer(ctx), out = {};
    const bare = cl(o.bare ?? 0);
    const PB = bare > 0 ? Object.assign({}, PP, { body: mix(PP.body, '#FFB9CB', bare), bodyDk: mix(PP.bodyDk, '#F79DB4', bare), crest: mix(PP.crest, '#FFB9CB', bare) }) : PP;
    const seed = o.seed ?? 4100;
    const saved = Object.assign({}, PP); Object.assign(PP, PB);
    ctx.save();
    ctx.translate(o.x ?? 0, o.y ?? 0);
    if (o.shadow !== false && !o.noShadow) { ctx.save(); ctx.globalAlpha = 0.18 * (o.shadowA ?? 1); G.ellipse(ctx, (o.shadowDx ?? 0), (o.shadowDy ?? 0), 70 * (o.shadowS ?? 1), 13 * (o.shadowS ?? 1), { fill: '#1A1A30', lw: 0, seed: seed + 99 }); ctx.restore(); }
    ctx.scale(o.face ?? 1, 1);
    const pv = o.pivot ?? BODY_C;
    if (o.rot) { ctx.translate(pv[0], pv[1]); ctx.rotate(o.rot); ctx.translate(-pv[0], -pv[1]); }
    const sit = o.sit ?? 0;
    ctx.translate(0, sit * 92);   // sitting: the body comes down so its bottom rests on the origin
    ctx.save(); ctx.translate(0, BODY_C[1]); ctx.scale(o.bsx ?? 1, o.bsy ?? 1); ctx.translate(0, -BODY_C[1]);
    // tail feathers (behind)
    const tw = (o.tailWag ?? 0) * Math.sin(G.t * 14);
    const tg = 1 - cl(o.tailGone ?? 0);
    if (tg > 0.02) { ctx.save(); ctx.translate(-30, -132); ctx.scale(tg, tg); ctx.translate(30, 132);
    G.shape(ctx, [[-40, -140], [-92 + tw * 10, -48], [-74 + tw * 10, -40], [-20, -126]], { fill: PP.bodyDk, lw: 5, seed: seed + 1, stroke: INK });
    G.shape(ctx, [[-30, -136], [-62 + tw * 6, -36], [-46 + tw * 6, -32], [-12, -124]], { fill: PP.body, lw: 5, seed: seed + 2, stroke: INK });
    ctx.restore(); }
    else { G.ellipse(ctx, -60, -110, 18, 14, { fill: PP.body, lw: 4, seed: seed + 3, stroke: INK }); }
    // the far wing, spread (flying): behind the body
    const sp = o.spread ?? 0, wf2 = (o.flap ?? 0) * Math.sin(G.t * (o.flapF ?? 30));
    if (sp > 0.02) { ctx.save(); ctx.translate(4, -246); ctx.rotate(lerp(0.3, 2.15, sp) + wf2 * 0.75);
      const wl = 1 - 0.55 * bare; G.shape(ctx, [[0, 0], [22, 18], [10, 96 * wl], [-30, 128 * wl], [-46, 100 * wl], [-34, 30]], { fill: PP.bodyDk, lw: 5, seed: seed + 25, stroke: INK }); ctx.restore(); }
    // legs
    for (const sd of [-1, 1]) picoLeg(ctx, o, sd, seed + 10);
    // body
    G.ellipse(ctx, BODY_C[0], BODY_C[1], 72, 96, { fill: PP.body, lw: OL, seed: seed + 20, stroke: INK });
    ctx.save(); ctx.beginPath(); ctx.ellipse(BODY_C[0], BODY_C[1], 69, 93, 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, 34, -214, 46, 70, { fill: PP.bib, lw: 4.5, seed: seed + 21, stroke: INK });
    G.ellipse(ctx, 26, -112, 34, 14, { fill: PP.under, lw: 4, seed: seed + 22, stroke: INK });
    ctx.restore();
    G.ellipse(ctx, BODY_C[0], BODY_C[1], 72, 96, { lw: OL, seed: seed + 20, stroke: INK });
    if (bare > 0.5) { ctx.save(); ctx.globalAlpha = (bare - 0.5) * 2; for (const [fx, fy] of [[-50, -250], [-62, -190], [-56, -130], [52, -268], [60, -150]]) G.line(ctx, [[fx, fy], [fx + (fx < 0 ? -10 : 10), fy - 6], [fx + (fx < 0 ? -4 : 4), fy - 14]], { lw: 3.5, color: INK, seed: seed + 26 + fx }); ctx.restore(); }
    // wing on the near side, flaps up around the shoulder
    const wu = o.wingUp ?? 0, wf = (o.flap ?? 0) * Math.sin(G.t * 30);
    const flyW = o.spread ?? 0, wfN = (o.flap ?? 0) * Math.sin(G.t * (o.flapF ?? 30) + 0.5);
    ctx.save(); ctx.translate(-14, -238); ctx.rotate(flyW > 0 ? lerp(-(wu * 1.9 + wf * 0.6), 1.8 + wfN * 0.8, flyW) : -(wu * 1.9 + wf * 0.6));
    const wl0 = 1 - 0.55 * bare;
    G.shape(ctx, [[0, 0], [22, 18], [10, 96 * wl0], [-30, 128 * wl0], [-46, 100 * wl0], [-34, 30]], { fill: PP.bodyDk, lw: 5, seed: seed + 23, stroke: INK });
    if (bare < 0.5) for (const y of [64, 92]) G.line(ctx, [[-30 + y * 0.12, y], [4 - y * 0.04, y - 8]], { lw: 3.5, color: '#4A5AA0', seed: seed + 24 + y });
    out.wingTip = A(-30, 128 * wl0);
    ctx.restore();
    ctx.restore();
    // head on a short neck, turned three-quarters to us
    ctx.save(); ctx.translate(NECK[0], NECK[1]); ctx.rotate(o.headRot ?? 0); ctx.translate(HEAD[0] - NECK[0], HEAD[1] - NECK[1] + (o.headDy ?? 0));
    ctx.scale(o.hsx ?? 1, o.hsy ?? 1);
    picoHead(ctx, o, seed + 200, A, out);
    ctx.restore();
    out.bottom = A(0, BODY_C[1] + 96); out.body = A(BODY_C[0], BODY_C[1]); out.tailTip = A(-86, -44);
    out.feet = A(10, 0);
    ctx.restore();
    Object.assign(PP, saved);
    return out;
  };
})();
