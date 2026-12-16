"""Contact sheets for beasts.py (the new rigs of film 2: wolf, Fenrir, Sleipnir, serpent, ship, Yggdrasil, birds,
sun / moon discs, props).

    python3 demo_beasts.py [sheet ...]      (no args: all sheets; names: wolf gallop kinds jaw fenrir sleipnir
                                             serpent ship tree birds sky props time)

Writes JPEG sheets into /mnt/project-files/myths-in-ink/ragnarok/kit/beasts/ (override with KIT_OUT_DIR) and prints
the render time of the busiest single frames."""
import os
import sys
import time
import numpy as np
import beasts as B
from ink2 import Sketch, at_time, render_items, compose, to_image, seg, wave, ellpoly
from pal import UMBERW, SEA, SAGE, OLIVE, STONE, DARK, GREENW

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/ragnarok/kit/beasts')
W, H = 1920, 1080


def save(arr, name, q=84):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    to_image(arr).save(p, quality=q, optimize=True)
    print('wrote', p, os.path.getsize(p) // 1024, 'KB')


def render(sk, dyn=(), cam=(1.0, 960, 540), night=0.0):
    its = at_time(sk.items, 1e9) + list(dyn)
    D, WF, R, LT = render_items(its, cam)
    return compose(D, WF, R, LT, night=night)


def title(sk, text, size=28, width=118):
    import textwrap
    sk.on(990)
    for i, ln in enumerate(textwrap.wrap(text, width)[:2]):
        sk.text(ln, 50, 36 + 34 * i, size=size, font='serif_b', anchor='lm')


def label(sk, text, x, y, size=20):
    sk.on(990)
    sk.text(text, x, y, size=size, font='serif_i', anchor='mm')


def ground(sk, x0, x1, y, layer=1):
    sk.on(layer)
    sk.add(np.stack([np.linspace(x0, x1, 30), y + 1 + np.random.default_rng(int(x0)).normal(0, 0.8, 30)], 1), w=1.4,
           a=0.55)


# ------------------------------------------------------------------ sheets
def sheet_wolf():
    sk = Sketch(3)
    title(sk, 'Beasts 1: the wolf rig, poses (one quadruped rig: stand, walk, trot, stalk, snarl, howl standing, sit, howl)')
    poses = [('stand', {}), ('walk', {'phase': 0.3}), ('trot', {'phase': 0.2}), ('stalk', {}),
             ('snarl', {}), ('howl_stand', {}), ('sit', {}), ('howl', {})]
    for i, (p, kw) in enumerate(poses):
        r, c = divmod(i, 4)
        x, y = 260 + 470 * c, 470 + 470 * r
        ground(sk, x - 210, x + 210, y)
        sk.on(20 * i + 20)
        B.put(sk, B.wolf(p, **kw), x - 20, y, 1.15)
        label(sk, "wolf('%s')" % p, x, y + 34)
    save(render(sk), '01_wolf_poses.jpg')


def sheet_gallop():
    sk = Sketch(3)
    title(sk, 'Beasts 2: the wolf at the gallop (8 phases of one stride: gathered, push, extended, land) and the lope')
    for i in range(8):
        r, c = divmod(i, 4)
        x, y = 250 + 470 * c, 330 + 260 * r
        sk.on(20 * i + 20)
        B.put(sk, B.wolf('gallop', phase=i / 8), x, y, 0.95)
        label(sk, 'gallop phase %.3f' % (i / 8), x, y + 30, 18)
    for i in range(6):
        x, y = 170 + 316 * i, 920
        sk.on(300 + 20 * i)
        B.put(sk, B.wolf('lope', phase=i / 6), x, y, 0.72)
        label(sk, 'lope %.2f' % (i / 6), x, y + 28, 17)
    ground(sk, 40, 1880, 920)
    save(render(sk), '02_wolf_gallop_strip.jpg')


def sheet_kinds():
    sk = Sketch(3)
    title(sk, 'Beasts 3: Garm (collar, chain with one link open, umber chest stain), Fenrir with the fetter, cubs, '
              'sun-wolf and moon-wolf silhouettes')
    # Garm at the cave mouth, chained, howling
    sk.on(5)
    rock = np.array([(40, 520), (70, 330), (150, 250), (240, 270), (330, 200), (470, 260), (540, 380), (560, 520)])
    sk.occ(rock)
    sk.wash(rock, STONE, 0.5)
    sk.add(B._sm(*[tuple(q) for q in rock]), w=3.0)
    for P in ((150, 300, 200, 360), (380, 250, 430, 320), (480, 330, 500, 420)):
        sk.add(seg(P[:2], P[2:]), w=1.4, a=0.6)
    mouth = np.array([(200, 520), (215, 420), (280, 370), (360, 380), (420, 450), (440, 520)])
    sk.wash(mouth, DARK, 0.85)
    sk.add(B._sm(*[tuple(q) for q in mouth]), w=2.4)
    ground(sk, 40, 900, 520)
    sk.on(30)
    G = B.wolf('howl_stand', kind='garm')
    B.put(sk, G, 600, 520, 1.25)
    ring = B.anchor(G, 'collar', 600, 520, 1.25)
    sk.on(60)
    gp = (ring[0] + 30, 512)
    B.chain(sk, ring, gp, link=16, sag=0.0, ground_y=518)
    sk.on(25)
    B.chain(sk, gp, (330, 508), link=16, sag=0.02, open_at=4, ground_y=518)
    label(sk, "wolf('howl_stand', kind='garm') + chain(open_at=4)", 480, 560)
    # Fenrir walking with the snapped fetter
    sk.on(100)
    Fn = B.wolf('stalk', kind='fenrir', fetter=True)
    B.put(sk, Fn, 1300, 520, 1.4)
    ft = B.anchor(Fn, 'fetter', 1300, 520, 1.4)
    sk.on(140)
    B.chain(sk, ft, (1020, 516), link=15, sag=0.1, open_end=True, ground_y=518)
    ground(sk, 950, 1880, 520)
    label(sk, "wolf('stalk', kind='fenrir', fetter=True) + chain(open_end=True)", 1360, 560)
    # cubs
    for i, (p, a, ph) in enumerate((('stand', 0.35, 0), ('sit', 0.4, 0), ('walk', 0.5, 0.3), ('trot', 0.45, 0.6))):
        sk.on(200 + 20 * i)
        B.put(sk, B.wolf(p, kind='cub', age=a, phase=ph), 130 + 190 * i, 860, 0.9)
    ground(sk, 40, 800, 860)
    label(sk, "wolf(kind='cub', age=0.35..0.5)", 420, 900)
    for i, ph in enumerate((0.1, 0.55)):
        sk.on(300 + 20 * i)
        B.put(sk, B.silhouette(B.wolf('trot', phase=ph, kind='cub', age=0.4, detail=0)), 160 + 200 * i, 1020, 0.6)
    label(sk, 'cubs as silhouettes', 260, 1056, 17)
    # sun-wolf chasing the sun; moon-wolf with the moon
    sk.on(400)
    B.sun_disc(sk, 1650, 720, 70)
    sk.on(410)
    B.put(sk, B.silhouette(B.wolf('gallop', phase=0.5, jaw=0.55, detail=0)), 1400, 800, 0.95)
    label(sk, 'the sun-wolf: silhouette, gallop, jaw 0.55', 1480, 840)
    sk.on(420)
    B.moon_disc(sk, 1720, 960, 44)
    sk.on(430)
    B.put(sk, B.silhouette(B.wolf('lope', phase=0.2, jaw=0.7, detail=0)), 1530, 1010, 0.62)
    label(sk, 'the moon-wolf', 1300, 1000, 17)
    save(render(sk), '03_wolf_kinds.jpg')


def sheet_jaw():
    sk = Sketch(3)
    title(sk, 'Beasts 4: the wolf jaw opening (jaw = 0, 0.2, 0.4, 0.6, 0.8, 1.0 rad) and Fenrir\'s jaws closing (the cut)')
    for i, j in enumerate((0.0, 0.2, 0.4, 0.6, 0.8, 1.0)):
        x, y = 150 + 318 * i, 300
        sk.on(20 * i + 20)
        B.put(sk, B.wolf_head(jaw=j), x + 30, y, 2.6)
        label(sk, 'wolf_head(jaw=%.1f)' % j, x + 40, 470)
    sk.on(600)
    sk.add(seg((40, 500), (1880, 500)), w=1.0, a=0.3)
    # Fenrir closing: four frames, each shown in a box at 0.42 scale
    arrs = []
    for k, j in enumerate((0.9, 0.6, 0.3, 0.0)):
        s2 = Sketch(5)
        s2.on(10)
        s2.add(seg((-200, 880), (2120, 880)), w=4)
        s2.on(20)
        B.fenrir_jaws(s2, 380, 880, f=-1, jaw=j, detail=1)
        arrs.append(render(s2))
    base = render(sk)
    from PIL import Image
    im = to_image(base)
    for k, a in enumerate(arrs):
        th = to_image(a).resize((440, 248), Image.LANCZOS)
        im.paste(th, (40 + 466 * k, 560))
    sk3 = Sketch(1)
    for k, j in enumerate((0.9, 0.6, 0.3, 0.0)):
        label(sk3, 'fenrir_jaws(jaw=%.1f)' % j, 260 + 466 * k, 840)
    lab = render(sk3)
    arr = np.asarray(im, np.float32)
    arr[820:860] = lab[820:860]
    save(arr, '04_wolf_jaw_open_strip.jpg')


def sheet_fenrir():
    sk = Sketch(3)
    sk.on(1)
    sk.add(seg((-50, 900), (1970, 900)), w=4.5)
    sk.wash(np.array([(-50, 900), (1970, 900), (1970, 1100), (-50, 1100)]), UMBERW, 0.3)
    sk.on(10)
    an = B.fenrir_jaws(sk, 360, 900, f=-1, jaw=0.9)
    sk.on(200)
    # mark the anchors a compositor uses
    for q in an['lower_jaw']:
        sk.add(B.ell(q[0], q[1], 6, 6), w=1.4, a=0.6)
    title(sk, "Beasts 5: fenrir_jaws(x=360, ground_y=900, f=-1, jaw=0.9): the lower jaw on the earth, the upper "
              "jaw out of the frame (rings: anchors 'lower_jaw')", 26)
    save(render(sk), '05_fenrir_framing.jpg')


def sheet_sleipnir():
    sk = Sketch(3)
    title(sk, 'Beasts 6: Sleipnir: standing (two stances), walk, the eight-legged gallop (6 phases) and the leap '
              '(take-off, tucked, landing)')
    for i in range(6):
        x, y = 170 + 316 * i, 330
        sk.on(20 * i + 20)
        F = B.sleipnir(i / 6, 'gallop')
        B.put(sk, F, x, y, 0.82)
        label(sk, 'gallop %.2f' % (i / 6), x, y + 28, 17)
    ground(sk, 40, 1880, 330)
    for i, q in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        x, y = 200 + 380 * i, 680 - 170 * 4 * q * (1 - q)
        sk.on(200 + 20 * i)
        B.put(sk, B.sleipnir(0, 'leap', leap=q), x, y, 0.82)
        label(sk, 'leap %.2f' % q, 200 + 380 * i, 712, 17)
    sk.on(150)
    gx = 960
    for k in range(6):
        sk.add(seg((gx - 40 + 16 * k, 680), (gx - 40 + 16 * k, 600)), w=2.4)
    sk.add(seg((gx - 50, 612), (gx + 50, 612)), w=2.6)
    ground(sk, 40, 1880, 680)
    for i, (g, kw, lab) in enumerate((('stand', {}, 'stand'), ('stand', {'stance': 1}, 'stand, stance 1'),
                                      ('walk', {'phase': 0.3}, 'walk'))):
        sk.on(400 + 20 * i)
        F = B.sleipnir(kw.pop('phase', 0.0), g, **kw)
        B.put(sk, F, 230 + 520 * i, 1010, 0.92)
        sx, sy = B.anchor(F, 'saddle', 230 + 520 * i, 1010, 0.92)
        sk.on(480)
        sk.add(B.ell(sx, sy, 5, 5), w=1.4, a=0.7)
        label(sk, lab, 230 + 520 * i, 1040, 18)
    sk.on(500)
    B.put(sk, B.silhouette(B.sleipnir(0.3, 'gallop', detail=0)), 1700, 1000, 0.5)
    label(sk, 'silhouette (far)', 1700, 1040, 17)
    ground(sk, 40, 1880, 1010)
    save(render(sk), '06_sleipnir.jpg')


def sheet_serpent():
    sk = Sketch(3)
    title(sk, 'Beasts 7: the serpent: coils on the horizon, the head rising with vapour, the snake over the bound '
              'figure (drop forming), a knot', 28)
    sk.on(1)
    sk.add(seg((0, 300), (1920, 300)), w=2.4)
    for k in range(6):
        sk.add(wave(0, 1920, 320 + 18 * k, 1.5, 90 + 20 * k, k), w=1.0, a=0.3)
    B.serpent_coils(sk, 80, 1840, 300, n=4, height=105, thick=50, far=0.6)
    sk.on(100)
    sk.add(seg((0, 940), (1000, 940)), w=2.4)
    sk.wash(np.array([(0, 940), (1000, 940), (1000, 1080), (0, 1080)]), SEA, 0.3)
    sk.on(110)
    B.serpent_head(sk, 330, 940, 0.95, 1, mouth=0.42, u=1.5)
    label(sk, 'serpent_head(mouth=0.42, vapour=True)', 300, 1050)
    sk.on(300)
    rock = np.array([(1060, 380), (1920, 380), (1920, 470), (1700, 455), (1400, 470), (1060, 455)])
    sk.occ(rock)
    sk.wash(rock, STONE, 0.5)
    sk.add(np.vstack([rock[2:], rock[:1]]), w=2.6)
    for i, d in enumerate((0.0, 0.5, 1.0)):
        sk.on(320 + 20 * i)
        B.put(sk, B.snake_hanging(drop=d, sway=(i - 1) * 0.6), 1160 + 230 * i, 462, 1.5)
        label(sk, 'drop %.1f' % d, 1180 + 230 * i, 800, 17)
    sk.on(400)
    B.put(sk, B.serpent_knot(), 1700, 940, 0.9)
    label(sk, 'serpent_knot()', 1700, 1050, 17)
    save(render(sk), '07_serpent.jpg')


def sheet_ship(night=0.0, name='08_ships.jpg', u=1.2):
    sk = Sketch(3)
    title(sk, 'Beasts 8: the longship (one 3D hull): the funeral ship on rollers, pyre burning (ochre, never accent); '
              'three-quarter; Naglfar', 28)
    sk.on(5)
    sk.add(seg((40, 470), (900, 470)), w=1.6, a=0.6)
    sk.on(10)
    F = B.longship('side', 'funeral')
    B.put(sk, F, 470, 440, 1.05)
    px, py = B.anchor(F, 'pyre_top', 470, 440, 1.05)
    sk.on(11)
    top = B.pyre(sk, px, py + 6, w=190, h=84)
    sk.on(40)
    B.rollers(sk, 170, 780, 440, n=7, r=12)
    dyn = B.pyre_fire(u, px, top[1] + 30, 170, 150, layer=60)
    label(sk, "longship('side', 'funeral') + pyre() + rollers() + pyre_fire(u)", 470, 510)
    sk.on(100)
    F2 = B.longship('three_quarter', 'plain', shields=True, mast=True)
    B.put(sk, F2, 1420, 380, 1.0)
    label(sk, "longship('three_quarter', shields=True, mast=True)", 1420, 510)
    sk.on(200)
    F3 = B.longship('side', 'naglfar')
    B.put(sk, F3, 470, 900, 1.05)
    hx, hy = B.anchor(F3, 'helm', 470, 900, 1.05)
    sk.on(260)
    sk.add(B.ell(hx, hy, 6, 6), w=1.4, a=0.8)
    label(sk, "longship('side', 'naglfar')  (ring: anchor 'helm')", 470, 1000)
    sk.on(300)
    B.put(sk, B.longship('three_quarter', 'naglfar'), 1420, 860, 1.0)
    label(sk, "longship('three_quarter', 'naglfar')", 1420, 1000)
    save(render(sk, dyn, night=night), name)


def sheet_naglfar_close():
    sk = Sketch(3)
    sk.on(10)
    F = B.longship('side', 'naglfar', L=2400, B=260, D=300)
    B.put(sk, F, 1300, 980, 1.0)
    title(sk, 'Beasts 8b: Naglfar pushed in: the strakes read as overlapping pale crescents, nail parings (night 0.7)')
    save(render(sk, night=0.7), '08b_naglfar_close_night.jpg')


def sheet_tree():
    sk = Sketch(3)
    title(sk, 'Beasts 9: Yggdrasil (three roots, small worlds in the crown); the green variant; Hoddmimir\'s wood '
              '(GREENW wash, a few accent-ink leaves)', 28)
    sk.on(10)
    F = B.yggdrasil(worlds=True)
    B.put(sk, F, 520, 960, 0.72)
    for nm in ('root_well', 'root_seat', 'root_far'):
        x, y = B.anchor(F, nm, 520, 960, 0.72)
        label(sk, nm, x, y + 26, 16)
    sk.on(100)
    F2 = B.yggdrasil(green=True, seed=22)
    B.put(sk, F2, 1460, 540, 0.42)
    label(sk, 'yggdrasil(green=True)', 1460, 600)
    sk.on(200)
    an = B.hoddmimir_wood(sk, 1460, 1030, w=820, h=360)
    label(sk, "hoddmimir_wood(): the hollow (anchor) in the middle", 1460, 1062, 17)
    save(render(sk), '09_yggdrasil.jpg')
    # the shiver: three frames of the dynamic tree side by side
    sk2 = Sketch(4)
    title(sk2, 'Beasts 9b: yggdrasil_dyn(u, shiver=8, falling=14): three moments of the tremble, leaves falling')
    dyn = []
    for i, u in enumerate((0.0, 0.37, 0.74)):
        dyn += B.yggdrasil_dyn(u, 330 + 630 * i, 1020, 0.6, shiver=8, falling=14, layer=40 + 20 * i)
    save(render(sk2, dyn), '09b_yggdrasil_shiver.jpg')


def sheet_birds():
    sk = Sketch(3)
    title(sk, 'Beasts 10: the bird rig: the sea eagle (glide, flap, stoop, strike, rise with the salmon), Odin\'s raven '
              '(silhouette), Nidhogg rising behind a ridge with the dead on its wings')
    for i, (p, kw, a) in enumerate((('glide', {}, 0), ('flap', {'flap': 0.25}, 0), ('stoop', {}, 0.95),
                                    ('strike', {}, -0.1), ('rise', {'fish': True}, -0.15))):
        sk.on(20 * i + 20)
        B.put(sk, B.bird('eagle', p, **kw), 200 + 380 * i, 290 - (40 if p == 'rise' else 0), 1.0, ang=a)
        label(sk, "bird('eagle', '%s')" % p, 200 + 380 * i, 440, 18)
    for i, fl in enumerate((0.0, 0.25, 0.5, 0.75)):
        sk.on(200 + 20 * i)
        B.put(sk, B.bird('eagle', 'flap', flap=fl, detail=0), 170 + 150 * i, 600, 0.5)
    label(sk, 'flap cycle (small)', 390, 670, 17)
    sk.on(300)
    B.put(sk, B.silhouette(B.bird('raven', 'perch')), 760, 600, 1.4)
    sk.add(seg((660, 630), (860, 630)), w=3.0)
    B.put(sk, B.silhouette(B.bird('raven', 'fly', flap=0.2)), 1020, 650, 1.3)
    label(sk, 'raven: perch / fly', 860, 680, 17)
    # Nidhogg rising behind a far ridge, dusk
    sk.on(400)
    B.put(sk, B.silhouette(B.bird('nidhogg', flap=0.15)), 1520, 840, 0.95, ang=-0.12)
    sk.on(500)
    ridge = np.array([(1060, 1080), (1060, 930), (1200, 890), (1350, 920), (1500, 880), (1700, 900), (1880, 870),
                      (1880, 1080)])
    sk.occ(ridge)
    sk.wash(ridge, GREENW, 0.45)
    sk.add(B._sm(*[tuple(q) for q in ridge[1:-1]]), w=3.0)
    label(sk, "bird('nidhogg') as silhouette, behind a ridge", 1470, 1050, 17)
    for i, fl in enumerate((0.0, 0.3, 0.6)):
        sk.on(600 + 20 * i)
        B.put(sk, B.silhouette(B.bird('nidhogg', flap=fl, detail=0, n_dead=0)), 160 + 260 * i, 900, 0.42)
    label(sk, 'nidhogg wing beat', 420, 1000, 17)
    save(render(sk), '10_birds.jpg')


def sheet_sky():
    sk = Sketch(3)
    title(sk, 'Beasts 11: the sun-disc and its driver; the ochre drains to umber (drain 0, 0.33, 0.66, 1); '
              'the moon; the daughter; the veiled sun of 536 (veil 0.3, 0.7, 1)')
    sk.on(10)
    B.sun_and_driver(sk, 420, 300, r=95, drain=0.0, u=0.4)
    label(sk, "sun_and_driver(drain=0)", 330, 440)
    sk.on(40)
    B.sun_and_driver(sk, 1180, 300, r=70, drain=0.0, kind='daughter', u=1.0)
    label(sk, "kind='daughter'", 1110, 440)
    sk.on(60)
    B.moon_disc(sk, 1700, 290, 70)
    label(sk, 'moon_disc()', 1700, 400)
    for i, d in enumerate((0.0, 0.33, 0.66, 1.0)):
        sk.on(100 + 10 * i)
        B.sun_disc(sk, 200 + 240 * i, 640, 80, drain=d)
        label(sk, 'drain %.2f' % d, 200 + 240 * i, 750, 18)
    for i, v in enumerate((0.3, 0.7, 1.0)):
        sk.on(200 + 10 * i)
        B.sun_disc(sk, 1180 + 250 * i, 640, 80, drain=0.5, veil=v)
        label(sk, 'veil %.1f' % v, 1180 + 250 * i, 750, 18)
    # the jaws close on the disc
    sk.on(300)
    B.sun_disc(sk, 1340, 940, 70, drain=0.6)
    sk.on(310)
    B.put(sk, B.silhouette(B.wolf('gallop', phase=0.5, jaw=0.25, detail=0)), 1110, 1040, 1.1)
    label(sk, 'the jaws close on the disc (shot 063)', 1250, 1056, 17)
    sk.on(320)
    B.sun_disc(sk, 400, 940, 80, drain=0.0)
    label(sk, 'night 0 (the drain driver sun_drain(u, t0, dur) runs 0 -> 1)', 520, 1056, 17)
    save(render(sk), '11_sky_discs.jpg')
    # the disc lifting the night
    sk2 = Sketch(4)
    title(sk2, 'Beasts 11b: the same at night 0.7: the sun lifts the umber with its glow; drained, it gives none')
    for i, d in enumerate((0.0, 0.5, 1.0)):
        sk2.on(10 + 10 * i)
        B.sun_disc(sk2, 380 + 580 * i, 560, 110, drain=d)
        label(sk2, 'drain %.1f' % d, 380 + 580 * i, 740, 20)
    save(render(sk2, night=0.7), '11b_sky_night.jpg')


def sheet_props():
    sk = Sketch(3)
    title(sk, 'Beasts 12: props, desk-size: Thor\'s hammer, Heimdall\'s horn, Sigyn\'s bowl, the net and the salmon, '
              'the fetter and chain, gold playing pieces, knife and nail parings, sole and scraps, Vidar\'s shoe, the balance')
    sk.on(10); B.hammer(sk, 160, 230, 1.25)
    label(sk, 'hammer', 160, 360)
    sk.on(20); B.horn(sk, 330, 250, 1.0, ang=-0.15)
    label(sk, 'horn', 480, 360)
    sk.on(30); B.bowl(sk, 790, 320, 1.3, drop=True)
    label(sk, 'bowl(drop=True)', 790, 360)
    sk.on(40); B.net(sk, 980, 110, 1430, 130, depth=160, belly=30)
    label(sk, 'net()', 1200, 360)
    sk.on(50); B.salmon(sk, 1700, 230, 1.3, bend=0.25)
    label(sk, 'salmon()', 1700, 360)
    sk.on(60); B.fetter(sk, 170, 560, 1.0, chain_to=(520, 620))
    label(sk, 'fetter() + chain (open end)', 330, 700)
    sk.on(80); B.playing_pieces(sk, 720, 600, n=6, s=1.5)
    label(sk, 'playing_pieces()', 720, 700)
    sk.on(200); B.knife(sk, 1020, 560, 1.25, ang=-0.12)
    sk.on(210); B.nail_parings(sk, 1060, 640, n=6, s=1.4)
    label(sk, 'knife() / nail_parings()', 1050, 700)
    sk.on(220); B.shoe_sole(sk, 1450, 580, 1.0)
    label(sk, 'shoe_sole() / trimmed=True', 1450, 760)
    sk.on(230); B.shoe_scraps(sk, 1740, 590, 1.2)
    label(sk, 'shoe_scraps()', 1740, 650)
    sk.on(240); B.shoe_sole(sk, 1450, 690, 0.6, trimmed=True)
    sk.on(250); B.balance(sk, 330, 760, 1.0, tilt=-0.07)
    label(sk, 'balance() (one tear)', 330, 1040)
    sk.on(260); B.thick_shoe(sk, 900, 1000, 1.1)
    label(sk, 'thick_shoe()', 900, 1040)
    sk.on(270); B.thick_shoe(sk, 1300, 1000, 0.8, ghost=True)
    label(sk, 'thick_shoe(ghost=True)', 1300, 1040)
    sk.on(280); B.put(sk, B.fetter_fig(False), 1620, 900, 0.8)
    sk.on(290); B.hammer(sk, 1790, 930, 0.7, ang=0.5)
    label(sk, 'fetter shut / hammer turned', 1700, 1040)
    save(render(sk), '12_props.jpg')


def timing():
    """the busiest single frames, each rendered full frame (items -> render_items -> compose)"""
    rows = []
    def tm(name, fn, night=0.0, n=3):
        best = 1e9
        for _ in range(n):
            t0 = time.time()
            its = fn()
            D, WF, R, LT = render_items(its, (1.0, 960, 540))
            compose(D, WF, R, LT, night=night)
            best = min(best, time.time() - t0)
        rows.append((name, best))
        print('%-46s %.2f s' % (name, best))
    def fen():
        return B.fenrir_jaws_dyn(1.0, 380, 880, jaw=0.9)
    def tree():
        return B.yggdrasil_dyn(1.0, 960, 1060, 1.0, shiver=6, falling=12, worlds=True)
    def nag():
        sk = Sketch(1); sk.on(10)
        B.put(sk, B.longship('side', 'naglfar', L=1600, B=170, D=200), 960, 800, 1.0)
        return at_time(sk.items, 1e9)
    def pyre():
        sk = Sketch(1); sk.on(10)
        F = B.longship('side', 'funeral', L=1300, B=140, D=160)
        B.put(sk, F, 960, 760, 1.0)
        px, py = B.anchor(F, 'pyre_top', 960, 760, 1.0)
        sk.on(11)
        top = B.pyre(sk, px, py + 6, w=380, h=170)
        return at_time(sk.items, 1e9) + B.pyre_fire(1.0, px, top[1] + 50, 330, 280)
    def gal():
        return B.sleipnir_dyn(0.4, 960, 900, 2.6) + B.wolf_dyn(0.4, 600, 1000, 1.6, gait='gallop')
    def serp():
        sk = Sketch(1); sk.on(10)
        B.serpent_head(sk, 700, 1000, 1.7, 1, u=1.0)
        B.serpent_coils(sk, 0, 1920, 400, n=4)
        return at_time(sk.items, 1e9)
    tm('fenrir_jaws_dyn (full frame, furrow)', fen)
    tm('yggdrasil_dyn (shiver, worlds, falling leaves)', tree)
    tm('Naglfar side, 1600 px long (crescents)', nag, night=0.7)
    tm('funeral ship + pyre + pyre_fire, night', pyre, night=0.7)
    tm('Sleipnir s=2.6 + wolf gallop s=1.6 (dyn)', gal)
    tm('serpent head with vapour + coils', serp)
    return rows


SHEETS = dict(wolf=sheet_wolf, gallop=sheet_gallop, kinds=sheet_kinds, jaw=sheet_jaw, fenrir=sheet_fenrir,
              sleipnir=sheet_sleipnir, serpent=sheet_serpent, ship=sheet_ship, naglfar=sheet_naglfar_close,
              tree=sheet_tree, birds=sheet_birds, sky=sheet_sky, props=sheet_props)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS) + ['night', 'time']
    for n in names:
        if n == 'time':
            timing()
        elif n == 'night':
            sheet_ship(night=0.72, name='08c_funeral_ship_night.jpg', u=2.0)
        else:
            SHEETS[n]()
