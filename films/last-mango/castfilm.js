Studio.film({
  draw(ctx, t) {
    G.bg(ctx, '#F3E7C9');
    ctx.fillStyle = '#CDB98F'; ctx.fillRect(0, 1700, G.W, 220);
    const rows = [
      [{ eyes: 'normal', mouth: 'smile' }, { eyes: 'wide', mouth: 'o', brows: 'up', pawsUp: 1 }, { eyes: 'narrow', brows: 'angry', mouth: 'grit' }],
      [{ eyes: 'dizzy', mouth: 'open', ears: 0.6 }, { eyes: 'normal', brows: 'sad', mouth: 'frown', ears: 1 }, { rear: 1, pawsUp: 1, eyes: 'happy', mouth: 'grin' }],
    ];
    rows.forEach((r, i) => r.forEach((o, j) => Ch.bola(ctx, { x: 190 + j * 340, y: 330 + i * 330, s: 1.15, seed: 100 + j * 7, ...o })));
    Ch.bola(ctx, { x: 200, y: 1000, s: 1.2, ball: true, spin: 0.6, tail: 1, peek: 1, eyes: 'dizzy' });
    Ch.bola(ctx, { x: 470, y: 1000, s: 1.2, ball: true, spin: 0 });
    Ch.mango(ctx, 760, 900, 1.3, 900, { glow: 1 });
    const pr = [{ eyes: 'normal', brows: 'smug' }, { beakOpen: 1, headRot: 0.6, eyes: 'closed' }, { eyes: 'wide', brows: 'up', wingsHug: 1 }];
    pr.forEach((o, j) => Ch.pico(ctx, { x: 160 + j * 340, y: 1400, s: 1.1, seed: 300 + j, ...o }));
    Ch.pico(ctx, { x: 200, y: 1820, s: 1.0, tip: 1, legsKick: 0.2, eyes: 'wide' });
    Ch.pico(ctx, { x: 560, y: 1760, s: 1.0, pose: 'fly', flap: 0.2, eyes: 'normal', mango: true });
    Ch.pico(ctx, { x: 880, y: 1820, s: 1.0, wings: 1, eyes: 'happy' });
  },
});
