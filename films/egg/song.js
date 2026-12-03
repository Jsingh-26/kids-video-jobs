// EGG!: the soundtrack, synthesized from score.js (same clock as the picture).
// Bouncy marimba and pizzicato. Running joke: Pico's four-note brooding tune, broken each time he falls,
// a march for the ride, squeaky when Bola broods. Bonks are woodblock, tom and cork: round sounds that sit
// inside the mix (owner: never bursting). Silence before the big punchlines.
const path = require('path');
const { SR, Bus, reverb, rng, SVF } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { B, BEAT, DURATION, m, sync: Y } = sc;
const F = 1 / sc.FPS;
const TAU = Math.PI * 2;
const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const band = bus(), bassB = bus(), perc = bus(), fx = bus(), pad = bus(), verb = bus();
const E = BEAT / 2;

// ---------- custom sounds ----------
const buf = (s) => new Float32Array(Math.max(1, Math.ceil(s * SR)));
function slide(f0, f1, len, { vib = 0, gain = 0.6, curve = 1, square = 0 } = {}) {
  const o = buf(len + 0.04); let ph = 0;
  for (let i = 0; i < o.length; i++) { const t = i / SR, x = Math.min(1, t / len); const f = f0 * Math.pow(f1 / f0, Math.pow(x, curve)) * (1 + vib * Math.sin(TAU * 7 * t)); ph += f / SR;
    const s = Math.sin(TAU * ph) + 0.25 * Math.sin(TAU * ph * 2) + square * (((ph % 1) < 0.5 ? 1 : -1) * 0.5);
    o[i] = s * gain * Math.min(1, t / 0.01) * (t > len ? Math.max(0, 1 - (t - len) / 0.04) : 1); }
  return o;
}
// the little "hic": a quick upward squeak with a glottal click on the front
function hic(f = 1200, len = 0.09, gain = 0.5) {
  const s = slide(f, f * 1.5, len, { gain, curve: 0.5 }), o = buf(len + 0.06), w = rng(7);
  for (let i = 0; i < o.length; i++) { const t = i / SR; o[i] = (s[i] || 0) + (t < 0.012 ? w() * 0.5 * (1 - t / 0.012) : 0); }
  return o;
}
function tuba(midi, dur, dip = 0) { // a staccato tuba note whose pitch can sag (the low HUC)
  const o = buf(dur + 0.08), lp = new SVF(); let ph = 0; const f0 = 440 * Math.pow(2, (midi - 69) / 12);
  for (let i = 0; i < o.length; i++) { const t = i / SR, f = f0 * Math.pow(2, -dip * Math.min(1, t / dur) / 12); ph += f / SR;
    const p = ph % 1, s = lp.lp((2 * p - 1) * 0.7 + Math.sin(TAU * ph) * 0.5, 600, 1.2);
    o[i] = s * Math.min(1, t / 0.015) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.08) : 1) * 0.9; }
  return o;
}
function accordion(midi, dur, { wheeze = 0.25 } = {}) { // two detuned reeds, slow attack, a breathy wheeze
  const o = buf(dur + 0.15), w = rng(midi), bp = new SVF(); const f = 440 * Math.pow(2, (midi - 69) / 12);
  let a = 0, b = 0;
  for (let i = 0; i < o.length; i++) { const t = i / SR; a += f / SR; b += f * 1.007 / SR;
    const reed = ((a % 1) < 0.3 ? 1 : -0.4) + ((b % 1) < 0.3 ? 1 : -0.4);
    const env = Math.min(1, t / 0.09) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.15) : 1) * (0.8 + 0.2 * Math.sin(TAU * 5 * t));
    o[i] = (bp.bp(reed, f * 3, 0.8) * 0.5 + bp.lp(w(), 2000, 0.5) * wheeze) * env * 0.6; }
  return o;
}
function rumble(len, seed = 3) { const o = buf(len), w = rng(seed), lp = new SVF(); for (let i = 0; i < o.length; i++) { const t = i / SR; o[i] = lp.lp(w(), 90, 0.9) * 2.4 * Math.min(1, t / 0.5) * Math.min(1, (len - t) / 0.05); } return o; }
function rustle(len = 0.4, seed = 11) { const o = buf(len), w = rng(seed), hp = new SVF(); for (let i = 0; i < o.length; i++) { const t = i / SR; o[i] = hp.hp(w(), 3000, 0.7) * Math.sin(Math.PI * t / len) * (0.6 + 0.4 * Math.sin(TAU * 30 * t)) * 0.4; } return o; }
function creak(len = 0.4, seed = 5) {
  const o = buf(len), w = rng(seed), bp = new SVF();
  for (let i = 0; i < o.length; i++) { const t = i / SR; const rate = 34 + 16 * Math.sin(TAU * 2 * t); const tick = ((t * rate) % 1) < 0.18 ? 1 : 0.1;
    o[i] = bp.bp(w(), 480 + 160 * Math.sin(TAU * 1.5 * t), 6) * tick * Math.sin(Math.PI * t / len) * 1.4; }
  return o;
}
function snore(len, seed = 9) { // soft breathing in-out
  const o = buf(len), w = rng(seed), bp = new SVF();
  for (let i = 0; i < o.length; i++) { const t = i / SR, ph = (t / 1.0) % 1, env = Math.sin(Math.PI * ph) ** 2;
    o[i] = bp.bp(w(), ph < 0.5 ? 380 : 900, 3) * env * 0.35 * Math.min(1, t / 0.3) * Math.min(1, (len - t) / 0.3); }
  return o;
}
function anvil() { const a = I.bell(1180, 0.5, 3.1, 2.76), b = I.bell(1760, 0.35, 2, 1.41), o = buf(0.6); for (let i = 0; i < o.length; i++) o[i] = (a[i] || 0) * 0.7 + (b[i] || 0) * 0.5; return o; }
const tickAt = (k, g = 0.8, pan = 0, t = 0) => add(perc, I.woodTick(0.55 * Math.pow(2, k / 12)), t, g, pan);

