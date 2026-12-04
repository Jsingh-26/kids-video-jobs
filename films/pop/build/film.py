"""POP! (Nib and Toot, episode 1): the whole film, shot by shot, from pop-plan.md section 3.

Run:  python film.py [--res 540 960] [--samples 8] [--frames a:b] [--out DIR] [--still t1,t2,...]
Film time in seconds; 12 fps on twos (encode doubles to 24).
"""
import sys, os, math, argparse, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Euler
import clay, rig
from rig import F, k, vis, eyes, eye_pop, blink

ap = argparse.ArgumentParser()
ap.add_argument('--res', nargs=2, type=int, default=[540, 960])
ap.add_argument('--samples', type=int, default=8)
ap.add_argument('--frames', default=None)
ap.add_argument('--out', default='/tmp/pop_frames')
ap.add_argument('--still', default=None)
ap.add_argument('--save', default=None)
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

END = 54.0
sc = clay.new_scene(res=tuple(args.res), samples=args.samples, fps=12)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = False   # True leaves shape-keyed spikes black after a few frames
sc.frame_start = 1; sc.frame_end = F(END) - 1
SET = clay.build_meadow()
SET['stump'].location = (0.8, 0.5, clay.ground_z(0.8, 0.5))
cam = clay.camera(sc, (0, -3, 0.3), (0, 0, 0.4))

TX, TY = -0.3, 0.02      # Toot's mark
NX, NY = 0.2, -0.03      # Nib's mark
N = clay.build_hedgehog('Nib', (NX, NY, clay.ground_z(NX, NY)))
T = clay.build_elephant('Toot', (TX, TY, clay.ground_z(TX, TY)))


# ================================================================ pose state (pose-to-pose keys)
class Pose:
    def __init__(self, fn, P, **d):
        self.fn, self.P, self.d = fn, P, dict(d)

    def __call__(self, t, **kw):
        self.d.update(kw)
        self.fn(self.P, t, **self.d)


def nib_fn(P, t, x, y, z, rz, sq, rows, bristle, armL, armR, head, lean, eo, pu, look, wide, cheek, ball, tail,
           feet, ballrot, bz, worry=0.0, mouth=None):
    face(P, t, wide, worry, mouth=mouth)
    rig.hog(P, t, x=x, y=y, z=z, rz=rz, sq=sq, armL=armL, armR=armR, head=head, lean=lean, spikes=1.0)
    for i, row in enumerate(P['spike_rows']):
        kb = row.data.shape_keys.key_blocks
        kb['flat'].value = rows[i]; kb['flat'].keyframe_insert('value', frame=F(t))
        kb['bristle'].value = bristle; kb['bristle'].keyframe_insert('value', frame=F(t))
    eyes(P, t, eo, pu, look)
    eye_pop(P, t, wide)
    k(P['face'], 'scale', t, (1 + 0.18 * cheek, 1 + 0.1 * cheek, 1 + 0.05 * cheek))
    for b in ('blushL', 'blushR'):
        k(P[b], 'scale', t, (1 + 0.6 * cheek,) * 3)
    k(P['tail'], 'rotation_euler', t, (math.radians(30 + tail), 0, math.radians(tail * 0.6)))
    rig.hog_feet(P, t, feet[0], feet[1])
    k(P['ball'], 'rotation_euler', t, (math.radians(ballrot), 0, 0))
    k(P['ball'], 'location', t, (0, 0, 0.15 + bz))


def toot_fn(P, t, x, y, z, rz, sq, head, ears, lean, trunk, side, eo, pu, look, wide, legs, dangle, worry=0.0, mouth=None):
    face(P, t, wide, worry if ears > -0.3 else max(worry, 0.8), mouth=mouth)
    rig.ele(P, t, x=x, y=y, z=z, rz=rz, sq=sq, head=head, ears=ears, lean=lean)
    rig.trunk(P, t, trunk, side)
    eyes(P, t, eo, pu, look)
    eye_pop(P, t, wide)
    rig.ele_legs(P, t, legs, dangle)


NP = Pose(nib_fn, N, x=NX, y=NY, z=0.0, rz=-38, sq=1.0, rows=(0, 0, 0), bristle=0.0, armL=0, armR=0, head=(0, 0),
          lean=0, eo=1.0, pu=1.0, look=(0, 0), wide=1.0, cheek=0.0, ball=False, tail=0, feet=(0, 0), ballrot=0, bz=0)
TP = Pose(toot_fn, T, x=TX, y=TY, z=0.0, rz=35, sq=1.0, head=(0, 0, 0), ears=0.0, lean=0, trunk='down', side=0.0,
          eo=1.0, pu=1.0, look=(0, 0), wide=1.0, legs=(0, 0, 0, 0), dangle=0)

BODY_PARTS = None
MOUTH = {}


def face(P, t, wide, tilt=0.0, raise_=None, mouth=None):
    """brows rise with surprise; tilt >0 = worried (inner ends up); o-mouth on big surprise"""
    r = 0.045 * max(0.0, wide - 1.0) if raise_ is None else raise_
    for side, sgn in (('browL', 1), ('browR', -1)):
        piv = P[side]
        if not hasattr(piv, '_z0'):
            pass
        z0 = piv.get('z0', None)
        if z0 is None:
            piv['z0'] = piv.location.z; z0 = piv.location.z
        piv.location.z = z0 + r
        piv.keyframe_insert('location', index=2, frame=F(t))
        piv.rotation_euler.y = math.radians(-sgn * 20 * tilt)
        piv.keyframe_insert('rotation_euler', index=1, frame=F(t))
    m = mouth or ('o' if wide >= 1.3 else 'smile')
    key = id(P)
    if MOUTH.get(key) != m:
        vis(P['mouthO'], t, m == 'o')
        vis(P['mouth'], t, m != 'o')
        MOUTH[key] = m


def nib_ball(t, on):
    """replacement puppet swap: body+head <-> ball"""
    for ch in N['root'].children:
        if ch is N['ball']:
            vis(ch, t, on)
        else:
            vis(ch, t, not on)


def curl(t, x=None, y=None):
    """three stages, 4 frames each at 24 (2 frames each on twos): head tucks, feet tuck, ball"""
    d = 2 / 12
    NP(t, head=(35, 0), sq=0.9, wide=1.0)
    NP(t + d, head=(55, 0), sq=0.8, feet=(-0.02, -0.02), armL=-30, armR=-30)
    nib_ball(t + 2 * d, True)
    NP(t + 2 * d, sq=0.8)
    return t + 2 * d


def uncurl(t):
    nib_ball(t, False)
    NP(t, head=(20, 0), sq=0.85, feet=(0, 0), armL=0, armR=0)
    NP(t + 2 / 12, head=(0, 0), sq=1.05)
    NP(t + 4 / 12, sq=1.0)


# ================================================================ balloons + pops
BAL = {}


def make_balloon(key, col, r, slen):
    b = clay.balloon('bal_' + key, col, (0, 0, -5), r, slen)
    BAL[key] = b
    vis(b['root'], 0.0, False)
    return b


def bal_at(key, t, loc, s=1.0, tilt=(0, 0, 0), sq=(1, 1, 1)):
    b = BAL[key]
    k(b['root'], 'location', t, tuple(loc))
    k(b['body'], 'scale', t, (s * sq[0], s * sq[1], s * sq[2]))
    k(b['body'], 'rotation_euler', t, tuple(math.radians(a) for a in tilt))


