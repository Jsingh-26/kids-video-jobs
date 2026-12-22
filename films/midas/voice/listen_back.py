"""Speech-to-text over every voiced part; lists the words that were heard differently from the script -> audio/midas/heard.txt"""
import glob, re, difflib, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
N = lambda t: re.sub(r"[^a-z' ]", ' ', t.lower().replace('-', ' ')).split()
out = []
for i in range(1, len(glob.glob('scripts/myths-midas-p*.txt')) + 1):
    f = f'audio/midas/p{i}.wav'
    if not glob.glob(f): continue
    a16 = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', '16000', '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').astype('float32') / 32768
    seg, _ = m.transcribe(a16, language='en', beam_size=3)
    heard = ' '.join(s.text.strip() for s in seg); a, b = N(open(f'scripts/myths-midas-p{i}.txt').read()), N(heard)
    d = [f"{' '.join(a[x:y]) or '-'} => {' '.join(b[u:v]) or '-'}" for t, x, y, u, v in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t != 'equal']
    out.append(f'p{i}: ' + (' | '.join(d) if d else 'same'))
open('audio/midas/heard.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
