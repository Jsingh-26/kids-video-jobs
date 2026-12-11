"""Contact sheets for cast.py (the figures, busts, props, motion strips, torches at night).

    python3 demo_cast.py [sheet ...]      (no args: all sheets)

Writes PNGs into /mnt/project-files/myths-in-ink/persephone/kit/cast/ and prints the render time of the busiest
single frame (the abduction group at night with flames and gallop)."""
import os
import sys
import time
import numpy as np
from PIL import Image, ImageFilter
import cast
from cast import _A
from ink2 import Sketch, at_time, render_items, compose, to_image
from pal import TERRA, DARK, GOLDW, CREAMW, OCHRE

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/persephone/kit/cast')
W, H = 1920, 1080


def save(arr, name, night=0.0, full=False):
    img = to_image(arr)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    if full:            # night sheets keep true colour: a palette would band the soft torchlight
        img.save(p, optimize=True)
        print('wrote', p, os.path.getsize(p) // 1024, 'KB')
        return
    # an adaptive 256-colour PNG (about 0.4 MB a sheet) keeps the kit folder small; colours and lines survive
    img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(p, optimize=True)
    print('wrote', p, os.path.getsize(p) // 1024, 'KB')


def render(sk, dyn=(), cam=(1.0, 960, 540), night=0.0):
    its = at_time(sk.items, 1e9) + list(dyn)
    D, WF, R, LT = render_items(its, cam)
    return compose(D, WF, R, LT, night=night)


def title(sk, text, x=60, y=50, size=34):
    sk.on(990)
    sk.text(text, x, y, size=size, font='serif_b', anchor='lm')


def label(sk, text, x, y, size=21):
    sk.on(990)
    sk.text(text, x, y, size=size, font='serif_i', anchor='mm')


def pose_sheet(name, fn, poses, per=6, s=1.0, kw=None, header='', night=0.0, walk_stride=0.6):
    """a grid of poses: each cell a figure at scale s with its label"""
    kw = kw or {}
    sk = Sketch(3)
    dyn = []
    nrow = (len(poses) + per - 1) // per
    cell_h = 330 * s + 60
    z = min(1.0, (H - 90) / (nrow * cell_h))
    Wd, Hd = W / z, H / z
    for i, p in enumerate(poses):
        r, c = divmod(i, per)
        args = dict(kw)
        lab = p
        if isinstance(p, tuple):
            p, extra, lab = p
            args.update(extra)
        if p in ('walk', 'walk_torch', 'torches', 'run', 'carry_jar', 'procession', 'torch') and 'stride' not in args:
            args['stride'] = walk_stride if p != 'run' else 1.1
            args['lift'] = (0, 8) if p != 'run' else (6, 26)
        F = fn(p, **args)
        x = Wd / per * (c + 0.5)
        y = 90 / z + cell_h * (r + 1) - 46
        sk.on(20 * i + 10)
        cast.put(sk, F, x, y, s)
        dyn += cast.torch_flames(0.35, F, x, y, s, 1, 20 * i + 10)
        label(sk, lab, x, y + 26, 22)
    sk.on(990)
    sk.text(header, 60 / z, 46 / z, size=34 / z, font='serif_b', anchor='lm')
    arr = render(sk, dyn, (z, Wd / 2, Hd / 2), night)
    save(arr, name)


def sheet_figures():
    P = list(cast.POSES['demeter'])
    pose_sheet('fig_demeter_goddess.png', cast.demeter, P[:12], per=6,
               header='Demeter, the goddess: poses (cast.demeter(pose))')
    pose_sheet('fig_demeter_goddess_2.png', cast.demeter, P[12:] + [('stand', dict(veil=False), 'stand, veil=False')],
               per=5, header='Demeter, the goddess: more poses')
    pose_sheet('fig_demeter_nurse.png', cast.demeter, P, per=7, kw=dict(form='nurse'),
               header="Demeter as the old nurse (form='nurse'): every pose")
    pose_sheet('fig_persephone.png',
               lambda p, **k: cast.persephone_front(expr=p[3:]) if p.startswith('fr:') else cast.persephone(p, **k),
               list(cast.POSES['persephone']) + [('fr:calm', {}, 'persephone_front()'),
                                                 ('fr:down', {}, "persephone_front('down')")], per=9,
               header='Persephone: poses (crown=True adds the diadem); last two: persephone_front(), the frontal queen')
    pose_sheet('fig_hades.png', cast.hades, list(cast.POSES['hades']), per=5, header='Hades (Aidoneus): poses')
    pose_sheet('fig_zeus_helios.png', lambda p, **k: (cast.zeus if p.startswith('z:') else cast.helios)(p[2:], **k),
               ['z:' + p for p in cast.POSES['zeus']] + ['h:' + p for p in cast.POSES['helios']], per=5,
               header='Zeus (z:) and Helios (h:): poses')
    pose_sheet('fig_hecate_messenger.png', lambda p, **k: (cast.hecate(p[2:], **k) if p.startswith('c:') else
                                                         cast.messenger(p[2:], as_=('hermes' if p[0] == 'm' else 'iris'), **k)),
               ['c:' + p for p in cast.POSES['hecate']] + ['m:' + p for p in cast.POSES['messenger']] +
               ['i:' + p for p in cast.POSES['messenger']], per=6,
               header='Hecate (c:), the messenger as Hermes (m:) and as Iris (i:)')
    pose_sheet('fig_matron.png', lambda p, **k: cast.matron(p[2:], as_=('rhea' if p[0] == 'r' else 'metaneira'), **k),
               ['m:' + p for p in cast.POSES['matron']] + ['r:stand', 'r:speak'], per=4,
               header='The matron: Metaneira (m:) and Rhea (r:)')
    G = list(cast.POSES['girl'])
    roles = ['daughter', 'ocean', 'iambe', 'villager']
    pose_sheet('fig_girl.png', cast.girl,
               [(p, dict(variant=i % 4, role=roles[i % 4]), f'{p} ({roles[i % 4]} v{i % 4})') for i, p in enumerate(G)],
               per=8, header='The girl / crowd rig: every pose (roles and variants rotate)')
    pose_sheet('fig_crowd.png', cast.girl,
               [('stand', dict(role=r, variant=v), f'{r} v{v}') for r in ('daughter', 'ocean', 'villager', 'initiate')
                for v in range(4)] +
               [('stand', dict(role='lord', variant=v), f'lord v{v}') for v in range(4)] +
               [('procession', dict(role='slave', variant=1), 'slave, procession'),
                ('procession', dict(role='roman', variant=0), 'roman, procession'),
                ('joke', dict(role='iambe'), 'iambe joke'), ('carry_basket', dict(role='villager', variant=2, empty=True),
                                                             'villager, empty basket')],
               per=12, s=0.8, header='The crowd: roles x variants')


def sheet_busts():
    rows = [
        [('persephone', 'calm', 'profile', None, False), ('persephone', 'smile', 'profile', None, True),
         ('persephone', 'speak', 'three_quarter', None, False), ('persephone', 'grief', 'three_quarter', None, True)],
        [('demeter', 'calm', 'profile', None, False), ('demeter', 'grief', 'profile', None, False),
         ('demeter', 'stern', 'three_quarter', None, False), ('demeter', 'grief', 'profile', 'tear_veil', False)],
        [('hades', 'calm', 'profile', None, False), ('hades', 'smile', 'profile', None, False),
         ('zeus', 'stern', 'profile', None, False), ('zeus', 'calm', 'three_quarter', None, False)],
        [('helios', 'speak', 'profile', 'point_up', False), ('hecate', 'calm', 'profile', 'hand_ear', False),
         ('hecate', 'closed', 'profile', 'hand_eyes', False), ('metaneira', 'fear', 'profile', None, False)],
        [('initiate', 'calm', 'profile', 'finger_lips', False), ('rhea', 'speak', 'profile', None, False),
         ('nurse', 'down', 'profile', None, False), ('iambe', 'smile', 'three_quarter', None, False)],
    ]
    for k, chunk in enumerate((rows[:2], rows[2:4], rows[4:])):
        sk = Sketch(3)
        n = len(chunk)
        s = 0.72
        for r, row in enumerate(chunk):
            for c, (who, expr, ang, gest, crown) in enumerate(row):
                x = 250 + c * 470
                y = 30 + (r + 1) * (H - 40) / n - 36
                sk.on(40 * (r * 4 + c) + 10)
                F = cast.bust(who, expr, ang, crown=crown, gesture=gest)
                cast.put(sk, F, x, y, 0.95 if n == 1 else 0.68)
                label(sk, f'{who} / {expr} / {ang}' + (f' / {gest}' if gest else '') + (' / crown' if crown else ''),
                      x + 20, y + 20, 19)
        title(sk, "Busts: cast.bust(who, expr, angle, crown, gesture) at s=%.2f" % (0.95 if n == 1 else 0.68), 60, 30, 26)
        save(render(sk), f'busts_{k + 1}.png')
    # one bust at full size to check it holds up big
    sk = Sketch(3)
    sk.on(10)
    cast.put(sk, cast.bust('persephone', 'calm', 'profile', crown=True), 520, 1040, 1.45)
    sk.on(60)
    cast.put(sk, cast.bust('hades', 'smile', 'profile'), 1650, 1040, 1.45, f=-1)
    title(sk, 'Busts at s=1.45 (push-in size): Persephone crowned, Hades with the slight smile (f=-1)', 60, 30, 26)
    save(render(sk), 'busts_big.png')


def sheet_props():
    sk = Sketch(3)
    title(sk, 'Props 1: chariots (team=4 gold / team=2), horses, oxen and plough, wheel, infant, seed, pomegranates', 40, 30, 24)
    L = 10
    cast.chariot(sk, 170, 470, 0.8, 1, team=4, gold=True, phase=0.25, gait='gallop', horse_col=DARK,
                 driver=cast.hades('drive'), layer=L)
    label(sk, "chariot(team=4, gold, gallop) + hades('drive')", 420, 495)
    cast.chariot(sk, 1010, 470, 0.8, 1, team=4, gold=True, phase=0.6, gait='gallop', horse_col=GOLDW,
                 driver=cast.helios('drive'), layer=L + 60)
    label(sk, "Helios: horse_col GOLDW", 1260, 495)
    cast.chariot(sk, 1560, 470, 0.62, 1, team=2, gold=False, gait='stand', horse_col=CREAMW,
                 driver=cast.messenger('drive'), layer=L + 120)
    label(sk, "team=2, wood, standing", 1700, 495)
    cast.oxen_and_plough(sk, 230, 800, 0.75, 1, phase=0.3, gait='plod', layer=L + 200)
    label(sk, 'oxen_and_plough (plod)', 330, 825)
    cast.chariot(sk, 780, 790, 0.6, 1, team=2, gold=False, gait='stand', outline_only=True, layer=L + 260, reins=False)
    label(sk, 'outline_only (wedding cart overlay)', 920, 825)
    sk.on(L + 320)
    cast.pomegranate(sk, 1260, 690, r=70, cut=False)
    cast.pomegranate(sk, 1440, 690, r=70, cut=True)
    label(sk, 'pomegranate whole / cut=True', 1350, 790)
    for k in range(6):
        cast.seed(sk, 1600 + k * 30, 700, s=2.0, ghost=k > 0)
    label(sk, 'seed (one red, five ghost)', 1680, 740)
    cast.infant(sk, 1300, 900, 1.6, layer=L + 340)
    label(sk, 'infant', 1300, 950)
    cast.cradle(sk, 1520, 940, 1.0, glow=0.0, layer=L + 350)
    label(sk, 'cradle (liknon)', 1520, 970)
    cast.pithos(sk, 1770, 1000, 0.55, layer=L + 360)
    label(sk, 'pithos', 1770, 1030)
    save(render(sk), 'props_1.png')

    sk = Sketch(4)
    title(sk, 'Props 2: the narcissus, meadow flowers, wheat (ripe, bent, barren), seats, vessels, birds', 40, 30, 24)
    L = 10
    cast.narcissus(sk, 230, 560, 1.0, layer=L)
    label(sk, 'narcissus (a hundred pale blooms)', 230, 590)
    kinds = ['rose', 'crocus', 'violet', 'iris', 'hyacinth']
    for i, k in enumerate(kinds):
        cast.flowers(sk, 520 + i * 120, 560, k, s=1.3, n=3, spread=26, layer=L + 20 + 4 * i)
        label(sk, k, 520 + i * 120, 590)
    cast.wheat(sk, 1180, 560, 220, 7, layer=L + 50)
    cast.wheat(sk, 1340, 560, 220, 7, bent=True, layer=L + 52, seed=3)
    cast.wheat(sk, 1500, 560, 200, 6, barren=True, layer=L + 54, seed=5)
    label(sk, 'wheat / bent / barren', 1340, 590)
    cast.basket(sk, 1700, 520, 1.3, layer=L + 60)
    cast.basket(sk, 1760, 580, 1.0, spilled=True, layer=L + 62)
    label(sk, 'basket / spilled', 1740, 615)
    cast.stool(sk, 120, 1000, 1.0, layer=L + 70)
    cast.stool(sk, 280, 1000, 1.0, fleece=True, layer=L + 72)
    cast.throne_prop(sk, 470, 1000, 1.0, layer=L + 74)
    cast.couch(sk, 820, 1000, 1.0, layer=L + 76)
    label(sk, 'stool / fleece / throne / couch', 470, 1030)
    cast.sceptre(sk, 960, 1000, 300, layer=L + 78)
    cast.sceptre(sk, 1000, 1000, 260, finial='flower', layer=L + 79)
    cast.water_jar(sk, 1090, 1000, 1.4, layer=L + 80)
    cast.cup(sk, 1190, 1000, 1.4, layer=L + 82)
    cast.cup(sk, 1290, 1000, 1.4, kind='skyphos', layer=L + 84)
    cast.bowl(sk, 1430, 1000, 1.0, contents='kykeon', layer=L + 86)
    label(sk, 'sceptres / hydria / kylix / skyphos / bowl(kykeon)', 1200, 1030)
    cast.owl(sk, 1590, 1000, 1.4, layer=L + 90)
    cast.seabird(sk, 1720, 880, 1.3, wing=0.8, layer=L + 92)
    cast.seabird(sk, 1720, 960, 1.3, wing=-0.6, layer=L + 94)
    label(sk, 'owl / seabird', 1660, 1030)
    save(render(sk), 'props_2.png')

    sk = Sketch(5)
    title(sk, 'Props 3: close-up hands (big_hand), the Roman bust, radiance, vase-frieze silhouettes', 40, 30, 24)
    L = 10
    cast.big_hand(sk, 260, 300, 1.0, 'palm_up', L=300, flip=-1, seed=True, sleeve='dark', layer=L)
    label(sk, "big_hand('palm_up', seed=True, sleeve='dark')", 300, 420)
    cast.big_hand(sk, 720, 300, 1.0, 'fist', L=300, sleeve='dark', layer=L + 20)
    label(sk, "'fist' (the closed hand)", 760, 420)
    cast.big_hand(sk, 1140, 330, 1.0, 'cup', L=300, flip=-1, fruit=True, layer=L + 40)
    label(sk, "'cup', fruit=True (her hand lifts it)", 1180, 420)
    cast.big_hand(sk, 1560, 300, 1.0, 'half', L=300, layer=L + 60)
    label(sk, "'half' (closing)", 1600, 420)
    cast.roman_bust(sk, 200, 1000, 1.25, layer=L + 80)
    label(sk, 'roman_bust', 200, 1030)
    cast.radiance(sk, 560, 760, 40, 220, layer=L + 90)
    label(sk, 'radiance', 560, 1030)
    sk.on(L + 100)
    sk.wash(np.array([(760, 650), (1880, 650), (1880, 1000), (760, 1000)]), TERRA, 0.75)
    sk.add(np.array([(760, 660), (1880, 660)]), w=3)
    sk.add(np.array([(760, 990), (1880, 990)]), w=3)
    sk.on(L + 110)
    cast.put(sk, cast.silhouette(cast.girl('procession', role='villager')), 840, 980, 1.05)
    sk.on(L + 130)
    cast.put(sk, cast.silhouette(cast.demeter('torches')), 980, 980, 1.0)
    sk.on(L + 150)
    cast.put(sk, cast.silhouette(cast.zeus('enthroned')), 1160, 980, 1.0)
    sk.on(L + 170)
    cast.put(sk, cast.silhouette(cast.persephone('lifted')), 1320, 980, 1.0)
    G = cast.Fig()
    G.anchors = {}
    sk2 = None
    sk.on(L + 190)
    cast.put(sk, cast.silhouette(cast.horse(0.3, 'gallop')), 1640, 980, 1.0)
    label(sk, 'silhouette(fig): black figures on a terracotta band', 1320, 1030)
    save(render(sk), 'props_3.png')


def sheet_motion():
    sk = Sketch(6)
    dyn = []
    title(sk, 'Motion: walk_params / dynfig walk cycle (6 steps of one cycle, 0.19 s apart), gallop (6 phases), plod', 40, 30, 24)
    per = 1.15
    for k in range(6):
        u = k * per / 6
        x = 160 + k * 300
        dyn += cast.dynfig(u, cast.persephone, x, 360, 1.0, pose='walk', walk=per, layer=20 * k + 10)
        st, lf = cast.walk_params(u, per)
        label(sk, 'u=%.2f  stride %.2f' % (u, st), x, 385, 18)
    for k in range(6):
        u = k / (6 * 2.2)
        x = 170 + k * 300
        dyn += cast.gallop(u, x, 680, 0.8, layer=200 + 10 * k, col=DARK)
        label(sk, 'gallop u=%.3f' % u, x + 30, 705, 18)
    for k in range(3):
        u = k * 0.6
        dyn += cast.dynfig(u, cast.demeter, 200 + k * 260, 1010, 0.85, pose='torches', walk=per, layer=400 + 20 * k)
    label(sk, 'dynfig(demeter torches, walk=1.15)', 460, 1035, 18)
    for k in range(2):
        dyn += cast.plod(k * 0.9, 1180 + k * 400, 1000, 0.6, layer=500 + 60 * k)
    label(sk, 'plod (oxen)', 1380, 1035, 18)
    save(render(sk, dyn), 'motion_strip.png')


def sheet_night():
    sk = Sketch(7)
    dyn = []
    title(sk, 'Torches at night (night=0.72): flames in accent red over an ochre wash, each lifting the umber with glow()', 40, 30, 24)
    dyn += cast.dynfig(0.3, cast.demeter, 260, 980, 1.1, pose='torches', walk=1.15, layer=10)
    dyn += cast.dynfig(0.3, cast.hecate, 620, 980, 1.0, pose='stand_torch', layer=40)
    dyn += cast.dynfig(0.3, cast.girl, 900, 980, 1.0, pose='torch', role='initiate', variant=1, stride=0.4, layer=70)
    dyn += cast.dynfig(0.3, cast.girl, 1060, 980, 1.0, pose='procession', role='initiate', variant=2, stride=-0.3, layer=100)
    for k in range(4):
        dyn += cast.torch(0.3 + k * 0.17, 1300 + k * 90, 820 - 20 * (k % 2), 1.0, layer=150 + 10 * k, tilt=0.05 * (k - 1.5),
                          seed=k)
    label(sk, 'torch(u, x, y)', 1440, 1000)
    dyn += cast.flame(0.4, 1760, 900, 1.0, 200, size=1.8, tongues=5, glow_r=260)
    sk.on(190)
    sk.add(np.array([(1680, 905), (1840, 905)]), w=3)
    label(sk, 'flame(size=1.8, tongues=5): hearth', 1760, 1000)
    save(render(sk, dyn, night=0.72), 'torch_night.png', full=True)


def time_busiest():
    """one full 1920x1080 frame: the abduction group (4 galloping horses, chariot, Hades, Persephone) plus
    Demeter walking with two torches, at night"""
    best = []
    for rep in range(3):
        t0 = time.time()
        sk = Sketch(9)
        sk.on(10)
        its = cast.abduction_group(sk, 520, 980, 1.25, u=0.37, layer=10)
        its += cast.dynfig(0.37, cast.demeter, 1600, 980, 1.2, pose='torches', walk=1.15, layer=200)
        D, WF, R, LT = render_items(its, (1.0, 960, 540))
        arr = compose(D, WF, R, LT, night=0.7)
        best.append(time.time() - t0)
    if 'save' in sys.argv:
        save(arr, 'busiest_frame.png', full=True)
    print('busiest frame: %.2f s (best of 3; build + render + compose)' % min(best))
    return min(best)


def sheet_drawin():
    """fix round 2: how a figure inks in (head and hair first, with the main contours; fine lines last), every 0.1 s
    of a 1.2 s inking, and the Sun's team: two different horses, reins in both fists"""
    from ink2 import at_time
    sk = Sketch(11)
    title(sk, 'Draw-in (each figure squeezed into 1.2 s, frames every 0.1 s) and the Sun\'s chariot', 40, 30, 24)
    figs_ = [cast.persephone('stand'), cast.demeter('stand'), cast.hades('stand'),
             cast.demeter('radiant', arm_n=_A((78, -134), 'open', wrist=-0.35), arm_f=_A((-48, -138), 'open', wrist=0.35))]
    its = []
    for r, F in enumerate(figs_[:3]):
        for k in range(7):
            s2 = Sketch(20 + r)
            s2.on(10)
            cast.put(s2, F, 0, 0, 0.62, 1)
            s2.squeeze(0, 0.0, 1.2)
            u = 0.1 * (k + 1)
            for it in at_time(s2.items, u):
                P = it[1]
                if isinstance(P, np.ndarray):
                    P = P + np.array([110 + k * 150, 250 + r * 190])
                its.append((it[0], P) + tuple(it[2:]))
            label(sk, '%.1f s' % u, 110 + k * 150, 275 + r * 190, 16)
    sk.on(5)
    cast.put(sk, figs_[3], 1220, 650, 0.95, 1)
    label(sk, 'revealed: far arm from the back of the shoulder', 1260, 675, 16)
    sk.on(100)
    cast.chariot(sk, 1500, 1040, s=0.95, f=-1, team=2, gait='stand', horse_col=GOLDW, driver=cast.helios('rein_in'),
                 layer=100)
    dyn = cast.chariot_dyn(0.15, 140, 1040, s=0.95, f=1, team=2, gait='gallop', horse_col=GOLDW,
                           driver=cast.helios('drive'), layer=200)
    save(render(sk, list(its) + list(dyn)), 'drawin_chariot.png')


SHEETS = dict(drawin=sheet_drawin, figures=sheet_figures, busts=sheet_busts, props=sheet_props, motion=sheet_motion, night=sheet_night,
              time=time_busiest)

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS)
    for n in names:
        SHEETS[n]()
