// HIC!: the soundtrack, synthesized from score.js (same clock as the picture).
// A music-box lullaby in F that never gets past its second bar, because every hiccup stops it dead.
// Every hiccup has its own sound; every climb is a chain of woodblock ticks, each a semitone higher.
const path = require('path');
const { SR, Bus, reverb, rng, SVF } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { B, BEAT, DURATION, m, sync: Y } = sc;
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

// ---------- the lullaby: F major, music box + soft pad. It never gets past bar 2 until the very end ----------
const TUNE = [['A4', 0, 1], ['C5', 1, 1], ['F5', 2, 2], ['E5', 4, 1], ['D5', 5, 1], ['C5', 6, 2], ['Bb4', 8, 1], ['A4', 9, 1], ['G4', 10, 1], ['A4', 11, 1], ['F4', 12, 4]];
function lullaby(t0, stop, { g = 0.42, full = false } = {}) {
  for (const [n, b, d] of TUNE) {
    const t = t0 + b * BEAT; if (t >= stop - 0.01) break; if (!full && b >= 8) break;
    const x = I.musicBox(m(n), { decay: 1.6 }); add(band, x, t, g); add(verb, x, t, g * 0.7);
  }
  const chords = [['F3', 'A3', 'C4'], ['C3', 'G3', 'Bb3'], ['Bb2', 'D3', 'F3'], ['F3', 'A3', 'C4']];
  chords.forEach((ch, i) => {
    const t = t0 + i * 4 * BEAT; if (t >= stop - 0.01 || (!full && i >= 2)) return;
    const len = Math.min(4 * BEAT, stop - t);
    for (const n of ch) addS(pad, I.padNote(m(n), len, { cutoff: 1200, attack: 0.25, release: 0.3 }), t, 0.09);
    add(bassB, I.pizz(m(ch[0]) - 12, { seed: i }), t, 0.35);
  });
}

