"""Contact sheets for wall.py (film 3, Isis and Osiris: the wall S1, the papyrus skin S9 / S11)
-> os.environ.get('KIT_OUT_DIR', '/tmp/kit/wall')
python3 demo_wall.py [sheet ...]     sheets: walls middraw figures papyrus phone tribunal duat (no args: all);
prints the render time of every frame (s/frame on one core)."""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from ink2 import Sketch, at_time, render_items, compose, to_image
import wall as Wl

OUT = os.environ.get('KIT_OUT_DIR', '/tmp/kit/wall')
os.makedirs(OUT, exist_ok=True)
TIMES = []


def frame(sk, u=None, cam=(1.0, 960, 540), dyn=None, night=0.0):
    u = sk.end() + 0.01 if u is None else u
    t = time.time()
    its = at_time(sk.items, u) + (list(dyn(u)) if dyn else [])
    D, WF, R, LT = render_items(its, cam)
    im = to_image(compose(D, WF, R, LT, night=night))
    TIMES.append(time.time() - t)
    return im


def sheet(name, tiles, cols=2, tw=960):
    th = tw * 9 // 16
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new('RGB', (cols * tw + (cols + 1) * 8, rows * (th + 30) + 8), (60, 50, 44))
    d = ImageDraw.Draw(im)
    for k, (title, img) in enumerate(tiles):
        r, c = divmod(k, cols)
        x, y = 8 + c * (tw + 8), 8 + r * (th + 30)
        im.paste(img.resize((tw, th), Image.LANCZOS), (x, y + 22))
        d.text((x + 4, y + 4), title, fill=(240, 230, 210))
    p = os.path.join(OUT, name + '.jpg')
    im.save(p, quality=85, optimize=True)
    print('wrote', p, im.size)


def walls():
    t = []
    for v in ('empty', 'king', 'kites', 'nedyt', 'trial', 'offering'):
        sk = Sketch(1)
        Wl.wall(sk, v, 0, 5)
        t.append((f"wall '{v}' (final)", frame(sk)))
    sheet('01_walls', t)


def middraw():
    t = []
    for u in (0.6, 1.6, 2.6, 3.6):
        sk = Sketch(1)
        Wl.empty_register(sk, 0, 5)
        t.append((f'empty_register at {u} s of 5', frame(sk, u)))
    sk = Sketch(2)
    Wl.wall(sk, 'trial', 0, 5)
    t.append(('trial at 2.8 s', frame(sk, 2.8)))
    sk = Sketch(2)
    Wl.wall(sk, 'kites', 0, 5)
    t.append(('kites: 2x push-in on the bier', frame(sk, cam=(2.0, 960, 800))))
    sheet('02_wall_middraw', t)


def catalogue(H=310):
    """every figure kind in a row of registers (base y 420 and 960)"""
    A = [Wl.eg_figure(150, 420, H, 1, 'human', 'atef', 'm', 'stand', beard=True, hold='crook_flail'),
         Wl.eg_figure(400, 420, H, 1, 'human', 'isis', 'f', 'adore'),
         Wl.eg_figure(640, 420, H, 1, 'set', None, 'm', 'argue'),
         Wl.eg_figure(890, 420, H, 1, 'falcon', 'double', 'm', 'staff', hold='staff'),
         Wl.eg_figure(1130, 420, H, 1, 'jackal', None, 'm', 'offer'),
         Wl.eg_figure(1370, 420, H, 1, 'ibis', None, 'm', 'write', hold='palette'),
         Wl.eg_figure(1620, 420, H, 1, 'ra', None, 'm', 'staff', hold='staff'),
         Wl.eg_figure(1820, 420, H, -1, 'human', 'nephthys', 'f', 'mourn')]
    B = [Wl.mummy(130, 960, H, 1, plinth=True),
         Wl.mummy(330, 960, H, 1, seated=True),
         Wl.eg_figure(560, 960, H, 1, 'human', 'hathor', 'f', 'stand', seat='throne'),
         Wl.eg_figure(780, 960, H, -1, 'set', None, 'm', 'bound', seat='kneel'),
         Wl.kite(1010, 800, 170, 1),
         Wl.bier(1300, 960, 330, 1), Wl.mummy(1300, 960 - 0.24 * 330 - 1, 270, 1, lying=True, crown=None),
         Wl.judge(1530, 960, 200), Wl.scale_fig(1700, 960, 240)]
    return A, B


def figures():
    t = []
    A, B = catalogue()
    sk = Sketch(3)
    Wl.wall_slab(sk, (20, 20, 1900, 1060), 0, 0.5)
    Wl.registers(sk, (20, 20, 1900, 1060), 2, 0.5, 0.3, ys=[40, 420, 960])
    Wl.sink(sk, A + B, 1.0, 4.0)
    t.append(('wall: the figure kit cut in sunk relief', frame(sk)))
    t.append(('wall: 2.2x on Set, falcon, jackal, ibis heads', frame(sk, cam=(2.2, 1000, 150))))
    sk = Sketch(4)
    Wl.papyrus_ground(sk, 10, 1910, 20, 1060, 0, 0.8)
    Wl.paint(sk, A + B, 1.0, 4.0)
    t.append(('papyrus: the figure kit painted flat', frame(sk)))
    t.append(('papyrus: 2.2x on the heads', frame(sk, cam=(2.2, 1000, 150))))
    t.append(('papyrus: mid-draw 2.4 s', frame(sk, 2.4)))
    t.append(('papyrus: 2x lower row (mummy, kite, bier, judge, scale)', frame(sk, cam=(1.9, 1200, 820))))
    sheet('03_figures', t)


