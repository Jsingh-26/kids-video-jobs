Studio.film({
  draw(ctx, t) {
    const S = Set_, L = S.L;
    S.back(ctx);
    S.tallyStone(ctx, 37);
    L.balls.forEach(([x, y], i) => S.stoneBall(ctx, x, y, 400 + i * 5));
    S.dish(ctx, L.dish[0], L.dish[1]);
    Ch.mango(ctx, L.dish[0], L.dish[1] - 50, 0.9, 900, {});
    Ch.pico(ctx, { x: 820, y: L.pillar.top - 22, s: 1.0, facing: -1, eyes: 'narrow', brows: 'smug' });
    Ch.bola(ctx, { x: 260, y: L.ground, s: 1.0, rear: 1, pawsUp: 1, eyes: 'wide', look: 1, lookY: -1, mouth: 'o' });
    ctx.strokeStyle = 'rgba(255,0,0,0.6)'; ctx.lineWidth = 3; ctx.strokeRect(G.SAFE.x, G.SAFE.y, G.SAFE.w, G.SAFE.h);
  },
});
