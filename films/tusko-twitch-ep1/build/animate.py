"""Bake the whole episode from the frame plan into the scene: characters, props and camera.
Usage (inside scene build): import animate; animate.bake(sc, setobjs, tu_rig, tw_rig, frames=range(...))"""
import math, re
import numpy as np
import bpy
from mathutils import Vector, Quaternion, Matrix, Euler
import planload
import controls as CT
from tracks import Channel, Discrete, parse_pop, pop_value, parse_cycle, smooth, N_FRAMES

R = math.radians
S_PT = Vector((0, 0, 0))
TW_CENTRE_Z = 0.11

# ----------------------------------------------------------------------------- plan -> tracks

class CharTracks:
    def __init__(self, who):
        self.who = who
        self.ch = {k: Channel(k) for k in ('p', 'face', 'head', 'bp', 'lids', 'brow', 'ss', 'puff', 'lidsL', 'lidsR')}
        self.disc = {k: Discrete(k) for k in ('pose', 'mouth', 'eye')}
        self.pops = []
        self.cycles = []
        self.attach = []        # (f, spec or 'OFF')
        self.notes = []         # (f, text, key)
        self.limbs = []         # (f, text)
        self.refc = set()       # frames whose p is a body-centre position


def load_tracks():
    plan = planload.load()
    T = {'TU': CharTracks('TU'), 'TW': CharTracks('TW')}
    beats = {b['id']: b for b in plan}
    for b in plan:
        for k in b.get('keys', []):
            c = k.get('c')
            if c not in T:
                continue
            t = T[c]
            f = int(k['f'])
            interp = k.get('interp')
            if interp:
                interp = 'lin' if 'lin' in str(interp) else ('step' if 'step' in str(interp) else None)
            if 'p' in k and isinstance(k['p'], list):
                t.ch['p'].add(f, k['p'], interp)
                if k.get('ref') == 'c':
                    t.refc.add(f)
            if 'face' in k and isinstance(k['face'], (int, float)):
                t.ch['face'].add(f, k['face'], interp)
            if 'head' in k and isinstance(k['head'], list):
                t.ch['head'].add(f, k['head'])
            for nm in ('bp', 'brow', 'ss', 'puff'):
                if nm in k and isinstance(k[nm], (int, float)):
                    t.ch[nm].add(f, k[nm], interp if nm in ('ss',) else None)
            if 'lids' in k:
                v = k['lids']
                if isinstance(v, (int, float)):
                    t.ch['lidsL'].add(f, v); t.ch['lidsR'].add(f, v)
                else:
                    s = str(v)
                    if 'right' in s:
                        t.ch['lidsR'].add(f, 1.0)
                    if 'left' in s:
                        t.ch['lidsL'].add(f, 1.0)
                    if "right (camera-side) eye 1, left 0" in s:
                        t.ch['lidsL'].add(f, 0.0)
                    if "left (camera-side) eye 1, right 0" in s:
                        t.ch['lidsR'].add(f, 0.0)
            if 'pose' in k:
                t.disc['pose'].add(f, str(k['pose']), 6)
            if 'mouth' in k:
                t.disc['mouth'].add(f, str(k['mouth']), 3)
            if 'eye' in k:
                t.disc['eye'].add(f, str(k['eye']), 4)
            if 'pop' in k:
                p = parse_pop(k['pop'])
                if p:
                    t.pops.append((f, p))
            if 'cycle' in k:
                t.cycles.append(parse_cycle(k['cycle'], f))
            if 'attach' in k:
                t.attach.append((f, str(k['attach'])))
            if 'note' in k:
                t.notes.append((f, str(k['note']), k))
            if 'limbs' in k:
                t.limbs.append((f, str(k['limbs'])))
    # Twitch body-centre keys -> root keys. Centre mode starts at a key marked ref: c and runs until
    # a key puts his feet back on the ice (z == 0) or he is attached.
    ks = T['TW'].ch['p'].keys
    mode = False
    att = {f for f, _ in T['TW'].attach}
    for i, (f, v, it) in enumerate(ks):
        if v[2] == 0.0 or (f in att and f not in T['TW'].refc):
            mode = False
        if f in T['TW'].refc:
            mode = True
        if mode or (0.0 < v[2] < 0.1):
            ks[i] = (f, (v[0], v[1], v[2] - TW_CENTRE_Z), it)
    INTENT = {('TW', 776), ('TW', 2242)}
    for who, t in T.items():
        ks = t.ch['face'].keys
        for i in range(1, len(ks)):
            f, v, it = ks[i]
            pv = ks[i - 1][1][0]
            if (who, f) in INTENT:
                continue
            d = v[0] - pv
            if abs(d) > 180:
                v2 = v[0] - 360 * round(d / 360.0)
                ks[i] = (f, (v2,), it)
    return plan, beats, T


