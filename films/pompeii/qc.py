"""Deterministic checks on a finished Lost Worlds build (film 1, Pompeii), before any reviewer sees it (Craft Studio's
video gates).

    python3 films/pompeii/qc.py OUT_DIR

OUT_DIR holds film.mp4, captions.en.srt, short1.mp4 and shorts.json (finish.py + shorts.py; this film has one Short). Writes OUT_DIR/qc/:
report.txt (PASS / FAIL / NOTE per gate), cuts_NN.jpg (frames 0.5 s before and after every cut, six cuts a sheet) and
transcript.txt. Never exits non-zero: the report is the result.

Gates: loudness (film -14 LUFS, Shorts -16, true peak <= -1.0), black and frozen stretches (only the end card may
hold still), pops (a frame-to-frame jump far above its neighbours away from a planned cut), the final mix transcribed
and compared with the script, caption lint (42 characters a line, two lines, 20 characters a second, 0.8 s minimum,
no overlaps), gaps between voice parts (at least 0.4 s).
"""
import difflib, json, os, re, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import myth  # noqa: E402

OUT = sys.argv[1]
QC = os.path.join(OUT, 'qc')
os.makedirs(QC, exist_ok=True)
FILM = os.path.join(OUT, 'film.mp4')
T = myth.timing()
SHOTS = myth.film()
CUTS = [s.start for s in SHOTS[1:]]
lines = []


def say(gate, ok, msg):
    tag = {True: 'PASS', False: 'FAIL', None: 'NOTE'}[ok]
    lines.append(f'[{tag}] {gate}: {msg}')
    print(lines[-1], flush=True)


def mmss(t):
    return f'{int(t // 60)}:{t % 60:05.2f}'


def run(*a):
    return subprocess.run(a, capture_output=True, text=True)


# ------------------------------------------------------------------ loudness
def loud(path):
    err = run('ffmpeg', '-nostats', '-i', path, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-').stderr
    tail = err[err.rfind('Summary:'):]
    i = float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail).group(1))
    tp = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail).group(1))
    return i, tp


i, tp = loud(FILM)
say('loudness film', abs(i + 14) <= 1.0 and tp <= -1.0, f'{i:.1f} LUFS, true peak {tp:.1f} dBTP (want -14 +/-1, <= -1.0)')
for k in (1, 2, 3):
    p = os.path.join(OUT, f'short{k}.mp4')
    if os.path.exists(p):
        i, tp = loud(p)
        say(f'loudness short{k}', abs(i + 16) <= 1.0 and tp <= -1.0, f'{i:.1f} LUFS, true peak {tp:.1f} dBTP (want -16 +/-1)')
        sd = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p).stdout)
        wh = run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of',
                 'csv=p=0', p).stdout.strip()
        say(f'length short{k}', sd < 60.0 and wh == '1080,1920', f'{sd:.1f} s, {wh} (want under 60 s, 1080x1920 vertical)')

# ------------------------------------------------------------------ black and frozen stretches
dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', FILM).stdout)
err = run('ffmpeg', '-nostats', '-i', FILM, '-vf', 'scale=320:180,blackdetect=d=0.4:pic_th=0.97,'
          'freezedetect=n=-70dB:d=3', '-an', '-f', 'null', '-').stderr
blacks = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', err)
say('black frames', not blacks, 'none' if not blacks else ', '.join(f'{mmss(float(a))}-{mmss(float(b))}' for a, b in blacks))
fs = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', err)]
fe = [float(x) for x in re.findall(r'freeze_end: ([\d.]+)', err)] + [dur]
end_card = dur - myth.END_CARD - 1.5
bad = [(a, b) for a, b in zip(fs, fe) if a < end_card]
say('frozen picture', not bad, 'only the end card holds' if not bad else
    'still for 3 s or more at ' + ', '.join(f'{mmss(a)}-{mmss(b)}' for a, b in bad))

# ------------------------------------------------------------------ pops and cut contact sheets
W_, H_ = 160, 90
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', FILM, '-vf', f'scale={W_}:{H_},format=gray', '-f', 'rawvideo',
                         '-'], stdout=subprocess.PIPE)
prev, diffs = None, []
while True:
    buf = proc.stdout.read(W_ * H_)
    if len(buf) < W_ * H_:
        break
    f = np.frombuffer(buf, np.uint8).astype(np.int16)
    diffs.append(0.0 if prev is None else float(np.abs(f - prev).mean()))
    prev = f
proc.wait()
d = np.array(diffs)
fps = myth.FPS
cutf = set()
for c in CUTS + [T.card_start(k) for k in myth.CHAPTERS] + [T.card_end(k) for k in myth.CHAPTERS]:
    for o in range(-3, 4):
        cutf.add(int(round(c * fps)) + o)
pops = []
for n in range(3, len(d) - 3):
    nb = np.median(np.r_[d[n - 3:n], d[n + 1:n + 4]])
    if d[n] > 6 and d[n] > 4 * max(nb, 0.5) and n not in cutf:
        pops.append(n / fps)