// ---------- HOOK (bars 1-2): the greedy leaf gulp ----------
for (let i = 0; i < 8; i++) { add(band, I.pizz(m(['F4', 'A4', 'C5', 'A4', 'F4', 'A4', 'C5', 'F5'][i]), { seed: i }), i * E, 0.4); add(bassB, I.pizz(m(i % 2 ? 'C3' : 'F2'), { seed: i + 9 }), i * E, i % 2 ? 0 : 0.3); }
for (let i = 0; i < 4; i++) add(fx, I.pop(700 + (i % 2) * 200), Y.munch[0] + i * E * 0.5 + 0.02, 0.35);   // nom nom
add(fx, slide(300, 1800, 0.22, { gain: 0.35 }), Y.gulp - 0.2, 0.5);            // slurp
add(fx, tuba(m('C3'), 0.12, 6), Y.gulp, 0.9); add(perc, I.thud(120, 0.08), Y.gulp, 0.7);   // GULP
add(fx, slide(1600, 300, Y.lumpDown[1] - Y.lumpDown[0], { gain: 0.35, curve: 0.8 }), Y.lumpDown[0], 0.5);   // falling slide whistle
add(perc, I.thud(90, 0.12), Y.land, 0.9); add(fx, I.bwomp(), Y.land, 0.5);     // bloomp
for (let i = 0; i < 4; i++) add(fx, slide(160 + i * 30, 90, 0.12, { gain: 0.5, vib: 0.3, square: 0.6 }), Y.rumble[0] + i * 0.12, 0.6);   // tummy gurgle
ticks(Y.climb1[0], Y.climb1[1], 4, { from: 0 });
add(fx, hic(1250, 0.085), Y.pop1, 1.0); pops(Y.pop1);
// ---------- PLAIN HICCUP (bars 3-4) ----------
lullaby(B(3), Y.climb2[1] + 0.25);
add(fx, slide(400, 700, 0.25, { gain: 0.2 }), Y.reach, 0.4);   // stretches for a second leaf
ticks(Y.climb2[0], Y.climb2[1], 6, { from: -4 });
add(band, I.pizz(m('E4'), { seed: 5 }), Y.eye2, 0.4);               // the eye opens
add(fx, hic(1250, 0.085, 0.5), Y.pop2, 0.8); add(fx, tuba(m('F2'), 0.22, 5), Y.pop2, 1.0); add(fx, I.bwomp(), Y.pop2, 0.5); add(perc, I.thud(70, 0.1), Y.pop2, 0.6);
add(fx, I.paperFwip(1.6, 4), Y.pop2 + 0.05, 0.6);                     // the leaf flies off
add(perc, I.bell(2600, 0.5), Y.idea, 0.35);                         // idea "ding"
// ---------- THE KNOT (bars 5-8): tied on screen, then uncorked by the queued hiccups ----------
add(fx, slide(400, 900, Y.stretchUp[1] - Y.stretchUp[0], { gain: 0.3 }), Y.stretchUp[0], 0.5);   // neck stretches up: rising slide
for (let i = 0; i < 5; i++) add(fx, slide(900 + i * 140, 1400 + i * 160, 0.07, { gain: 0.25 }), Y.wrap[0] + i * (Y.wrap[1] - Y.wrap[0]) / 5, 0.4);   // round he goes
add(fx, slide(1600, 2600, 0.12, { gain: 0.35, square: 0.3 }), Y.tie[1], 0.6);   // pulled tight: squeak
lullaby(Y.smug, Y.swell[1] + 0.2, { g: 0.36 });
[Y.q1, Y.q2, Y.q3].forEach(([a, b], i) => { ticks(a, b, 3, { from: i * 3, g: 0.7 }); add(perc, I.woodTick(0.32), b, 1.1); add(fx, I.pop(2400 + i * 300), b + 0.02, 0.35); });
add(fx, slide(180, 900, Y.swell[1] - Y.swell[0], { gain: 0.35, square: 0.6, vib: 0.03 }), Y.swell[0], 0.6);   // rubber stretch
add(fx, creak(0.45), Y.creak, 0.8);
Y.trip.forEach((t, i) => {
  const x = I.marimba(m(['C6', 'E6', 'G6'][i]), { decay: 0.35 }); add(band, x, t, 0.8);
  add(fx, hic(1500 + i * 250, 0.06, 0.4), t, 0.7);
  add(fx, slide(1400 - i * 250, 900 - i * 250, 0.12, { gain: 0.3 }), t + 0.02, 0.5);   // each one shoves the knot looser
});
add(fx, slide(2600, 1600, 0.12, { gain: 0.3, square: 0.3 }), Y.slinky - 0.25, 0.5);   // the last of the knot slips free
add(fx, slide(220, 260, 0.5, { gain: 0.35, vib: 0.25, square: 0.4 }), Y.slinky, 0.5);   // neck wobbles back to normal
// ---------- THE SNEAKY ONE (bars 9-13): no water ----------
add(fx, I.noiseSweep(0.35, 1000, 400, { q: 0.6, pink: true }), Y.sigh, 0.3);         // a small "phew"
for (let i = 0; i < 8; i++) { if (i === 4) continue; add(band, I.pizz(m(['F4', 'A4', 'C5', 'A4'][i % 4]), { seed: i }), Y.sneak1[0] + i * E, 0.35); }   // he hums; stops when he looks
ticks(Y.sneak1[0], Y.sneak1[1], 3, { from: 0, g: 0.4 });                          // the bump tiptoes up
add(band, I.pizz(m('E4'), { seed: 7 }), Y.glance, 0.45);                          // he glances: it freezes flat
ticks(Y.sneak2[0], Y.sneak2[1], 3, { from: 3, g: 0.8 });                          // it runs up
add(fx, slide(1200, 2600, 0.12, { gain: 0.5 }), Y.take, 0.5); add(fx, I.boing(), Y.take, 0.25);   // eep
add(fx, hic(1250, 0.085), Y.rocket, 1.0); add(fx, tuba(m('F2'), 0.22, 5), Y.rocket, 0.7); pops(Y.rocket);   // the big HIC
add(perc, I.thud(55, 0.2), Y.rocket + 0.04, 1.0);                                  // its recoil slams his neck down
add(band, accordion(m('C3'), 0.18, { wheeze: 0.6 }), Y.rocket + 0.04, 0.9);  // accordion crunch
add(band, accordion(m('F#3'), 0.18, { wheeze: 0.6 }), Y.rocket + 0.06, 0.6);
ticks(Y.climb4[0], Y.climb4[1], 5, { from: 0, pan: (i) => (i % 2 ? 0.6 : -0.6) });
add(band, accordion(m('A4'), 0.6), Y.pop4, 1.0); add(fx, hic(900, 0.05, 0.25), Y.pop4, 0.5);   // the tune's first note
ticks(Y.pop4 + 0.1, Y.pop4b - 0.1, 3, { from: 4, g: 0.6 });
add(band, accordion(m('C5') - 12, 0.5), Y.pop4b, 1.0); add(fx, hic(900, 0.05, 0.25), Y.pop4b, 0.5); add(fx, I.boing(), Y.pop4b + 0.05, 0.4);   // the second note, low honk
// ---------- THE PLUG (bars 14-19) ----------
add(fx, I.noiseSweep(0.3, 600, 3000, { q: 0.9, pink: true }), Y.catch - 0.3, 0.6);   // hhhp: a huge gulp of air
add(fx, slide(1800, 2600, 0.08, { gain: 0.35, square: 0.3 }), Y.catch, 0.5);         // rubber squeak as the lips seal
lullaby(B(14, 3), Y.boing, { g: 0.38 });
ticks(Y.climb5[0], Y.climb5[1], 8, { from: 0 });
add(fx, I.boing(), Y.boing, 0.9); add(perc, I.thud(220, 0.05), Y.boing, 0.6);
add(fx, slide(2000, 220, Y.down5[1] - Y.turn, { gain: 0.35, curve: 0.7 }), Y.turn, 0.45);   // falling slide whistle
ticks(Y.turn, Y.down5[1], 6, { from: 8, dir: -1, g: 0.75 });
add(fx, slide(500, 520, 0.4, { gain: 0.15, vib: 0.05 }), Y.down5[1], 0.4);
add(perc, I.kick(), Y.pomp, 0.9); add(bassB, tuba(m('Bb1'), 0.16, 2), Y.pomp, 1.0); add(fx, I.pop(220), Y.pomp, 0.6);
add(band, I.pizz(m('F4'), { seed: 4 }), Y.lookBack, 0.3); add(band, I.pizz(m('D4'), { seed: 5 }), Y.lookCam, 0.3);
Y.pings.forEach((t, i) => {
  if (i % 2 === 0) { add(fx, I.pop(1900), t, 0.6); add(band, I.marimba(m('F5'), { decay: 0.12 }), t, 0.35); }   // "mp!" at the top
  else { add(bassB, tuba(m('F1'), Math.min(0.14, BEAT * 0.4), 0), t, 0.9); add(perc, I.kick(), t, 0.35); }   // "pomp" at the bottom
});
// ---------- THE GIANT (bars 20-23) ----------
add(fx, I.noiseSweep(0.35, 2500, 500, { q: 0.7, pink: true }), Y.climb6[0], 0.7); add(fx, tuba(m('C3'), 0.25, 4), Y.climb6[0], 0.4);   // PAAH
add(fx, rumble(Y.climb6[1] - Y.climb6[0] + 0.05), Y.climb6[0], 0.8);
for (let i = 0; i < 6; i++) add(perc, I.timpani(m('C2') + i, { decay: 0.45 }), Y.climb6[0] + i * BEAT, 0.9);
// (21:3 - 21:4: total silence, gated in the mix)
add(fx, hic(1500, 0.14, 0.6), Y.pop6, 1.0); add(perc, I.timpani(m('F1'), { decay: 1.2 }), Y.pop6, 1.0);
add(perc, I.subBoom(1.0, 70, 30), Y.pop6, 0.8); add(fx, I.noiseSweep(0.4, 2000, 200, { q: 0.7, pink: true }), Y.pop6, 0.6); add(perc, I.crash(7), Y.pop6, 0.25);
add(fx, I.launchWhistle(0.25, 8), Y.pop6 + 0.02, 0.5);
add(perc, anvil(), Y.clonk, 0.9); add(perc, I.bell(800, 0.25, 2.5, 1.5), Y.clonk, 0.6);   // CLONK
add(fx, slide(900, 150, Y.night - Y.clonk, { gain: 0.3 }), Y.clonk + 0.05, 0.4);
for (const n of ['F3', 'A3', 'C4', 'F4', 'A4']) addS(pad, I.padNote(m(n), 1.6, { cutoff: 1800, attack: 0.05, release: 0.8 }), Y.night, 0.14);   // warm bloom: sunset
Y.listen.forEach((t, i) => { const x = I.musicBox(m(['A5', 'C6', 'F6'][i]), { decay: 1.2 }); add(band, x, t, 0.4); add(verb, x, t, 0.5); });
add(fx, I.noiseSweep(0.7, 1200, 400, { q: 0.6, pink: true }), Y.phew, 0.5);        // a big happy "phew"
for (const n of ['F4', 'A4', 'C5']) add(band, I.marimba(m(n), { decay: 0.5 }), Y.phew + 0.1, 0.35);
// ---------- BUTTON (bars 24-25) ----------
add(fx, slide(300, 600, 1.0, { gain: 0.15 }), Y.moon[0], 0.4);
lullaby(B(24), B(25), { g: 0.42, full: true });                       // the tune finally reaches bar two...
add(fx, snore(Y.eyeOpen - Y.snore), Y.snore, 0.45);
ticks(Y.tick, Y.eyeOpen, 2, { from: 0, g: 0.6 });
add(fx, hic(1400, 0.07, 0.4), Y.eyeOpen, 0.8);                                     // the tiny hic
add(perc, I.bell(1800, 0.5), Y.sunUp, 0.6); add(fx, I.boing(), Y.sunUp + 0.03, 0.6);   // ding-boing: the sun pops back up
addS(pad, I.strings(m('C5'), B(26) - Y.eyeCam + 0.2, { attack: 0.1 }), Y.eyeCam, 0.12);   // one held note to the end

