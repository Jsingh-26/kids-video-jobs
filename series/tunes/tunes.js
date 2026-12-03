// The series theme tags: one 5-second musical signature per cartoon series, for the start (under the title)
// and the end card ("Subscribe for more"). Synthesized in code with the same instruments as the films
// (engine/audio, copied from the animation-studio engine the 2D episodes use), so they are free, exact and
// rebuilt the same every time. Kids learn a show by its sound: keep these unchanged once approved.
// Loudness: -16 LUFS, true peak under -2 dBTP, gentle top end (owner, Dec 2: never bursting, phones + earphones).
// Usage: node series/tunes/tunes.js OUTDIR   -> giffy-theme.wav, bola-pico-theme.wav (5.0 s, 48 kHz stereo)
const path = require('path');
const fs = require('fs');
const { SR, Bus, reverb, rng, SVF } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const MU = require('./engine/music');
const m = MU.m || ((n) => { const r = /^([A-G])(b|#)?(-?\d)$/.exec(n); const base = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[r[1]]; return 12 * (+r[3] + 1) + base + (r[2] === '#' ? 1 : r[2] === 'b' ? -1 : 0); });
const TAU = Math.PI * 2;
const DUR = 5.0;
const N = Math.ceil(DUR * SR);
const buf = (s) => new Float32Array(Math.max(1, Math.ceil(s * SR)));

function slide(f0, f1, len, { vib = 0, gain = 0.6, curve = 1 } = {}) {   // a soft slide whistle (the neck stretching)
  const o = buf(len + 0.05); let ph = 0; const lp = new SVF();
  for (let i = 0; i < o.length; i++) {
    const t = i / SR, x = Math.min(1, t / len), f = f0 * Math.pow(f1 / f0, Math.pow(x, curve)) * (1 + vib * Math.sin(TAU * 6 * t));
    ph += f / SR;
    const s = Math.sin(TAU * ph) + 0.12 * Math.sin(TAU * ph * 2);
    o[i] = lp.lp(s, 3000, 0.7) * gain * Math.min(1, t / 0.02) * (t > len ? Math.max(0, 1 - (t - len) / 0.05) : 1);
  }
  return o;
}
function tuba(midi, dur) {     // round staccato tuba (Bola's oom-pah)
  const o = buf(dur + 0.08), lp = new SVF(); let ph = 0; const f0 = 440 * Math.pow(2, (midi - 69) / 12);
  for (let i = 0; i < o.length; i++) {
    const t = i / SR; ph += f0 / SR; const p = ph % 1;
    o[i] = lp.lp((2 * p - 1) * 0.7 + Math.sin(TAU * ph) * 0.5, 600, 1.2) * Math.min(1, t / 0.015) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.08) : 1) * 0.9;
  }
  return o;
}
function render(name, out, write) {
  const B = { band: new Bus(N), bass: new Bus(N), perc: new Bus(N), fx: new Bus(N), verb: new Bus(N) };
  const add = (bus, x, t, g = 1, pan = 0) => B[bus].addMono(x, t, g, pan);
  write(add);
  const stems = { band: B.band, bass: B.bass, perc: B.perc, fx: B.fx, verb: reverb(B.verb, { room: 0.78, damp: 0.35 }) };
  const mix = MIX.mixdown(stems, { band: 1.0, bass: 0.8, perc: 0.5, fx: 0.55, verb: 0.75 });
  MIX.highpass(mix, 30);
  MIX.fadeOut(mix, DUR - 0.45, DUR);
  MIX.master(mix, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });
  const file = path.join(out, name + '.wav');
  MIX.writeWav(file, mix);
  return file;
}

