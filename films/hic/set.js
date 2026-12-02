// The one world of HIC!: a bright savanna afternoon (blue sky, white clouds, lime grass, one acacia),
// that can slide to a warm sunset. Master is 1080 x 1920; the sky continues upward to y = -1400.
// Every shot is a camera framing of this world (Set.cam), so nothing drifts between shots.
(function () {
  const G = globalThis.G;
  const Set = (globalThis.Set_ = {});
  const INK = '#22150F';
  const GR = 1620;
  Set.GR = GR;
  Set.TREE = { x: 900, top: 640 };
  const lerp = (a, b, k) => a + (b - a) * k;
  const mixC = (a, b, k) => {
    const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`;
  };
  Set.mixC = mixC;

  // st: sunset 0..1 (afternoon -> warm pink-orange), sun {x,y,face,squash,rot}, clouds (bool)
  Set.sky = (ctx, st) => {
    const n = st.sunset ?? 0;
    const g = ctx.createLinearGradient(0, -1400, 0, GR);
    g.addColorStop(0, mixC('#2F9BE6', '#7A5BC9', n));
    g.addColorStop(0.55, mixC('#5CB8F2', '#F06A8C', n));
    g.addColorStop(0.85, mixC('#9AD6FA', '#FF9A55', n));
    g.addColorStop(1, mixC('#C9EBFF', '#FFD27A', n));
    ctx.fillStyle = g; ctx.fillRect(-2000, -1400, 5080, GR + 1400);
    // drifting background clouds
    const drift = G.t * 6;
    for (const [x, y, s, k] of [[140, 380, 0.7, 1], [880, 210, 0.55, 2], [600, 520, 0.45, 3], [-120, 60, 0.6, 4], [1080, 760, 0.5, 5]]) {
      Set.cloud(ctx, { x: x + drift * (0.5 + k * 0.1), y, s, tint: n, seed: 870 + k * 10 });
    }
    const sun = st.sun;
    if (sun) {
      ctx.save(); ctx.translate(sun.x, sun.y); ctx.rotate(sun.rot ?? 0); ctx.scale(1 + (sun.squash ?? 0), 1 - (sun.squash ?? 0) * 0.6);
      ctx.globalAlpha = 0.3; G.ellipse(ctx, 0, 0, 175, 175, { fill: '#FFF3A6', lw: 0, seed: 801 }); ctx.globalAlpha = 1;
      for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + G.t * 0.4; G.line(ctx, [[Math.cos(a) * 140, Math.sin(a) * 140], [Math.cos(a) * 165, Math.sin(a) * 165]], { lw: 9, color: '#FFC83D', seed: 802 + i, amp: 0.2 }); }
      G.ellipse(ctx, 0, 0, 122, 122, { fill: '#FFD43B', lw: 6, seed: 815, stroke: INK });
      const F = '#8A4A10';
      if (sun.face === 'ow') {
        G.line(ctx, [[-50, -30], [-24, -14], [-50, 2]], { lw: 6, color: INK, seed: 803 });
        G.line(ctx, [[50, -30], [24, -14], [50, 2]], { lw: 6, color: INK, seed: 804 });
        G.ellipse(ctx, 0, 44, 18, 22, { fill: '#8E2A22', lw: 5, seed: 805, stroke: INK });
      } else if (sun.face === 'peek') {
        for (const sd of [-1, 1]) { G.ellipse(ctx, sd * 36, -12, 14, 17, { fill: '#FFFFFF', lw: 4, seed: 806 + sd, stroke: INK }); G.ellipse(ctx, sd * 36 - 4, -10, 7, 9, { fill: INK, lw: 0, seed: 808 + sd }); }
        G.line(ctx, [[-20, 40], [0, 48], [20, 40]], { lw: 5, color: INK, seed: 805 });
      } else {
        G.line(ctx, [[-56, -12], [-36, -2], [-16, -12]], { lw: 6, color: INK, seed: 803 });
        G.line(ctx, [[16, -12], [36, -2], [56, -12]], { lw: 6, color: INK, seed: 804 });
        G.line(ctx, [[-24, 34], [0, 48], [24, 34]], { lw: 6, color: INK, seed: 805 });
        ctx.save(); ctx.globalAlpha = 0.5; for (const sd of [-1, 1]) G.ellipse(ctx, sd * 62, 22, 16, 10, { fill: '#FF8FA0', lw: 0, seed: 811 + sd }); ctx.restore();
      }
      ctx.restore();
    }
  };

  Set.land = (ctx, st) => {
    const n = st.sunset ?? 0;
    // far bushes and hills
    G.shape(ctx, [[-1200, GR - 30], [-500, GR - 200], [0, GR - 140], [420, GR - 250], [860, GR - 160], [1300, GR - 280], [2200, GR - 120], [2200, GR + 10], [-1200, GR + 10]], { fill: mixC('#8CCB4A', '#C98A5A', n * 0.45), lw: 5, seed: 820, amp: 0.6, stroke: INK });
    for (const [x, r, k] of [[-60, 90, 1], [120, 70, 2], [520, 80, 3], [700, 60, 4], [1100, 90, 5]]) G.ellipse(ctx, x, GR - 60, r, r * 0.7, { fill: mixC('#6FB43C', '#B0704A', n * 0.45), lw: 5, seed: 823 + k, stroke: INK });
    // ground
    const g = ctx.createLinearGradient(0, GR, 0, GR + 500);
    g.addColorStop(0, mixC('#C8E03A', '#E7B85A', n * 0.45)); g.addColorStop(1, mixC('#A7D12E', '#D9A04A', n * 0.45));
    ctx.fillStyle = g; ctx.fillRect(-2000, GR, 5080, 1400);
    G.line(ctx, [[-2000, GR], [3080, GR]], { lw: 6, color: INK, seed: 822, step: 40, amp: 0.3 });
    // grass tufts
    for (let i = 0; i < 24; i++) {
      const x = -500 + i * 95 + G.rnd(830, i) * 40, y = GR + 40 + G.rnd(831, i) * 230;
      G.shape(ctx, [[x - 22, y], [x - 14, y - 34], [x - 6, y - 6], [x, y - 44], [x + 6, y - 6], [x + 14, y - 32], [x + 22, y]], { fill: mixC('#5FA82E', '#9C7A3A', n * 0.45), lw: 4, seed: 840 + i, stroke: INK, amp: 0.2 });
    }
  };

  // the acacia: trunk + a flat, puffy canopy (it keeps its leaves); treeShake jolts it
  Set.tree = (ctx, st) => {
    const T = Set.TREE, n = st.sunset ?? 0, sh = st.treeShake ?? 0;
    const bark = mixC('#A0592E', '#7A4A3A', n);
    ctx.save(); ctx.translate(Math.sin(G.t * 60) * sh, 0);
    G.limb(ctx, [[T.x + 10, GR + 6], [T.x - 6, GR - 300], [T.x + 16, T.top + 70]], { color: bark, lw: 58, ink: INK, outline: 6, seed: 850 });
    G.limb(ctx, [[T.x + 4, T.top + 150], [T.x - 110, T.top + 30]], { color: bark, lw: 26, ink: INK, outline: 5, seed: 851 });
    G.limb(ctx, [[T.x + 14, T.top + 120], [T.x + 140, T.top + 20]], { color: bark, lw: 24, ink: INK, outline: 5, seed: 852 });
    const g1 = mixC('#4FA83A', '#5E8A3E', n), g2 = mixC('#7CC64A', '#7FA04A', n);
    for (const [dx, dy, rx, ry, c, k] of [[0, 0, 290, 86, g1, 1], [-150, -36, 140, 62, g2, 2], [10, -58, 150, 62, g2, 3], [160, -30, 130, 58, g2, 4]]) G.ellipse(ctx, T.x + dx, T.top + dy, rx, ry, { fill: c, lw: 6, seed: 853 + k, stroke: INK, amp: 0.4 });
    ctx.restore();
  };
  // a fluffy white cloud (also his pillow); split > 0 bursts it apart as his head pops through
  Set.cloud = (ctx, c) => {
    if (!c || (c.a ?? 1) <= 0) return;
    ctx.save(); ctx.globalAlpha = c.a ?? 1; ctx.translate(c.x, c.y); ctx.scale(c.s ?? 1, (c.s ?? 1) * (1 - (c.squash ?? 0)));
    const fill = c.tint ? mixC('#FFFFFF', '#FFE0E8', c.tint) : '#FFFFFF';
    const puffs = [[-120, 14, 66], [-52, -30, 82], [40, -38, 78], [116, 6, 62], [0, 22, 88]];
    const sp = c.split ?? 0;
    for (const [px, py, r] of puffs) G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp), r * 0.76 * (1 - 0.2 * sp), { fill, lw: 0, seed: (c.seed ?? 860) + px });
    for (const [px, py, r] of puffs) { ctx.save(); G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp), r * 0.76 * (1 - 0.2 * sp), { lw: 6, seed: (c.seed ?? 860) + px + 1, stroke: INK }); ctx.restore(); }
    // repaint the inside so only the outer outline shows (a single puffy silhouette)
    for (const [px, py, r] of puffs) G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp) - 5, r * 0.76 * (1 - 0.2 * sp) - 5, { fill, lw: 0, seed: (c.seed ?? 860) + px + 2 });
    ctx.restore();
  };
  // a small puddle that mirrors whatever is drawn by reflect(ctx) (flipped, tinted)
  Set.puddle = (ctx, x, y, reflect, RX = 190, RY = 70) => {
    ctx.save();
    ctx.beginPath(); ctx.ellipse(x, y, RX, RY, 0, 0, Math.PI * 2);
    ctx.fillStyle = '#7CCBF0'; ctx.fill();
    ctx.save(); ctx.clip();
    if (reflect) { ctx.globalAlpha = 0.85; reflect(ctx); }
    ctx.globalAlpha = 0.35; ctx.fillStyle = '#BFEAFF'; ctx.fillRect(x - RX - 10, y - RY - 10, 2 * RX + 20, 2 * RY + 20);
    ctx.restore();
    ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.beginPath(); ctx.ellipse(x, y, RX, RY, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 0.8; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x - RX * 0.6, y - RY * 0.35); ctx.lineTo(x - RX * 0.33, y - RY * 0.5); ctx.stroke();
    ctx.restore();
  };
  // camera: frame world point (cx, cy) at zoom (1 = the whole 1080 x 1920 master)
  Set.cam = (ctx, cx, cy, zoom, fn) => {
    ctx.save();
    ctx.translate(G.W / 2, G.H / 2); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy);
    fn(ctx);
    ctx.restore();
  };
})();
