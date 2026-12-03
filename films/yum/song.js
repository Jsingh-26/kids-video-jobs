// YUM!: the soundtrack, synthesized from score.js (same clock as the picture).
// Bouncy marimba and pizzicato in F major. Running joke: a rising four-note "reach" tune that stops one note
// short at every miss; the top note arrives only on the gulp (19:2) and is taken away again at 24:3.
// Bonks are woodblock and tom, never harsh; every effect sits under the music, nothing bursts.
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
const CH = [['F3', 'A3', 'C4', 'F2'], ['E3', 'G3', 'C4', 'C3'], ['F3', 'Bb3', 'D4', 'Bb2'], ['E3', 'G3', 'Bb3', 'C3']];
function groove(a, b, { g = 0.32, slow = false } = {}) {
  for (let t = a; t < b - 0.01; t += BEAT) {
    const bar = Math.floor(t / (4 * BEAT) + 1e-6), beat = Math.round((t / BEAT) % 4), ch = CH[bar % 4];
    if (!slow || beat === 0) add(bassB, I.pizz(m(ch[3]) + (beat % 2 ? 7 : 0), { seed: bar + beat }), t, 0.42 * (g / 0.32));
    if (!slow) for (const n of ch.slice(0, 3)) add(band, I.marimba(m(n) + 12, { decay: 0.2 }), t + E, g * 0.55);
    else add(band, I.musicBox(m(ch[1]) + 12, { decay: 1.2 }), t, g);
  }
}
// the reach tune: C D E F. n notes (3 = one short), each `step` apart
const REACH = ['C5', 'D5', 'E5', 'F5'];
function reachTune(t0, step, n = 3, g = 0.5) { for (let i = 0; i < n; i++) { const x = I.marimba(m(REACH[i]), { decay: i === 3 ? 0.9 : 0.4 }); add(band, x, t0 + i * step, g); add(verb, x, t0 + i * step, g * 0.4); } }
const gurgle = (t, g = 0.6) => { for (let i = 0; i < 4; i++) add(fx, slide(150 + i * 25, 85, 0.11, { gain: 0.45, vib: 0.3, square: 0.5 }), t + i * 0.11, g); };
const kiss = (t, g = 0.5) => { add(fx, slide(900, 2100, 0.06, { gain: 0.35 }), t, g); add(fx, I.pop(2600), t + 0.05, g * 0.6); };
const bonkSnd = (t, g = 1) => { add(perc, I.woodTick(0.42), t, 0.9 * g); add(perc, I.tom(110, 0.3), t, 0.8 * g); add(perc, I.thud(140, 0.08), t, 0.5 * g); };
const flex = (t, len, f0, f1, g = 0.4) => add(fx, slide(f0, f1, len, { gain: 0.3, vib: 0.06, curve: 1 }), t, g);
const twang = (t) => { add(fx, slide(320, 110, 0.35, { gain: 0.45, vib: 0.12, square: 0.6 }), t, 0.6); };