// ---------- GIFFY: F major, marimba + pizzicato, 120 BPM ----------
// "Gif-fy!" (C5 F5), the neck stretches up (slide whistle) and lands with a bell on A5, the answer runs down
// and lands home with a soft cork pop and a happy marimba roll on the F chord.
function giffy(add) {
  const b = 0.5;                                   // one beat
  const mar = (n, t, g = 0.5, d = 0.35, pan = 0) => { const x = I.marimba(m(n), { decay: d }); add('band', x, t, g, pan); add('verb', x, t, g * 0.3); };
  // pizzicato bass under it, bouncing on the beat
  [['F3', 0], ['C3', 1], ['F3', 2], ['A3', 3], ['Bb3', 4], ['C4', 5], ['F3', 6], ['C3', 7], ['F3', 8]].forEach(([n, k], i) => add('bass', I.pizz(m(n), { seed: 10 + i }), k * b, 0.45));
  // off-beat marimba chords (the films' groove)
  [[0, ['A4', 'C5', 'F5']], [1, ['A4', 'C5', 'F5']], [2, ['Bb4', 'D5', 'F5']], [3, ['Bb4', 'D5', 'F5']], [4, ['G4', 'C5', 'E5']], [5, ['G4', 'Bb4', 'E5']], [6, ['A4', 'C5', 'F5']]]
    .forEach(([k, ch]) => ch.forEach((n) => mar(n, k * b + b / 2, 0.12, 0.2)));
  // the hook: "Gif-fy!"
  mar('C5', 0.0, 0.55); mar('F5', 0.25, 0.6, 0.5);
  add('fx', slide(520, 1320, 0.6, { gain: 0.32, curve: 0.8 }), 0.75, 0.6, 0.15);     // the neck stretches up
  const bell = I.bell(880, 0.6); add('band', bell, 1.4, 0.35); add('verb', bell, 1.4, 0.3); mar('A5', 1.4, 0.55, 0.6);
  // the answer, down the scale, and home
  [['G5', 2.0], ['F5', 2.25], ['D5', 2.5], ['C5', 2.75], ['A4', 3.0], ['C5', 3.25]].forEach(([n, t]) => mar(n, t, 0.45, 0.3));
  mar('F5', 3.5, 0.6, 0.9); add('perc', I.pop(1500), 3.5, 0.5); add('perc', I.woodTick(1.2), 3.5, 0.25);
  // happy roll on the F chord to finish
  for (let i = 0; i < 6; i++) mar(['F5', 'A5', 'C6'][i % 3], 3.75 + i * 0.07, 0.22 - i * 0.02, 0.5, (i % 2 ? 0.3 : -0.3));
  add('perc', I.shaker(0.6), 0.5, 0.18); add('perc', I.shaker(0.6), 1.5, 0.18); add('perc', I.shaker(0.6), 2.5, 0.18);
}

// ---------- BOLA AND PICO: C major, marimba + tuba oom-pah + woodblock, 120 BPM ----------
// Pico's tune (E G A C, from EGG!) on marimba, Bola's tuba under it; a roll (quick pizzicato run down) and
// a soft bonk on the woodblock; the tune completes on top C with a bell.
function bolaPico(add) {
  const b = 0.5;
  const mar = (n, t, g = 0.5, d = 0.35, pan = 0) => { const x = I.marimba(m(n), { decay: d }); add('band', x, t, g, pan); add('verb', x, t, g * 0.3); };
  // oom-pah
  [['C3', 0], ['G3', 1], ['C3', 2], ['G3', 3], ['F2', 4], ['C3', 5], ['G2', 6], ['C3', 8]].forEach(([n, k]) => add('bass', tuba(m(n), 0.18), k * b, 0.5));
  [1, 3, 5].forEach((k) => ['E4', 'G4', 'C5'].forEach((n) => mar(n, k * b, 0.1, 0.18)));
  // Pico's tune
  [['E5', 0.0], ['G5', 0.25], ['A5', 0.5], ['C6', 0.75]].forEach(([n, t], i) => mar(n, t, 0.5, i === 3 ? 0.5 : 0.3, -0.2));
  // Bola rolls in: pizzicato run down, then the soft bonk
  ['C5', 'B4', 'A4', 'G4', 'F4', 'E4', 'D4', 'C4'].forEach((n, i) => add('band', I.pizz(m(n), { seed: 40 + i }), 1.5 + i * 0.07, 0.34, 0.2));
  add('perc', I.woodTick(0.8), 2.1, 0.5); add('perc', I.tom(140, 0.22), 2.1, 0.35);
  // answer: the tune again, a step lower, then home
  [['D5', 2.5], ['F5', 2.75], ['G5', 3.0], ['B5', 3.25]].forEach(([n, t]) => mar(n, t, 0.45, 0.3, 0.2));
  mar('C6', 3.5, 0.55, 0.9); const bell = I.bell(1046.5, 0.7); add('band', bell, 3.5, 0.3); add('verb', bell, 3.5, 0.3);
  ['C5', 'E5', 'G5'].forEach((n) => mar(n, 3.5, 0.22, 0.9));
  [0.5, 1.5, 2.5, 3.0].forEach((t) => add('perc', I.woodTick(1.3), t, 0.18));
}

if (require.main === module) {
  const out = process.argv[2] || '.';
  fs.mkdirSync(out, { recursive: true });
  console.log(render('giffy-theme', out, giffy));
  console.log(render('bola-pico-theme', out, bolaPico));
}
module.exports = { giffy, bolaPico, render };
