// THE SCORE of BOO! (Giffy episode 3): one timeline for the music AND the picture (vertical Short, 54 s).
// 120 BPM, 4/4. B(bar, beat) uses the plan's 1-based bars and beats (fractional beats allowed: B(8, 1.5)).
// Pair timing: Zip acts on the off-beat in 2-3 frame snaps; Giffy reacts on the next beat, half a beat late.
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

  const S = { hook: [0, B(3)], whack: [B(3), B(6, 3)], neck: [B(6, 3), B(10, 3)], tunnel: [B(10, 3), B(14, 3)], stuck: [B(14, 3), B(18, 3)], turn: [B(18, 3), B(22, 3)], twist: [B(22, 3), B(26)], logo: [B(26), DURATION] };
  const sync = {
    // hook: boo under the chin
    rumble0: [0, B(1, 3)], pop1: B(1, 3), ear1: B(1, 3.5), eyes1: B(1, 4), jump1: B(2, 1), land1: B(2, 1) + 8 * F + 6 * F, giggle1: B(2, 2), drop1: B(2, 3), peer1: B(2, 3), cam1: B(2, 4),
    // whack-a-mole and the tail tickle
    popA1: B(3, 1.5), headA1: B(3, 2.5), popC1: B(3, 3.5), headC1: B(3, 4.5), popB1: B(4, 1.5), headB1: B(4, 2.5),
    fast: [B(4, 3), B(4, 3.5), B(4, 4), B(4, 4.5)], plug: B(5, 1), zipD: B(5, 3), tiptoe1: [B(5, 3.5), B(5, 4)], tickle: B(5, 4),
    ear2: B(5, 4) + 4 * F, eyes2: B(5, 4) + 8 * F, jump2: B(6, 1), land2: B(6, 2), whip2: B(6, 2) + 4 * F,
    // the neck goes down the hole
    stare: B(6, 3), lookNeck: B(6, 3.5), idea2: B(6, 4), squeeze: B(7, 1), flick: [B(7, 1.5), B(7, 1.75)], popIn: B(7, 2),
    feed: [B(7, 3), B(7, 4), B(8, 1), B(8, 2)], hopF: B(8, 3), hopH: B(8, 4), popOut: B(9, 1), blinkD: B(9, 1.5), seeBum: B(9, 2), L3: B(9, 3),
    wig1: B(9, 4), wig2: B(10, 1), camLook3: B(10, 2),
    // Zip takes the tunnel
    pop3: B(10, 3), hop3: B(10, 3.5), tap3: B(10, 4), salute: B(11, 1), dive: B(11, 1.5), race: [B(11, 2), B(12, 1)], hopF2: B(11, 3), hopH2: B(11, 3.5),
    stretch: B(12, 1), squirt: B(12, 3), blinkG: B(12, 4), blinkZ: B(13, 1), whisper: B(13, 2), ear4: B(13, 3), eyes4: B(13, 3.5), jerk: B(13, 4),
    boop: B(14, 1), hopOff: B(14, 1.5), goneA: B(14, 2),
    // stuck, POP, cousin beads
    tug: B(14, 3), popE: B(14, 4), pull1: B(15, 1), pull2: B(15, 2), eeps: [B(15, 2), B(15, 2.33), B(15, 2.67)], pull3: B(15, 3), POP: B(16, 1),
    reveal: B(16, 2), cblink: [B(16, 2.5), B(16, 3), B(16, 3.5)], wave: B(16, 4), slide1: B(17, 1), slide2: B(17, 2), L5b: B(17, 3), shake5: B(17, 3.5), drop5: B(17, 3.75),
    giggle4: B(17, 4), dive3: B(18, 1), shakeDirt: B(18, 1.5),
    // payoff: Giffy's turn
    idea6: B(18, 3), count: [B(18, 3.5), B(18, 4), B(18, 4.5)], tiptoe: [B(19, 1), B(19, 4)], hidden: B(19, 4),
    seekL: B(20, 1), seekR: B(20, 1.5), round: [B(20, 2), B(20, 3)], tapHoof: B(20, 3), shrug: B(20, 3.5), climb: [B(20, 4), B(20, 4.33), B(20, 4.67)],
    lookout: B(21, 1), eyeOpen: B(21, 1.5), sitHead: B(21, 2), boo6: B(21, 3), ear6: B(21, 3.5), eyes6: B(21, 3.75), snout6: B(21, 4) + 6 * F,
    happy: B(22, 1), hopDown: B(22, 3), wink: B(22, 3.25), thumps: [B(22, 3.5), B(22, 3.75)],
    // the twist: the whole field
    bumps9: [B(22, 4), B(23, 1)], lookL: B(23, 1), lookR: B(23, 2), hold23: B(23, 3), BOO: B(24, 1), ear7: B(24, 1.5), folds: B(24, 2), sink: B(24, 2) + 6 * F,
    blinks7: [B(24, 3), B(24, 4)], knock: B(25, 1), booQ: B(25, 1.5), boingOut: B(25, 2), cam7: B(25, 3), allDown: B(25, 4),
    logo: B(26), subscribe: B(27),
  };
  const laughs = { L1: sync.jump1, L2: sync.jump2, L3: sync.L3, L4: sync.squirt, L5: sync.POP, L5b: sync.L5b, L6: sync.lookout, L7: sync.BOO };
  const markers = {};
  for (const k of ['pop1', 'jump1', 'tickle', 'jump2', 'popOut', 'L3', 'squirt', 'POP', 'L5b', 'lookout', 'boo6', 'BOO', 'logo']) markers[k] = { t: sync[k], sync: 'av' };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE: false, STYLE: 'paper', DURATION, clock, T, B, BEAT, BAR, S, m, sync, laughs, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