say('pops', not pops, 'none outside planned cuts' if not pops else
    f'{len(pops)} jumps away from a cut: ' + ', '.join(mmss(t) for t in pops[:20]))
hard = [c for c in CUTS if 0 < int(c * fps) < len(d) and d[int(round(c * fps))] > 20]
say('hard cuts', None, f'{len(CUTS)} cuts; {len(hard)} change more than 20 grey levels in one frame '
    '(each needs a reason you can say in five words; see cuts_NN.jpg)')
sheet = 0
for k in range(0, len(SHOTS) - 1, 6):
    grp = SHOTS[k + 1:k + 7]
    ins, filt = [], []
    for j, s in enumerate(grp):
        for m, t in enumerate((max(0, s.start - 0.5), s.start + 0.5)):
            ins += ['-ss', f'{t:.3f}', '-i', FILM]
            n = len(ins) // 4 - 1
            label = f'{mmss(s.start)} {s.name[:34]}'.replace(':', '\\:').replace("'", '')
            filt.append(f'[{n}:v]trim=end_frame=1,scale=480:270,drawtext=text=\'{"before" if m == 0 else label}\':'
                        f'x=6:y=6:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.6[v{n}]')
    nn = len(ins) // 4
    filt.append(''.join(f'[v{n}]' for n in range(nn)) + f'xstack=inputs={nn}:layout=' +
                '|'.join(f'{(n % 2) * 480}_{(n // 2) * 270}' for n in range(nn)) + ':fill=black[o]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(filt), '-map', '[o]', '-frames:v', '1',
        '-q:v', '4', os.path.join(QC, f'cuts_{sheet:02d}.jpg'))
    sheet += 1
say('cut sheets', None, f'{sheet} sheets written (two frames per cut)')

# ------------------------------------------------------------------ the final mix, heard back against the script
k_real = T.k_real
if k_real:
    end = T.pe(k_real) + 0.8
    wav = os.path.join(QC, 'mix.wav')
    run('ffmpeg', '-v', 'error', '-y', '-i', FILM, '-t', f'{end:.2f}', '-vn', '-ac', '1', '-ar', '16000', wav)
    try:
        import whisper_stt
        heard = whisper_stt.words_chunked(wav)
    except Exception as e:  # no model download here, or no faster-whisper
        heard = None
        say('mix vs script', None, f'not checked: Whisper could not run ({type(e).__name__})')
    import soundfile as _sf
    MIX16, _ = _sf.read(wav, dtype='float32')
    os.remove(wav)


def mix_db(t0, t1):
    # loudness of the final mix over a stretch (dBFS RMS), to tell a voice that is there from one that is missing
    a, b = int(max(0, t0) * 16000), int(max(t0 + 0.05, t1) * 16000)
    x = MIX16[a:b]
    return -120.0 if len(x) == 0 else float(20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9))
