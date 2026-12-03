// BOO!: the soundtrack, synthesized from score.js (same clock as the picture).
// Marimba and pizzicato in F major. Running joke: the PEEKABOO tune, two low notes, a rest, and a top note
// that is always Zip's "boo" squeak. He plays it himself at 9:1 and 21:3 (his boo an octave down); everyone at 24:1.
// Every pop is the same cork pop; every "boo" is the same soft squeak; nothing harsh, nothing bursting.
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
const band = bus(), bassB = bus(), perc = bus(), fx = bus(), pad = bus(), verb = bus(), voc = bus();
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
// Zip's "boo": a soft, round, rising-then-falling squeak (F5 area), lowpassed so it is cute, never shrill
function boo(f = 700, len = 0.26, gain = 0.55, seed = 1) {
  const o = buf(len + 0.08), lp = new SVF(), w = rng(seed); let ph = 0;
  for (let i = 0; i < o.length; i++) {
    const t = i / SR, x = Math.min(1, t / len);
    const fr = f * (0.8 + 0.28 * Math.sin(Math.PI * Math.min(1, x * 1.25)) - 0.06 * x) * (1 + 0.018 * Math.sin(TAU * 9 * t));
    ph += fr / SR;
    const s = Math.sin(TAU * ph) + 0.18 * Math.sin(TAU * ph * 2) + 0.05 * Math.sin(TAU * ph * 3) + 0.03 * w();
    const env = Math.min(1, t / 0.025) * (t > len ? Math.max(0, 1 - (t - len) / 0.08) : 1) * (0.85 + 0.15 * Math.sin(Math.PI * x));
    o[i] = lp.lp(s, 2400, 0.7) * env * gain;
  }
  return o;
}
// a giggle: four little bouncing squeaks
function giggle(f = 950, n = 4, gap = 0.11, gain = 0.4, seed = 3) {
  const o = buf(n * gap + 0.15);
  for (let k = 0; k < n; k++) { const b = boo(f * (1 + 0.06 * ((k * 7) % 3)), 0.07, gain * (1 - k * 0.12), seed + k); const s = Math.round(k * gap * SR); for (let i = 0; i < b.length && s + i < o.length; i++) o[s + i] += b[i]; }
  return o;
}
// the field's chorus "BOO!": nine detuned squeaks across 60 ms
function chorus(f = 700) {
  const o = buf(0.5);
  for (let k = 0; k < 9; k++) { const b = boo(f * Math.pow(2, ((k * 37) % 9 - 4) * 0.035) * (k % 3 === 0 ? 0.5 : 1), 0.28, 0.16, 10 + k); const s = Math.round((k * 0.0075) * SR); for (let i = 0; i < b.length && s + i < o.length; i++) o[s + i] += b[i]; }
  return o;
}
function rumble(len, seed = 3) { const o = buf(len), w = rng(seed), lp = new SVF(); for (let i = 0; i < o.length; i++) { const t = i / SR; o[i] = lp.lp(w(), 110, 0.9) * 2.2 * Math.min(1, t / 0.15) * Math.min(1, (len - t) / 0.08) * (0.75 + 0.25 * Math.sin(TAU * 7 * t)); } return o; }
function creak(len = 0.4, seed = 5, f0 = 480) {
  const o = buf(len), w = rng(seed), bp = new SVF();
  for (let i = 0; i < o.length; i++) { const t = i / SR; const rate = 34 + 16 * Math.sin(TAU * 2 * t); const tick = ((t * rate) % 1) < 0.18 ? 1 : 0.1;
    o[i] = bp.bp(w(), f0 + 160 * Math.sin(TAU * 1.5 * t), 6) * tick * Math.sin(Math.PI * t / len) * 1.3; }
  return o;
}
function accordion(midi, dur, { wheeze = 0.25 } = {}) {
  const o = buf(dur + 0.15), w = rng(midi), bp = new SVF(); const f = 440 * Math.pow(2, (midi - 69) / 12);
  let a = 0, b = 0;
  for (let i = 0; i < o.length; i++) { const t = i / SR; a += f / SR; b += f * 1.007 / SR;
    const reed = ((a % 1) < 0.3 ? 1 : -0.4) + ((b % 1) < 0.3 ? 1 : -0.4);
    const env = Math.min(1, t / 0.03) * (t > dur ? Math.max(0, 1 - (t - dur) / 0.15) : 1);
    o[i] = (bp.bp(reed, f * 3, 0.8) * 0.5 + bp.lp(w(), 2000, 0.5) * wheeze) * env * 0.6; }
  return o;
}

