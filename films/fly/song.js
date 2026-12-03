// FLY!: the soundtrack (built from EGG!'s), synthesized from score.js (same clock as the picture).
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
const whoosh = (t, len = 0.5, g = 0.5) => add(fx, I.noiseSweep(len, 500, 2400, { q: 0.8, pink: true }), t, g);
const fwup = (t, g = 0.35) => add(fx, I.noiseSweep(0.12, 900, 300, { q: 1.0, pink: true }), t, g);
const ping = (t, n) => { add(perc, I.ting(m(n), { seed: Math.round(t * 7) }), t, 0.32); add(fx, slide(1500, 2600, 0.05, { gain: 0.22 }), t, 0.35); };
const pif = (t, k = 0) => add(fx, slide(1300 + k * 120, 1000 + k * 120, 0.05, { gain: 0.2 }), t, 0.3);
const ding = (t) => add(perc, I.bell(2600, 0.5), t, 0.35);
// the flying tune: five rising notes on the flute-ish music box; n notes (a try breaks it), up = an octave up and thin
const FLYT = ['C5', 'D5', 'E5', 'G5', 'C6'];
const flyTune = (t0, step_, n = 5, g = 0.45, up = 0, inst = 'flute') => { for (let i = 0; i < n; i++) { const x = inst === 'flute' ? I.musicBox(m(FLYT[i]) + up, { decay: i === 4 ? 1.2 : 0.5 }) : I.marimba(m(FLYT[i]) + up, { decay: i === 4 ? 0.9 : 0.35 }); add(band, x, t0 + i * step_, g); add(verb, x, t0 + i * step_, g * 0.4); } };

