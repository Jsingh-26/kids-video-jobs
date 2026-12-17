# Kokoro-82M voice test: the 10-second line in a few narrator voices, name phonemes, and a speed check.
import sys, time, json, soundfile as sf, numpy as np
from kokoro import KPipeline
line = open('voicetest/line.txt').read().strip().replace('Slaypnir', '[Sleipnir](/slˈeɪpnɪɹ/)')
long = open('voicetest/long.txt').read().strip()
log = {}
for lang, voices in (('b', ['bm_george', 'bm_fable']), ('a', ['am_michael'])):
    p = KPipeline(lang_code=lang, repo_id='hexgrad/Kokoro-82M')
    names = 'Odin. Sleipnir. Hel. Balder. Fenrir. Yggdrasil. Ragnarok. Valhalla. Loki. Frigg. Hod. Snorri Sturluson. Völuspá.'
    log[f'phonemes_{lang}'] = [ps for _, ps, _ in p(names, voice=voices[0])]
    for v in voices:
        a = np.concatenate([x.numpy() for _, _, x in p(line, voice=v, speed=0.9)])
        sf.write(f'out/k_{v}.wav', a, 24000)
        log[v] = round(len(a) / 24000, 2)
    if lang == 'b':
        t = time.time()
        a = np.concatenate([x.numpy() for _, _, x in p(long, voice='bm_george', speed=0.9)])
        log['speed_test'] = {'audio_s': round(len(a) / 24000, 1), 'cpu_s': round(time.time() - t, 1), 'words': len(long.split())}
json.dump(log, open('out/kokoro-log.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(log, indent=1, ensure_ascii=False))