// ---------- HOOK (bars 1-2) ----------
gurgle(0.05, 0.7); gurgle(0.6, 0.45);
add(perc, I.ting(m('C7'), { seed: 3 }), Y.ting, 0.35);
groove(Y.ting, Y.miss1, { g: 0.28 });
add(fx, I.pop(1800), Y.lick, 0.3);
add(fx, slide(380, 900, Y.stretch1[1] - Y.stretch1[0], { gain: 0.25 }), Y.stretch1[0], 0.45);
reachTune(Y.stretch1[0], BEAT * 0.66, 3);
kiss(Y.miss1); kiss(Y.miss1 + 0.12, 0.35);
add(perc, I.ting(m('C7'), { seed: 4 }), Y.worry1, 0.3);
// ---------- TIPTOE AND CONCERTINA (bars 3-6) ----------
add(band, I.pizz(m('D4'), { seed: 2 }), Y.hooves, 0.35);
add(perc, I.bell(2600, 0.5), Y.idea1, 0.35);
groove(B(3, 2), B(5, 1), { g: 0.26 });
add(fx, creak(0.5, 7), Y.tip1[0], 0.6); ticks(Y.tip1[0], Y.tip1[1], 2, { from: 0, g: 0.6 });
add(fx, slide(500, 1000, Y.tip2[1] - Y.tip2[0], { gain: 0.25, square: 0.3, vib: 0.02 }), Y.tip2[0], 0.4); ticks(Y.tip2[0], Y.tip2[1], 4, { from: 2, g: 0.6 });
add(fx, creak(0.9, 9), Y.tip3[0], 0.6);
reachTune(Y.tip2[0], BEAT * 0.8, 3, 0.4);
// (5:1-5:2 silence: gated in the mix)
twang(Y.snap); add(band, accordion(m('C3'), 0.2, { wheeze: 0.5 }), Y.snap + 0.04, 0.9); add(band, accordion(m('F#3'), 0.2, { wheeze: 0.5 }), Y.snap + 0.07, 0.6); add(perc, I.thud(90, 0.12), Y.snap + 5 * F, 0.8);
for (const t of Y.blinks1) add(perc, I.woodTick(0.75), t, 0.6);
[0, 1, 2].forEach((i) => add(band, accordion(m(['C4', 'E4', 'G4'][i]), 0.16, { wheeze: 0.35 }), Y.unfold[0] + i * (Y.unfold[1] - Y.unfold[0]) / 4, 0.7));
add(fx, I.boing(), Y.unfold[1] - 0.15, 0.6);
// ---------- BOW-BACK BONK AND JIGGLE (bars 7-11) ----------
add(perc, I.bell(2600, 0.5), Y.looks[2], 0.35);
groove(B(7), B(8, 4), { g: 0.26 });
for (let i = 0; i < 2; i++) add(perc, I.thud(200, 0.05), Y.step[0] + i * BEAT * 0.5, 0.4);
Y.bow.forEach((t, i) => { add(fx, creak(0.3, 11 + i), t, 0.55); tickAt(i * 2, 0.7, 0, t); });
// (8:4 silence)
bonkSnd(Y.bonk, 1);
for (let i = 0; i < 3; i++) add(perc, I.ting(m(['E7', 'G7', 'C8'][i]), { seed: 6 + i }), Y.peel + i * 0.09, 0.18);
add(fx, I.boing(), Y.tiltUp[0], 0.7);
flex(Y.sway, 0.9, 900, 300, 0.4);
flex(Y.jig[0], Y.jig[1] - Y.jig[0], 300, 1100, 0.45);
ticks(Y.jig[0], Y.jig[1], 12, { from: 0, g: 0.35, pan: (i) => (i % 2 ? 0.4 : -0.4) });
add(fx, I.boing(), Y.tailJig, 0.6);
groove(Y.jigCam, B(12), { g: 0.22 });
// ---------- COIL AND CLOUD BEARD (bars 12-16) ----------
add(perc, I.bell(2600, 0.5), Y.lookNeck, 0.35);
groove(Y.lookNeck, Y.press[1], { g: 0.24 });
Y.turns.forEach(([a, b], i) => ticks(a, b, 4, { from: i * 4, g: 0.55 }));
add(fx, creak(0.5, 13), Y.press[0], 0.6);
// (13:4 silence)
add(fx, I.boing(), Y.boing, 1.0); add(perc, I.thud(220, 0.05), Y.boing, 0.5);
add(fx, slide(500, 2200, Y.cloudHit - Y.boing, { gain: 0.25, curve: 0.7 }), Y.boing + 0.05, 0.45);
add(fx, I.noiseSweep(0.3, 1400, 300, { q: 0.6, pink: true }), Y.cloudHit, 0.9); add(perc, I.thud(110, 0.1), Y.cloudHit, 0.5);   // pomf
add(fx, slide(1800, 300, Y.land - Y.drop, { gain: 0.25, curve: 0.8 }), Y.drop, 0.45);
add(perc, I.thud(80, 0.14), Y.land, 0.9);
add(perc, I.bell(330, 1.4, 1.6, 1.41), Y.beard, 0.45);   // tiny gong
add(fx, slide(700, 1000, 0.25, { gain: 0.2 }), Y.ah[0], 0.4); add(fx, slide(800, 1200, 0.25, { gain: 0.2 }), Y.ah[1], 0.45);
add(fx, I.noiseSweep(0.25, 2500, 900, { q: 0.8, pink: true }), Y.pff, 0.7); add(fx, slide(1600, 2400, 0.08, { gain: 0.25 }), Y.pff, 0.4);
add(fx, I.noiseSweep(0.6, 900, 300, { q: 0.6, pink: true }), Y.pff + 0.35, 0.35);   // sigh
// ---------- GIVE UP: FRUIT, GULP, PTING (bars 17-21) ----------
add(perc, I.thud(100, 0.1), Y.flop[0] + 0.35, 0.6);
groove(B(17), B(18), { g: 0.3, slow: true });
gurgle(Y.growl2, 0.4);
add(perc, I.woodTick(1.4), Y.tiks[0] + 0.25, 0.4); add(perc, I.woodTick(1.5), Y.tiks[1] + 0.25, 0.45);
add(perc, I.ting(m('E7'), { seed: 11 }), Y.stemSnap, 0.3);
add(fx, slide(1500, 700, Y.fruitHit - Y.stemSnap, { gain: 0.25 }), Y.stemSnap, 0.4);
bonkSnd(Y.fruitHit, 0.9);
add(fx, I.boing(), Y.fruitHit + 4 * F, 0.6);
add(fx, I.pop(500), Y.plop, 0.8); add(perc, I.thud(160, 0.06), Y.plop, 0.4);
add(fx, tuba(m('C3'), 0.14, 5), Y.gulp, 0.9);
ticks(Y.gulpDown[0], Y.gulpDown[1], 4, { from: 6, dir: -1, g: 0.5 });
reachTune(Y.topNote - 3 * BEAT * 0.5, BEAT * 0.5, 4, 0.55);           // the tune FINALLY hits its top note
for (const n of ['F3', 'A3', 'C4', 'F4']) addS(pad, I.padNote(m(n), 1.4, { cutoff: 1800, attack: 0.05, release: 0.6 }), Y.relief, 0.12);
groove(Y.relief, B(20), { g: 0.22 });
gurgle(Y.gurgle, 0.6);
ticks(Y.slideBack[0], Y.slideBack[1] + BEAT, 6, { from: 0, g: 0.6 });   // the ep 1 tick motif
// (21:1 silence)
add(fx, slide(300, 1800, 4 * F, { gain: 0.3 }), Y.zip[0], 0.6);
add(perc, I.ting(m('A7'), { seed: 12 }), Y.pting, 0.42); add(perc, I.bell(3520, 0.6, 1.2, 2.0), Y.pting, 0.25); add(fx, slide(2000, 2600, 0.06, { gain: 0.2 }), Y.pting + 0.03, 0.3);
add(fx, slide(2200, 500, Y.seedLand - Y.pting - 0.5, { gain: 0.2 }), Y.pting + 0.5, 0.35);   // peeew
add(fx, I.pop(2200), Y.seedLand, 0.5);
// ---------- BUTTON: THE SAPLING (bars 22-25) ----------
Y.sap.slice(0, 3).forEach((t, i) => add(band, I.pizz(m(['C5', 'E5', 'G5'][i]), { seed: 20 + i }), t, 0.5));
add(perc, I.ting(m('C7'), { seed: 13 }), Y.sap[3], 0.35);
groove(Y.sap[3], Y.whoosh, { g: 0.24 });
reachTune(Y.leanIn[0], BEAT * 0.6, 3, 0.45);
add(fx, slide(400, 2400, 6 * F + 0.1, { gain: 0.3, curve: 0.6 }), Y.whoosh, 0.6); add(perc, I.ting(m('C8'), { seed: 14 }), Y.whoosh + 6 * F, 0.3);
reachTune(Y.follow[0], BEAT * 0.5, 3, 0.45);                            // ... one note short again
// (24:4-25:1 silence)
gurgle(Y.growl3, 0.55);
add(fx, creak(0.4, 15), Y.tiptoe2, 0.5);

