Studio.film({ draw(ctx, t) {
  const S = Set_; const P = JSON.parse(process.env.POSE || '{}');
  S.cam(ctx, 560, 1180, 1.15, (c) => {
    S.sky(c, { sunset: 0 }); S.land(c, {}); S.tree(c, {});
    S.puddle(c, +(process.env.PX || 700), 1745, null);
    const A = Ch.twigs(c, Object.assign({ x: 330, y: 1620, s: 1, eyes: 'normal', lookY: 1, mouth: 'smile' }, P));
    c.fillStyle = 'red'; c.beginPath(); c.arc(A.head[0], A.head[1], 10, 0, 7); c.fill();
  });
} });
