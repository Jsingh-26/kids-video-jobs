"""Contact sheets for stone.py (film 2, Ragnarok: the carved-stone device, set S13)
-> /mnt/project-files/myths-in-ink/ragnarok/kit/stone/
python3 demo_stone.py [sheet ...]   (no args: all sheets, and the busiest frame's render time)"""
import os, sys, time
from ink2 import Sketch, at_time, render_items, compose
import stone as S
from demo_cards import frame, sheet as _sheet
import demo_cards

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/ragnarok/kit/stone')
os.makedirs(OUT, exist_ok=True)


def sheet(name, tiles, cols=2):
    demo_cards.OUT = OUT
    _sheet(name, tiles, cols)


def s01():
    t = []
    sk = Sketch(1)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4)
    t.append(('giants_hall (shot 036 start)', frame(sk)))
    sk = Sketch(1)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4, surrender=True)
    t.append(('giants_hall surrender=True (shot 036)', frame(sk)))
    sk = Sketch(2)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4, stake=True)
    t.append(('giants_hall stake=True (shot 111)', frame(sk)))
    sk = Sketch(3)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4, leaf=True)
    t.append(('giants_hall leaf=True (shot 145)', frame(sk)))
    sk = Sketch(4)
    S.iron_wood(sk, 960, 540, 1.3, 0, 4)
    t.append(('iron_wood (shot 066)', frame(sk)))
    sk = Sketch(5)
    S.saxo_panel(sk, 960, 540, 1.3, 0, 4)
    t.append(("saxo_panel (shot 113)", frame(sk)))
    sheet('01_tellings', t)


def s02():
    t = []
    sk = Sketch(6)
    S.three_narrators(sk, 960, 540, 1.1, 0, 5)
    t.append(('three_narrators (shot 055), camera zoom 0.62', frame(sk, cam=(0.62, 960, 540))))
    for k in range(3):
        sk = Sketch(7 + k)
        S.narrator_panel(sk, k, 960, 540, 1.3, 0, 3)
        t.append((f'narrator_panel {k}', frame(sk)))
    sk = Sketch(10)
    S.vidar_panel(sk, 960, 540, 1.1, 0, 4)
    t.append(('vidar_panel (shot 099)', frame(sk)))
    sk = Sketch(11)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4, stake=True)
    S.PALE[0] = 0.5
    sk2 = Sketch(11)
    S.giants_hall(sk2, 960, 540, 1.3, 0, 4)
    S.PALE[0] = 1.0
    t.append(('pale inset (PALE = 0.5), shots 097 / 154', frame(sk2)))
    sheet('02_narrators_vidar', t)


def s03():
    t = []
    sk = Sketch(12)
    S.gosforth_cross(sk, 900, 1000, 1.0, 0, 5)
    t.append(('gosforth_cross west face, scale figure (shot 116)', frame(sk)))
    sk = Sketch(13)
    S.gosforth_cross(sk, 900, 1000, 1.0, 0, 5, face='east')
    t.append(('gosforth_cross east face (shot 147)', frame(sk)))
    sk = Sketch(12)
    r = S.gosforth_cross(sk, 900, 1000, 1.0, 0, 5)
    hx, hy = r['head']
    t.append(('cross head, zoom 3', frame(sk, cam=(3.0, hx, hy + 60))))
    t.append(('shaft, zoom 2.2 (panels in miniature)', frame(sk, cam=(2.2, hx, hy + 330))))
    sheet('03_gosforth_cross', t)


def s04():
    t = []
    for nm in ('loki', 'heimdall', 'vidar', 'crucifixion'):
        sk = Sketch(14)
        S.gosforth_panel(sk, nm, 960, 540, 1.1, 0, 4)
        t.append((f'gosforth_panel {nm} (shots 117-119)', frame(sk)))
    sk = Sketch(15)
    S.kirk_andreas(sk, 'A', 960, 540, 1.05, 0, 4)
    t.append(('kirk_andreas face A (shot 120)', frame(sk)))
    sk = Sketch(16)
    S.kirk_andreas(sk, 'B', 960, 540, 1.05, 0, 4)
    t.append(('kirk_andreas face B (shot 121)', frame(sk)))
    sheet('04_panels_andreas', t)


def s05():
    t = []
    sk = Sketch(17)
    S.four_panels(sk, 960, 500, 0.62, 0, 5)
    t.append(('four_panels (shot 122)', frame(sk)))
    sk = Sketch(18)
    S.giants_hall(sk, 960, 540, 1.3, 0, 4)
    t.append(('giants_hall at 1.6 s (carving inking)', frame(sk, 1.6)))
    sheet('05_row_and_timing', t)


SHEETS = dict(s01=s01, s02=s02, s03=s03, s04=s04, s05=s05)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        if n in SHEETS:
            SHEETS[n]()
    if not sys.argv[1:] or 'time' in names:
        sk = Sketch(17)
        S.four_panels(sk, 960, 500, 0.62, 0, 5)
        its = at_time(sk.items, 6.0)
        t0 = time.time()
        D, WF, R, LT = render_items(its, (1.0, 960, 540))
        compose(D, WF, R, LT)
        print('busiest stone frame (four_panels): %.2f s, %d items' % (time.time() - t0, len(its)))
