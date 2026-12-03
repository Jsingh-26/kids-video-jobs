// THE SOUNDTRACK: a toddler-friendly dholak pop band (engine/audio, all synthesized) under the
// chanted Punjabi lines (assets/voice/*.wav, one ElevenLabs clip per line, placed on its bar).
//   node song.js   (STEMS=1 writes stems)   -> out/music.wav
const path = require('path');
const { SR, Bus, reverb } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const Genre = require('./engine/audio/genres');
const MU = require('./engine/music');
const sc = require('./score');
const { T, clock, DURATION, lines, ev } = sc;
const m = MU.m;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), lead = bus(), fx = bus(), vox = bus(), verb = bus();

// chords: C G Am F in the verses and choruses, F G in the interlude, F G C to end
const TABLE = { C: { notes: ['C4', 'E4', 'G4'], bass: 'C2' }, G: { notes: ['B3', 'D4', 'G4'], bass: 'G2' }, Am: { notes: ['C4', 'E4', 'A4'], bass: 'A2' }, F: { notes: ['C4', 'F4', 'A4'], bass: 'F2' } };
const prog = ['C', 'G', 'Am', 'F'];
const rows = [];
for (let b = 0; b < 2; b++) rows.push([b, 0, 4, b ? 'G' : 'C']);
for (let b = 2; b < 10; b++) rows.push([b, 0, 4, prog[(b - 2) % 4]]);
rows.push([10, 0, 2, 'F'], [10, 2, 2, 'G']);
for (let b = 11; b < 19; b++) rows.push([b, 0, 4, prog[(b - 11) % 4]]);
rows.push([19, 0, 4, 'F'], [20, 0, 2, 'G'], [20, 2, 2, 'C']);
const { chordAt } = MU.makeChords(clock, TABLE, rows);

// the band: soft in the intro (no drums in bar 0), full from the verse, a fill into each chorus
Genre.play('desi', { clock, from: 0, to: 1, chordAt, buses: { bass, pad, keys }, drums: false, gain: 0.8 });
Genre.play('desi', { clock, from: 1, to: 21, chordAt, buses: { drums, bass, pad, keys }, fill: [5, 14], gain: 0.85 });

// the hook: a bouncy marimba tune in the intro, the interlude and the outro (8th-note bars)
const HOOK = [[['E5', 0, 1], ['E5', 1, 1], ['G5', 2, 2], ['E5', 4, 1], ['D5', 5, 1], ['C5', 6, 2]],
  [['D5', 0, 1], ['D5', 1, 1], ['E5', 2, 1], ['D5', 3, 1], ['B4', 4, 2], ['G4', 6, 2]]];
const HOOK_END = [['C5', 0, 1], ['E5', 1, 1], ['G5', 2, 1], ['E5', 3, 1], ['C6', 4, 4]];
const playBar = (b, bar8, g = 0.32) => MU.placeBar(clock, bar8, b).forEach((n) => { const x = I.marimba(n.midi, { thock: 0.2 }); lead.addMono(x, n.t, g, 0.15); verb.addMono(x, n.t, 0.12); });
playBar(0, HOOK[0]); playBar(1, HOOK[1]);
playBar(10, HOOK[0]);
playBar(19, HOOK[0]); playBar(20, HOOK_END);
// a quiet music box doubling the beat under the chorus lines (sing-along feel without singing)
for (const b of [6, 7, 8, 9, 15, 16, 17, 18]) [0, 1, 2, 3].forEach((k) => { const c = chordAt(T(b, k)); if (c) { const x = I.musicBox(c.notes[k % 3] + 12); keys.addMono(x, T(b, k), 0.05, -0.2); } });

// the chanted lines, each on the downbeat of its bar
for (const l of lines) {
  const v = MIX.loadAudio(path.join(__dirname, 'assets', 'voice', l.clip + '.wav'));
  vox.addStereo(v.L, v.R, l.t, 1.0);
}

// sound effects on the score's events
fx.addMono(I.thud(80, 0.12), ev.splat, 0.55); fx.addMono(I.noiseSweep(0.18, 1800, 400, { q: 0.8, pink: true }), ev.splat, 0.25);
fx.addMono(I.boing(), ev.boing, 0.35);
fx.addMono(I.noiseSweep(0.5, 400, 3000, { q: 0.9, pink: true }), ev.zoom, 0.25);
for (const t of ev.chhap) { fx.addMono(I.pop(1100 + 300 * Math.sin(t * 7)), t, 0.22, 0.2); fx.addMono(I.noiseSweep(0.12, 3000, 900, { q: 1.4 }), t, 0.1, 0.2); }
fx.addMono(I.woodTick(1.3), ev.tapTurn, 0.3);
fx.addMono(I.noiseSweep(0.35, 600, 2200, { q: 0.8, pink: true, shape: (x) => x * x }), ev.sneeze - 0.35, 0.18);
fx.addMono(I.pop(900), ev.sneeze, 0.5); fx.addMono(I.noiseSweep(0.3, 5000, 1500, { q: 0.7 }), ev.sneeze, 0.3);
for (let k = 0; k < 6; k++) fx.addMono(I.pop(1600 + k * 180), ev.sneeze + 0.05 + k * 0.06, 0.12, (k % 2 ? 0.3 : -0.3));

// the music dips under every spoken line so the words stay clear
MIX.duck([drums, bass, pad, keys, lead], vox, { depth: 0.45 });
const room = reverb(verb, { room: 0.6, damp: 0.4 });
const stems = { drums, bass, pad, keys, lead, fx, vox, verb: room };
const GAIN = { drums: 0.5, bass: 0.45, pad: 0.6, keys: 0.9, lead: 0.55, fx: 0.8, vox: 2.0, verb: 0.35 };
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? path.join(__dirname, 'out') : null });
MIX.highpass(mix, 40);
MIX.fadeOut(mix, sc.SONG + 1.8, DURATION);
const res = MIX.master(mix, 0.8, undefined, { lufs: process.env.LUFS ? +process.env.LUFS : -16 });
MIX.writeWav(path.join(__dirname, 'out', 'music.wav'), mix);
console.log(`out/music.wav  ${DURATION.toFixed(1)}s  ${res.lufs.toFixed(1)} LUFS`);
