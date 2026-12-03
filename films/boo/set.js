// The one world of BOO!: a bright savanna morning, a field of nine meerkat burrows, one little round tree.
// (YUM!'s acacia and fruit are kept in the file but unused.) Master is 1080 x 1920; the horizon is at GR,
// the ground is seen from slightly above so the burrows are flat ellipses on it.
// Every shot is a camera framing of this world (Set.cam), so nothing drifts between shots.
(function () {
  const G = globalThis.G;
  const Set = (globalThis.Set_ = {});
  const INK = '#22150F';
  const GR = 980;   // BOO!: the horizon line (the ground plane runs from here to the bottom of the world)
  Set.GR = GR;
  Set.TREE = { x: 900, top: 430 };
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
    for (const [x, y, s, k] of [[-60, -1050, 0.5, 3]]) {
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
    for (let i = 0; i < 70; i++) {
      const x = -500 + (i % 23) * 95 + G.rnd(830, i) * 60, y = GR + 30 + Math.floor(i / 23) * 230 + G.rnd(831, i) * 200;
      if (Set.HOLES && Object.values(Set.HOLES).some((h) => Math.abs(x - h.x) < h.rx * 1.5 + 30 && Math.abs(y - h.y) < h.rx * 0.6 + 40)) continue;
      if (Set.avoid && Set.avoid.some(([ax, ay, r]) => Math.hypot(x - ax, (y - ay) * 2) < r)) continue;
      G.shape(ctx, [[x - 22, y], [x - 14, y - 34], [x - 6, y - 6], [x, y - 44], [x + 6, y - 6], [x + 14, y - 32], [x + 22, y]], { fill: mixC('#5FA82E', '#9C7A3A', n * 0.45), lw: 4, seed: 840 + i, stroke: INK, amp: 0.2 });
    }
  };

  // the acacia: trunk, a long branch reaching left over Giffy (it holds the fruit), a flat puffy canopy.
  // st: treeShake (jolt), dent {y, k} (the bark dents where his head hits), bulge {k (0 top..1 ground), a},
  //     sway (canopy wobble, radians), branchTip -> returns where the fruit stem hangs from
  Set.BRANCH = [[900, 620], [815, 545], [712, 505], [630, 512]];
  Set.tree = (ctx, st = {}) => {
    const T = Set.TREE, n = st.sunset ?? 0, sh = st.treeShake ?? 0;
    const bark = mixC('#A0592E', '#7A4A3A', n);
    ctx.save(); ctx.translate(Math.sin(G.t * 60) * sh, 0);
    // trunk as a column of points so the dent and the travelling bulge can push it
    const pts = [], N = 12, y0 = GR + 6, y1 = T.top + 70;
    for (let i = 0; i <= N; i++) {
      const k = i / N, y = lerp(y0, y1, k);
      let x = T.x + 10 * (1 - k) - 6 * Math.sin(Math.PI * k) + 16 * k * k;
      if (st.dent && st.dent.k > 0) x += 22 * st.dent.k * Math.exp(-Math.pow((y - st.dent.y) / 60, 2));
      pts.push([x, y]);
    }
    const sway = st.sway ?? 0;
    G.limb(ctx, pts, { color: bark, lw: 64, ink: INK, outline: 6, seed: 850 });
    if (st.bulge && st.bulge.a > 0) { // a jelly bulge running down the trunk
      const y = lerp(y1 + 40, y0 - 60, st.bulge.k), x = T.x + 4;
      G.ellipse(ctx, x, y, 50 + 30 * st.bulge.a, 46, { fill: bark, lw: 6, seed: 857, stroke: INK });
    }
    // the long branch (holds the fruit), and one short one to the right
    const B = Set.BRANCH.map(([x, y], i) => [x + (i ? sway * 120 * i / 3 : 0), y + (i ? Math.abs(sway) * 30 * i / 3 : 0)]);
    G.limb(ctx, B, { color: bark, lw: 24, ink: INK, outline: 5, seed: 851 });
    G.limb(ctx, [[T.x + 14, T.top + 120], [T.x + 140, T.top + 20]], { color: bark, lw: 24, ink: INK, outline: 5, seed: 852 });
    // a leaf tuft at the branch tip, so the stem clearly hangs from something
    const bt = B[B.length - 1];
    for (const [dx, dy, r, k] of [[-30, -14, 34, 1], [6, -30, 30, 2], [34, -10, 28, 3]]) G.ellipse(ctx, bt[0] + dx, bt[1] + dy, r, r * 0.7, { fill: mixC('#7CC64A', '#7FA04A', n), lw: 5, seed: 870 + k, stroke: INK, amp: 0.3 });
    ctx.save(); ctx.translate(T.x, T.top + 60); ctx.rotate(sway); ctx.translate(-T.x, -(T.top + 60));
    const g1 = mixC('#4FA83A', '#5E8A3E', n), g2 = mixC('#7CC64A', '#7FA04A', n);
    for (const [dx, dy, rx, ry, c, k] of [[0, 0, 290, 86, g1, 1], [-150, -36, 140, 62, g2, 2], [10, -58, 150, 62, g2, 3], [160, -30, 130, 58, g2, 4]]) G.ellipse(ctx, T.x + dx, T.top + dy, rx, ry, { fill: c, lw: 6, seed: 853 + k, stroke: INK, amp: 0.4 });
    ctx.restore();
    ctx.restore();
    return [bt[0] + Math.sin(G.t * 60) * sh, bt[1] + 6];
  };
  // THE FRUIT: a big shiny red fruit with a leaf. (x, y) = centre, r radius, rot, squash (+ flat / - tall), glow (sparkle)
  Set.fruit = (ctx, f) => {
    if (!f) return;
    const r = f.r ?? 58, sq = f.squash ?? 0;
    ctx.save(); ctx.translate(f.x, f.y); ctx.rotate(f.rot ?? 0); ctx.scale(1 + sq * 0.6, 1 - sq);
    if ((f.glow ?? 0) > 0) { ctx.save(); ctx.globalAlpha = 0.35 * f.glow; G.ellipse(ctx, 0, 0, r * 1.5, r * 1.5, { fill: '#FFF3A6', lw: 0, seed: 1201 }); ctx.restore(); }
    // two lobes at the top, like an apple
    G.shape(ctx, [[0, -r * 0.72], [r * 0.5, -r * 0.98], [r * 0.95, -r * 0.55], [r * 1.02, r * 0.1], [r * 0.7, r * 0.78], [0, r * 0.98], [-r * 0.7, r * 0.78], [-r * 1.02, r * 0.1], [-r * 0.95, -r * 0.55], [-r * 0.5, -r * 0.98]].map(([x, y]) => [x, y]), { fill: '#E8352E', lw: 6, seed: 1202, stroke: INK, amp: 0.3 });
    ctx.save(); ctx.globalAlpha = 0.9; G.ellipse(ctx, -r * 0.42, -r * 0.32, r * 0.2, r * 0.3, { fill: '#FFFFFF', lw: 0, seed: 1203 }); G.ellipse(ctx, -r * 0.2, -r * 0.62, r * 0.08, r * 0.08, { fill: '#FFFFFF', lw: 0, seed: 1204 }); ctx.restore();
    ctx.save(); ctx.globalAlpha = 0.25; G.ellipse(ctx, r * 0.3, r * 0.45, r * 0.5, r * 0.3, { fill: '#8E1A16', lw: 0, seed: 1205 }); ctx.restore();
    G.limb(ctx, [[0, -r * 0.7], [4, -r * 1.05]], { color: '#6B3A1E', lw: 8, ink: INK, outline: 3, seed: 1206 });
    if (f.leaf !== false) G.shape(ctx, [[4, -r * 0.95], [r * 0.3, -r * 1.3], [r * 0.75, -r * 1.25], [r * 0.45, -r * 0.95]], { fill: '#7CC64A', lw: 4.5, seed: 1207, stroke: INK, amp: 0.2 });
    ctx.restore();
    if ((f.sparkle ?? 0) > 0) for (let i = 0; i < 4; i++) { const a = i * 1.57 + 0.4, k = (G.t * 1.5 + i * 0.25) % 1; ctx.save(); ctx.globalAlpha = f.sparkle * Math.sin(Math.PI * k); G.star(ctx, f.x + Math.cos(a) * r * 1.45, f.y + Math.sin(a) * r * 1.45, 14 * (0.6 + 0.6 * Math.sin(Math.PI * k)), { fill: '#FFF6A0', seed: 1210 + i }); ctx.restore(); }
  };
  // the stem from where it hangs (hx, hy) to the top of the fruit; stretch thins it
  Set.stem = (ctx, hx, hy, fx, fy, thin = 1) => { G.line(ctx, [[hx, hy], [lerp(hx, fx, 0.5) + 4, lerp(hy, fy, 0.5)], [fx, fy]], { lw: 7 * thin, color: '#6B3A1E', seed: 1220, amp: 0.3 }); };
  // the seed: a cream teardrop with a dark outline (x, y centre), pointing along rot
  Set.seed = (ctx, x, y, rot = 0, s = 1) => {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    G.shape(ctx, [[-30, 0], [-14, -17], [12, -15], [32, 0], [12, 15], [-14, 17]], { fill: '#FFF0C8', lw: 5, seed: 1230, stroke: INK, amp: 0.2 });
    G.ellipse(ctx, -10, -6, 6, 4, { fill: '#FFFFFF', lw: 0, seed: 1231 });
    ctx.restore();
  };
  // the sapling that grows from the seed. g 0..4: shoot, leaves, baby trunk + tiny canopy, fruit; H = height of the top
  Set.sapling = (ctx, sp) => {
    if (!sp || sp.g <= 0) return null;
    const x = sp.x, g = sp.g, H = sp.H, bark = '#A0592E';
    // mound
    G.ellipse(ctx, x, GR + 4, 70, 22, { fill: '#B07A3E', lw: 5, seed: 1240, stroke: INK });
    const k1 = Math.min(1, g), k2 = Math.min(1, Math.max(0, g - 1)), k3 = Math.min(1, Math.max(0, g - 2)), k4 = Math.min(1, Math.max(0, g - 3));
    const topY = GR - lerp(90 * k1, H, k3);
    const lw = lerp(12, 30, k3);
    G.limb(ctx, [[x, GR], [x + 6 * Math.sin(G.t * 3) * (1 - k3), lerp(GR, topY, 0.5)], [x, topY]], { color: k3 > 0.1 ? bark : '#6DBA3A', lw, ink: INK, outline: 5, seed: 1241 });
    // two baby leaves unfold
    if (k2 > 0 && k3 < 1) for (const sd of [-1, 1]) { ctx.save(); ctx.translate(x, lerp(GR - 70, topY + 30, k3)); ctx.rotate(sd * lerp(0.1, 0.9, k2)); ctx.scale(sd * k2, k2); G.shape(ctx, [[0, 0], [24, -26], [62, -22], [40, 4]], { fill: '#7CC64A', lw: 4.5, seed: 1242 + sd, stroke: INK, amp: 0.2 }); ctx.restore(); }
    // tiny canopy
    if (k3 > 0) for (const [dx, dy, r, kk] of [[-50, 6, 56, 1], [0, -22, 66, 2], [52, 6, 54, 3]]) G.ellipse(ctx, x + dx * k3, topY + dy * k3, r * k3, r * 0.7 * k3, { fill: kk === 2 ? '#7CC64A' : '#4FA83A', lw: 5, seed: 1245 + kk, stroke: INK, amp: 0.3 });
    // the new fruit swells at the side of the canopy (returned so Giffy can reach for it)
    return { top: [x, topY], fruit: k4 > 0 ? { x: x - 70, y: topY + 64, r: 58 * k4 } : null, hang: [x - 66, topY + 18] };
  };
  // a ripple across the grass, travelling from x0 to x1 (k 0..1)
  Set.ripple = (ctx, x0, x1, k, a = 1) => {
    if (k <= 0 || k >= 1) return;
    const x = lerp(x0, x1, k);
    for (let i = 0; i < 3; i++) { const xx = x + (x1 > x0 ? -1 : 1) * i * 60; ctx.save(); ctx.globalAlpha = a * (1 - i * 0.3); G.line(ctx, [[xx - 40, GR + 2], [xx, GR - 26 + i * 6], [xx + 40, GR + 2]], { lw: 7, color: '#5FA82E', seed: 1250 + i }); ctx.restore(); }
  };
  // dust puffs on landing at (x, y), k 0..1
  Set.dust = (ctx, x, y, k, big = 1) => {
    if (k <= 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha = 0.9 * (1 - k);
    for (let i = 0; i < 6; i++) { const sd = i < 3 ? -1 : 1, j = i % 3; G.ellipse(ctx, x + sd * (110 + 110 * k + j * 46) * big, y - 16 - j * 16 - 20 * k, (22 + 22 * k) * big, (18 + 16 * k) * big, { fill: '#F3E6C4', lw: 4, seed: 1260 + i, stroke: INK }); }
    ctx.restore();
  };
  // a bonk: impact lines + three small stars that pop out and fade (never circling)
  Set.bonk = (ctx, x, y, k, dir = 0, big = 1) => {
    if (k < 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha = 1 - k * k;
    if (k < 0.35) for (let i = 0; i < 7; i++) { const a = dir + (i - 3) * 0.42; G.line(ctx, [[x + Math.cos(a) * (40 + 60 * k) * big, y + Math.sin(a) * (40 + 60 * k) * big], [x + Math.cos(a) * (90 + 110 * k) * big, y + Math.sin(a) * (90 + 110 * k) * big]], { lw: 9, color: INK, seed: 1270 + i }); }
    for (let i = 0; i < 3; i++) { const a = dir - 1.1 + i * 1.1, d = (60 + 110 * Math.sqrt(k)) * big; G.star(ctx, x + Math.cos(a) * d, y + Math.sin(a) * d - 20 * k, 26 * big * (1 - 0.4 * k), { fill: '#FFE04A', seed: 1280 + i, lw: 4, rot: k * 0.6 }); }
    ctx.restore();
  };
  // a fluffy white cloud (also his pillow); split > 0 bursts it apart as his head pops through
  Set.cloud = (ctx, c) => {
    if (!c || (c.a ?? 1) <= 0) return;
    ctx.save(); ctx.globalAlpha = c.a ?? 1; ctx.translate(c.x, c.y); ctx.scale((c.s ?? 1) * (1 + (c.squash ?? 0) * 0.5), (c.s ?? 1) * (1 - (c.squash ?? 0)));
    if (c.bite) { ctx.beginPath(); ctx.rect(-400, -400, 800, 800); ctx.moveTo(c.bite.x + c.bite.r, c.bite.y); ctx.ellipse(c.bite.x, c.bite.y, c.bite.r, c.bite.r * 0.9, 0, 0, Math.PI * 2, true); ctx.clip('evenodd'); }
    const fill = c.tint ? mixC('#FFFFFF', '#FFE0E8', c.tint) : '#FFFFFF';
    const puffs = [[-120, 14, 66], [-52, -30, 82], [40, -38, 78], [116, 6, 62], [0, 22, 88]];
    const sp = c.split ?? 0;
    for (const [px, py, r] of puffs) G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp), r * 0.76 * (1 - 0.2 * sp), { fill, lw: 0, seed: (c.seed ?? 860) + px });
    for (const [px, py, r] of puffs) { ctx.save(); G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp), r * 0.76 * (1 - 0.2 * sp), { lw: 6, seed: (c.seed ?? 860) + px + 1, stroke: INK }); ctx.restore(); }
    // repaint the inside so only the outer outline shows (a single puffy silhouette)
    for (const [px, py, r] of puffs) G.ellipse(ctx, px + sp * Math.sign(px || 1) * 70, py - sp * 24, r * (1 - 0.2 * sp) - 5, r * 0.76 * (1 - 0.2 * sp) - 5, { fill, lw: 0, seed: (c.seed ?? 860) + px + 2 });
    if (c.bite) { ctx.save(); ctx.beginPath(); for (const [px, py, r] of puffs) { ctx.moveTo(px + r, py); ctx.ellipse(px, py, r, r * 0.76, 0, 0, Math.PI * 2); } ctx.clip(); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.beginPath(); ctx.ellipse(c.bite.x, c.bite.y, c.bite.r, c.bite.r * 0.9, 0, 0, Math.PI * 2); ctx.stroke(); ctx.restore(); }
    ctx.restore();
  };
  // ---------------- BOO!: the burrows ----------------
  // Nine holes {x, y, rx}: ry = rx * 0.32. A left, B front centre, C right, D behind his rump, E under his chin; F..I dress the field.
  Set.HOLES = {
    A: { x: 135, y: 1630, rx: 100 }, B: { x: 650, y: 1530, rx: 128 }, C: { x: 915, y: 1665, rx: 100 },
    D: { x: 110, y: 1400, rx: 128 }, E: { x: 900, y: 1420, rx: 100 },
    F: { x: 215, y: 1240, rx: 80 }, G: { x: 780, y: 1238, rx: 80 }, H: { x: 715, y: 1132, rx: 70 }, I: { x: 385, y: 1690, rx: 92 },
  };
  const DIRT = '#C9955A', DIRT_D = '#A87440', HOLE = '#3A2416';
  // the inner opening and the dirt mound ring, both sized by st.stretch (rim stretch) and st.tent (rim lifted up)
  const holeDims = (h, st = {}) => { const k = 1 + (st.stretch ?? 0); return { rx: h.rx * k, ry: h.rx * 0.32 * (1 + 0.6 * (st.stretch ?? 0)), orx: h.rx * k * 1.28, ory: h.rx * 0.32 * 1.75 * (1 + 0.4 * (st.stretch ?? 0)), lift: 26 * (st.tent ?? 0) }; };
  // back half: the mound ring and the dark opening (drawn before anything that comes out of the hole)
  Set.holeBack = (ctx, h, st = {}) => {
    const d = holeDims(h, st), y = h.y - d.lift;
    G.ellipse(ctx, h.x, y, d.orx, d.ory, { fill: DIRT, lw: 5, seed: 1400 + h.rx, stroke: INK, amp: 0.25 });
    if (d.lift > 1) G.shape(ctx, [[h.x - d.orx, y], [h.x - d.orx * 0.5, y + d.lift * 0.3], [h.x + d.orx * 0.5, y + d.lift * 0.3], [h.x + d.orx, y], [h.x + d.orx * 0.9, h.y + d.ory * 0.6], [h.x - d.orx * 0.9, h.y + d.ory * 0.6]], { fill: DIRT_D, lw: 5, seed: 1405, stroke: INK, amp: 0.2 });
    G.ellipse(ctx, h.x, y, d.rx, d.ry, { fill: HOLE, lw: 5, seed: 1410 + h.rx, stroke: INK, amp: 0.15 });
    ctx.save(); ctx.globalAlpha = 0.35; G.ellipse(ctx, h.x, y - d.ry * 0.35, d.rx * 0.8, d.ry * 0.45, { fill: '#1E120A', lw: 0, seed: 1412 }); ctx.restore();
  };
  // front lip: the near half of the mound ring, drawn over whatever is in the hole
  Set.holeFront = (ctx, h, st = {}) => {
    const d = holeDims(h, st), y = h.y - d.lift, pts = [];
    for (let i = 0; i <= 24; i++) { const a = Math.PI * i / 24; pts.push([h.x - Math.cos(a) * d.orx, y + Math.sin(a) * d.ory]); }
    for (let i = 24; i >= 0; i--) { const a = Math.PI * i / 24; pts.push([h.x - Math.cos(a) * d.rx, y + Math.sin(a) * d.ry]); }
    ctx.save(); ctx.fillStyle = DIRT; ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineJoin = 'round';
    ctx.beginPath(); for (let i = 0; i <= 24; i++) { const a = Math.PI * i / 24, x = h.x - Math.cos(a) * d.orx, yy = y + Math.sin(a) * d.ory; i ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); } ctx.stroke();
    ctx.beginPath(); for (let i = 0; i <= 24; i++) { const a = Math.PI * i / 24, x = h.x - Math.cos(a) * d.rx, yy = y + Math.sin(a) * d.ry; i ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); } ctx.stroke();
    // a few crumbs on the lip
    for (const [dx, k] of [[-0.55, 1], [0.1, 2], [0.62, 3]]) G.ellipse(ctx, h.x + dx * d.orx * 0.92, y + d.ory * 0.72 + (k % 2) * 4, 7, 5, { fill: DIRT_D, lw: 2.5, seed: 1420 + k, stroke: INK });
    ctx.restore();
  };
  // clip to "above the front lip" of the given holes (call inside save/restore; coordinates are world)
  Set.holeClip = (ctx, holes, sts = {}) => {
    ctx.beginPath(); ctx.rect(-3000, -3000, 7000, 7000);
    for (const h of holes) {
      const d = holeDims(h, sts[h.id] || {}), y = h.y - d.lift, rx = d.rx * 0.96, ry = d.ry * 0.9;
      ctx.moveTo(h.x - rx, y);
      for (let i = 1; i <= 24; i++) { const a = Math.PI * i / 24; ctx.lineTo(h.x - Math.cos(a) * rx, y + Math.sin(a) * ry); }
      ctx.lineTo(h.x + rx, y + 4000); ctx.lineTo(h.x - rx, y + 4000); ctx.closePath();
    }
    ctx.clip('evenodd');
  };
  // a ring of dust puffs round a hole when something pops in or out (k 0..1)
  Set.dustRing = (ctx, h, k, big = 1) => {
    if (k <= 0 || k >= 1) return;
    ctx.save(); ctx.globalAlpha = 0.95 * (1 - k * k);
    for (let i = 0; i < 8; i++) {
      const a = i * Math.PI / 4 + 0.3, r = (1.05 + 0.55 * k) * h.rx * big;
      G.ellipse(ctx, h.x + Math.cos(a) * r, h.y + Math.sin(a) * r * 0.36 - 14 * k, (16 + 12 * k) * big, (13 + 9 * k) * big, { fill: '#F3E6C4', lw: 3.5, seed: 1430 + i, stroke: INK });
    }
    ctx.restore();
  };
  // the underground bump: a mound in the ground with a shade line, tilting grass tufts and crumbs. b {x, y, w, a, dir}
  Set.burrowBump = (ctx, b) => {
    if (!b || (b.a ?? 1) <= 0.01) return;
    const w = b.w * (b.a ?? 1), hgt = w * 0.42, tilt = (b.dir ?? 0) * 0.25;
    ctx.save(); ctx.translate(b.x, b.y);
    G.shape(ctx, [[-w, 4], [-w * 0.7, -hgt * 0.55], [-w * 0.3, -hgt * 0.95], [w * 0.15, -hgt], [w * 0.55, -hgt * 0.7], [w * 0.85, -hgt * 0.25], [w, 4]], { fill: '#D2A267', lw: 5, seed: 1440 + Math.round(b.w), stroke: INK, amp: 0.3 });
    ctx.save(); ctx.globalAlpha = 0.5; G.line(ctx, [[-w * 0.6, -hgt * 0.15], [0, -hgt * 0.32], [w * 0.6, -hgt * 0.1]], { lw: 5, color: '#A87440', seed: 1445 }); ctx.restore();
    for (const [dx, k] of [[-0.35, 1], [0.25, 2]]) { const x = dx * w, y = -hgt * 0.85; ctx.save(); ctx.translate(x, y); ctx.rotate(tilt + dx * 0.6); G.shape(ctx, [[-10, 0], [-6, -18], [-2, -3], [2, -22], [6, -3], [10, -16], [12, 0]], { fill: '#5FA82E', lw: 3, seed: 1446 + k, stroke: INK, amp: 0.2 }); ctx.restore(); }
    for (const [dx, k] of [[-1.05, 1], [1.08, 2], [0.9, 3]]) G.ellipse(ctx, dx * w, -2 - (k === 3 ? 14 : 0), 7, 5, { fill: DIRT, lw: 2.5, seed: 1450 + k, stroke: INK });
    ctx.restore();
  };
  // the little round tree he hides behind: a thin trunk and one leafy ball. t {x, y (ground), r, cy (ball centre), shake}
  Set.bushTree = (ctx, t) => {
    const sh = (t.shake ?? 0) * Math.sin(G.t * 50);
    G.limb(ctx, [[t.x, t.y], [t.x + 4, (t.y + t.cy) / 2], [t.x + sh * 0.3, t.cy + t.r * 0.5]], { color: '#A0592E', lw: 30, ink: INK, outline: 5, seed: 1460 });
    const x = t.x + sh;
    G.ellipse(ctx, x, t.cy, t.r, t.r * 0.94, { fill: '#4FA83A', lw: 6, seed: 1461, stroke: INK, amp: 0.35 });
    for (const [dx, dy, r, k] of [[-0.42, -0.3, 0.34, 1], [0.3, -0.42, 0.3, 2], [0.38, 0.22, 0.28, 3], [-0.3, 0.34, 0.26, 4], [0.0, -0.02, 0.3, 5]]) G.ellipse(ctx, x + dx * t.r, t.cy + dy * t.r, r * t.r, r * t.r * 0.8, { fill: '#7CC64A', lw: 0, seed: 1462 + k, amp: 0.3 });
    for (let i = 0; i < 9; i++) { const a = i * 0.7 + 0.4, rr = t.r * (0.35 + 0.5 * G.rnd(1470, i)); G.line(ctx, [[x + Math.cos(a) * rr - 8, t.cy + Math.sin(a) * rr], [x + Math.cos(a) * rr, t.cy + Math.sin(a) * rr - 8], [x + Math.cos(a) * rr + 8, t.cy + Math.sin(a) * rr]], { lw: 4, color: '#2F7A2A', seed: 1480 + i }); }
  };

  // camera: frame world point (cx, cy) at zoom (1 = the whole 1080 x 1920 master)
  Set.cam = (ctx, cx, cy, zoom, fn) => {
    ctx.save();
    ctx.translate(G.W / 2, G.H / 2); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy);
    fn(ctx);
    ctx.restore();
  };
})();