DEBRIS = []


def pop(key, t, loc, col, size=1.0, chime=False):
    """2-frame dent then POP: balloon replaced by 4 scraps and a cotton puff"""
    b = BAL[key]
    vis(b['root'], t, False)
    i = len(DEBRIS)
    pf = clay.puff('puff%d' % i, 0.09 * size)
    vis(pf, 0.0, False); vis(pf, t, True); vis(pf, t + 4 / 12, False)
    k(pf, 'location', t, tuple(loc)); k(pf, 'scale', t, (0.6, 0.6, 0.6)); k(pf, 'scale', t + 2 / 12, (1.3, 1.3, 1.3))
    k(pf, 'scale', t + 3 / 12, (1.5, 1.5, 1.5))
    rnd = random.Random(i)
    for j in range(4):
        sc_ = clay.scrap('scrap%d_%d' % (i, j), col, 0.03 * size)
        vis(sc_, 0.0, False); vis(sc_, t, True); vis(sc_, t + 1.0, False)
        a = j * math.pi / 2 + rnd.uniform(-0.4, 0.4)
        v = Vector((math.cos(a) * 0.25, -0.05, 0.12 + rnd.uniform(0, 0.15))) * size
        L = Vector(loc)
        for st in range(0, 13):
            tt = st / 12
            p = L + v * tt * 1.6 + Vector((0, 0, -0.9 * tt * tt))
            p.z = max(p.z, clay.ground_z(p.x, p.y) + 0.01)
            k(sc_, 'location', t + tt, tuple(p))
            k(sc_, 'rotation_euler', t + tt, (st * 0.9 + j, st * 0.6, st * 0.4))
        DEBRIS.append(sc_)
    DEBRIS.append(pf)
    SOUND.append((t, 'pop_chime' if chime else 'pop', size))


DEFER = []


def attach_string(*a):
    """deferred: runs after every character key exists, so balloons follow the final motion"""
    DEFER.append(lambda: _attach_now(*a))


def pop_balloon(key, t, col, size=1.0, chime=False):
    def go():
        sc.frame_set(F(t))
        pop(key, t, tuple(BAL[key]['root'].matrix_world.translation), col, size, chime)
    DEFER.append(go)


def _attach_now(key, anchor, t0, t1, offset_fn):
    """balloon follows anchor (an object, or a callable giving a world point) with offset_fn(t) (world),
    and its string runs from the knot to the anchor. Keys every frame on twos."""
    b = BAL[key]
    sp = b['string'].data.splines[0]
    r = b['r']
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        t = (f - 1) / 12
        a = anchor() if callable(anchor) else anchor.matrix_world.translation.copy()
        cpos = a + offset_fn(t)
        b['root'].location = cpos
        b['root'].keyframe_insert('location', frame=f)
        bpy.context.view_layer.update()
        inv = b['body'].matrix_world.inverted()
        al = inv @ a
        knot = Vector((0, 0, -r * 1.28))
        for i, bp in enumerate(sp.points):
            u = i / (len(sp.points) - 1)
            p = knot.lerp(al, u) + Vector((0.01 * math.sin(u * 3.14 + f * 0.7), 0, -0.03 * math.sin(u * 3.14)))
            bp.co = (p.x, p.y, p.z, 1.0)
            bp.keyframe_insert('co', frame=f)


def trunk_tip():
    sp = T['trunk'].data.splines[0]
    return T['trunk'].matrix_world @ Vector(sp.points[-1].co[:3])


def hide_string(key, t):
    vis(BAL[key]['string'], t, False)


SOUND = []   # (time, name, arg) for the mix


def snd(t, name, arg=1.0):
    SOUND.append((t, name, arg))


# ================================================================ cameras
def rel(base, rz, off):
    v = Vector(off)
    v.rotate(Euler((0, 0, math.radians(rz))))
    return Vector(base) + v


A = dict(loc=(-0.05, -2.75, 0.33), tgt=(-0.05, 0.0, 0.43), lens=40, fstop=5.6)
D = dict(loc=(-0.05, -3.3, 0.12), tgt=(-0.05, 0.0, 0.78), lens=32, fstop=8.0)
H = dict(loc=(-0.05, -2.0, 0.3), tgt=(-0.05, 0.0, 0.33), lens=35, fstop=5.6)


def B(t, dist=1.35, h=0.2, side=-0.3, lens=35, z=0.0, fstop=4.0):
    c = Vector((NX, NY, clay.ground_z(NX, NY) + 0.17 + z))
    rig.shot(cam, t, c + Vector((side, -dist, h)), c, lens, fstop)


def C(t, z=0.0, lens=35):
    c = Vector((TX, TY, clay.ground_z(TX, TY) + 0.33 + z))
    rig.shot(cam, t, c + Vector((0.5, -1.65, -0.06)), c + Vector((0, 0, 0.02)), lens, 4.0)


def G(t):
    c = Vector((NX, NY, clay.ground_z(NX, NY) + 0.17))
    rig.shot(cam, t, c + Vector((0.62, 0.55, 0.42)), c + Vector((0, 0.02, 0.0)), 35, 4.0)


def cut(t, s):
    rig.shot(cam, t, s['loc'], s['tgt'], s['lens'], s['fstop'])


# ================================================================ props for the plan
for key, col, r, slen in (('red', '#FF4D5E', 0.15, 0.12), ('blue', '#3FA0FF', 0.15, 0.36), ('yel', '#FFD23F', 0.2, 0.1),
                          ('ora', '#FF8A2A', 0.29, 0.55), ('pur', '#A66BFF', 0.29, 0.62), ('grn', '#4CD964', 0.29, 0.5),
                          ('red2', '#FF4D5E', 0.15, 0.12)):
    make_balloon(key, col, r, slen)

# scraps that stay (on nose / spike)
nose_scrap_r = clay.scrap('nose_scrap_red', '#FF4D5E', 0.028, N['nose'], (0, -0.01, 0.02))
spike_scrap_b = clay.scrap('spike_scrap_blue', '#3FA0FF', 0.028, N['spike_rows'][1], (0.03, 0.1, 0.17))
spike_scrap_y = clay.scrap('spike_scrap_yel', '#FFD23F', 0.028, N['spike_rows'][1], (-0.03, 0.12, 0.16))
nose_scrap_y = clay.scrap('nose_scrap_yel', '#FFD23F', 0.028, N['nose'], (0, -0.01, 0.02))
nose_scrap_g = clay.scrap('nose_scrap_grn', '#4CD964', 0.028, N['nose'], (0, -0.01, 0.02))
for s_ in (nose_scrap_r, spike_scrap_b, spike_scrap_y, nose_scrap_y, nose_scrap_g):
    vis(s_, 0.0, False)
tail_puff = clay.puff('tail_puff', 0.05)
vis(tail_puff, 0.0, False)

nib_ball(0.0, False)
NP(0.0); TP(0.0)
k(N['ball_eye']['lid'], 'rotation_euler', 0.0, (math.radians(90), 0, 0))   # ball eye closed

# Glow Films open text
title = clay.text3d('title', 'Glow Films', 0.34, '#FFB02E', extrude=0.06, bevel=0.018, font='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf')
title.location = (-0.05, 0.4, 1.05)
vis(title, 0.0, True); vis(title, 2.0, False)
k(title, 'scale', 0.2, (0.6, 0.6, 0.6)); k(title, 'scale', 1.0, (1.0, 1.0, 1.0)); k(title, 'scale', 2.0, (1.04, 1.04, 1.04))
# sunlight sweeping down: key light strength and angle
key = bpy.data.objects['key']
k(key.data, 'energy', 0.0, 20); k(key.data, 'energy', 1.2, 260)
k(key, 'location', 0.0, (-1.8, -1.0, 4.5)); k(key, 'location', 1.4, (-1.8, -2.0, 2.6))
# characters hidden during the open
for P_ in (N, T):
    pass