# ----------------------------------------------------------------------------- per-beat rules (paths etc.)

def arc_pos(f):
    """B02d-B03a arc: straight (3.0,0)->(3.6,0) f1060-1075, then circle centre (3.6,1.6) r 1.6."""
    if f <= 1075:
        t = (f - 1060) / 15.0
        return Vector((3.0 + 0.6 * t, 0, 0)), 0.0
    h = 1.4424 * (f - 1075)
    hr = R(h)
    p = Vector((3.6 + 1.6 * math.sin(hr), 1.6 - 1.6 * math.cos(hr), 0))
    return p, h + 10 * math.sin(R((f - 1075) * 12))


def ball_radius(f):
    pts = [(2500, 0.05), (2560, 0.12), (2620, 0.22), (2680, 0.34), (2720, 0.42), (2740, 0.46), (2800, 0.55)]
    if f <= pts[0][0]:
        return 0.05
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        if f <= b:
            return ra + (rb - ra) * (f - a) / (b - a)
    return 0.55


def ball_centre(f):
    """(centre xy, heading deg) of the snowball."""
    if f < 2492:
        return None
    if f <= 2500:
        return Vector((-4.6, 0.40)), 0.0
    if f <= 2740:
        t = (f - 2500) / 240.0
        # ease-in 30 f then constant
        if f < 2530:
            q = 360 * (0.5 * ((f - 2500) / 30.0) ** 2 * 30 / 225.0)
        else:
            q = 360 * ((15 + (f - 2530)) / 225.0)
        qr = R(q)
        return Vector((-4.6 + 1.2 * math.sin(qr), 1.6 - 1.2 * math.cos(qr) - 0.0)), q
    if f <= 2990:
        x = -4.6 + 0.0296 * (f - 2740)
        y = 0.40 - 0.0649 * (x + 4.6)
        return Vector((x, y)), math.degrees(math.atan2(-0.0649, 1.0))
    if f <= 3172:
        h = -1.286 * (f - 2990)
        hr = R(h)
        return Vector((2.8 - 1.4 * math.sin(hr), -1.48 + 1.4 * math.cos(hr))), h
    return Vector((1.83, -2.49)), -233.0


def tu_spin_face(f):
    if 1800 <= f <= 2344:
        return 228 + 6.2 * (f - 1800)
    if 2344 < f <= 2440:
        t = (f - 2344) / 96.0
        return 228 + 6.2 * 544 + 6.2 * 96 * (t - t * t / 2)
    return None


TU_FACE_KEYS_B08B = {4510: 3780, 4552: 3440, 4580: 3800, 4602: 4160, 4620: 4520, 4634: 4880, 4690: 6560}


def raft_centre(f):
    keys = [(5267, (0, 0)), (5420, (0, 0.0)), (5460, (0, 0.15)), (5520, (0, 0.80)), (5600, (0, 2.60)),
            (5680, (0.5, 5.2)), (5760, (1.6, 8.6)), (5880, (3.6, 14.0))]
    if f <= keys[0][0]:
        return Vector((0, 0, 0))
    for (a, pa), (b, pb) in zip(keys, keys[1:]):
        if f <= b:
            t = smooth((f - a) / (b - a)) if b - a < 100 else (f - a) / (b - a)
            return Vector((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, 0))
    return Vector((3.6, 14.0, 0))


def raft_bob(f):
    if 5400 <= f < 5412:
        t = (f - 5400) / 12
        return -0.04 + 0.05 * t, 2 - 3 * t
    if 5412 <= f < 5424:
        t = (f - 5412) / 12
        return 0.01 - 0.01 * t, -1 + t
    if f >= 5424 and f <= 5880:
        return 0.004 * math.sin(f * 0.08), 0.6 * math.sin(f * 0.05)
    return 0.0, 0.0


# ----------------------------------------------------------------------------- mouths

TU_MOUTH = {'closed': 0, 'smile': 0, 'frown': 1, 'grit': 3, 'open': 18, 'scream': 34, 'yawn': 42, 'grin': 6,
            'open (kiai)': 30, 'open grin': 22, 'tongue_out': 14, 'pucker': 2, 'smug': 0}
TW_MOUTH = {'closed': (0, 0), 'smile': (0, 35), 'smug': (0, 22), 'grin': (8, 45), 'frown': (0, -40), 'grit': (3, -15),
            'open': (18, 0), 'scream': (32, -20), 'yawn': (38, 0), 'tongue_out': (14, 10), 'pucker': (4, 0),
            'open (kiai)': (28, 0), 'open (yell)': (28, 0), 'open grin': (20, 40)}