def phone():
    """PHONE TEST: the kit at 1/4 scale (animal heads ~48 px high at full size -> 12 px here)"""
    A, B = catalogue()
    tiles = []
    for nm, draw in (('wall', lambda sk: (Wl.wall_slab(sk, (20, 20, 1900, 1060), 0, 0.5), Wl.sink(sk, A + B, 1, 3))),
                     ('papyrus', lambda sk: (Wl.papyrus_ground(sk, 10, 1910, 20, 1060, 0, 0.8),
                                             Wl.paint(sk, A + B, 1, 3)))):
        sk = Sketch(5)
        draw(sk)
        im = frame(sk).resize((480, 270), Image.LANCZOS)
        tiles.append(im)
    for v in ('empty', 'trial'):
        sk = Sketch(1)
        Wl.wall(sk, v, 0, 5)
        tiles.append(frame(sk).resize((480, 270), Image.LANCZOS))
    sk = Sketch(1)
    an = Wl.tribunal(sk, 'bench', 0, 6)
    tiles.append(frame(sk, cam=(1.0, an['cam_path'][2][0], 540)).resize((480, 270), Image.LANCZOS))
    sk = Sketch(1)
    an = Wl.duat(sk, 'hall', 0, 6)
    tiles.append(frame(sk, cam=(1.0, an['scale'][0], 560)).resize((480, 270), Image.LANCZOS))
    S = Image.new('RGB', (2 * 480 + 24, 3 * 300 + 8), (60, 50, 44))
    for k, im in enumerate(tiles):
        S.paste(im, (8 + (k % 2) * 488, 8 + (k // 2) * 300))
    p = os.path.join(OUT, '04_phone_test.jpg')
    S.save(p, quality=85)
    print('wrote', p)


def tribunal():
    t = []
    sk = Sketch(1)
    an = Wl.tribunal(sk, 'bench', 0, 6)
    t.append(('tribunal bench, whole strip (zoom 0.55)', frame(sk, cam=(0.55, 1700, 540))))
    t.append(('mid-draw 2.5 s', frame(sk, 2.5, cam=(0.55, 1700, 540))))
    t.append(('1:1 the bench of nine', frame(sk, cam=(1.0, an['cam_path'][1][0], 540))))
    t.append(('1:1 Ra and the litigants', frame(sk, cam=(1.0, an['cam_path'][3][0], 540))))
    sk = Sketch(1)
    an = Wl.tribunal(sk, 'bench', 0, 6, litigants=False)
    B = an['builders']
    dyn = lambda u: (Wl.puppet(B['horus'], 20, 'argue+nod', 0.0, 1.4)(u) + Wl.puppet(B['set'], 30, 'argue+lean', 0.3,
                     1.2)(u) + Wl.puppet(B['isis'], 40, 'walk', 0.0, 1.0, amp=60)(u)
                     + Wl.puppet(B['god3'], 50, 'rise', 0.0, 2.0)(u) + Wl.puppet(B['thoth'], 60, 'turn', 1.0)(u))
    cx = an['cam_path'][3][0]
    for u in (6.3, 6.8, 7.6):
        t.append((f'puppets (argue+nod, argue+lean, walk, rise, turn) u={u}', frame(sk, u, cam=(0.8, cx - 300, 540),
                                                                                 dyn=lambda q: dyn(q - 6.0))))
    sk = Sketch(2)
    an = Wl.tribunal(sk, 'island', 0, 6)
    t.append(('island and ferry, whole (zoom 0.55)', frame(sk, cam=(0.55, 1700, 540))))
    t.append(('1:1 the ferry', frame(sk, cam=(1.0, an['cam_path'][0][0] + 200, 540))))
    t.append(('1:1 the island pavilion', frame(sk, cam=(1.0, an['cam_path'][2][0], 540))))
    sheet('05_tribunal', t)


def duat():
    t = []
    sk = Sketch(1)
    an = Wl.duat(sk, 'hall', 0, 6)
    t.append(('duat hall, whole (zoom 0.52)', frame(sk, cam=(0.52, 1800, 540))))
    t.append(('mid-draw 3.0 s', frame(sk, 3.0, cam=(0.52, 1800, 540))))
    t.append(('1:1 Horus leads Ani', frame(sk, cam=(1.0, 900, 560))))
    t.append(('1:1 the scale, Anubis, Thoth', frame(sk, cam=(1.0, an['scale'][0] + 100, 560))))
    t.append(('1:1 the kiosk throne', frame(sk, cam=(1.0, an['kiosk'][0], 560))))
    sk = Sketch(2)
    an = Wl.duat(sk, 'judges', 0, 5, y0=390)
    for u in (1.8, 3.2, 5.1):
        t.append((f"variant 'judges' at {u} s (inking left to right)", frame(sk, u, cam=(0.52, 1800, 540))))
    sk = Sketch(3)
    an = Wl.duat(sk, 'throne', 0, 5, width=1900, x0=10)
    t.append(("variant 'throne'", frame(sk)))
    sheet('06_duat', t)


ALL = dict(walls=walls, middraw=middraw, figures=figures, phone=phone, tribunal=tribunal, duat=duat)
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL):
        ALL[k]()
    if TIMES:
        print(f'{len(TIMES)} frames: mean {np.mean(TIMES):.2f} s, max {max(TIMES):.2f} s per frame (one core)')