k(N['root'], 'location', 0.0, (NX, NY, -3)); k(N['root'], 'location', 1.99, (NX, NY, -3))
k(T['root'], 'location', 0.0, (TX, TY, -3)); k(T['root'], 'location', 1.99, (TX, TY, -3))
cut(0.0, D)
snd(0.0, 'theme')

# ================================================================ SHOT 1 (2.0-6.5) HOOK, cam A
cut(2.0, A)
gzN = clay.ground_z(NX, NY)
NP(2.0, eo=1.0, pu=1.15, wide=1.1, armL=150, armR=150, head=(-15, 10), look=(10, 15), feet=(0.02, 0.02), z=0.01)
TP(2.0, trunk='blow', head=(-12, 0, 0), sq=1.06, ears=0.3)
# red balloon finishing on the trunk tip
for i, (tt, s) in enumerate(((2.0, 0.75), (2.4, 0.9), (2.8, 1.0))):
    pass
vis(BAL['red']['root'], 2.0, True)
snd(2.0, 'inflate', 0.8)
NP(2.25, z=0.035, feet=(0.0, 0.0)); NP(2.5, z=0.01, feet=(0.02, 0.02)); NP(2.75, z=0.035); NP(3.0, z=0.01)
snd(2.25, 'squeak_hop'); snd(2.75, 'squeak_hop')
TP(2.8, sq=1.0, ears=0.1)
# balloon sits on trunk tip 2.0-3.2: positions computed from the tip each frame
attach_string('red', trunk_tip, 2.0, 3.2, lambda t: Vector((0.0, -0.02, 0.15 * min(1, 0.75 + 0.25 * (t - 2) / 0.8) * 1.2 + 0.02)))
for tt, s in ((2.0, 0.75), (2.4, 0.9), (2.8, 1.0)):
    k(BAL['red']['body'], 'scale', tt, (s, s, s))
snd(2.9, 'toot_short')
# 3.2-4.2 hands it down: trunk reaches to Nib
TP(3.2, trunk='blow', head=(-10, 0, 0))
TP(3.6, trunk='reach', side=0.06, head=(10, -10, 0), lean=6)
nib_hands = lambda: (N['handL'].matrix_world.translation + N['handR'].matrix_world.translation) / 2
# balloon path: from trunk tip to Nib's paws, then lifted over his head, then rolls back
bal_at('red', 3.25, trunk_tip_pos := (TX + 0.18, TY - 0.33, 0.55))
bal_at('red', 3.6, (NX - 0.12, NY - 0.12, 0.5))
NP(3.6, armL=120, armR=120, z=0.0, feet=(0, 0), head=(-20, 15), look=(5, 20), pu=1.15)
bal_at('red', 3.85, (NX - 0.02, NY - 0.1, 0.5))
NP(3.85, armL=160, armR=160, head=(-28, 0), sq=1.06, cheek=0.3, eo=0.2)   # joy, eyes squeezed happy
bal_at('red', 4.0, (NX, NY + 0.02, 0.5), tilt=(10, 0, 0))
NP(4.0, armL=165, armR=165, head=(-30, 0), sq=1.08, lean=-8)
TP(4.0, trunk='blow', head=(-5, -15, 0), lean=0, ears=0.2)
bal_at('red', 4.08, (NX, NY + 0.07, 0.47), tilt=(20, 0, 0))     # rolls back over his head
bal_at('red', 4.12, (NX, NY + 0.09, 0.455), tilt=(25, 0, 0), sq=(1.05, 1.05, 0.9))   # dent on the top spike
hide_string('red', 3.25)
pop('red', 4.2, (NX, NY + 0.09, 0.46), '#FF4D5E')
NP(4.2, armL=170, armR=170, head=(-10, 0), sq=1.12, eo=1.0, pu=0.5, wide=1.4, look=(0, 0), cheek=0.0, lean=0, bristle=0.4)
NP(4.2 + 8 / 24, sq=1.1)                      # held 8 frames
TP(4.2, ears=1.0, head=(0, -20, 0))
TP(4.4, ears=0.9)
tb = curl(4.55)
snd(4.6, 'curl')
NP(tb + 0.2, bz=0.05); NP(tb + 0.35, bz=0.0)  # one small hop of the ball
snd(tb + 0.2, 'boing_small')
# 5.2-6.5 eye peeks out, scrap flutters down, uncurls with scrap on nose, ears droop
k(N['ball_eye']['lid'], 'rotation_euler', 5.2, (math.radians(90), 0, 0))
k(N['ball_eye']['lid'], 'rotation_euler', 5.35, (math.radians(-40), 0, 0))
k(N['ball_eye']['lid'], 'rotation_euler', 5.6, (math.radians(-40), 0, 0))
k(N['ball_eye']['lid'], 'rotation_euler', 5.7, (math.radians(90), 0, 0))
uncurl(5.75)
vis(nose_scrap_r, 5.75, True)
NP(5.95, eo=1.0, pu=1.0, wide=1.0, look=(0, -25), head=(18, 0), bristle=0.0)    # looks at the scrap on his nose
NP(6.3, head=(10, 0), look=(0, -15), armL=-10, armR=-10, eo=0.75, worry=0.9)
TP(5.9, ears=-0.6, head=(8, -15, 0), trunk='down')
k(N['earL'], 'rotation_euler', 6.0, (0, math.radians(20), 0)); k(N['earL'], 'rotation_euler', 6.3, (math.radians(40), math.radians(20), 0))
k(N['earR'], 'rotation_euler', 6.0, (0, math.radians(-20), 0)); k(N['earR'], 'rotation_euler', 6.3, (math.radians(40), math.radians(-20), 0))

# ================================================================ SHOT 2 (6.5-8.5) TRY 1 plan, cam C
C(6.5)
TP(6.5, look=(25, -10), head=(10, -20, 0), worry=0.5)                 # looks at the spikes
TP(6.9, look=(0, -30), head=(20, 0, 0), trunk='curl')        # looks at his trunk
TP(7.2, ears=1.0, eo=1.0, wide=1.15, head=(-8, 0, 0), look=(0, 0), worry=0.0)   # idea
snd(7.2, 'ding')
vis(nose_scrap_r, 6.5, False)
TP(7.4, trunk='blow', ears=0.3, wide=1.0)
vis(BAL['blue']['root'], 7.4, True)
snd(7.4, 'toot_puff'); snd(7.75, 'toot_puff')
attach_string('blue', trunk_tip, 7.4, 8.5, lambda t: Vector((0.0, 0.0, 0.2 + 0.08 * min(1, (t - 7.4) / 0.6))))
for tt, s in ((7.4, 0.4), (7.6, 0.7), (7.8, 0.85), (8.0, 1.0)):
    k(BAL['blue']['body'], 'scale', tt, (s, s, s))
TP(8.1, trunk='reach', side=0.08, head=(-5, -10, 0))
TP(8.4, head=(5, -10, 0))   # nods