// ---------- helpers ----------
const add = (b, x, t, g = 1, pan = 0) => { if (t >= 0 && t < DURATION) b.addMono(x, t, g, pan); };
const addS = (b, x, t, g = 1) => { if (t >= 0 && t < DURATION) b.addStereo(x.L, x.R, t, g); };
const tickAt = (k, g = 0.8, pan = 0, t = 0) => add(perc, I.woodTick(0.55 * Math.pow(2, k / 12)), t, g, pan);
const POPF = 1500;
const pop = (t, g = 0.7, pan = 0) => { add(fx, I.pop(POPF), t, g, pan); add(perc, I.thud(260, 0.04), t, 0.25 * g, pan); };   // THE cork pop (same every time)
const zboo = (t, g = 0.62) => { const x = boo(); add(voc, x, t, g); add(verb, x, t, g * 0.25); };                              // THE boo
const gig = (t, g = 0.55, f = 950) => add(voc, giggle(f), t, g);
const wood = (t, g = 0.6, p = 1) => add(perc, I.woodTick(p), t, g);
const ding = (t) => add(perc, I.bell(2600, 0.5), t, 0.32);
const twang = (t, g = 0.5) => add(fx, slide(300, 120, 0.4, { gain: 0.4, vib: 0.14, square: 0.3 }), t, g);
const boing = (t, g = 0.7) => add(fx, I.boing(), t, g);
const dustS = (t, g = 0.35) => add(fx, I.noiseSweep(0.25, 1200, 400, { q: 0.7, pink: true }), t, g);

// ---------- the groove: F major, marimba offbeat chords + pizzicato bass ----------
const CH = [['F3', 'A3', 'C4', 'F2'], ['E3', 'G3', 'C4', 'C3'], ['F3', 'Bb3', 'D4', 'Bb2'], ['E3', 'G3', 'Bb3', 'C3']];
function groove(a, b, { g = 0.3, double = false } = {}) {
  const step = double ? BEAT / 2 : BEAT;
  for (let t = a; t < b - 0.01; t += step) {
    const bar = Math.floor(t / (4 * BEAT) + 1e-6), beat = Math.round((t / BEAT) % 4) % 4, ch = CH[bar % 4];
    add(bassB, I.pizz(m(ch[3]) + (beat % 2 ? 7 : 0), { seed: bar + beat }), t, 0.42 * (g / 0.3));
    for (const n of ch.slice(0, 3)) add(band, I.marimba(m(n) + 12, { decay: 0.2 }), t + step / 2, g * 0.5);
  }
}
// the PEEKABOO tune: two low notes, a rest, then the top note = a boo (Zip's, Giffy's an octave down, or everyone's)
function peekaboo(t0, who = 'zip', g = 0.5) {
  for (const [n, dt] of [['C4', 0], ['F4', E]]) { const x = I.marimba(m(n), { decay: 0.35 }); add(band, x, t0 + dt, g); add(verb, x, t0 + dt, g * 0.3); }
  const top = t0 + 2 * BEAT;
  if (who === 'zip') zboo(top);
  else if (who === 'giffy') { add(voc, boo(350, 0.32, 0.5, 7), top, 0.6); }
  else if (who === 'note') { const x = I.marimba(m('F5'), { decay: 0.8 }); add(band, x, top, g); add(verb, x, top, g * 0.4); }
  else if (who === 'short') { /* one note short */ }
  return top;
}

