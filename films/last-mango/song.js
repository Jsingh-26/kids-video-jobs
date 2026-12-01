// THE LAST MANGO: the soundtrack, synthesized from score.js (same clock as the picture).
// A small cartoon band in C major at 144 BPM: pizzicato, marimba, celesta, bassoon, tuba, timpani, wood blocks,
// slide whistle and pops. Every hit is a sync point from the score.
const path = require('path');
const { SR, Bus, reverb, rng, SVF, OnePole } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { B, BEAT, DURATION, m, sync: Y, sneakOn } = sc;
const TAU = Math.PI * 2;
const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const band = bus(), bassB = bus(), perc = bus(), fx = bus(), pad = bus(), verb = bus();
const E = BEAT / 2;                                   // an eighth note

// ---------- custom sounds ----------
const buf = (s) => new Float32Array(Math.max(1, Math.ceil(s * SR)));
function slide(f0, f1, len, { vib = 0, gain = 0.6, curve = 1 } = {}) {      // slide whistle
  const o = buf(len + 0.04); let ph = 0;
  for (let i = 0; i < o.length; i++) { const t = i / SR, x = Math.min(1, t / len); const f = f0 * Math.pow(f1 / f0, Math.pow(x, curve)) * (1 + vib * Math.sin(TAU * 7 * t)); ph += f / SR;
    o[i] = (Math.sin(TAU * ph) + 0.25 * Math.sin(TAU * ph * 2)) * gain * Math.min(1, t / 0.01) * (t > len ? Math.max(0, 1 - (t - len) / 0.04) : 1); }
  return o;
}
function chirp(f = 1200, len = 0.12) { return slide(f, f * 1.8, len, { gain: 0.45, curve: 0.6 }); }   // Bola's squeaky-toy voice
function bassoon(midi, dur, { bright = 0.6, seed = 3 } = {}) {               // reedy double-reed tone
  const o = buf(dur + 0.08), f = 440 * Math.pow(2, (midi - 69) / 12), lp = new SVF(); let ph = 0;
  for (let i = 0; i < o.length; i++) { const t = i / SR; ph += f * (1 + 0.006 * Math.sin(TAU * 5.2 * t) * Math.min(1, t / 0.2)) / SR;
    const p = ph % 1, saw = 2 * p - 1, sq = p < 0.36 ? 1 : -1; const s = lp.lp(saw * 0.6 + sq * 0.4, 700 + 900 * bright, 1.4);
    o[i] = s * Math.min(1, t / 0.03) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.08) : 1) * 0.7; }
  return o;
}
function tuba(midi, dur) { return I.bass(midi, dur, { bright: 0.45, sub: 0.9 }); }
function creak(len = 0.35, seed = 5) {
  const o = buf(len), w = rng(seed), bp = new SVF();
  for (let i = 0; i < o.length; i++) { const t = i / SR; const pulseRate = 38 + 20 * Math.sin(TAU * 2 * t); const tick = ((t * pulseRate) % 1) < 0.18 ? 1 : 0.1;
    o[i] = bp.bp(w(), 520 + 200 * Math.sin(TAU * 1.5 * t), 6) * tick * Math.sin(Math.PI * t / len) * 1.4; }
  return o;
}
function scrape(len = 0.16, seed = 7) {                                        // guiro / foot scrape
  const o = buf(len), w = rng(seed), bp = new SVF();
  for (let i = 0; i < o.length; i++) { const t = i / SR; const g = ((t * 60) % 1) < 0.5 ? 1 : 0.2; o[i] = bp.bp(w(), 2400, 2) * g * (1 - t / len) * 0.9; }
  return o;
}
function cricket(len = 0.4, seed = 9) {
  const o = buf(len);
  for (let i = 0; i < o.length; i++) { const t = i / SR; const g = ((t * 22) % 1) < 0.45 ? 1 : 0; o[i] = Math.sin(TAU * 4400 * t) * g * 0.12 * Math.sin(Math.PI * t / len); }
  return o;
}
function honk(midi = 45, len = 0.18) { const v = I.voice(midi, len, { syl: 'o', type: 'tenor', seed: 4, vib: 0.05 }); return v; }
function rustle(len = 0.4, seed = 11) { const o = buf(len), w = rng(seed), hp = new SVF(); for (let i = 0; i < o.length; i++) { const t = i / SR; o[i] = hp.hp(w(), 3500, 0.7) * Math.sin(Math.PI * t / len) * (0.6 + 0.4 * Math.sin(TAU * 30 * t)) * 0.35; } return o; }
const clop = (p = 0.55) => I.woodTick(p);
const tok = () => I.woodTick(0.32);