# ================================================================ SHOT 3 (8.5-13.0) tiptoe, march, skip; A with slow truck right
rig.move(cam, 8.5, 12.95, A['loc'], A['tgt'], (A['loc'][0] + 0.4, A['loc'][1], A['loc'][2]),
         (A['tgt'][0] + 0.4, A['tgt'][1], A['tgt'][2]), A['lens'], A['fstop'])
NP(8.5, armL=95, armR=0, lean=-12, head=(0, -20), look=(-20, 25), rz=50, worry=0.0)     # arm out front, body leaning away
TP(8.5, trunk='down', head=(0, -20, 0))
# Nib walks right in three stages; the balloon trails more each stage
x0 = NX
steps = [(9.3, 0.0), (9.55, 0.02), (9.8, 0.04), (10.05, 0.06), (10.3, 0.08),        # tiptoe
         (10.55, 0.12), (10.8, 0.16), (11.05, 0.2),                                  # march
         (11.3, 0.25), (11.55, 0.3), (11.8, 0.35)]                                   # skip
for i, (tt, dx) in enumerate(steps):
    stage = 0 if tt <= 10.3 else (1 if tt <= 11.05 else 2)
    hop = (0.008, 0.012, 0.05)[stage]
    up = i % 2 == 0
    NP(tt, x=NX + dx, z=hop if up else 0.0, rz=80, lean=(-12, 4, 6)[stage] + (3 if up else 0),
       head=((0, -25), (-18, 0), (-12, 0))[stage], eo=(1.0, 0.0, 0.25)[stage], look=((-20, 20), (0, 0), (0, 0))[stage],
       armL=(95, 70, 60)[stage], armR=(0, 30 if up else -20, 40)[stage], feet=(0.03 if up else 0, 0 if up else 0.03),
       sq=(1.0, 1.0, 1.06 if up else 0.94)[stage], pu=1.0)
    snd(tt, ('tik', 'drum', 'skip')[stage])
NP(9.4, eo=1.0, look=(-25, 25), head=(-5, -30))
NP(9.7, eo=0.9, cheek=0.15)   # checks: fine. small smile
# balloon trail: offset from the hand rotates from front-up to over his back
BLUE_PATH = [(8.5, (0.16, 0.0, 0.45)), (9.3, (0.14, 0.0, 0.47)), (10.3, (0.02, 0.02, 0.5)), (11.2, (-0.14, 0.03, 0.42)),
             (11.8, (-0.24, 0.04, 0.3)), (11.96, (-0.26, 0.05, 0.26))]
def blue_off(t):
    for (ta, a), (tb_, b) in zip(BLUE_PATH, BLUE_PATH[1:]):
        if ta <= t <= tb_:
            u = (t - ta) / (tb_ - ta); u = u * u * (3 - 2 * u)
            return Vector(a).lerp(Vector(b), u) + Vector((0.015 * math.sin(t * 7), 0, 0.01 * math.sin(t * 5)))
    return Vector(BLUE_PATH[-1][1])
def _old_blue_off(t):
    if t < 9.3:
        a = 0.0
    elif t < 10.3:
        a = 25 * (t - 9.3)
    elif t < 11.2:
        a = 25 + 55 * (t - 10.3) / 0.9
    else:
        a = 80 + 50 * min(1, (t - 11.2) / 0.8)
    a = math.radians(a - 35)          # starts out front (+x, his walking side), trails back over him (-x)
    L = 0.36 + 0.15
    return Vector((-math.sin(a) * L + 0.02 * math.sin(t * 7), 0.03, math.cos(a) * L * 0.95))
attach_string('blue', N['handL'], 8.5, 11.99, blue_off)
# Toot follows, eyes widening, trunk warning wave
TP(9.6, x=TX + 0.04, rz=60, head=(0, -10, 0)); TP(10.6, x=TX + 0.09, wide=1.15, ears=0.4)
TP(11.2, x=TX + 0.13, trunk='toot', wide=1.3, ears=0.8, head=(-10, -5, 0)); TP(11.4, trunk='reach', side=0.1); TP(11.6, trunk='toot')
NP(11.5, armR=120); NP(11.65, armR=60)    # waves back happily
NP(11.8, hold=None) if False else None
k(cam, 'location', 11.8, cam.location)  # no-op guard
snd(11.8, 'music_stop')
# hold 0.4 s, one more skip, dent, POP at 12.0
k(BAL['blue']['body'], 'scale', 11.9, (1, 1, 1)); k(BAL['blue']['body'], 'scale', 11.96, (1.05, 1.05, 0.9))
NP(11.96, x=NX + 0.4, z=0.06, sq=1.06)
pop_balloon('blue', 12.0, '#3FA0FF')
hide_string('blue', 12.0)
NP(12.0, x=NX + 0.41, z=0.0, eo=1.0, wide=1.4, pu=0.5, sq=1.12, armL=170, armR=170, head=(-5, 0), bristle=0.4, cheek=0)
tb = curl(12.2)
snd(12.25, 'curl')
# ball rolls back and bumps Toot's front foot
TBX = TX + 0.13
NP(tb + 0.25, x=NX + 0.25, ballrot=-180, bz=0.0)
NP(tb + 0.5, x=TBX + 0.2, ballrot=-360)
NP(tb + 0.6, x=TBX + 0.17, ballrot=-400)          # bump
snd(tb + 0.6, 'bomp')
TP(tb + 0.55, wide=1.0, ears=0.4, legs=(0, 0, 0, 0), trunk='down', head=(15, -10, 0))
TP(tb + 0.6, legs=(0.04, 0, 0, 0))   # lifts foot
NP(tb + 0.75, x=TBX + 0.25, ballrot=-360, bz=0.03); NP(tb + 0.95, x=TBX + 0.27, bz=0.0, ballrot=-370); NP(tb + 1.2, ballrot=-355)
snd(tb + 0.75, 'boing_small')
TP(tb + 0.9, legs=(0.04, 0, 0, 0), look=(0, -30), head=(25, -10, 0), wide=1.2)
TP(tb + 1.3, legs=(0, 0, 0, 0), wide=1.0)
NBX = TBX + 0.27    # Nib's new mark (ball rest)

# ================================================================ SHOT 4 (13.0-14.5) Nib's plan, cam B on new mark
NX2 = NBX
def B2(t, **kw):
    global NX, NY
    oldx = NX; NX = NX2
    B(t, **kw); NX = oldx
B2(13.0)
uncurl(13.0)
vis(spike_scrap_b, 13.0, True)
NP(13.2, rz=-30, head=(15, -35), look=(-30, 10), armL=60, eo=0.8)      # picks scrap off his spike
vis(spike_scrap_b, 13.45, False)
NP(13.5, head=(15, 0), armL=40, look=(0, -20), eo=0.7, worry=0.9)                  # sad look at it
NP(13.75, armL=80, head=(0, -40), look=(-30, 10))                        # presses one spike
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 13.85, 0.0)
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 13.95, 0.8)
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 14.1, 0.0)
snd(13.95, 'shup'); snd(14.1, 'boing_small')
NP(14.25, head=(-5, 0), look=(0, 0), wide=1.15, eo=1.0, armL=0, worry=0.0)        # idea
snd(14.25, 'ding')

# ================================================================ SHOT 5 (14.5-16.0) breath in, rows fold flat, cam G
G_x = NX2
def Gc(t, rz=-20):
    c = Vector((NX2, NY, clay.ground_z(NX2, NY) + 0.17))
    rig.shot(cam, t, rel(c, rz, (-0.3, 1.2, 0.5)), c + Vector((0, 0, 0.02)), 35, 4.0)
