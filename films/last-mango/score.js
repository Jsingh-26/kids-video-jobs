// THE SCORE: one timeline for the music AND the picture (The Last Mango, vertical Short).
// 144 BPM, 4/4, 34 bars. B(bar, beat) uses the plan's 1-based bars and beats.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock } = MU;

  const FPS = 24;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = false;
  const STYLE = 'paper';
  const clock = makeClock({ bpm: 144, offset: 0 });
  const { T, BEAT, BAR } = clock;
  const B = (bar, beat = 1) => T(bar - 1, beat - 1);
  const DURATION = B(35);

  const S = {
    hook: [0, B(3)], setup: [B(3), B(6)], charge: [B(6), B(11)], sneak: [B(11), B(16)], silent: [B(16), B(17)],
    crash: [B(17), B(20)], turn: [B(20), B(24)], rescue: [B(24), B(27)], bite: [B(27), B(29)], share: [B(29), B(32)],
    button: [B(32), B(34)], end: [B(34), DURATION],
  };
  // musical statues: the sneak band plays only in these windows
  const sneakOn = [[B(11), B(11, 4)], [B(12, 4), B(13, 2)], [B(14, 2), B(16)]];

  // the sync points of the plan (picture event + sound on the same frame)
  const sync = {
    snatch: B(2, 1), clap: B(2, 2), jab1: B(3, 1), jab2: B(3, 2), tip1: B(4, 3), gate: B(5, 3),
    curl: B(6, 4), hop1: B(7, 1), hop2: B(7, 2), hop3: B(7, 3), tree: B(8, 2), wall1: B(8, 3), chip: B(9, 3), grin: B(10, 4),
    snap1: B(11, 4), restart1: B(12, 4), snap2: B(13, 2), tok: B(13, 3), touch: B(15, 3), caught: B(16, 1), smile: B(16, 3),
    bump1: B(17, 1), bump2: B(17, 2), bump3: B(17, 3), crash: B(18, 1), jolt: B(18, 3), thunk: B(19, 1),
    plip1: B(19, 2), plip2: B(19, 3), plip3: B(19, 4), toe: B(20, 2), pat: B(23, 1), pop1: B(24, 4), bonk: B(25, 3),
    save: B(26, 4), close: B(28, 4), bow: B(30, 2), pop2: B(30, 4), chop: B(31, 2), mark: B(33, 1), pop3: B(33, 4), title: B(34, 1),
  };
  const markers = {};
  for (const k of ['snatch', 'clap', 'tip1', 'wall1', 'tree', 'snap1', 'tok', 'crash', 'thunk', 'pop1', 'bonk', 'save', 'chop', 'pop3', 'title']) markers[k] = { t: sync[k], sync: 'av' };

  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, STYLE, DURATION, clock, T, B, BEAT, BAR, S, m, sync, sneakOn, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
