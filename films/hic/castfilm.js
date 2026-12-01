Studio.film({
  draw(ctx, t) {
    G.bg(ctx, '#F3E7C9');
    ctx.fillStyle = '#CDB98F'; ctx.fillRect(0, 1700, G.W, 220);
    const k = +(process.env.CAST || 0);
    if (k === 0) {
      Ch.twigs(ctx, { x: 330, y: 1700, s: 0.95, eyes: 'normal', lid: 0.55, cap: 'on', mouth: 'smile', bumps: [{ u: 0.35, r: 22 }] });
      Ch.twigs(ctx, { x: 800, y: 1700, s: 0.6, eyes: 'wide', mouth: 'hic', cheeks: 1, cap: 'nose', brows: 'up', bumps: [{ u: 0.97, r: 30 }] });
    } else if (k === 1) {
      Ch.twigs(ctx, { x: 330, y: 1700, s: 0.95, eyes: 'normal', lid: 1, cap: 'on', mouth: 'grit', knot: 1, swell: 28, brows: 'angry' });
      Ch.twigs(ctx, { x: 800, y: 1700, s: 0.6, eyes: 'dizzy', mouth: 'o', cap: 'off', zig: 1, neckSquash: 0.7 });
    } else {
      Ch.twigs(ctx, { x: 330, y: 1700, s: 0.95, eyes: 'wide', mouth: 'stuffed', cheeks: 1, cap: 'off', tailUp: 1, bumps: [{ u: 0.5, r: 30 }] });
      Ch.twigs(ctx, { x: 800, y: 1700, s: 0.6, eyes: 'closed', mouth: 'snore', cap: 'on', capFlop: 1, crouch: 0.6, lean: 0.5 });
    }
  },
});