Gc(14.5)
snd(14.5, 'sniff_long')
NP(14.5, rz=-20, sq=1.0, cheek=0.0, head=(0, 0))           # camera sits behind him (3/4 from behind)
NP(14.8, sq=1.12, cheek=0.6)
NP(15.0, rows=(0, 0, 1)); snd(15.0, 'shup')
NP(15.25, rows=(0, 1, 1)); snd(15.25, 'shup')
NP(15.5, rows=(1, 1, 1), armL=150); snd(15.5, 'shup')
NP(15.7, armL=120); NP(15.85, armL=150); snd(15.7, 'pat'); snd(15.85, 'pat')

# ================================================================ SHOT 6 (16.0-18.0) yellow balloon, hug, cam A
cut(16.0, dict(loc=(NX2 - 0.25, -2.4, 0.33), tgt=(NX2 - 0.25, 0, 0.45), lens=40, fstop=5.6))
NP(16.0, rz=-60, armL=0, head=(0, 10), sq=1.1, cheek=0.6)
TP(16.0, x=TBX - 0.16, rz=55, trunk='blow', head=(-12, 0, 0), wide=1.0, ears=0.6, legs=(0, 0, 0, 0))
vis(BAL['yel']['root'], 16.0, True)
attach_string('yel', trunk_tip, 16.0, 17.0, lambda t: Vector((0.0, 0.0, 0.2 * (0.5 + 0.5 * min(1, (t - 16.0) / 0.9)) * 1.2)))
for tt, s, w in ((16.0, 0.3, 1.0), (16.33, 0.55, 1.05), (16.66, 0.8, 1.15), (16.95, 1.0, 1.35)):
    k(BAL['yel']['body'], 'scale', tt, (s, s, s)); TP(tt, wide=w); snd(tt, 'toot_rise', s)
hide_string('yel', 16.0)
NYc = Vector((NX2 - 0.27, NY + 0.02, clay.ground_z(NX2, NY) + 0.24))   # balloon on Nib's left, his face pressed into it
bal_at('yel', 17.0, trunk_tip_pos2 := (TBX + 0.02, TY - 0.3, 0.6))
TP(17.0, trunk='reach', side=0.1, wide=1.0, head=(10, -10, 0))
bal_at('yel', 17.4, NYc)
NP(17.4, armL=110, armR=110, rz=-52, eo=0.0, cheek=0.7, head=(-5, -15))      # hug, nose pressed in
snd(17.4, 'nose_squee'); snd(17.3, 'swell')
TP(17.6, ears=-0.2, trunk='down', head=(0, -15, 0), eo=0.8)
bal_at('yel', 18.0, NYc + Vector((0, 0, 0.005)))

# ================================================================ SHOT 7 (18.0-22.3) WAIT FOR IT, cam B with balloon and Toot behind
def B7(t):
    c = Vector((NX2 - 0.12, NY, clay.ground_z(NX2, NY) + 0.22))
    rig.shot(cam, t, c + Vector((0.12, -1.55, 0.08)), c + Vector((0, 0, 0.04)), 35, 5.0)
B7(18.0)
snd(18.0, 'music_out')
NP(18.0, cheek=0.7, eo=0.0)
NP(18.3, cheek=1.0); snd(18.3, 'creak')                                 # stage 1 cheeks puff
NP(18.6, cheek=1.1, eo=1.0, wide=1.3, pu=0.8, mouth='smile')                          # stage 2 eyes open, bulge
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 18.9, 1.0)
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 19.0, 0.85)
k(N['spike_rows'][0].data.shape_keys.key_blocks['flat'], 'value', 19.1, 1.0)
snd(18.95, 'tk')
NP(19.2, cheek=1.2, wide=1.35)                                         # stage 3 trembles
for i, tt in enumerate((19.25, 19.33, 19.42, 19.5)):
    NP(tt, x=NX2 + (0.004 if i % 2 else -0.004))
    bal_at('yel', tt, NYc + Vector((0.003 if i % 2 else -0.003, 0, 0)), sq=(1.02, 1.0, 0.98))
snd(19.25, 'creak')
TP(19.3, ears=2.2, eo=0.0)                                              # hides behind his ears
TP(19.45, ears=2.0, eo=1.0, look=(15, -10))                            # peeks one eye
NP(19.5, x=NX2, cheek=1.2)
NP(20.5, cheek=1.2)                                                     # frozen, silence 19.5-20.5
# 20.5 the breath escapes the wrong end
vis(tail_puff, 0.0, False); vis(tail_puff, 20.5, True); vis(tail_puff, 21.2, False)
k(tail_puff, 'location', 20.5, tuple(N['root'].location + Vector((0.12, 0.14, 0.1))))
k(tail_puff, 'scale', 20.5, (0.4, 0.4, 0.4)); k(tail_puff, 'scale', 21.0, (1.4, 1.4, 1.4))
k(tail_puff, 'location', 21.0, tuple(N['root'].location + Vector((0.3, 0.3, 0.12))))
snd(20.5, 'leak')
for i, tt in enumerate((20.5, 20.6, 20.7, 20.8, 20.9, 21.0, 21.1)):
    NP(tt, tail=40 if i % 2 else -40, x=NX2 - 0.006 * i, cheek=1.2 - 0.17 * i, sq=1.08 - 0.03 * i)
    bal_at('yel', tt, NYc + Vector((-0.006 * i, 0, 0)))
NP(21.3, tail=0, cheek=0.0, sq=0.92, wide=1.35, pu=0.6, mouth=None)                 # both frozen, eyes wide
TP(21.3, ears=0.6, eo=1.0, look=(0, -20), trunk='toot', head=(5, 0, 0))     # Toot looks into his own trunk tip
NP(21.8, wide=1.0, pu=1.0, cheek=0.3, eo=0.4)                            # relieved smile
snd(21.8, 'phew')
# 22.0-22.3 rows spring back front, middle, back (bristle)
NP(22.0, rows=(0, 1, 1), bristle=0.6); snd(22.0, 'boing_small')
NP(22.1, rows=(0, 0, 1), bristle=0.8); snd(22.1, 'boing_mid')
NP(22.2, rows=(0, 0, 0), bristle=1.0); snd(22.2, 'boing_big')
bal_at('yel', 22.2, NYc + Vector((-0.04, 0, 0)), sq=(1.08, 0.92, 1.0))
pop('yel', 22.3, tuple(NYc + Vector((-0.04, 0, 0))), '#FFD23F', 1.2)

# ================================================================ SHOT 8 (22.3-23.5) curl, bounces to the stump, cam A
cut(22.3, dict(loc=(NX2 - 0.05, -2.5, 0.33), tgt=(NX2 - 0.05, 0, 0.42), lens=40, fstop=5.6))
NP(22.3, wide=1.4, pu=0.5, eo=1.0, sq=1.1, bristle=0.4, armL=150, armR=150, cheek=0)
tb = curl(22.4)
SX, SY = 0.62, 0.3    # rest spot by the stump
NP(tb + 0.15, bz=0.12); NP(tb + 0.35, bz=0.0, x=NX2 + 0.08, ballrot=-90)
NP(tb + 0.5, bz=0.06, x=NX2 + 0.12); NP(tb + 0.65, bz=0.0, x=SX - 0.02, y=SY, ballrot=-200)
NP(23.3, x=SX, y=SY, ballrot=-200)
snd(tb + 0.35, 'boing_mid'); snd(tb + 0.65, 'boing_small')
k(N['ball_eye']['lid'], 'rotation_euler', 22.9, (math.radians(90), 0, 0))
k(N['ball_eye']['lid'], 'rotation_euler', 23.05, (math.radians(-40), 0, 0))
k(N['ball_eye']['lid'], 'rotation_euler', 23.3, (math.radians(90), 0, 0))
snd(22.9, 'music_back')