// ---------- helpers ----------
const add = (b, x, t, g = 1, pan = 0) => { if (t >= 0 && t < DURATION) b.addMono(x, t, g, pan); };
const addS = (b, x, t, g = 1) => { if (t >= 0 && t < DURATION) b.addStereo(x.L, x.R, t, g); };
const inSneak = (t) => sneakOn.some(([a, b]) => t >= a - 1e-6 && t < b - 1e-6);
const silentBar = (t) => t >= Y.caught && t < B(17);
const notes = (bar, list, fn) => { for (const [n, beat, dur] of list) fn(m(n), B(bar, 1 + beat), dur * BEAT); };

// ---------- HOOK (bars 1-2) ----------
['G6', 'E6', 'C6', 'G5', 'E5', 'C5', 'G4', 'E4'].forEach((n, i) => { const x = I.musicBox(m(n), { decay: 1.2 }); add(band, x, i * E * 0.9, 0.35); add(verb, x, i * E * 0.9, 0.3); });
for (let i = 0; i < 12; i++) add(band, I.pizz(m(i % 2 ? 'E4' : 'C4'), { seed: i }), i * E * 0.5, 0.25);
add(fx, slide(600, 2400, 0.16, { gain: 0.5 }), Y.snatch - 0.06, 0.7); add(fx, I.noiseSweep(0.2, 3000, 800, { q: 1, pink: true }), Y.snatch - 0.04, 0.5);
add(perc, clop(0.5), Y.clap, 1.0);
add(perc, I.timpani(m('G2'), { decay: 0.6 }), Y.clap + BEAT, 0.5); add(fx, I.boing(), Y.clap + BEAT, 0.3);
// ---------- OUTRAGE (bar 3) ----------
for (const t of [Y.jab1, Y.jab2]) { add(band, I.pizz(m('D4'), { seed: 3 }), t, 0.7); add(band, I.pizz(m('Ab4'), { seed: 4 }), t, 0.5); add(fx, chirp(1300), t + 0.02, 0.5); }
add(fx, slide(500, 2200, 2 * BEAT * 0.9, { gain: 0.45 }), B(3, 3), 0.6);
// ---------- PICO'S THEME (bars 4-5): bassoon over a tuba waddle ----------
const picoTheme = (bar, k = 1) => {
  notes(bar, [['C3', 0, 0.9], ['E3', 1, 0.45], ['G3', 1.5, 0.45], ['E3', 2, 0.9], ['C3', 3, 0.9]], (n, t, d) => add(band, bassoon(n, d), t, 0.5 * k));
  notes(bar + 1, [['F3', 0, 0.9], ['A3', 1, 0.9], ['G3', 2, 1.4]], (n, t, d) => add(band, bassoon(n, d), t, 0.5 * k));
  for (let b = 0; b < 2; b++) for (let q = 0; q < 4; q++) { const t = B(bar + b, 1 + q); if (q % 2 === 0) add(bassB, tuba(m(b ? 'F1' : 'C2') + (q === 2 ? 7 : 0), BEAT * 0.8), t, 0.5 * k); else for (const n of b ? ['A3', 'C4'] : ['G3', 'C4']) add(band, I.pizz(m(n), { seed: q }), t, 0.22 * k); }
};
picoTheme(4);
for (let i = 0; i < 6; i++) add(fx, I.paperFwip(1.4, 30 + i), B(4) + i * 0.13, 0.25);
add(bassB, tuba(m('C1'), 0.3), Y.tip1, 0.7); add(fx, I.bwomp(), Y.tip1, 0.35);
add(perc, tok(), B(5, 2) + 0.17, 0.8);
add(band, bassoon(m('G2'), 0.3), Y.gate, 0.6); add(band, bassoon(m('F#2'), 0.6), Y.gate + 0.32, 0.6);
// ---------- THE CHARGE (bars 6-8): Bola's galop ----------
const galop = (bar, bars, k = 1) => {
  const mel = [['C5', 0], ['E5', 0.5], ['G5', 1], ['E5', 1.5], ['C5', 2], ['D5', 2.5], ['E5', 3], ['G5', 3.5]];
  for (let b = 0; b < bars; b++) {
    for (const [n, beat] of mel) add(band, I.marimba(m(n) + (b % 2 ? 2 : 0), { decay: 0.3 }), B(bar + b, 1 + beat), 0.32 * k);
    for (let q = 0; q < 4; q++) { add(bassB, tuba(m(q % 2 ? 'G1' : 'C2') + (b % 2 ? 2 : 0), BEAT * 0.5), B(bar + b, 1 + q), 0.45 * k); add(band, I.pizz(m(b % 2 ? 'D4' : 'C4'), { seed: q }), B(bar + b, 1.5 + q), 0.2 * k); }
  }
};
galop(6, 2);
for (const t of [B(6, 1), B(6, 2), B(6, 3)]) add(fx, scrape(), t, 0.8);
add(fx, I.pop(900), Y.curl, 0.7);
[Y.hop1, Y.hop2, Y.hop3].forEach((t, i) => { add(band, I.marimba(m(['C5', 'E5', 'G5'][i]), { decay: 0.5 }), t, 0.7); add(perc, I.tom(110 + i * 20, 0.2), t, 0.5); });
add(band, bassoon(m('A3'), 0.1), B(7, 4), 0.6); add(band, bassoon(m('G3'), 0.2), B(7, 4) + 0.1, 0.6);
add(fx, slide(400, 1800, 0.35, { gain: 0.5 }), B(8, 1), 0.6);
add(perc, clop(0.75), Y.tree, 1.0); add(perc, I.tom(220, 0.2), Y.tree, 0.6); add(fx, rustle(0.5), Y.tree, 0.8);
add(perc, clop(0.32), Y.wall1, 1.1); add(perc, I.tom(90, 0.3), Y.wall1, 0.8);
for (let i = 0; i < 8; i++) add(band, I.marimba(m('C5') + [0, 2, 4, 5, 7, 9, 11, 12][i], { decay: 0.2 }), Y.wall1 + 0.05 + i * 0.04, 0.3);
add(perc, I.timpani(m('C3'), { decay: 0.4 }), B(8, 4), 0.4);
// ---------- AFTERMATH (bars 9-10) ----------
for (let q = 0; q < 8; q++) add(perc, clop(0.9), B(9, 1 + q), 0.35);
add(perc, I.bell(3200, 0.25), Y.chip, 0.4);
add(band, bassoon(m('E3'), 0.18), B(10, 2), 0.5); add(band, bassoon(m('C3'), 0.25), B(10, 2) + 0.2, 0.5);
add(perc, I.bell(2600, 0.6, 1.5, 2.01), Y.grin, 0.5); add(verb, I.bell(2600, 0.6, 1.5, 2.01), Y.grin, 0.3);
// ---------- THE SNEAK (bars 11-15): musical statues ----------
const sneakLine = ['C3', 'Eb3', 'G3', 'Ab3', 'G3', 'Eb3', 'D3', 'B2'];
for (let b = 11; b < 16; b++) for (let q = 0; q < 8; q++) {
  const t = B(b, 1 + q * 0.5);
  if (!inSneak(t)) continue;
  add(band, I.pizz(m(sneakLine[q]) + (b === 15 ? q : 0), { seed: q }), t, 0.42);
  if (q % 2 === 0) add(band, bassoon(m(sneakLine[q]) - 12, E * 0.8), t, 0.35);
}
for (const t of [Y.snap1, Y.snap2]) { add(perc, I.thwack(), t, 0.35); add(perc, clop(0.7), t, 0.9); }
add(fx, cricket(0.5), Y.snap1 + 0.3, 1); add(perc, clop(0.45), B(12, 1), 0.5); add(perc, clop(0.45), B(12, 2), 0.5);
add(fx, I.pop(1600), B(11, 3) + 0.25, 0.4); add(fx, I.pop(1700), B(13, 1), 0.4); add(fx, I.pop(1800), B(14, 3), 0.4);
add(perc, tok(), Y.tok, 1.2);
addS(pad, I.strings(m('E6'), 3 * BEAT, { attack: 0.1 }), B(13, 4), 0.12);
add(band, I.musicBox(m('G5')), Y.touch, 0.6); add(verb, I.musicBox(m('G5')), Y.touch, 0.4);
for (let i = 0; i < 5; i++) add(perc, clop(1.2), B(15, 4) + i * 0.07, 0.25);
// ---------- CAUGHT (bar 16): silence, one ding, a creak ----------
add(perc, I.bell(2400, 0.3), Y.smile, 0.35);
add(fx, creak(0.4), B(16, 4), 0.7);
// ---------- THE RIDE (bar 17) and the crash (bars 18-19) ----------
galop(17, 1, 1.1);
for (let i = 0; i < 16; i++) add(band, I.marimba(m('C6') - [0, 1, 3, 5, 7, 8, 10, 12, 12, 13, 15, 17, 19, 20, 22, 24][i], { decay: 0.18 }), B(17) + i * BEAT / 4, 0.3);
[Y.bump1, Y.bump2, Y.bump3].forEach((t) => add(perc, I.tom(130, 0.22), t, 0.7));
add(fx, slide(1800, 300, 0.4, { gain: 0.5 }), B(17, 4), 0.6);
add(perc, I.crash(9), Y.crash, 0.45); add(perc, I.timpani(m('C2'), { decay: 1 }), Y.crash, 0.9); add(perc, I.thwack(), Y.crash, 0.5);
for (const n of ['C3', 'G3', 'C4', 'E4']) addS(band, I.brassNote(m(n), 0.35, { stab: true }), Y.crash, 0.22);
for (let i = 0; i < 10; i++) add(band, I.marimba(m('C4') + i * 2, { decay: 0.2 }), B(18, 2) + i * 0.035, 0.3);
add(perc, I.timpani(m('G2'), { decay: 0.6 }), Y.jolt, 0.8); add(fx, I.pop(500), Y.jolt + 0.04, 0.6);
add(perc, I.thud(70, 0.12), Y.thunk, 1.0); add(perc, clop(0.3), Y.thunk, 0.9);
[Y.plip1, Y.plip2, Y.plip3].forEach((t, i) => add(band, I.marimba(m(['G5', 'E5', 'C5'][i]), { decay: 0.4 }), t, 0.6));
// ---------- THE TURN (bars 20-23): half time, warm ----------
const warm = [[20, ['C4', 'E4', 'G4']], [21, ['A3', 'C4', 'E4']], [22, ['F3', 'A3', 'C4']], [23, ['G3', 'B3', 'D4']]];
for (const [bar, ch] of warm) for (const n of ch) { const p = I.padNote(m(n), BEAT * 4, { cutoff: 1400, attack: 0.3, release: 0.8 }); addS(pad, p, B(bar), 0.1); }
[['G5', B(20, 1)], ['C6', B(20, 2)], ['E6', B(20, 3)]].forEach(([n, t]) => { const x = I.musicBox(m(n), { decay: 1.6 }); add(band, x, t, 0.4); add(verb, x, t, 0.4); });
add(perc, clop(1.1), Y.toe, 0.4);
for (let q = 0; q < 3; q++) { add(fx, creak(0.3, q), B(21, 2 + q), 0.6); add(fx, honk(43, 0.15), B(21, 2 + q) + 0.15, 0.25); }
[['E4', 1], ['G4', 2], ['E4', 3]].forEach(([n, q]) => add(band, I.pizz(m(n), { seed: q }), B(22, q), 0.5));
add(band, bassoon(m('C3'), 0.6, { bright: 0.3 }), B(22, 4), 0.5);
add(perc, I.tom(150, 0.15), Y.pat, 0.4);
for (let i = 0; i < 9; i++) add(perc, clop(0.8 + i * 0.06), B(23, 2) + i * BEAT / 3, 0.35);
// ---------- RESCUE (bars 24-26) ----------
for (let i = 0; i < 12; i++) addS(pad, I.strings(m('C4') + i, BEAT / 4 + 0.05, { attack: 0.02, release: 0.05 }), B(24, 1) + i * BEAT / 4, 0.1);
add(fx, slide(500, 1500, 3 * BEAT, { gain: 0.35 }), B(24, 1), 0.5);
add(fx, I.pop(1400), Y.pop1, 1.0); add(fx, I.pop(700), Y.pop1 + 0.01, 0.6);
add(fx, slide(1800, 600, 0.5, { gain: 0.4 }), B(25, 1), 0.5);
add(perc, I.timpani(m('C3'), { decay: 0.5 }), Y.bonk, 0.9); add(perc, clop(0.38), Y.bonk, 1.1); add(perc, I.bell(3000, 0.4), Y.bonk + 0.2, 0.2);
add(perc, clop(0.5), B(26, 1), 0.5); add(perc, clop(0.52), B(26, 2), 0.5); add(perc, clop(0.55), B(26, 3), 0.4);
add(fx, slide(600, 2400, 0.16, { gain: 0.5 }), Y.save - 0.06, 0.7); add(fx, I.noiseSweep(0.2, 3000, 800, { q: 1, pink: true }), Y.save - 0.04, 0.5);
for (let i = 0; i < 6; i++) add(perc, clop(0.4 + i * 0.03), Y.save + 0.15 + i * (0.12 - i * 0.012), 0.3 - i * 0.03);
// ---------- THE BITE THAT DOES NOT HAPPEN (bars 27-28) ----------
notes(27, [['C3', 0, 1.8], ['E3', 2, 1.8]], (n, t, d) => add(band, bassoon(n, d, { bright: 0.4 }), t, 0.45));
add(fx, cricket(0.5), B(28, 1) + 0.1, 1); add(fx, cricket(0.4), B(28, 3), 0.8);
add(perc, clop(0.6), Y.close, 0.6); { const x = I.musicBox(m('E5'), { decay: 1.5 }); add(band, x, Y.close + 0.2, 0.4); add(verb, x, Y.close + 0.2, 0.4); }
// ---------- GIVING IT BACK, SHARING (bars 29-31) ----------
picoTheme(29, 0.8);
add(perc, tok(), B(29, 2), 0.6);
add(bassB, tuba(m('C1'), 0.3), Y.bow, 0.7); add(fx, I.bwomp(), Y.bow, 0.3);
add(fx, I.pop(1400), Y.pop2, 1.0); add(fx, I.pop(700), Y.pop2 + 0.01, 0.6);
galop(31, 1, 0.9); picoTheme(31, 0.5);
add(perc, I.thwack(), Y.chop, 0.4); add(perc, clop(0.6), Y.chop, 1.0);
for (let i = 0; i < 4; i++) add(fx, I.pop(380 + (i % 2) * 120), B(31, 3) + i * 0.22, 0.25);
// ---------- BUTTON (bars 32-33) ----------
notes(32, [['E5', 0, 0.5], ['G5', 1, 0.5], ['C6', 2, 1]], (n, t) => add(band, I.marimba(n, { decay: 0.4 }), t, 0.35));
for (let q = 0; q < 4; q++) add(bassB, tuba(m(q % 2 ? 'G1' : 'C2'), BEAT * 0.5), B(32, 1 + q), 0.35);
add(fx, scrape(0.2, 3), B(32, 1), 0.6); add(fx, scrape(0.2, 4), B(32, 2), 0.6);
add(fx, I.pop(600), B(32, 3) + 0.2, 0.6);
add(perc, clop(0.9), B(32, 4), 0.4); add(perc, clop(0.9), B(32, 4) + 0.15, 0.4);
add(fx, I.scribble(0.3, 7), Y.mark, 0.5);
add(band, bassoon(m('C2'), 0.4, { bright: 0.2 }), B(33, 2) + 0.15, 0.4);
add(bassB, tuba(m('C1'), 0.3), B(33, 3) + 0.12, 0.6);
add(fx, I.pop(1400), Y.pop3, 1.0); add(fx, I.pop(700), Y.pop3 + 0.01, 0.6);
// ---------- END CARD (bar 34) ----------
for (const n of ['C3', 'G3', 'C4', 'E4', 'G4']) addS(band, I.brassNote(m(n), 1.2), Y.title, 0.2);
add(perc, I.timpani(m('C2'), { decay: 1.4 }), Y.title, 0.7); add(perc, I.crash(4), Y.title, 0.25);
add(band, I.pizz(m('G4'), { seed: 1 }), B(34, 2), 0.6); add(band, I.pizz(m('C5'), { seed: 2 }), B(34, 3), 0.6);
{ const x = I.musicBox(m('C6'), { decay: 2 }); add(band, x, B(34, 3), 0.4); add(verb, x, B(34, 3), 0.4); }

// ---------- mix ----------
const stems = { band, bass: bassB, perc, fx, pad, verb: reverb(verb, { room: 0.8, damp: 0.35 }) };
const GAIN = { band: 1.0, bass: 0.8, perc: 0.9, fx: 0.9, pad: 1.6, verb: 0.8 };
const out = path.join(__dirname, 'out');
require('fs').mkdirSync(out, { recursive: true });
const mixb = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mixb, 30);
MIX.gate(mixb, Y.caught, Y.smile - 0.01);                // the silent bar is truly silent
MIX.gate(mixb, B(25, 2) + BEAT * 0.5, Y.bonk - 0.005);   // a half beat of held breath before the BONK
MIX.fadeOut(mixb, DURATION - 0.6, DURATION);
const M = MIX.master(mixb, 0.8, undefined, { lufs: -14 });
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