// ---------- HOOK ----------
flyTune(Y.glide, 0.16, 5, 0.42); whoosh(Y.pass - 0.25, 0.5, 0.55);
add(fx, slide(600, 1400, 0.45, { gain: 0.2, vib: 0.3 }), Y.pass, 0.4);      // whirr
pomf(Y.bump, 0.6); add(fx, I.noiseSweep(0.08, 2000, 800, { q: 1, pink: true }), Y.perchLand, 0.3);
add(band, I.musicBox(m('G5'), { decay: 1.0 }), Y.push1, 0.3);
add(perc, I.woodTick(0.9), Y.arms, 0.4); add(perc, I.woodTick(1.0), Y.arms + 0.25, 0.4);
pif(Y.pawFlap); pif(Y.pawFlap + 0.25, 1); flyTune(Y.pawFlap + 0.05, 0.12, 2, 0.3, 12, 'marimba');
ding(Y.earIdea); boip(Y.hops); boip(Y.hops + 0.25, 780);
// ---------- TRY 1: EARS ----------
groove(Y.onStone, Y.tire, { g: 0.22 });
add(fx, I.noiseSweep(0.4, 400, 1200, { q: 0.8, pink: true }), Y.onStone, 0.3);
for (let i = 0; i < 2; i++) fwup(Y.slowFlap + i * 0.25);
for (let i = 0; i < 6; i++) fwup(Y.fastFlap + i * 0.083, 0.3);
add(fx, slide(300, 600, Y.tire - Y.feetOff, { gain: 0.18, vib: 0.4 }), Y.feetOff, 0.4);            // rising hum
croak(Y.feetOff + 0.5, 700, 0.35);                                                                    // Pico "awk?"
for (let i = 0; i < 3; i++) add(fx, slide(600 - i * 120, 480 - i * 120, 0.15, { gain: 0.2 }), Y.tire + i * 0.17, 0.4);   // the hum sags
add(fx, I.boing(), Y.drop, 0.5); add(fx, I.boing(), Y.ground, 0.4);
thunk(Y.bonk, 1);                                                                                    // L1 BONK
pomf(Y.picoLand, 0.7); ticks(Y.picoLand + 0.3, Y.picoLand + 0.5, 2, { from: 6, g: 0.4 });
add(fx, slide(500, 900, 0.2, { gain: 0.2 }), Y.uncurl + 0.2, 0.3);
for (let i = 0; i < 2; i++) fwup(Y.yearn + i * 0.2, 0.3); add(band, I.marimba(m('E5'), { decay: 0.5 }), Y.yearn + 0.3, 0.35);
// ---------- TRY 2: THE LIFT ----------
for (let i = 0; i < 3; i++) add(band, I.pizz(m(['C5', 'D5', 'E5'][i]), { seed: 70 + i }), Y.think + i * 0.17, 0.3);
ding(Y.idea); flyTune(Y.idea + 0.25, 0.12, 5, 0.38);
add(perc, I.woodTick(1.3), Y.tail, 0.4); for (let i = 0; i < 2; i++) add(fx, slide(900, 1200, 0.05, { gain: 0.2 }), Y.tail + 0.2 + i * 0.12, 0.3);
add(fx, I.noiseSweep(0.4, 400, 1300, { q: 0.8, pink: true }), Y.brace, 0.3);
for (let t = Y.lift1; t < Y.lift3; t += 0.12) fwup(t, 0.26);
add(fx, creak(1.4, 31), Y.lift1, 0.35); add(fx, creak(1.0, 33), Y.lift2, 0.4);
for (let i = 0; i < 16; i++) add(perc, I.woodTick(1.8 + 0.1 * (i % 2)), Y.brace + i * 0.125, 0.12 + 0.01 * i);   // brush roll
ping(Y.ping1, 'C7'); ping(Y.ping2, 'D7'); ping(Y.ping3, 'E7'); ping(Y.ping4, 'G7');
// (lift3 to pop: silence, the mix is gated)
cork(Y.pop, 0.85); add(fx, I.noiseSweep(0.35, 2400, 500, { q: 0.6, pink: true }), Y.pop + 0.02, 0.5);   // L2 POP + fwoof
for (let i = 0; i < 10; i++) add(fx, slide(1800, 2100, 0.03, { gain: 0.15 }), Y.hang + i * 0.06, 0.3);   // tiny fipfipfip
add(perc, I.woodTick(0.8), Y.toCam1, 0.45); pomf(Y.pinkLand, 0.45);
add(fx, slide(1400, 1900, 0.08, { gain: 0.2 }), Y.blush, 0.35);                                           // "eep"
for (let i = 0; i < 2; i++) add(band, I.marimba(m(['A5', 'F5'][i]), { decay: 0.5 }), Y.cu1 + i * 0.25, 0.3);
[Y.fl1, Y.fl2, Y.fl3, Y.fl4].forEach((t, i) => { pif(t, i); add(band, I.marimba(m(FLYT[i]), { decay: 0.4 }), t, 0.35); });
add(band, I.marimba(m('C6'), { decay: 0.9 }), Y.wings, 0.38); fwup(Y.wings + 0.1); fwup(Y.wings + 0.3); ding(Y.wings + 0.2);
Y.puff.forEach((t, i) => add(band, I.pizz(m(['C3', 'E3', 'G3'][i]), { seed: 80 + i }), t, 0.45));
add(fx, slide(1800, 2300, 0.12, { gain: 0.22 }), Y.squeak, 0.45);                                         // L3 tiny squeak
add(fx, slide(420, 180, 0.6, { gain: 0.28, vib: 0.35, square: 0.6 }), Y.squeak + 0.1, 0.45);             // balloon pthhh
add(fx, I.noiseSweep(0.15, 1500, 800, { q: 0.8, pink: true }), Y.blowCrest, 0.3); ticks(Y.blowCrest + 0.15, Y.blowCrest + 0.5, 3, { from: 4, g: 0.35 });
for (let i = 0; i < 6; i++) step(Y.march + i * 0.2, 0.24, i);
// ---------- TRY 3: BORROWED FEATHERS ----------
for (let i = 0; i < 4; i++) step(Y.cutL + i * 0.125, 0.2, i + 2);
for (let i = 0; i < 6; i++) add(fx, I.noiseSweep(0.06, 3000, 2000, { q: 1.5, pink: true }), Y.edge + i * 0.16, 0.18);   // skit skit
boip(Y.leap); flyTune(Y.leap + 0.2, 0.16, 5, 0.32, 12);
Y.pip.forEach((t, i) => add(fx, slide(1900 - i * 200, 1500 - i * 200, 0.05, { gain: 0.2 }), t, 0.35));
add(band, I.musicBox(m('E6'), { decay: 1.2 }), Y.eyeOpen, 0.25);
add(perc, I.woodTick(0.8), Y.cu2, 0.45);
whistle(Y.fall, Y.whump - Y.fall, 1600, 700, 0.35); thunk(Y.whump, 0.95); pomf(Y.whump + 0.02, 0.6);   // L4 WHUMP
add(fx, rumble(Y.tick - Y.rollDown, 6), Y.rollDown, 0.3);
add(perc, I.woodTick(1.1), Y.tick, 0.45); add(perc, I.woodTick(0.9), Y.tock, 0.45);
add(fx, I.noiseSweep(0.3, 300, 900, { q: 2, pink: true }), Y.peel, 0.3); add(fx, I.pop(1300), Y.dazed, 0.5);
for (let i = 0; i < 3; i++) add(perc, I.ting(m(['E7', 'G7', 'C8'][i]), { seed: 90 + i }), Y.dazed + 0.1 + i * 0.12, 0.14);
// ---------- LOW POINT AND THE TURN ----------
Y.unc.forEach((t, i) => { add(band, I.musicBox(m(['E5', 'D5', 'C5'][i]), { decay: 1.0 }), t, 0.3); add(perc, I.woodTick(1.4), t + 0.1, 0.2); });
sniff(Y.sniff, 0.3);
add(band, I.marimba(m('C4'), { decay: 1.2 }), Y.hears + 0.15, 0.35);
for (let i = 0; i < 4; i++) step(Y.pads + i * 0.12, 0.18, i);
for (const n of ['C4', 'E4', 'G4', 'C5']) addS(pad, I.padNote(m(n), 1.2, { cutoff: 1800, attack: 0.15, release: 0.6 }), Y.tuck, 0.12);   // warm chord
add(perc, I.woodTick(1.2), Y.tuck + 0.15, 0.3);
add(fx, I.thud(130, 0.08), Y.nudge, 0.4); add(fx, slide(800, 1100, 0.08, { gain: 0.2 }), Y.nudge + 0.05, 0.3);
add(fx, I.thud(110, 0.08), Y.bumpBack, 0.45); giggle(Y.bumpBack + 0.2, 3, 1000, 0.3);
groove(Y.bumpBack, Y.top, { g: 0.2 });
croak(Y.push, 520, 0.45); add(fx, rumble(Y.top - Y.push, 7), Y.push, 0.3); whistle(Y.push, Y.top - Y.push, 600, 1600, 0.3);
// (top to tipBack: silence)
add(fx, creak(0.2, 41), Y.tipBack, 0.3);
add(fx, rumble(Y.splat - Y.tipBack, 8), Y.tipBack + 0.05, 0.4);
thunk(Y.splat, 0.8); add(fx, I.boing(), Y.splat + 0.05, 0.6); whistle(Y.splat + 0.1, 0.4, 700, 1800, 0.35);   // L5 SPLAT-BOING
add(perc, I.bell(3200, 0.6), Y.hopTop, 0.3);
pomf(Y.land, 0.7); add(fx, I.boing(), Y.land + 0.15, 0.35); pomf(Y.rollStop, 0.4);
Y.unc.forEach((_, i) => add(band, I.pizz(m(['C5', 'E5', 'G5'][i]), { seed: 50 + i }), Y.rollStop + 0.1 + i * 0.125, 0.4));
flyTune(Y.again, 0.25, 2, 0.4); add(fx, I.pop(1400), Y.again + 0.3, 0.4);
for (let i = 0; i < 2; i++) add(perc, I.clap({ seed: 5 + i }), Y.wow + 0.2 + i * 0.17, 0.25); croak(Y.wow + 0.1, 640, 0.4);
// ---------- PICO WANTS TO ROLL ----------
add(fx, slide(800, 1800, 0.25, { gain: 0.2 }), Y.cutL2, 0.35); for (let i = 0; i < 6; i++) step(Y.cutL2 + 0.1 + i * 0.1, 0.18, i);
Y.tuckP.forEach((t, i) => tickAt(i * 3, 0.45, 0, t));
for (let i = 0; i < 12; i++) add(perc, I.woodTick(1.6 + 0.1 * (i % 2)), Y.tip + i * 0.1, 0.1 + 0.01 * i);   // drum roll
thunk(Y.thunk1, 0.7); thunk(Y.thunk2, 0.6); add(fx, creak(0.5, 43), Y.creak, 0.4);
thunk(Y.stall, 0.85); add(perc, I.woodTick(0.6), Y.stall + 0.05, 0.4);                                  // L6 stall
add(perc, I.woodTick(1.0), Y.pedal, 0.4); add(perc, I.woodTick(1.1), Y.pedal + 0.25, 0.4); giggle(Y.pedal + 0.2, 6, 760, 0.35);
add(fx, I.pop(1200), Y.rights, 0.4); ticks(Y.rights + 0.15, Y.rights + 0.4, 3, { from: 3, g: 0.35 });
for (let i = 0; i < 8; i++) add(perc, I.woodTick(1.8), Y.salute + i * 0.06, 0.1); flyTune(Y.salute + 0.1, 0.2, 2, 0.35);
// ---------- PAYOFF: BOLA FLIES ----------
for (let i = 0; i < 3; i++) step(Y.run + i * 0.08, 0.25, i); add(fx, I.noiseSweep(0.12, 900, 1800, { q: 1, pink: true }), Y.run + 0.25, 0.3);
add(fx, rumble(Y.lip - Y.roll, 9), Y.roll, 0.45);
whoosh(Y.lip, 0.4, 0.55); whistle(Y.lip, Y.open[0] - Y.lip, 600, 1600, 0.35);
Y.open.forEach((t, i) => add(band, I.musicBox(m(['C6', 'E6', 'G6'][i]), { decay: 0.6 }), t, 0.3));
add(fx, I.noiseSweep(0.4, 300, 900, { q: 0.7, pink: true }), Y.kite, 0.35);
flyTune(Y.track, 0.2, 5, 0.5); flyTune(Y.track, 0.2, 5, 0.3, 12, 'marimba');                            // the whole flying tune, at last
groove(Y.track, Y.proud, { g: 0.26 });
for (const n of ['C4', 'E4', 'G4', 'C5']) addS(pad, I.padNote(m(n), 1.6, { cutoff: 2200, attack: 0.2, release: 0.8 }), Y.touch, 0.12);
add(fx, I.noiseSweep(1.0, 600, 1200, { q: 0.5, pink: true }), Y.touch, 0.2);                               // wind
pomf(Y.perch, 0.55); add(fx, I.noiseSweep(0.08, 2000, 800, { q: 1, pink: true }), Y.picoPerch, 0.3);
// (proud to pff: silence)
add(fx, I.noiseSweep(0.18, 1500, 600, { q: 0.8, pink: true }), Y.pff, 0.45);                            // L7 "pff"
for (let i = 0; i < 5; i++) add(perc, I.woodTick(1.6 + i * 0.05), Y.pff + 0.35 + i * 0.07, 0.2);
add(perc, I.woodTick(0.8), Y.eye, 0.4);
add(fx, I.noiseSweep(0.12, 3000, 1500, { q: 1.2, pink: true }), Y.leaf - 0.45, 0.3); add(band, I.marimba(m('E5'), { decay: 1.0 }), Y.leaf, 0.35);
giggle(Y.toCam, 5, 900, 0.3); add(band, I.musicBox(m('C6'), { decay: 1.4 }), Y.toCam + 0.3, 0.32);
// (the end card plays the series theme tag, mixed in by the build)


