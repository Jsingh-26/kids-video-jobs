// The one world of EGG!: a sunny jungle temple clearing, one master set 4000 px wide (ground line y 820).
// Parallax: far jungle 0.35, temple wall 0.7, the clearing and the arch 1.0, corner leaves 1.15.
// Every shot is a camera framing of this world (Set.cam), so nothing drifts between shots.
(function () {
  const G = globalThis.G;
  const Set = (globalThis.Set_ = {});
  const INK = '#22150F';
  const GR = 820;
  Set.GR = GR;
  // the arch: two pillars and one thick carved lintel (its underside clears a walking Bola, not a seated Pico)
  Set.ARCH = { p1: [2140, 2240], p2: [2560, 2660], lx0: 2120, lx1: 2680, ly0: 250, ly1: 545 };
  Set.STONE = { x: 600 };
  const lerp = (a, b, k) => a + (b - a) * k;
  const H = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

  // cam = {cx, cy, z}: the camera, so the far layers can slide slower than the clearing
  Set.sky = (ctx, cam) => {
    const g = ctx.createLinearGradient(0, -1600, 0, GR);
    g.addColorStop(0, '#5FB4EC'); g.addColorStop(0.45, '#8ED0F4'); g.addColorStop(0.78, '#CDEBF5'); g.addColorStop(1, '#FFF0C8');
    ctx.fillStyle = g; ctx.fillRect(-3000, -1600, 10000, GR + 1700);
    // warm sun glow from the top left of the clearing (the sun itself sits up where the opening starts)
    const px = (cam.cx - 960) * 0.9;
    const rg = ctx.createRadialGradient(300 + px, -120, 40, 300 + px, -120, 900);
    rg.addColorStop(0, 'rgba(255,240,170,0.75)'); rg.addColorStop(1, 'rgba(255,240,170,0)');
    ctx.fillStyle = rg; ctx.fillRect(-2000 + px, -1200, 4000, 2000);
    // two soft clouds
    for (const [x, y, s, k] of [[700, 80, 0.8, 1], [2300, 40, 0.6, 2], [3600, 110, 0.7, 3]]) Set.cloud(ctx, { x: x + px * 0.95 + G.t * 6, y, s, seed: 870 + k * 10 });
  };
  Set.sun = (ctx, x, y, k = 1) => {
    ctx.save(); ctx.translate(x, y);
    ctx.globalAlpha = 0.35 * k; G.ellipse(ctx, 0, 0, 230, 230, { fill: '#FFF3A6', lw: 0, seed: 801 }); ctx.globalAlpha = 1;
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + G.t * 0.4; G.line(ctx, [[Math.cos(a) * 150, Math.sin(a) * 150], [Math.cos(a) * 185, Math.sin(a) * 185]], { lw: 10, color: '#FFC83D', seed: 802 + i, amp: 0.2 }); }
    G.ellipse(ctx, 0, 0, 128, 128, { fill: '#FFD43B', lw: 6, seed: 815, stroke: INK });
    ctx.restore();
  };
  Set.cloud = (ctx, c) => {
    const s = c.s ?? 1;
    ctx.save(); ctx.translate(c.x, c.y); ctx.scale(s, s);
    for (const [dx, dy, r] of [[-110, 10, 62], [-40, -30, 80], [50, -20, 72], [120, 12, 56], [0, 22, 70]]) G.ellipse(ctx, dx, dy, r, r * 0.82, { fill: '#FFFFFF', lw: 5, seed: (c.seed ?? 900) + dx, stroke: INK });
    G.rrect(ctx, -150, 0, 300, 60, 30, { fill: '#FFFFFF', lw: 0, seed: (c.seed ?? 900) + 7 });
    ctx.restore();
  };
  // far jungle: rounded canopy bumps in two greens (slow parallax)
  Set.jungle = (ctx, cam) => {
    const px = (cam.cx - 960) * 0.65;
    for (const [col, y0, step, amp, seed] of [['#A7D477', 560, 190, 70, 10], ['#86C25E', 640, 150, 60, 20]]) {
      const pts = [[-1500 + px, GR]];
      for (let x = -1500; x <= 5600; x += step) pts.push([x + px, y0 - amp * (0.55 + 0.45 * H(x, seed))]);
      pts.push([5600 + px, GR]);
      ctx.save(); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1]; ctx.quadraticCurveTo(a[0], a[1] - amp * 0.6, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - amp * 0.3); }
      ctx.lineTo(pts[pts.length - 1][0], pts[pts.length - 1][1]); ctx.closePath();
      ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.globalAlpha = 0.5; ctx.stroke(); ctx.restore();
    }
  };
  // the old temple wall behind the clearing: sandstone blocks, broken top, a carved square here and there, vines
  Set.wall = (ctx, cam) => {
    const px = (cam.cx - 960) * 0.3;
    ctx.save(); ctx.translate(px, 0);
    const top = (x) => 470 + 70 * H(Math.floor(x / 390), 4);
    for (let x = -1200; x < 5400; x += 130) {
      const tY = top(x);
      for (let y = GR - 70, r = 0; y > tY - 60; y -= 70, r++) {
        const ox = (r % 2) * 65, bx = x + ox - 65, by = y - 70;
        if (by < tY - 20) continue;
        const shade = 0.88 + 0.12 * H(x * 3 + r, 9);
        const c = `rgb(${Math.round(240 * shade)},${Math.round(220 * shade)},${Math.round(178 * shade)})`;
        G.rrect(ctx, bx, by, 128, 68, 8, { fill: c, lw: 3.5, seed: 1000 + x + r * 17, stroke: '#B48F5A', amp: 0.2 });
        if (H(x + r * 5, 11) > 0.93) { G.rrect(ctx, bx + 34, by + 14, 60, 40, 4, { lw: 3, seed: 1100 + x + r, stroke: '#B48F5A' }); G.rrect(ctx, bx + 50, by + 24, 28, 20, 3, { lw: 3, seed: 1200 + x + r, stroke: '#B48F5A' }); }
      }
      if (H(x, 13) > 0.8) { const vx = x + 40, pts = []; for (let i = 0; i <= 6; i++) pts.push([vx + Math.sin(i * 1.3 + x) * 10, tY + i * 45]); G.line(ctx, pts, { lw: 6, color: '#5E9E3C', seed: 1300 + x }); for (let i = 1; i < 6; i++) G.ellipse(ctx, pts[i][0] + (i % 2 ? 14 : -14), pts[i][1], 13, 8, { fill: '#7FBF4D', lw: 3, seed: 1350 + x + i, stroke: INK }); }
    }
    ctx.restore();
  };
  // the clearing floor: warm earth, a soft stone path line, grass tufts along the edge
  Set.ground = (ctx) => {
    const g = ctx.createLinearGradient(0, GR, 0, GR + 400);
    g.addColorStop(0, '#EBC487'); g.addColorStop(1, '#D9A866');
    ctx.fillStyle = g; ctx.fillRect(-3000, GR, 10000, 700);
    G.line(ctx, [[-3000, GR], [7000, GR]], { lw: 6, color: INK, seed: 1400, amp: 0, step: 400 });
    for (let x = -1500; x < 5600; x += 230) {
      const k = H(x, 3);
      if (k > 0.35) { const tx = x + 80 * k, ty = GR + 2; for (const [dx, h, a] of [[-10, 26, -0.35], [0, 34, 0], [10, 24, 0.35]]) G.line(ctx, [[tx + dx, ty], [tx + dx + Math.sin(a) * h, ty - Math.cos(a) * h]], { lw: 5, color: '#5E9E3C', seed: 1500 + x + dx, amp: 0.2 }); }
      if (k < 0.2) G.ellipse(ctx, x + 40, GR + 60 + 80 * H(x, 5), 34, 12, { fill: '#D29D5C', lw: 3, seed: 1600 + x, stroke: '#B88448' });
    }
  };
  // the arch, drawn in two parts so a character can pass between the pillars: back part (pillars) and the lintel
  // the gate, seen from the side: a far pair of pillars (behind everyone), a near pair and the lintel (in front)
  const pillar = (ctx, x0, x1, y0, far, seed) => {
    const c = far ? '#CDA86E' : '#E2BE82', ln = far ? '#A5814E' : '#B48F5A';
    G.rrect(ctx, x0, y0, x1 - x0, GR - y0 + 4, 6, { fill: c, lw: 6, seed, stroke: INK });
    for (let y = y0 + 64; y < GR - 20; y += 64) G.line(ctx, [[x0 + 6, y], [x1 - 6, y]], { lw: 3.5, color: ln, seed: seed + y, amp: 0.2 });
    G.rrect(ctx, x0 - 14, GR - 34, x1 - x0 + 28, 34, 5, { fill: c, lw: 5, seed: seed + 3, stroke: INK });
    G.rrect(ctx, x0 - 12, y0, x1 - x0 + 24, 30, 5, { fill: c, lw: 5, seed: seed + 4, stroke: INK });
  };
  // the back of the gate: ruined wing walls stepping down on both sides, the shadowed passage, the far pillars
  Set.archBack = (ctx) => {
    const A = Set.ARCH;
    for (const [x0, dir] of [[A.lx0 - 30, -1], [A.lx1 + 30, 1]]) {
      for (let i = 0; i < 4; i++) {
        const h = A.ly1 - 40 + i * 70, w = 130;
        const bx = dir < 0 ? x0 - (i + 1) * w : x0 + i * w;
        G.rrect(ctx, bx, h, w, GR - h, 6, { fill: '#D7B57A', lw: 5, seed: 1650 + i * 7 + dir, stroke: INK });
        for (let y = h + 60; y < GR - 10; y += 60) G.line(ctx, [[bx + 6, y], [bx + w - 6, y]], { lw: 3, color: '#A5814E', seed: 1660 + y + i + dir, amp: 0.2 });
      }
    }
    // the passage: a dark, warm shadow inside the gate, with a rounded top
    const px0 = A.p1[1], px1 = A.p2[0], top = A.ly1 - 20;
    ctx.save(); ctx.fillStyle = '#7A5532'; ctx.globalAlpha = 0.55;
    ctx.beginPath(); ctx.moveTo(px0, GR); ctx.lineTo(px0, top + 60); ctx.quadraticCurveTo((px0 + px1) / 2, top - 40, px1, top + 60); ctx.lineTo(px1, GR); ctx.closePath(); ctx.fill();
    ctx.restore();
    for (const [x0, x1] of [A.p1, A.p2]) pillar(ctx, x0 + 46, x1 + 46, A.ly1 - 30, true, 1690 + x0);
  };
  Set.arch = (ctx, o = {}) => {
    const A = Set.ARCH, sh = o.shake ?? 0;
    for (const [x0, x1] of [A.p1, A.p2]) pillar(ctx, x0, x1, A.ly1 - 6, false, 1700 + x0);
    ctx.save(); ctx.translate(Math.sin(G.t * 80) * sh * 6, 0);
    G.rrect(ctx, A.lx0, A.ly0, A.lx1 - A.lx0, A.ly1 - A.ly0, 8, { fill: '#E8C88C', lw: 6, seed: 1750, stroke: INK });
    // a stepped crown on top: it reads as a temple gate, not a sign
    G.rrect(ctx, A.lx0 + 110, A.ly0 - 120, A.lx1 - A.lx0 - 220, 60, 6, { fill: '#E2BE82', lw: 6, seed: 1747, stroke: INK });
    G.rrect(ctx, A.lx0 + 50, A.ly0 - 66, A.lx1 - A.lx0 - 100, 44, 6, { fill: '#E8C88C', lw: 6, seed: 1748, stroke: INK });
    G.rrect(ctx, A.lx0 - 24, A.ly0 - 30, A.lx1 - A.lx0 + 48, 36, 6, { fill: '#DDB97A', lw: 6, seed: 1749, stroke: INK });
    G.line(ctx, [[A.lx0 + 14, A.ly0 + 60], [A.lx1 - 14, A.ly0 + 60]], { lw: 4, color: '#B48F5A', seed: 1751 });
    G.line(ctx, [[A.lx0 + 14, A.ly1 - 46], [A.lx1 - 14, A.ly1 - 46]], { lw: 4, color: '#B48F5A', seed: 1752 });
    const mx = (A.lx0 + A.lx1) / 2, my = (A.ly0 + A.ly1) / 2 + 6;
    G.ellipse(ctx, mx, my, 62, 62, { lw: 4.5, seed: 1753, stroke: '#B48F5A' });
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; G.line(ctx, [[mx + Math.cos(a) * 74, my + Math.sin(a) * 74], [mx + Math.cos(a) * 90, my + Math.sin(a) * 90]], { lw: 4, color: '#B48F5A', seed: 1760 + i, amp: 0.2 }); }
    for (const x of [A.lx0 + 40, A.lx0 + 130, A.lx1 - 170, A.lx1 - 80]) { G.rrect(ctx, x, my - 22, 44, 44, 4, { lw: 3.5, seed: 1780 + x, stroke: '#B48F5A' }); G.rrect(ctx, x + 12, my - 10, 20, 20, 3, { lw: 3, seed: 1785 + x, stroke: '#B48F5A' }); }
    G.shape(ctx, [[A.lx0 + 112, A.ly0 - 118], [A.lx0 + 170, A.ly0 - 140], [A.lx0 + 260, A.ly0 - 132], [A.lx0 + 300, A.ly0 - 118]], { fill: '#7FBF4D', lw: 4, seed: 1790, stroke: INK });
    G.shape(ctx, [[A.lx1 - 230, A.ly0 - 28], [A.lx1 - 140, A.ly0 - 46], [A.lx1 - 40, A.ly0 - 40], [A.lx1 + 10, A.ly0 - 28]], { fill: '#7FBF4D', lw: 4, seed: 1791, stroke: INK });
    ctx.restore();
  };
  // big leaves in the bottom corners of a frame (screen space, drawn after the world)
  Set.cornerLeaves = (ctx) => {
    for (const [x, y, a, s, sd] of [[-30, 1100, -0.6, 1.2, 1], [1960, 1110, 0.6, 1.1, -1], [110, 1130, -0.15, 0.9, 1]]) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(a + Math.sin(G.t * 1.3 + x) * 0.03); ctx.scale(s * sd, s);
      G.shape(ctx, [[0, 0], [70, -120], [110, -250], [60, -330], [0, -360], [-50, -300], [-80, -170], [-40, -60]], { fill: '#4E9A3A', lw: 6, seed: 1800 + x, stroke: INK });
      G.line(ctx, [[0, 0], [20, -180], [0, -340]], { lw: 4, color: '#2F6E25', seed: 1810 + x });
      ctx.restore();
    }
  };
  Set.dust = (ctx, x, y, k, big = 1) => {
    if (k <= 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha = 0.9 * (1 - k);
    for (let i = 0; i < 6; i++) { const sd = i < 3 ? -1 : 1, j = i % 3; G.ellipse(ctx, x + sd * (40 + 90 * k + j * 36) * big, y - 10 - j * 14 - 18 * k, (18 + 18 * k) * big, (14 + 12 * k) * big, { fill: '#F6E3BE', lw: 4, seed: 1260 + i, stroke: INK }); }
    ctx.restore();
  };
  Set.bonk = (ctx, x, y, k, dir = 0, big = 1) => {
    if (k < 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha = 1 - k * k;
    if (k < 0.35) for (let i = 0; i < 7; i++) { const a = dir + (i - 3) * 0.42; G.line(ctx, [[x + Math.cos(a) * (40 + 60 * k) * big, y + Math.sin(a) * (40 + 60 * k) * big], [x + Math.cos(a) * (90 + 110 * k) * big, y + Math.sin(a) * (90 + 110 * k) * big]], { lw: 9, color: INK, seed: 1270 + i }); }
    for (let i = 0; i < 3; i++) { const a = dir - 1.1 + i * 1.1, d = (60 + 110 * Math.sqrt(k)) * big; G.star(ctx, x + Math.cos(a) * d, y + Math.sin(a) * d - 20 * k, 26 * big * (1 - 0.4 * k), { fill: '#FFE04A', seed: 1280 + i, lw: 4, rot: k * 0.6 }); }
    ctx.restore();
  };
  // the turquoise beetle Bola follows
  Set.beetle = (ctx, x, y, face = 1, fly = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(face, 1);
    if (fly > 0) for (const sd of [-1, 1]) { ctx.save(); ctx.globalAlpha = 0.7; G.ellipse(ctx, -4, -26 - 6 * sd * Math.sin(G.t * 60), 20, 9, { fill: '#E9F6FF', lw: 3, seed: 1900 + sd, stroke: INK }); ctx.restore(); }
    for (const dx of [-10, 0, 10]) G.line(ctx, [[dx, -8], [dx + 4 + Math.sin(G.t * 30 + dx) * 3, 2]], { lw: 3.5, color: INK, seed: 1910 + dx });
    G.ellipse(ctx, 0, -16, 22, 15, { fill: '#2BB3A3', lw: 4.5, seed: 1920, stroke: INK });
    G.line(ctx, [[0, -30], [0, -3]], { lw: 3, color: INK, seed: 1921 });
    G.ellipse(ctx, 20, -14, 9, 8, { fill: '#1E3B44', lw: 3.5, seed: 1922, stroke: INK });
    G.ellipse(ctx, 23, -16, 2.5, 2.5, { fill: '#FFFFFF', lw: 0, seed: 1923 });
    ctx.restore();
  };
  Set.cam = (ctx, cx, cy, zoom, fn) => {
    ctx.save();
    ctx.translate(G.W / 2, G.H / 2); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy);
    fn(ctx);
    ctx.restore();
  };
})();
