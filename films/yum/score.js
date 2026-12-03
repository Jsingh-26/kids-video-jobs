// THE SCORE of YUM! (Giffy episode 2): one timeline for the music AND the picture (vertical Short, 54 s).
// 120 BPM, 4/4. B(bar, beat) uses the plan's 1-based bars and beats (fractional beats allowed: B(8, 1.5)).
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
  const F = 1 / FPS;
  const DURATION = B(28);   // 25 bars of film + 2 bars of the GIFFY logo ending

  const S = { hook: [0, B(3)], tiptoe: [B(3), B(7)], bow: [B(7), B(12)], coil: [B(12), B(17)], fruit: [B(17), B(22)], button: [B(22), B(26)], logo: [B(26), DURATION] };
  const sync = {
    // hook: hungry tummy, the fruit, a hair short
    growl: 0, tilt: [B(1, 2), B(2, 1)], ting: B(1, 2), lick: B(1, 4), stretch1: [B(2, 1), B(2, 3)], miss1: B(2, 3), worry1: B(2, 4),
    // tiptoe and the concertina
    hooves: B(3, 1), idea1: B(3, 2), tip1: [B(3, 3), B(4, 1)], tip2: [B(4, 1), B(4, 3)], tip3: [B(4, 3), B(5, 1)], eyeCam1: B(5, 2),
    snap: B(5, 3), blinks1: [B(6, 1), B(6, 2)], unfold: [B(6, 3), B(7, 1)],
    // bow-back bonk and the jiggle
    looks: [B(7, 1), B(7, 2), B(7, 3)], step: [B(7, 3), B(8, 1)], bow: [B(8, 1), B(8, 2), B(8, 3)], quiver: B(8, 4),
    bonk: B(9, 1), peel: B(9, 2), tiltUp: [B(9, 3), B(10, 1)],
    sway: B(10, 1), bulge: [B(10, 1.5), B(10, 2.25)], ripple: [B(10, 2.25), B(10, 3)], jig: [B(10, 3), B(11, 2.5)], tailJig: B(11, 3), jigCam: B(11, 4),
    // coil spring and the cloud beard
    lookNeck: B(12, 1), turns: [[B(12, 2), B(12, 3.5)], [B(12, 4), B(13, 1.5)], [B(13, 2), B(13, 3)]], press: [B(13, 3), B(13, 4)],
    boing: B(14, 1), cloudHit: B(14, 3), drop: B(15, 1), land: B(15, 2.5), beard: B(15, 3), blinks3: [B(15, 4), B(16, 1)],
    ah: [B(16, 2), B(16, 3)], pff: B(16, 4),
    // give up: the fruit falls, gulp, the fake-out, PTING
    flop: [B(17, 1), B(17, 2)], growl2: B(17, 3), tiks: [B(17, 3), B(17, 4)], stemSnap: B(18, 1), fruitHit: B(18, 1) + 6 * F,
    plop: B(18, 3), gulp: B(18, 4), gulpDown: [B(18, 4), B(19, 2)], topNote: B(19, 2), relief: B(19, 3),
    gurgle: B(20, 1), slideBack: [B(20, 2), B(20, 4)], hold21: B(21, 1), zip: [B(21, 2), B(21, 2) + 4 * F], pting: B(21, 3), seedLand: B(22, 1),
    // button: the sapling
    sap: [B(22, 2), B(22, 3), B(22, 4), B(23, 1)], leanIn: [B(23, 2), B(23, 4)], whoosh: B(24, 1), follow: [B(24, 2), B(24, 3)],
    lookCam6: B(24, 4), growl3: B(25, 2), tiptoe2: B(25, 4),
    logo: B(26), subscribe: B(27),
  };
  const laughs = { mini: sync.miss1, L1: sync.snap, L2: sync.bonk, L2b: sync.jig[0], L3: sync.boing, L3b: sync.beard, L4: sync.fruitHit, L5: sync.pting, L6: sync.whoosh };
  const markers = {};
  for (const k of ['miss1', 'snap', 'bonk', 'boing', 'cloudHit', 'beard', 'fruitHit', 'pting', 'whoosh', 'logo']) markers[k] = { t: sync[k], sync: 'av' };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE: false, STYLE: 'paper', DURATION, clock, T, B, BEAT, BAR, S, m, sync, laughs, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
