// The jungle-ruins clearing, laid out in "world" pixels of the master wide shot (1080 x 1920).
// Every shot is a camera framing of this one world (Set.cam), so nothing drifts between shots.
(function () {
  const G = globalThis.G;
  const L = {
    ground: 1400,
    stone: { x: 200, w: 145, top: 1060 },           // tally-mark standing stone
    tree: { x: 175, top: 470 },                    // thin mango tree
    mangoHang: [300, 760],                         // where the mango hangs (centre)
    steps: [[360, 780, 1310], [500, 780, 1220], [640, 780, 1130]], // [x0, x1, top], bottom step first
    pillar: { x0: 780, x1: 920, top: 1000 },
    ballR: 40,
    balls: [[400, 1310], [540, 1220], [680, 1130]], // carved stone balls: centre x, resting y (bottom)
    wallTop: 640, stub: { x0: -80, x1: 40, top: 760 },
  };
  L.capTop = L.pillar.top - 22;
  L.dish = [790, L.capTop - 24];                    // dish centre when sitting on the pillar
  L.crackX = 724;                                   // the crack in the top step's tread
  const P = {
    wall: '#B9B29A', wallDark: '#8A836D', wallLight: '#D3CCB4', moss: '#8FB36B', ground: '#C99A66', groundDark: '#A87C4C',
    stone: '#C9C2AE', stoneMid: '#A39C88', stoneDark: '#6F6A5C', bark: '#7A5233', leaf: '#3E9B4F', leafLight: '#6CBF6A', vine: '#2F7D5B',
  };
  const Set = { L, P };

  function sky(ctx) {
    const g = ctx.createLinearGradient(0, 0, 0, L.ground);
    g.addColorStop(0, '#BFE9E0'); g.addColorStop(1, '#FFF3C9');
    ctx.fillStyle = g; ctx.fillRect(-600, -600, 2280, L.ground + 600);
    for (let i = 0; i < 18; i++) {
      const x = -400 + i * 120, y = 300 + (i % 3) * 70;
      G.ellipse(ctx, x, y, 150, 120, { fill: i % 2 ? '#7DBB86' : '#69AD7A', lw: 0, seed: 40 + i, second: false });
    }
    for (let i = 0; i < 14; i++) {
      const x = -400 + i * 150, y = 120 + (i % 2) * 90;
      G.ellipse(ctx, x, y, 175, 150, { fill: i % 2 ? '#5FA572' : '#4F9566', lw: 3, seed: 70 + i, stroke: '#3D6E50' });
    }
  }
  // ripple(x) -> vertical lift of the loose top course at x (the wall shaking)
  function wall(ctx, ripple) {
    const top = L.wallTop;
    const pts = [[-600, L.ground], [-600, top + 40]];
    for (let x = -600; x <= 1680; x += 60) pts.push([x, top + 30 + (G.rnd(x, 3) * 40 - 14)]);
    pts.push([1680, L.ground]);
    const w = G.shape(ctx, pts, { fill: P.wall, lw: 5, seed: 101, stroke: '#3A2A22' });
    ctx.save(); ctx.beginPath(); G.path(ctx, w); ctx.clip();
    for (let row = 0; row < 12; row++) {
      const y = top + 60 + row * 64, off = row % 2 ? 0 : 70;
      for (let x = -600 + off; x < 1680; x += 140) G.rrect(ctx, x + 4, y + 4, 130, 56, 10, { fill: G.rnd(x, y) > 0.7 ? P.wallLight : P.wall, lw: 2.5, seed: 120 + row * 13 + x, stroke: P.wallDark });
    }
    ctx.restore();
    // the loose top course: one row of stones that visibly ripples when the wall is hit
    for (let x = -40; x < L.pillar.x0 + 120; x += 92) {
      const dy = ripple ? ripple(x) : 0;
      G.rrect(ctx, x, top + 2 - dy, 86, 44, 9, { fill: G.rnd(x, 9) > 0.5 ? P.wallLight : '#C6BFA6', lw: 3.5, seed: 140 + x, stroke: '#4A3F30' });
    }
    // vines + moss
    for (const [vx, len] of [[140, 300], [520, 250], [980, 360]]) {
      const v = []; for (let k = 0; k <= 8; k++) v.push([vx + Math.sin(k * 0.9) * 12, top + 20 + k * (len / 8)]);
      G.line(ctx, v, { lw: 6, color: P.vine, seed: 150 + vx });
      for (let k = 1; k < 8; k += 2) G.ellipse(ctx, v[k][0] + 12, v[k][1], 14, 8, { fill: P.leafLight, lw: 2.5, seed: 160 + vx + k });
    }
  }
  function groundLayer(ctx) {
    ctx.fillStyle = P.ground; ctx.fillRect(-600, L.ground, 2280, 1200);
    for (let i = 0; i < 9; i++) G.rrect(ctx, -200 + i * 180 + (i % 2) * 40, L.ground + 40 + (i % 3) * 70, 120, 34, 12, { fill: '#B98A5A', lw: 2.5, seed: 175 + i, stroke: '#8E6A42' });
    G.line(ctx, [[-600, L.ground], [1680, L.ground]], { lw: 5, seed: 170, color: '#3A2A22' });
    for (let i = 0; i < 16; i++) { const x = -120 + i * 85; G.line(ctx, [[x, L.ground], [x + 8, L.ground - 24], [x + 14, L.ground]], { lw: 4, color: P.moss, seed: 200 + i }); }
  }
  function stub(ctx) {
    const { x0, x1, top } = L.stub;
    G.poly(ctx, [[x0, L.ground], [x0, top + 20], [x0 + 30, top], [x1 - 10, top + 14], [x1, top + 50], [x1 + 6, L.ground]], { fill: '#A9A28A', lw: 5, seed: 205, hatch: { color: 'rgba(60,40,20,0.15)', gap: 8 }, stroke: '#3A2A22' });
    for (let k = 1; k < 10; k++) G.line(ctx, [[x0 + 4, top + k * 70], [x1 - 2, top + k * 70 + 6]], { lw: 3, color: P.wallDark, seed: 206 + k });
  }
  function steps(ctx) {
    for (let i = L.steps.length - 1; i >= 0; i--) {
      const [x0, x1, top] = L.steps[i];
      G.rrect(ctx, x0, top, x1 - x0, L.ground - top + 4, 6, { fill: i % 2 ? P.stone : '#D2CBB6', lw: 5, seed: 210 + i, hatch: { color: 'rgba(60,40,20,0.12)', gap: 8 }, stroke: '#3A2A22' });
    }
    // the crack in the top step (Pico's beak wedges here)
    G.line(ctx, [[L.crackX - 8, L.steps[2][2]], [L.crackX + 4, L.steps[2][2] + 30], [L.crackX - 4, L.steps[2][2] + 60]], { lw: 5, color: '#4A3A28', seed: 219 });
  }
  function pillar(ctx, jolt) {
    const { x0, x1, top } = L.pillar;
    ctx.save(); ctx.translate(jolt * 10, -Math.abs(jolt) * 6);
    G.rrect(ctx, x0, top, x1 - x0, L.ground - top, 8, { fill: P.stone, lw: 5, seed: 230, hatch: { color: 'rgba(60,40,20,0.14)', gap: 8 }, stroke: '#3A2A22' });
    for (let k = 1; k < 8; k++) G.line(ctx, [[x0 + 10, top + k * 64], [x1 - 10, top + k * 64 + 4]], { lw: 3, color: P.stoneMid, seed: 231 + k });
    G.rrect(ctx, x0 - 14, L.capTop, x1 - x0 + 28, 24, 6, { fill: '#D2CBB6', lw: 5, seed: 240, stroke: '#3A2A22' });
    G.poly(ctx, [[x0 - 14, L.capTop + 24], [x0 - 14, L.capTop + 4], [x0 + 16, L.capTop + 24]], { fill: P.stoneMid, lw: 3, seed: 241 });
    ctx.restore();
  }
  function tree(ctx, leafJump, bare) {
    const { x, top } = L.tree;
    G.limb(ctx, [[x, L.ground], [x - 8, 1150], [x + 12, 900], [x, top + 110]], { color: P.bark, lw: 30, seed: 250 });
    G.limb(ctx, [[x + 4, 760], [L.mangoHang[0] - 4, L.mangoHang[1] - 90]], { color: P.bark, lw: 14, seed: 251 });
    if (!bare) G.line(ctx, [[L.mangoHang[0] - 4, L.mangoHang[1] - 92], [L.mangoHang[0], L.mangoHang[1] - 52]], { lw: 5, color: '#5B3A1E', seed: 252 });
    for (let i = 0; i < 7; i++) {
      const a = -2.7 + i * 0.4, j = leafJump * (14 + 8 * Math.sin(i * 1.7));
      G.ellipse(ctx, x + 20 + Math.cos(a) * 150, top + 70 + Math.sin(a) * 80 - j, 84, 50, { fill: i % 2 ? P.leaf : P.leafLight, lw: 4, seed: 260 + i, stroke: '#24563A' });
    }
  }
  // tally stone: marks in bundles of five, the bottom strip left blank; `extra` scratched marks in the strip
  Set.tallyStone = (ctx, extra = 0, k = 1) => {
    const { x, w, top } = L.stone;
    G.poly(ctx, [[x, L.ground], [x + 8, top + 30], [x + 30, top], [x + w - 20, top + 6], [x + w, top + 40], [x + w + 6, L.ground]],
      { fill: P.stoneDark, lw: 5, seed: 280, stroke: '#3A2A22' });
    let n = 0;
    for (let row = 0; row < 8; row++) for (let gx = 0; gx < 4; gx++) {
      const bx = x + 16 + gx * 34, by = top + 40 + row * 30;
      for (let q = 0; q < 5; q++, n++) {
        if (q < 4) G.line(ctx, [[bx + q * 6, by], [bx + q * 6 + 2, by + 20]], { lw: 3.5, color: '#F3EBD8', seed: 300 + n });
        else G.line(ctx, [[bx - 4, by + 16], [bx + 24, by + 3]], { lw: 3.5, color: '#F3EBD8', seed: 300 + n });
      }
    }
    if (extra > 0) {
      const by = L.ground - 70, bx = x + 70;
      const p = Math.min(1, extra);
      G.line(ctx, [[bx, by], [bx + 2, by + 26 * p]], { lw: 5, color: '#FFFFFF', seed: 399 });
    }
  };

  Set.back = (ctx, o = {}) => {
    sky(ctx); wall(ctx, o.ripple); groundLayer(ctx); tree(ctx, o.leafJump || 0, o.bare); stub(ctx); steps(ctx); pillar(ctx, o.jolt || 0);
  };
  Set.stoneBall = (ctx, x, yBottom, seed = 400, spin = 0, sq = 0) => {
    const r = L.ballR;
    ctx.save(); ctx.translate(x, yBottom); ctx.scale(1 + sq, 1 - sq); ctx.translate(0, -r); ctx.rotate(spin);
    G.ellipse(ctx, 0, 0, r, r, { fill: '#B5AD95', lw: 5, seed, hatch: { color: 'rgba(60,40,20,0.15)', gap: 7 }, stroke: '#3A2A22' });
    const sp = []; for (let i = 0; i <= 20; i++) { const a = i * 0.55, rr = r * 0.62 * (i / 20); sp.push([Math.cos(a) * rr, Math.sin(a) * rr]); }
    G.line(ctx, sp, { lw: 3.5, color: '#7A735F', seed: seed + 1, step: 5 });
    ctx.restore();
    ctx.fillStyle = 'rgba(30,20,10,0.2)'; ctx.beginPath(); ctx.ellipse(x, yBottom + 2, r * 0.9, 7, 0, 0, Math.PI * 2); ctx.fill();
  };
  Set.dish = (ctx, x, y, rot = 0, seed = 420) => {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
    G.poly(ctx, [[-58, -14], [58, -14], [44, 10], [-44, 10]], { fill: '#C7B99C', lw: 5, seed, step: 12, stroke: '#3A2A22' });
    G.line(ctx, [[-50, -6], [50, -6]], { lw: 3, color: '#8B7E66', seed: seed + 1 });
    G.rrect(ctx, -20, 10, 40, 12, 4, { fill: '#B3A587', lw: 4, seed: seed + 2, stroke: '#3A2A22' });
    ctx.restore();
  };
  // camera: frame world point (cx, cy) at zoom (1 = the whole 1080 x 1920 master)
  Set.cam = (ctx, cx, cy, zoom, fn) => {
    ctx.save();
    ctx.translate(G.W / 2, G.H / 2); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy);
    fn(ctx);
    ctx.restore();
  };
  globalThis.Set_ = Set;
})();