// ---------- helpers ----------
const add = (b, x, t, g = 1, pan = 0) => { if (t >= 0 && t < DURATION) b.addMono(x, t, g, pan); };
const addS = (b, x, t, g = 1) => { if (t >= 0 && t < DURATION) b.addStereo(x.L, x.R, t, g); };
// ticks: n evenly spaced over [a, b), rising (or falling) a semitone each
const ticks = (a, b, n, { from = 0, dir = 1, g = 0.8, pan = 0 } = {}) => { for (let i = 0; i < n; i++) tickAt(from + dir * i, g, typeof pan === 'function' ? pan(i) : pan, a + (i * (b - a)) / n); };
const pops = (t, big = 1) => { add(fx, I.pop(1600 / big), t, 0.6); };

// ---------- the groove: F major, marimba offbeat chords + pizzicato bass (I V IV V per bar) ----------
const CH = [['E3', 'G3', 'C4', 'C2'], ['D3', 'G3', 'B3', 'G2'], ['F3', 'A3', 'C4', 'F2'], ['D3', 'G3', 'B3', 'G2']];
function groove(a, b, { g = 0.32, slow = false } = {}) {
  for (let t = a; t < b - 0.01; t += BEAT) {
    const bar = Math.floor((t - sc.OPEN) / (4 * BEAT) + 1e-6), beat = Math.round(((t - sc.OPEN) / BEAT) % 4), ch = CH[bar % 4];
    if (!slow || beat === 0) add(bassB, I.pizz(m(ch[3]) + (beat % 2 ? 7 : 0), { seed: bar + beat }), t, 0.42 * (g / 0.32));
    if (!slow) for (const n of ch.slice(0, 3)) add(band, I.marimba(m(n) + 12, { decay: 0.2 }), t + E, g * 0.55);
    else add(band, I.musicBox(m(ch[1]) + 12, { decay: 1.2 }), t, g);
  }
}
// the reach tune: C D E F. n notes (3 = one short), each `step` apart
const REACH = ['E5', 'G5', 'A5', 'C6'];
function reachTune(t0, step, n = 3, g = 0.5) { for (let i = 0; i < n; i++) { const x = I.marimba(m(REACH[i]), { decay: i === 3 ? 0.9 : 0.4 }); add(band, x, t0 + i * step, g); add(verb, x, t0 + i * step, g * 0.4); } }
const gurgle = (t, g = 0.6) => { for (let i = 0; i < 4; i++) add(fx, slide(150 + i * 25, 85, 0.11, { gain: 0.45, vib: 0.3, square: 0.5 }), t + i * 0.11, g); };
const kiss = (t, g = 0.5) => { add(fx, slide(900, 2100, 0.06, { gain: 0.35 }), t, g); add(fx, I.pop(2600), t + 0.05, g * 0.6); };
const bonkSnd = (t, g = 1) => { add(perc, I.woodTick(0.42), t, 0.9 * g); add(perc, I.tom(110, 0.3), t, 0.8 * g); add(perc, I.thud(140, 0.08), t, 0.5 * g); };
const flex = (t, len, f0, f1, g = 0.4) => add(fx, slide(f0, f1, len, { gain: 0.3, vib: 0.06, curve: 1 }), t, g);
const twang = (t) => { add(fx, slide(320, 110, 0.35, { gain: 0.45, vib: 0.12, square: 0.6 }), t, 0.6); };

