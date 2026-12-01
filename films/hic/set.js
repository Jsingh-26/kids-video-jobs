// The one world of HIC!: a savanna at dusk, an acacia tree, a cloud pillow, the sun (later the moon).
// Master is 1080 x 1920; the sky continues upward to y = -1400 for the cannon shot.
// Every shot is a camera framing of this world (Set.cam), so nothing drifts between shots.
(function () {
  const G = globalThis.G;
  const Set = (globalThis.Set_ = {});
  const INK = '#2A1A14';
  const GR = 1620;
  Set.GR = GR;
  Set.TREE = { x: 880, top: 690 };
  const lerp = (a, b, k) => a + (b - a) * k;
  const mixC = (a, b, k) => {
    const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`;
  };

  // st: night 0..1, sun {x,y,gone 0..1,squash}, leaves 0..1 (canopy fullness), stars 0..1, moon {x,y,a}
  Set.sky = (ctx, st) => {
    const n = st.night ?? 0;
    const g = ctx.createLinearGradient(0, -1400, 0, GR);
    g.addColorStop(0, mixC('#5B4BA8', '#0E1238', n));
    g.addColorStop(0.45, mixC('#B06AB3', '#1B2357', n));
    g.addColorStop(0.75, mixC('#F59E62', '#2B3A6E', n));
    g.addColorStop(1, mixC('#FFD27A', '#3A4A7A', n));
    ctx.fillStyle = g; ctx.fillRect(-2000, -1400, 5080, GR + 1400);
    // stars
    if ((st.stars ?? 0) > 0) {
      ctx.save(); ctx.globalAlpha = st.stars;
      for (let i = 0; i < 70; i++) {
        const x = G.rnd(11, i) * 1500 - 210, y = G.rnd(12, i) * 2400 - 1400, tw = 0.6 + 0.4 * Math.sin(G.t * 3 + i);
        if (y > 1250) continue;
        ctx.globalAlpha = st.stars * tw;
        G.star(ctx, x, y, 5 + G.rnd(13, i) * 9, { fill: '#FFF3B0', lw: 0, seed: 700 + i });
      }
      ctx.restore();
    }
    // sun
    const sun = st.sun;
    if (sun && (sun.gone ?? 0) < 1) {
      ctx.save(); ctx.translate(sun.x, sun.y); ctx.rotate(sun.rot ?? 0); ctx.scale(1 + (sun.squash ?? 0), 1 - (sun.squash ?? 0) * 0.6);
      ctx.globalAlpha = 0.35; G.ellipse(ctx, 0, 0, 190, 190, { fill: '#FFE7A0', lw: 0, seed: 801 }); ctx.globalAlpha = 1;
      G.ellipse(ctx, 0, 0, 130, 130, { fill: '#FFB43C', lw: 5, seed: 802, stroke: '#C2611E' });
      // the sun has a sleepy face too, and an "ow" face when hit
      if (sun.face === 'ow') {
        G.line(ctx, [[-50, -30], [-26, -14], [-50, 2]], { lw: 6, color: '#8A3A10', seed: 803 });
        G.line(ctx, [[50, -30], [26, -14], [50, 2]], { lw: 6, color: '#8A3A10', seed: 804 });
        G.ellipse(ctx, 0, 44, 18, 22, { fill: '#8A3A10', lw: 0, seed: 805 });
      } else {
        G.line(ctx, [[-56, -16], [-36, -6], [-16, -16]], { lw: 6, color: '#8A3A10', seed: 803 });
        G.line(ctx, [[16, -16], [36, -6], [56, -16]], { lw: 6, color: '#8A3A10', seed: 804 });
        G.line(ctx, [[-22, 38], [0, 50], [22, 38]], { lw: 6, color: '#8A3A10', seed: 805 });
      }
      ctx.restore();
    }
  };

  Set.moon = (ctx, m) => {
    if (m && (m.a ?? 1) > 0) { ctx.save(); ctx.globalAlpha = m.a ?? 1; ctx.translate(m.x, m.y); ctx.rotate(m.rot ?? -0.35);
      ctx.globalAlpha *= 0.12; G.ellipse(ctx, 0, 0, 200, 200, { fill: '#FFF6C8', lw: 0, seed: 811 }); ctx.globalAlpha /= 0.12;
      // crescent: big disc minus offset disc, drawn as a closed outline
      const pts = [];
      for (let i = 0; i <= 40; i++) { const a = -Math.PI / 2 + (i / 40) * Math.PI; pts.push([Math.cos(a) * 160, Math.sin(a) * 160]); }
      for (let i = 40; i >= 0; i--) { const a = -Math.PI / 2 + (i / 40) * Math.PI; pts.push([Math.cos(a) * 82 + 8, Math.sin(a) * 160]); }
      G.shape(ctx, pts, { fill: '#FFF0A6', lw: 5, seed: 812, stroke: '#C9A43C' });
      ctx.restore();
    }
  };

  Set.land = (ctx, st) => {
    const n = st.night ?? 0;
    // far hills
    G.shape(ctx, [[-1200, GR - 40], [-600, GR - 240], [-100, GR - 150], [300, GR - 290], [760, GR - 170], [1200, GR - 320], [2200, GR - 120], [2200, GR + 10], [-1200, GR + 10]], { fill: mixC('#C9805A', '#2A2F5A', n), lw: 0, seed: 820, amp: 3 });
    G.shape(ctx, [[-1200, GR - 10], [-300, GR - 120], [420, GR - 70], [1000, GR - 140], [2200, GR - 60], [2200, GR + 10], [-1200, GR + 10]], { fill: mixC('#D99A5E', '#33406E', n), lw: 0, seed: 821, amp: 3 });
    // ground
    ctx.fillStyle = mixC('#E3B25E', '#3E4F7A', n); ctx.fillRect(-2000, GR, 5080, 1400);
    G.line(ctx, [[-2000, GR], [3080, GR]], { lw: 5, color: mixC('#9C6A2E', '#232C4E', n), seed: 822, step: 40 });
    for (let i = 0; i < 26; i++) {
      const x = -600 + i * 97 + G.rnd(830, i) * 40, y = GR + 30 + G.rnd(831, i) * 220;
      G.line(ctx, [[x - 12, y], [x - 4, y - 26], [x + 2, y], [x + 10, y - 22], [x + 14, y]], { lw: 4, color: mixC('#B9853C', '#2B3760', n), seed: 840 + i, step: 8 });
    }
  };

  // the acacia: trunk + flat canopy; leaves 0..1 = how full the canopy is
  Set.tree = (ctx, st) => {
    const T = Set.TREE, n = st.night ?? 0, lv = st.leaves ?? 1, sh = st.treeShake ?? 0;
    const bark = mixC('#7A4A28', '#2A2440', n);
    ctx.save(); ctx.translate(Math.sin(G.t * 60) * sh, 0);
    G.limb(ctx, [[T.x + 10, GR + 6], [T.x - 6, GR - 300], [T.x + 20, T.top + 60]], { color: bark, lw: 54, seed: 850 });
    G.limb(ctx, [[T.x + 4, T.top + 150], [T.x - 110, T.top + 20]], { color: bark, lw: 26, seed: 851 });
    G.limb(ctx, [[T.x + 18, T.top + 110], [T.x + 150, T.top + 10]], { color: bark, lw: 24, seed: 852 });
    if (lv > 0.02) {
      const g1 = mixC('#6FA84A', '#24434A', n), g2 = mixC('#8CC25A', '#2E5355', n);
      ctx.save(); ctx.globalAlpha = Math.min(1, lv * 1.4);
      const k = 0.55 + 0.45 * lv;
      G.ellipse(ctx, T.x, T.top, 300 * k, 90 * k, { fill: g1, lw: 5, seed: 853, stroke: mixC('#3E6A2A', '#152A30', n) });
      G.ellipse(ctx, T.x - 120 * k, T.top - 40 * k, 150 * k, 60 * k, { fill: g2, lw: 4.5, seed: 854, stroke: mixC('#3E6A2A', '#152A30', n) });
      G.ellipse(ctx, T.x + 130 * k, T.top - 30 * k, 140 * k, 55 * k, { fill: g2, lw: 4.5, seed: 855, stroke: mixC('#3E6A2A', '#152A30', n) });
      ctx.restore();
    }
    ctx.restore();
  };
  Set.leaf = (ctx, x, y, rot, seed, n = 0) => {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    G.poly(ctx, [[-22, 0], [0, -11], [22, 0], [0, 10]], { fill: mixC('#7DB852', '#2E5355', n), lw: 3, seed, step: 7, stroke: '#3E6A2A' });
    ctx.restore();
  };
  // the cloud he sleeps on (a pillow at head height)
  Set.cloud = (ctx, c) => {
    if (!c || (c.a ?? 1) <= 0) return;
    ctx.save(); ctx.globalAlpha = c.a ?? 1; ctx.translate(c.x, c.y); ctx.scale(c.s ?? 1, (c.s ?? 1) * (1 - (c.squash ?? 0)));
    const puffs = [[-120, 10, 70], [-50, -30, 85], [40, -36, 80], [115, 4, 65], [0, 20, 90]];
    for (const [px, py, r] of puffs) G.ellipse(ctx, px + (c.split ?? 0) * Math.sign(px) * 60, py - (c.split ?? 0) * 20, r * (1 - 0.25 * (c.split ?? 0)), r * 0.78, { fill: '#FFFFFF', lw: 4.5, seed: 860 + px, stroke: '#9FA7C8' });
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