# ================================================================ SHOT 9 (23.5-25.0) Toot's idea: more!, cam C on Toot
TX2 = TBX - 0.16
def C2(t):
    c = Vector((TX2, TY, clay.ground_z(TX2, TY) + 0.33))
    rig.shot(cam, t, c + Vector((0.5, -1.65, -0.06)), c + Vector((0, 0, 0.04)), 35, 4.0)
C2(23.5)
TP(23.5, x=TX2, rz=40, look=(35, -15), ears=-0.6, head=(10, -25, 0), trunk='down', sq=1.0, wide=1.0)
TP(23.9, ears=-0.7)
TP(24.1, ears=1.0, wide=1.15, head=(-5, 0, 0), look=(0, 0)); snd(24.1, 'ding_low')
TP(24.4, sq=1.1, trunk='toot', wide=1.0); snd(24.35, 'sniff_big')
TP(24.75, sq=1.22)

# ================================================================ SHOT 10 (25.0-27.3) three giant balloons, cam A wide-ish
cut(25.0, dict(loc=(TX2 + 0.1, -3.0, 0.4), tgt=(TX2 + 0.1, 0, 0.62), lens=35, fstop=5.6))
TP(25.0, trunk='blow', sq=1.15, head=(-15, 0, 0))
GIANT = (('ora', Vector((-0.2, 0.05, 0.75))), ('pur', Vector((0.15, 0.0, 0.85))), ('grn', Vector((0.0, 0.12, 1.05))))
for i, (kk, off) in enumerate(GIANT):
    t0 = 25.0 + 0.6 * i
    vis(BAL[kk]['root'], t0, True)
    snd(t0, 'toot_scale', i)
    for tt, s in ((t0, 0.2), (t0 + 0.25, 0.6), (t0 + 0.5, 1.0)):
        k(BAL[kk]['body'], 'scale', tt, (s, s, s))
    TP(t0 + 0.25, sq=1.15 - 0.06 * i)
    # rise from tip to its place in the bunch
    def offf(t, t0=t0, off=off):
        u = max(0.0, min(1.0, (t - t0) / 0.7))
        return Vector((0, 0, 0.12)) * (1 - u) + off * u + Vector((0.015 * math.sin(t * 3 + t0), 0, 0.01 * math.sin(t * 2.3)))
    if kk == 'grn':
        def offg(t, f0=offf):
            if t < 44.5:
                return f0(t)
            u = min(1.0, (t - 44.5) / 0.9)
            return f0(t) * (1 - u) + Vector((0.12, 0.0, 0.42)) * u
        attach_string(kk, trunk_tip, t0, 45.55, offg)
    else:
        attach_string(kk, trunk_tip, t0, {'ora': 37.15, 'pur': 39.75}[kk], offf)
TP(26.8, trunk='blow', side=0.03); TP(26.95, side=-0.03); TP(27.1, side=0.0)      # twirls the tip twice
snd(26.8, 'whip'); snd(26.95, 'whip')
TP(27.2, sq=1.0)

# ================================================================ SHOT 11 (27.3-31.0) lift-off, cam D
Dw = dict(loc=(0.1, -3.4, 0.12), tgt=(0.1, 0.0, 0.8), lens=30, fstop=8.0)
cut(27.3, Dw)
TP(27.3, rz=60, head=(25, -15, 0), eo=0.0, trunk='up', lean=12)                     # proud bow, eyes closed
TP(27.8, z=0.0, legs=(0, 0, 0.03, 0.03), lean=16)                                     # back feet lift
TP(28.2, z=0.04, legs=(0.0, 0.0, 0.06, 0.06), lean=10)
TP(28.5, z=0.09, lean=4)
uncurl(27.4)
NP(27.6, x=SX, y=SY, rz=-60, eo=1.0, wide=1.2, pu=1.15, cheek=0.2)                    # sparkling eyes
NP(28.2, wide=1.4, pu=0.6, armL=120, head=(-25, 15), look=(10, 25))                    # points
TP(28.6, z=0.14, eo=1.0, look=(0, -35), head=(25, 0, 0), legs=(0.0, 0.0, 0.0, 0.0))   # opens eyes, looks down
TP(29.25, z=0.17)
snd(28.6, 'music_stop')
TP(29.3, z=0.2, wide=1.4, pu=0.5, ears=1.6, dangle=25, head=(5, 0, 0))                # LAUGH 4: eyes pop, ears out
snd(29.3, 'scrabble'); snd(29.35, 'slide_up')
for i, tt in enumerate((29.4, 29.55, 29.7, 29.85, 30.0, 30.2, 30.4, 30.6, 30.8, 31.0)):
    TP(tt, z=0.2 + 0.11 * (i + 1), dangle=25 if i % 2 else -25, sq=1.12, lean=0)
TP(30.3, head=(0, 0, 10)); TP(30.6, head=(0, 0, -10))       # shakes trunk: wound on
TP(30.8, head=(0, 0, 0), ears=0.4, wide=1.15, pu=1.0, worry=0.6)        # small unsure wave
NP(29.6, x=SX - 0.15, y=SY - 0.05); NP(30.2, x=TX2 + 0.08, y=TY - 0.05, head=(-35, 0), look=(0, 30)); NP(31.0, x=TX2 + 0.02, y=TY - 0.06)

# ================================================================ SHOT 12 (31.0-32.3) tiny hop, bottom squash
TOP_Z = 0.2 + 0.11 * 10
NP(31.2, z=0.0, sq=0.85); NP(31.45, z=0.08, sq=1.15, armL=170, armR=170); snd(31.4, 'hup')
NP(31.7, z=0.0, sq=0.65, armL=60, armR=60, head=(0, 0), look=(0, 20)); snd(31.7, 'bomp')
vis(nose_scrap_y, 31.9, True)
NP(32.0, sq=0.9, look=(0, -20), head=(15, 0))
NP(32.3, sq=1.0)

# ================================================================ SHOT 13 (32.3-35.5) low point and turn: B, E, B
NX3 = TX2 + 0.02
def B13(t):
    c = Vector((NX3, TY - 0.06, clay.ground_z(NX3, TY) + 0.17))
    rig.shot(cam, t, c + Vector((-0.3, -1.0, 0.18)), c, 35, 4.0)
B13(32.3)
NP(32.3, head=(25, 0), eo=0.6, armL=-10, armR=-10, look=(0, -10), worry=1.0)
k(N['earL'], 'rotation_euler', 32.5, (math.radians(40), math.radians(20), 0))
k(N['earR'], 'rotation_euler', 32.5, (math.radians(40), math.radians(-20), 0))
NP(33.2, head=(28, 0))
def E(t, hz):
    c = Vector((TX2 + 0.1, TY, hz))
    rig.shot(cam, t, c + Vector((0.3, -1.9, -0.35)), c + Vector((0, 0, 0.25)), 35, 5.6)
