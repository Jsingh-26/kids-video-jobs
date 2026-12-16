"""Contact sheets for cast.py, film 2 (Ragnarok): the human and god figures (plan 5b, F1-F10), their dressings, poses,
held props, busts, groups, the night and fire check, and the render time of the busiest frame.

    python3 demo_cast.py [sheet ...]      (no args: all sheets; names: odin seeress fhb loki thor young woman crowd
                                           lif busts groups props night motion time)

Writes JPEGs into /mnt/project-files/myths-in-ink/ragnarok/kit/cast/ (or $KIT_OUT_DIR). Sleipnir comes from the beasts
builder's beasts.py when it is there (else film 1's horse stands in)."""
import os
import sys
import math
import time
import numpy as np
import cast
from ink2 import Sketch, at_time, render_items, compose, to_image
from pal import DARK, UMBERW, OCHRE, STONE, GOLDH

OUT = os.environ.get('KIT_OUT_DIR', '/mnt/project-files/myths-in-ink/ragnarok/kit/cast')
W, H = 1920, 1080
try:
    import beasts
except Exception:          # the beasts module is another builder's; the sheets still work without it
    beasts = None


def save(arr, name, q=80):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    to_image(arr).save(p, quality=q, optimize=True)
    print('wrote', p, os.path.getsize(p) // 1024, 'KB')


def render(sk, dyn=(), cam=(1.0, 960, 540), night=0.0):
    its = at_time(sk.items, 1e9) + list(dyn)
    D, WF, R, LT = render_items(its, cam)
    return compose(D, WF, R, LT, night=night)


def grid(name, cells, per=6, s=1.0, cell_h=None, header='', night=0.0, label_size=21, top=90):
    """cells: list of (label, F) where F is a Fig (put at the cell's foot point) or a function (sk, x, y, s) -> dyn"""
    sk = Sketch(3)
    dyn = []
    nrow = (len(cells) + per - 1) // per
    ch = cell_h or (330 * s + 60)
    z = min(1.0, (H - top) / (nrow * ch))
    Wd, Hd = W / z, H / z
    for i, (lab, F) in enumerate(cells):
        r, c = divmod(i, per)
        x = Wd / per * (c + 0.5)
        y = top / z + ch * (r + 1) - 46
        sk.on(30 * i + 20)
        if callable(F):
            d = F(sk, x, y, s)
            if isinstance(d, list):
                dyn += d
        else:
            cast.put(sk, F, x, y, s)
        sk.on(9990)
        sk.text(lab, x, y + 26, size=label_size, font='serif_i', anchor='mm')
    sk.on(9990)
    sk.text(header, 60 / z, 46 / z, size=34 / z, font='serif_b', anchor='lm')
    save(render(sk, dyn, (z, Wd / 2, Hd / 2), night), name)


def horse_and(rider, gait='gallop', phase=0.3, back=0):
    """a cell: Sleipnir (beasts.py) or film 1's horse, with the rider put on its saddle"""
    def f(sk, x, y, s):
        L = sk.layer
        if beasts is not None:
            Hs = beasts.sleipnir(phase, gait)
            sk.on(L - 12)
            beasts.put(sk, Hs, x, y, s)
            sad = beasts.anchor(Hs, 'saddle', x, y, s)
        else:
            Hs = cast.horse(phase, gait)
            sk.on(L - 12)
            cast.put(sk, Hs, x, y, s)
            sad = (x - 6 * s, y - 186 * s)
        sk.on(L)
        cast.mount(sk, rider, sad, s)
    return f


# ----------------------------------------------------------------------------------------------- the sheets
def sheet_odin():
    P = ['stand', 'stand_over', 'walk', 'arms_raised', 'lean_in', 'speak', 'point', 'bend_whisper', 'kneel', 'mount',
         'charge', 'look_down']
    cells = [(p, cast.odin(p, stride=0.5 if p == 'walk' else 0.0, lift=(0, 8) if p == 'walk' else (0, 0))) for p in P]
    grid('01_odin.jpg', cells, per=6, cell_h=430, top=150, header='F1 Odin: cast.odin(pose)  (hat, one eye in shadow, cloak '
         'pinned at the right shoulder, the spear)')
    cells = [('ride', horse_and(cast.odin('ride'))), ('ride_spear', horse_and(cast.odin('ride_spear'))),
             ('ride_lean', horse_and(cast.odin('ride_lean'), phase=0.6)),
             ('ride_upright (stand)', horse_and(cast.odin('ride_upright'), gait='stand')),
             ('battle: stand', cast.odin('stand', battle=True)), ('battle: charge', cast.odin('charge', battle=True)),
             ('battle: ride_spear', horse_and(cast.odin('ride_spear', battle=True), phase=0.1)),
             ('battle: speak', cast.odin('speak', battle=True))]
    grid('02_odin_riding_battle.jpg', cells, per=4, cell_h=470, header="Odin riding (seat at local (0, 0): "
         "cast.mount(sk, rider, saddle)) and battle=True (ochre-gold helmet, mail)")


def sheet_seeress():
    cells = []
    for r in (0.15, 0.4, 0.7, 1.0):
        F = cast.seeress('rise')
        cells.append(('rise=%.2f' % r, (lambda F, r: lambda sk, x, y, s: cast.put_seeress(sk, F, x, y, s, rise=r))(F, r)))
    for p in ('speak', 'turn_away', 'watch', 'sink', 'hands'):
        F = cast.seeress(p if p != 'hands' else 'watch', hands=p == 'hands')
        r = 1.0 if p != 'sink' else 0.6
        cells.append((p if p != 'hands' else "watch, hands=True", (lambda F, r: lambda sk, x, y, s: cast.put_seeress(
            sk, F, x, y, s, rise=r))(F, r)))

    def grave(sk, x, y, s):
        F = cast.seeress('speak')
        sk.on(sk.layer)
        cast.put_seeress(sk, F, x + 10 * s, y, s, f=-1)
        sk.on(sk.layer + 30)
        cast.put(sk, cast.odin('lean_in'), x - 140 * s, y + 40 * s, s)
    cells.append(('at the grave: odin lean_in + seeress speak (f=-1)', grave))
    grid('03_seeress.jpg', cells, per=5, s=1.4, cell_h=440, header='F2 the Seeress: cast.seeress(pose) placed with '
         'cast.put_seeress(sk, F, x, turf_y, s, f, rise=0..1)')


def sheet_fhb():
    cells = [('frigg ' + p, cast.frigg(p)) for p in cast.POSES['frigg']]
    cells += [('balder ' + p, cast.balder(p, t=0.5)) for p in ('stand', 'smile', 'walk_with', 'fall', 'highseat',
                                                                'seated', 'look_down')]
    cells += [('hod ' + p, cast.hod(p)) for p in cast.POSES['hod']]
    grid('04_frigg_balder_hod.jpg', cells, per=8, s=0.95, cell_h=380, header='F3 Frigg, F4 Balder, F6 Hod (eyes always '
         'shut); the sprig is the accent green')
    cells = [('balder asleep', cast.balder('asleep')), ('balder bier', cast.balder('bier')),
             ('nanna lie (on the pyre)', cast.woman('lie', 'nanna')), ('balder fall t=1 (feet at x)', cast.balder('fall', t=1.0))]
    grid('04b_lying.jpg', cells, per=4, s=1.3, cell_h=300, header='Lying figures (hip at x=0, on y=0, head toward -x; '
         'f=-1 turns them)')


def sheet_loki():
    cells = [('loki ' + p, cast.loki(p, t=0.6)) for p in cast.POSES['loki']]
    cells += [('old_woman ' + p, cast.loki(p, dress='old_woman')) for p in ('stand', 'speak')]
    cells += [('oar: steer', cast.loki('steer', dress='oar'))]
    cells += [('bound: lie', cast.loki('lie', dress='bound')), ('bound: arch', cast.loki('arch', dress='bound'))]
    cells += [('thokk seated', cast.thokk('seated')), ('thokk stand', cast.thokk('stand'))]
    grid('05_loki_thokk.jpg', cells, per=8, s=0.95, cell_h=380, header="F5 Loki: dress='plain' | 'old_woman' | 'oar' "
         "(broken iron band) | 'bound' (three stones, iron bands); Thokk the giantess (cast.thokk)")


def sheet_thor():
    cells = [(p, cast.thor(p, t=0.6, stride=0.5 if p == 'walk' else 0.0)) for p in cast.POSES['thor']]
    cells += [('stagger (one of nine steps)', cast.thor('stagger', stride=-0.4))]

    def wade(sk, x, y, s):
        cast.put(sk, cast.thor('wade_net'), x, y, s, water=y - 70 * s)
        sk.on(sk.layer + 12)
        sk.add(np.array([(x - 120 * s, y - 70 * s), (x + 140 * s, y - 70 * s)]), w=2.0, a=0.8)
    cells.insert(2, ('wade_net in the river (put water=)', wade))
    grid('06_thor.jpg', cells, per=6, s=1.0, cell_h=420, header='F7 Thor: cast.thor(pose)  (broad, bearded, the '
         'short-hafted hammer)')


def sheet_young():
    cells = []
    for a in cast.YOUNG:
        for p in ('stand', 'walk', 'duel'):
            cells.append(('%s %s' % (a, p), cast.young_god(p, as_=a, stride=0.5 if p == 'walk' else 0.0)))
    grid('07_young_god.jpg', cells, per=8, s=0.95, cell_h=380, header="F8 the young god in eight dressings: "
         "cast.young_god(pose, as_=hermod|heimdall|freyr|tyr|vidar|vali|modi|magni)")
    cells = [('heimdall rise_horn', cast.young_god('rise_horn', as_='heimdall')),
             ('heimdall horn_slung', cast.young_god('horn_slung', as_='heimdall')),
             ('freyr stand (empty scabbard)', cast.young_god('stand', as_='freyr')),
             ('tyr duel (stump, sword left)', cast.young_god('duel', as_='tyr')),
             ('vidar foot_on_jaw', cast.young_god('foot_on_jaw', as_='vidar')),
             ('vidar stride_in', cast.young_god('stride_in', as_='vidar')),
             ('hermod step_forward', cast.young_god('step_forward', as_='hermod')),
             ('hermod speak', cast.young_god('speak', as_='hermod')),
             ('modi carry', cast.young_god('carry', as_='modi', stride=0.3)),
             ('magni fall t=0.5', cast.young_god('fall', as_='magni', t=0.5)),
             ('hermod ride', horse_and(cast.young_god('ride', as_='hermod'))),
             ('hermod ride_ring', horse_and(cast.young_god('ride_ring', as_='hermod'), gait='walk'))]
    grid('08_young_god_2.jpg', cells, per=6, s=1.0, cell_h=440, header='F8 the young god: the dressings\' own poses')


def sheet_woman():
    cells = []
    for a, p in [('plain', 'stand'), ('plain', 'walk'), ('plain', 'weep'), ('nanna', 'stand'), ('nanna', 'hand_chest'),
                 ('nanna', 'fold'), ('sigyn', 'stand'), ('sigyn', 'hold_bowl'), ('sigyn', 'bowl_high'),
                 ('sigyn', 'carry_bowl'), ('sigyn', 'turn_away'), ('hel', 'stand'), ('hel', 'enthroned'),
                 ('hel', 'raise_finger'), ('sun', 'drive'), ('daughter', 'drive')]:
        cells.append(('%s %s' % (a, p), cast.woman(p, as_=a, stride=0.5 if p == 'walk' else 0.0, t=0.7)))
    grid('09_woman.jpg', cells, per=8, s=1.0, cell_h=420, header='F9 the woman: cast.woman(pose, as_=nanna|sigyn|hel|'
         'sun|daughter|plain)  (apron dress, oval brooches, headcloth)')


def sheet_crowd():
    cells = []
    plan = [('god', 'ring', 0), ('god', 'ring', 3), ('god', 'aghast', 1), ('god', 'laugh', 2), ('goddess', 'ring', 0),
            ('goddess', 'weep', 1), ('goddess', 'walk', 2), ('warrior', 'march', 0), ('warrior', 'buckle', 2),
            ('giant', 'stand', 0), ('giant', 'walk', 1), ('farmer', 'axe', 0), ('farmer', 'weep', 1),
            ('farmwife', 'weep', 0), ('dead', 'seated_bowed', 0), ('dead', 'seated_bowed', 1), ('listener', 'seated', 0),
            ('listener', 'seated', 1), ('descendant', 'walk', 1), ('wanderer', 'stand', 0), ('bearer', 'carry', 0),
            ('crew', 'cinch', 1)]
    for r, p, v in plan:
        cells.append(('%s %s v%d' % (r, p, v), cast.crowd(r, p, v, stride=0.4 if p in ('walk', 'march') else 0.0)))
    grid('10_crowd.jpg', cells, per=11, s=0.9, cell_h=360, header="F10 the crowd: cast.crowd(role, pose, variant)",
         label_size=18)
    cells = [('god ring grey', cast.crowd('god', 'ring', 1, mode='grey')),
             ('goddess aghast grey', cast.crowd('goddess', 'aghast', 2, mode='grey')),
             ('warrior march grey', cast.crowd('warrior', 'march', 0, mode='grey', stride=0.4)),
             ('bearer carry grey', cast.crowd('bearer', 'carry', 2, mode='grey')),
             ('dead seated_bowed grey', cast.crowd('dead', 'seated_bowed', 0, mode='grey')),
             ('crew stand grey', cast.crowd('crew', 'stand', 3, mode='grey')),
             ('giant walk ink', cast.crowd('giant', 'walk', 0, mode='ink', stride=0.5)),
             ('messenger ride', horse_and(cast.crowd('messenger', 'ride', 2))),
             ('fire_rider ride_lean (ink)', horse_and(cast.crowd('fire_rider', 'ride_lean', 1, mode='ink'), phase=0.7)),
             ('warrior ride grey', horse_and(cast.crowd('warrior', 'ride', 3, mode='grey')))]
    grid('11_crowd_modes.jpg', cells, per=5, s=1.0, cell_h=470, header="the crowd in mode='grey' and mode='ink' "
         "(cast.shade works on any figure); riders")


def sheet_lif():
    cells = [('lif crouch', cast.lif('crouch', 'lif')), ('lifthrasir crouch', cast.lif('crouch', 'lifthrasir')),
             ('lif cup (the dew)', cast.lif('cup', 'lif')), ('lif walk', cast.lif('walk', 'lif', stride=0.4)),
             ('lifthrasir walk', cast.lif('walk', 'lifthrasir', stride=-0.4)),
             ('lif_pair crouch', lambda sk, x, y, s: cast.lif_pair(sk, x, y, s, 'crouch')),
             ('lif_pair walk', lambda sk, x, y, s: cast.lif_pair(sk, x, y, s, 'walk'))]
    for p in cast.POSES['vafthrudnir']:
        cells.append(('vafthrudnir ' + p, (lambda F: lambda sk, x, y, s: cast.put(sk, F, x, y, s * 0.56))(cast.vafthrudnir(p))))
    cells += [('three_thrones', lambda sk, x, y, s: cast.three_thrones(sk, x + 30 * s, y, s * 0.46))]
    cells += [('enthroned high speak', (lambda F: lambda sk, x, y, s: cast.put(sk, F, x, y, s * 0.75))(cast.enthroned('high', 'speak')))]
    grid('12_lif_giant_thrones.jpg', cells, per=6, s=1.15, cell_h=470, top=110, header='Lif and Lifthrasir (cast.lif, lif_pair); '
         'Vafthrudnir; High, Just-as-High and Third (cast.three_thrones)')


def sheet_busts():
    cells = []
    for w, e in [('odin', 'stern'), ('odin_battle', 'stern'), ('seeress', 'closed'), ('seeress', 'speak'),
                 ('frigg', 'calm'), ('balder', 'smile'), ('hod', 'calm'), ('loki', 'sly'), ('thor', 'stern'),
                 ('hel', 'stern'), ('heimdall', 'calm')]:
        cells.append(('%s, %s' % (w, e), cast.norse_bust(w, expr=e)))
    grid('13_busts.jpg', cells, per=6, s=0.6, cell_h=560, header='Busts: cast.norse_bust(who, expr)  (about 650 px at '
         's=1; profile)')


def sheet_groups():
    cells = [('balder_and_hod', lambda sk, x, y, s: cast.balder_and_hod(sk, x + 30 * s, y, s)),
             ('loki_guides_hod', lambda sk, x, y, s: cast.loki_guides_hod(sk, x + 30 * s, y, s)),
             ('sigyn_and_loki hold', lambda sk, x, y, s: cast.sigyn_and_loki(sk, x + 50 * s, y, s, pose='hold')),
             ('sigyn_and_loki away', lambda sk, x, y, s: cast.sigyn_and_loki(sk, x + 50 * s, y, s, pose='away'))]

    def surt_cell(sw):
        return lambda sk, x, y, s: cast.surt(sk, x - 40 * s, y, s * 0.62, 1, sw)
    cells += [('surt ' + sw, surt_cell(sw)) for sw in ('raised', 'swing', 'down')]

    def line(sk, x, y, s):
        L = sk.layer
        fs = [cast.crowd('god', 'buckle', 1), cast.crowd('god', 'cinch', 2), cast.young_god('horn_slung', as_='heimdall'),
              cast.thor('arm')]
        for i, F in enumerate(fs):
            sk.on(L + 14 * i)
            cast.put(sk, F, x - 150 * s + 100 * s * i, y, s * 0.8)
    cells += [('the gods arming (p76)', line)]
    grid('14_groups.jpg', cells, per=4, s=1.0, cell_h=480, header='Groups: balder_and_hod, loki_guides_hod, '
         'sigyn_and_loki; Surt (cast.surt: the sword is bare paper); a line of gods arming')


def sheet_props():
    sk = Sketch(5)
    dyn = []
    sk.on(9990)
    sk.text("Held things (drawn into a figure's hand) and close-up hands: cast.big_hand_norse(..., holding=...)", 60, 46,
            size=32, font='serif_b', anchor='lm')
    items = [('spear (Gungnir)', lambda F: cast._spear(F, (0, 0), -0.9, fwd=150, back=60, binding=True)),
             ('hammer', lambda F: cast._hammer(F, (0, 0), -1.2, k=1.2)),
             ('horn', lambda F: cast._tube(F, cast.smooth((0, 0), (40, -6), (80, -30), (100, -70), (104, -100)), 2.4, 13,
                                           cast.BONE, bands=(0.12, 0.55, 0.92))),
             ('bowl (full)', lambda F: cast._bowl_held(F, (0, -20), full=True, w=56)),
             ('sprig (green)', lambda F: cast._sprig(F, (0, 0), -1.3, L=60)),
             ('sword', lambda F: cast._sword(F, (0, 0), -0.9, L=110)),
             ('axe', lambda F: cast._axe(F, (0, 0), -1.0)),
             ('shield', lambda F: cast._shield(F, (0, -30), 40)),
             ('knife', lambda F: cast._knife(F, (0, 0), -0.4, L=40)),
             ('net', lambda F: cast._net(F, (40, -60), (-40, -60), drop=80)),
             ('oar', lambda F: cast._oar(F, (-30, -70), 1.2, L=70)),
             ('iron band, broken (x3)', lambda F: cast._wrist_band(F, (14, -10), 0.0)),
             ('arm ring (x3)', lambda F: cast._arm_ring(F, (24, -10), 0.0)),
             ('stump, Tyr (x3)', lambda F: cast._stump(F, (0, -10), 0.0, sc=1.0))]
    for i, (lab, fn) in enumerate(items):
        F = cast.Fig()
        F.anchors = {}
        fn(F)
        x = 110 + (i % 7) * 260
        y = 300 + (i // 7) * 270
        sk.on(40 + 10 * i)
        cast.put(sk, F, x, y, 1.6 if 'x3' not in lab else 4.0)
        sk.on(9990)
        sk.text(lab, x, y + 70, size=21, font='serif_i')
    for j, (h, pose, flip, ang) in enumerate([('sprig', 'grasp', 1, -0.3), ('sprig', 'palm_up', -1, -0.1),
                                              ('leaf', 'cup', -1, -0.1), ('piece', 'half', -1, -0.2),
                                              ('knife', 'grasp', 1, -0.2)]):
        x = 140 + 380 * j
        sk.on(400 + 40 * j)
        cast.big_hand_norse(sk, x, 950, 1.0, pose=pose, ang=ang, flip=flip, L=230, holding=h)
        sk.on(9990)
        sk.text('big hand: ' + h, x + 90, 1040, size=21, font='serif_i')
    save(render(sk, dyn), '15_props_hands.jpg')


def sheet_night():
    """the house night (umber, lifted by light): fire is ochre / umber wash with ink, never the accent"""
    sk = Sketch(9)
    dyn = []
    sk.on(5)
    sk.add(np.array([(0, 900), (1920, 900)]), w=3.0, a=0.6)
    F = cast.seeress('speak')
    sk.on(40)
    cast.put_seeress(sk, F, 1240, 900, 1.6, f=-1)
    sk.on(80)
    cast.put(sk, cast.odin('lean_in'), 980, 920, 1.6)
    sk.on(140)
    cast.put(sk, cast.crowd('listener', 'seated', 0), 300, 940, 1.3)
    dyn += cast.flame(0.4, 520, 930, s=1.3, layer=180, size=1.6, tongues=5, light=0.85, glow_r=330)
    sk.on(200)
    cast.surt(sk, 1700, 960, 1.0, -1, 'raised')
    sk.on(9990)
    sk.text('Night (umber 0.72): Odin and the Seeress, a hearth flame (ochre / umber, no accent ink), Surt', 60, 46,
            size=32, font='serif_b', anchor='lm')
    save(render(sk, dyn, night=0.72), '16_night_fire.jpg', q=82)


def sheet_motion():
    cells = []
    for k in range(6):
        st, lf = cast.walk_params(k * 1.15 / 6)
        cells.append(('odin walk %d/6' % k, cast.odin('walk', stride=st, lift=lf)))
    for k, t in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        cells.append(('balder fall t=%.2f' % t, cast.balder('fall', t=t)))
    for t in (0.0, 0.5, 1.0):
        cells.append(('nanna fold t=%.1f' % t, cast.woman('fold', 'nanna', t=t)))
    for k in range(4):
        st, lf = cast.walk_params(k * 1.15 / 4)
        cells.append(('frigg walk' if False else 'hod walk %d/4' % k, cast.hod('walk', stride=st, lift=lf)))
    grid('17_motion.jpg', cells, per=9, s=0.9, cell_h=390, header='Motion: walk cycles (cast.walk_params / dynfig), '
         'the fall (t = 0..1), Nanna folding')


def time_busiest():
    """the busiest single frame: the ring of gods (16 crowd figures) around Balder, Hod and Loki, with the sprig"""
    sk = Sketch(1)
    L = 20
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        x = 960 + 760 * math.cos(a)
        y = 700 + 190 * math.sin(a)
        sk.on(L + 3 * int(y))
        cast.put(sk, cast.crowd('god' if i % 3 else 'goddess', 'aghast' if i % 2 else 'ring', i % 6), x, y,
                 0.7 + 0.3 * (y - 510) / 380, 1 if math.cos(a) < 0 else -1)
    sk.on(L + 3 * 760)
    cast.put(sk, cast.balder('fall', t=0.4), 1010, 760, 1.05)
    cast.loki_guides_hod(sk, 560, 980, 1.25, layer=L + 3 * 980)
    its = at_time(sk.items, 1e9)
    best = 1e9
    for _ in range(3):
        t0 = time.time()
        D, WF, R, LT = render_items(its, (1.0, 960, 540))
        arr = compose(D, WF, R, LT)
        best = min(best, time.time() - t0)
    save(arr, '18_busiest_frame.jpg')
    print('busiest frame (%d items): %.2f s' % (len(its), best))
    return best


SHEETS = dict(odin=sheet_odin, seeress=sheet_seeress, fhb=sheet_fhb, loki=sheet_loki, thor=sheet_thor,
              young=sheet_young, woman=sheet_woman, crowd=sheet_crowd, lif=sheet_lif, busts=sheet_busts,
              groups=sheet_groups, props=sheet_props, night=sheet_night, motion=sheet_motion, time=time_busiest)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        SHEETS[n]()