def mouth_val(table, disc, f, default):
    prev, cur, w = disc.at(f)
    def g(m):
        if m is None:
            return default
        return table.get(m, table.get(m.split(' ')[0], default))
    a, b = g(prev), g(cur)
    if isinstance(a, tuple):
        return tuple(x + (y - x) * w for x, y in zip(a, b))
    return a + (b - a) * w


# ----------------------------------------------------------------------------- cycles

def tu_cycles(cycles, f, st):
    for name, per, f0, f1 in cycles:
        if f1 is None:
            f1 = f0 + 120
        if not (f0 <= f < f1):
            continue
        ph = ((f - f0) % per) / per
        env = min(1.0, (f - f0) / 6.0, (f1 - f) / 6.0)
        s2 = math.sin(2 * math.pi * ph)
        if name == 'waddle':
            bones = st.setdefault('bones', {})
            fl = 25 * math.cos(2 * math.pi * ph) * env
            bones['flipper.L'] = tuple(a + b for a, b in zip(bones.get('flipper.L', (0, 0, 0)), (fl, 0, 0)))
            bones['flipper.R'] = tuple(a + b for a, b in zip(bones.get('flipper.R', (0, 0, 0)), (fl, 0, 0)))
            st['ss'] = st.get('ss', 100) + 6 * s2 * env
            st['chest'] = st.get('chest', 0) + 8 * max(0, math.sin(2 * math.pi * (ph - 0.15))) * env
            st['_surge'] = -0.035 * math.sin(2 * math.pi * ph) * env
            bones['tail'] = (12 * math.sin(2 * math.pi * ph * 2) * env, 0, 0)
        elif name == 'paddle':
            bones = st.setdefault('bones', {})
            bones['flipper.L'] = (40 * math.sin(2 * math.pi * ph), 40, -10)
            bones['flipper.R'] = (40 * math.sin(2 * math.pi * ph + math.pi), -40, 10)
            st['ss'] = st.get('ss', 100) + 2 * s2
        elif name == 'shiver':
            st['ss'] = st.get('ss', 100) + 1.5 * s2
            st['bodyroll'] = 2 * math.sin(2 * math.pi * ph * 2)
        elif name == 'breath':
            st['ss'] = st.get('ss', 100) + 1.5 * (1 - math.cos(2 * math.pi * ph))
        elif name == 'laugh':
            st['ss'] = st.get('ss', 100) - 8 + 14 * abs(s2)
            st['head'] = tuple(a + b for a, b in zip(st.get('head', (0, 0, 0)), (12 * abs(s2), 0, 0)))
        elif name == 'shove':
            pass


def tw_cycles(cycles, f, st):
    for name, per, f0, f1 in cycles:
        if f1 is None:
            f1 = f0 + 120
        if not (f0 <= f < f1):
            continue
        ph = ((f - f0) % per) / per
        env = min(1.0, (f - f0) / 4.0, (f1 - f) / 4.0)
        s2 = math.sin(2 * math.pi * ph)
        bones = st.setdefault('bones', {})
        if name == 'skate':
            bones['leg.L'] = (35 * s2 * env, 0, -15 * max(0, s2))
            bones['leg.R'] = (-35 * s2 * env, 0, 15 * max(0, -s2))
            bones['arm.L'] = (70, -30, 0); bones['arm.R'] = (70, 30, 0)
            st['lean'] = (-12, 8 * s2, 0)
            st['_bob'] = 0.004 * abs(s2)
        elif name in ('scamper', 'logrun'):
            k = 1 if name == 'scamper' else -1
            bones['leg.L'] = (k * 50 * s2, 0, 0)
            bones['leg.R'] = (-k * 50 * s2, 0, 0)
            if name == 'logrun':
                bones['arm.L'] = (-120 + 40 * s2, 20, 0); bones['arm.R'] = (-120 - 40 * s2, -20, 0)
            st['_bob'] = 0.005 * abs(math.sin(2 * math.pi * ph * 2))
        elif name == 'shiver':
            st['ss'] = st.get('ss', 100) + 2 * s2
            st['lean'] = (0, 0, 3 * math.sin(2 * math.pi * ph * 2))
        elif name == 'breath':
            st['ss'] = st.get('ss', 100) + 2 * (1 - math.cos(2 * math.pi * ((f - f0 + 20) % per) / per))
        elif name == 'toe-wiggle':
            bones['foot.L'] = (15 * s2, 0, 0); bones['foot.R'] = (-15 * s2, 0, 0)


