"""Timeline + frames + sound for the pilot. Usage:
  python3 render.py plan                       -> timeline.json (beat starts, chapter times)
  python3 render.py still <beat_id> <t> out.png
  python3 render.py frames <out.mp4> [workers]  -> silent video
  python3 render.py audio <out.wav>             -> narration + music + clicks mix (pre-loudnorm)
"""
import json, os, sys, subprocess, wave, math
import numpy as np
from multiprocessing import Pool
from core import W, H, FPS, A
import scenes

HERE = os.path.dirname(os.path.abspath(__file__))
BEATS = json.load(open(os.path.join(A, 'beats.json')))
VOICE = os.path.join(A, 'voice')
LEAD, END_HOLD, XF = 0.2, 6.5, 0.25


def wav_len(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def timeline():
    t = 0.0
    out = []
    for i, b in enumerate(BEATS['beats']):
        v = wav_len(os.path.join(VOICE, b['id'] + '.wav'))
        pause = max(0.25, float(b.get('pause_after', 0.35)))
        dur = LEAD + v + pause + (END_HOLD if i == len(BEATS['beats']) - 1 else 0)
        out.append({'id': b['id'], 'start': round(t, 3), 'dur': round(dur, 3), 'voice_at': round(t + LEAD, 3), 'voice_len': round(v, 3)})
        t += dur
    return out


TL = timeline()
TOTAL = TL[-1]['start'] + TL[-1]['dur']
NFRAMES = int(math.ceil(TOTAL * FPS))
BY_ID = {b['id']: b for b in BEATS['beats']}


NO_DRIFT = {'b36', 'b38', 'b46', 'b47', 'b48'}


def drift(im, b, t, dur):
    """A slow push-in (2.5% over the beat) so no shot sits frozen; skipped where a beat zooms on its own."""
    p = b['params']
    if b['id'] in NO_DRIFT:
        amt = 0.008   # these beats zoom on their own; a very slow push keeps the held part from freezing
    else:
        amt = 0.015 if (p.get('zoom') or p.get('zoom_target')) else 0.025
    k = amt * scenes.ease(min(1.0, t / max(dur, 0.1)))
    if k <= 0.0005:
        return im
    w, h = W / (1 + k), H / (1 + k)
    x0, y0 = (W - w) / 2, (H - h) / 2
    from PIL import Image
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def hook(im, b, t, dur):
    """A 'future video' pill near the bottom, from the moment the narration says it until the beat ends."""
    h = b['params'].get('hook')
    if not h:
        return im
    t0 = scenes.key_time(b['narration'], h['at'], dur)
    a = scenes.fade_in(t, t0, 0.4)
    if a <= 0:
        return im
    from PIL import ImageDraw
    from core import F, NAVY, AMBER, pill
    im = im.convert('RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    rise = (1 - scenes.eout(scenes.prog(t, t0, 0.4))) * 24
    f = F('s', 36)
    box = pill(d, W / 2, 0, h['text'], f, NAVY + (0,), NAVY + (0,), pad=(30, 16), anchor='c')
    y = h.get('y', 985) + rise
    pill(d, W / 2 + 3, y + 5, h['text'], f, (0, 0, 0, 0), (0, 0, 0, int(90 * a)), pad=(30, 16), anchor='c')
    pill(d, W / 2, y, h['text'], f, NAVY + (int(255 * a),), AMBER + (int(255 * a),), pad=(30, 16), anchor='c')
    return im


def frame_at(T):
    i = max(k for k, e in enumerate(TL) if e['start'] <= T + 1e-9)
    e = TL[i]
    b = BY_ID[e['id']]
    t = T - e['start']
    im, _ = scenes.KINDS[b['kind']](t, e['dur'], b['params'], b)
    im = drift(im, b, t, e['dur'])
    im = hook(im, b, t, e['dur'])
    if i > 0 and t < XF:
        pe = TL[i - 1]
        pb = BY_ID[pe['id']]
        if pb['kind'] != b['kind'] or pb['kind'] in ('title_card', 'diagram', 'checklist', 'compare', 'cta'):
            prev, _ = scenes.KINDS[pb['kind']](pe['dur'] - 1 / FPS, pe['dur'], pb['params'], pb)
            prev = drift(prev, pb, pe['dur'] - 1 / FPS, pe['dur'])
            from PIL import Image
            im = Image.blend(prev, im, t / XF)
    return im.convert('RGB')


def render_range(args):
    a, b, path = args
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                          '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(frame_at(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path


def clicks():
    out = []
    for e in TL:
        b = BY_ID[e['id']]
        _, c = scenes.KINDS[b['kind']](0.0, e['dur'], b['params'], b)
        out += [round(e['start'] + x, 3) for x in c if 0 <= x < e['dur']]
    return sorted(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'plan':
        chap = {c['first_beat']: c['name'] for c in BEATS['chapters']}
        info = {'total': round(TOTAL, 2), 'frames': NFRAMES, 'beats': TL,
                'chapters': [{'name': chap[e['id']], 'start': e['start']} for e in TL if e['id'] in chap], 'clicks': clicks()}
        json.dump(info, open(os.path.join(HERE, 'timeline.json'), 'w'), indent=1)
        print('total', round(TOTAL, 1), 's', NFRAMES, 'frames')
        for c in info['chapters']:
            print(f"{int(c['start'] // 60)}:{int(c['start'] % 60):02d} {c['name']}")
    elif cmd == 'still':
        e = next(x for x in TL if x['id'] == sys.argv[2])
        frame_at(e['start'] + float(sys.argv[3])).save(sys.argv[4])
    elif cmd == 'frames':
        out = sys.argv[2]
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count()
        first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        last = int(sys.argv[5]) if len(sys.argv) > 5 else NFRAMES
        n = nw * 3
        cuts = [first + (last - first) * k // n for k in range(n + 1)]
        tmp = os.path.join(os.path.dirname(os.path.abspath(out)), '_parts')
        os.makedirs(tmp, exist_ok=True)
        jobs = [(cuts[k], cuts[k + 1], os.path.join(tmp, f'p{k:03d}.mp4')) for k in range(n)]
        with Pool(nw) as pool:
            parts = pool.map(render_range, jobs)
        lst = os.path.join(tmp, 'list.txt')
        open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
        print('wrote', out)
