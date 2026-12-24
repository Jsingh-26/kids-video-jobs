"""Dec 24: new readings of the few narration lines that were corrected (same voice as the films: Kokoro-82M bm_george).
Each part is read whole, so the new sentence keeps the tone of its paragraph; voicefix/patch.py takes only the changed words."""
import json, os
import numpy as np, soundfile as sf
from kokoro import KPipeline
P = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')
os.makedirs('voicefix/raw', exist_ok=True)
for it in json.load(open('voicefix/lines.json', encoding='utf-8')):
    for sp in it['speeds']:
        a, toks, t0 = [], [], 0.0
        for r in P(it['text'], voice='bm_george', speed=sp):
            x = r.audio.numpy(); a.append(x)
            for t in r.tokens or []:
                if t.start_ts is not None:
                    toks.append([t.text, round(t0 + t.start_ts, 3), round(t0 + t.end_ts, 3)])
            t0 += len(x) / 24000
        n = f"voicefix/raw/{it['id']}_{int(round(sp * 100)):03d}"
        sf.write(n + '.flac', np.concatenate(a), 24000, subtype='PCM_16')
        json.dump({'text': it['text'], 'speed': sp, 'tokens': toks}, open(n + '.json', 'w'), ensure_ascii=False)
        print(n, round(t0, 2), flush=True)