// ---------- mix ----------
const stems = { band, bass: bassB, perc, fx, pad, verb: reverb(verb, { room: 0.8, damp: 0.35 }) };
// effects sit under the music (owner: never bursting); master to -16 LUFS, then shorts_audio.sh makes the upload mix
const GAIN = { band: 1.0, bass: 0.8, perc: 0.55, fx: 0.55, pad: 1.5, verb: 0.8 };
const out = path.join(__dirname, 'out');
require('fs').mkdirSync(out, { recursive: true });
const mixb = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mixb, 30);
// the silences (the sound column says "Silence"): each held moment before a punchline
for (const [a, b] of [[Y.lift3 + 0.05, Y.pop - 0.003], [Y.cu2, Y.cu2 + 0.37], [Y.top + 0.1, Y.tipBack - 0.003], [Y.proud + 0.1, Y.pff - 0.003], [Y.end, DURATION]]) MIX.gate(mixb, a, b);
MIX.fadeOut(mixb, Y.end - 0.3, Y.end);
{ const n = Math.round(0.15 * 44100 * (mixb.L.length / (DURATION * 44100))); for (let i = 0; i < n && i < mixb.L.length; i++) { const g = i / n; mixb.L[i] *= g; mixb.R[i] *= g; } }   // short fade-in
const M = MIX.master(mixb, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });   // upload mix: loudness.sh takes it to -14 LUFS, true peak -1.5 dB
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
