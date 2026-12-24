#!/usr/bin/env python3
"""Compare a film drawn on the GitHub Actions runner with the same film drawn on Kaggle.

  python3 tools/compare_renders.py [--frames N] <actions folder> <kaggle folder> <picture.mp4 name> [other files...]

With --frames N only the first N frames are compared (a timed sample drawn on Actions).

Both folders hold the raw render output (picture-only MP4, cover, captions). Checks size, frame
rate, frame count and length; compares every frame (PSNR) and lists the lowest; compares the other
files (captions byte for byte, images pixel by pixel). Writes a report to the job summary and
exits 1 if the two differ by more than encoder noise.
"""
import json, os, subprocess, sys

MIN_PSNR = 40.0          # dB, the worst single frame; identical drawings land far above this


def probe(p):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_read_packets:format=duration', '-of', 'json', p],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j['streams'][0]
    return {'size': f"{s['width']}x{s['height']}", 'fps': s['r_frame_rate'], 'frames': int(s['nb_read_packets']),
            'duration': round(float(j['format']['duration']), 2)}


def psnr(a, b, stats, frames=None):
    lim = ['-frames:v', str(frames)] if frames else []
    subprocess.run(['ffmpeg', '-v', 'error', '-i', a, '-i', b, '-lavfi', f'psnr=stats_file={stats}'] + lim + ['-f', 'null', '-'],
                   check=True)
    vals = []
    for line in open(stats):
        d = dict(kv.split(':', 1) for kv in line.split() if ':' in kv)
        v = d.get('psnr_avg', 'inf')
        vals.append(float('inf') if v == 'inf' else float(v))
    return vals


def image_diff(a, b):
    from PIL import Image, ImageChops
    ia, ib = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    if ia.size != ib.size:
        return f'sizes differ ({ia.size} vs {ib.size})', False
    d = ImageChops.difference(ia, ib)
    hist = d.convert('L').histogram()
    n = sum(hist); mean = sum(i * c for i, c in enumerate(hist)) / n
    return f'mean pixel difference {mean:.2f} of 255, largest {max(i for i, c in enumerate(hist) if c)}', mean < 2.0


def main():
    args = sys.argv[1:]
    frames = None
    if args[:1] == ['--frames']:
        frames = int(args[1]); args = args[2:]
    mine, ref, pic = args[0], args[1], args[2]
    others = args[3:]
    lines = ['### Actions render compared with the Kaggle render', '']
    ok = True
    pa, pb = probe(os.path.join(mine, pic)), probe(os.path.join(ref, pic))
    for k in ('size', 'fps', 'frames', 'duration'):
        if frames and k in ('frames', 'duration'):
            lines.append(f"- {k}: Actions {pa[k]} (a sample of the first {frames} frames), Kaggle {pb[k]}")
            continue
        same = pa[k] == pb[k] if k != 'duration' else abs(pa[k] - pb[k]) < 0.05
        ok &= same
        lines.append(f"- {k}: Actions {pa[k]}, Kaggle {pb[k]} {'(same)' if same else '(DIFFERENT)'}")
    if frames or pa['frames'] == pb['frames']:
        vals = psnr(os.path.join(mine, pic), os.path.join(ref, pic), os.path.join(mine, 'psnr.txt'), frames)
        if frames:
            vals = vals[:frames]   # past the sample, ffmpeg repeats the sample's last frame against the next Kaggle frame
        fin = [v for v in vals if v != float('inf')]
        worst = sorted(range(len(vals)), key=lambda i: vals[i])[:5]
        n = len(vals)
        lines.append(f"- frames compared: {n}; identical frames: {n - len(fin)}; "
                     f"lowest PSNR {min(vals):.1f} dB" + (f", average of the rest {sum(fin) / len(fin):.1f} dB" if fin else ''))
        lines.append('- lowest frames: ' + ', '.join(f'#{i} ({i / 24:.1f}s) {vals[i]:.1f} dB' for i in worst))
        pts = [int(n * f) for f in (0, 0.2, 0.4, 0.6, 0.8)] + [n - 1]
        lines.append('- sample points: ' + ', '.join(f'{i / 24:.0f}s {vals[i]:.1f} dB' for i in pts))
        if min(vals) < MIN_PSNR:
            ok = False
            lines.append(f'- DIFFERENT: at least one frame is below {MIN_PSNR} dB, more than encoder noise.')
    for f in others:
        a, b = os.path.join(mine, f), os.path.join(ref, f)
        if f.endswith(('.jpg', '.png')):
            msg, same = image_diff(a, b)
        else:
            same = open(a, 'rb').read() == open(b, 'rb').read(); msg = 'byte for byte the same' if same else 'DIFFERENT'
        ok &= same
        lines.append(f'- {f}: {msg}')
    lines.append('')
    lines.append('Result: the same film.' if ok else 'Result: NOT the same. Do not ship the Actions build; use the Kaggle route.')
    text = '\n'.join(lines) + '\n'
    print(text)
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        open(p, 'a').write(text + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