// ---------- THE JIFFY LOGO (bars 26-27): the lullaby finally finishes, the letters pop on ----------
{
  const L0 = Y.logo;
  add(fx, slide(300, 900, 0.4, { gain: 0.3 }), L0, 0.5);                                  // J grows
  add(fx, slide(400, 1100, 0.35, { gain: 0.25 }), L0 + 0.18, 0.45);                      // I grows
  add(fx, slide(500, 1300, 0.35, { gain: 0.25 }), L0 + 0.36, 0.45);                      // F grows
  add(fx, I.boing(), L0 + 0.45, 0.5); add(fx, I.pop(1500), L0 + 0.44, 0.6);              // his face pops on
  add(fx, I.pop(1100), L0 + 0.95, 0.8); add(perc, I.thud(140, 0.06), L0 + 0.97, 0.5);    // F
  add(fx, I.pop(1300), L0 + 1.1, 0.8); add(perc, I.thud(160, 0.06), L0 + 1.12, 0.5);     // Y
  for (const n of ['F3', 'A3', 'C4', 'F4']) addS(band, I.brassNote(m(n), 0.9), L0 + 1.4, 0.13);   // ta-da
  add(perc, I.ting(m('C7'), { seed: 9 }), L0 + 1.45, 0.3);
  // the last bar of the lullaby, at long last: Bb A G A | F
  [['Bb4', 0, 1], ['A4', 1, 1], ['G4', 2, 1], ['A4', 3, 1], ['F4', 4, 4]].forEach(([n, b], i) => { const x = I.musicBox(m(n), { decay: i === 4 ? 2.4 : 1.4 }); add(band, x, L0 + 1.6 + b * BEAT * 0.8, 0.42); add(verb, x, L0 + 1.6 + b * BEAT * 0.8, 0.35); });
  for (const n of ['F3', 'A3', 'C4']) addS(pad, I.padNote(m(n), 2.2, { cutoff: 1400, attack: 0.3, release: 0.8 }), L0 + 1.6, 0.09);
}

// ---------- mix ----------
const stems = { band, bass: bassB, perc, fx, pad, verb: reverb(verb, { room: 0.8, damp: 0.35 }) };
// v6 (owner, Dec 2: "it should not be bursting" on phones and earphones): gag SFX sit lower against the music,
// the master lands at -16 LUFS with true peak <= -2 dBTP, and the first beat fades in instead of bursting
const GAIN = { band: 1.0, bass: 0.8, perc: 0.62, fx: 0.6, pad: 1.5, verb: 0.8 };
const out = path.join(__dirname, 'out');
require('fs').mkdirSync(out, { recursive: true });
const mixb = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mixb, 30);
MIX.gate(mixb, Y.hush[0], Y.pop6 - 0.003);         // two beats of nothing before the giant HIIIC
MIX.fadeOut(mixb, DURATION - 0.5, DURATION);
{ const n = Math.round(0.3 * 44100 * (mixb.L.length / (DURATION * 44100))); for (let i = 0; i < n && i < mixb.L.length; i++) { const g = i / n; mixb.L[i] *= g; mixb.R[i] *= g; } }   // gentle 0.3 s fade-in
const M = MIX.master(mixb, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
