// Trims each ElevenLabs line, fits it inside one bar (speeding it up a little only if it must),
// and writes assets/voice/<name>.wav + voice-times.js (the spoken length of every line).
//   node prep-voice.js <dir with v1.mp3 ... w4.mp3>
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const src = process.argv[2], out = path.join(__dirname, 'assets', 'voice');
fs.mkdirSync(out, { recursive: true });
const BAR = (60 / 96) * 4, MAX = BAR * 0.9;
const dur = (f) => +spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout.toString().trim();
const times = {};
for (const f of fs.readdirSync(src).filter((x) => x.endsWith('.mp3'))) {
  const name = f.replace('.mp3', ''), tmp = path.join(out, name + '.trim.wav'), dst = path.join(out, name + '.wav');
  const trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse';
  spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(src, f), '-af', trim, '-ar', '48000', tmp]);
  const d = dur(tmp), speed = d > MAX ? Math.min(1.25, d / MAX) : 1;
  spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, '-af', speed > 1 ? `atempo=${speed.toFixed(3)}` : 'anull', dst]);
  fs.unlinkSync(tmp);
  times[name] = { dur: +dur(dst).toFixed(3), raw: +d.toFixed(3), speed: +speed.toFixed(3) };
}
fs.writeFileSync(path.join(__dirname, 'voice-times.js'),
  `(function(){const V=${JSON.stringify(times)};if(typeof module!=='undefined')module.exports=V;else globalThis.VOICE_TIMES=V;})();\n`);
console.log(times);
