"""Contact sheets for cards_eg.py (film 3, Isis and Osiris) -> $KIT_OUT_DIR (default /tmp/kit/cards_eg)
python3 demo_cards_eg.py [sheet ...]   (no args: all sheets; prints layout issues and the busiest frames' render time)"""
import os, sys, time
import numpy as np
OUT = os.environ.get('KIT_OUT_DIR', '/tmp/kit/cards_eg')
os.environ['KIT_OUT_DIR'] = OUT          # demo_cards makes its OUT at import
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import demo_cards as D
import cards_eg as E
from pal import OLIVE, UMBERW

os.makedirs(OUT, exist_ok=True)
D.OUT = OUT
TIMES = []


def frame(sk, u=None, cam=(1.0, 960, 540), name=''):
    u = sk.end() + 0.01 if u is None else u
    its = at_time(sk.items, u)
    t0 = time.time()
    R = render_items(its, cam)
    img = compose(*R, night=0.0)
    TIMES.append((time.time() - t0, len(its), name))
    return to_image(img)


def check(name, sk, tag=False):
    iss = E.layout_issues(sk, tag=tag)
    for s in iss:
        print('  LAYOUT', name, s)


def sheet(name, tiles, cols=2):
    D.sheet(name, tiles, cols=cols)


def mids(tiles, name, sk, us):
    for u in us:
        tiles.append((f'{name} at {u:.1f} s', frame(sk, u, name=name)))


def s01():
    t = []
    for num in ('I', 'III', 'V'):
        sk = Sketch(3)
        E.chapter_card(sk, num, E.CHAPTERS[num], t0=0, dur=2.8)
        check('chapter ' + num, sk)
        t.append((f'chapter_card {num}', frame(sk, name='chapter')))
    sk = Sketch(4)
    E.chapter_card(sk, 'II', E.CHAPTERS['II'], t0=0, dur=2.8)
    mids(t, 'chapter II', sk, (0.4, 1.0, 1.9))
    sk = Sketch(4)
    E.chapter_card(sk, 'VI', E.CHAPTERS['VI'], t0=0.1, dur=1.9, border_pre=True)
    mids(t, 'chapter VI border_pre', sk, (0.05, 1.0))
    sheet('01_chapters', t)


def s02():
    t = []
    for key in ('Q1', 'Q2', 'Q14', 'Q19', 'Q24', 'Q26'):
        sk = Sketch(5)
        E.quote_from_key(sk, key, 0, 4.0, highlight='drowned' if key == 'Q18' else None)
        check('quote ' + key, sk)
        t.append((f'quote_card {key}', frame(sk, name='quote')))
    sk = Sketch(5)
    E.quote_from_key(sk, 'Q18', 0, 4.0, highlight='drowned')
    mids(t, 'quote Q18 (highlight)', sk, (1.0, 2.2, 4.1))
    sheet('02_quotes', t)


def s03():
    t = []
    for k in E.TAGS:
        sk = Sketch(6)
        D.backdrop(sk)
        r = E.ink_tag(sk, k, t0=0.5)
        check('tag ' + k, sk, tag=True)
        t.append((f'ink_tag {k} (size {r["size"]}, w {r["box"][2] - r["box"][0]:.0f})', frame(sk, name='tag')))
    sk = Sketch(6)
    D.backdrop(sk)
    E.ink_tag(sk, 'CB', t0=0.5)
    t.append(('ink_tag CB at 0.55 s (mid: whole, fading in)', frame(sk, 0.56, name='tag')))
    sk = Sketch(6)
    D.backdrop(sk)
    E.ink_tag(sk, 'PT', t0=0.2)
    E.score_strip(sk, 0.3, 2.0, n=7, note=True)
    check('tag+score', sk, tag=True)
    t.append(('ink_tag PT + score_strip n=7, note', frame(sk, name='score')))
    sk = Sketch(6)
    D.backdrop(sk)
    E.score_strip(sk, 0.0, 1.0, n=0)
    for k in range(3):
        E.score_add(sk, k, 1.2 + k * 0.5)
    mids(t, 'score_strip then score_add x3', sk, (1.0, 1.8, 3.0))
    sheet('03_tag_score', t)