// ---------- the opening: a soft chime swell as the light comes down ----------
for (const [n, d] of [['C5', 0], ['E5', 0.25], ['G5', 0.5], ['C6', 0.8]]) { const x = I.musicBox(m(n), { decay: 1.6 }); add(band, x, 0.1 + d, 0.32); add(verb, x, 0.1 + d, 0.3); }
for (const n of ['C4', 'E4', 'G4']) addS(pad, I.padNote(m(n), 1.8, { cutoff: 1600, attack: 0.5, release: 0.6 }), 0.05, 0.1);
// Pico's brooding tune: E G A C (n notes; a fall breaks it off). squeak = an octave up and thin (Bola's version)
const brood = (t0, step, n = 4, g = 0.5, up = 0) => { for (let i = 0; i < n; i++) { const x = I.marimba(m(REACH[i]) + up, { decay: i === 3 ? 0.9 : 0.35 }); add(band, x, t0 + i * step, g); add(verb, x, t0 + i * step, g * 0.35); } };
const boip = (t, f = 700) => { add(fx, slide(f, f * 1.6, 0.08, { gain: 0.3 }), t, 0.5); add(perc, I.woodTick(0.9), t, 0.25); };
const croak = (t, f = 420, g = 0.5) => { add(fx, slide(f, f * 0.8, 0.14, { gain: 0.35, square: 0.7, vib: 0.2 }), t, g); };
const pomf = (t, g = 0.7) => { add(fx, I.noiseSweep(0.22, 1200, 300, { q: 0.6, pink: true }), t, g); add(perc, I.thud(120, 0.08), t, g * 0.6); };
const cork = (t, g = 0.8) => { add(fx, I.pop(900), t, g); add(fx, slide(600, 1400, 0.05, { gain: 0.25 }), t, g * 0.6); };
const thunk = (t, g = 0.9) => { add(perc, I.woodTick(0.5), t, 0.7 * g); add(perc, I.tom(90, 0.35), t, 0.8 * g); add(perc, I.thud(100, 0.1), t, 0.5 * g); };
const whistle = (t, len, f0, f1, g = 0.4) => add(fx, slide(f0, f1, len, { gain: 0.22, vib: 0.03 }), t, g);
const giggle = (t, n = 5, f = 900, g = 0.35) => { for (let i = 0; i < n; i++) add(fx, slide(f + (i % 2) * 120, f * 1.25, 0.06, { gain: 0.25 }), t + i * 0.11, g); };
const ting = (t, n = 'C7', g = 0.32) => add(perc, I.ting(m(n), { seed: Math.round(t * 10) }), t, g);
const sniff = (t, g = 0.35) => { for (let i = 0; i < 3; i++) add(fx, I.noiseSweep(0.06, 2600, 1800, { q: 1.2, pink: true }), t + i * 0.08, g); };
const step = (t, g = 0.3, k = 0) => add(band, I.pizz(m(['C4', 'E4', 'G4', 'E4'][k % 4]), { seed: 40 + k }), t, g);

