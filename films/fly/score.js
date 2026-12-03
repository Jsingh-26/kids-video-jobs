// THE SCORE of FLY! (Bola and Pico, episode 3): one timeline for the music AND the picture (horizontal, 57 s).
// 120 BPM, 4/4. Bar 0 is the 2 s Glow Films opening; story bars 1-25 run 2-52 s; the end card runs 52-57 s.
// Times come from the plan's frame numbers (fly-plan.md section 6): fr(n) = frame n at 24 fps.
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
  const DURATION = 57.0;
  const fr = (n) => n / FPS;

  const S = { open: [0, OPEN], end: [fr(1248), DURATION] };
  const sync = {
    // hook
    glide: fr(48), pass: fr(62), bump: fr(74), perchLand: fr(78), push1: fr(84), arms: fr(96), pawFlap: fr(108), earIdea: fr(120), hops: fr(132),
    // try 1: ears
    onStone: fr(144), slowFlap: fr(156), fastFlap: fr(168), feetOff: fr(180), peek: fr(192), tire: fr(204), drop: fr(216), ground: fr(228), bonk: fr(240),
    picoLand: fr(252), uncurl: fr(264), yearn: fr(276),
    // try 2: the lift
    think: fr(288), idea: fr(300), tail: fr(312), brace: fr(324), lift1: fr(336), ping1: fr(348), lift2: fr(360), ping2: fr(372), ping3: fr(384), ping4: fr(396),
    lift3: fr(408), pop: fr(432), bolaSit: fr(434), hang: fr(444), toCam1: fr(456), pinkLand: fr(468), blush: fr(480), cu1: fr(492), feathersDown: fr(504),
    fl1: fr(504), fl2: fr(516), fl3: fr(528), fl4: fr(540), wings: fr(552), strut: fr(564), puff: [fr(566), fr(569), fr(572)], squeak: fr(576), blowCrest: fr(588),
    march: fr(600), cutL: fr(612), edge: fr(624), wiggle: fr(636), leap: fr(642), pip: [fr(654), fr(660), fr(666)], eyeOpen: fr(672), cu2: fr(684),
    fall: fr(693), whump: fr(696), curl: fr(699), rollDown: fr(708), tick: fr(726), tock: fr(732), peel: fr(726), dazed: fr(732),
    // low point and turn
    unc: [fr(744), fr(756), fr(768)], sniff: fr(780), hears: fr(792), pads: fr(804), tuck: fr(816), smile: fr(828), nudge: fr(840), bumpBack: fr(852), push: fr(864),
    top: fr(876), glance: fr(888), tipBack: fr(894), turnBack: fr(904), splat: fr(912), hopTop: fr(924), land: fr(936), rollStop: fr(948), again: fr(960), wow: fr(972),
    // Pico wants to roll
    cutL2: fr(984), tuckP: [fr(996), fr(1002), fr(1008)], tip: fr(1014), thunk1: fr(1020), thunk2: fr(1032), creak: fr(1044), stall: fr(1056), pedal: fr(1068),
    rights: fr(1080), salute: fr(1092),
    // payoff: Bola flies
    run: fr(1104), roll: fr(1116), lip: fr(1128), open: [fr(1140), fr(1143), fr(1146)], kite: fr(1149), track: fr(1152), touch: fr(1158), wide2: fr(1176),
    perch: fr(1186), picoPerch: fr(1190), proud: fr(1192), pff: fr(1200), eye: fr(1206), leaf: fr(1224), toCam: fr(1236),
    end: fr(1248), subscribe: fr(1308),
  };
  const laughs = { L1: sync.bonk, L2: sync.pop, L3: sync.squeak, L4: sync.whump, L5: sync.splat, L6: sync.stall, L7: sync.pff };
  const markers = {};
  for (const k of ['bump', 'bonk', 'pop', 'squeak', 'whump', 'splat', 'land', 'stall', 'lip', 'perch', 'pff', 'end']) markers[k] = { t: sync[k], sync: 'av' };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE: true, STYLE: 'paper', DURATION, clock, T, B, BEAT, BAR, S, m, sync, laughs, markers, OPEN, fr };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