def s04():
    t = []
    sk = Sketch(7)
    r = E.map_card(sk, 'egypt', 0, 5.0)
    check('map egypt', sk)
    t.append(('map egypt', frame(sk, name='map egypt')))
    mids(t, 'map egypt', sk, (1.2, 2.6))
    sk = Sketch(7)
    E.map_card(sk, 'egypt', 0, 5.0, marks=14, marks_t0=5.2, marks_dur=2.0)
    t.append(('map egypt + fourteen marks (mid)', frame(sk, 6.1, name='map egypt marks')))
    t.append(('map egypt + fourteen marks', frame(sk, name='map egypt marks')))
    sk = Sketch(8)
    E.map_card(sk, 'emed', 0, 5.0)
    check('map emed', sk)
    t.append(('map emed', frame(sk, name='map emed')))
    sk = Sketch(8)
    E.map_card(sk, 'emed', 0, 5.0, drift=True, drift_t0=5.2, drift_dur=2.5)
    t.append(('map emed drift (mid)', frame(sk, 6.4, name='map emed drift')))
    t.append(('map emed drift', frame(sk, name='map emed drift')))
    sk = Sketch(8)
    E.map_card(sk, 'emed', 0, 5.0, marks=14)
    t.append(('map emed marks=14', frame(sk, name='map emed marks')))
    t.append(('map emed zoom 2.2 on the Delta', frame(sk, cam=(2.2, 870, 640), name='map zoom')))
    sheet('04_maps', t)


def s05():
    t = []
    sk = Sketch(9)
    r = E.timeline(sk, 'history', 0, 8.0)
    check('history', sk)
    for cx in (700, 1700, 2900):
        t.append((f'history timeline, camera x={cx}', frame(sk, cam=(1.0, cx, 540), name='history')))
    t.append(('history whole (zoom 0.5)', frame(sk, cam=(0.5, 1960, 540), name='history')))
    t.append(('history mid 3.5 s (zoom 0.5)', frame(sk, 3.5, cam=(0.5, 1960, 540), name='history')))
    sk = Sketch(9)
    E.timeline(sk, 'story', 0, 5.0)
    check('story', sk)
    t.append(('story timeline', frame(sk, name='story')))
    mids(t, 'story', sk, (2.0,))
    sk = Sketch(10)
    E.family_tree(sk, 0, 5.0)
    check('tree', sk)
    t.append(('family_tree', frame(sk, name='tree')))
    mids(t, 'family_tree', sk, (1.5, 3.0))
    sheet('05_timelines_tree', t)


def s06():
    t = []
    for kind in ('death', 'pieces', 'eye', 'leftout'):
        sk = Sketch(11)
        E.versions_table(sk, kind, 0, 5.0)
        check('table ' + kind, sk)
        t.append((f'versions_table {kind}', frame(sk, name='table')))
    sk = Sketch(11)
    E.versions_table(sk, 'death', 0, 2.0, row_times=[2.5, 5.0, 8.0])
    mids(t, 'table death row_times 2.5/5/8', sk, (3.0, 6.0))
    sk = Sketch(11)
    E.versions_table(sk, 'pieces', 0, 5.0, rows_revealed=1)
    t.append(('versions_table pieces rows_revealed=1', frame(sk, name='table')))
    sk = Sketch(12)
    E.word_card(sk, 0, 3.0)
    check('word', sk)
    t.append(('word_card', frame(sk, name='word')))
    mids(t, 'word_card', sk, (1.2,))
    sk = Sketch(12)
    E.crosslink_card(sk, 0, 3.0)
    check('crosslink', sk)
    t.append(('crosslink_card', frame(sk, name='crosslink')))
    sk = Sketch(12)
    E.lotus_border(sk, t0=0, dur=1.6)
    t.append(('lotus_border at 0.3 s', frame(sk, 0.3, name='border')))
    t.append(('lotus_border bud (zoom 4)', frame(sk, cam=(4.0, 200, 930), name='border')))
    sheet('06_tables_words', t)


SHEETS = dict(chapters=s01, quotes=s02, tags=s03, maps=s04, timelines=s05, tables=s06)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        SHEETS[n]()
    TIMES.sort(reverse=True)
    print('busiest frames (render_items + compose, one core):')
    for dt, n, nm in TIMES[:6]:
        print('  %.2f s  %5d items  %s' % (dt, n, nm))
