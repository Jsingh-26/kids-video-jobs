"""Contact sheets for props_eg.py (film 3: beasts, birds, boats and props, design.md 5b).

    python3 demo_props_eg.py [sheet ...]     (no args: all; names: birds beasts chest tree boats signs props motion)

Every item on a sheet starts inking at t=0 and is complete at t=2 s (t0=0, dur=2), so each sheet XX_name.jpg (final
state) has a companion XX_name_mid.jpg showing the same sheet at 0.5 s, 1.0 s and 1.5 s and done. 09_phone.jpg is
the PHONE TEST: the figure and prop sheets at 1/4 scale. Writes JPEG (q 85) to KIT_OUT_DIR (default
/tmp/kit/props_eg) and prints the render time of every frame."""
import os
import sys
import time
import numpy as np
from PIL import Image, ImageDraw
import props_eg as P
from ink2 import Sketch, at_time, render_items, compose, to_image, seg, wave
from pal import SEA

OUT = os.environ.get('KIT_OUT_DIR', '/tmp/kit/props_eg')
T0, DUR = 0.0, 2.0
TIMES = []


def frame(items, dyn=(), night=0.0):
    t = time.time()
    D, WF, R, LT = render_items(list(items) + list(dyn), (1.0, 960, 540))
    im = to_image(compose(D, WF, R, LT, night=night))
    TIMES.append(time.time() - t)
    return im


