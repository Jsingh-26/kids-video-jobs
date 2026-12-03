Studio.film({
  draw(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, 1700); g.addColorStop(0, '#4FB6F2'); g.addColorStop(1, '#BFE9FF'); ctx.fillStyle = g; ctx.fillRect(0, 0, G.W, G.H);
    ctx.fillStyle = '#B7DD3A'; ctx.fillRect(0, 1700, G.W, 220);
    const k = +(process.env.CAST || 0);
    if (k === 0) {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'normal', mouth: 'smile', cap: 'off', look: 0.2 });
    } else if (k === 1) {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'wide', mouth: 'hic', cheeks: 0, brows: 'up', bumps: [{ u: 0.5, r: 40 }] });
    } else if (k === 2) {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'normal', lid: 0.55, mouth: 'clamp', cheeks: 1.2, brows: 'angry', knot: 1, swell: 30 });
    } else if (k === 3) {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'closed', mouth: 'snore', headRot: 0.4, lean: 0.25 });
    } else if (k === 4) {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'narrow', brows: 'angry', mouth: 'scary' });
    } else {
      Ch.twigs(ctx, { x: 380, y: 1700, s: 1.0, eyes: 'pin', brows: 'up', mouth: 'o', zig: 1, neckSquash: 0.7, rumpBump: 1, tailUp: 1 });
    }
  },
});
