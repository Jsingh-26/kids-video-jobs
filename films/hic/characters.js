// Twigs the baby giraffe (side view, facing right, origin at the feet). Built from G.* primitives.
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
  function neckLine(o) {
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
    const ds = len / N;
    for (let i = 1; i <= N; i++) { const a = pts[i].a, p = out[i - 1]; out.push({ x: p.x + Math.cos(a) * ds, y: p.y + Math.sin(a) * ds, u: i / N }); }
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
    let w = lerp(60, 44, u);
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
    const eyes = o.eyes ?? 'normal', lid = o.lid ?? 1, look = (o.look ?? 0) + (o.cross ?? 0) * -sd * 0.7, lookY = o.lookY ?? 0;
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
    const droop = (br === 'sad' ? 0.35 : 0) - (o.earsUp ?? 0) * 0.75;
    for (const sd of [-1, 1]) {
      ctx.save(); ctx.translate(cx + sd * 104, cy - 52); ctx.rotate(sd * (-0.45 + droop) + Math.sin(G.t * 2 + sd) * 0.03);
      G.ellipse(ctx, sd * 34, 0, 52, 27, { fill: P.hide, lw: OL, seed: seed + 1 + sd, stroke: INK });
      G.ellipse(ctx, sd * 38, 1, 33, 14, { fill: P.earIn, lw: 0, seed: seed + 3 + sd });
      ctx.restore();
    }
    // ossicones
    if (o.cap !== 'on') for (const sd of [-1, 1]) {
      G.limb(ctx, [[cx + sd * 36, cy - 86], [cx + sd * 48, cy - 140]], { color: P.hide, lw: 20, ink: INK, outline: 5, seed: seed + 5 + sd });
      G.ellipse(ctx, cx + sd * 50, cy - 148, 21, 20, { fill: P.knob, lw: 5, seed: seed + 7 + sd, stroke: INK });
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
    if (mouth === 'smile') { G.line(ctx, [[mx - 24, mY - 4], [mx, mY + 10], [mx + 24, mY - 4]], { lw: 5, color: INK, seed: seed + 24 }); }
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
  function body(ctx, o, seed) {
    const crouch = o.crouch ?? 0, cy = crouch * 30;
    const tops = [[-78, -190], [-50, -190], [56, -190], [84, -190]], feet = [[-82, 0], [-48, 0], [56, 0], [90, 0]];
    const leg = (i, back) => {
      const top = [tops[i][0], tops[i][1] + cy], ft = feet[i];
      const knee = [lerp(top[0], ft[0], 0.5) + crouch * 22 * (i < 2 ? -1 : 1), lerp(top[1], ft[1], 0.5)];
      G.limb(ctx, [top, knee, [ft[0], ft[1] - 16]], { color: back ? P.hideDark : P.hide, lw: 36, ink: INK, outline: 5, seed: seed + 30 + i });
      G.rrect(ctx, ft[0] - 20, -26, 40, 28, 9, { fill: P.hoof, lw: 5, seed: seed + 40 + i, stroke: INK });
    };
    leg(0, true); leg(2, true);
    // tail (stiff + up when the hiccup comes out of the bottom)
    const tu = o.tailUp ?? 0, base = [-128, -248 + cy];
    const tip = [lerp(-168, -205, tu), lerp(-170 + cy, -360 + cy, tu)];
    G.line(ctx, [base, [lerp(-158, -180, tu), lerp(-210 + cy, -310 + cy, tu)], tip], { lw: 9, color: INK, seed: seed + 50, amp: 0.2 });
    G.ellipse(ctx, tip[0], tip[1], 15, 22, { fill: P.mane, lw: 4.5, seed: seed + 51, stroke: INK });
    // body
    const bb = o.bellyBump ?? 0;
    G.ellipse(ctx, 0, -232 + cy + bb * 14, 140, 88 + bb * 20, { fill: P.hide, lw: OL, seed: seed + 52, stroke: INK });
    G.ellipse(ctx, 12, -184 + cy + bb * 26, 86 + bb * 34, 30 + bb * 30, { fill: P.belly, lw: 0, seed: seed + 53 });
    for (const [sx, sy, r, k] of [[-86, -262, 20, 1], [-30, -282, 17, 2], [28, -258, 19, 3], [-58, -214, 14, 4], [84, -240, 13, 5], [-2, -228, 11, 6], [-110, -224, 10, 7]]) G.ellipse(ctx, sx, sy + cy, r, r * 0.92, { fill: P.spot, lw: 3, seed: seed + 54 + k, stroke: INK });
    if ((o.rumpBump ?? 0) > 0.02) {
      const rb = o.rumpBump;
      G.ellipse(ctx, -118, -252 + cy, 28 + 40 * rb, 26 + 38 * rb, { fill: P.hide, lw: OL, seed: seed + 58, stroke: INK });
      ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, -130, -278 + cy, 9 + 6 * rb, 13 + 8 * rb, { fill: '#FFFFFF', lw: 0, seed: seed + 59 }); ctx.restore();
    }
    if (bb > 0.02) { ctx.save(); ctx.globalAlpha = 0.6; G.ellipse(ctx, 30, -180 + cy + bb * 20, 12 + 10 * bb, 9 + 8 * bb, { fill: '#FFFFFF', lw: 0, seed: seed + 57 }); ctx.restore(); }
    leg(1, false); leg(3, false);
  }

  // just the head (for the puddle reflection): centred at (x, y), scale k
  Ch.twigsHead = (ctx, o, x, y, k = 1) => { ctx.save(); ctx.translate(x, y + 92 * 1.25 * k); ctx.scale(1.25 * k, 1.25 * k); head(ctx, o, 600, () => [0, 0], {}); ctx.restore(); };
  // o: x, y, s, facing, sx, sy, rot, seed, neckLen, lean, bend, tipBend, neckSquash, zig, zigPhase, knot, knotU, swell,
  //    bumps [{u, r, spread}], headRot, eyes, lid, look, lookY, brows, mouth, cheeks, cap ('on'|'nose'|'off'), capFlop,
  //    crouch, tailUp, bellyBump, shake (vibrate amplitude px)
  Ch.twigs = (ctx, o) => {
    const { x, y, s = 1, facing = 1, sx = 1, sy = 1, rot = 0, seed = 500, shake = 0 } = o;
    const A = anchorer(ctx), out = {};
    ctx.save();
    let jx = 0, jy = 0; if (shake) { jx = Math.sin(G.t * 97) * shake; jy = Math.cos(G.t * 83) * shake * 0.6; }
    ctx.translate(x + jx, y + jy);
    if (o.shadow !== false) { ctx.fillStyle = 'rgba(30,60,10,0.25)'; ctx.beginPath(); ctx.ellipse(0, 4, 170 * s, 16 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * facing, s * sy); ctx.rotate(rot * facing);
    // neck (drawn before the body so the body covers its base)
    const NL = neckLine(o), pts = NL.pts;
    if (NL.knotStart != null) {
      const a = pts.slice(0, NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88));
      const b = pts.slice(NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88) - 1);
      mane(ctx, a, o, 0, a.length, seed + 60);
      strokeRun(ctx, a, o, P.hide, OL, seed + 61);
      neckSpots(ctx, a, o, 0, a.length, seed + 62);
      mane(ctx, b, o, 0, b.length, seed + 63);
      strokeRun(ctx, b, o, P.hide, OL, seed + 64);
      neckSpots(ctx, b, o, 0, b.length, seed + 65);
    } else {
      mane(ctx, pts, o, 0, pts.length, seed + 60);
      strokeRun(ctx, pts, o, P.hide, OL, seed + 61);
      neckSpots(ctx, pts, o, 0, pts.length, seed + 62);
    }
    body(ctx, o, seed);
    { // seam: the body's outline must not cut across the neck where it grows out of the chest
      const w0 = widthAt(0.02, o), cyb = (o.crouch ?? 0) * 40;
      G.ellipse(ctx, S[0] + 4, S[1] + 22 + cyb * 0.5, w0 * 0.92, 30, { fill: P.hide, lw: 0, seed: seed + 66, amp: 0.2 });
    }
    // bump highlights (a shine on each travelling bulge so it reads on a phone)
    for (const b of o.bumps || []) {
      if (b.r < 6) continue;
      let i = 0; for (let k = 0; k < pts.length; k++) if (!pts[k].loop && Math.abs(pts[k].u - b.u) < 0.006) { i = k; break; }
      const [nx, ny] = normalAt(pts, i), w = widthAt(b.u, o);
      ctx.save(); ctx.globalAlpha = 0.7; G.ellipse(ctx, pts[i].x + nx * w * 0.5, pts[i].y + ny * w * 0.5, 7 + b.r * 0.12, 12 + b.r * 0.2, { fill: '#FFFFFF', lw: 0, seed: seed + 70 }); ctx.restore();
    }
    // head
    const top = pts[pts.length - 1], prev = pts[pts.length - 4];
    const ang = Math.atan2(top.y - prev.y, top.x - prev.x) + Math.PI / 2;
    ctx.save(); ctx.translate(top.x, top.y); ctx.rotate(ang * 0.35 + (o.headRot ?? 0) * 0.5);
    ctx.scale(1.25, 1.25);
    head(ctx, o, seed + 100, A, out);
    ctx.restore();
    out.neckTop = A(top.x, top.y);
    const neckW = pts.filter((p) => !p.loop).map((p) => ({ u: p.u, w: A(p.x, p.y) }));
    out.neckAt = (u) => { let best = neckW[0]; for (const p of neckW) if (Math.abs(p.u - u) < Math.abs(best.u - u)) best = p; return best.w; };
    out.tail = A(-205, -360);
    out.rump = A(-128, -250);
    ctx.restore();
    return out;
  };
})();