def save(im, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    im.save(p, quality=85)
    print('wrote', p, '%.2f s/frame (last)' % TIMES[-1])


def finish(sk, name, dyn=()):
    """final sheet + the mid-draw companion"""
    full = frame(at_time(sk.items, 1e9), dyn)
    save(full, name + '.jpg')
    tiles = []
    for u in (0.5, 1.0, 1.5):
        im = frame(at_time(sk.items, u), dyn).resize((960, 540))
        ImageDraw.Draw(im).text((10, 522), 't = %.1f s of 2.0' % u, fill=(160, 0, 0))
        tiles.append(im)
    tiles.append(full.resize((960, 540)))
    sheet = Image.new('RGB', (1920, 1080))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 2) * 960, (i // 2) * 540))
    save(sheet, name + '_mid.jpg')
    return full


def title(sk, text):
    sk.on(990)
    sk.at(0)
    sk.text(text, 40, 36, size=28, font='serif_b', anchor='lm', dur=0.1)


def label(sk, text, x, y, size=19):
    sk.on(990)
    sk.at(0)
    sk.text(text, x, y, size=size, font='serif_i', anchor='mm', dur=0.1)


def ground(sk, x0, x1, y, layer=1):
    sk.on(layer)
    sk.at(0)
    sk.add(np.stack([np.linspace(x0, x1, 30), y + 1 + np.random.default_rng(int(x0)).normal(0, 0.7, 30)], 1),
           w=1.4, a=0.6, dur=0.3)


def water(sk, x0, x1, y, layer=1):
    sk.on(layer)
    sk.at(0)
    sk.add(wave(x0, x1, y + 2, 2.0, 90), w=1.3, a=0.6, dur=0.3)
    sk.add(wave(x0 + 30, x1 - 30, y + 14, 1.5, 70, 1.0), w=1.0, a=0.4, dur=0.3)


K = dict(t0=T0, dur=DUR)


# ------------------------------------------------------------------ sheets
def sheet_birds():
    sk = Sketch(3)
    title(sk, 'Props 1: the kite (Isis / Nephthys): fly beat, hover with wings fanned, perched; the swallow (forked tail)')
    for i, ph in enumerate((0.0, 0.25, 0.5, 0.75)):
        x = 250 + 470 * i
        P.kite(sk, x, 230, 0.95, layer=20 + 10 * i, pose='fly', flap=ph, **K)
        label(sk, "kite(pose='fly', flap=%.2f)" % ph, x, 400)
    P.kite(sk, 420, 700, 1.25, layer=80, pose='hover', **K)
    label(sk, "kite(pose='hover')", 420, 930)
    sk.on(5).at(0)
    sk.add(np.array([(860, 840), (1180, 832)]), w=5, dur=0.3)
    sk.add(np.array([(1180, 832), (1240, 800)]), w=3, dur=0.2)
    P.kite(sk, 1010, 836, 1.25, layer=90, pose='perch', **K)
    label(sk, "kite(pose='perch') on a branch", 1030, 930)
    for i in range(3):
        P.swallow(sk, 1440 + 150 * i, 720 - 40 * i, 1.1, layer=100 + 10 * i, flap=i / 3, **K)
    label(sk, 'swallow(flap=0, .33, .67)', 1600, 930)
    return finish(sk, '01_birds')


def sheet_beasts():
    sk = Sketch(3)
    title(sk, 'Props 2: hippopotamus (in the river, submerging, standing), crocodile, Ammit (papyrus skin), three Nile fish, scorpion')
    water(sk, 80, 620, 330)
    P.hippo(sk, 330, 330, 0.8, layer=20, **K)
    label(sk, 'hippo(water=True)', 330, 400)
    water(sk, 680, 1180, 330)
    P.hippo(sk, 900, 330, 0.8, layer=30, sink=0.55, **K)
    label(sk, 'hippo(sink=0.55)', 900, 400)
    ground(sk, 1300, 1800, 330)
    P.hippo(sk, 1530, 330, 0.75, layer=40, water=False, **K)
    label(sk, 'hippo(water=False)  (Set as hippo)', 1530, 400)
    water(sk, 80, 700, 560)
    P.crocodile(sk, 400, 560, 0.75, layer=50, **K)
    label(sk, 'crocodile(water=True)', 400, 620)
    ground(sk, 760, 1180, 560)
    P.crocodile(sk, 980, 560, 0.62, layer=60, water=False, **K)
    label(sk, 'crocodile(water=False)', 980, 620)
    P.scorpion(sk, 1500, 520, 1.3, layer=70, **K)
    label(sk, 'scorpion', 1500, 620)
    P.ammit(sk, 300, 1000, 1.0, layer=80, **K)
    label(sk, 'ammit  (seated on the baseline)', 300, 1040)
    P.fish_row(sk, 1180, 850, 0.95, layer=90, labels=True, **K)
    label(sk, 'fish_row(labels=True)', 1180, 1000)
    return finish(sk, '02_beasts')


def sheet_chest():
    sk = Sketch(3)
    title(sk, "Props 3: THE CHEST (man-length, coffin-tapered, ornamented lid): open, closing, closed, sealed with lead, floating on the one blue line, opened")
    st = [('open', None, None), ('closing', 0.35, None), ('closed', None, None), ('sealed', None, None),
          ('floating', None, None), ('opened', None, 'linen')]
    for i, (s_, l, c) in enumerate(st):
        r, k = divmod(i, 3)
        x, y = 330 + 620 * k, 440 + 470 * r
        if s_ != 'floating':
            ground(sk, x - 260, x + 300, y)
        P.chest(sk, x, y, 1.0, layer=20 + 10 * i, state=s_, lid=l, contents=c, **K)
        label(sk, "chest(state='%s'%s)" % (s_, ', lid=%.2f' % l if l is not None else ''), x + 30, y + 50)
    return finish(sk, '03_chest')


def sheet_tree():
    sk = Sketch(3)
    title(sk, 'Props 4: the tree and the pillar at Byblos: bush over the washed-up chest > great trunk (cutaway) > dressed pillar in the hall > wrapped in linen')
    for i, stg in enumerate(('bush', 'trunk', 'pillar', 'wrapped')):
        x = 250 + 475 * i
        P.tree_pillar(sk, stg, x, 1010, 0.72 if stg != 'bush' else 1.0, layer=20 + 10 * i, **K)
        label(sk, "tree_pillar('%s')" % stg, x, 1050)
    return finish(sk, '04_tree')


def sheet_boats():
    sk = Sketch(3)
    title(sk, "Props 5: boats: papyrus skiff, sea-going ship, Ra's sun boat (prow for Set, serpent line), ferry, the two 'stone' boats (one sinking)")
    water(sk, 80, 620, 260)
    P.skiff(sk, 340, 260, 1.0, layer=20, **K)
    label(sk, 'skiff  (seat, stand anchors)', 340, 320)
    water(sk, 900, 1840, 470)
    P.ship(sk, 1340, 470, 0.85, layer=30, **K)
    label(sk, 'ship(sail=1)', 1340, 530)
    A = P.sun_boat(sk, 380, 640, 0.85, layer=40, **K)
    sk.on(995).at(0)
    for k in ('prow', 'spear_tip'):
        sk.add(np.array([(A[k][0] - 6, A[k][1]), (A[k][0] + 6, A[k][1])]), w=2, dur=0.1)
        sk.add(np.array([(A[k][0], A[k][1] - 6), (A[k][0], A[k][1] + 6)]), w=2, dur=0.1)
    label(sk, 'sun_boat  (+ marks: prow, spear_tip)', 380, 760)
    water(sk, 1000, 1700, 740)
    P.ferry(sk, 1340, 740, 0.9, layer=50, **K)
    label(sk, 'ferry', 1340, 800)
    for i, (sk_, real, lab) in enumerate(((0.0, False, "stone_boat(real=False)  Horus's"),
                                          (0.0, True, 'stone_boat(real=True)  Set\'s'),
                                          (0.55, True, 'stone_boat(sink=0.55)'))):
        x = 330 + 620 * i
        water(sk, x - 260, x + 260, 970)
        P.stone_boat(sk, x, 970, 0.8, layer=60 + 10 * i, sink=sk_, real=real, **K)
        label(sk, lab, x, 1035)
    return finish(sk, '05_boats')


def sheet_signs():
    sk = Sketch(3)
    title(sk, 'Props 6: the wedjat eye (accent blue), the balance with heart-jar and Maat feather beside Ammit, the djed, the Osiris bed')
    P.wedjat(sk, 300, 250, 1.3, layer=20, **K)
    label(sk, 'wedjat  (eye, brow, cheek-mark, spiral)', 300, 420)
    ground(sk, 520, 1240, 640)
    P.balance_eg(sk, 760, 640, 1.0, layer=30, **K)
    P.ammit(sk, 1060, 640, 0.75, layer=40, **K)
    label(sk, 'balance_eg + ammit', 880, 680)
    ground(sk, 1400, 1600, 640)
    P.djed(sk, 1480, 640, 1.0, layer=50, label=True, **K)
    label(sk, 'djed(label=True)', 1500, 680)
    P.osiris_bed(sk, 500, 900, 0.95, layer=60, grow=0.35, **K)
    label(sk, 'osiris_bed(grow=0.35)', 500, 1010)
    P.osiris_bed(sk, 1250, 900, 0.95, layer=70, grow=1.0, **K)
    P.flood_line(sk, 900, 1620, 970, t0=1.0, dur=0.8, layer=78)
    label(sk, 'osiris_bed(grow=1) + flood_line', 1250, 1010)
    P.heart_jar(sk, 1720, 300, 1.6, layer=80, **K)
    P.maat_feather(sk, 1820, 300, 1.6, layer=90, **K)
    label(sk, 'heart_jar, maat_feather', 1770, 340)
    return finish(sk, '06_signs')


def sheet_props():
    sk = Sketch(3)
    title(sk, 'Props 7: small props')
    items = [
        (lambda x, y, L: P.crook_flail(sk, x, y, 0.9, layer=L, **K), 'crook_flail', 0),
        (lambda x, y, L: P.white_crown(sk, x, y + 70, 0.9, layer=L, **K), 'white_crown', 0),
        (lambda x, y, L: P.white_crown(sk, x, y + 70, 0.9, layer=L, plumes=True, **K), 'white_crown(plumes) = atef', 0),
        (lambda x, y, L: P.diadem(sk, x, y, 1.1, layer=L, **K), 'diadem', 0),
        (lambda x, y, L: P.cow_helmet(sk, x, y + 50, 0.8, layer=L, **K), 'cow_helmet', 0),
        (lambda x, y, L: P.gold_ring(sk, x, y, 1.3, layer=L, **K), 'gold_ring', 0),
        (lambda x, y, L: P.harpoon(sk, x + 150, y - 30, 0.85, layer=L, **K), 'harpoon (line)', 0),
        (lambda x, y, L: P.lettuce_bed(sk, x - 40, y + 70, 0.62, layer=L, **K), 'lettuce_bed', 0),
        (lambda x, y, L: P.gold_disc(sk, x, y, 1.0, layer=L, **K), 'gold_disc', 0),
        (lambda x, y, L: P.letter(sk, x, y, 1.1, ang=-0.15, layer=L, **K), 'letter (sealed roll)', 0),
        (lambda x, y, L: P.hair_lock(sk, x - 80, y, 1.0, layer=L, **K), 'hair_lock', 0),
        (lambda x, y, L: P.lead_ladle(sk, x + 80, y, 0.8, layer=L, pour=True, **K), 'lead_ladle(pour=True)', 0),
        (lambda x, y, L: P.bandage_roll(sk, x - 50, y, 1.0, layer=L, **K), 'bandage_roll', 0),
        (lambda x, y, L: P.headless_statue(sk, x, y + 90, 0.62, layer=L, **K), 'headless_statue', 1),
        (lambda x, y, L: P.healing_statue(sk, x, y + 90, 0.5, layer=L, pour=0.8, **K), 'healing_statue(pour)', 1),
        (lambda x, y, L: P.lotus_pair(sk, x, y + 90, 0.62, layer=L, **K), 'lotus_pair', 1),
    ]
    for i, (fn, lab, gnd) in enumerate(items):
        r, c = divmod(i, 6)
        x, y = 170 + 316 * c, 220 + 330 * r
        if gnd:
            ground(sk, x - 120, x + 120, y + 90)
        fn(x, y, 20 + 10 * i)
        label(sk, lab, x, y + 125)
    return finish(sk, '07_props')


def sheet_motion():
    """dynamic items: three frames of each motion, side by side"""
    sk = Sketch(3)
    title(sk, 'Props 8: motion (3 frames each): kite flying / hovering, hippo submerging, chest lid closing, chest floating, eye lifted away, ship rocking, stone boat sinking, bed sprouting, swallow circling')
    dyn = []
    for i, u in enumerate((0.0, 0.2, 0.4)):
        dyn += P.kite_dyn(u, 140 + 170 * i, 210, 0.5, layer=20 + i * 10, rate=1.2)
    for i, u in enumerate((0.0, 1.4, 2.8)):
        dyn += P.kite_dyn(u, 700 + 200 * i, 210, 0.55, pose='hover', rate=0.35, layer=50 + i * 10)
    for i, u in enumerate((0.2, 1.0, 1.8)):
        water(sk, 1290 + 205 * i - 90, 1290 + 205 * i + 95, 230)
        dyn += P.hippo_dyn(u, 1290 + 205 * i, 230, 0.42, t0=0.0, dur=2.0, layer=80 + i * 10)
    for i, u in enumerate((0.0, 0.7, 1.0)):
        dyn += P.chest_dyn(u, 170 + 300 * i, 480, 0.55, t0=0.0, dur=1.0, layer=110 + i * 10)
    for i, u in enumerate((0.0, 0.9, 1.8)):
        dyn += P.chest_float_dyn(u, 1060 + 300 * i, 470, 0.5, layer=140 + i * 10, w_line=(-260, 260))
    for i, u in enumerate((0.0, 0.75, 1.5)):
        dyn += P.wedjat_dyn(u, 150 + 260 * i, 760, 150 + 260 * i + 60, 680, 0.6, 0.35, t0=0.0, dur=1.5,
                            layer=170 + i * 10, arc_h=40)
    for i, u in enumerate((0.0, 1.0, 2.0)):
        water(sk, 960 + 310 * i - 140, 960 + 310 * i + 140, 830)
        dyn += P.ship_dyn(u, 960 + 310 * i, 830, 0.42, layer=200 + i * 10, rock=0.06)
    for i, u in enumerate((0.3, 1.2, 2.2)):
        water(sk, 180 + 280 * i - 120, 180 + 280 * i + 120, 1010)
        dyn += P.stone_boat_dyn(u, 180 + 280 * i, 1010, 0.5, t0=0.0, dur=2.5, layer=230 + i * 10)
    for i, u in enumerate((0.3, 1.2, 3.0)):
        dyn += P.osiris_bed_dyn(u, 1000 + 250 * i, 1000, 0.38, t0=0.0, dur=3.0, layer=260 + i * 10)
    sk.on(5).at(0)
    sk.add(np.array([(1830, 560), (1830, 760)]), w=10, dur=0.1)
    for i, u in enumerate((0.0, 0.5, 1.0, 1.5, 2.0, 2.5)):
        dyn += P.swallow_circle_dyn(u, 1830, 640, rx=70, ry=20, period=3.0, s=0.6, layer=300, behind_layer=2)
    full = frame(at_time(sk.items, 1e9), dyn)
    save(full, '08_motion.jpg')
    return full


def phone(ims):
    """the phone test: sheets at 1/4 scale, tiled"""
    tiles = [im.resize((480, 270), Image.LANCZOS) for im in ims]
    cols = 2
    rows = (len(tiles) + 1) // 2
    sh = Image.new('RGB', (480 * cols, 270 * rows), 'white')
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * 480, (i // cols) * 270))
    sh.save(os.path.join(OUT, '09_phone.jpg'), quality=85)
    print('wrote', os.path.join(OUT, '09_phone.jpg'))


SHEETS = dict(birds=sheet_birds, beasts=sheet_beasts, chest=sheet_chest, tree=sheet_tree, boats=sheet_boats,
              signs=sheet_signs, props=sheet_props, motion=sheet_motion)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    ims = [SHEETS[n]() for n in names]
    if not sys.argv[1:]:
        phone(ims[:7])
    print('render: max %.2f s/frame, mean %.2f s/frame over %d frames (a full sheet is far busier than any shot)'
          % (max(TIMES), sum(TIMES) / len(TIMES), len(TIMES)))