// ---------- HOOK (bars 1-2) ----------
add(fx, rumble(Y.pop1 - 0.05), 0.05, 0.6);
peekaboo(0, 'zip');                                    // the two low notes ... and her boo lands at 1:3
pop(Y.pop1, 0.8);
wood(Y.ear1, 0.45, 1.3); wood(Y.eyes1, 0.5, 1.6);     // two rising ticks: ears, eyes
boing(Y.jump1, 0.9); add(fx, slide(450, 1500, 0.35, { gain: 0.3, curve: 0.7 }), Y.jump1, 0.5);
add(perc, I.thud(90, 0.12), Y.land1, 0.8); dustS(Y.land1);
gig(Y.giggle1 + 0.05);
pop(Y.drop1, 0.6);
groove(Y.peer1, B(3), { g: 0.24 });
// ---------- WHACK-A-MOLE (bars 3-6:2) ----------
groove(B(3), B(4, 3), { g: 0.26 });
for (const tp of [Y.popA1, Y.popC1, Y.popB1]) { pop(tp, 0.7, 0); }
for (const th of [Y.headA1, Y.headC1, Y.headB1]) wood(th, 0.6, 0.9);
groove(B(4, 3), B(5), { g: 0.26, double: true });
Y.fast.forEach((tp, i) => { pop(tp, 0.6, i % 2 ? 0.3 : -0.3); add(fx, slide(600, 300, 0.2, { gain: 0.25 }), tp + 0.05, 0.35, i % 2 ? -0.3 : 0.3); });
ding(Y.plug); add(perc, I.thud(200, 0.05), Y.plug, 0.5);
// (5:1-5:2 silence)
pop(Y.zipD, 0.4);
for (let i = 0; i < 4; i++) add(band, I.pizz(m(['C5', 'D5', 'E5', 'F5'][i]), { seed: 30 + i }), Y.tiptoe1[0] + i * BEAT / 4, 0.32);
for (let i = 0; i < 6; i++) add(perc, I.shaker(1, 40 + i), Y.tickle + i * 0.06, 0.4);
wood(Y.ear2, 0.45, 1.3); wood(Y.eyes2, 0.5, 1.6);
add(voc, slide(900, 1400, 0.12, { gain: 0.3 }), Y.jump2 - 0.08, 0.5);   // his squeak
pop(Y.jump2, 0.9); boing(Y.jump2 + 0.03, 0.8);
add(perc, I.thud(100, 0.1), Y.land2, 0.7); dustS(Y.land2);
add(voc, giggle(950, 3, 0.1, 0.3), Y.whip2, 0.35);                        // muffled giggle from under D
// ---------- THE NECK GOES DOWN THE HOLE (6:3-10:2) ----------
ding(Y.idea2);
groove(Y.stare, B(7, 3), { g: 0.22 });
add(voc, slide(700, 1000, 0.15, { gain: 0.25 }), Y.squeeze, 0.45); add(fx, creak(0.3, 7, 600), Y.squeeze, 0.45);
for (const tf of Y.flick) add(fx, slide(1200, 1800, 0.05, { gain: 0.3 }), tf, 0.5);
pop(Y.popIn, 0.85);
Y.feed.forEach((tf, i) => tickAt(i * 2, 0.6, 0, tf));
add(fx, rumble(Y.popOut - Y.feed[0]), Y.feed[0], 0.55);
add(perc, I.tom(170, 0.15), Y.hopF, 0.5); add(perc, I.tom(150, 0.15), Y.hopH, 0.5);
pop(Y.popOut, 0.85);
peekaboo(Y.popOut - 2 * BEAT, 'note', 0.45);            // he plays the top note himself: the tune lands on his pop-out
add(perc, I.timpani(m('F2'), { decay: 1.0 }), Y.L3, 0.75); add(perc, I.thud(70, 0.15), Y.L3, 0.5);
for (const tw of [Y.wig1, Y.wig2, Y.wig2 + 0.25]) for (let i = 0; i < 2; i++) add(perc, I.shaker(1, 50 + i), tw + i * 0.07, 0.5);
// (10:2 silence: slow look to camera)
// ---------- ZIP TAKES THE TUNNEL (10:3-14:2) ----------
pop(Y.pop3, 0.7);
add(band, I.pizz(m('C5'), { seed: 41 }), Y.hop3, 0.35);
twang(Y.tap3, 0.6); gig(Y.tap3 + 0.38);
add(fx, slide(800, 400, 0.15, { gain: 0.25 }), Y.dive, 0.4); pop(Y.dive + 0.15, 0.5);
groove(Y.race[0], Y.race[1], { g: 0.24, double: true });
for (let i = 0; i < 12; i++) add(band, I.pizz(m(['F4', 'G4', 'A4', 'Bb4', 'C5', 'D5'][i % 6]) + (i >= 6 ? 12 : 0), { seed: 60 + i }), Y.race[0] + i * (Y.race[1] - Y.race[0]) / 12, 0.32);
add(perc, I.tom(190, 0.12), Y.hopF2, 0.45); add(perc, I.tom(170, 0.12), Y.hopH2, 0.45);
add(fx, creak(0.9, 9, 380), Y.stretch, 0.55);
// (12:1-12:2 hold)
pop(Y.squirt, 0.9); add(fx, slide(600, 1500, 0.22, { gain: 0.3 }), Y.squirt + 0.02, 0.5); add(fx, I.pop(2600), Y.squirt + 4 * F, 0.5);
wood(Y.blinkG, 0.5, 1.1); wood(Y.blinkZ, 0.5, 1.4);
add(voc, boo(700, 0.2, 0.35, 5), Y.whisper, 0.45);        // tiny whispered boo
wood(Y.ear4, 0.4, 1.3); wood(Y.eyes4, 0.45, 1.6);
twang(Y.jerk, 0.65);
add(fx, I.pop(2600), Y.boop, 0.6); add(fx, slide(900, 1300, 0.08, { gain: 0.25 }), Y.boop, 0.4);
pop(Y.goneA, 0.6);
// ---------- STUCK, POP, COUSIN BEADS (14:3-18:2) ----------
add(fx, creak(0.45, 11, 420), Y.tug, 0.5); pop(Y.popE, 0.55);
add(fx, creak(0.45, 12, 520), Y.pull1, 0.55); add(fx, slide(900, 300, 0.15, { gain: 0.25 }), Y.pull1 + 0.05, 0.45);
add(fx, creak(0.45, 13, 600), Y.pull2, 0.55);
Y.eeps.forEach((te, i) => add(voc, boo(1100 + i * 150, 0.06, 0.4, 20 + i), te, 0.45));
add(fx, creak(0.45, 14, 700), Y.pull3, 0.6);
// (15:3-15:4 silence)
add(fx, I.pop(900), Y.POP, 1.0); add(fx, I.pop(1300), Y.POP + 0.01, 0.6); add(perc, I.tom(95, 0.3), Y.POP + 6 * F, 0.9); add(perc, I.thud(80, 0.15), Y.POP + 6 * F, 0.7); dustS(Y.POP + 6 * F, 0.45);
Y.cblink.forEach((tc, i) => add(perc, I.ting(m(['E6', 'G6', 'C7'][i]), { seed: 70 + i }), tc, 0.3));
add(band, I.pizz(m('G5'), { seed: 75 }), Y.wave, 0.3);
for (const ts of [Y.slide1, Y.slide2]) { add(fx, slide(1400, 500, 0.28, { gain: 0.25 }), ts, 0.45); add(fx, I.pop(800), ts + 0.3, 0.6); add(band, I.marimba(m('C5'), { decay: 0.3 }), ts + 0.3, 0.3); add(band, I.marimba(m('A4'), { decay: 0.3 }), ts + 0.45, 0.3); }
peekaboo(Y.L5b - 2 * BEAT + E, 'short', 0.4);                // the tune comes one note short ...
add(fx, slide(700, 900, 0.15, { gain: 0.2, vib: 0.1 }), Y.shake5, 0.4); add(fx, I.pop(2200), Y.drop5 + 0.12, 0.6);   // ... plip
gig(Y.giggle4, 0.5, 900); gig(Y.giggle4 + 0.06, 0.4, 1050); gig(Y.giggle4 + 0.12, 0.35, 1150);
groove(Y.giggle4, B(18, 3), { g: 0.22 });
[0, 1, 2].forEach((i) => pop(Y.dive3 + 0.12 + i * 0.07, 0.5));
for (let i = 0; i < 3; i++) add(perc, I.shaker(1, 80 + i), Y.shakeDirt + i * 0.1, 0.4);
// ---------- PAYOFF: GIFFY'S TURN (18:3-22:2) ----------
ding(Y.idea6);
Y.count.forEach((tc) => wood(tc, 0.45, 1.2));
for (let i = 0; i < 6; i++) add(band, I.pizz(m(['C5', 'A4', 'C5', 'A4', 'D5', 'C5'][i]), { seed: 90 + i }), Y.tiptoe[0] + i * (Y.tiptoe[1] - Y.tiptoe[0]) / 6, 0.3);
// (19:4 silence)
groove(Y.seekL, Y.climb[0], { g: 0.22 });
add(perc, I.woodTick(0.8), Y.tapHoof, 0.6);
Y.climb.forEach((tc, i) => add(band, I.marimba(m(['C5', 'E5', 'G5'][i]), { decay: 0.3 }), tc, 0.45));
for (const [n, dt] of [['C5', 0], ['F5', 0.1], ['A5', 0.2]]) add(band, I.brassNote(m(n), 0.18, { stab: true }), Y.lookout + dt, 0.12);   // tiny fanfare
add(band, I.marimba(m('C4'), { decay: 0.6 }), Y.sitHead, 0.4);
peekaboo(Y.boo6 - 2 * BEAT, 'giffy', 0.4);                    // his boo, an octave down, soft
wood(Y.ear6, 0.4, 1.3); boing(Y.eyes6, 0.7); add(fx, I.pop(2600), Y.snout6, 0.55);
for (const n of ['F3', 'A3', 'C4', 'F4']) addS(pad, I.padNote(m(n), 1.6, { cutoff: 1800, attack: 0.05, release: 0.6 }), Y.happy, 0.12);
gig(Y.happy + 0.05, 0.5, 950); add(voc, giggle(480, 4, 0.12, 0.35, 9), Y.happy + 0.1, 0.4);
groove(Y.happy, B(22, 4), { g: 0.2 });
// ---------- THE TWIST: THE WHOLE FIELD (22:3-25:4) ----------
Y.thumps.forEach((tt) => add(perc, I.thud(120, 0.08), tt, 0.7));
add(fx, rumble(Y.BOO - Y.bumps9[0] - 0.1, 9), Y.bumps9[0], 0.6);
for (const [n, dt] of [['C4', 0], ['F4', BEAT]]) add(band, I.marimba(m(n), { decay: 0.4 }), Y.lookL + dt, 0.45);
// (23:3-23:4 silence)
for (let i = 0; i < 9; i++) add(fx, I.pop(POPF * (0.9 + 0.025 * i)), Y.BOO + i * 0.004, 0.25, (i - 4) * 0.12);
add(voc, chorus(700), Y.BOO + 0.03, 0.8); add(verb, chorus(700), Y.BOO + 0.03, 0.2);
wood(Y.ear7, 0.4, 1.3);
add(band, accordion(m('C4'), 0.12, { wheeze: 0.45 }), Y.folds, 0.8); add(band, accordion(m('G3'), 0.12, { wheeze: 0.45 }), Y.folds + 0.08, 0.7); add(band, accordion(m('C3'), 0.12, { wheeze: 0.5 }), Y.folds + 0.16, 0.6);
add(perc, I.thud(140, 0.06), Y.sink, 0.6);
Y.blinks7.forEach((tb) => wood(tb, 0.5, 1.1));
gig(Y.blinks7[0] + 0.2, 0.3, 1050); gig(Y.blinks7[1] + 0.2, 0.3, 1150);
wood(Y.knock, 0.6, 0.9); wood(Y.knock + 0.12, 0.6, 0.9);
add(voc, boo(760, 0.24, 0.45, 31), Y.booQ, 0.55);           // "boo?"
boing(Y.boingOut, 0.8); add(band, I.marimba(m('F5'), { decay: 0.8 }), Y.cam7, 0.45);
groove(Y.boingOut, Y.allDown, { g: 0.24 });
add(fx, I.pop(1100), Y.allDown, 0.9); add(perc, I.thud(150, 0.06), Y.allDown, 0.5);

