// Twigs the baby giraffe (side view, facing right, origin at the feet). Built from G.* primitives.
// The neck is a centreline with a width profile, so a hiccup is literally a bulge that travels up it,
// and the knot / zigzag gags are just different centrelines.
(function () {
  const G = globalThis.G, Ch = globalThis.Ch;
  const INK = '#2A1A14';
  const P = {
    hide: '#F6BA45', hideDark: '#E29A2C', belly: '#FCE6AE', spot: '#B8662C', mane: '#8C4A1E',
    hoof: '#5A3A2A', nose: '#E7A75A', cheek: '#FF8E7A',
    cap: '#3F5BD9', capDark: '#2C3FA6', capStar: '#FFD84A', pom: '#FFFFFF', lid: '#F0AE3E',
  };
  Ch.TPAL = P;
  const lerp = (a, b, k) => a + (b - a) * k;
  function anchorer(ctx) { const M0inv = ctx.getTransform().inverse(); return (x, y) => { const p = M0inv.multiply(ctx.getTransform()).transformPoint({ x, y }); return [p.x, p.y]; }; }

  // ---------- neck centreline (local coords, shoulder at S) ----------
  const S = [70, -300];
  // returns array of {x,y} for u in [0,1]
  function neckLine(o) {
    const N = 90, len = (o.neckLen ?? 560) * (o.neckSquash ?? 1), lean = o.lean ?? 0.18, bend = o.bend ?? 0.12;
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
    // knot: a loop inserted around u = knotU, radius knotR * knot
    if (o.knot) {
      const k = o.knot, R = 70 * k, i0 = Math.round((o.knotU ?? 0.45) * N);
      const M = out[i0], loop = [];
      const L = 40;
      for (let j = 1; j < L; j++) {
        const th = (j / L) * Math.PI * 2;
        loop.push({ x: M.x + R * Math.sin(th) * 1.15, y: M.y - R * (1 - Math.cos(th)) * 0.95, u: M.u, loop: j / L });
      }
      // everything above the knot is pulled down a bit (the neck got shorter)
      const shrink = R * 0.55;
      const above = out.slice(i0).map((p) => ({ x: p.x, y: p.y + shrink, u: p.u }));
      return { pts: out.slice(0, i0).concat([M], loop, above), knotStart: i0, knotEnd: i0 + loop.length + 1 };
    }
    return { pts: out };
  }
  function widthAt(u, o) {
    let w = lerp(50, 33, u);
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
      G.ellipse(ctx, cx, cy, w * 0.42, w * 0.34, { fill: P.spot, lw: 0, seed: seed + k, amp: 1.2 });
    });
  }
  function mane(ctx, pts, o, from, to, seed) {
    ctx.save(); ctx.lineCap = 'round';
    for (let i = from + 2; i < to - 2; i += 3) {
      if (pts[i].loop) continue;
      const [nx, ny] = normalAt(pts, i), w = widthAt(pts[i].u, o);
      const x = pts[i].x - nx * (w + 4), y = pts[i].y - ny * (w + 4);
      G.line(ctx, [[x + nx * 6, y + ny * 6], [x - nx * 14, y - ny * 14]], { lw: 9, color: P.mane, seed: seed + i, amp: 0.8 });
    }
    ctx.restore();
  }

  // ---------- head (local: neck joint at 0,0, facing right) ----------
  function head(ctx, o, seed, A, out) {
    const eyes = o.eyes ?? 'normal', lid = o.lid ?? 1, mouth = o.mouth ?? 'smile', cheeks = o.cheeks ?? 0;
    // ears behind
    G.poly(ctx, [[-14, -44], [-74, -70], [-30, -26]], { fill: P.hideDark, lw: 4, seed: seed + 1, step: 10 });
    // ossicones (hidden under the cap if it's on)
    if (o.cap !== 'on') for (const ox of [4, 30]) { G.limb(ctx, [[ox, -50], [ox - 4, -86]], { color: P.hideDark, lw: 12, seed: seed + 2 + ox }); G.ellipse(ctx, ox - 4, -90, 10, 9, { fill: P.mane, lw: 3, seed: seed + 3 + ox }); }
    // skull + snout
    G.ellipse(ctx, 38, -8, 74, 56, { fill: P.hide, lw: 4.5, seed: seed + 4 });
    G.ellipse(ctx, 112, 14 + cheeks * 4, 52 + cheeks * 12, 40 + cheeks * 14, { fill: P.belly, lw: 4.5, seed: seed + 5 });
    G.ellipse(ctx, 140, 2, 6, 4, { fill: INK, lw: 0, seed: seed + 6 });
    if (cheeks > 0.05) { ctx.save(); ctx.globalAlpha = 0.55 * cheeks; G.ellipse(ctx, 96, 30, 20, 13, { fill: P.cheek, lw: 0, seed: seed + 7 }); ctx.restore(); }
    // spot on the head
    G.ellipse(ctx, 6, -18, 16, 12, { fill: P.spot, lw: 0, seed: seed + 8 });
    // mouth
    if (mouth === 'smile') G.line(ctx, [[104, 40], [124, 46], [146, 36]], { lw: 4, color: INK, seed: seed + 9 });
    else if (mouth === 'frown') G.line(ctx, [[106, 46], [126, 38], [146, 44]], { lw: 4, color: INK, seed: seed + 9 });
    else if (mouth === 'flat') G.line(ctx, [[108, 42], [146, 40]], { lw: 4, color: INK, seed: seed + 9 });
    else if (mouth === 'o' || mouth === 'hic') { const r = mouth === 'hic' ? 15 : 9; G.ellipse(ctx, 132, 40, r, r * 1.1, { fill: '#7A2A22', lw: 4, seed: seed + 9 }); }
    else if (mouth === 'snore') G.ellipse(ctx, 132, 40, 7, 4 + 3 * Math.abs(Math.sin(G.t * 3)), { fill: '#7A2A22', lw: 3.5, seed: seed + 9 });
    else if (mouth === 'grit') { G.rrect(ctx, 108, 32, 40, 16, 6, { fill: '#FFFFFF', lw: 4, seed: seed + 9 }); G.line(ctx, [[118, 33], [118, 47]], { lw: 2.5, color: INK, seed: seed + 10 }); G.line(ctx, [[130, 33], [130, 47]], { lw: 2.5, color: INK, seed: seed + 11 }); }
    else if (mouth === 'twig') { G.line(ctx, [[120, 40], [196, 30]], { lw: 7, color: '#6B4226', seed: seed + 9 }); G.line(ctx, [[110, 44], [130, 40]], { lw: 4, color: INK, seed: seed + 10 }); }
    else if (mouth === 'stuffed') { // the nightcap jammed in his mouth, pompom sticking out
      const cb = 1 + 0.6 * Math.max(0, cheeks - 1);
      ctx.save(); ctx.translate(140, 38); ctx.scale(cb, cb);
      G.poly(ctx, [[-14, -18], [-14, 18], [62, 4]], { fill: P.cap, lw: 4, seed: seed + 9, step: 10 });
      G.rrect(ctx, -22, -20, 16, 40, 7, { fill: P.capDark, lw: 4, seed: seed + 10 });
      G.star(ctx, 20, 0, 7, { fill: P.capStar, seed: seed + 12 });
      G.ellipse(ctx, 66, 4, 13, 13, { fill: P.pom, lw: 3.5, seed: seed + 11 });
      ctx.restore();
    }
    // eye
    const ex = 52, ey = -18, r = 20;
    if (eyes === 'closed') G.line(ctx, [[ex - r, ey + 2], [ex, ey + 10], [ex + r, ey + 2]], { lw: 5, color: INK, seed: seed + 13 });
    else if (eyes === 'x') { G.line(ctx, [[ex - 14, ey - 14], [ex + 14, ey + 14]], { lw: 5, color: INK, seed: seed + 13 }); G.line(ctx, [[ex + 14, ey - 14], [ex - 14, ey + 14]], { lw: 5, color: INK, seed: seed + 14 }); }
    else if (eyes === 'dizzy') {
      const pts = []; for (let i = 0; i <= 28; i++) { const a = i * 0.62 + G.t * 9, rr = r * 1.1 * (i / 28); pts.push([ex + Math.cos(a) * rr, ey + Math.sin(a) * rr]); }
      G.line(ctx, pts, { lw: 3.5, color: INK, seed: seed + 13, step: 4 });
    } else {
      const big = eyes === 'wide' || eyes === 'pin' ? 1.45 : 1, look = o.look ?? 0.3, lookY = o.lookY ?? 0;
      G.ellipse(ctx, ex, ey, r * big, r * 1.1 * big, { fill: '#FFFFFF', lw: 4, seed: seed + 15, amp: 0.5 });
      const px = ex + look * r * 0.4 * big, py = ey + lookY * r * 0.4 * big, pr = eyes === 'pin' ? r * 0.16 : eyes === 'wide' ? r * 0.38 : r * 0.55;
      G.ellipse(ctx, px, py, pr, pr * 1.08, { fill: INK, lw: 0, seed: seed + 16, amp: 0.3 });
      if (eyes !== 'pin') { ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(px - pr * 0.35, py - pr * 0.4, pr * 0.32, 0, Math.PI * 2); ctx.fill(); }
      // sleepy lid: covers the top (1 - lid) of the eye
      if (lid < 0.98) {
        const top = ey - r * 1.15 * big, bot = ey + r * 1.15 * big, yl = lerp(bot, top, lid);
        ctx.save(); ctx.beginPath(); ctx.ellipse(ex, ey, r * big + 3, r * 1.1 * big + 3, 0, 0, Math.PI * 2); ctx.clip();
        ctx.fillStyle = P.lid; ctx.fillRect(ex - 40, top - 10, 80, yl - top + 10);
        ctx.restore();
        G.line(ctx, [[ex - r * big - 2, yl], [ex + r * big + 2, yl]], { lw: 4.5, color: INK, seed: seed + 17 });
      }
      // lashes
      G.line(ctx, [[ex + r * 0.7 * big, ey - r * 0.9 * big], [ex + r * 1.15 * big, ey - r * 1.3 * big]], { lw: 3.5, color: INK, seed: seed + 18 });
    }
    // brows
    const br = o.brows ?? 'neutral', lift = { neutral: 0, up: -12, angry: 2, sad: -2 }[br] ?? 0, tilt = { angry: 8, sad: -7 }[br] ?? 0;
    if (br !== 'none') G.line(ctx, [[ex - 20, ey - 34 + lift + tilt], [ex + 18, ey - 36 + lift - tilt]], { lw: 5.5, color: INK, seed: seed + 19 });
    if ((o.sweat ?? 0) > 0) for (let i = 0; i < 3; i++) { const k = ((G.t * 1.6 + i / 3) % 1); ctx.save(); ctx.globalAlpha = o.sweat * (1 - k); G.ellipse(ctx, -30 - i * 26, -70 + k * 90 + i * 12, 7, 11, { fill: '#8FD3FF', lw: 2.5, seed: seed + 90 + i, stroke: '#3E7CB1' }); ctx.restore(); }
    out.eye = A(ex, ey); out.mouth = A(132, 40); out.snout = A(150, 10); out.headTop = A(20, -70);
    // nightcap
    if (o.cap === 'on') {
      const flop = o.capFlop ?? 0;
      ctx.save(); ctx.translate(18, -46); ctx.rotate(-0.15);
      const tipX = -150 - 20 * flop + Math.sin(G.t * 2.2) * 6, tipY = -10 + 70 * flop;
      G.shape(ctx, [[-60, 8], [-50, -50], [-10, -78], [-80, -84], [tipX + 24, tipY - 16], [tipX, tipY], [tipX + 34, tipY + 16], [-44, -26], [74, 2], [70, 24], [-62, 28]], { fill: P.cap, lw: 4.5, seed: seed + 20, amp: 1.2 });
      G.rrect(ctx, -66, 6, 140, 24, 12, { fill: P.capDark, lw: 4.5, seed: seed + 21 });
      G.star(ctx, -10, -18, 10, { fill: P.capStar, seed: seed + 22 }); G.star(ctx, -62, -34, 7, { fill: P.capStar, seed: seed + 23 }); G.star(ctx, 30, 2, 6, { fill: P.capStar, seed: seed + 24 });
      G.ellipse(ctx, tipX, tipY, 18, 18, { fill: P.pom, lw: 4, seed: seed + 25 });
      out.capTip = A(tipX, tipY);
      ctx.restore();
    }
    if (o.cap === 'nose') { // cap landed on his nose
      ctx.save(); ctx.translate(140, 0); ctx.rotate(0.5);
      G.poly(ctx, [[-30, 20], [30, 20], [6, -60]], { fill: P.cap, lw: 4.5, seed: seed + 26, step: 12 });
      G.rrect(ctx, -36, 14, 72, 18, 9, { fill: P.capDark, lw: 4, seed: seed + 27 });
      G.ellipse(ctx, 6, -64, 13, 13, { fill: P.pom, lw: 4, seed: seed + 28 });
      ctx.restore();
    }
  }

  // ---------- body ----------
  function body(ctx, o, seed) {
    const legs = o.legs ?? 'stand', crouch = o.crouch ?? 0, cy = crouch * 40;
    const legPts = { stand: [[-88, 0], [-58, 0], [62, 0], [92, 0]] }[legs] || [[-88, 0], [-58, 0], [62, 0], [92, 0]];
    const tops = [[-88, -250], [-58, -250], [62, -250], [92, -250]];
    const leg = (i, back) => {
      const top = [tops[i][0], tops[i][1] + cy], ft = legPts[i];
      const knee = [lerp(top[0], ft[0], 0.5) + (crouch * 26) * (i < 2 ? -1 : 1), lerp(top[1], ft[1], 0.5)];
      G.limb(ctx, [top, knee, [ft[0], ft[1] - 14]], { color: back ? P.hideDark : P.hide, lw: 30, seed: seed + 30 + i });
      G.rrect(ctx, ft[0] - 18, -22, 36, 24, 7, { fill: P.hoof, lw: 4, seed: seed + 40 + i });
    };
    leg(0, true); leg(2, true);
    // tail (stiff + up when the hiccup comes out of the bottom)
    const tu = o.tailUp ?? 0, base = [-150, -300 + cy];
    const tip = [lerp(-190, -230, tu), lerp(-200 + cy, -420 + cy, tu)];
    G.line(ctx, [base, [lerp(-178, -205, tu), lerp(-250 + cy, -370 + cy, tu)], tip], { lw: 8, color: P.hideDark, seed: seed + 50, amp: tu > 0.5 ? 0.2 : 1.2 });
    G.ellipse(ctx, tip[0], tip[1], 14, 20, { fill: P.mane, lw: 3.5, seed: seed + 51 });
    // body
    const bb = o.bellyBump ?? 0;
    G.ellipse(ctx, -2, -310 + cy + bb * 18, 168, 100 + bb * 22, { fill: P.hide, lw: 4.5, seed: seed + 52 });
    G.ellipse(ctx, 10, -262 + cy + bb * 30, 110 + bb * 40, 40 + bb * 36, { fill: P.belly, lw: 0, seed: seed + 53 });
    for (const [sx, sy, rx, ry, k] of [[-90, -340, 34, 26, 1], [-20, -360, 28, 22, 2], [50, -330, 32, 24, 3], [-60, -290, 22, 18, 4], [110, -300, 20, 16, 5]]) G.ellipse(ctx, sx, sy + cy, rx, ry, { fill: P.spot, lw: 0, seed: seed + 54 + k });
    if ((o.rumpBump ?? 0) > 0.02) {
      const rb = o.rumpBump;
      G.ellipse(ctx, -138, -330 + cy, 30 + 42 * rb, 28 + 40 * rb, { fill: P.hide, lw: 4.5, seed: seed + 58 });
      ctx.save(); ctx.globalAlpha = 0.55; G.ellipse(ctx, -150, -360 + cy, 10 + 6 * rb, 14 + 8 * rb, { fill: '#FFF4CF', lw: 0, seed: seed + 59 }); ctx.restore();
    }
    if ((o.bellyBump ?? 0) > 0.02) {
      const bb2 = o.bellyBump;
      ctx.save(); ctx.globalAlpha = 0.55; G.ellipse(ctx, 30, -250 + cy + bb2 * 24, 12 + 10 * bb2, 10 + 8 * bb2, { fill: '#FFF4CF', lw: 0, seed: seed + 57 }); ctx.restore();
    }
    leg(1, false); leg(3, false);
  }

  // o: x, y, s, facing, sx, sy, rot, seed, neckLen, lean, bend, tipBend, neckSquash, zig, zigPhase, knot, knotU, swell,
  //    bumps [{u, r, spread}], headRot, eyes, lid, look, lookY, brows, mouth, cheeks, cap ('on'|'nose'|'off'), capFlop,
  //    crouch, tailUp, bellyBump, shake (vibrate amplitude px)
  Ch.twigs = (ctx, o) => {
    const { x, y, s = 1, facing = 1, sx = 1, sy = 1, rot = 0, seed = 500, shake = 0 } = o;
    const A = anchorer(ctx), out = {};
    ctx.save();
    let jx = 0, jy = 0; if (shake) { jx = Math.sin(G.t * 97) * shake; jy = Math.cos(G.t * 83) * shake * 0.6; }
    ctx.translate(x + jx, y + jy);
    if (o.shadow !== false) { ctx.fillStyle = 'rgba(30,20,10,0.22)'; ctx.beginPath(); ctx.ellipse(0, 4, 200 * s, 16 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.scale(s * sx * facing, s * sy); ctx.rotate(rot * facing);
    // neck (drawn before the body so the body covers its base)
    const NL = neckLine(o), pts = NL.pts;
    if (NL.knotStart != null) {
      const a = pts.slice(0, NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88));
      const b = pts.slice(NL.knotStart + Math.round((NL.knotEnd - NL.knotStart) * 0.88) - 1);
      mane(ctx, a, o, 0, a.length, seed + 60);
      strokeRun(ctx, a, o, P.hide, 4.5, seed + 61);
      neckSpots(ctx, a, o, 0, a.length, seed + 62);
      mane(ctx, b, o, 0, b.length, seed + 63);
      strokeRun(ctx, b, o, P.hide, 4.5, seed + 64);
      neckSpots(ctx, b, o, 0, b.length, seed + 65);
    } else {
      mane(ctx, pts, o, 0, pts.length, seed + 60);
      strokeRun(ctx, pts, o, P.hide, 4.5, seed + 61);
      neckSpots(ctx, pts, o, 0, pts.length, seed + 62);
    }
    body(ctx, o, seed);
    { // seam: the body's outline must not cut across the neck where it grows out of the chest
      const w0 = widthAt(0.02, o), cyb = (o.crouch ?? 0) * 40;
      G.ellipse(ctx, S[0] + 6, S[1] + 24 + cyb * 0.5, w0 * 0.95, 34, { fill: P.hide, lw: 0, seed: seed + 66, amp: 0.6 });
      G.ellipse(ctx, S[0] - 12, S[1] + 30 + cyb * 0.5, 22, 16, { fill: P.spot, lw: 0, seed: seed + 67 });
    }
    // bump highlights (a shine on each travelling bulge so it reads on a phone)
    for (const b of o.bumps || []) {
      if (b.r < 6) continue;
      let i = 0; for (let k = 0; k < pts.length; k++) if (!pts[k].loop && Math.abs(pts[k].u - b.u) < 0.006) { i = k; break; }
      const [nx, ny] = normalAt(pts, i), w = widthAt(b.u, o);
      ctx.save(); ctx.globalAlpha = 0.55; G.ellipse(ctx, pts[i].x + nx * w * 0.55, pts[i].y + ny * w * 0.55, 7 + b.r * 0.12, 12 + b.r * 0.2, { fill: '#FFF4CF', lw: 0, seed: seed + 70 }); ctx.restore();
    }
    // head
    const top = pts[pts.length - 1], prev = pts[pts.length - 4];
    const ang = Math.atan2(top.y - prev.y, top.x - prev.x) + Math.PI / 2;
    ctx.save(); ctx.translate(top.x, top.y); ctx.rotate(ang * 0.55 + (o.headRot ?? 0));
    ctx.scale(1.32, 1.32);
    head(ctx, o, seed + 100, A, out);
    ctx.restore();
    out.neckTop = A(top.x, top.y);
    const neckW = pts.filter((p) => !p.loop).map((p) => ({ u: p.u, w: A(p.x, p.y) }));
    out.neckAt = (u) => { let best = neckW[0]; for (const p of neckW) if (Math.abs(p.u - u) < Math.abs(best.u - u)) best = p; return best.w; };
    out.tail = A(-230, -420);
    out.rump = A(-150, -300);
    ctx.restore();
    return out;
  };
})();