# ----------------------------------------------------------------------------- pose tables -> state

def tu_pose_state(name, st):
    P = CT.TU_POSES.get(name) or CT.TU_POSES.get(str(name).split(' ')[0]) or CT.TU_POSES['lie']
    bones = {k: v for k, v in P.items() if '.' in k or k == 'tail'}
    return bones, P


def tw_pose_state(name):
    nm = str(name)
    if nm.startswith('kick'):
        nm = 'kick'
    if 'tucked' in nm:
        nm = 'tuck'
    P = CT.TW_POSES.get(nm, CT.TW_POSES['stand'])
    return P


def blend_bones(a, b, w):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, (0, 0, 0)), b.get(k, (0, 0, 0))
        out[k] = tuple(x + (y - x) * w for x, y in zip(va, vb))
    return out


def lerp3(a, b, w):
    return tuple(x + (y - x) * w for x, y in zip(a, b))


class Episode:
    def __init__(self):
        self.plan, self.beats, self.T = load_tracks()
        # B08e: the pancake against the sneeze lasts 2 frames, then he is a round balloon until he goes limp (5066)
        self.T['TW'].ch['ss'].add(4912, 100.0)
        self.T['TW'].ch['ss'].add(5058, 100.0)
        self.ev = {}
        for who, t in self.T.items():
            dflt = {'p': (-6.0, 0, 0) if who == 'TU' else (6.0, 0, 0), 'face': 0.0 if who == 'TU' else 180.0,
                    'head': (0, 0, 0), 'bp': 0.0, 'brow': 0.0, 'ss': 100.0, 'puff': 1.0, 'lidsL': 1.0, 'lidsR': 1.0}
            self.ev[who] = {k: t.ch[k].eval_all(v) for k, v in dflt.items()}
        self.apply_rules()

    def apply_rules(self):
        """Overwrite evaluated channels where the plan gives paths and rules. Facing splices are shifted by
        whole turns so they join the keyed facing without a reverse spin."""
        tu, tw = self.ev['TU'], self.ev['TW']

        def splice_face(arr, f0, vals, hold_after=False):
            """vals: list of facing values for frames f0.. ; match entry by whole turns, then shift the rest."""
            vals = np.array(vals, float)
            k = round((arr[f0 - 1][0] - vals[0]) / 360.0) if f0 > 0 else 0
            vals = vals + 360 * k
            f1 = f0 + len(vals)
            arr[f0:f1, 0] = vals
            if f1 < len(arr):
                if hold_after:
                    arr[f1:, 0] = vals[-1]
                else:
                    k2 = math.floor((vals[-1] - arr[f1][0]) / 360.0 + 0.5)
                    arr[f1:, 0] += 360 * k2

        def splice_pos(arr, f0, vals):
            arr[f0:f0 + len(vals)] = np.array(vals, float)

        # B02d-B03a: the arc to the anchor
        P, F = [], []
        for f in range(1060, 1234):
            p, h = arc_pos(f)
            P.append((p.x, p.y, 0)); F.append(h)
        splice_pos(tu['p'], 1060, P); splice_face(tu['face'], 1060, F)
        # B04: spin rule
        splice_face(tu['face'], 1800, [tu_spin_face(f) for f in range(1800, 2441)])
        # B08b facing keys (CW then CCW, ease-out)
        ks = sorted(TU_FACE_KEYS_B08B.items())
        vals = []
        for (a, va), (b, vb) in zip(ks, ks[1:]):
            for f in range(a, b):
                t = (f - a) / (b - a)
                vals.append(va + (vb - va) * (1 - (1 - t) ** 2))
        splice_face(tu['face'], 4510, vals)
        # B08c: TU facing = a + 30 while Twitch orbits; 4748-4770 settles a further 60 deg
        vals = []
        for f in range(4690, 4771):
            if f < 4700:
                vals.append(None)
            elif f <= 4748:
                t = (f - 4700) / 48.0
                vals.append(200 + 610 * (1 - (1 - t) ** 2) + 30)
            else:
                t = smooth((f - 4748) / 22.0)
                vals.append(840 + 60 * t)
        first = vals.index(next(v for v in vals if v is not None))
        splice_face(tu['face'], 4700, [v for v in vals if v is not None])
        # B08e: head and body follow the balloon round once (CCW) f4962-4996
        base = tu['face'][4961][0]
        splice_face(tu['face'], 4962, [base + 360 * smooth((f - 4962) / 34.0) for f in range(4962, 4997)])
        # B10a: pivot 180 CW to face 0 by f5922
        base = tu['face'][5903][0]
        splice_face(tu['face'], 5904, [base - 180 * smooth((f - 5904) / 18.0) for f in range(5904, 5923)], hold_after=True)
        # snowball: Twitch pushes (2500-2716), is carried (2716-2732), runs on top (2732-3164)
        P, F = [], []
        for f in range(2500, 2716):
            bc = ball_centre(f); r = ball_radius(f); h = R(bc[1])
            d = Vector((math.cos(h), math.sin(h), 0))
            p = Vector((bc[0].x, bc[0].y, 0)) - (r + 0.11) * d
            P.append((p.x, p.y, 0)); F.append(bc[1])
        for f in range(2716, 2732):
            bc = ball_centre(f); r = ball_radius(f); h = R(bc[1]); t = (f - 2716) / 16.0
            ang = (math.pi / 2) * t
            d = Vector((math.cos(h), math.sin(h), 0))
            c = Vector((bc[0].x, bc[0].y, r))
            p = c - d * (r + 0.06) * math.cos(ang) + Vector((0, 0, (r + 0.02) * math.sin(ang) - TW_CENTRE_Z * math.cos(ang)))
            P.append((p.x, p.y, max(p.z, 0))); F.append(bc[1])
        for f in range(2732, 3165):
            bc = ball_centre(f); r = ball_radius(f)
            P.append((bc[0].x, bc[0].y, 2 * r)); F.append(bc[1] + 180)
        splice_pos(tw['p'], 2500, P); splice_face(tw['face'], 2500, F)
        # B08c: Twitch orbits on the hero whisker
        P, F = [], []
        for f in range(4700, 4749):
            t = (f - 4700) / 48.0
            a = 200 + 610 * (1 - (1 - t) ** 2)
            rad = 0.92 + 0.58 * math.sin(math.pi * min(t * 1.2, 1) / 2)
            tc = Vector(tu['p'][f])
            P.append((tc.x + rad * math.cos(R(a)), tc.y + rad * math.sin(R(a)), 0.30 - TW_CENTRE_Z)); F.append(a + 90)
        splice_pos(tw['p'], 4700, P); splice_face(tw['face'], 4700, F)
        # B10c: shove cycle, both roots move together
        for f in range(6240, 6347):
            d = 0.025 * math.sin(2 * math.pi * (f - 6240) / 10.0)
            tu['p'][f] = (0.70 + d, -1.9, 0)
            tw['p'][f] = (0.25 + d, -1.9, 0)
        # B09b-d: anchor 12 cm further from the crack so his head never reaches over the raft as it pulls away
        for f in range(5470, 5830):
            k = smooth((f - 5470) / 16.0) * (1 - smooth((f - 5790) / 40.0))
            x, y, z = tu['p'][f]
            tu['p'][f] = (x + 0.12 * k, y, z)
        # B10: Twitch sits 1.5 cm off Tusko's tail so the two read as resting back to back, not merged
        for f in range(5880, N_FRAMES):
            k = smooth((f - 5880) / 20.0)
            x, y, z = tw['p'][f]
            tw['p'][f] = (x - 0.015 * k, y, z)
        # body-centre keys: convert to root heights where the plan gave the centre
        refs = sorted(self.T['TW'].refc)
        if refs:
            arr = tw['p']
            for f in refs:
                pass

    # ---- per-frame state
    def tu_state(self, f):
        e, t = self.ev['TU'], self.T['TU']
        st = {'pos': Vector(e['p'][f]), 'face': float(e['face'][f][0]), 'head': tuple(e['head'][f]),
              'ss': float(e['ss'][f][0]), 'brow': float(e['brow'][f][0]), 'f': f}
        prev, cur, w = t.disc['pose'].at(f)
        cur = cur or 'lie'
        bones_c, Pc = tu_pose_state(cur, st)
        if prev:
            bones_p, Pp = tu_pose_state(prev, st)
            st['bones'] = blend_bones(bones_p, bones_c, w)
        else:
            st['bones'], Pp, w = bones_c, Pc, 1.0
        bp = float(e['bp'][f][0])
        if Pc.get('pivot'):
            st['bodyp'] = bp; st['pivot'] = Pc['pivot']; st['chest'] = 0
        else:
            st['chest'] = bp if bp else Pc.get('chest', 0) * w + (Pp.get('chest', 0) if prev else 0) * (1 - w)
        st['flipL_stretch'] = 1 + (Pc.get('flipL_stretch', 1) - 1) * w + ((Pp.get('flipL_stretch', 1) - 1) * (1 - w) if prev else 0)
        st['jaw'] = mouth_val(TU_MOUTH, t.disc['mouth'], f, 0)
        st['pop'] = pop_value(t.pops, f)
        st['lids'] = {'L': float(e['lidsL'][f][0]), 'R': float(e['lidsR'][f][0])}
        tu_cycles(t.cycles, f, st)
        if '_surge' in st:
            fr = R(st['face'])
            st['pos'] = st['pos'] + Vector((math.cos(fr), math.sin(fr), 0)) * st.pop('_surge')
        self.extra_tu(f, st)
        return st

    def tw_state(self, f):
        e, t = self.ev['TW'], self.T['TW']
        p = Vector(e['p'][f])
        st = {'pos': p, 'face': float(e['face'][f][0]), 'head': tuple(e['head'][f]), 'ss': float(e['ss'][f][0]),
              'brow': float(e['brow'][f][0]), 'puff': float(e['puff'][f][0])}
        prev, cur, w = t.disc['pose'].at(f)
        cur = cur or 'stand'
        Pc = tw_pose_state(cur)
        Pp = tw_pose_state(prev) if prev else Pc
        bc = {k: v for k, v in Pc.items() if '.' in k}
        bpp = {k: v for k, v in Pp.items() if '.' in k}
        st['bones'] = blend_bones(bpp, bc, w)
        st['bodyrot'] = lerp3(Pp.get('body', (0, 0, 0)), Pc.get('body', (0, 0, 0)), w)
        drop = Pp.get('drop', 0) * (1 - w) + Pc.get('drop', 0) * w
        st['pos'] = st['pos'] - Vector((0, 0, drop))
        jaw, bend = mouth_val(TW_MOUTH, t.disc['mouth'], f, (0, 0))
        st['jaw'], st['mouth_bend'] = jaw, bend
        st['pop'] = pop_value(t.pops, f)
        st['lids'] = {'L': float(e['lidsL'][f][0]), 'R': float(e['lidsR'][f][0])}
        tw_cycles(t.cycles, f, st)
        if '_bob' in st:
            st['pos'] = st['pos'] + Vector((0, 0, st.pop('_bob')))
        self.extra_tw(f, st)
        return st

    # ---- hand-written beat details (the plan's notes)
    def extra_tu(self, f, st):
        blink = [1330, 1340, 1550, 3800, 4250]
        for b in blink:
            if b <= f < b + 8:
                k = 1 - abs((f - b) - 3) / 3.0 if f - b < 6 else 0
                st['lids'] = {s: v * (1 - max(0, k)) for s, v in st['lids'].items()}
        if 1247 <= f < 1300:                                   # tusk wobble after impact
            st['bodyp'] = st.get('bodyp', 0) + 3 * math.sin((f - 1247) * 2 * math.pi / 8) * math.exp(-(f - 1247) / 14)
        if 1376 <= f < 1392:
            st['bodyp'] = st.get('bodyp', 0) + 3 * math.sin((f - 1376) * 2 * math.pi / 8) * math.exp(-(f - 1376) / 8)
        if 1450 <= f < 1500:                                   # rear flippers flap, body yaw
            ph = (f - 1450) / 6.0 * 2 * math.pi
            st['bones']['rearflip.L'] = (30 * math.sin(ph), 0, 0)
            st['bones']['rearflip.R'] = (30 * math.sin(ph + math.pi), 0, 0)
            st['bodyyaw'] = 8 * math.sin(ph / 2)
        if 1740 <= f < 1796:                                   # wag about G
            amp = 20 + 25 * min(1, (f - 1740) / 48.0)
            st['bodyyaw'] = amp * math.sin((f - 1740) * 2 * math.pi / 16) if f < 1788 else -45
        if 2440 <= f < 2560:                                   # dizzy head circles
            a = (f - 2440) * 2 * math.pi / 30
            st['head'] = (12 * math.sin(a), 12 * math.cos(a), 0)
        if 2560 <= f < 2640:
            st['bodyroll'] = 8 * math.sin((f - 2560) * 2 * math.pi / 40)
        if 3372 <= f < 3390:
            st['head'] = (st['head'][0], 25 * math.sin((f - 3372) * 2 * math.pi / 6), st['head'][2])
        if 4448 <= f < 4478:                                   # whole-body wobble
            seq = [112, 90, 106, 97, 100]
            i = min(int((f - 4448) / 6), 4)
            st['ss'] = seq[i]
        for a, b in ((1230, 1233), (3160, 3163), (5262, 5265), (4906, 4908), (2864, 2867)):
            if a <= f < b:
                st['smear'] = 1.0
        # B10a: pivots on belly 180 CW from 180 to 0 (f5904-5922) and stays facing 0
        if f >= 5904:
            # rear flippers splay to the sides, so Twitch's back meets the tail and no flipper hides him
            st['bones']['rearflip.L'] = (0, 60, 0); st['bones']['rearflip.R'] = (0, -60, 0)
        # whole-body spin pose sweep blur not modelled; flipper hiccup
        if 2342 <= f < 2346:
            b = st['bones'].get('flipper.L', (0, 0, 0))
            st['bones']['flipper.L'] = (b[0] + 15 * (1 - abs(f - 2343) / 2), b[1], b[2])
        # paddle slaps (B06d 3496, B08f 5150/5162/5174)
        for s0 in (3496,):
            if s0 - 36 <= f < s0 + 6:
                t = (f - (s0 - 36)) / 36.0
                lift = 70 * math.sin(math.pi * min(t, 1)) if f < s0 else 0
                st['bones']['flipper.R'] = (lift, -30, 0)
        for s0 in (5150, 5162, 5174):
            if s0 - 6 <= f < s0 + 2:
                st['bones']['flipper.L'] = (40 * (s0 - f) / 6.0, 30, 0)
        # guard flipper B07d
        if 4080 <= f < 4490:
            t = smooth((f - 4090) / 80.0) if f >= 4090 else 0
            st['bones']['flipper.R'] = (100 * t, -20, 30 * t)
            st['bones']['flipper.L'] = (-60, 20, 0)
        # arms raised before the sneeze / clash
        if 4898 <= f < 4908 or 5248 <= f < 5262 or 3150 <= f < 3160:
            st['bones']['flipper.L'] = (70, 50, -40); st['bones']['flipper.R'] = (70, -50, 40)

    def extra_tw(self, f, st):
        if 3900 <= f < 3990:                                    # B07b close-up: narrowed, but pupils must show
            st['lids'] = {k: max(v, 0.6) for k, v in st['lids'].items()}
        if 6184 <= f < 6347:                                    # B10c shoves: legs push the ice in step with each shove
            ph = 2 * math.pi * (f - 6240) / 10.0 if f >= 6240 else 2 * math.pi * (f - 6184) / 24.0
            a = 14 * math.sin(ph)
            st['bones']['leg.L'] = (a, 0, 0); st['bones']['leg.R'] = (-a, 0, 0)
            st['bones']['foot.L'] = (-0.6 * a, 0, 0); st['bones']['foot.R'] = (0.6 * a, 0, 0)
        if 1233 <= f < 1268:                                    # tumbles in the air
            st['bodyrot'] = (720 * (f - 1233) / 35.0, 0, 0)
        if 2344 <= f < 2392:
            st['bodyrot'] = (-720 * (f - 2344) / 48.0, 0, 0)
        if 4358 <= f < 4372:
            st['bodyrot'] = (-360 * (f - 4358) / 14.0, 0, 0)
        if 2010 <= f < 2030 or 2068 <= f < 2088:                # spun on his back after a slap
            f0 = 2010 if f < 2030 else 2068
            st['bodyrot'] = (88, 0, 0)
            st['face'] = st['face'] + 40 * (f - f0)
        if 4910 <= f < 5066:                                    # balloon: stretch along velocity, tail first
            e = self.ev['TW']['p']
            v = Vector(e[min(f + 1, N_FRAMES - 1)]) - Vector(e[f - 1])
            if v.length > 1e-4:
                st['face'] = math.degrees(math.atan2(v.y, v.x)) + 180
                st['bodyrot'] = (math.degrees(math.atan2(v.z, v.xy.length)) * -1, 0, 0)
            st['stretch'] = 1.0 + min(0.45, v.length * 4)    # a balloon, not a fish: keep him round
        if 5066 <= f < 5104:
            st['bodyrot'] = (-80, 0, 20 * math.sin((f - 5066) * 0.25))
        if 4700 <= f < 4748:
            st['bodyrot'] = (0, 0, -70)
        if 3720 <= f < 4200:
            pass
        # flat 'spent' and puff squash, flaps during Tusko's laugh
        for s0 in (5152, 5164, 5176):
            if s0 <= f < s0 + 4:
                st['pos'] = st['pos'] + Vector((0, 0, 0.03 * math.sin(math.pi * (f - s0) / 4)))
        if 5104 <= f < 5186:
            st['bodyrot'] = (-85, 0, 0)

    def tw_attach(self, f, st, tu_rig):
        """Twitch on Tusko's nose seat (926-1233) and on the paddle (2302-2344)."""
        objs = bpy.data.objects
        if 926 <= f < 1233:
            seat = objs['TU_nose_seat'].matrix_world
            p = seat.translation
            face_tu = self.ev['TU']['face'][f][0]
            st['pos'] = Vector((p.x, p.y, p.z - 0.05))       # sits down into the fur; the solver keeps him out of it
            st['face'] = face_tu + (180 if f < 1076 else 0)
        if 2302 <= f < 2344:
            fl = tu_rig.pose.bones['flipper.L']
            m = tu_rig.matrix_world @ fl.matrix
            tip = m @ Vector((0, fl.length * 1.9, 0))
            st['pos'] = Vector((tip.x, tip.y, 0.215))
            st['face'] = self.ev['TU']['face'][f][0] + 90