// ---------- THE GIFFY LOGO (bars 26-27) ----------
{
  const L0 = Y.logo;
  add(fx, slide(300, 900, 0.4, { gain: 0.3 }), L0, 0.5);
  add(fx, slide(400, 1100, 0.35, { gain: 0.25 }), L0 + 0.18, 0.45);
  add(fx, slide(500, 1300, 0.35, { gain: 0.25 }), L0 + 0.36, 0.45);
  boing(L0 + 0.45, 0.5); add(fx, I.pop(1500), L0 + 0.44, 0.6);
  add(fx, I.pop(1100), L0 + 0.95, 0.8); add(perc, I.thud(140, 0.06), L0 + 0.97, 0.5);
  add(fx, I.pop(1300), L0 + 1.1, 0.8); add(perc, I.thud(160, 0.06), L0 + 1.12, 0.5);
  peekaboo(L0 + 0.2, 'zip', 0.45);                         // logo sting on the peekaboo tune (Zip peeks out beside it)
  for (const n of ['F3', 'A3', 'C4', 'F4']) addS(band, I.brassNote(m(n), 0.9), L0 + 2.0, 0.12);
  for (const n of ['F3', 'A3', 'C4']) addS(pad, I.padNote(m(n), 2.0, { cutoff: 1400, attack: 0.3, release: 0.8 }), L0 + 2.0, 0.09);
}