E(33.3, TOP_Z + 0.45)
TP(33.3, head=(30, 0, 0), look=(0, -35), ears=-0.3, wide=1.0)
TP(33.6, ears=0.2, eo=0.7, worry=0.4); snd(33.6, 'toot_kind')
TP(33.8, head=(30, 0, 8)); TP(34.0, head=(30, 0, -4))
B13(34.0)
NP(34.0, head=(-30, 0), look=(0, 30), eo=1.0)                     # looks up at the sound
vis(nose_scrap_y, 34.2, False)
NP(34.3, head=(25, 0), look=(0, -20), armL=80)                    # looks at the scrap in his paw
NP(34.65, head=(10, -45), look=(-35, 0), armL=40, armR=60)        # turns, touches a spike
snd(34.75, 'ting')
NP(35.0, head=(-35, 0), look=(0, 30), armR=0)                     # looks up at the balloons
NP(35.25, wide=1.25, pu=1.15, eo=1.0, worry=0.0)                               # idea, ears perk
k(N['earL'], 'rotation_euler', 35.25, (0, math.radians(20), 0)); k(N['earR'], 'rotation_euler', 35.25, (0, math.radians(-20), 0))
snd(35.25, 'ding_bright')

# ================================================================ SHOT 14 (35.5-37.0) stump, curl on purpose, kick, cam D
cut(35.5, Dw)
STX, STY = 0.8, 0.5
SZ = clay.ground_z(STX, STY) + 0.27
NP(35.5, wide=1.0, pu=1.0, rz=-120)
NP(35.65, x=0.5, y=0.25, z=0.12, sq=1.1); snd(35.65, 'hup')
NP(35.8, x=STX, y=STY, z=0.27 - 0.0, sq=0.92); snd(35.8, 'hup')
NP(35.95, head=(-30, 30), look=(-20, 30), sq=1.08); snd(35.95, 'sniff_short')
tb = curl(36.05)
# ball: rolls off the stump, bounces off the ground, rises to Toot's feet
FZ = TOP_Z    # Toot's feet height (root z)
NP(tb + 0.1, x=STX - 0.08, z=0.25, ballrot=-60)
NP(tb + 0.3, x=TX2 + 0.2, z=0.0, ballrot=-200); snd(tb + 0.3, 'boing_big')
NP(tb + 0.55, x=TX2 + 0.08, z=FZ - 0.12, ballrot=-320)
TP(36.6, wide=1.3, look=(10, -30), legs=(0, 0, -0.03, 0))
TP(36.85, legs=(0, 0, 0.06, 0), dangle=-30); snd(36.88, 'kick')
NP(36.9, x=TX2 + 0.04, z=FZ - 0.05, sq=0.85, ballrot=-340)     # foot and ball squash

# ================================================================ SHOT 15 (37.0-38.3) first rescue pop, cam E
E(37.0, FZ + 0.45)
NP(37.1, x=TX2 - 0.08, z=FZ + 0.62, sq=1.0, ballrot=-420)
k(BAL['ora']['body'], 'scale', 37.1, (1.0, 1.0, 1.0)); k(BAL['ora']['body'], 'scale', 37.15, (1.04, 1.04, 0.92))
POZ = None
pop_balloon('ora', 37.2, '#FF8A2A', 1.6, chime=True)
TP(37.2, worry=0.0, z=FZ - 0.12, wide=1.4, pu=0.5, ears=1.8, sq=1.2); snd(37.25, 'stretch')
TP(37.45, z=FZ - 0.07, sq=0.9); TP(37.65, z=FZ - 0.1, sq=1.05); TP(37.85, z=FZ - 0.09, sq=1.0)
TP(38.0, wide=1.1, pu=1.0, ears=0.6, head=(-10, 0, 0)); TP(38.1, head=(10, 0, 0)); TP(38.2, head=(-10, 0, 0))   # nods fast
NP(37.4, x=TX2 - 0.1, z=FZ + 0.4); NP(37.9, x=TX2 + 0.05, z=0.3)

# ================================================================ SHOT 16 (38.3-41.8) second pop, pancake landing, cam D
cut(38.3, Dw)
FZ2 = FZ - 0.09
NP(38.6, x=TX2 + 0.1, z=0.0, ballrot=-520); snd(38.6, 'boing_big')
TP(38.8, z=FZ2 - 0.1, legs=(0, 0, -0.03, 0), wide=1.0)
NP(39.2, x=TX2 + 0.02, z=FZ2 + 0.25, ballrot=-640); snd(39.1, 'whoosh')
TP(39.2, look=(0, 30), head=(-30, 0, 0), wide=1.25)
NP(39.7, x=TX2 + 0.08, z=FZ2 + 0.7, ballrot=-760)
pop_balloon('pur', 39.8, '#A66BFF', 1.6, chime=True)
TP(39.8, z=FZ2 - 0.15, wide=1.3, ears=1.5)
TP(40.1, z=FZ2 * 0.45, sq=1.1, dangle=20); snd(40.0, 'fall_whistle')
TP(40.45, z=0.02, sq=1.15)
TP(40.5, z=0.0, sq=0.55, ears=-2.4, wide=1.0, legs=(0, 0, 0, 0), dangle=0, trunk='up'); snd(40.5, 'bomp_big')    # pancake
TP(40.75, sq=0.55); TP(40.85, sq=1.1); TP(41.0, sq=1.0)
NP(39.95, x=TX2 + 0.3, z=0.7); NP(40.6, x=STX, y=STY, z=0.27, ballrot=-900)          # ball lands on the stump
snd(40.6, 'boing_small')
uncurl(40.9)
NP(41.2, x=STX, y=STY, z=0.27, rz=-110, armL=60, armR=60, sq=0.9, cheek=0.3)          # sits, arms out
TP(41.4, ears=-1.6, eo=1.0, look=(25, 0))                                               # lifts one ear and peeks
# green balloon keeps bobbing above on its string (still wound on the trunk until 41.8)

# ================================================================ SHOT 17 (41.8-44.5) HEART, cam A
cut(41.8, dict(loc=(TX2 + 0.23, -2.5, 0.3), tgt=(TX2 + 0.23, 0, 0.4), lens=40, fstop=5.6))
NX4 = TX2 + 0.46
NP(41.8, x=NX4, y=TY - 0.05, z=0.0, rz=-60, sq=1.0, armL=0, armR=0, cheek=0.2)
TP(41.8, ears=0.0, sq=1.0, trunk='curl', rz=60, head=(5, -10, 0), eo=1.0, wide=1.0)
TP(42.4, head=(25, -20, -10), lean=10, trunk='hug')        # leans down, cheek to Nib
NP(42.5, armL=80, armR=80)
NP(42.8, armL=20, armR=20, head=(5, 40), look=(30, 0), wide=1.1, worry=0.9)   # worried glance back at his spikes
TP(43.1, head=(28, -22, -14), lean=14)                     # nuzzles in anyway
NP(43.3, armL=120, armR=120, head=(-10, -10), eo=0.0, cheek=0.6, wide=1.0, worry=0.0)   # hugs the base of his trunk
TP(43.3, eo=0.0)
NP(44.3, cheek=0.6); TP(44.3, eo=0.0)
snd(42.6, 'sigh')

