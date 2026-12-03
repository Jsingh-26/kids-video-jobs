// The GIFFY series logo: G, I and F are Giffy's own spotted neck (his face sits on top of the G),
// then "FY" bounces in to finish the word. Logo.jiffy(ctx, x, y, t, s): x,y = left end of the baseline,
// t = seconds since the logo started (it builds itself over ~1.6 s), s = scale.
(function () {
  const G = globalThis.G, Ch = globalThis.Ch;
  const INK = '#22150F', P = Ch.TPAL;
  const cl = (x) => Math.max(0, Math.min(1, x));
  const eo = (x) => 1 - Math.pow(1 - x, 3);
  const back = (x) => { const c = 2.4; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  function sample(pts) {
    const out = [{ x: pts[0][0], y: pts[0][1], d: 0 }];
    for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], n = 14; for (let k = 1; k <= n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n, p = out[out.length - 1]; out.push({ x, y, d: p.d + Math.hypot(x - p.x, y - p.y) }); } }
    return out;
  }
  // one neck-letter stroke, grown to fraction k of its length (grows from its first point)
  function neck(ctx, pts, k, W, seed, maneSide) {
    const S = sample(pts), L = S[S.length - 1].d * k, vis = S.filter((p) => p.d <= L + 0.01);
    if (vis.length < 2) return;
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    if (maneSide) for (let i = 6; i < vis.length - 3; i += 8) {
      const a = vis[i - 1], b = vis[i + 1], l = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = -(b.y - a.y) / l * maneSide, ny = (b.x - a.x) / l * maneSide;
      G.ellipse(ctx, vis[i].x + nx * (W / 2 + 3), vis[i].y + ny * (W / 2 + 3), 12, 12, { fill: P.mane, lw: 3.5, seed: seed + i, stroke: INK, amp: 0.2 });
    }
    for (const pass of [0, 1]) { ctx.strokeStyle = pass ? P.hide : INK; ctx.lineWidth = W + (pass ? 0 : 12); ctx.beginPath(); vis.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y))); ctx.stroke(); }
    for (let d = 46, j = 0; d < L - 24; d += 66, j++) { let p = vis[0]; for (const q of vis) if (q.d <= d) p = q; G.ellipse(ctx, p.x + (j % 2 ? 10 : -10), p.y + (j % 2 ? 0 : 4), 13 + (j % 3) * 2, 12, { fill: P.spot, lw: 3, seed: seed + 60 + j, stroke: INK, amp: 0.2 }); }
    ctx.restore();
  }
  const Logo = (globalThis.Logo = {});
  Logo.WIDTH = 1060;
  Logo.jiffy = (ctx, x, y, t, s = 1, face = {}) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const W = 64, H = 300;
    const g = (t0, d = 0.4) => eo(cl((t - t0) / d));
    // G: grows round from its top-right end (where his face sits), then the little bar
    const R = 132, gx = 118, gy = -H / 2;
    const arc = []; for (let i = 0; i <= 40; i++) { const a = -0.8 - (i / 40) * (2 * Math.PI - 0.8); arc.push([gx + Math.cos(a) * R, gy + Math.sin(a) * R * 1.12]); }
    neck(ctx, arc, g(0.0, 0.5), W, 3000, 1);
    neck(ctx, [[gx + R, gy], [gx + R, gy + 10], [gx + 40, gy + 10]].slice(1).reverse().concat([]).reverse(), g(0.45, 0.2), W, 3050, 0);
    // I: with two little horn knobs on top
    const IX = 392;
    const kI = g(0.22);
    neck(ctx, [[IX, 0], [IX, -H]], kI, W, 3100, -1);
    if (kI > 0.98) for (const dx of [-18, 18]) { G.limb(ctx, [[IX + dx, -H - 10], [IX + dx * 1.3, -H - 46]], { color: P.hide, lw: 16, ink: INK, outline: 4.5, seed: 3150 + dx }); G.ellipse(ctx, IX + dx * 1.35, -H - 52, 15, 15, { fill: P.knob, lw: 4.5, seed: 3160 + dx, stroke: INK }); }
    // F: the stem, then the two arms
    const FX = 500;
    neck(ctx, [[FX, 0], [FX, -H]], g(0.4), W, 3200, -1);
    neck(ctx, [[FX, -H], [FX + 110, -H]], g(0.66, 0.25), W, 3300, 0);
    neck(ctx, [[FX, -H / 2 - 10], [FX + 86, -H / 2 - 10]], g(0.76, 0.25), W, 3400, 0);
    // the face on the G's top end
    const kf = cl((t - 0.42) / 0.3);
    const top = [gx + Math.cos(-0.8) * R, gy + Math.sin(-0.8) * R * 1.12];
    if (kf > 0) { ctx.save(); ctx.translate(top[0] + 10, top[1] - 10); ctx.scale(back(kf), back(kf)); ctx.rotate(0.15 - 0.15 * kf); Ch.twigsHead(ctx, Object.assign({ eyes: 'normal', mouth: 'smile', brows: 'up' }, face), 0, -120, 0.62); ctx.restore(); }
    // F Y: bouncy lettering, one letter at a time
    [['F', 752, 0.95, -0.08], ['Y', 958, 1.1, 0.07]].forEach(([ch, lx, t0, rot], i) => {
      const k = cl((t - t0) / 0.28); if (k <= 0) return;
      const sc = back(k), bob = Math.sin((t - t0) * 5 + i) * 6 * (k >= 1 ? 1 : 0);
      ctx.save(); ctx.translate(lx, -H / 2 + bob); ctx.rotate(rot); ctx.scale(sc, sc);
      G.text(ctx, ch, 0, 4, { size: 300, fam: 'Bungee', weight: '400', color: '#F58A2E', align: 'center', baseline: 'middle', stroke: INK, strokeW: 16, boil: 0 });
      G.text(ctx, ch, -6, -2, { size: 330, fam: 'Bungee', weight: '400', color: '#FFB347', align: 'center', baseline: 'middle', boil: 0, alpha: 0.0 });
      ctx.restore();
    });
    // a sparkle when it completes
    const ks = cl((t - 1.4) / 0.35);
    if (ks > 0 && ks < 1) for (let i = 0; i < 5; i++) { const a = i * 1.26; G.star(ctx, 1000 + Math.cos(a) * 120 * ks, -H - 20 + Math.sin(a) * 120 * ks, 22 * (1 - ks), { fill: '#FFE04A', seed: 3500 + i }); }
    ctx.restore();
  };
})();
