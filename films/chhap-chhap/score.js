// CHHAP-CHHAP HATTH DHO (9:16): an original Punjabi sing-along for toddlers, chanted to the beat.
// Every lyric line is its own ElevenLabs clip (voice of the chosen clip 3), placed on the downbeat of
// its bar. The dholak band, the splashes and the picture all read the same bar grid.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const V = node ? require('./voice-times.js') : globalThis.VOICE_TIMES;

  const FPS = 30;
  const FORMAT = '9:16';
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const BPM = 96;
  const clock = MU.makeClock({ bpm: BPM, offset: 0.3 });
  const { T } = clock;
  const BAR = T(1) - T(0);

  const TEXT = {
    v1: 'ਮੱਖਣ ਆਇਆ ਖੇਡ ਕੇ', v2: 'ਹੱਥਾਂ ਤੇ ਮਿੱਟੀ ਲੈ ਕੇ', v3: 'ਰੋਟੀ ਬੋਲੀ, ਰੁਕ ਜਾ ਤੂੰ!', v4: 'ਪਹਿਲਾਂ ਹੱਥ ਧੋ ਆ ਤੂੰ!',
    c1: 'ਛਪ-ਛਪ, ਛਪ-ਛਪ, ਹੱਥ ਧੋ!', c2: 'ਸਾਬਣ ਲਾ ਕੇ ਹੱਥ ਧੋ!', c3: 'ਬੁਲਬੁਲੇ, ਬੁਲਬੁਲੇ, ਗੋਲ-ਗੋਲ!', c4: 'ਸਾਫ਼ ਹੋ ਗਏ, ਹੱਸ ਕੇ ਬੋਲ!',
    w1: 'ਟੂਟੀ ਖੋਲ੍ਹੀ, ਪਾਣੀ ਆਇਆ', w2: 'ਸਾਬਣ ਮਲਿਆ, ਗੀਤ ਗਾਇਆ', w3: 'ਉਂਗਲਾਂ ਵਿੱਚ, ਨਹੁੰਆਂ ਹੇਠਾਂ', w4: 'ਰਗੜ-ਰਗੜ ਕੇ ਮੈਲ ਨੂੰ ਧੋਵਾਂ',
  };
  const ROMAN = {
    v1: 'Makkhan aaya khed ke', v2: 'Hatthaan te mitti lai ke', v3: 'Roti boli, ruk ja toon!', v4: 'Pehlaan hatth dho aa toon!',
    c1: 'Chhap-chhap, chhap-chhap, hatth dho!', c2: 'Saaban la ke hatth dho!', c3: 'Bulbule, bulbule, gol-gol!', c4: 'Saaf ho gaye, hass ke bol!',
    w1: 'Tooti kholhi, paani aaya', w2: 'Saaban maleya, geet gaaya', w3: 'Unglaan vich, nahuaan hethaan', w4: 'Ragad-ragad ke mail nu dhovaan',
  };
  // [clip, bar]: intro bars 0-1, verse 2-5, chorus 6-9, interlude 10, verse 11-14, chorus 15-18, outro 19-20
  const PLAN = [['v1', 2], ['v2', 3], ['v3', 4], ['v4', 5], ['c1', 6], ['c2', 7], ['c3', 8], ['c4', 9],
    ['w1', 11], ['w2', 12], ['w3', 13], ['w4', 14], ['c1', 15], ['c2', 16], ['c3', 17], ['c4', 18]];
  const lines = PLAN.map(([clip, bar], i) => {
    const t = T(bar), d = (V[clip] && V[clip].dur) || BAR * 0.8;
    const ws = TEXT[clip].split(/\s+/);
    const chars = ws.map((w) => w.replace(/[^਀-੿]/g, '').length + 1), tot = chars.reduce((a, b) => a + b, 0);
    let acc = 0;
    const words = ws.map((w, k) => { const wt = t + (d * acc) / tot; acc += chars[k]; return { w, t: wt }; });
    return { i, clip, bar, t, end: T(bar + 1), spoken: d, text: TEXT[clip], roman: ROMAN[clip], words };
  });
  const L = lines.map((l) => l.t);
  const SONG_END = T(21);
  const END = 3.2;
  const DURATION = Math.round((SONG_END + END) * FPS) / FPS;
  const beats = []; for (let b = 0; b < 21 * 4; b++) beats.push(T(0, b));
  const bars = []; for (let b = 0; b <= 21; b++) bars.push(T(b));
  const S = { intro: [0, T(2)], verse1: [T(2), T(6)], chorus1: [T(6), T(10)], interlude: [T(10), T(11)], verse2: [T(11), T(15)], chorus2: [T(15), T(19)], outro: [T(19), DURATION] };
  // sound and picture hits
  const ev = {
    splat: T(0, 1),                       // the mud splat on the hook
    boing: T(4, 0.5),                     // the roti jumps up on "roti boli"
    zoom: T(5, 2.5),                      // Makkhan zooms off to the sink
    chhap: [6, 15].flatMap((b) => [0, 1, 2, 3].map((k) => T(b, k))),   // a splash on every beat of "chhap-chhap"
    tapTurn: T(11),
    sneeze: T(18, 1.5),                   // Cheen-Cheen sneezes the foam away
  };
  const markers = Object.fromEntries(lines.map((l, i) => [`line${i + 1}`, { t: l.t, sync: 'v' }]));
  markers.sneeze = { t: ev.sneeze, sync: 'av' };
  markers.boing = { t: ev.boing, sync: 'a' };

  const SCORE = { FPS, FORMAT, W, H, SAFE, DURATION, SONG: SONG_END, END, BPM, BAR, clock, T, S, lines, L, ev, markers, beats, bars };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