# ----------------------------------------------------------------------------- eyes

def eye_target_point(ep, who, label, f, objs, tu_rig, tw_rig, cam):
    if label is None:
        return None
    L = label
    tup = Vector(ep.ev['TU']['p'][f]); twp = Vector(ep.ev['TW']['p'][f])
    def headpos(who2):
        e = objs[f'{who2}_eye.L'].matrix_world.translation
        e2 = objs[f'{who2}_eye.R'].matrix_world.translation
        return (e + e2) / 2
    me = tup if who == 'TU' else twp
    face = ep.ev[who]['face'][f][0]
    fwd = Vector((math.cos(R(face)), math.sin(R(face)), 0))
    if L.startswith('TW') or L == 'after TW' or 'toward TW' in L:
        return headpos('TW')
    if L.startswith('TU') or 'toward TU' in L:
        return headpos('TU') if 'mouth' not in L else objs['TU_jaw'].matrix_world.translation
    if L == 'S':
        return Vector((0, 0, 0.05))
    if L in ('ball',):
        bc = ball_centre(f)
        return Vector((bc[0].x, bc[0].y, ball_radius(f))) if bc else None
    if L == 'raft':
        return raft_centre(f) + Vector((0, 0, 0.1))
    if L == 'CAM':
        return cam.matrix_world.translation.copy()
    if L in ('horizon',):
        return me + fwd * 30 + Vector((0, 0, 1.5))
    if L in ('ice ahead', 'rim', 'water edge'):
        return me + fwd * 2.0
    if 'east' in L:
        return me + Vector((20, 0, 0.3))
    if L.startswith('own') or 'flipper tip' in L or 'hero whisker' in L:
        return headpos(who) + fwd * 0.12 - Vector((0, 0, 0.05))
    if 'crack' in L:
        t = min(max((f - 5312) / 80.0, 0), 1)
        return crack_point(t)
    return None