// ---------- HOOK (bars 1-2) ----------
groove(Y.yawn, Y.take1, { g: 0.26 });
add(fx, slide(500, 260, 0.45, { gain: 0.28, vib: 0.08 }), Y.yawn + 0.02, 0.5);               // yawn squeak
Y.curl.forEach((t, i) => add(band, I.musicBox(m(['G5', 'E5', 'C5'][i]), { decay: 0.8 }), t, 0.32));
add(fx, snore(1.6, 9), Y.curled + 0.1, 0.5);
Y.hops.slice(0, 2).forEach((t) => boip(t)); boip(Y.hops[1] + 0.48, 760);
// (2:3 music stops) "ting"
ting(Y.take1, 'E7', 0.38); add(fx, slide(800, 1600, 0.1, { gain: 0.25 }), Y.take1, 0.4);
croak(Y.love1 + 0.05, 620, 0.45);
// ---------- THE THREE TRIES (bars 3-6) ----------
for (let i = 0; i < 6; i++) step(Y.tiptoe + i * 0.08, 0.22, i);
Y.pats.forEach((t) => add(perc, I.woodTick(1.2), t + 0.05, 0.45));
boip(Y.sit1); brood(Y.sit1 + 0.25, BEAT * 0.5, 4, 0.45);
add(fx, creak(0.9, 7), Y.tip[0], 0.55);
brood(Y.tip[0], BEAT * 0.5, 3, 0.35);                                                           // the tune wobbles ...
add(fx, slide(700, 300, Y.plant - Y.tip[1], { gain: 0.25, vib: 0.1 }), Y.tip[1], 0.45);
thunk(Y.plant, 0.85);                                                                            // L1 beak planted
tickAt(4, 0.5, 0, Y.pedal); tickAt(6, 0.5, 0, Y.pedal + 0.25);
cork(Y.unplant + 0.1);
boip(Y.sit2); brood(Y.sit2 + 0.1, BEAT * 0.35, 2, 0.4);
add(fx, slide(900, 300, Y.flop - Y.sit2 - 0.2, { gain: 0.22 }), Y.sit2 + 0.2, 0.4);
pomf(Y.flop, 0.85);
add(perc, I.bell(2600, 0.5), Y.idea, 0.35);
for (let i = 0; i < 8; i++) add(perc, I.woodTick(1.6 + 0.1 * (i % 2)), Y.wobble[0] + i * 0.125, 0.18);   // brush roll, quiet
brood(Y.balanced - 0.3, BEAT * 0.4, 4, 0.5);                                                       // the tune completes
croak(Y.brood + 0.2, 520, 0.5);
// ---------- THE EGG GROWS LEGS (bars 7-9) ----------
for (const n of ['C4', 'E4', 'G4']) addS(pad, I.padNote(m(n), 3.6, { cutoff: 1400, attack: 0.4, release: 0.8 }), B(7), 0.07);
brood(B(7), BEAT, 4, 0.22, 12);                                                                   // lullaby on the music box octave
add(fx, slide(300, 360, 0.25, { gain: 0.25, vib: 0.2 }), Y.mm, 0.4);                              // Bola's sleepy "mm?"
add(fx, I.noiseSweep(0.4, 600, 1800, { q: 1.5, pink: true }), Y.wiggle, 0.25);
Y.legs.forEach((t, i) => add(fx, slide(700 + i * 160, 1100 + i * 200, 0.07, { gain: 0.3 }), t, 0.5));   // four rising pips
add(fx, I.pop(1300), Y.snout, 0.7); add(fx, slide(500, 1500, 0.1, { gain: 0.3 }), Y.snout, 0.5);   // "poit"
add(perc, I.woodTick(0.8), Y.slideEyes, 0.5);
for (let i = 0; i < 6; i++) add(perc, I.woodTick(2.2), Y.beetle + i * 0.06, 0.12);
sniff(Y.beetle + 0.15);
// ---------- THE RIDE AND THE ARCH (bars 10-13) ----------
add(fx, creak(0.35, 9), Y.stand, 0.45);
for (let t = Y.walk[0], k = 0; t < Y.snuffle - 0.05; t += BEAT / 2, k++) step(t, 0.26, k);
sniff(Y.snuffle); add(fx, slide(900, 1300, 0.12, { gain: 0.2 }), Y.snuffle + 0.1, 0.4);           // whoa
groove(Y.proud, Y.underArch, { g: 0.24 });
brood(Y.proud, BEAT * 0.5, 4, 0.4);                                                               // the march
add(band, I.marimba(m('C5'), { decay: 0.4 }), Y.underArch, 0.35);
add(band, I.marimba(m('C5'), { decay: 0.4 }), Y.uhoh, 0.3);
// (12:4 silence)
thunk(Y.bonk1, 1);                                                                                // L3 BONK
add(fx, slide(220, 160, 0.3, { gain: 0.3, square: 0.5 }), Y.bonk1 + 0.25, 0.4);                  // rubber stretch
whistle(Y.flip[0], Y.flip[1] - Y.flip[0], 500, 1800);
pomf(Y.landBack, 0.7);
// ---------- NOSE TO NOSE, JUMP, DART (bars 14-17) ----------
groove(B(14), Y.lean[0], { g: 0.2, slow: true });
for (let i = 0; i < 2; i++) add(fx, slide(1200, 1500, 0.05, { gain: 0.2 }), Y.tailSee + i * 0.15, 0.4);
add(perc, I.woodTick(0.8), Y.tailSee + 0.3, 0.5);
sniff(Y.stop); add(perc, I.bell(2600, 0.5), Y.turn, 0.3);
Y.lean.forEach((t, i) => tickAt(6 - i * 2, 0.45, 0, t));
// (15:3-15:4 silence)
add(fx, slide(700, 820, 0.12, { gain: 0.25, square: 0.5 }), Y.awk, 0.45);                       // "awk?"
add(fx, I.boing(), Y.jump + 4 * F, 0.8); add(fx, slide(500, 2000, Y.squashP - Y.jump, { gain: 0.25 }), Y.jump + 4 * F, 0.45);
pomf(Y.squashP, 0.5); whistle(Y.squashP + 3 * F, 0.5, 900, 2200, 0.35);
add(perc, I.thud(90, 0.12), Y.bolaLand, 0.8);
add(fx, slide(420, 560, 0.15, { gain: 0.22 }), Y.bolaLand + 0.2, 0.4);                           // "hm?"
whistle(Y.shadow - 0.3, Y.dart - Y.shadow + 0.3, 2000, 500, 0.4);
thunk(Y.dart, 0.8);                                                                               // L5 THUNK, soft and round
add(fx, slide(320, 110, 0.75, { gain: 0.4, vib: 0.18, square: 0.6 }), Y.twang[0], 0.55);         // doi-oi-oing
croak(Y.droop, 300, 0.35);
// ---------- POP, ROLL HOME, BONK AGAIN (bars 18-20) ----------
groove(Y.grab, Y.pull[0], { g: 0.2, slow: true });
Y.pull.forEach((t, i) => { add(fx, creak(0.25, 21 + i), t, 0.5); tickAt(i * 3, 0.5, 0, t); });
add(fx, I.pop(700), Y.pop, 0.9); cork(Y.pop + 0.02, 0.9);                                         // L6 POP
for (let i = 0; i < 14; i++) add(band, I.marimba(m(['C6', 'B5', 'A5', 'G5', 'F5', 'E5', 'D5'][i % 7]), { decay: 0.15 }), Y.runBack - 0.25 + i * 0.05, 0.3);
add(fx, rumble(Y.bonk2 - Y.pop, 4), Y.pop + 0.1, 0.35);
thunk(Y.bonk2, 1);                                                                                // L6b same BONK
add(fx, slide(800, 400, 0.5, { gain: 0.2, vib: 0.05 }), Y.slideDown, 0.4);
for (let i = 0; i < 3; i++) add(perc, I.ting(m(['E7', 'G7', 'C8'][i]), { seed: 60 + i }), Y.bonk2 + 0.25 + i * 0.12, 0.15);
add(fx, rumble(Y.meet - Y.cut, 5), Y.cut, 0.35); add(perc, I.woodTick(0.6), Y.meet, 0.6);       // rolling rumble, soft tok
for (let i = 0; i < 4; i++) add(band, accordion(m(['C3', 'D3', 'C3', 'B2'][i]), 0.18, { wheeze: 0.3 }), Y.wobbleIn - 0.25 + i * 0.3, 0.5);   // wobbly bassoon-ish steps
// ---------- TWO EGGS, THE TRUTH (bars 21-23) ----------
add(perc, I.woodTick(0.9), Y.twoEggs, 0.5); add(perc, I.woodTick(1.1), Y.twoEggs + 0.65, 0.5);
add(perc, I.bell(1180, 0.5, 3.1, 2.76), Y.tonk, 0.5); add(perc, I.woodTick(0.45), Y.tonk, 0.6);   // TONK: stone
add(fx, slide(1400, 1550, 0.45, { gain: 0.18, vib: 0.5 }), Y.tonk + 0.05, 0.4);                  // flexatone shiver
add(fx, I.boing(), Y.shiverEnd, 0.5);
Y.uncurl.forEach((t, i) => add(band, I.pizz(m(['C5', 'E5', 'G5'][i]), { seed: 50 + i }), t, 0.45));
add(fx, slide(500, 750, 0.12, { gain: 0.22 }), Y.uncurl[2] + 0.3, 0.4);                         // "hm!"
for (let i = 0; i < 3; i++) add(perc, I.woodTick(1.0 + i * 0.1), Y.lookAround + i * BEAT / 3, 0.4);
for (const n of ['C4', 'E4', 'G4', 'C5']) addS(pad, I.padNote(m(n), 2.2, { cutoff: 1800, attack: 0.1, release: 0.8 }), Y.blush, 0.11);
giggle(Y.blush + 0.5, 6, 950, 0.3); giggle(Y.giggle, 6, 700, 0.35); giggle(Y.giggle + 0.1, 6, 1000, 0.3);
groove(Y.blush, Y.bump, { g: 0.22 });
brood(Y.giggle, BEAT * 0.5, 4, 0.35);                                                             // the tune resolves
// ---------- BUTTON: BOLA'S EGG (bars 24-25) ----------
add(perc, I.woodTick(0.7), Y.bump, 0.55); sniff(Y.squint);
ting(Y.gasp, 'E7', 0.38);
for (let i = 0; i < 4; i++) step(Y.climbB + i * 0.1, 0.25, i);
brood(Y.brood2, BEAT * 0.25, 4, 0.4, 12); croak(Y.brood2 + 0.25, 900, 0.4);                     // squeaky high brood tune, Bola's croak
add(perc, I.woodTick(0.8), Y.toCam, 0.5);
pomf(Y.stack + 0.55, 0.6); add(band, I.marimba(m('C6'), { decay: 1.0 }), Y.stack + 0.6, 0.45);
// ---------- END CARD ----------
{
  const L0 = Y.end;
  add(fx, rumble(0.7, 7), L0, 0.25); add(fx, I.pop(1300), L0 + 0.7, 0.6);
  for (let i = 0; i < 5; i++) add(fx, I.pop(1100 + i * 120), L0 + 0.1 + i * 0.16, 0.35);
  brood(L0 + 1.1, BEAT * 0.4, 4, 0.5);
  for (const n of ['C3', 'E3', 'G3', 'C4']) addS(band, I.brassNote(m(n), 1.0), L0 + 2.1, 0.11);
  for (const n of ['C4', 'E4', 'G4']) addS(pad, I.padNote(m(n), 2.6, { cutoff: 1400, attack: 0.3, release: 1.0 }), L0 + 2.1, 0.09);
  add(perc, I.ting(m('G7'), { seed: 70 }), Y.subscribe, 0.3);
}

