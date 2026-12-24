"""Put the corrected lines into a finished film: same picture (stream copied), same sound outside the corrected stretches.
  apply.py KEY OLD_FILM MIX.wav OUT_DIR      writes OUT_DIR/film.mp4, OUT_DIR/report.txt"""
import glob, hashlib, json, os, subprocess, sys
import numpy as np, soundfile as sf
key, old, mixp, out = sys.argv[1:5]
F = json.load(open('voicefix/films.json'))[key]
SR = 48000; rep = []; bad = []
say = lambda s: (print(s, flush=True), rep.append(str(s)))
def need(ok, s):
    say(('PASS ' if ok else 'FAIL ') + s)
    if not ok: bad.append(s)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
need(sha(old) == F['old_sha256'], 'the old film is the exact uploaded build')
mix, _ = sf.read(mixp, dtype='int16')
def decode(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-map', '0:a', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<i2').reshape(-1, 2)
od = decode(old); n = min(len(od), len(mix))
rms = lambda x: float(np.sqrt((x.astype(np.float64) ** 2).mean()) / 32768)
q = lambda a, b: 20 * np.log10(rms(a.astype(np.int32) - b.astype(np.int32)) / max(rms(b), 1e-9) + 1e-12)
need(q(od[:n], mix[:n]) < -25, f'rebuilt sound matches the old film ({q(od[:n], mix[:n]):.1f} dB difference, all of it AAC coding)')
new = mix.copy(); W = []
for f in sorted(glob.glob(f'voicefix/windows/{key}_*.flac')):
    a = int(f.rsplit('_', 1)[1][:-5]); x, _ = sf.read(f, dtype='int16'); new[a:a + len(x)] = x; W.append((a, a + len(x)))
os.makedirs(out, exist_ok=True); wav = out + '/mix_new.wav'; sf.write(wav, new, SR, subtype='PCM_16')
film = out + '/film.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', old, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                '-movflags', '+faststart', film], check=True)   # no -shortest: with a copied picture it trims the last 0.03 s of sound
os.remove(wav)
vh = lambda p: sh('ffmpeg', '-v', 'error', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'streamhash', '-hash', 'sha256', '-').stdout.strip()
need(vh(old) == vh(film) and len(vh(film)) > 60, 'picture stream identical, byte for byte: ' + vh(film)[-16:])
P = lambda p: json.loads(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_name,width,height,nb_frames,duration,sample_rate,channels', '-of', 'json', p).stdout)
a, b = P(old), P(film); say(json.dumps(a)); say(json.dumps(b))
need(abs(float(a['format']['duration']) - float(b['format']['duration'])) < 0.03, f"length unchanged: {a['format']['duration']} -> {b['format']['duration']} s")
e = sh('ffmpeg', '-v', 'error', '-i', film, '-map', '0:a', '-f', 'null', '-').stderr
need(not e.strip(), 'sound decodes without errors ' + e[:200])
nd = decode(film); n = min(len(nd), len(od), len(mix)); m = np.ones(n, bool)
for x, y in W: m[max(0, x - 4096):y + 4096] = False
need(abs(len(nd) - len(od)) <= 2048, f'sound samples {len(od)} -> {len(nd)}')
d = q(nd[:n][m], od[:n][m]); need(d < -25, f'outside the corrected stretches the two films differ by {d:.1f} dB (inaudible coding noise; -240 = identical)')
same = float((nd[:n][m] == od[:n][m]).all(1).mean()); say(f'     samples exactly equal outside: {same * 100:.2f} %')
for x, y in W:
    # a click = a jump between neighbouring samples far above what is normal around it
    for j in (x, y):
        s = np.abs(np.diff(nd[j - 9600:j + 9600].astype(np.int32), axis=0)).max(1); c = s[9600 - 480:9600 + 480 + 5760].max(); r = np.percentile(s, 99.5)
        need(c < 6 * r + 60, f'no click at {j / SR:.2f} s (largest step {c}, usual {r:.0f})')
    say(f'     {x / SR:.2f}-{y / SR:.2f} s: level old {20 * np.log10(rms(od[x:y])):.1f} dB, new {20 * np.log10(rms(nd[x:y])):.1f} dB')
def loud(p):
    t = sh('ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr; t = t[t.rfind('Summary'):]
    g = lambda k: float(t.split(k)[1].split()[0]); return g('I:'), g('LRA:'), g('Peak:')
lo, ln = loud(old), loud(film); need(abs(lo[0] - ln[0]) <= 0.2 and ln[2] <= lo[2] + 0.5, f'loudness (LUFS, range, peak) {lo} -> {ln}')
from faster_whisper import WhisperModel
w = WhisperModel('small.en', device='cpu', compute_type='int8')
for x, y in W:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, x / SR - 1)), '-i', film, '-t', str((y - x) / SR + 2), '-map', '0:a', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    say(f'HEARD {x / SR:.1f} s: ' + ' '.join(s.text.strip() for s in w.transcribe(np.frombuffer(r, np.float32))[0]))
say(f'sha256 {sha(film)}  duration {b["format"]["duration"]}  size {os.path.getsize(film)}')
say('RESULT ' + ('PASS' if not bad else 'FAIL: ' + '; '.join(bad)))
open(out + '/report.txt', 'w').write('\n'.join(rep) + '\n')
sys.exit(1 if bad else 0)
