"""Contact sheets for cards.py (film 2, Ragnarok) -> /mnt/project-files/myths-in-ink/ragnarok/kit/cards/
python3 demo_cards.py [sheet ...]   (no args: all sheets; also prints the busiest frame's render time)"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import cards as C
from pal import UMBERW, STONE, OLIVE

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/ragnarok/kit/cards')
os.makedirs(OUT, exist_ok=True)


def frame(sk, u=None, cam=(1.0, 960, 540), night=0.0):
    u = sk.end() + 0.01 if u is None else u
    D, WF, R, LT = render_items(at_time(sk.items, u), cam)
    return to_image(compose(D, WF, R, LT, night=night))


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
    im.save(p, quality=86, optimize=True)
    print('wrote', p, im.size)


def backdrop(sk, seed=1):
    """a stand-in picture (hills and a mound) under strips and overlays"""
    rng = np.random.default_rng(seed)
    sk.on(0)
    sk.wash(np.array([(0, 640), (1920, 600), (1920, 1080), (0, 1080)], float), OLIVE, a=0.45)
    sk.add(ink2.smooth((-20, 660), (400, 600), (900, 640), (1400, 590), (1940, 620)), w=4)
    sk.add(ink2.smooth((500, 760), (760, 640), (1040, 650), (1300, 770)), w=3.4)
    sk.wash(np.array([(500, 760), (760, 640), (1040, 650), (1300, 770)], float), UMBERW, a=0.4)
    for k in range(30):
        x = rng.uniform(0, 1900)
        sk.add(ink2.seg((x, 700 + rng.uniform(0, 300)), (x + 40, 700 + rng.uniform(0, 300))), w=1.2, a=0.4)
    sk.on(10)


def s01():
    t = []
    for num in ('I', 'VI'):
        sk = Sketch(3)
        C.chapter_card(sk, num, C.CHAPTERS[num], t0=0, dur=2.8)
        t.append((f'chapter_card {num}', frame(sk)))
    sk = Sketch(4)
    C.chapter_card(sk, 'II', C.CHAPTERS['II'], t0=0, dur=2.8)
    t.append(('chapter_card II at 0.9 s: band inking in from the knot', frame(sk, 0.9)))
    for shot in ('016', '046', '095', '133', '140'):
        sk = Sketch(5)
        C.quote_from_plan(sk, shot, 0, 4)
        t.append((f'quote_card shot {shot}', frame(sk)))
    sheet('01_chapter_and_quote_cards', t)


def s02():
    t = []
    sk = Sketch(6)
    backdrop(sk)
    C.quote_from_plan(sk, '018', 0, 3)
    t.append(('quote_strip shot 018 over a picture (night 0.6, lift)', frame(sk, night=0.0)))
    sk = Sketch(6)
    backdrop(sk)
    C.quote_from_plan(sk, '036', 0, 3, lift=0.8)
    t.append(('quote_strip shot 036, two lines, night 0.65 lift 0.8', frame(sk, night=0.65)))
    sk = Sketch(7)
    r = C.quote_from_plan(sk, '068', 0, 4)
    t.append(('refrain_strip shot 068 (line)', frame(sk)))
    t.append(('refrain_strip shot 068: camera slid right onto the ghosts', frame(sk, cam=(1.0, r['xs'][1] + 300, 540))))
    sk = Sketch(8)
    backdrop(sk)
    r = C.quote_from_plan(sk, '153', 0, 4)
    t.append(('refrain_strip shot 153 (the allowed Old Norse refrain)', frame(sk)))
    sk = Sketch(9)
    backdrop(sk)
    C.opening_title(sk, 0, lift=0.7)
    t.append(('opening_title (shot 004), night 0.7', frame(sk, night=0.7)))
    sk = Sketch(10)
    backdrop(sk)
    C.end_card(sk, 0, 3, lift=0.85)
    t.append(('end_card over the last picture, night 0.7 (right below: YouTube element)', frame(sk, night=0.7)))
    sk = Sketch(11)
    C.runestone_band(sk, C.CARD_RECT, 0, 1.6)
    t.append(('the knot, close (zoom 4)', frame(sk, cam=(4.0, 200, 900))))
    sheet('02_strips_titles_end', t)


def s03():
    t = []
    sk = Sketch(12)
    C.map_card(sk, 'natl', 0, 5, labels=('iceland', 'norway', 'atlantic', 'northsea'), ring='iceland',
               dots=('iceland',), note='written in Iceland, 13th century')
    t.append(('map natl, shot 008 (Iceland ringed)', frame(sk)))
    sk = Sketch(12)
    m = C.map_card(sk, 'natl', 0, 5, ring='iceland', dots=('iceland',), safe=[(1, 960, 540), (2.4, 600, 330)])
    ix, iy = m['pts']['iceland']
    t.append(('natl push-in to Iceland (zoom 2.4)', frame(sk, cam=(2.4, ix + 40, iy + 30))))
    sk = Sketch(13)
    C.map_card(sk, 'natl', 0, 5, dots=('iceland', 'denmark'))
    t.append(('map natl, shot 114 (all labels, dots Iceland + Denmark)', frame(sk)))
    sk = Sketch(14)
    C.map_card(sk, 'natl', 0, 5, tracks=True, crosses=True, labels=('iceland', 'norway', 'britain', 'ireland',
               'denmark'), note='c. 900–1000: heathen and Christian neighbours')
    t.append(('map natl, shot 146 (tracks, crosses)', frame(sk)))
    sk = Sketch(15)
    C.map_card(sk, 'british', 0, 5)
    t.append(('map british (shot 115 start)', frame(sk)))
    sk = Sketch(16)
    m = C.map_card(sk, 'irish', 0, 5)
    t.append(('map irish (shot 115)', frame(sk)))
    sheet('03_maps', t)


def s04():
    t = []
    sk = Sketch(17)
    C.family_tree(sk, 'loki', 0, 4)
    t.append(('family_tree loki (shot 069)', frame(sk)))
    sk = Sketch(18)
    backdrop(sk)
    C.family_tree(sk, 'baldr', 0, 2, lift=0.8)
    t.append(('family_tree baldr, caption form over a night picture (shot 012)', frame(sk, night=0.65)))
    sk = Sketch(19)
    C.duels_card(sk, 0, 4, n=3)
    t.append(('duels_card, three pairs so far', frame(sk)))
    sk = Sketch(19)
    C.duels_card(sk, 0, 4, n=5, vidar=True)
    t.append(('duels_card, five pairs + Vidar', frame(sk)))
    sk = Sketch(20)
    C.timeline(sk, 'tally', 0, 4)
    t.append(('timeline tally (shot 058)', frame(sk)))
    sk = Sketch(21)
    C.versions_table(sk, 'steers', 0, 4)
    t.append(('versions steers (shot 076)', frame(sk)))
    sheet('04_tree_duels_tally', t)


def s05():
    t = []
    sk = Sketch(22)
    r = C.timeline(sk, 'story', 0, 6)
    for k, cx in enumerate((900, 2140, 3380)):
        t.append((f'story timeline, camera at x={cx}', frame(sk, cam=(1.0, cx, 540))))
    t.append(('story timeline whole (zoom 0.45)', frame(sk, cam=(0.45, 2300, 540))))
    sk = Sketch(23)
    C.timeline(sk, 'history', 0, 6, marks=tuple(C.TL_MARKS))
    C.tl_span(sk, 'iceland', 'snorri', 'more than two centuries', t0=6.2)
    t.append(('history timeline whole (zoom 0.6): all marks', frame(sk, cam=(0.6, 1700, 560))))
    t.append(('history, camera at x=1150 (536 break, Gosforth, 1000)', frame(sk, cam=(1.0, 1150, 540))))
    sk = Sketch(24)
    C.timeline(sk, 'history', 0, 4, marks=('gosforth', 'snorri'))
    C.tl_span(sk, 'gosforth', 'snorri', 'some three centuries', t0=4.2)
    t.append(('history, shot 123: Gosforth .. Snorri', frame(sk, cam=(1.0, 1650, 540))))
    t.append(('history, camera at x=2600 (books)', frame(sk, cam=(1.0, 2600, 540))))
    sheet('05_timelines', t)


def s06():
    t = []
    for kind in ('wolf_sun', 'snorri', 'mighty', 'rebirth'):
        sk = Sketch(25)
        C.versions_table(sk, kind, 0, 5)
        t.append((f'versions_table {kind}', frame(sk)))
    sheet('06_versions', t)


SHEETS = dict(s01=s01, s02=s02, s03=s03, s04=s04, s05=s05, s06=s06)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        SHEETS[n]()
    if not sys.argv[1:] or 'time' in names:
        sk = Sketch(14)
        C.map_card(sk, 'natl', 0, 5, tracks=True, crosses=True)
        its = at_time(sk.items, 6.0)
        t0 = time.time()
        D, WF, R, LT = render_items(its, (1.0, 960, 540))
        compose(D, WF, R, LT)
        print('busiest card frame (natl map, tracks): %.2f s, %d items' % (time.time() - t0, len(its)))
