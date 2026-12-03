// THE SCORE of EGG! (Bola and Pico, episode 2): one timeline for the music AND the picture (horizontal, 57 s).
// 120 BPM, 4/4. Bar 0 is the 2 s Glow Films opening; story bars 1-25 run 2-52 s; the end card runs 52-57 s.
// B(bar, beat) uses the plan's 1-based story bars and beats (fractional beats allowed: B(8, 1.5)).
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock } = MU;
  const FPS = 24;
  const FORMAT = U.pickFormat('16:9');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const clock = makeClock({ bpm: 120, offset: 0 });
  const { T, BEAT, BAR } = clock;
  const OPEN = 2.0;
  const B = (bar, beat = 1) => OPEN + T(bar - 1, beat - 1);
  const F = 1 / FPS;
  const DURATION = 57.0;
  const fr = (n) => n / FPS;   // plan frames -> seconds

  const S = { open: [0, OPEN], hook: [B(1), B(3)], tries: [B(3), B(7)], legs: [B(7), B(10)], ride: [B(10), B(14)], dart: [B(14), B(18)], home: [B(18), B(21)], truth: [B(21), B(24)], button: [B(24), B(26)], end: [B(26), DURATION] };
  const sync = {
    // hook: the nap, the ball, "an egg!"
    yawn: B(1, 1), curl: [B(1, 2), B(1, 3), B(1, 4)], curled: fr(84), hops: [B(2, 1), B(2, 1.5), B(2, 2)], take1: B(2, 3), love1: B(2, 4),
    // three tries to sit
    tiptoe: B(3, 1), pats: [B(3, 1.5), B(3, 2)], sit1: B(3, 3), tip: [B(4, 1), B(4, 2)], plant: fr(216), pedal: B(4, 4),
    unplant: B(5, 1), sit2: B(5, 1.5), flop: fr(264), idea: B(5, 4), climb: B(6, 1), wobble: [B(6, 1.5), B(6, 2.5)], balanced: fr(312), brood: B(6, 4),
    // the egg grows legs
    twitch: B(7, 1), mm: B(7, 1.5), wiggle: B(7, 3), love2: B(7, 3.5), lookDown: B(7, 4),
    legs: [fr(384), fr(396), fr(408), fr(420)], snout: fr(432), slideEyes: B(9, 3), beetle: B(9, 4),
    // the ride and the arch
    stand: fr(480), walk: [B(10, 2), B(12, 3)], snuffle: B(11, 3), proud: B(11, 4), underArch: B(12, 2), uhoh: B(12, 3), hush: fr(612),
    bonk1: fr(624), flip: [B(13, 2), B(13, 4)], landBack: fr(660),
    // nose to nose, jump, dart
    blink: B(14, 1), tailSee: B(14, 1.5), stop: B(14, 3), turn: B(14, 4), lean: [B(15, 1), B(15, 1.5), B(15, 2)], beetleOff: B(15, 2), nose: fr(744), blinks: [B(15, 3.5), B(15, 4)],
    awk: B(16, 1) - 0.25, jump: fr(768), squashP: fr(774), bolaLand: fr(792), shadow: B(16, 4), dart: fr(816), twang: [B(17, 2), B(17, 3.5)], droop: B(17, 4),
    // pop, roll home, bonk again
    grab: B(18, 1), pull: [fr(876), fr(888), fr(900)], pop: fr(912), runBack: B(19, 2), bonk2: fr(936), slideDown: B(19, 4),
    cut: fr(960), meet: fr(972), wobbleIn: B(20, 3),
    // two eggs, the truth
    twoEggs: B(21, 1), tonk: fr(1032), shiverEnd: B(21, 4), uncurl: [fr(1056), fr(1068), fr(1080)], wave: B(22, 3.5), lookAround: B(22, 4),
    blush: fr(1104), giggle: B(23, 3),
    // button: Bola's egg
    bump: fr(1152), squint: B(24, 1.5), gasp: fr(1176), climbB: B(24, 4), brood2: fr(1200), toCam: B(25, 2), stack: fr(1224),
    end: fr(1248), subscribe: fr(1308),
  };
  const laughs = { hook: sync.take1, L1: sync.plant, L1b: sync.flop, L2: sync.snout, L3: sync.bonk1, L4: sync.jump, L5: sync.dart, L6: sync.pop, L6b: sync.bonk2, L7: sync.tonk, L8: sync.brood2 };
  const markers = {};
  for (const k of ['take1', 'plant', 'flop', 'snout', 'bonk1', 'jump', 'dart', 'pop', 'bonk2', 'meet', 'tonk', 'brood2', 'end']) markers[k] = { t: sync[k], sync: 'av' };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE: true, STYLE: 'paper', DURATION, clock, T, B, BEAT, BAR, S, m, sync, laughs, markers, OPEN };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
