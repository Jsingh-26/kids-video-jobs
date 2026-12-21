"""Contact sheets for cast_eg.py (film 3, Isis and Osiris: the cast, design.md 5a F1-F8).

    python3 demo_cast_eg.py [sheet ...]     (no args: all sheets; names: f1 f2 f3 f3p f4 f4p f5 f6 f6p busts f7 f8
                                             groups middraw dyn phone silhouette time)

Writes JPEGs (quality 85) into $KIT_OUT_DIR or /tmp/kit/cast_eg. Every figure, dressing and pose at its final
state; the mid-draw sheet shows a group at four times while inking; dyn shows the moving poses frame by frame;
phone is a typical frame at 1/4 size; silhouette shows each god's head as a flat ink silhouette at 48 px."""
import os
import sys
import time
import numpy as np
from PIL import Image
import cast
import cast_eg as E
from ink2 import Sketch, at_time, render_items, compose, to_image

OUT = os.environ.get('KIT_OUT_DIR', '/tmp/kit/cast_eg')
W, H = 1920, 1080


def save(arr_or_img, name, q=85):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    im = arr_or_img if isinstance(arr_or_img, Image.Image) else to_image(arr_or_img)
    im.save(p, quality=q, optimize=True)
    print('wrote', p, os.path.getsize(p) // 1024, 'KB')
    return im


def render(sk, dyn=(), cam=(1.0, 960, 540), u=1e9, night=0.0):
    its = at_time(sk.items, u) + list(dyn)
    D, WF, R, LT = render_items(its, cam)
    return compose(D, WF, R, LT, night=night)


def grid(name, cells, per=6, s=1.0, cell_h=None, header='', top=90, ground=True):
    """cells: (label, who, pose, kw) or (label, callable(sk, x, y, s) -> dyn list). A ground line under each."""
    sk = Sketch(3)
    dyn = []
    nrow = (len(cells) + per - 1) // per
    ch = cell_h or (360 * s + 70)
    z = min(1.0, (H - top) / (nrow * ch))
    Wd, Hd = W / z, H / z
    for i, c in enumerate(cells):
        r, k = divmod(i, per)
        x = Wd / per * (k + 0.5)
        y = top / z + ch * (r + 1) - 50
        sk.on(9000)
        if ground:
            sk.add(np.array([(x - Wd / per * 0.42, y), (x + Wd / per * 0.42, y)]), w=1.4, a=0.5)
        sk.on(40 * i + 20)
        if callable(c[1]):
            d = c[1](sk, x, y, s)
            if isinstance(d, list):
                dyn += d
        else:
            lab, who, pose, kw = c
            kw = dict(kw)
            E.place(sk, who, pose, x, y, s * kw.pop('sc', 1.0), kw.pop('face', 1), **kw)
        sk.on(9990)
        sk.text(c[0], x, y + 28, size=22, font='serif_i', anchor='mm')
    sk.on(9990)
    sk.text(header, 60 / z, 46 / z, size=34 / z, font='serif_b', anchor='lm')
    t = time.time()
    arr = render(sk, dyn, (z, Wd / 2, Hd / 2))
    print(f'  {name}: render {time.time() - t:.2f} s')
    return save(arr, name)


def sheet_f1():
    c = [(p, 'osiris', p, {}) for p in ('stand', 'teach', 'walk', 'stride', 'look_down', 'kneel', 'seated', 'enthroned')]
    c += [('walk (stride -0.5)', 'osiris', 'walk', dict(stride=-0.5, lift=(0, 6))),
          ('lower t=0', 'osiris', 'lower', dict(t=0.0)), ('lower t=0.5', 'osiris', 'lower', dict(t=0.5)),
          ('lower t=1', 'osiris', 'lower', dict(t=1.0)), ('skin=dark (p48)', 'osiris', 'stand', dict(skin='dark')),
          ('enthroned, dark', 'osiris', 'enthroned', dict(skin='dark'))]
    c += [('recline (couch)', lambda sk, x, y, s: E.place(sk, 'osiris', 'recline', x - 40, y, s * 0.9) and None),
          ('lie', lambda sk, x, y, s: E.place(sk, 'osiris', 'lie', x, y, s * 0.9) and None)]
    grid('f1_osiris_living.jpg', c, per=6, s=0.95, header='F1 Osiris, the living king: atef crown, divine beard, collar, kilt')


def sheet_f2():
    c = [('stand (plinth)', 'osiris_dead', 'stand', {}), ('enthroned (block throne)', 'osiris_dead', 'enthroned', {}),
         ('bust', 'osiris_bust', 'bust', dict(sc=0.42))]
    c += [('bier', lambda sk, x, y, s: E.place(sk, 'osiris_dead', 'bier', x, y, s * 0.8) and None),
          ('wake t=0.5', lambda sk, x, y, s: E.place(sk, 'osiris_dead', 'wake', x, y, s * 0.8, t=0.5) and None),
          ('wake t=1', lambda sk, x, y, s: E.place(sk, 'osiris_dead', 'wake', x, y, s * 0.8, t=1.0) and None),
          ('lie (no bier)', lambda sk, x, y, s: E.place(sk, 'osiris_dead', 'lie', x, y, s * 0.8) and None)]
    grid('f2_osiris_dead.jpg', c, per=4, s=1.0, header='F2 Osiris, lord of the dead: mummiform, crook and flail, atef')


def sheet_f3():
    c = [(a, 'goddess', 'stand', dict(as_=a)) for a in ('isis', 'nephthys', 'hathor', 'neith', 'byblos')]
    c += [('isis: mourning', 'isis', 'mourn', dict(dress='mourning')), ('isis: old woman', 'isis', 'stand', dict(dress='old')),
          ('old woman walking', 'isis', 'walk', dict(dress='old', stride=0.4)), ('isis: girl', 'isis', 'stand', dict(dress='girl')),
          ('girl pointing', 'isis', 'point', dict(dress='girl')), ('queen of Byblos speaks', 'queen_byblos', 'speak', {}),
          ('hathor seated', 'hathor', 'seated', {})]
    grid('f3_goddess_dressings.jpg', c, per=6, s=1.0, header='F3 the goddess: Isis, Nephthys, Hathor, Neith, Queen of Byblos; Isis disguised')


def sheet_f3p():
    c = [(p, 'isis', p, {}) for p in E.G_POSES if p not in ('lie', 'paddle')]
    c += [('paddle t=0', 'isis', 'paddle', dict(t=0.0)), ('paddle t=0.5', 'isis', 'paddle', dict(t=0.5)),
          ('lie', lambda sk, x, y, s: E.place(sk, 'isis', 'lie', x, y, s * 0.9) and None),
          ('nephthys kneel_mourn', 'nephthys', 'kneel_mourn', {}), ('nephthys arm_out', 'nephthys', 'arm_out', {})]
    grid('f3_isis_poses.jpg', c, per=6, s=1.0, header='F3 poses (Isis; Nephthys mirrors her at the bier)')


def sheet_f4():
    c = [(h, 'god', 'stand', dict(head=h)) for h in ('set', 'horus', 'anubis', 'thoth', 'ra', 'plain')]
    c += [(h + ' (left)', 'god', 'speak', dict(head=h, face=-1)) for h in ('set', 'horus', 'anubis', 'thoth', 'ra', 'plain')]
    grid('f4_god_heads.jpg', c, per=6, s=1.0, header='F4 the god rig, six heads: Set, Horus, Anubis, Thoth, Ra, Shu')


def sheet_f4p():
    heads = {'stride': 'horus', 'walk': 'anubis', 'argue': 'set', 'speak': 'thoth', 'teach': 'plain', 'point': 'horus',
             'seated': 'thoth', 'kneel': 'anubis', 'bend': 'anubis', 'write': 'thoth', 'spear': 'set', 'bound': 'set',
             'crowned': 'horus', 'lead': 'horus', 'enthroned': 'ra', 'look_down': 'set', 'turn': 'plain', 'rise': 'thoth',
             'lean_read': 'ra', 'stand': 'set'}
    c = [(f'{p} ({h})', 'god', p, dict(head=h, t=0.75 if p in ('rise', 'bend') else 1.0 if p != 'argue' else 0.25))
         for p, h in heads.items()]
    c += [('lie (set)', lambda sk, x, y, s: E.place(sk, 'set', 'lie', x, y, s * 0.85) and None)]
    grid('f4_god_poses.jpg', c, per=7, s=0.95, header='F4 poses')


def sheet_f5():
    c = [(p, 'horus_child', p, dict(sc=1.6)) for p in ('stand', 'finger_lips', 'walk', 'seated')]
    c += [('lie (stung)', lambda sk, x, y, s: E.place(sk, 'horus_child', 'lie', x, y, s * 1.5) and None),
          ('in Isis\'s arms', 'isis', 'hold_child', {}), ('nursed', 'isis', 'nurse', {})]
    grid('f5_horus_child.jpg', c, per=7, s=1.0, header='F5 Horus the Child: side-lock, finger at the lips')


def sheet_f6():
    roles = list(E.MORTALS)
    c = [(r, r, 'stand', dict(mode='ink' if r == 'conspirator' else 'line')) for r in roles]
    c += [('conspirator (grey)', 'conspirator', 'walk', dict(mode='grey', stride=0.4)),
          ('man variant 1', 'man', 'stand', dict(variant=1)), ('man variant 2', 'man', 'walk', dict(variant=2, stride=0.4))]
    grid('f6_mortals.jpg', c, per=7, s=1.0, header='F6 mortals: roles')


def sheet_f6p():
    c = [(p, 'man', p, {}) for p in ('walk', 'cup', 'run_lid', 'carry', 'point', 'bow', 'led', 'speak', 'seated')]
    c += [('pole (ferryman) t=0', 'ferryman', 'pole', dict(t=0.0)), ('pole t=0.5', 'ferryman', 'pole', dict(t=0.5)),
          ('child points', 'child', 'point', {}), ('maid walks', 'maid', 'walk', dict(stride=0.4)),
          ('ani bows', 'ani', 'bow', {}),
          ('recline (guest)', lambda sk, x, y, s: E.place(sk, 'guest', 'recline', x - 40, y, s * 0.9) and None),
          ('run_lid (ink)', 'conspirator', 'run_lid', dict(mode='ink'))]
    grid('f6_mortal_poses.jpg', c, per=8, s=1.0, header='F6 mortals: poses')


def sheet_busts():
    c = [('Plutarch', 'plutarch', 'bust', dict(sc=0.55)), ('Herodotus', 'herodotus', 'bust', dict(sc=0.55)),
         ('Osiris (bust)', 'osiris_bust', 'bust', dict(sc=0.55)), ('Plutarch speaks', 'plutarch', 'bust', dict(sc=0.55, expr='speak'))]
    grid('f6_busts.jpg', c, per=4, s=1.0, cell_h=460, header='Busts: the Greek writers, and Osiris')


def sheet_f7():
    sk = Sketch(3)
    sk.on(20)
    E.ennead(sk, 140, 470, 0.8, face=-1)
    sk.on(400)
    E.ennead(sk, 140, 1000, 0.8, face=-1, read=1.0, rise=None)
    sk.on(9990)
    sk.text('F7 the Ennead: seated (Ra at the head, larger)', 60, 40, size=30, font='serif_b', anchor='lm')
    sk.text('all leaning in to read the letter', 60, 560, size=30, font='serif_b', anchor='lm')
    save(render(sk), 'f7_ennead.jpg')
    sk = Sketch(3)
    sk.on(20)
    E.ennead(sk, 140, 470, 0.8, face=-1, poses=['seated', 'turn', 'seated', 'turn', 'seated', 'seated', 'turn', 'seated', 'seated'])
    sk.on(400)
    E.ennead(sk, 140, 1000, 0.8, face=-1, rise=3, t_rise=1.0)
    sk.on(9990)
    sk.text('turning heads', 60, 40, size=30, font='serif_b', anchor='lm')
    sk.text('one rising (Geb, t=1)', 60, 560, size=30, font='serif_b', anchor='lm')
    save(render(sk), 'f7_ennead_variants.jpg')


def sheet_f8():
    sk = Sketch(3)
    sk.on(20)
    E.judges(sk, 80, 300, 1.2, n=42, rows=1, width=1760, t0=0.0, dur=4.0)
    E.judges(sk, 80, 700, 1.4, n=42, rows=3, width=1000, t0=0.0, dur=4.0)
    sk.on(9990)
    sk.text('F8 the forty-two judges: one strip, or three rows', 60, 40, size=30, font='serif_b', anchor='lm')
    arr_mid = render(sk, u=2.0)
    save(render(sk), 'f8_judges.jpg')
    save(arr_mid, 'f8_judges_mid_t2.jpg')


def sheet_groups():
    sk = Sketch(3)
    sk.on(20)
    E.four_bearers(sk, 420, 520, 0.9)
    sk.on(200)
    E.lead_pair(sk, 1500, 520, 1.0)
    sk.on(300)
    E.conspirators(sk, 480, 1000, 0.62, n=12, radius=330)
    sk.on(600)
    E.conspirators(sk, 1400, 1000, 0.62, n=12, radius=330, close=0.6)
    sk.on(9990)
    for (x, y, t) in ((60, 40, 'four bearers, the chest on their poles'), (1100, 40, 'Horus leads Ani by the hand'),
                      (60, 600, 'conspirators: the ring'), (1100, 600, 'the ring closes (close=0.6)')):
        sk.text(t, x, y, size=28, font='serif_b', anchor='lm')
    save(render(sk), 'groups.jpg')


def sheet_middraw():
    """a group inked together from t=0: four times while drawing, and the final state"""
    def scene():
        sk = Sketch(5)
        sk.on(0)
        sk.add(np.array([(80, 900), (1840, 900)]), w=2.0, a=0.7)
        E.place(sk, 'osiris', 'enthroned', 420, 900, 1.3, t0=0.0, layer=20)
        E.place(sk, 'isis', 'stand', 760, 900, 1.3, t0=0.0, layer=40)
        E.place(sk, 'set', 'argue', 1120, 900, 1.3, face=-1, t0=0.0, layer=60, t=0.25)
        E.place(sk, 'anubis', 'stand', 1460, 900, 1.3, face=-1, t0=0.0, layer=80)
        return sk
    sk = scene()
    print('  drawing ends at', round(sk.end(), 2), 's')
    ims = []
    for u in (0.4, 1.0, 1.8, 1e9):
        ims.append(to_image(render(sk, u=u)).resize((960, 540)))
    out = Image.new('RGB', (1920, 1080), 'white')
    for i, im in enumerate(ims):
        out.paste(im, ((i % 2) * 960, (i // 2) * 540))
    save(out, 'middraw_t04_t10_t18_final.jpg')
    sk2 = Sketch(5)
    E.place(sk2, 'ra', 'stand', 600, 950, 1.5, t0=0.0, layer=20, dur=1.2)
    E.place(sk2, 'thoth', 'write', 1200, 950, 1.5, t0=0.0, layer=40, dur=1.2)
    ims = [to_image(render(sk2, u=u)).resize((960, 540)) for u in (0.3, 0.6, 0.9, 1e9)]
    out = Image.new('RGB', (1920, 1080), 'white')
    for i, im in enumerate(ims):
        out.paste(im, ((i % 2) * 960, (i // 2) * 540))
    save(out, 'middraw_dur12_t03_t06_t09_final.jpg')


def sheet_dyn():
    rows = [('walk', 'osiris', {}), ('walk', 'isis', {}), ('argue', 'set', {}), ('paddle', 'isis', {}),
            ('pole', 'ferryman', {}), ('bend', 'anubis', {}), ('run_lid', 'conspirator', dict(mode='ink'))]
    n = 6
    sk = Sketch(3)
    dyn = []
    z = 0.62
    Wd, Hd = W / z, H / z
    ch = Hd / len(rows)
    for r, (pose, who, kw) in enumerate(rows):
        per = E.DYN_PERIOD.get(pose, 2.0)
        y = ch * (r + 1) - 24
        sk.on(9990)
        sk.text(f'{who} {pose}', 20, y - ch * 0.5, size=30, font='serif_i', anchor='lm')
        for k in range(n):
            u = per * k / n
            x = 330 + k * (Wd - 400) / n
            dyn += E.place_dyn(u, who, pose, x, y, 0.62, 1, layer=20 + 30 * (r * n + k), **kw)
            sk.on(0)
            sk.add(np.array([(x - 90, y), (x + 120, y)]), w=1.2, a=0.4)
    t = time.time()
    save(render(sk, dyn, (z, Wd / 2, Hd / 2)), 'dyn_cycles.jpg')
    print(f'  dyn: {time.time() - t:.2f} s')


def sheet_phone():
    """a typical frame (figures at shot size) rendered at full size, then shrunk to 1/4 (480 x 270)"""
    sk = Sketch(3)
    sk.on(0)
    sk.add(np.array([(40, 940), (1880, 940)]), w=2.2, a=0.8)
    xs = np.linspace(170, 1750, 7)
    for i, (who, pose, kw) in enumerate([('set', 'stand', {}), ('horus', 'stand', {}), ('anubis', 'stand', {}),
                                          ('thoth', 'stand', {}), ('ra', 'stand', {}), ('isis', 'stand', {}),
                                          ('osiris', 'stand', {})]):
        E.place(sk, who, pose, xs[i], 940, 1.55, layer=20 + 20 * i, **kw)
    im = to_image(render(sk))
    save(im, 'phone_full.jpg')
    save(im.resize((480, 270), Image.LANCZOS), 'phone_test_quarter.jpg')
    # second: a mid shot of the trial (the bench) at 1/4
    sk = Sketch(3)
    E.ennead(sk, 150, 900, 1.0, face=-1, layer=20)
    E.place(sk, 'set', 'argue', 1500, 980, 1.1, face=-1, layer=400, t=0.25)
    E.place(sk, 'horus', 'stand', 1750, 980, 1.1, face=-1, layer=420)
    im = to_image(render(sk))
    save(im.resize((480, 270), Image.LANCZOS), 'phone_test_quarter_tribunal.jpg')


def sheet_silhouette():
    """each god head as a flat ink silhouette with the head 48 px tall (the phone rule), plus the line versions"""
    sk = Sketch(3)
    heads = ('set', 'horus', 'anubis', 'thoth', 'ra', 'plain')
    s = 48.0 / (2 * cast.HEAD_R * E.HEAD_K * 1.04)
    for i, h in enumerate(heads):
        x = 160 + i * 300
        E.place(sk, 'god', 'stand', x, 470, s, layer=20 + 20 * i, mode='ink', head=h)
        E.place(sk, 'god', 'stand', x, 1000, s, layer=200 + 20 * i, head=h)
        sk.on(9990)
        sk.text(h, x, 500, size=24, font='serif_i')
    sk.text('flat silhouettes, animal head 48 px high (as on a phone); below, the same in line', 40, 40, size=28,
            font='serif_b', anchor='lm')
    save(render(sk), 'silhouette_48px.jpg')


def sheet_time():
    """the busiest frame: the Ennead + four figures + a walking dyn figure, full size"""
    sk = Sketch(3)
    E.ennead(sk, 150, 600, 0.9, face=-1, layer=20)
    for i, who in enumerate(('isis', 'set', 'horus', 'thoth')):
        E.place(sk, who, 'stand', 300 + 400 * i, 1040, 1.0, layer=400 + 20 * i)
    ts = []
    for k in range(3):
        t = time.time()
        dyn = E.place_dyn(0.3 * k, 'osiris', 'walk', 1700, 1040, 1.0, layer=600)
        render(sk, dyn)
        ts.append(time.time() - t)
    print(f'  TIME busiest frame (ennead + 5 figures, one rebuilt per frame): {min(ts):.2f}-{max(ts):.2f} s/frame')
    t = time.time()
    for k in range(5):
        E.place_dyn(0.2 * k, 'osiris', 'walk', 1700, 1040, 1.0, layer=600)
    print(f'  TIME place_dyn build alone: {(time.time() - t) / 5:.3f} s')


SHEETS = dict(f1=sheet_f1, f2=sheet_f2, f3=sheet_f3, f3p=sheet_f3p, f4=sheet_f4, f4p=sheet_f4p, f5=sheet_f5,
              f6=sheet_f6, f6p=sheet_f6p, busts=sheet_busts, f7=sheet_f7, f8=sheet_f8, groups=sheet_groups,
              middraw=sheet_middraw, dyn=sheet_dyn, phone=sheet_phone, silhouette=sheet_silhouette, time=sheet_time)

if __name__ == '__main__':
    names = sys.argv[1:] or list(SHEETS)
    for n in names:
        print(n)
        SHEETS[n]()