// ---------- THE GIFFY LOGO (bars 26-27) ----------
{
  const L0 = Y.logo;
  add(fx, slide(300, 900, 0.4, { gain: 0.3 }), L0, 0.5);
  add(fx, slide(400, 1100, 0.35, { gain: 0.25 }), L0 + 0.18, 0.45);
  add(fx, slide(500, 1300, 0.35, { gain: 0.25 }), L0 + 0.36, 0.45);
  add(fx, I.boing(), L0 + 0.45, 0.5); add(fx, I.pop(1500), L0 + 0.44, 0.6);
  add(fx, I.pop(1100), L0 + 0.95, 0.8); add(perc, I.thud(140, 0.06), L0 + 0.97, 0.5);
  add(fx, I.pop(1300), L0 + 1.1, 0.8); add(perc, I.thud(160, 0.06), L0 + 1.12, 0.5);
  reachTune(L0 + 1.4, BEAT * 0.4, 4, 0.5);                               // logo sting on the reach tune, all four notes
  for (const n of ['F3', 'A3', 'C4', 'F4']) addS(band, I.brassNote(m(n), 0.9), L0 + 2.0, 0.12);
  for (const n of ['F3', 'A3', 'C4']) addS(pad, I.padNote(m(n), 2.0, { cutoff: 1400, attack: 0.3, release: 0.8 }), L0 + 2.0, 0.09);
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
for (const [a, b] of [[B(5, 1), Y.snap - 0.003], [Y.quiver, Y.bonk - 2 * F - 0.003], [B(13, 4), Y.boing - 0.003], [Y.hold21, Y.zip[0] - 0.003], [Y.lookCam6, Y.growl3 - 0.003]]) MIX.gate(mixb, a, b);
MIX.fadeOut(mixb, DURATION - 0.5, DURATION);
{ const n = Math.round(0.15 * 44100 * (mixb.L.length / (DURATION * 44100))); for (let i = 0; i < n && i < mixb.L.length; i++) { const g = i / n; mixb.L[i] *= g; mixb.R[i] *= g; } }   // short fade-in
const M = MIX.master(mixb, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
