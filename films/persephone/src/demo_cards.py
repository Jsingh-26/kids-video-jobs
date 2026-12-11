"""Contact sheets for cards.py -> /mnt/project-files/myths-in-ink/persephone/kit/cards/
python3 demo_cards.py [sheet ...]   (no args: all sheets; also prints the busiest frame's render time)"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
import ink2
from ink2 import Sketch, at_time, render_items, compose, to_image
import cards as C

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/persephone/kit/cards')
os.makedirs(OUT, exist_ok=True)


def frame(sk, u=None, cam=(1.0, 960, 540), night=0.0, dyn=None):
    u = sk.end() + 0.01 if u is None else u
    its = at_time(sk.items, u)
    if dyn is not None:
        its = its + list(dyn(u))
    D, WF, R, LT = render_items(its, cam)
    return to_image(compose(D, WF, R, LT, night=night))


def _q(im):
    """palette PNG (keeps the sheets small) with the accent reds forced into the palette"""
    q = im.quantize(colors=236, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()[:236 * 3]
    paper, red, ink = np.array([241, 230, 208]), np.array([158, 27, 50]), np.array([43, 29, 20])
    for k in range(20):
        f = (k + 1) / 20
        c = paper * (1 - f) + red * f if k < 14 else red * (1 - (f - 0.7)) + ink * (f - 0.7)
        pal += [int(v) for v in c]
    P = Image.new('P', (1, 1))
    P.putpalette(pal + [0] * (768 - len(pal)))
    return im.convert('RGB').quantize(palette=P, dither=Image.Dither.NONE)


def sheet(name, tiles, cols=2, tw=960, note=None):
    th = tw * 9 // 16
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new('RGB', (cols * tw + (cols + 1) * 8, rows * (th + 30) + 8), (60, 50, 44))
    d = ImageDraw.Draw(im)
    for k, (title, img) in enumerate(tiles):
        r, c = divmod(k, cols)
        x, y = 8 + c * (tw + 8), 8 + r * (th + 30)
        im.paste(img.resize((tw, th), Image.LANCZOS), (x, y + 22))
        d.text((x + 4, y + 4), title, fill=(240, 230, 210))
    p = os.path.join(OUT, name + '.png')
    _q(im).save(p, optimize=True)
    print('wrote', p, im.size)


def full(name, img):
    p = os.path.join(OUT, name + '.png')
    _q(img).save(p, optimize=True)
    print('wrote', p)


def s_cards():
    t = []
    for num in ('I', 'V'):
        sk = Sketch(3)
        C.chapter_card(sk, num, C.CHAPTERS[num], t0=0, dur=2.5)
        t.append((f'chapter_card {num}', frame(sk)))
    sk = Sketch(4)
    C.hymn_title_card(sk, 0, 4)
    t.append(('hymn_title_card (shot 006)', frame(sk)))
    sk = Sketch(5)
    C.quote_card(sk, ['he secretly put in my mouth sweet food, a pomegranate seed,',
                      'and forced me to taste against my will'], 'Homeric Hymn to Demeter 411-413',
                 'Hugh G. Evelyn-White', 0, 4, highlight='seed')
    t.append(('quote_card, highlight seed (shot 098)', frame(sk)))
    sk = Sketch(6)
    C.quote_card(sk, ['secretly gave her sweet pomegranate seed to eat'], 'Homeric Hymn to Demeter 371-372',
                 'Hugh G. Evelyn-White', 0, 4, highlight='seed', note='seed: singular in the Greek')
    t.append(('quote_card one line + note (shot 091)', frame(sk)))
    sk = Sketch(7)
    C.quote_card(sk, ['Happy is he among men upon earth', 'who has seen these mysteries'],
                 'Homeric Hymn to Demeter 480', 'Hugh G. Evelyn-White', 0, 4)
    t.append(('quote_card two lines (shot 125)', frame(sk)))
    sheet('01_chapter_and_quote_cards', t)


def s_strip():
    t = []
    # a quote strip and captions over a stand-in picture (hills)
    for night, lift in ((0.0, 0.0), (0.7, 0.9)):
        sk = Sketch(8)
        sk.on(1)
        sk.add(C.smooth((0, 700), (400, 560), (900, 640), (1400, 520), (1920, 620)), w=5)
        sk.wash(np.vstack([C.smooth((0, 700), (400, 560), (900, 640), (1400, 520), (1920, 620)), [(1920, 1080), (0, 1080)]]),
                C.OLIVE, a=0.5)
        sk.add(C.smooth((0, 860), (600, 780), (1300, 840), (1920, 800)), w=4)
        C.quote_strip(sk, 'None other of the deathless gods is to blame, but only cloud-gathering Zeus',
                      'Hymn 77-78, tr. Evelyn-White', t0=1, dur=2.5, lift=lift)
        C.caption(sk, 'the Maiden Well, Eleusis', 110, 110, t0=1, lift=lift * 0.8)
        C.margin_note(sk, 'lines 40–340: Persephone unseen', 1300, 200, point=(1250, 300), t0=1)
        t.append((f'quote_strip + caption + margin_note, night={night}', frame(sk, night=night)))
    sk = Sketch(9)
    C.opening_title(sk, 0, lift=0.0)
    C.caption(sk, 'One manuscript. Moscow, 1777.', 1810, 990, anchor='rm', t0=0)
    C.caption(sk, 'Homeric Hymn to Demeter, lines 1–3', 110, 160, sub='tr. Hugh G. Evelyn-White, 1914', t0=0)
    t.append(('opening_title (lower left), captions', frame(sk)))
    sk = Sketch(10)
    sk.on(1)
    sk.add(C.smooth((0, 760), (500, 700), (1100, 740), (1920, 690)), w=5)
    sk.glow(C.ellpoly(1400, 760, 600, 140), a=0.5)
    C.end_card(sk, 0, 3, lift=0.95)
    t.append(('end_card over a night picture (night 0.72)', frame(sk, night=0.72)))
    sheet('02_strip_captions_titles_end', t)


def s_maps():
    t = []
    for view, road in (('greece', None), ('attica', 'red'), ('attica', 'ink'), ('sicily', None), ('west', None)):
        sk = Sketch(11)
        A = C.map_card(sk, view, 0, 5, road=road)
        img = frame(sk)
        if view == 'greece':
            # the push-in below is drawn with safe= its camera: every label stays inside the title-safe area
            ex_, ey_ = A['pts']['eleusis']
            sk = Sketch(11)
            A = C.map_card(sk, view, 0, 5, road=road, safe=[(1.0, 960, 540), (3.2, ex_ + 60, ey_ + 20)])
        if view == 'attica' and road == 'red':
            print('Sacred Way length (km):', round(A['road_km'], 1))
            full('03b_map_attica_full', img)
        if view == 'greece':
            full('03a_map_greece_full', img)
            ex, ey = A['pts']['eleusis']
            t.append(('greece push-in to Eleusis (zoom 3.2)', frame(sk, cam=(3.2, ex + 60, ey + 20))))
        t.append((f'map_card {view} road={road}', img))
    sheet('03_maps', t)


def s_diagrams():
    t = []
    sk = Sketch(12)
    C.family_tree(sk, 0, 5)
    t.append(('family_tree', frame(sk)))
    sk = Sketch(13)
    C.versions_table(sk, 0, 6, rows_revealed=4)
    t.append(('versions_table (4 rows)', frame(sk)))
    sk = Sketch(14)
    C.versions_wheel(sk, 'thirds', 0, 4, caption_='“a third part of the seasons”', ref='Hymn 398-400',
                     ghost_half=True)
    t.append(('versions_wheel thirds + ghost half', frame(sk)))
    sk = Sketch(15)
    C.versions_wheel(sk, 'halves', 0, 4, seeds=6, caption_='The familiar version: 6 seeds = 6 months')
    t.append(('versions_wheel halves + six seeds', frame(sk)))
    sk = Sketch(16)
    C.versions_wheel(sk, 'thirds', 0, 4, flowers=True, static=False, labels=False)
    t.append(('wheel ink + wheel_items turned 40 deg (dyn), flowers', frame(sk, dyn=lambda u: C.wheel_items(960, 520, 290, 'thirds', 40, L=-1))))
    sk = Sketch(17)
    C.versions_table(sk, 0, 3, rows_revealed=2)
    t.append(('versions_table rows_revealed=2', frame(sk)))
    sheet('04_tree_wheel_table', t)


def s_timeline():
    t = []
    sk = Sketch(18)
    TL = C.timeline(sk, 0, 6, marks=('hymn', 'ovid', 'claudian', 'theodosius', 'alaric', 'hawthorne', 'now'))
    C.tl_span(sk, 'hymn', 'ovid', 'about six hundred years', t0=6.2)
    for k, cx in enumerate((960, 1960, 2700, 3760)):
        t.append((f'timeline at camera x={cx}', frame(sk, cam=(1.0, cx, 540))))
    t.append(('timeline whole (zoom 0.42)', frame(sk, cam=(0.42, 2270, 540))))
    sk = Sketch(19)
    C.calendar_strip(sk, 0, 5)
    t.append(('calendar_strip whole (zoom 0.45)', frame(sk, cam=(0.45, 2000, 540))))
    t.append(('calendar_strip at Boedromion', frame(sk, cam=(1.0, 1000, 540))))
    t.append(('calendar_strip at Anthesterion', frame(sk, cam=(1.0, 2450, 540))))
    sheet('05_timeline_calendar', t)


def s_inking():
    sk = Sketch(20)
    C.chapter_card(sk, 'II', C.CHAPTERS['II'], 0, 2.5)
    t = [(f'chapter card at t={u:.2f}', frame(sk, u=u)) for u in (0.3, 0.8, 1.3, 1.8, 2.6)]
    sk = Sketch(21)
    A = C.map_card(sk, 'attica', 0, 5, road='red')
    t += [(f'attica map at t={u:.1f}', frame(sk, u=u)) for u in (0.8, 2.0, 3.0, 4.0, 5.1)]
    sheet('06_inking_steps', t, cols=5, tw=384)


def s_desk():
    t = []
    sk = Sketch(22)
    C.desk(sk, 'dark', 0, 6)
    t.append(('desk dark (opening, night 0.68)', frame(sk, night=0.68)))
    t.append(('desk dark, mid-draw t=3', frame(sk, u=3.0, night=0.68)))
    sk = Sketch(23)
    C.desk(sk, 'wide', 0, 8)
    full('07a_desk_wide_full', frame(sk))
    t.append(('desk wide', frame(sk)))
    sk = Sketch(24)
    C.desk(sk, 'tellings', 0, 5)
    t.append(('desk tellings (shot 005)', frame(sk)))
    sk = Sketch(25)
    C.desk(sk, 'top', 0, 4)
    t.append(('desk top (open picture book)', frame(sk)))
    sk = Sketch(26)
    C.desk(sk, 'balance', 0, 4)
    t.append(('desk balance (shot 084)', frame(sk)))
    sk = Sketch(27)
    C.desk(sk, 'books', 0, 5)
    t.append(('desk books', frame(sk)))
    sk = Sketch(28)
    C.desk(sk, 'scholar', 0, 5)
    t.append(('desk scholar', frame(sk)))
    sheet('07_desk_variants', t)


def s_objects():
    t = []
    sk = Sketch(29)
    seeds = C.seed_row(sk, 560, 500, n=6, gap=160, s=1.5, red_mask=[False] * 6, t0=0, dur=3)
    dyn = C.seed_dyn(seeds, [0.2 + 0.3 * k for k in range(6)], fade_at=4.0, keep=(3,))
    t.append(('seed_row + seed_dyn: all red (u=3)', frame(sk, u=3.0, dyn=dyn)))
    t.append(('seed_dyn: five faded, one red (u=6)', frame(sk, u=6.0, dyn=dyn)))
    sk = Sketch(30)
    C.pomegranate_split(sk, 960, 700, s=1.6, t0=0, dur=4)
    t.append(('pomegranate_split s=1.6 (day)', frame(sk)))
    sk = Sketch(31)
    C.roman_bust(sk, 640, 960, s=1.4, who='ovid', f=1, t0=0)
    C.roman_bust(sk, 1340, 960, s=1.4, who='cicero', f=-1, t0=0)
    t.append(('roman_bust ovid (f=1), cicero (f=-1)', frame(sk)))
    sk = Sketch(32)
    C.manuscript_leaf(sk, 560, 540, s=1.25, t0=0)
    C.papyrus_roll(sk, 1420, 420, s=1.0, tag='Metamorphoses, Book 5', t0=0)
    C.papyrus_roll(sk, 1420, 760, s=1.0, tag='Fasti, Book 4', t0=0, seed=9)
    t.append(('manuscript_leaf, papyrus_roll with tags (shot 105)', frame(sk)))
    sk = Sketch(33)
    C.picture_book_frame(sk, 0)
    t.append(('picture_book_frame (Chapter 1)', frame(sk)))
    sk = Sketch(34)
    C.book_cover(sk, 560, 520, 400, 520, ['Tanglewood', 'Tales'], style='victorian', col=WINE_, sub='Nathaniel Hawthorne',
                 t0=0)
    C.wheat_ear(sk, 1000, 960, s=1.4, ang=0.15, t0=0)
    C.ink_tag(sk, 1180, 300, 'six seeds', note='later', t0=0)
    C.ink_tag(sk, 1180, 450, 'half the year', note='later', t0=0)
    C.ink_tag(sk, 1180, 600, 'the willing bride', note='later', t0=0)
    C.moons_strip(sk, 1180, 820, n=5, gap=110, t0=0)
    t.append(('book_cover victorian, wheat_ear, ink_tags, moons', frame(sk)))
    sk = Sketch(35)
    C.hymn_ticks(sk, red=set(range(398, 402)) | {90, 305, 449}, t0=0)
    t.append(('hymn_ticks: 495 lines, a few red', frame(sk)))
    sk = Sketch(36)
    C.map_card(sk, 'west', 0, 5)
    C.map_marker(sk, 1210, 420, t0=5)
    t.append(('map west + map_marker', frame(sk)))
    sheet('08_desk_objects', t)


WINE_ = C.WINE


def timing():
    import ink2
    sk = Sketch(23)
    C.desk(sk, 'wide', 0, 8)
    sk2 = Sketch(11)
    C.map_card(sk2, 'greece', 0, 5)
    sk4 = Sketch(22)
    C.desk(sk4, 'dark', 0, 6)
    frame(sk4, night=0.68)
    t0 = time.time()
    frame(sk4, night=0.68)
    print(f'desk dark (night): {time.time() - t0:.3f} s/frame')
    sk3 = Sketch(18)
    C.timeline(sk3, 0, 6, marks=tuple(C.TL_MARKS))
    for nm, s_, kw in (('desk wide', sk, {}), ('map greece', sk2, {}), ('timeline', sk3, dict(cam=(1.0, 2600, 540)))):
        frame(s_, **kw)
        t0 = time.time()
        for _ in range(3):
            frame(s_, **kw)
        print(f'{nm}: {(time.time() - t0) / 3:.3f} s/frame, items={len(s_.items)}')


def s_round2():
    """fix round 2: the chapter card's first frame (border already there), notes in Garamond italic that step off a
    line they would sit on, the light shapes, the bust plinth names and spine lettering at reference size"""
    t = []
    sk = Sketch(5)
    C.chapter_card(sk, 'IV', C.CHAPTERS['IV'], t0=0.1, dur=1.9, border_pre=True)
    t.append(('chapter_card(border_pre=True) at its first frame (0.0 s)', frame(sk, u=0.0)))
    t.append(('... and at 0.9 s', frame(sk, u=0.9)))
    sk = Sketch(6)
    sk.on(1)
    sk.add(C.seg((200, 352), (1700, 352)), w=2.2)
    sk.add(C.seg((200, 352), (200, 470)), w=2.2)
    C.margin_note(sk, 'Ovid, Metamorphoses:', 446, 352, size=42, t0=0.5)
    C.margin_note(sk, 'knew nothing', 1300, 640, point=(1180, 560), t0=0.5)
    sk.add(C.smooth((1100, 560), (1180, 560), (1240, 540)), w=2.0)
    sk.on(2)
    C.ink_tag(sk, 300, 800, 'Metamorphoses, Book 5', note='later', t0=0.5)
    t.append(('margin_note on a line: moved clear (serif italic, >= 40); ink_tag note', frame(sk)))
    sk = Sketch(7)
    C.roman_bust(sk, 460, 1000, s=1.28, who='ovid', t0=0)
    C.roman_bust(sk, 1000, 1000, s=1.0, who='cicero', f=-1, t0=0)
    C.book_volume(sk, 1560, 1000, s=1.25, t0=0)
    t.append(('roman_bust plinth names (>= 34), book_volume spine lettering', frame(sk)))
    for shape in ('shaft', 'band', 'rect', 'oval'):
        sk = Sketch(8)
        sk.on(1)
        sk.add(C.seg((0, 760), (1920, 760)), w=3)
        C.soft_light(sk, 960, 640, 900, 520, shape=shape, a=0.85, dur=0.1)
        t.append((f'soft_light(shape={shape!r}) at night 0.7', frame(sk, night=0.7)))
    sheet('09_round2_notes_lights', t)


SHEETS = dict(round2=s_round2, cards=s_cards, strip=s_strip, maps=s_maps, diagrams=s_diagrams, timeline=s_timeline, inking=s_inking,
              desk=s_desk, objects=s_objects, timing=timing)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        SHEETS[n]()