// ---------- mix ----------
const stems = { band, bass: bassB, perc, fx, pad, voc, verb: reverb(verb, { room: 0.7, damp: 0.4 }) };
const GAIN = { band: 1.0, bass: 0.8, perc: 0.55, fx: 0.5, pad: 1.5, voc: 0.9, verb: 0.7 };
const out = path.join(__dirname, 'out');
require('fs').mkdirSync(out, { recursive: true });
const mixb = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mixb, 30);
// held silences right before the two biggest punchlines
for (const [a, b] of [[B(15, 3) + 0.25, Y.POP - 0.003], [Y.hold23 + 0.2, Y.BOO - 0.003]]) MIX.gate(mixb, a, b);
MIX.fadeOut(mixb, DURATION - 0.5, DURATION);
{ const n = Math.round(0.05 * 44100 * (mixb.L.length / (DURATION * 44100))); for (let i = 0; i < n && i < mixb.L.length; i++) { const g = i / n; mixb.L[i] *= g; mixb.R[i] *= g; } }
const M = MIX.master(mixb, 0.8, Math.pow(10, -2.3 / 20), { lufs: -16 });
MIX.writeWav(path.join(out, 'music.wav'), mixb);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs !== undefined ? M.lufs.toFixed(1) + ' LUFS' : ''})`);
