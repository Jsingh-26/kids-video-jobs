"""Three vertical Shorts (1080x1920) cut from the long video's scenes, each with its own narration.
Usage: python3 shorts.py <short_id> <out.mp4>"""
import json, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
from core import *
import render, mix

SW, SH = 1080, 1920
SPEC = json.load(open(os.path.join(A, 'shorts.json')))
PPT = (420, 8, 1820, 1072)
FULL = (0, 0, 1920, 1080)
SHEETC = (40, 40, 1440, 1080)
CUTS = {
    's1': [('b40', 0.0, 11.0, (90, 60, 1560, 1080)), ('b41', 5.5, 4.6, FULL), ('b01', 0.0, 4.4, PPT), ('b03', 1.0, 6.0, FULL)],
    's2': [('b50', 0.6, 4.0, SHEETC), ('b51', 0.0, 8.0, SHEETC), ('b01', 0.0, 5.0, PPT), ('b05', 1.5, 6.0, FULL),
           ('b52', 0.5, 6.5, FULL)],
    's3': [('b17', 1.6, 7.0, (280, 250, 1840, 1060)), ('b41', 5.5, 5.0, FULL), ('b28', 0.8, 5.0, (380, 90, 1840, 1050)),
           ('b40', 4.0, 6.0, (90, 60, 1560, 1080)), ('b54', 0.5, 5.0, FULL)],
}


def beat_start(i):
    return next(e for e in render.TL if e['id'] == i)['start']


def frame(sid, T, total, hook):
    im = background().resize((SW, SH))
    d = ImageDraw.Draw(im, 'RGBA')
    # hook text, top
    hf = F('dk', 92)
    lines = wrap(hook, hf, 960)
    y = 210
    for ln, _ in lines:
        text(d, (SW / 2, y), ln, hf, WHITE, 'mt'); y += 108
    d.line([(SW / 2 - 90, y + 20), (SW / 2 + 90, y + 20)], fill=AMBER, width=8)
    # which cut
    t = T
    for bid, a, ln, crop in CUTS[sid]:
        if t < ln or (bid, a, ln, crop) == CUTS[sid][-1]:
            src = render.frame_at(beat_start(bid) + a + min(t, ln - 0.01))
            break
        t -= ln
    x0, y0, x1, y1 = crop
    piece = src.crop(crop)
    w = 1080
    h = min(1040, int(w * (y1 - y0) / (x1 - x0)))
    piece = piece.resize((w, h), Image.LANCZOS)
    top = 520 + (1040 - h) // 2
    shadow(im, ((SW - w) // 2, top, (SW + w) // 2, top + h), r=12, blur=24, alpha=140)
    im.paste(piece, ((SW - w) // 2, top))
    d = ImageDraw.Draw(im, 'RGBA')
    # brand line, bottom
    draw_mark(d, 300, 1700, 70)
    text(d, (350, 1700), 'AI Workflows Academy', F('ds', 44), WHITE, 'lm')
    if T > total - 4.0:
        a = fade_in(T, total - 4.0, 0.4)
        pill(d, SW / 2, 1780, 'Full video on the channel', F('s', 40), NAVY + (int(255 * a),), AMBER + (int(255 * a),), anchor='c')
    return im


def main(sid, out):
    s = next(x for x in SPEC['shorts'] if x['id'] == sid)
    voice = mix.load(os.path.join(A, 'shorts', sid + '.wav'))
    vlen = len(voice) / mix.SR
    total = 0.4 + vlen + 1.6
    cut_total = sum(c[2] for c in CUTS[sid])
    scale = cut_total / total
    tmpv = out + '.v.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SW}x{SH}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt',
                          'yuv420p', tmpv], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        T = f / FPS
        p.stdin.write(frame(sid, T * scale, total * scale, s['hook']).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    n = int(total * mix.SR)
    buf = np.zeros((n, 2), np.float32)
    mix.place(buf, voice, 0.4)
    m = mix.load(os.path.join(A, 'music', 'wallpaper.mp3'))[int(30 * mix.SR):int(30 * mix.SR) + n]
    buf[:len(m)] += mix.fade(m, 0.3, 1.5) * mix.db(-25)
    import soundfile as sf
    sf.write(out + '.a.wav', buf, mix.SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmpv, '-i', out + '.a.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out], check=True)
    os.remove(tmpv); os.remove(out + '.a.wav')
    print('wrote', out, round(total, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