def crack_point(t):
    """Crack line: (0.85,1.04) -> (0.85,0) -> semicircle r .85 through (0,-0.85) -> (-0.85,0) -> (-0.85,1.04)."""
    L1, L2 = 1.04, math.pi * 0.85
    total = 2 * L1 + L2
    d = t * total
    if d <= L1:
        return Vector((0.85, 1.04 - d, 0))
    if d <= L1 + L2:
        a = (d - L1) / 0.85
        return Vector((0.85 * math.cos(-a), 0.85 * math.sin(-a), 0))
    d -= L1 + L2
    return Vector((-0.85, d, 0))


def aim_eyes(rig, who, target, dizzy_t=None, limit=38.0):
    """Armature-space eye rotations (relative to the head) that look at a world point."""
    out = {}
    for s in ('L', 'R'):
        pb = rig.pose.bones['eye.' + s]
        par = pb.parent
        if target is None and dizzy_t is None:
            out[s] = Quaternion()
            continue
        rest_dir = (pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))).normalized()
        if dizzy_t is not None:
            a = dizzy_t * 0.45 + (0 if s == 'L' else math.pi)
            q = Quaternion((0, 0, 1), R(18 * math.cos(a))) @ Quaternion((0, 1, 0), R(18 * math.sin(a)))
            out[s] = q
            continue
        posed = rig.matrix_world @ par.matrix @ (par.bone.matrix_local.inverted() @ pb.bone.matrix_local)
        eye_pos = posed.translation
        d_world = (target - eye_pos)
        if d_world.length < 1e-4:
            out[s] = Quaternion(); continue
        to_rest = (rig.matrix_world.to_quaternion() @ (par.matrix.to_quaternion() @ par.bone.matrix_local.to_quaternion().inverted()))
        d = to_rest.inverted() @ d_world.normalized()
        q = rest_dir.rotation_difference(d)
        ang = math.degrees(q.angle)
        if ang > limit:
            q = Quaternion(q.axis, R(limit))
        out[s] = q
    return out
