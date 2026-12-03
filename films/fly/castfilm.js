// Character sheet for EGG!: Bola and Pico, neutral + key expressions and poses. CAST=0|1|2 picks the sheet.
Studio.film({
  draw(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, 1080); g.addColorStop(0, '#7CC8F5'); g.addColorStop(1, '#D6F0FF'); ctx.fillStyle = g; ctx.fillRect(0, 0, G.W, G.H);
    ctx.fillStyle = '#E9C98E'; ctx.fillRect(0, 900, G.W, 180);
    const k = +(process.env.CAST || 0);
    const GY = 900;
    if (k === 0) {
      Ch.stoneBall(ctx, { x: 180, y: GY });
      Ch.bola(ctx, { x: 440, y: GY });
      Ch.bola(ctx, { x: 720, y: GY, legs: [1, 1, 1, 1], head: 0.35 });
      Ch.bola(ctx, { x: 1010, y: GY, legs: [1, 1, 1, 1], head: 1, eyes: 'normal', mouth: 'smile', walk: 0.2 });
      Ch.bola(ctx, { x: 1330, y: GY, legs: [1, 1, 1, 1], head: 1, dome: 1, tail: 1, eyes: 'wide', mouth: 'o', earsUp: 1, brows: 'up' });
      Ch.bola(ctx, { x: 1680, y: GY - 120, legs: [1, 1, 1, 1], head: 1, dome: 0.6, tail: 1, eyes: 'pop', mouth: 'oo', earsUp: 1, brows: 'high', legsAir: 1, shadowDy: 120 });
    } else if (k === 1) {
      Ch.pico(ctx, { x: 200, y: GY, eyes: 'normal', crest: 0.2 });
      Ch.pico(ctx, { x: 560, y: GY, eyes: 'pop', crest: 1, brows: 'high', beakOpen: 1, wingUp: 0.6 });
      Ch.pico(ctx, { x: 940, y: GY, eyes: 'happy', crest: 0.4, flush: 1, mouth: 'smile' });
      Ch.bola(ctx, { x: 1340, y: GY });
      Ch.pico(ctx, { x: 1300, y: GY - 220, sit: 1, eyes: 'normal', crest: 0.5, mouth: 'smile', flush: 0.5, noShadow: 1 });
      Ch.pico(ctx, { x: 1720, y: GY, eyes: 'wide', brows: 'sad', crest: 0.2, look: 0.6, lookY: 0.4 });
    } else if (k === 3) {
      // FLY! sheet: bare Pico (embarrassed), half-bare, flying Pico, ear-flapping Bola, gliding Bola, feathers
      Ch.pico(ctx, { x: 520, y: GY - 300, bare: 1, tailGone: 1, spread: 1, flap: 1, eyes: 'pop', crest: 1, noShadow: 1 });
      Ch.pico(ctx, { x: 200, y: GY, bare: 1, tailGone: 1, eyes: 'wide', crest: 0.6, flush: 1.2, brows: 'up', look: 0, wingUp: 0.5 });
      Ch.pico(ctx, { x: 520, y: GY + 0, bare: 0.5, tailGone: 0.5, eyes: 'pop', crest: 1, brows: 'high' });
      Ch.pico(ctx, { x: 860, y: GY - 260, spread: 1, flap: 1, eyes: 'happy', crest: 0.8, noShadow: 1 });
      Ch.bola(ctx, { x: 1200, y: GY, legs: [1, 1, 1, 1], stand: 1, head: 1, dome: 1, tail: 1, eyes: 'wide', mouth: 'o', earFlap: 1, earsUp: 1 });
      Ch.bola(ctx, { x: 1620, y: GY - 300, legs: [1, 1, 1, 1], stand: 0, head: 1, dome: 0.4, tail: 1, eyes: 'happy', mouth: 'bigsmile', earsBack: 0.55, earsUp: 1, legsSpread: 1, headFront: 1, noShadow: 1 });
      for (let i = 0; i < 5; i++) Ch.feather(ctx, 1500 + i * 70, 200 + (i % 2) * 40, -0.6 + i * 0.3, { seed: 4700 + i * 3 });
    } else {
      // gag poses: beak planted (feet up), lean over upside-down, dart stuck
      Ch.pico(ctx, { x: 260, y: GY, rot: 2.0, pivot: [60, -200], legsUp: 1, pedal: 1, eyes: 'pop', crest: 1, noShadow: 1 });
      Ch.bola(ctx, { x: 760, y: GY, legs: [1, 1, 1, 1], head: 1, eyes: 'pop', earsUp: 1, mouth: 'oo', brows: 'high' });
      Ch.pico(ctx, { x: 740, y: GY - 270, sit: 1, rot: 1.2, pivot: [0, -150], headRot: 1.6, eyes: 'wide', crest: 0.8, look: 0.2, noShadow: 1 });
      Ch.pico(ctx, { x: 1400, y: GY + 300, rot: Math.PI - 0.08, pivot: [0, -150], legsUp: 1, eyes: 'pin', crest: 1, noShadow: 1 });
    }
  },
});
