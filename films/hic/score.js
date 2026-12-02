// THE SCORE of HIC!: one timeline for the music AND the picture (vertical Short, 50 s).
// 120 BPM, 4/4, 25 bars. B(bar, beat) uses the plan's 1-based bars and beats (beat may be fractional: 8.5 = 8:1-and... use B(8, 1.5)).
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock } = MU;
  const FPS = 24;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const clock = makeClock({ bpm: 120, offset: 0 });
  const { T, BEAT, BAR } = clock;
  const B = (bar, beat = 1) => T(bar - 1, beat - 1);
  const DURATION = B(28);   // 25 bars of film + 2 bars of the JIFFY logo ending

  const S = {
    hook: [0, B(3)], plain: [B(3), B(5)], knot: [B(5), B(9)], scare: [B(9), B(14)], plug: [B(14), B(20)],
    giant: [B(20), B(24)], button: [B(24), DURATION],
  };
  // every hiccup: when its bump starts climbing, when it arrives (hold starts), and the POP
  const sync = {
    // hook
    munch: [B(1, 1), B(1, 2)], gulp: B(1, 2), lumpDown: [B(1, 3), B(2, 1)], land: B(2, 1), rumble: [B(2, 2), B(2, 3)],
    climb1: [B(2, 3), B(2, 4)], pop1: B(2, 4), capNose: B(3, 1), reach: B(3, 2), blow: B(3, 1),
    // plain hiccup
    climb2: [B(3, 3), B(4, 2)], eye2: B(3, 4), pop2: B(4, 3), idea: B(4, 4),
    // knot (Dec 2 fix: he ties it on screen; no tree bonk: the queued hiccups uncork it)
    stretchUp: [B(5, 1), B(5, 2.5)], wrap: [B(5, 2.5), B(6, 1.5)], tie: [B(6, 1.5), B(6, 2.5)], smug: B(6, 3),
    q1: [B(6, 4), B(7, 1.5)], q2: [B(7, 2), B(7, 3)], q3: [B(7, 3.25), B(7, 4)],
    swell: [B(7, 4), B(8, 1.5)], creak: B(8, 1.5), trip: [B(8, 2.5), B(8, 3), B(8, 3.5)], slinky: B(8, 4),
    // scare without water: false calm, a sneaky hiccup creeps up, freezes when he looks; the big HIC (rocket) squashes his neck where he stands (v6: no flying)
    calm: B(9, 1), sigh: B(9, 2), sneak1: [B(9, 3), B(10, 1)], glance: B(10, 1), sneak2: [B(10, 2), B(10, 4)], take: B(10, 4), rocket: B(11, 1),
    dazed: B(12, 2), climb4: [B(12, 3), B(13, 1)], pop4: B(13, 2), pop4b: B(13, 4),
    // plug
    flick: B(14, 1), catch: B(14, 2), climb5: [B(15, 1), B(16, 1)], boing: B(16, 1), turn: B(16, 3), down5: [B(16, 3), B(17, 3)],
    pomp: B(17, 4), lookBack: B(18, 1), lookCam: B(18, 2), ping: [B(18, 3), B(20, 1)],
    // giant
    climb6: [B(20, 1), B(21, 3)], hush: [B(21, 3), B(22, 1)], pop6: B(22, 1), clonk: B(22, 2), night: B(22, 3), stars: [B(22, 4), B(23, 3)], title: B(23, 3),
    // button
    listen: [B(22, 4), B(23, 1), B(23, 2)], phew: B(23, 3), sunUp: B(25, 2) + 0.25,
    moon: [B(24, 1), B(24, 3)], snore: B(24, 3), tick: B(25, 1), eyeOpen: B(25, 2), eyeCam: B(25, 3), push: [B(25, 4), B(26)],
    logo: B(26), subscribe: B(27),
  };
  // ping-pong: bump hits (top/bottom alternate), accelerating beats -> eighths -> sixteenths
  const ping = [];
  { let t = sync.ping[0]; const end = sync.ping[1]; let k = 0;
    while (t < end - 1e-6) { ping.push(t); const step = t < B(19) ? BEAT : t < B(19, 3) ? BEAT / 2 : BEAT / 4; t += step; k++; } }
  sync.pings = ping;
  const markers = {};
  for (const k of ['pop1', 'pop2', 'slinky', 'take', 'rocket', 'pop4', 'boing', 'pomp', 'pop6', 'clonk', 'night', 'title', 'logo']) markers[k] = { t: sync[k], sync: 'av' };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE: false, STYLE: 'paper', DURATION, clock, T, B, BEAT, BAR, S, m, sync, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
