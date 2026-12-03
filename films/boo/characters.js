// Giffy the baby giraffe (side view, facing right, origin at the feet). Built from G.* primitives.
// YUM! adds: neckThin, concertina folds (zf/fc), coil spring, neck wave, sit, tiptoe, air, pedal, jiggle,
// pucker lips, head squash, one-eye look, belly-to-rump slide bump. His look is unchanged from HIC!.
// The neck is a centreline with a width profile, so a hiccup is literally a bulge that travels up it,
// and the knot / zigzag gags are just different centrelines.
(function () {
  const G = globalThis.G, Ch = globalThis.Ch;
  const INK = '#22150F';
  // clean cartoon line: thick, steady outlines, no pencil double-line, no paper grain
  G.setStyle('paper', { amp: 0.35, second: false, hatch: false, post: { paper: 0, grain: 0.012, vignette: 0.08 } });
  const P = {
    hide: '#FFD35A', hideDark: '#F2B93E', belly: '#FFEDB0', spot: '#F58A2E', mane: '#C2512C', knob: '#9E2F1F',
    hoof: '#9E2F1F', earIn: '#F7963A', muzzle: '#FFE7A3', cheek: '#FF8FA0',
    cap: '#3F5BD9', capDark: '#2C3FA6', capStar: '#FFD84A', pom: '#FFFFFF', lid: '#F7C64A',
  };
  const OL = 6;   // outline width
  Ch.TPAL = P;
  const lerp = (a, b, k) => a + (b - a) * k;
  function anchorer(ctx) { const M0inv = ctx.getTransform().inverse(); return (x, y) => { const p = M0inv.multiply(ctx.getTransform()).transformPoint({ x, y }); return [p.x, p.y]; }; }

  // ---------- neck centreline (local coords, shoulder at S) ----------
  const S = [72, -262];
  // returns array of {x,y} for u in [0,1]
  // COIL SPRING (YUM!): open rings stacked straight up above the shoulder, wound coil (0..3) turns.
  // Each ring is an ellipse seen from slightly above (back half higher, drawn dark and first); the rest of
  // the neck rises straight from the last ring's end to the head. Rings never cross through each other.
  function coilLine(o) {
    const k = o.coil, R = o.coilR ?? 92, tilt = o.coilTilt ?? 0.3, pitch = o.coilPitch ?? 100;
    const rest = o.coilRest ?? 300, pts = [];
    const n = Math.max(2, Math.round(k * 64));
    const cx = S[0] + (o.coilX ?? 0), lead = 70, by = S[1] - lead;
    // a short straight lead from the shoulder up to where the first ring starts
    for (let j = 0; j < 6; j++) pts.push({ x: lerp(S[0], cx, j / 6), y: lerp(S[1], by, j / 6), z: 1, th: -1 });
    for (let i = 0; i <= n; i++) {
      const th = (i / n) * k * Math.PI * 2;
      // the first quarter of the first turn eases out so the base stays attached
      const r = R * Math.min(1, th / 1.2 + 0.05);
      const x = cx + r * Math.sin(th), y = by - pitch * th / (Math.PI * 2) + r * tilt * (Math.cos(th) - 1);
      pts.push({ x, y, z: Math.cos(th), th });
    }
    const e = pts[pts.length - 1], m = 14;
    for (let j = 1; j <= m; j++) pts.push({ x: e.x + (cx - e.x) * Math.min(1, j / 6) * 0.6, y: e.y - rest * j / m, z: 1, th: -1 });
    let L = 0; for (let i = 1; i < pts.length; i++) { L += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); pts[i].d = L; }
    pts[0].d = 0; for (const p of pts) p.u = Math.min(1, p.d / L);
    return { pts, coil: true };
  }
  function neckLine(o) {
    if ((o.coil ?? 0) > 0.001) return coilLine(o);
    const N = 90, len = (o.neckLen ?? 390) * (o.neckSquash ?? 1), lean = o.lean ?? 0.18, bend = o.bend ?? 0.12;
    const pts = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      // gentle S: leans forward, tip curls slightly forward
      const a = -Math.PI / 2 + lean + bend * Math.sin(u * Math.PI) * (o.bendSign ?? 1) + (o.tipBend ?? 0) * u * u;
      pts.push({ u, a });
    }
    // integrate angle -> positions
    const out = [{ x: S[0], y: S[1], u: 0 }];
    const ds = len / N, zf = o.zf ?? 0, fc = o.fc ?? 0.3;
    for (let i = 1; i <= N; i++) {
      const a = pts[i].a, p = out[i - 1], um = (i - 0.5) / N;
      // concertina (YUM!): the part of the neck below the fold front zf is folded, so it takes only fc of its length
      const d = ds * (um < zf ? fc : 1);
      out.push({ x: p.x + Math.cos(a) * d, y: p.y + Math.sin(a) * d, u: i / N, fold: i / N <= zf + 1e-6 });
    }
    // jiggle wave (YUM!): a sideways wave that climbs the neck behind a front
    const nw = o.neckWave;
    if (nw && nw.amp > 0) for (const p of out) {
      if (p.u > nw.front) continue;
      const behind = nw.front - p.u;
      p.x += nw.amp * Math.exp(-behind * 2.5) * Math.sin(p.u * Math.PI * 4 - nw.phase) * Math.min(1, p.u * 6);
    }
    // zigzag squash (after the scare): sideways teeth that grow with zig
    if (o.zig) {
      for (const p of out) {
        if (p.u < 0.08 || p.u > 0.92) continue;
        const w = Math.sin(p.u * Math.PI * 7 + (o.zigPhase ?? 0));
        p.x += Math.sign(w) * Math.pow(Math.abs(w), 0.5) * 46 * o.zig;
      }
    }
    // knot: a loop inserted at u = knotU. The loop leaves the knot point going UP, curls forward over the top,
    // down the front and back under into the knot point (in front of the neck, so it reads in side view).
    // knotR = loop radius; loopArc (0..1) = how much of the loop exists while his head is travelling round it:
    // the rest of the neck is a straight tail from the loop's leading end (so at loopArc 0 it is just his long
    // neck). pullUp (0..1) = his head poking back up through the loop once it is closed.
    if (o.knot) {
      const k = o.knot, R = (o.knotR ?? 70) * k, i0 = Math.round((o.knotU ?? 0.45) * N);
      const arc = o.loopArc ?? 1;
      const M = out[i0], C = { x: M.x + R * 1.15, y: M.y };
      const ptAt = (th) => ({ x: C.x - R * Math.cos(th) * 1.15, y: M.y - R * Math.sin(th) * 0.95 });
      const L = 40, loop = [];
      const Lk = Math.round(L * arc);
      for (let j = 1; j <= Math.min(Lk, L - 1); j++) loop.push(Object.assign(ptAt((j / L) * Math.PI * 2), { u: M.u, loop: j / L }));
      if (arc < 1) {
        const th = arc * Math.PI * 2, e = ptAt(th);
        const tx = Math.sin(th) * 1.15, ty = -Math.cos(th) * 0.95, tl = Math.hypot(tx, ty) || 1;
        const tailLen = (1 - arc) * len * (1 - (o.knotU ?? 0.45)), n = 14, tail = [];
        for (let j = 1; j <= n; j++) tail.push({ x: e.x + (tx / tl) * tailLen * j / n, y: e.y + (ty / tl) * tailLen * j / n, u: M.u + (1 - M.u) * j / n });
        if (!tail.length || tailLen < 8) tail.push({ x: e.x + (tx / tl) * 8, y: e.y + (ty / tl) * 8, u: 1 });
        const pts = out.slice(0, i0).concat([M], loop, [Object.assign({}, e, { u: M.u, loop: 0.998 })], tail);
        pts[pts.length - 1].u = 1;
        return { pts, knotStart: i0, knotEnd: i0 + loop.length + 1 };
      }
      // closed: everything above the knot comes out of it; pullUp slides it out to full length
      const pu = Math.max(0.12, o.pullUp ?? 1), shrink = R * 0.35;
      const above = out.slice(i0).map((p) => ({ x: M.x + (p.x - M.x) * pu, y: M.y + (p.y - M.y) * pu + shrink * pu, u: p.u }));
      return { pts: out.slice(0, i0).concat([M], loop, above), knotStart: i0, knotEnd: i0 + loop.length + 1 };
    }
    return { pts: out };
  }
  function widthAt(u, o) {
    let w = lerp(60, 44, u) * (o.neckThin ?? 1);
    for (const b of o.bumps || []) {
      if (b.r <= 0) continue;
      const d = (u - b.u) / (b.spread ?? 0.06);
      w += b.r * Math.exp(-d * d);
    }
    if (o.swell && o.knot) { // hiccups queued under the knot: hose swelling below it
      const ku = o.knotU ?? 0.45, d = u - (ku - 0.12);
      if (u < ku) w += o.swell * Math.exp(-(d * d) / 0.012);
    }
    return w;
  }
  // stroke a run of centreline points with varying width: outline pass, then fill pass
  function strokeRun(ctx, pts, o, fill, outline, seed) {
    const jit = (p, i) => { const j = G.jit(seed, i, 1.1); return [p.x + j[0], p.y + j[1]]; };
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const pass of [0, 1]) {
      ctx.strokeStyle = pass ? fill : INK;
      for (let i = 0; i < pts.length - 1; i++) {
        const a = jit(pts[i], i), b = jit(pts[i + 1], i + 1);
        const w = 2 * widthAt(pts[i].u, o) + (pass ? 0 : 2 * outline);
        ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
      }
    }
    ctx.restore();
  }
  function normalAt(pts, i) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const tx = b.x - a.x, ty = b.y - a.y, L = Math.hypot(tx, ty) || 1;
    return [-ty / L, tx / L, tx / L, ty / L];
  }
  function neckSpots(ctx, pts, o, from, to, seed) {
    // patches at fixed u so they ride along with the neck
    const us = [0.08, 0.2, 0.33, 0.47, 0.6, 0.74, 0.87];
    us.forEach((uu, k) => {
      let best = -1;
      for (let i = from; i < to; i++) if (Math.abs(pts[i].u - uu) < 0.006 && !pts[i].loop) { best = i; break; }
      if (best < 0) return;
      const [nx, ny] = normalAt(pts, best), w = widthAt(uu, o), side = k % 2 ? 0.32 : -0.28;
      const cx = pts[best].x + nx * w * side, cy = pts[best].y + ny * w * side;
      G.ellipse(ctx, cx, cy, w * 0.36, w * 0.32, { fill: P.spot, lw: 3, seed: seed + k, amp: 0.6, stroke: INK });
    });
  }
  function mane(ctx, pts, o, from, to, seed) {
    ctx.save(); ctx.lineCap = 'round';
    for (let i = from + 2; i < to - 2; i += 5) {
      if (pts[i].loop) continue;
      const [nx, ny] = normalAt(pts, i), w = widthAt(pts[i].u, o);
      const x = pts[i].x - nx * (w + 4), y = pts[i].y - ny * (w + 4);
      G.ellipse(ctx, x - nx * 2, y - ny * 2, 13, 13, { fill: P.mane, lw: 3.5, seed: seed + i, amp: 0.4, stroke: INK });
    }
    ctx.restore();
  }

  // ---------- head: round, facing us (local: neck joint at 0,0) ----------
  function eyeOne(ctx, ex, ey, sd, o, seed) {
    const eyes = (sd > 0 && o.eyes2) ? o.eyes2 : (o.eyes ?? 'normal'), lid = o.lid ?? 1, ej = (o.eyeJig ?? 0) * Math.sin(G.t * 34 + sd);
    const look = ((sd > 0 && o.look2 != null) ? o.look2 : (o.look ?? 0)) + (o.cross ?? 0) * -sd * 0.7 + ej * 0.5;
    const lookY = ((sd > 0 && o.lookY2 != null) ? o.lookY2 : (o.lookY ?? 0)) + ej * 0.6;
    const rx = 36, ry = 42;
    if (eyes === 'closed') { G.line(ctx, [[ex - 26, ey - 2], [ex, ey + 12], [ex + 26, ey - 2]], { lw: 6, color: INK, seed }); G.line(ctx, [[ex + sd * 24, ey - 2], [ex + sd * 34, ey - 10]], { lw: 4, color: INK, seed: seed + 1 }); return; }
    if (eyes === 'happy') { G.line(ctx, [[ex - 26, ey + 8], [ex, ey - 12], [ex + 26, ey + 8]], { lw: 6, color: INK, seed }); return; }
    if (eyes === 'x') { G.line(ctx, [[ex - 18, ey - 18], [ex + 18, ey + 18]], { lw: 6, color: INK, seed }); G.line(ctx, [[ex + 18, ey - 18], [ex - 18, ey + 18]], { lw: 6, color: INK, seed: seed + 1 }); return; }
    // no spiral eyes (owner, Dec 2): the funny face is just big eyes. 'pop' = eyes bulging huge with tiny pupils
    const big = eyes === 'pop' ? 1.45 : eyes === 'wide' || eyes === 'pin' ? 1.18 : 1;
    G.ellipse(ctx, ex, ey, rx * big, ry * big, { fill: '#FFFFFF', lw: 5, seed: seed + 2, amp: 0.2, stroke: INK });
    const pin = eyes === 'pin';
    const ir = pin ? 10 : eyes === 'pop' ? 12 : eyes === 'wide' ? 25 : 29;
    const px = ex + look * (rx * big - ir - 3) * 0.9, py = ey + lookY * (ry * big - ir * 1.15 - 3) * 0.9;
    ctx.save(); ctx.beginPath(); ctx.ellipse(ex, ey, rx * big - 2, ry * big - 2, 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, px, py, ir, ir * 1.14, { fill: INK, lw: 0, seed: seed + 4, amp: 0.1 });
    if (!pin) { // glossy: a big highlight and a small one
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(px - ir * 0.38, py - ir * 0.42, ir * 0.36, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(px + ir * 0.34, py + ir * 0.38, ir * 0.16, 0, Math.PI * 2); ctx.fill();
    }
    // sleepy / narrowed lid
    const L = eyes === 'narrow' ? Math.min(lid, 0.5) : lid;
    if (L < 0.98) {
      const top = ey - ry * big - 4, yl = lerp(ey + ry * big, top, L);
      ctx.fillStyle = P.lid; ctx.fillRect(ex - 50, top - 10, 100, yl - top + 10);
      ctx.restore();
      G.line(ctx, [[ex - rx * big, yl + 4], [ex, yl - 3], [ex + rx * big, yl + 4]], { lw: 5, color: INK, seed: seed + 5 });
    } else ctx.restore();
    // lashes on the outer corner
    G.line(ctx, [[ex + sd * rx * 0.7 * big, ey - ry * 0.75 * big], [ex + sd * rx * 1.12 * big, ey - ry * 1.02 * big]], { lw: 4.5, color: INK, seed: seed + 6 });
    G.line(ctx, [[ex + sd * rx * 0.92 * big, ey - ry * 0.45 * big], [ex + sd * rx * 1.32 * big, ey - ry * 0.62 * big]], { lw: 4.5, color: INK, seed: seed + 7 });
  }
  // Giffy is cute only (owner, Dec 1): never teeth, never anger. Old expressions map to cute ones.
  const CUTE_MOUTH = { grit: 'wobble', scary: 'boo', frown: 'wobble', clamp: 'puff', flat: 'puff' };
  const CUTE_BROW = { angry: 'sad' };
  function head(ctx, o, seed, A, out) {
    o = Object.assign({}, o, { mouth: CUTE_MOUTH[o.mouth] || o.mouth, brows: CUTE_BROW[o.brows] || o.brows, eyes: o.eyes === 'narrow' ? 'normal' : o.eyes, lid: o.eyes === 'narrow' ? Math.min(o.lid ?? 1, 0.6) : o.lid });
    const mouth = o.mouth ?? 'smile', cheeks = o.cheeks ?? 0, br = o.brows ?? 'neutral';
    const cx = 8, cy = -92;
    // ears (behind), droop a little when sad
    for (const sd of [-1, 1]) {
      // BOO!: each ear can go up on its own (earsUpL / earsUpR), so a scare reads ear, ear, eyes, body
      const droop = (br === 'sad' ? 0.35 : 0) - ((sd < 0 ? o.earsUpL : o.earsUpR) ?? o.earsUp ?? 0) * 0.75;
      ctx.save(); ctx.translate(cx + sd * 104, cy - 52); ctx.rotate(sd * (-0.45 + droop) + Math.sin(G.t * 2 + sd) * 0.03 + (o.earJig ?? 0) * 0.35 * Math.sin(G.t * 32 + sd * 1.3));
      G.ellipse(ctx, sd * 34, 0, 52, 27, { fill: P.hide, lw: OL, seed: seed + 1 + sd, stroke: INK });
      G.ellipse(ctx, sd * 38, 1, 33, 14, { fill: P.earIn, lw: 0, seed: seed + 3 + sd });
      ctx.restore();
    }
    // ossicones
    if (o.cap !== 'on') for (const sd of [-1, 1]) {
      G.limb(ctx, [[cx + sd * 36, cy - 86], [cx + sd * 48, cy - 140]], { color: P.hide, lw: 20, ink: INK, outline: 5, seed: seed + 5 + sd });
      G.ellipse(ctx, cx + sd * 50, cy - 148, 21, 20, { fill: P.knob, lw: 5, seed: seed + 7 + sd, stroke: INK });
      // BOO!: a crumb of burrow dirt on each knob after his trip underground
      if (o.dirt) { G.ellipse(ctx, cx + sd * 50 + 6, cy - 162, 13, 9, { fill: '#9A6A3A', lw: 3.5, seed: seed + 80 + sd, stroke: INK }); G.ellipse(ctx, cx + sd * 40, cy - 172, 6, 5, { fill: '#9A6A3A', lw: 2.5, seed: seed + 82 + sd, stroke: INK }); }
    }
    // cheeks puff out sideways (holding breath / a hiccup waiting)
    if (cheeks > 0.05) for (const sd of [-1, 1]) G.ellipse(ctx, cx + sd * (70 + 16 * cheeks), cy + 44, 26 + 30 * cheeks, 24 + 24 * cheeks, { fill: P.hide, lw: OL, seed: seed + 9 + sd, stroke: INK });
    // the round head
    G.ellipse(ctx, cx, cy, 118, 108, { fill: P.hide, lw: OL, seed: seed + 11, stroke: INK });
    if ((o.lump ?? 0) > 0.02) G.ellipse(ctx, cx, cy - 112 - 16 * o.lump, 26 * o.lump, 22 * o.lump, { fill: '#FF9FB0', lw: 5, seed: seed + 71, stroke: INK });
    // fluffy forelock between the horns
    G.shape(ctx, [[cx - 34, cy - 96], [cx - 18, cy - 122], [cx - 4, cy - 104], [cx + 10, cy - 128], [cx + 22, cy - 102], [cx + 38, cy - 116], [cx + 34, cy - 88]], { fill: P.hide, lw: 4.5, seed: seed + 12, stroke: INK, amp: 0.3 });
    for (const [sx, sy, r, k] of [[-74, -78, 11, 1], [66, -86, 10, 2], [-98, -6, 11, 3], [98, 12, 9, 4]]) G.ellipse(ctx, cx + sx, cy + sy, r, r * 0.9, { fill: P.spot, lw: 3, seed: seed + 13 + k, stroke: INK });
    // blush
    const fl = o.flush ?? 0; ctx.save(); ctx.globalAlpha = Math.min(0.95, 0.55 + 0.35 * Math.min(1, cheeks) + 0.3 * fl); for (const sd of [-1, 1]) G.ellipse(ctx, cx + sd * 78, cy + 22, 20 + 14 * fl, 12 + 8 * fl, { fill: P.cheek, lw: 0, seed: seed + 18 + sd }); ctx.restore();
    // muzzle
    const my = cy + 52;
    G.ellipse(ctx, cx, my, 66 + cheeks * 6, 46, { fill: P.muzzle, lw: OL, seed: seed + 20, stroke: INK });
    for (const sd of [-1, 1]) G.ellipse(ctx, cx + sd * 22, my - 12, 6, 8, { fill: INK, lw: 0, seed: seed + 21 + sd });
    // mouth
    const mx = cx, mY = my + 16;
    if ((o.pucker ?? 0) > 0.02) { /* the pucker replaces the mouth */ }
    else if (mouth === 'smile') { G.line(ctx, [[mx - 24, mY - 4], [mx, mY + 10], [mx + 24, mY - 4]], { lw: 5, color: INK, seed: seed + 24 }); }
    else if (mouth === 'grin') { G.shape(ctx, [[mx - 28, mY - 6], [mx + 28, mY - 6], [mx + 14, mY + 14], [mx - 14, mY + 14]], { fill: '#8E2A22', lw: 4.5, seed: seed + 24, stroke: INK }); G.ellipse(ctx, mx, mY + 9, 10, 5, { fill: '#FF7F8F', lw: 0, seed: seed + 25 }); }
    else if (mouth === 'frown') G.line(ctx, [[mx - 20, mY + 8], [mx, mY - 4], [mx + 20, mY + 8]], { lw: 5, color: INK, seed: seed + 24 });
    else if (mouth === 'bigsmile') { G.shape(ctx, [[mx - 26, mY - 6], [mx + 26, mY - 6], [mx + 16, mY + 12], [mx, mY + 18], [mx - 16, mY + 12]], { fill: '#8E2A22', lw: 4.5, seed: seed + 24, stroke: INK }); G.ellipse(ctx, mx, mY + 10, 11, 6, { fill: '#FF7F8F', lw: 0, seed: seed + 25 }); }
    else if (mouth === 'blep') { G.line(ctx, [[mx - 22, mY - 2], [mx, mY + 8], [mx + 22, mY - 2]], { lw: 5, color: INK, seed: seed + 24 }); G.shape(ctx, [[mx + 2, mY + 5], [mx + 20, mY + 1], [mx + 20, mY + 18], [mx + 11, mY + 24], [mx + 3, mY + 16]], { fill: '#FF7F8F', lw: 4, seed: seed + 25, stroke: INK, amp: 0.2 }); }
    else if (mouth === 'munch') { const k = Math.abs(Math.sin(G.t * 16)); G.ellipse(ctx, mx, mY + 2, 16, 6 + 6 * k, { fill: '#8E2A22', lw: 4.5, seed: seed + 24, stroke: INK }); }
    else if (mouth === 'wobble') G.line(ctx, [[mx - 20, mY + 4], [mx - 10, mY - 1], [mx, mY + 4], [mx + 10, mY - 1], [mx + 20, mY + 4]], { lw: 5, color: INK, seed: seed + 24, step: 5 });
    else if (mouth === 'puff') { G.line(ctx, [[mx - 12, mY], [mx, mY + 6], [mx + 12, mY]], { lw: 5, color: INK, seed: seed + 24 }); }
    else if (mouth === 'boo') { G.ellipse(ctx, mx, mY + 8, 26, 30, { fill: '#8E2A22', lw: 5, seed: seed + 24, stroke: INK }); G.ellipse(ctx, mx, mY + 24, 15, 9, { fill: '#FF7F8F', lw: 0, seed: seed + 25 }); }
    else if (mouth === 'flat') G.line(ctx, [[mx - 18, mY + 2], [mx + 18, mY + 2]], { lw: 5, color: INK, seed: seed + 24 });
    else if (mouth === 'clamp') G.line(ctx, [[mx - 22, mY + 2], [mx - 11, mY - 3], [mx, mY + 3], [mx + 11, mY - 3], [mx + 22, mY + 2]], { lw: 5, color: INK, seed: seed + 24, step: 6 });
    else if (mouth === 'o' || mouth === 'hic' || mouth === 'snore') {
      const r = mouth === 'hic' ? 17 : mouth === 'snore' ? 6 + 3 * Math.abs(Math.sin(G.t * 3)) : 11;
      G.ellipse(ctx, mx, mY + 4, r, r * 1.15, { fill: '#8E2A22', lw: 4.5, seed: seed + 24, stroke: INK });
      if (r > 9) G.ellipse(ctx, mx, mY + 4 + r * 0.55, r * 0.6, r * 0.35, { fill: '#FF7F8F', lw: 0, seed: seed + 25 });
    } else if (mouth === 'grit') {
      G.rrect(ctx, mx - 26, mY - 8, 52, 20, 7, { fill: '#FFFFFF', lw: 4.5, seed: seed + 24, stroke: INK });
      for (const dx of [-9, 9]) G.line(ctx, [[mx + dx, mY - 7], [mx + dx, mY + 11]], { lw: 3, color: INK, seed: seed + 25 + dx });
    } else if (mouth === 'scary') { // his "monster" face: a huge zigzag grin
      G.shape(ctx, [[mx - 54, mY - 14], [mx + 54, mY - 14], [mx + 34, mY + 26], [mx - 34, mY + 26]], { fill: '#8E2A22', lw: 5, seed: seed + 24, stroke: INK });
      const tt = []; for (let i = 0; i <= 8; i++) tt.push([mx - 50 + i * 12.5, i % 2 ? mY + 6 : mY - 12]); G.shape(ctx, tt.concat([[mx + 50, mY - 13], [mx - 50, mY - 13]]), { fill: '#FFFFFF', lw: 3.5, seed: seed + 26, stroke: INK });
    } else if (mouth === 'stuffed' && o.cap !== 'none') {
      G.poly(ctx, [[mx - 8, mY - 16], [mx - 8, mY + 16], [mx + 70, mY + 30]], { fill: P.cap, lw: 4.5, seed: seed + 24, step: 10, stroke: INK });
      G.ellipse(ctx, mx + 76, mY + 32, 14, 14, { fill: P.pom, lw: 4, seed: seed + 25, stroke: INK });
    }
    // pucker (YUM!): the lips push out in a little tube toward puckerAng and end in a round pink kiss
    const pk = o.pucker ?? 0;
    if (pk > 0.02) {
      // the lips grow out of the edge of the snout, in the direction of whatever he is reaching for
      const a = o.puckerAng ?? -0.6, L = 62 * pk, x0 = cx + Math.cos(a) * 56, y0 = my + 6 + Math.sin(a) * 36, x1 = x0 + Math.cos(a) * L, y1 = y0 + Math.sin(a) * L;
      G.limb(ctx, [[x0, y0], [x1, y1]], { color: P.muzzle, lw: lerp(34, 26, Math.min(1, Math.max(0, pk - 1))), ink: INK, outline: 5, seed: seed + 27 });
      ctx.save(); ctx.translate(x1, y1); ctx.rotate(a + Math.PI / 2);
      G.ellipse(ctx, 0, 0, 24, 15, { fill: '#FF8FA6', lw: 5, seed: seed + 28, stroke: INK });
      G.ellipse(ctx, 0, 0, 8, 5, { fill: '#8E2A22', lw: 0, seed: seed + 29 });
      ctx.restore();
      out.lip = A(x1 + Math.cos(a) * 18, y1 + Math.sin(a) * 18);
    }
    out.chin = A(cx, my + 40);
    // eyes + brows
    eyeOne(ctx, cx - 50, cy - 14, -1, o, seed + 30);
    eyeOne(ctx, cx + 50, cy - 14, 1, o, seed + 40);
    if (br !== 'none') {
      const lift = { neutral: 0, up: -14, angry: 4, sad: -4 }[br] ?? 0, tilt = { angry: 9, sad: -8 }[br] ?? 0;
      for (const sd of [-1, 1]) G.line(ctx, [[cx + sd * 28, cy - 76 + lift + tilt], [cx + sd * 66, cy - 80 + lift - tilt]], { lw: 6, color: INK, seed: seed + 50 + sd });
    }
    if ((o.sweat ?? 0) > 0) for (let i = 0; i < 3; i++) { const k = ((G.t * 1.6 + i / 3) % 1); ctx.save(); ctx.globalAlpha = o.sweat * (1 - k); G.ellipse(ctx, cx - 110 - i * 18, cy - 50 + k * 80 + i * 10, 8, 12, { fill: '#8FD3FF', lw: 3, seed: seed + 90 + i, stroke: '#3E7CB1' }); ctx.restore(); }
    // nightcap (optional)
    if (o.cap === 'on') {
      ctx.save(); ctx.translate(cx, cy - 80); ctx.rotate(-0.12);
      const tipX = -150 + Math.sin(G.t * 2.2) * 6, tipY = 10 + 60 * (o.capFlop ?? 0);
      G.shape(ctx, [[-86, 10], [-40, -70], [20, -96], [tipX + 30, -60], [tipX, tipY], [tipX + 36, tipY + 10], [-50, -10], [92, 14], [88, 34], [-90, 34]], { fill: P.cap, lw: OL, seed: seed + 60, stroke: INK, amp: 0.3 });
      G.rrect(ctx, -96, 16, 192, 28, 14, { fill: P.capDark, lw: OL, seed: seed + 61, stroke: INK });
      G.ellipse(ctx, tipX, tipY, 20, 20, { fill: P.pom, lw: 4.5, seed: seed + 62, stroke: INK });
      out.capTip = A(tipX, tipY);
      ctx.restore();
    }
    if (o.cap === 'nose') { ctx.save(); ctx.translate(mx + 50, my - 10); ctx.rotate(0.6);
      G.poly(ctx, [[-30, 20], [30, 20], [6, -60]], { fill: P.cap, lw: 5, seed: seed + 63, step: 12, stroke: INK });
      G.ellipse(ctx, 6, -64, 14, 14, { fill: P.pom, lw: 4, seed: seed + 64, stroke: INK }); ctx.restore(); }
    out.eye = A(cx, cy - 14); out.mouth = A(mx, mY + 4); out.snout = A(cx, my); out.headTop = A(cx, cy - 110); out.head = A(cx, cy);
  }

  // ---------- body: small and round, chunky legs ----------
  // The pose moves the upper body (torso, neck, head) as one: tiptoe raises it, sit drops the rump and tilts it back.
  const LEG_TOPS = [[-78, -190], [-50, -190], [56, -190], [84, -190]], FEET = [[-82, 0], [-48, 0], [56, 0], [90, 0]];
  function poseOf(o) {
    const rise = 40 * (o.tiptoe ?? 0), sit = o.sit ?? 0, th = -0.3 * sit, drop = 70 * sit, px = 60, py = -190;
    const c = Math.cos(th), sn = Math.sin(th);
    return { rise, sit, th, drop, px, py,
      up: (x, y) => { const dx = x - px, dy = y - py; return [px + dx * c - dy * sn, py + dx * sn + dy * c + drop - rise]; },
      apply: (ctx) => { ctx.translate(0, drop - rise); ctx.translate(px, py); ctx.rotate(th); ctx.translate(-px, -py); } };
  }
  function leg(ctx, o, PZ, i, back, seed) {
    const crouch = o.crouch ?? 0, cyc = crouch * 30, hind = i < 2, tt = o.tiptoe ?? 0;
    const top = PZ.up(LEG_TOPS[i][0], LEG_TOPS[i][1] + cyc);
    let ft = FEET[i].slice(), knee = [lerp(top[0], ft[0], 0.5) + crouch * 22 * (hind ? -1 : 1), lerp(top[1], ft[1], 0.5)];
    if (o.pedal != null) {                                   // legs paddling in the air
      const ph = o.pedal + i * 1.9;
      ft = [top[0] + Math.sin(ph) * 46, top[1] + 150 + Math.cos(ph) * 26]; knee = [lerp(top[0], ft[0], 0.5) + 22 * Math.cos(ph), lerp(top[1], ft[1], 0.5)];
    } else if (hind && PZ.sit > 0) {                         // sitting: hind legs fold forward along the ground
      const k = PZ.sit;
      knee = [lerp(knee[0], top[0] + 92, k), lerp(knee[1], Math.min(-40, top[1] + 30), k)];
      ft = [lerp(ft[0], top[0] + 130, k), lerp(ft[1], -2, k)];
    }
    if (o.legJig) knee[0] += o.legJig * 26 * Math.sin(G.t * 30 + i * 1.3);
    // BOO!: single hooves hop when the burrow bump passes under them (footLift [hindBack, hindFront, foreBack, foreFront])
    const lift = o.footLift ? (o.footLift[i] || 0) : 0;
    if (lift) { ft = [ft[0], ft[1] - lift]; knee = [knee[0] + (hind ? -1 : 1) * lift * 0.35, knee[1] - lift * 0.6]; }
    const hw = lerp(40, 28, tt), hh = lerp(28, 38, tt);
    G.limb(ctx, [top, knee, [ft[0], ft[1] - 16 - 8 * tt]], { color: back ? P.hideDark : P.hide, lw: 36, ink: INK, outline: 5, seed: seed + 30 + i });
    G.rrect(ctx, ft[0] - hw / 2, ft[1] - hh + 2, hw, hh, 9, { fill: P.hoof, lw: 5, seed: seed + 40 + i, stroke: INK });
  }
  // the travelling tummy bump: one bulge sliding along the underside from belly (k 0) to rump (k 1)
  function slidePt(k) { const ph = lerp(1.25, Math.PI * 0.98, k); return [Math.cos(ph) * 140, -232 + Math.sin(ph) * 88 - 8 * Math.sin(Math.PI * k)]; }
  function torso(ctx, o, seed) {
    const crouch = o.crouch ?? 0, cy = crouch * 30;
    ctx.save();
    const bj = o.bodyJig ?? 0;
    if (bj) { const k = Math.sin(G.t * 28) * 0.14 * bj; ctx.translate(0, -232); ctx.scale(1 + k, 1 - k); ctx.translate(0, 232); }
    // tail (stiff + up when the bump goes to his rump); tailJig wiggles its tip
    const tu = o.tailUp ?? 0, base = [-128, -248 + cy], tj = (o.tailJig ?? 0) * Math.sin(G.t * 30);
    const tip = [lerp(-168, -205, tu) + tj * 22, lerp(-170 + cy, -360 + cy, tu) + tj * 6];
    const ts = o.tailS ?? 1;   // BOO! v2: a bolder tail for the face-to-bottom shot
    G.line(ctx, [base, [lerp(-158, -180, tu) + tj * 8, lerp(-210 + cy, -310 + cy, tu)], tip], { lw: 9 * ts, color: INK, seed: seed + 50, amp: 0.2 });
    G.ellipse(ctx, tip[0], tip[1], 15 * ts, 22 * ts, { fill: P.mane, lw: 4.5, seed: seed + 51, stroke: INK });
    // body
    const bb = o.bellyBump ?? 0;
    G.ellipse(ctx, 0, -232 + cy + bb * 14, 140, 88 + bb * 20, { fill: P.hide, lw: OL, seed: seed + 52, stroke: INK });
    G.ellipse(ctx, 12, -184 + cy + bb * 26, 86 + bb * 34, 30 + bb * 30, { fill: P.belly, lw: 0, seed: seed + 53 });
    for (const [sx, sy, r, k] of [[-86, -262, 20, 1], [-30, -282, 17, 2], [28, -258, 19, 3], [-58, -214, 14, 4], [84, -240, 13, 5], [-2, -228, 11, 6], [-110, -224, 10, 7]]) G.ellipse(ctx, sx, sy + cy, r, r * 0.92, { fill: P.spot, lw: 3, seed: seed + 54 + k, stroke: INK });
    if ((o.rumpBump ?? 0) > 0.02) {
      const rb = o.rumpBump, q = (o.rumpJig ?? 0) * Math.sin(G.t * 40) * 4;
      G.ellipse(ctx, -118 + q, -252 + cy, 28 + 40 * rb, 26 + 38 * rb, { fill: P.hide, lw: OL, seed: seed + 58, stroke: INK });
      ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, -130 + q, -278 + cy, 9 + 6 * rb, 13 + 8 * rb, { fill: '#FFFFFF', lw: 0, seed: seed + 59 }); ctx.restore();
    }
    if (o.slide && o.slide.r > 0.02) {
      const [qx, qy] = slidePt(o.slide.k), r = o.slide.r;
      G.ellipse(ctx, qx, qy + cy, 30 + 30 * r, 28 + 26 * r, { fill: P.hide, lw: OL, seed: seed + 56, stroke: INK });
      ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, qx - 10, qy - 14 + cy, 8 + 5 * r, 12 + 6 * r, { fill: '#FFFFFF', lw: 0, seed: seed + 55 }); ctx.restore();
    }
    if (bb > 0.02) { ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, 30, -180 + cy + bb * 20, 12 + 10 * bb, 9 + 8 * bb, { fill: '#FFFFFF', lw: 0, seed: seed + 57 }); ctx.restore(); }
    ctx.restore();
  }
  // concertina folds: the folded bottom of the neck as accordion faces, light and dark in turn, wide/narrow edges
  function folds(ctx, pts, o, zf, seed) {
    const N = pts.length - 1, FD = 0.125;
    const at = (u) => { const f = Math.min(N - 1e-6, u * N), i = Math.floor(f), k = f - i; return [lerp(pts[i].x, pts[i + 1].x, k), lerp(pts[i].y, pts[i + 1].y, k)]; };
    const dir = (() => { const a = at(0), b = at(Math.min(1, zf + 0.15)); const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; })();
    const n = [-dir[1], dir[0]];
    const hw = (u, b) => widthAt(u, Object.assign({}, o, { bumps: [] })) * (b % 2 === 0 ? 1.36 : 0.8);
    for (let j = 0; j * FD < zf - 1e-4; j++) {
      const u0 = j * FD, u1 = Math.min(zf, (j + 1) * FD), p0 = at(u0), p1 = at(u1), w0 = hw(u0, j), w1 = hw(u1, j + 1);
      const pl = [[p0[0] + n[0] * w0, p0[1] + n[1] * w0], [p1[0] + n[0] * w1, p1[1] + n[1] * w1], [p1[0] - n[0] * w1, p1[1] - n[1] * w1], [p0[0] - n[0] * w0, p0[1] - n[1] * w0]];
      G.shape(ctx, pl, { fill: j % 2 ? P.hideDark : P.hide, lw: OL - 1, seed: seed + j, stroke: INK, amp: 0.25 });
      if (j % 2 === 0 && u1 - u0 > FD * 0.6) { const c = at((u0 + u1) / 2); G.ellipse(ctx, c[0] + n[0] * w0 * 0.35, c[1] + n[1] * w0 * 0.35, 10, 7, { fill: P.spot, lw: 2.5, seed: seed + 40 + j, stroke: INK }); }
    }
  }

  // just the head (for the logo): centred at (x, y), scale k
  Ch.twigsHead = (ctx, o, x, y, k = 1) => { ctx.save(); ctx.translate(x, y + 92 * 1.25 * k); ctx.scale(1.25 * k, 1.25 * k); head(ctx, o, 600, () => [0, 0], {}); ctx.restore(); };
  Ch.slidePt = slidePt;
  // o: x, y, s, facing, sx, sy, rot, seed, neckLen, lean, bend, tipBend, neckSquash, neckThin, zf, fc, coil (+coilR, coilPitch, coilRest),
  //    neckWave {front, phase, amp}, bumps [{u, r, spread}], headRot, hsx, hsy, headJig, eyes, eyes2, lid, look, lookY, look2, lookY2,
  //    brows, mouth, cheeks, pucker, puckerAng, earsUp, earJig, eyeJig, flush, crouch, sit, tiptoe, air, pedal, legJig, bodyJig,
  //    tailUp, tailJig, bellyBump, rumpBump, rumpJig, slide {k, r}, shake (vibrate amplitude px)
  Ch.twigs = (ctx, o) => {
    const { x, y, s = 1, facing = 1, sx = 1, sy = 1, rot = 0, seed = 500, shake = 0 } = o;
    const A = anchorer(ctx), out = {}, ME = ctx.getTransform();
    ctx.save();
    let jx = 0, jy = 0; if (shake) { jx = Math.sin(G.t * 97) * shake; jy = Math.cos(G.t * 83) * shake * 0.6; }
    ctx.translate(x + jx, y + jy);
    const air = o.air ?? 0;
    if (o.shadow !== false) { const k = 1 / (1 + air / 260); ctx.fillStyle = `rgba(30,60,10,${0.25 * k})`; ctx.beginPath(); ctx.ellipse(0, 4 + air, 170 * s * k, 16 * s * k, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * facing, s * sy); ctx.rotate(rot * facing);
    const PZ = poseOf(o);
    leg(ctx, o, PZ, 0, true, seed); leg(ctx, o, PZ, 2, true, seed);
    ctx.save(); PZ.apply(ctx);
    // neck (drawn before the body so the body covers its base)
    const M0 = ctx.getTransform();
    const NW = o.neckW;   // BOO!: a neck given as a world-space centreline (into a hole, under the ground, out of another)
    const NL = NW ? { pts: [{ x: S[0], y: S[1], u: 0 }, { x: S[0], y: S[1] - 1, u: 1 }] } : neckLine(o), pts = NL.pts, zf = NL.coil ? 0 : (o.zf ?? 0);
    // hooks for things that wrap round the neck (cousins hugging it): at(u) -> world point on the centreline
    const atU = NW ? ((u) => { let best = NW.pts[0]; for (const p of NW.pts) if (Math.abs(p.u - u) < Math.abs(best.u - u)) best = p; return [best.x, best.y]; })
      : (() => { const wp = pts.filter((p) => !p.loop).map((p) => ({ u: p.u, w: A(p.x, p.y) })); return (u) => { let best = wp[0]; for (const p of wp) if (Math.abs(p.u - u) < Math.abs(best.u - u)) best = p; return best.w; }; })();
    const hook = (fn) => { if (!fn) return; const M = ctx.getTransform(); ctx.setTransform(ME); fn(ctx, atU, (u) => widthAt(u, o)); ctx.setTransform(M); };
    hook(o.beforeNeck);
    const sink = o.neckSink ?? 0;
    if (NW) {
      const M = ctx.getTransform(); ctx.setTransform(NW.M);
      ctx.save(); if (NW.clip) NW.clip(ctx);
      // split the centreline where it runs underground (hidden u ranges)
      const hid = (u) => (NW.hidden || []).some(([a, b]) => u > a && u < b);
      const runs = []; let cur = null;
      for (const p of NW.pts) { if (hid(p.u)) { cur = null; continue; } if (!cur) { cur = []; runs.push(cur); } cur.push(p); }
      runs.filter((r) => r.length > 1).forEach((r, k) => { mane(ctx, r, o, 0, r.length, seed + 60 + k * 5); strokeRun(ctx, r, o, P.hide, OL, seed + 61 + k * 5); neckSpots(ctx, r, o, 0, r.length, seed + 62 + k * 5); });
      ctx.restore();
      ctx.setTransform(M);
    } else if (NL.coil) {
      // back halves of the rings first (shaded), then the front halves, then the straight part to the head
      const runs = []; let cur = null;
      for (let i = 0; i < pts.length; i++) { const back = pts[i].z < 0; if (!cur || cur.back !== back) { if (cur) cur.pts.push(pts[i]); cur = { back, pts: cur ? [pts[i - 1], pts[i]] : [pts[i]] }; runs.push(cur); } else cur.pts.push(pts[i]); }
      runs.filter((r) => r.back).forEach((r, k) => strokeRun(ctx, r.pts, o, P.hideDark, OL, seed + 61 + k));
      runs.filter((r) => !r.back).forEach((r, k) => strokeRun(ctx, r.pts, o, P.hide, OL, seed + 71 + k));
    } else if (NL.knotStart != null) {
      const a = pts.slice(0, NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88));
      const b = pts.slice(NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88) - 1);
      mane(ctx, a, o, 0, a.length, seed + 60); strokeRun(ctx, a, o, P.hide, OL, seed + 61); neckSpots(ctx, a, o, 0, a.length, seed + 62);
      mane(ctx, b, o, 0, b.length, seed + 63); strokeRun(ctx, b, o, P.hide, OL, seed + 64); neckSpots(ctx, b, o, 0, b.length, seed + 65);
    } else {
      let i0 = 0; if (zf > 0) { while (i0 < pts.length - 2 && pts[i0].u < zf) i0++; i0 = Math.max(0, i0 - 1); }
      const up = pts.slice(i0);
      mane(ctx, up, o, 0, up.length, seed + 60);
      strokeRun(ctx, up, o, P.hide, OL, seed + 61);
      neckSpots(ctx, up, o, 0, up.length, seed + 62);
      if (zf > 0) folds(ctx, pts, o, zf, seed + 80);
    }
    hook(o.afterNeck);
    // head placement (standard neck: at its tip; world neck: at the end of the world centreline)
    const drawHead = () => {
      if (o.noHead) return;
      let tx, ty, ang;
      if (NW) {
        const q = NW.pts, top = q[q.length - 1], prev = q[Math.max(0, q.length - 4)];
        tx = top.x; ty = top.y; ang = Math.atan2(top.y - prev.y, top.x - prev.x) + Math.PI / 2;
        const M = ctx.getTransform(); ctx.setTransform(NW.M); ctx.save(); if (NW.clip) NW.clip(ctx);
        const hAng = (o.neckWAng ?? 0) + (o.headJig ?? 0) * 0.14 * Math.sin(G.t * 26);   // a world neck's head stays upright (tilt given)
        out.headAng = hAng;
        ctx.translate(tx, ty); ctx.rotate(hAng); ctx.scale(1.25 * (o.hsx ?? 1), 1.25 * (o.hsy ?? 1));
        head(ctx, o, seed + 100, A, out);
        ctx.restore(); ctx.setTransform(M);
        out.neckTop = [tx, ty];
        return;
      }
      const top = pts[pts.length - 1], prev = pts[Math.max(0, pts.length - 4)];
      ang = Math.atan2(top.y - prev.y, top.x - prev.x) + Math.PI / 2;
      const hAng = ang * 0.35 + (o.headRot ?? 0) * 0.5 + (o.headJig ?? 0) * 0.14 * Math.sin(G.t * 26);
      out.headAng = hAng + (o.rot ?? 0) + (PZ.th || 0);
      ctx.save(); ctx.translate(top.x, top.y + sink); ctx.rotate(hAng);
      ctx.scale(1.25 * (o.hsx ?? 1), 1.25 * (o.hsy ?? 1));
      head(ctx, o, seed + 100, A, out);
      ctx.restore();
      out.neckTop = A(top.x, top.y);
    };
    // neckSink (BOO!): the head sinks into his shoulders, so it is drawn before the body covers its lower half
    if (sink > 0) drawHead();
    torso(ctx, o, seed);
    ctx.restore();
    leg(ctx, o, PZ, 1, false, seed); leg(ctx, o, PZ, 3, false, seed);
    ctx.save(); PZ.apply(ctx);
    if (!(zf > 0.05) && !NL.coil) { // seam: the body's outline must not cut across the neck where it grows out of the chest
      const w0 = widthAt(0.02, o), cyb = (o.crouch ?? 0) * 40;
      if (!NW || !NW.noSeam) G.ellipse(ctx, S[0] + 4, S[1] + 22 + cyb * 0.5, w0 * 0.92, 30, { fill: P.hide, lw: 0, seed: seed + 66, amp: 0.2 });
    } else if (NL.coil) G.ellipse(ctx, S[0] + 4, S[1] + 14, 34, 22, { fill: P.hide, lw: 0, seed: seed + 66, amp: 0.2 });
    // bump highlights (a shine on each travelling bulge so it reads on a phone)
    if (!NW) for (const b of o.bumps || []) {
      if (b.r < 6) continue;
      let i = 0; for (let k = 0; k < pts.length; k++) if (!pts[k].loop && Math.abs(pts[k].u - b.u) < 0.006) { i = k; break; }
      const [nx, ny] = normalAt(pts, i), w = widthAt(b.u, o);
      ctx.save(); ctx.globalAlpha = 0.7; G.ellipse(ctx, pts[i].x + nx * w * 0.5, pts[i].y + ny * w * 0.5, 7 + b.r * 0.12, 12 + b.r * 0.2, { fill: '#FFFFFF', lw: 0, seed: seed + 70 }); ctx.restore();
    }
    hook(o.afterBody);
    if (!(sink > 0)) drawHead();
    out.headTip = out.headTop;
    out.neckAt = atU;
    out.tail = A(-205, -360);
    out.rump = A(-128, -250);
    out.belly = A(20, -190);
    out.slideAt = (k) => { const q = slidePt(k); return A(q[0], q[1]); };
    ctx.restore();
    out.feet = A(0, 0);
    ctx.restore();
    return out;
  };
})();

