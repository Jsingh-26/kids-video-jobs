"""Add the 2D overlays to rendered frames and encode.
Usage: python3 overlay.py FRAMEDIR OUT.mp4 FPS [--draft]
One end line, "Subscribe for more", for both the YouTube Short and the Instagram Reel
(Jaspreet, Dec 2: "let it be Subscribe for more"; one file, one press).
Frames are named fNNNNN.png with 60 fps numbering; FPS 30 uses the even frames."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
src, out, fps = sys.argv[1], sys.argv[2], int(sys.argv[3])
draft = '--draft' in sys.argv
END = 'Subscribe for more'
HERE = os.path.dirname(os.path.abspath(__file__))
_FD = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts'),
       os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hic', 'engine', 'fonts')]
FONT = next((os.path.join(d, 'Caveat-Bold.ttf') for d in _FD if os.path.exists(os.path.join(d, 'Caveat-Bold.ttf'))), os.path.join(_FD[-1], 'Caveat-Bold.ttf'))
MUSIC = os.path.join(HERE, '..', '..', 'hic', 'out', 'music_short.wav')   # Shorts mix: -16 LUFS, LRA <= 7, TP <= -2 dBTP (owner, Dec 2)
step = 60 // fps
tmp = src.rstrip('/') + f'_ov{fps}'
os.makedirs(tmp, exist_ok=True)
frames = list(range(0, 3240, step))
def text(im, s, x, y, size, alpha, anchor='la', fill=(255, 248, 230), stroke=9):
    if alpha <= 0:
        return im
    k = im.width / 1080
    f = ImageFont.truetype(FONT, int(size * k))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((x * k, y * k), s, font=f, fill=fill + (255,), stroke_width=max(1, int(stroke * k)), stroke_fill=(34, 21, 15, 255), anchor=anchor)
    if alpha < 1:
        a = lay.split()[3].point(lambda v: int(v * alpha)); lay.putalpha(a)
    return Image.alpha_composite(im, lay)
missing = [f for f in frames if not os.path.exists(os.path.join(src, f'f{f:05d}.png'))]
if missing:
    print('missing', len(missing), 'frames, first', missing[:5]); sys.exit(1)
for i, f in enumerate(frames):
    im = Image.open(os.path.join(src, f'f{f:05d}.png')).convert('RGBA')
    if f < 53:
        a = 1 - max(0, min(1, (f - 35) / 17))
        im = text(im, 'Glow Films', 80, 300, 64, a, 'lm')
    if f >= 3120:
        a = max(0, min(1, (f - 3120) / 15))
        im = text(im, END, 540, 1190, 84, a, 'mm', fill=(255, 255, 255), stroke=10)
    if draft:
        im = text(im, 'DRAFT preview, low-res', 1050, 230, 40, 0.8, 'rm', fill=(255, 255, 255), stroke=6)
    im.convert('RGB').save(os.path.join(tmp, f'o{i:05d}.png'))
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, 'o%05d.png'), '-i', MUSIC,
       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest',
       '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print('encoded', out)