# ================================================================ SHOT 18 (44.5-50.0) BUTTON, cam H
cut(44.5, dict(loc=(NX4 - 0.3, -2.7, 0.3), tgt=(NX4 - 0.3, 0, 0.5), lens=35, fstop=5.6))
TP(44.5, x=TX2 - 0.12, lean=0, head=(0, -10, 0), eo=1.0, trunk='reach', side=0.08, rz=40)
NP(44.5, armL=0, armR=0, eo=1.0, cheek=0.2, rz=-25, head=(0, 0))
NP(44.8, armL=90, armR=90, head=(-20, 0))                     # reaches
NP(45.0, armL=40, armR=40, head=(5, 45), look=(30, 0))        # stops, looks at spikes
NP(45.15, head=(5, 30)); NP(45.25, head=(5, 55)); NP(45.35, head=(0, 0))   # shakes his head
NP(45.5, armL=150, head=(-10, 0))                              # taps his own nose
snd(45.5, 'nose_squee')
nose_top = lambda: N['nose'].matrix_world.translation + Vector((0, 0.0, 0.03))
NPT = None
def grn_off(t):
    if t < 45.6:
        return Vector((0.0, 0.0, 0.29 * 1.2 + 0.08)) + (Vector((0.2, 0, 0.25)) if t < 45.0 else Vector((0.08, 0, 0.12)))
    u = t - 45.6
    wob = 0.03 * math.sin(u * 10) * math.exp(-u * 2.5)
    back = 0.0 if t < 46.6 else 0.035 * min(3, int((t - 46.6) / 0.45) + 1)
    return Vector((wob, back, 0.29 * 1.18))
hide_string('grn', 45.6)
def _nose_balance():
    for f in range(F(45.6), F(48.0)):
        sc.frame_set(f)
        t = (f - 1) / 12
        BAL['grn']['root'].location = nose_top() + grn_off(t)
        BAL['grn']['root'].keyframe_insert('location', frame=f)
DEFER.append(_nose_balance)
NP(45.6, armL=110, armR=110, head=(-30, 0), look=(0, 30), eo=1.0)
NP(45.8, head=(-30, 6)); NP(46.0, head=(-30, -6)); NP(46.25, head=(-30, 0))     # wobble left, right, steady
NP(46.4, armL=95, armR=95, lean=-10, eo=0.0, cheek=0.5)                            # seal, proud, eyes closed
TP(46.4, trunk='down', ears=1.0); TP(46.55, ears=0.3); TP(46.7, ears=1.0); TP(46.85, ears=0.3)   # claps his ears
snd(46.4, 'ear_clap'); snd(46.7, 'ear_clap'); snd(46.6, 'drumroll')
for i, tt in enumerate((47.05, 47.5, 47.95)):
    TP(tt, wide=1.0 + 0.12 * (i + 1), ears=0.65)
    NP(tt, lean=-10 - 3 * i)
k(BAL['grn']['body'], 'scale', 47.92, (1.0, 1.0, 1.0)); k(BAL['grn']['body'], 'scale', 47.97, (1.04, 0.92, 1.04))
snd(47.6, 'music_stop')
pop_balloon('grn', 48.0, '#4CD964', 1.5)
NP(48.0, wide=1.4, pu=0.5, eo=1.0, armL=100, armR=100, cheek=0.0, bristle=0.4, lean=0)   # no curl
vis(nose_scrap_g, 48.25, True)
TP(48.0, wide=1.4, pu=0.5)
NP(48.4, head=(0, 25), look=(25, 0), wide=1.2, pu=0.8); TP(48.4, look=(-25, 0), head=(0, 10, 0))   # eyes to camera
blink(N, 48.75, look=(25, 0), pupil=0.8); blink(T, 48.75, look=(-25, 0))
snd(48.3, 'cricket')
NP(49.0, head=(0, -10), look=(-20, 0), wide=1.0, pu=1.0, bristle=0.0, cheek=0.5, eo=0.3)
TP(49.0, look=(20, 0), head=(0, -10, 0), wide=1.0, pu=1.0, eo=0.3)
for i, tt in enumerate((49.1, 49.22, 49.34, 49.46)):
    NP(tt, sq=1.04 if i % 2 else 0.97); TP(tt, sq=1.03 if i % 2 else 0.98)
snd(49.1, 'giggle')
TP(49.55, trunk='blow', eo=1.0, head=(-10, 0, 0))
vis(BAL['red2']['root'], 49.55, True)
attach_string('red2', trunk_tip, 49.55, 50.0, lambda t: Vector((0, 0, 0.1 + 0.08 * (t - 49.55) / 0.45)))
for tt, s in ((49.55, 0.2), (49.95, 0.6)):
    k(BAL['red2']['body'], 'scale', tt, (s, s, s))
snd(49.6, 'inflate', 0.4)
NP(49.6, armL=150, armR=150, z=0.02, feet=(0.02, 0.02), eo=1.0, wide=1.1, pu=1.15, head=(-15, 10), look=(10, 15))

# ================================================================ SHOT 19 (50.0-54.0) end card
cut(50.0, dict(loc=(0.0, -2.0, 1.75), tgt=(0.0, 1.0, 1.95), lens=35, fstop=11))
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
ttl = clay.text3d('series', 'Nib and Toot', 0.18, '#E2611B', font=FONT, extrude=0.03, bevel=0.007)
sub = clay.text3d('subscribe', 'Subscribe for more', 0.112, '#FFFFFF', font=FONT, extrude=0.025, bevel=0.005)
for ob in (ttl, sub):
    ob.data.space_character = 1.06
# clay plaques behind the words so they read on any phone (children of the text: local z = world -y)
clay.blob('series_plaque', (0.56, 0.15, 0.035), (0, 0.0, -0.06), clay.mat_clay('plaque_cream', '#FFF1D6', dent=0.3), ttl, lumpy=0.02)
clay.blob('sub_plaque', (0.52, 0.1, 0.035), (0, 0.0, -0.06), clay.mat_clay('plaque_red', '#E8453C', dent=0.3), sub, lumpy=0.02)
ttl.location = (0.0, 1.0, 2.2); sub.location = (0.0, 1.0, 1.72)
for ob in (ttl, sub):
    vis(ob, 0.0, False)
vis(ttl, 50.0, True); vis(sub, 51.6, True)
k(ttl, 'scale', 50.0, (0.5, 0.5, 0.5)); k(ttl, 'scale', 50.35, (1.08, 1.08, 1.08)); k(ttl, 'scale', 50.6, (1.0, 1.0, 1.0))
k(sub, 'scale', 51.6, (0.5, 0.5, 0.5)); k(sub, 'scale', 51.95, (1.06, 1.06, 1.06)); k(sub, 'scale', 52.2, (1.0, 1.0, 1.0))
for ob in (N['root'], T['root']):
    pass
snd(50.0, 'theme')
snd(51.6, 'ding_bright')

# ================================================================ finish
for job in DEFER:
    job()
rig.finish_curves()
rig.step_camera(cam)

import json
with open(os.path.join(HERE, 'sound_cues.json'), 'w') as fh:
    json.dump(sorted(SOUND, key=lambda x: x[0]), fh, indent=0)

if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=args.save)

os.makedirs(args.out, exist_ok=True)
if args.still:
    for ts in args.still.split(','):
        t = float(ts)
        sc.frame_set(F(t))
        sc.render.filepath = os.path.join(args.out, 'still_%05.2f.png' % t)
        bpy.ops.render.render(write_still=True)
else:
    a, b = (args.frames.split(':') if args.frames else (sc.frame_start, sc.frame_end))
    sc.frame_start, sc.frame_end = int(a), int(b)
    sc.render.filepath = os.path.join(args.out, 'f_')
    bpy.ops.render.render(animation=True)