// ---------------- ZIP, the baby meerkat (BOO!) ----------------
// Front view, origin at her feet (bottom centre), 200 px tall standing at s 1; head 112 px wide.
// o: x, y, s, pose ('stand' | 'up' | 'cover' | 'giggle' | 'sit' | 'hug' | 'run' | 'salute' | 'wave' | 'shade' | 'tap' | 'cheeks'),
//    eyes ('normal' | 'wide' | 'pop' | 'happy' | 'closed' | 'wink'), mouth ('smile' | 'o' | 'giggle' | 'puff' | 'grin'),
//    look, lookY, earsUp, giggle (0..1 bobbing), sx, sy, rot, headTilt, flip, tint (0..1 greyer cousin), tuft, blush,
//    run (phase), tailFlick, brows ('up' | 'none'), pawsUp (0..1 blend to the boo pose)
// returns { nose, head, paws: [l, r], feet, top, tail }
(function () {
  const G = globalThis.G, Ch = globalThis.Ch;
  const INK = '#22150F';
  const Z = { fur: '#E8C48A', furDark: '#D2A86A', cream: '#FBEBD0', patch: '#4A3426', cheek: '#FF8FA0', nose: '#2A1A12', stripe: '#6B4A32' };
  const GREY = { fur: '#D9C7A6', furDark: '#C2AD88', cream: '#F5ECDC', patch: '#54443A', cheek: '#F7A0AC', nose: '#2A1A12', stripe: '#76604E' };
  const lerp = (a, b, k) => a + (b - a) * k;
  const mixC = (a, b, k) => { const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); const A = h(a), B = h(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`; };
  function anchorer(ctx) { const M0inv = ctx.getTransform().inverse(); return (x, y) => { const p = M0inv.multiply(ctx.getTransform()).transformPoint({ x, y }); return [p.x, p.y]; }; }
  const CUTE = { grit: 'puff', frown: 'puff', scary: 'o', teeth: 'smile', grin: 'smile' };

  function zeye(ctx, ex, ey, sd, o, P, seed) {
    let e = o.eyes ?? 'normal';
    if (e === 'wink' && sd > 0) e = 'closed'; else if (e === 'wink') e = 'normal';
    // the dark eye patch (teardrop, outer-low)
    ctx.save(); ctx.translate(ex, ey); ctx.rotate(sd * -0.35);
    G.ellipse(ctx, 0, 2, 18, 23, { fill: P.patch, lw: 0, seed: seed + 1, amp: 0.15 });
    ctx.restore();
    if (e === 'closed') { G.line(ctx, [[ex - 12, ey - 2], [ex, ey + 6], [ex + 12, ey - 2]], { lw: 4.5, color: '#FFF3DC', seed }); return; }
    if (e === 'happy') { G.line(ctx, [[ex - 12, ey + 5], [ex, ey - 6], [ex + 12, ey + 5]], { lw: 4.5, color: '#FFF3DC', seed }); return; }
    const look = o.look ?? 0, lookY = o.lookY ?? 0;
    if (e === 'wide' || e === 'pop') {
      const k = e === 'pop' ? 1.5 : 1.1, rx = 15 * k, ry = 18 * k, ir = e === 'pop' ? 5.5 : 8;
      G.ellipse(ctx, ex, ey, rx, ry, { fill: '#FFFFFF', lw: 3.5, seed: seed + 2, amp: 0.1, stroke: INK });
      const px = ex + look * (rx - ir - 3), py = ey + lookY * (ry - ir - 3);
      G.ellipse(ctx, px, py, ir, ir * 1.12, { fill: INK, lw: 0, seed: seed + 3, amp: 0.05 });
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(px - ir * 0.35, py - ir * 0.4, Math.max(1.6, ir * 0.36), 0, Math.PI * 2); ctx.fill();
      return;
    }
    // normal: a big glossy dark oval with two highlights
    const px = ex + look * 3.5, py = ey + lookY * 4;
    G.ellipse(ctx, px, py, 11.5, 14.5, { fill: '#120A06', lw: 0, seed: seed + 4, amp: 0.05 });
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(px - 3.6 + look * 1.5, py - 5, 4.6, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(px + 3.8, py + 4.6, 2.1, 0, Math.PI * 2); ctx.fill();
  }

  function zhead(ctx, o, P, seed, A, out) {
    const mouth = CUTE[o.mouth] || o.mouth || 'smile', eu = o.earsUp ?? 0;
    // ears: small and round, low on the sides; they jump up the head when she is surprised
    for (const sd of [-1, 1]) G.ellipse(ctx, sd * lerp(54, 46, eu), lerp(-4, -30, eu), lerp(13, 15, eu), lerp(12, 15, eu), { fill: P.patch, lw: 4.5, seed: seed + 1 + sd, stroke: INK });
    // puffed cheeks
    const ch = mouth === 'puff' ? 1 : 0;
    if (ch) for (const sd of [-1, 1]) G.ellipse(ctx, sd * 44, 22, 22, 18, { fill: P.cream, lw: 4.5, seed: seed + 5 + sd, stroke: INK });
    // round head, cream face mask on the lower half
    G.ellipse(ctx, 0, 0, 57, 50, { fill: P.fur, lw: 5, seed: seed + 7, stroke: INK, amp: 0.15 });
    G.ellipse(ctx, 0, 14, 42, 32, { fill: P.cream, lw: 0, seed: seed + 8, amp: 0.1 });
    // a darker cap on top
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 54, 47, 0, 0, Math.PI * 2); ctx.clip();
    G.ellipse(ctx, 0, -46, 38, 18, { fill: P.furDark, lw: 0, seed: seed + 9 });
    ctx.restore();
    // the three-hair tuft (Zip only)
    if (o.tuft) for (const [dx, a] of [[-6, -0.45], [0, 0], [6, 0.45]]) G.line(ctx, [[dx, -46], [dx + Math.sin(a) * 9, -58], [dx + Math.sin(a) * 18 + (o.tuftJig ?? 0) * 4, -66]], { lw: 4, color: INK, seed: seed + 10 + dx, amp: 0.2 });
    // blush
    ctx.save(); ctx.globalAlpha = 0.6 + 0.3 * (o.blush ?? 0); for (const sd of [-1, 1]) G.ellipse(ctx, sd * 37, 18, 11 + 4 * (o.blush ?? 0), 7, { fill: P.cheek, lw: 0, seed: seed + 12 + sd }); ctx.restore();
    // eyes in their patches
    for (const sd of [-1, 1]) zeye(ctx, sd * 22, -4, sd, o, P, seed + 20 + sd * 5);
    // brows only tilt up (worry / surprise), never down
    if (o.brows === 'up') for (const sd of [-1, 1]) G.line(ctx, [[sd * 12, -40], [sd * 31, -33]], { lw: 3.5, color: INK, seed: seed + 30 + sd });
    // nose and mouth
    G.ellipse(ctx, 0, 14, 7.5, 5.5, { fill: P.nose, lw: 0, seed: seed + 32 });
    ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(-2.5, 12, 2, 0, Math.PI * 2); ctx.fill();
    const my = 24;
    if (mouth === 'o') { G.ellipse(ctx, 0, my + 6, 8, 10, { fill: '#8E2A22', lw: 3.5, seed: seed + 33, stroke: INK }); G.ellipse(ctx, 0, my + 11, 5, 3, { fill: '#FF7F8F', lw: 0, seed: seed + 34 }); }
    else if (mouth === 'O') { G.ellipse(ctx, 0, my + 9, 12, 14, { fill: '#8E2A22', lw: 4, seed: seed + 33, stroke: INK }); G.ellipse(ctx, 0, my + 16, 7, 4, { fill: '#FF7F8F', lw: 0, seed: seed + 34 }); }
    else if (mouth === 'puff') G.line(ctx, [[-5, my + 2], [0, my + 5], [5, my + 2]], { lw: 3.5, color: INK, seed: seed + 33 });
    else if (mouth === 'open') { G.shape(ctx, [[-11, my], [11, my], [6, my + 10], [0, my + 12], [-6, my + 10]], { fill: '#8E2A22', lw: 3.5, seed: seed + 33, stroke: INK }); G.ellipse(ctx, 0, my + 8, 5, 3, { fill: '#FF7F8F', lw: 0, seed: seed + 34 }); }
    else { // smile: a little meerkat "w"
      G.line(ctx, [[0, 19], [0, my]], { lw: 3, color: INK, seed: seed + 35 });
      G.line(ctx, [[-12, my - 2], [-6, my + 4], [0, my], [6, my + 4], [12, my - 2]], { lw: 3.5, color: INK, seed: seed + 33, step: 4 });
    }
    out.nose = A(0, 14); out.head = A(0, 0); out.top = A(0, -50); out.mouth = A(0, my + 4);
  }

  function arm(ctx, from, to, P, seed) {
    G.limb(ctx, [from, [lerp(from[0], to[0], 0.5), lerp(from[1], to[1], 0.5) + 4], to], { color: P.fur, lw: 15, ink: INK, outline: 4, seed });
    G.ellipse(ctx, to[0], to[1], 10, 9, { fill: P.fur, lw: 4, seed: seed + 1, stroke: INK });
  }
  // where each paw goes, per pose (local coords; sd -1 = her right, on screen left)
  function pawFor(pose, sd, o) {
    const t = G.t;
    switch (pose) {
      case 'up': return [sd * 64, -178];
      case 'pat': return [sd * 46, -44];
      case 'reach': return [sd * 13, -184 + 3 * Math.sin(t * 40 + sd)];
      case 'cover': return [sd * 18, -150];
      case 'giggle': return [sd * 9, -118 - 3 * Math.sin(t * 30)];
      case 'cheeks': return [sd * 40, -122];
      case 'shade': return sd < 0 ? [-12, -170] : [24, -96];
      case 'salute': return sd > 0 ? [52, -168] : [-18, -96];
      case 'wave': return sd > 0 ? [62 + 10 * Math.sin(t * 18), -176] : [-18, -96];
      case 'tap': return sd > 0 ? [70, -110] : [-18, -96];
      case 'hug': return [sd * 30, -112];
      case 'sit': return [sd * 22, -70];
      case 'run': return [sd * 24 + 6 * Math.sin((o.run ?? 0) + (sd > 0 ? Math.PI : 0)), -100];
      default: return [sd * 15, -100];   // stand: sentinel paws held at the chest
    }
  }
  function tail(ctx, o, P, seed, pose) {
    const f = (o.tailFlick ?? 0) * Math.sin(G.t * 28);
    let pts;
    if (pose === 'sit') pts = [[26, -30], [66, -24], [96, -8], [118 + f * 10, -20 - f * 4]];
    else if (pose === 'hug') pts = [[22, -26], [42, 6], [50, 40], [44 + f * 10, 70]];
    else pts = [[26, -30], [62, -14], [86, -2], [108 + f * 12, -14 - f * 8]];   // propped on her tail, tip curled up
    G.limb(ctx, pts, { color: P.fur, lw: 12, ink: INK, outline: 4, seed });
    // four dark stripes and a dark tip
    for (let i = 1; i <= 4; i++) {
      const k = i / 5.2, a = Math.min(pts.length - 2, Math.floor(k * (pts.length - 1))), r = k * (pts.length - 1) - a;
      const x = lerp(pts[a][0], pts[a + 1][0], r), y = lerp(pts[a][1], pts[a + 1][1], r);
      G.ellipse(ctx, x, y, 4.5, 6, { fill: P.stripe, lw: 0, seed: seed + 3 + i });
    }
    const e = pts[pts.length - 1]; G.ellipse(ctx, e[0], e[1], 7, 7, { fill: P.patch, lw: 3, seed: seed + 9, stroke: INK });
    return e;
  }

  Ch.zip = (ctx, o) => {
    const { x, y, s = 1, sx = 1, sy = 1, rot = 0, flip = 1, seed = 2000 } = o;
    const P = (o.tint ?? 0) > 0 ? Object.fromEntries(Object.keys(Z).map((k) => [k, mixC(Z[k], GREY[k], o.tint)])) : Z;
    const pose = o.pose ?? 'stand';
    const A = anchorer(ctx), out = {};
    ctx.save(); ctx.translate(x, y);
    if (o.shadow) { ctx.fillStyle = 'rgba(30,60,10,0.22)'; ctx.beginPath(); ctx.ellipse(0, 3, 56 * s, 9 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * flip, s * sy); ctx.rotate(rot);
    const gig = (o.giggle ?? 0) * Math.abs(Math.sin(G.t * Math.PI * 4));   // four bobs a beat at 120 BPM
    const sit = pose === 'sit', bodyY = sit ? -50 : -72, headY = (sit ? -122 : -148) + gig * 6;
    // tail behind
    if (pose !== 'hug') out.tail = A(...tail(ctx, o, P, seed + 10, pose));
    // legs / feet
    if (sit) for (const sd of [-1, 1]) { G.limb(ctx, [[sd * 20, -24], [sd * 24, -6]], { color: P.fur, lw: 18, ink: INK, outline: 4, seed: seed + 20 + sd }); G.ellipse(ctx, sd * 25, -4, 15, 11, { fill: P.furDark, lw: 4, seed: seed + 22 + sd, stroke: INK }); }
    else for (const sd of [-1, 1]) {
      const r = pose === 'run' ? Math.sin((o.run ?? 0) + (sd > 0 ? Math.PI : 0)) : 0;
      const fy = -Math.max(0, r) * 18;
      G.limb(ctx, [[sd * 20, -30], [sd * 20 + r * 4, -12 + fy]], { color: P.fur, lw: 18, ink: INK, outline: 4, seed: seed + 20 + sd });
      G.ellipse(ctx, sd * 22 + r * 4, -6 + fy, 15, 8, { fill: P.furDark, lw: 4, seed: seed + 22 + sd, stroke: INK });
    }
    // body (bean) and tummy
    ctx.save(); ctx.translate(0, gig * 3);
    G.ellipse(ctx, 0, bodyY, 46, sit ? 50 : 62, { fill: P.fur, lw: 5, seed: seed + 30, stroke: INK, amp: 0.15 });
    G.ellipse(ctx, 0, bodyY + 8, 30, sit ? 34 : 44, { fill: P.cream, lw: 0, seed: seed + 31, amp: 0.1 });
    if (pose === 'hug') hook(o.hugMid);
    // arms
    const pk = o.pawsUp ?? null;
    const paws = [-1, 1].map((sd) => { let p = pawFor(pose, sd, o); if (pk != null) { const q = pawFor('up', sd, o); p = [lerp(p[0], q[0], pk), lerp(p[1], q[1], pk)]; } return p; });
    const sh = (sd) => [sd * 34, bodyY - 38];
    const headFirst = pose === 'cover' || pose === 'giggle' || pose === 'shade' || pose === 'salute' || pose === 'cheeks' ;
    const drawArms = () => { for (const sd of [-1, 1]) arm(ctx, sh(sd), paws[sd < 0 ? 0 : 1], P, seed + 40 + sd * 3); };
    if (!headFirst) drawArms();
    // head
    ctx.save(); ctx.translate(0, headY); ctx.rotate(o.headTilt ?? 0); zhead(ctx, o, P, seed + 60, A, out); ctx.restore();
    if (headFirst) drawArms();
    ctx.restore();
    out.paws = paws.map((p) => A(p[0], p[1] + gig * 3));
    out.feet = A(0, 0);
    ctx.restore();
    return out;
    function hook(fn) { if (fn) fn(ctx); }
  };
  Ch.ZPAL = Z;
})();