// ---------- mix ----------
const stems = { band, bass: bassB, perc, fx, pad, verb: reverb(verb, { room: 0.8, damp: 0.35 }) };
// effects sit under the music (owner: never bursting); master to -16 LUFS, then shorts_audio.sh makes the upload mix
const GAIN = { band: 1.0, bass: 0.8, perc: 0.55, fx: 0.55, pad: 1.5, verb: 0.8 };
const out = path.join(__dirname, 'out');
require('fs').mkdirSync(out, { recursive: true });
const mixb = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mixb, 30);
// the silences (the sound column says "Silence"): each held moment before a punchline
for (const [a, b] of [[Y.hush, Y.bonk1 - 0.003], [Y.nose, Y.awk - 0.003], [Y.toCam, Y.toCam + BEAT - 0.003]]) MIX.gate(mixb, a, b);
MIX.fadeOut(mixb, DURATION - 0.5, DURATION);
{ const n = Math.round(0.15 * 44100 * (mixb.L.length / (DURATION * 44100))); for (let i = 0; i < n && i < mixb.L.length; i++) { const g = i / n; mixb.L[i] *= g; mixb.R[i] *= g; } }   // short fade-in
const M = MIX.master(mixb, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });   // upload mix: loudness.sh takes it to -14 LUFS, true peak -1.5 dB
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