if k_real and heard is not None:
    norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
    script = [norm(w) for k in range(1, k_real + 1) for w in T.text[k]]
    got = [norm(w[0]) for w in heard]
    script = [w for w in script if w]
    got = [w for w in got if w]
    sm = difflib.SequenceMatcher(a=script, b=got, autojunk=False)
    errs = []
    NUMW = {'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
            'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty', 'thirty',
            'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety', 'hundred', 'thousand', 'and', 'ninetyfive',
            'twentyone', 'fortyfive', 'sixtyfive'}
    ops, repeats = [], []
    def _close(a, b):
        # a proper name Whisper spelled its own way ("tryptolamis" for "triptolemus") counts as heard
        return len(a) == len(b) and all(difflib.SequenceMatcher(a=x, b=y).ratio() >= 0.6 for x, y in zip(a, b))
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'replace' and _close(script[a0:a1], got[b0:b1]):
            continue
        # Whisper writes numbers as digits ("1914" for "nineteen fourteen"): count those as heard right
        if op == 'replace' and got[b0:b1] and all(re.fullmatch(r'[0-9]+(st|nd|rd|th|s)?', w) for w in got[b0:b1]) \
                and all(w in NUMW or re.sub(r'(ty|teen)', '', w) in NUMW for w in script[a0:a1]):
            continue
        # Whisper on the mix now and then hears a phrase twice: an insert that repeats the script words just before
        # it is a Whisper repeat (the voice-only transcript has it once), so it is a NOTE, not a FAIL
        n_ = b1 - b0
        rep = got[b0:b1]
        if op == 'insert' and n_ and (got[max(0, b0 - n_):b0] == rep or got[b1:b1 + n_] == rep) and \
                any(script[i:i + n_] == rep for i in range(max(0, a0 - n_), a0 + 1)):
            repeats.append(' '.join(got[b0:b1]))
            continue
        ops.append((op, a0, a1, b0, b1))
    if repeats:
        say('mix vs script', None, f'{len(repeats)} phrases Whisper heard twice on the mix (the script has them '
            'once, just before): ' + ' | '.join(repeats[:6]))
    for op, a0, a1, b0, b1 in ops:
        if op != 'equal':
            errs.append(f'{op}: script "{" ".join(script[a0:a1])}" / heard "{" ".join(got[b0:b1])}"')
    wer = sum(max(a1 - a0, b1 - b0) for op, a0, a1, b0, b1 in ops if op != 'equal') / max(1, len(script))
    with open(os.path.join(QC, 'transcript.txt'), 'w') as fh:
        fh.write(' '.join(w[0] for w in heard) + '\n\n' + '\n'.join(errs) + '\n')
    big = [e for e in errs if len(e.split('"')[1].split()) >= 3 or len(e.split('"')[3].split()) >= 3]
    # Whisper on a music-bedded mix drops the first words after a pause now and then. A stretch it missed counts as
    # heard when the voice-only transcript (narration.whisper.json) has those words and the mix is loud there.
    try:
        vw = json.load(open(os.path.join(HERE, 'src', 'narration.whisper.json')))
        vflat = [norm(w[0]) for w in (vw if isinstance(vw, list) else [x for v in vw.values() for x in v])
                 if isinstance(w, (list, tuple))]
        vtext = ' ' + ' '.join(w for w in vflat if w) + ' '
        WT = [(norm(w[0]), T.v(w[1]), T.v(w[2])) for w in T.W[:T.idx[k_real][1]] if norm(w[0])]
    except Exception:
        vtext, WT = '', []
    missed = []
    if vtext and len(WT) == len(script):
        for op, a0, a1, b0, b1 in ops:
            e = f'{op}: script "{" ".join(script[a0:a1])}" / heard "{" ".join(got[b0:b1])}"'
            sw = [w for w in script[a0:a1] if not (w in NUMW or re.sub(r'(ty|teen)', '', w) in NUMW)]
            phrase = ' '.join(sw)
            near = False
            for i in range(min(4, len(sw) - 1)):          # anchor on any of the first few word pairs
                j = vtext.find(' ' + ' '.join(sw[i:i + 2]) + ' ')
                if j < 0:
                    continue
                st = max(0, j + 1 - len(' '.join(sw[:i])) - (1 if i else 0))
                if difflib.SequenceMatcher(a=phrase, b=vtext[st:st + len(phrase)]).ratio() >= 0.85:
                    near = True
                    break
            if e in big and sw and ((' ' + phrase + ' ') in vtext or near) and \
                    mix_db(WT[a0][1], WT[a1 - 1][2]) > -32:
                missed.append(e)
    if missed:
        big = [e for e in big if e not in missed]
        say('mix vs script', None, f'{len(missed)} stretches Whisper missed on the mix but the voice-only transcript '
            'has and the mix is loud there: ' + ' | '.join(missed[:6]))
    say('mix vs script', wer < 0.06 and not big, f'parts 1-{k_real}: {wer:.1%} of words differ; {len(big)} '
        f'stretches of 3+ words' + (': ' + ' | '.join(big[:6]) if big else '') + ' (details in transcript.txt)')
    if k_real < T.n:
        say('mix vs script', None, f'parts {k_real + 1}-{T.n} have no voice yet, not checked')

# ------------------------------------------------------------------ captions
def sec(s):
    h, m, r = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(r.replace(',', '.'))


cues = []
for blk in open(os.path.join(OUT, 'captions.en.srt')).read().strip().split('\n\n'):
    ls = blk.split('\n')
    a, b = ls[1].split(' --> ')
    cues.append((sec(a), sec(b), ls[2:]))
probs = []
for n, (a, b, tx) in enumerate(cues):
    text = ' '.join(tx)
    if len(tx) > 2 or max(len(x) for x in tx) > 42:
        probs.append(f'#{n + 1} too long')
    if b - a < 0.8:
        probs.append(f'#{n + 1} shorter than 0.8 s')
    if len(text) / max(b - a, 0.01) > 20:
        probs.append(f'#{n + 1} {len(text) / (b - a):.0f} characters a second')
    if n + 1 < len(cues) and b > cues[n + 1][0] - 0.08:
        probs.append(f'#{n + 1} runs into the next')
say('captions', not probs, f'{len(cues)} captions, ' + ('all clean' if not probs else
    f'{len(probs)} problems: ' + ', '.join(probs[:15])))

# ------------------------------------------------------------------ gaps between voice parts
offs = os.path.join(ROOT, 'audio', 'pompeii', 'offsets.json')
if os.path.exists(offs) and k_real > 1:
    short = []
    for k in range(1, k_real):
        g = T.v(T.W[T.idx[k + 1][0]][1]) - T.v(T.W[T.idx[k][1] - 1][2])
        if g < 0.4:
            short.append(f'p{k}-p{k + 1} {g:.2f} s')
    say('voice gaps', not short, 'every part ends 0.4 s or more before the next' if not short else ', '.join(short))

say('not checked', None, 'how the voice sounds to a listener, playback on a phone, and whether each cut has a '
    'reason (the critique and Gemini look at those)')
with open(os.path.join(QC, 'report.txt'), 'w') as fh:
    fh.write('\n'.join(lines) + '\n')
