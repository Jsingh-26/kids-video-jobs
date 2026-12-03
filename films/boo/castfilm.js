// BOO! character sheet: Zip (neutral, expressions, poses) beside Giffy. CAST=0 sheet, CAST=1 sizes.
Studio.film({
  draw(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, 1700); g.addColorStop(0, '#4FB6F2'); g.addColorStop(1, '#BFE9FF'); ctx.fillStyle = g; ctx.fillRect(0, 0, G.W, G.H);
    ctx.fillStyle = '#B7DD3A'; ctx.fillRect(0, 1700, G.W, 220);
    const k = +(process.env.CAST || 0);
    if (k === 0) {
      const ex = [['normal', 'smile', 'stand'], ['wide', 'o', 'up'], ['pop', 'O', 'stand'], ['happy', 'smile', 'giggle'], ['closed', 'puff', 'cover'], ['wink', 'smile', 'salute'], ['normal', 'smile', 'sit'], ['wide', 'smile', 'shade'], ['happy', 'open', 'wave']];
      ex.forEach(([eyes, mouth, pose], i) => { const x = 150 + (i % 3) * 390, y = 330 + Math.floor(i / 3) * 330; Ch.zip(ctx, { x, y, s: 1.2, eyes, mouth, pose, tuft: true, earsUp: eyes === 'pop' ? 1 : 0, brows: eyes === 'pop' || eyes === 'wide' ? 'up' : 'none' }); G.text(ctx, pose + ' / ' + eyes, x, y + 40, { size: 30, fam: 'Inter', align: 'center', boil: 0 }); });
      Ch.zip(ctx, { x: 150, y: 1350, s: 0.96, tint: 1, eyes: 'normal', mouth: 'smile', pose: 'stand' });
      Ch.twigs(ctx, { x: 640, y: 1700, s: 1.0, eyes: 'normal', mouth: 'smile', look: -0.3 });
      Ch.zip(ctx, { x: 330, y: 1700, s: 1, eyes: 'normal', mouth: 'smile', pose: 'stand', tuft: true, look: 0.5, shadow: true });
    } else {
      Ch.twigs(ctx, { x: 420, y: 1700, s: 1.0, eyes: 'wide', mouth: 'o', brows: 'up', earsUpL: 1, earsUpR: 0, dirt: true });
      Ch.zip(ctx, { x: 800, y: 1700, s: 1, eyes: 'pop', mouth: 'O', pose: 'up', tuft: true, earsUp: 1, brows: 'up', shadow: true });
    }
  },
});
