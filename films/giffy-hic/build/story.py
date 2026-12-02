"""HIC! in 3D: the story clock and Giffy's state at time t, ported one for one from the approved 2D
film (films/hic/score.js and film.js), so the 2D soundtrack (out/music.wav) stays in sync.
Pure Python (no bpy). 2D units are kept: px, y down; GR = 1620 is the ground line; 500 px = 1 m."""
import math

GR = 1620.0
F2 = 1 / 24          # the 2D film's frame (pop shapes keep their 2D timing)


def B(bar, beat=1.0):
    return ((bar - 1) * 4 + (beat - 1)) * 0.5


BEAT = 0.5
DURATION = B(28)
Y = dict(
    munch=(B(1, 1), B(1, 2)), gulp=B(1, 2), lumpDown=(B(1, 3), B(2, 1)), land=B(2, 1), rumble=(B(2, 2), B(2, 3)),
    climb1=(B(2, 3), B(2, 4)), pop1=B(2, 4), capNose=B(3, 1), reach=B(3, 2), blow=B(3, 1),
    climb2=(B(3, 3), B(4, 2)), eye2=B(3, 4), pop2=B(4, 3), idea=B(4, 4),
    # knot (v6): tied on screen, then the three queued hiccups untie it step by step
    stretchUp=(B(5, 1), B(5, 2.5)), wrap=(B(5, 2.5), B(6, 1.5)), tie=(B(6, 1.5), B(6, 2.5)), smug=B(6, 3),
    q1=(B(6, 4), B(7, 1.5)), q2=(B(7, 2), B(7, 3)), q3=(B(7, 3.25), B(7, 4)),
    swell=(B(7, 4), B(8, 1.5)), creak=B(8, 1.5), trip=(B(8, 2.5), B(8, 3), B(8, 3.5)), slinky=B(8, 4),
    # no water (v6): false calm, a sneaky hiccup creeps up, freezes when he looks; the big HIC (rocket) squashes
    # his neck into an accordion where he stands (no flying)
    calm=B(9, 1), sigh=B(9, 2), sneak1=(B(9, 3), B(10, 1)), glance=B(10, 1), sneak2=(B(10, 2), B(10, 4)), take=B(10, 4), rocket=B(11, 1),
    dazed=B(12, 2), climb4=(B(12, 3), B(13, 1)), pop4=B(13, 2), pop4b=B(13, 4),
    flick=B(14, 1), catch=B(14, 2), climb5=(B(15, 1), B(16, 1)), boing=B(16, 1), turn=B(16, 3), down5=(B(16, 3), B(17, 3)),
    pomp=B(17, 4), lookBack=B(18, 1), lookCam=B(18, 2), ping=(B(18, 3), B(20, 1)),
    climb6=(B(20, 1), B(21, 3)), hush=(B(21, 3), B(22, 1)), pop6=B(22, 1), clonk=B(22, 2), night=B(22, 3), stars=(B(22, 4), B(23, 3)), title=B(23, 3),
    listen=(B(22, 4), B(23, 1), B(23, 2)), phew=B(23, 3), sunUp=B(25, 2) + 0.25,
    moon=(B(24, 1), B(24, 3)), snore=B(24, 3), tick=B(25, 1), eyeOpen=B(25, 2), eyeCam=B(25, 3), push=(B(25, 4), B(26)),
    logo=B(26), subscribe=B(27),
)
_p = []
_t, _end = Y['ping']
while _t < _end - 1e-6:
    _p.append(_t)
    _t += BEAT if _t < B(19) else (BEAT / 2 if _t < B(19, 3) else BEAT / 4)
Y['pings'] = _p
POPS = [Y['pop1'], Y['pop2'], *Y['trip'], Y['rocket'], Y['pop4'], Y['pop4b'], Y['pop6'], Y['eyeOpen']]


def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def seg(t, a, b):
    return cl((t - a) / (b - a))


def ss(x):
    return x * x * (3 - 2 * x)


def eo(x):
    return 1 - (1 - x) ** 3


def ei(x):
    return x * x * x


def lerp(a, b, k):
    return a + (b - a) * k


def inR(t, a, b):
    return a <= t < b


def pulse(t, t0, d=0.25):
    return 1 - (t - t0) / d if t0 <= t < t0 + d else 0.0


def ratchet(t, a, b, n):
    k = seg(t, a, b) * n
    if k >= n:
        return 1.0
    i = math.floor(k); f = k - i
    return (i + eo(min(1, f / 0.45))) / n


def popK(t, tp):
    if t < tp - 3 * F2:
        return 0.0
    if t < tp:
        return -0.07 * seg(t, tp - 3 * F2, tp)
    if t < tp + F2:
        return 0.26
    d = t - tp - F2
    return 0.26 * math.exp(-d * 7) * math.cos(d * 21)


X0 = 330.0
REST = dict(x=X0, y=GR, s=1, eyes='normal', lid=1, mouth='smile', bumps=None, lean=0.2, headRot=0.0)
SLEEP_ROT = 0.3
KNOTU = 0.42          # 3D: a little lower than 2D (0.5), so the loop clears his chin
LONG = 560.0          # neck length while he ties / unties it (2D px)
WRAPR = 92.0          # 3D: loop radius while his head travels round (2D uses 120); keeps his head clear of the trunk


def slinky(t):
    """After the untie: the long neck eases back to normal with a small wobble; big eyes, ears droop."""
    d = t - Y['slinky']
    return dict(neckLen=390 + 170 * math.exp(-d * 5) * math.cos(d * 9), lean=lerp(0.06, 0.2, seg(d, 0, 0.6)),
                bend=lerp(0.02, 0.12, seg(d, 0, 0.6)), headRot=0.1, eyes='pop', mouth='o', brows='up',
                earsUp=lerp(1, -0.6, seg(d, 0, 0.3)), cheeks=0)


def giffy(t):
    """Port of film.js twigs(t). Returns the 2D state dict (plus a few 3D-only keys)."""
    o = dict(REST); o['bumps'] = []
    pops = []
    st = pops.append
    if t < B(3):   # ---- HOOK
        o['headRot'] = 0
        if t < Y['gulp']:
            o.update(mouth='munch', cheeks=0.9 + 0.2 * abs(math.sin(t * 16)), eyes='happy')
            o['mouthK'] = 0.25 + 0.25 * abs(math.sin(t * 16))
        elif t < Y['lumpDown'][0]:
            o.update(mouth='o', eyes='wide', cheeks=lerp(1, 0, seg(t, Y['gulp'], Y['gulp'] + 0.1)), brows='up', earsUp=0.6)
        elif t < Y['land']:
            k = ss(seg(t, *Y['lumpDown']))
            o['leafLump'] = lerp(0.84, 0.02, k); o['bumps'].append(dict(u=o['leafLump'], r=30, spread=0.05, kind='leaf'))
            o.update(mouth='blep', eyes='happy', brows='neutral')
        elif t < Y['rumble'][0]:
            o.update(bellyBump=1.2 * pulse(t, Y['land'], 0.35) + 0.3, mouth='smile', eyes='happy')
        elif t < Y['climb1'][0]:
            o.update(bellyBump=0.6 + 0.6 * abs(math.sin((t - Y['rumble'][0]) * 18)), rot=0.025 * math.sin((t - Y['rumble'][0]) * 18),
                     eyes='normal', lookY=1, brows='sad', mouth='o')
        elif t < Y['pop1']:
            k = ratchet(t, Y['climb1'][0], Y['climb1'][1] - 0.04, 4)
            o['bumps'].append(dict(u=lerp(0.02, 0.84, k), r=40))
            o.update(eyes='normal', cross=0.8 * k, lookY=lerp(1, -0.2, k), brows='sad', mouth='o', cheeks=0.8 if k > 0.9 else 0)
        else:
            st(Y['pop1'])
            o['bumps'].append(dict(u=0.86, r=30 * (1 - seg(t, Y['pop1'], Y['pop1'] + 0.12))))
            o['headRot'] = lerp(-0.3, 0, ss(seg(t, Y['pop1'], B(3))))
            o.update(eyes='wide', mouth='hic', brows='up', earsUp=1)
        return finish(o, pops, t)
    if t < B(5):   # ---- PLAIN HICCUP: second leaf, HUC takes it
        o.update(headRot=0, eyes='normal', mouth='smile', brows='up', cheeks=0)
        if t >= Y['reach']:
            k = ss(seg(t, Y['reach'], Y['reach'] + 0.3))
            o.update(lean=lerp(0.2, 0.42, k), headRot=lerp(0, -0.25, k), lookY=-0.8, look=0.6, mouth='o', brows='neutral')
            o['yaw3'] = math.radians(55) * k; o['pitch3'] = math.radians(20) * k; o['neckLen3'] = lerp(1, 1.15, k)
        if t >= Y['reach'] + 0.35:
            k = ss(seg(t, Y['reach'] + 0.35, Y['reach'] + 0.5))
            o.update(lean=0.3, headRot=0, leafInMouth=1, mouth='smile', eyes='happy')
            o['yaw3'] = math.radians(55) * (1 - k); o['pitch3'] = math.radians(20) * (1 - k); o['neckLen3'] = lerp(1.15, 1, k)
        if t < Y['pop2']:
            a, b = Y['climb2']
            if t >= a:
                k = ratchet(t, a, b, 6); o['bumps'].append(dict(u=lerp(0.02, 0.84, k), r=40)); o['bellyBump'] = 1 - seg(t, a, a + 0.2)
            elif t >= a - 0.25:
                o['bellyBump'] = seg(t, a - 0.25, a)
            if t >= Y['eye2']:
                o.update(eyes='normal', lid=1, lookY=lerp(1, -0.4, seg(t, Y['eye2'], b)), look=0.2, brows='sad', mouth='puff')
            if t >= b:
                o.update(cheeks=seg(t, b, b + 0.15), eyes='wide', lookY=-0.2)
        else:
            st(Y['pop2'])
            o['leafInMouth'] = 0
            o['bumps'].append(dict(u=0.86, r=30 * (1 - seg(t, Y['pop2'], Y['pop2'] + 0.12))))
            o['headRot'] = lerp(-0.3, 0.05, ss(seg(t, Y['pop2'], Y['pop2'] + 0.4)))
            o.update(eyes='wide', mouth='hic', earsUp=pulse(t, Y['pop2'], 0.4), brows='up')
            if t >= Y['pop2'] + 0.25:
                o.update(eyes='normal', mouth='o', look=0.8, lookY=-0.8, brows='sad')
            if t >= Y['idea']:
                o.update(eyes='normal', lookY=1, look=-0.2, brows='up', mouth='smile')
        return finish(o, pops, t)
    if t < B(9):   # ---- THE KNOT (v6): tied on screen, untied by the three trapped hiccups
        o.update(headRot=0.1, eyes='normal', lid=1, mouth='smile', brows='up', knotU=KNOTU)
        s0, s1 = Y['stretchUp']; w0, w1 = Y['wrap']; t0, t1 = Y['tie']
        if t < s1:                       # 1. stretches up tall, chin up, determined
            k = ss(seg(t, s0, s1))
            o.update(neckLen=lerp(390, LONG, k), lean=lerp(0.2, 0.06, k), bend=lerp(0.12, 0.02, k), lookY=-0.7 * k, look=0.2,
                     headRot=lerp(0.1, -0.15, k), cheeks=0.3 * k)
        elif t < t0:                     # 2. his head goes all the way round his own neck
            k = ss(seg(t, w0, w1))
            o.update(neckLen=LONG, lean=0.06, bend=0.02, knot=1, knotR=WRAPR, loopArc=k, mouth='o', brows='up', eyes='wide', look=-0.3, lookY=0.5)
        elif t < Y['trip'][0]:           # 3. pokes back up through the loop and pulls it tight
            k = ss(seg(t, t0, t1))
            o.update(knot=1, loopArc=1, pullUp=eo(seg(t, t0, t0 + 0.35)), knotR=lerp(WRAPR, 70, k), neckLen=lerp(LONG, 390, k),
                     lean=lerp(0.06, 0.2, k), bend=lerp(0.02, 0.12, k))
            if t < t1:
                o.update(mouth='puff', cheeks=0.8, eyes='narrow', lid=0.7, headRot=0.1 - 0.25 * math.sin(math.pi * k))
            if t >= Y['smug']:
                o.update(eyes='happy', mouth='smile', brows='neutral', cheeks=0, lid=1,
                         headRot=0.1 + 0.08 * math.sin((t - Y['smug']) * 12) * (1 - seg(t, Y['smug'], Y['smug'] + 0.5)))
        Q = [Y['q1'], Y['q2'], Y['q3']]; stop = [KNOTU - 0.13, KNOTU - 0.20, KNOTU - 0.27]
        arrived = 0
        for i, (a, b) in enumerate(Q):
            if t < a or t >= Y['swell'][0] + 0.3:
                continue
            k = ratchet(t, a, b, 3)
            fade = 1 - seg(t, Y['swell'][0], Y['swell'][0] + 0.3)
            o['bumps'].append(dict(u=lerp(0.02, stop[i], k), r=26 * fade, spread=0.05))
            if t >= b:
                arrived += 1
        if arrived >= 1:
            o.update(eyes='normal', lid=1, mouth='o', brows='up', lookY=1, look=0.2)
        if arrived >= 2:
            o.update(eyes='wide', brows='up')
        if arrived >= 3:
            o.update(eyes='wide', lid=1, brows='sad', mouth='wobble', lookY=0, look=0)
        if Y['swell'][0] <= t < Y['trip'][0]:
            k = seg(t, *Y['swell'])
            o.update(swell=30 * eo(k), eyes='wide', cheeks=1, mouth='puff', flush=0.6 * k, shake=2 + 3 * k)
            if t >= Y['creak']:
                o['shake'] = 1; o['swell'] += math.sin(t * 40) * 2; o['eyes'] = 'pop'
        # 4. the three trapped hiccups shove the knot undone, one step each
        if t >= Y['trip'][0]:
            for tp in Y['trip']:
                st(tp)
            h1, h2, h3 = Y['trip']; d = 0.22
            o.update(neckLen=LONG, lean=0.06, bend=0.02, headRot=0.05, swell=0, shake=0, knot=1, knotR=lerp(70, WRAPR, eo(seg(t, h1, h1 + d))))
            if t < h2:
                o.update(loopArc=1, pullUp=lerp(1, 0.12, eo(seg(t, h1, h1 + d))))
            elif t < h3:
                o['loopArc'] = lerp(0.9999, 0.5, eo(seg(t, h2, h2 + d)))
            else:
                o['loopArc'] = lerp(0.5, 0, eo(seg(t, h3, h3 + d)))
            if t >= h3 + d:
                o['knot'] = 0
            o.update(eyes='pop' if t >= h3 else 'wide', mouth='hic', brows='up', earsUp=1, cheeks=0, look=0, lookY=0.3)
            if t >= Y['slinky']:
                o.update(slinky(t))
        return finish(o, pops, t)
    if t < B(14):  # ---- THE SNEAKY ONE (v6: no water, no flying)
        o.update(headRot=0.1, eyes='normal', lid=1, mouth='smile', brows='neutral')
        if t < Y['slinky'] + 1.4:
            o.update(slinky(t))
        if Y['calm'] <= t < Y['sigh']:
            o.update(eyes='closed' if inR(t, Y['calm'], Y['calm'] + 0.1) else 'normal', lookY=1 if t > Y['calm'] + 0.15 else 0, look=0.2, mouth='o', brows='up')
        if Y['sigh'] <= t < Y['sneak1'][0]:
            o.update(eyes='happy', mouth='bigsmile', brows='up', sy=1 - 0.03 * math.sin(math.pi * seg(t, Y['sigh'], Y['sigh'] + 0.5)))
        if Y['sneak1'][0] <= t < Y['take']:
            # humming, eyes shut, head swaying: he doesn't see the little bump tiptoeing up his neck
            o.update(eyes='closed', mouth='smile', brows='neutral', headRot=0.1 + 0.08 * math.sin((t - Y['sneak1'][0]) * math.pi * 2))
            if t < Y['glance']:
                k = ratchet(t, *Y['sneak1'], 3); o['bumps'].append(dict(u=lerp(0.02, 0.33, k), r=18))
            elif t < Y['sneak2'][0]:
                flat = eo(seg(t, Y['glance'], Y['glance'] + 0.06))   # he glances down: it goes flat (red light!)
                o['bumps'].append(dict(u=0.33, r=18 * (1 - flat)))
                early = t < Y['glance'] + 0.3
                o.update(eyes='normal', lookY=1 if early else -0.4, look=-0.2 if early else 0.6, brows='up', mouth='o')
                if not early:
                    o.update(mouth='smile', headRot=0.1 + 0.12 * math.sin(math.pi * seg(t, Y['glance'] + 0.3, Y['sneak2'][0])))
            else:
                k = ratchet(t, *Y['sneak2'], 3); o['bumps'].append(dict(u=lerp(0.33, 0.84, k), r=lerp(18, 34, k)))
        if Y['take'] <= t < Y['rocket']:
            o['bumps'].append(dict(u=0.85, r=34))
            o.update(eyes='pop', cheeks=1.7, mouth='puff', earsUp=1, brows='up', shake=3, headRot=0.1)
        if t >= Y['rocket']:
            # the HIC is so big its recoil slams his neck down into an accordion where he stands (feet on the ground)
            if t < Y['rocket'] + 0.2:
                st(Y['rocket'])
            z = eo(seg(t, Y['rocket'] + 0.04, Y['rocket'] + 0.16))
            o.update(zig=z, neckSquash=lerp(1, 0.66, z), lean=0.12, headRot=0.1, eyes='pop', mouth='hic' if t < Y['rocket'] + 0.3 else 'o',
                     brows='up', earsUp=1 if t < Y['rocket'] + 0.5 else -0.6, cheeks=0, sy=1 - 0.14 * pulse(t, Y['rocket'] + 0.04, 0.25))
            if t >= Y['dazed']:
                o.update(eyes='closed' if inR(t, Y['dazed'] + 0.3, Y['dazed'] + 0.38) else 'normal', lid=0.6, mouth='flat', earsUp=0)
            if Y['climb4'][0] <= t < Y['pop4']:
                k4 = ratchet(t, *Y['climb4'], 5); o['bumps'].append(dict(u=lerp(0.05, 0.84, k4), r=34))
                o.update(lookY=lerp(1, -0.2, k4), brows='sad')
                if t >= Y['climb4'][1]:
                    o['cheeks'] = 1
            if t >= Y['pop4']:
                st(Y['pop4']); e = eo(seg(t, Y['pop4'], Y['pop4'] + 0.12))
                o.update(zig=lerp(1, 0.5, e), neckSquash=lerp(0.66, 0.83, e), mouth='hic', eyes='wide')
                o['y'] = GR - 60 * math.sin(math.pi * seg(t, Y['pop4'], Y['pop4'] + 0.3))
                a = Y['pop4'] + 0.1
                if a <= t < Y['pop4b']:
                    k5 = ratchet(t, a, Y['pop4b'] - 0.1, 3); o['bumps'].append(dict(u=lerp(0.1, 0.84, k5), r=30))
                    o.update(lookY=0.8, look=-0.3, brows='angry', eyes='narrow', lid=0.7, mouth='frown')
            if t >= Y['pop4b']:
                st(Y['pop4b']); e = eo(seg(t, Y['pop4b'], Y['pop4b'] + 0.15))
                o.update(zig=lerp(0.5, 0, e), neckSquash=lerp(0.83, 1, e))
                o['y'] = GR - 90 * math.sin(math.pi * seg(t, Y['pop4b'], Y['pop4b'] + 0.35)); o.update(eyes='wide', mouth='hic')
                if t >= Y['pop4b'] + 0.3:
                    o.update(eyes='narrow', lid=0.6, brows='angry', mouth='frown', look=0, lookY=0)
        return finish(o, pops, t)
    if t < B(20):  # ---- THE PLUG (holding his breath)
        o.update(headRot=0.1, eyes='normal', lid=1, brows='up', mouth='smile', look=0, lookY=0)
        if t >= Y['catch'] - 0.15:
            o.update(mouth='o', cheeks=0.3, eyes='wide', lid=1, brows='up', sy=1 + 0.05 * seg(t, Y['catch'] - 0.15, Y['catch']))
        if t >= Y['catch']:
            o.update(mouth='puff', cheeks=1, eyes='normal', lid=1, brows='up', sy=1)
        if t >= B(14, 3):
            o.update(eyes='happy', headRot=-0.12); o['pitch3'] = math.radians(8)
        if t >= Y['climb5'][0]:
            o.update(eyes='normal', lid=0.7, brows='neutral'); o['pitch3'] = 0
            if t < Y['turn']:
                k = ratchet(t, *Y['climb5'], 8); b = dict(u=lerp(0.02, 0.84, k), r=40); o['bumps'].append(b)
                o.update(lookY=lerp(1, 0.4, k), look=0, flush=0.25 * k)
                if t >= Y['boing']:
                    o.update(cheeks=1.7 + 0.12 * math.sin(t * 50), brows='up', eyes='wide', lid=1, sy=1 + 0.05 * pulse(t, Y['boing'], 0.25))
                    b['u'] = 0.84 + 0.012 * math.sin(t * 60)
                if t >= Y['boing'] + BEAT:
                    o.update(eyes='normal', brows='up' if math.floor(t * 8) % 2 else 'neutral', flush=0.35)
            elif t < Y['pomp']:
                k = ratchet(t, *Y['down5'], 6)
                o.update(cheeks=lerp(1.7, 1, seg(t, Y['turn'], Y['turn'] + 0.3)), eyes='wide', brows='sad', lookY=1, look=lerp(0, -1, k), flush=0.4)
                o['yaw3'] = -math.radians(35) * ss(seg(t, Y['turn'], Y['down5'][1]))
                if k < 0.82:
                    o['bumps'].append(dict(u=lerp(0.84, 0.0, k / 0.82), r=40))
                else:
                    o['rumpBump'] = (k - 0.82) / 0.18
                if t >= Y['down5'][1]:
                    o.update(rumpBump=1, tailUp=0.35 * seg(t, Y['down5'][1], Y['pomp']), shake=1.5)
        if t >= Y['pomp']:
            k = seg(t, Y['pomp'], Y['pomp'] + 0.3)
            o.update(rumpBump=1 - eo(seg(t, Y['pomp'], Y['pomp'] + 0.06)), tailUp=1, rot=-0.07 * math.sin(math.pi * k),
                     y=GR - 40 * math.sin(math.pi * k), eyes='wide', brows='up', cheeks=1, mouth='puff', earsUp=1, flush=0.4)
            o['yaw3'] = -math.radians(35) * (1 - seg(t, Y['pomp'], Y['pomp'] + 0.2))
            if t >= Y['lookBack']:
                o.update(eyes='normal', lid=1, look=-1, lookY=0.6, brows='sad', earsUp=0)
                o['yaw3'] = -math.radians(60) * ss(seg(t, Y['lookBack'], Y['lookBack'] + 0.15))
            if t >= Y['lookCam']:
                o.update(look=0, lookY=0, lid=1, eyes='wide', brows='up')
                o['yaw3'] = -math.radians(60) * (1 - ss(seg(t, Y['lookCam'], Y['lookCam'] + 0.2)))
        if t >= Y['ping'][0]:
            P = Y['pings']; i = 0
            while i < len(P) - 1 and t >= P[i + 1]:
                i += 1
            top = i % 2 == 0
            k = seg(t, P[i], P[i + 1] if i + 1 < len(P) else Y['ping'][1])
            o.update(eyes='wide', brows='up', tailUp=1, mouth='clamp', look=0, lookY=0, flush=lerp(0.45, 1, seg(t, *Y['ping'])))
            o['yaw3'] = 0
            if t < Y['ping'][1]:
                u = lerp(0.84, 0.05, k) if top else lerp(0.05, 0.84, k)
                o['bumps'].append(dict(u=u, r=34))
                hp = pulse(t, P[i], 0.12)
                hitTop, hitBot = (hp, 0) if top else (0, hp)
                o.update(cheeks=1 + 0.9 * hitTop + 0.3 * seg(t, *Y['ping']), rot=-0.05 * hitBot, rumpBump=0.7 * hitBot,
                         shake=(4 if t > B(19, 3) else 2.5) if t > B(19) else 0)
                o['speed'] = 1 if t > B(19, 3) else 0
                o['rumpLift'] = 30 * hitBot
            else:
                o.update(eyes='wide', brows='sad', cheeks=1.4, tailUp=1, flush=1)
        return finish(o, pops, t)
    if t < B(24):  # ---- THE GIANT
        o.update(mouth='o', eyes='wide', lid=1, brows='up', headRot=0, look=0, lookY=0)
        if t < Y['pop6']:
            c0 = Y['climb6'][0]
            if t < c0 + 0.3:
                o.update(cheeks=lerp(1.4, 0, seg(t, c0, c0 + 0.15)), flush=lerp(1, 0, seg(t, c0, c0 + 0.3)))
            k = ratchet(t, *Y['climb6'], 6)
            o['bellyBump'] = 2 * seg(t, c0 + 0.2, c0 + 0.5) * (1 - seg(t, c0 + 0.5, c0 + 0.75)) if t < c0 + 0.75 else 0
            if t >= c0 + 0.5:
                o['bumps'].append(dict(u=lerp(0.02, 0.74, k), r=74, spread=0.075))
            if t >= B(20, 2):
                o.update(lookY=lerp(1, -0.4, k), look=0, mouth='wobble', brows='sad', headRot=0.12 * math.sin((t - c0) * 7))
                o['yaw3'] = math.radians(12) * math.sin((t - c0) * 7)
            if t >= Y['hush'][0]:
                o.update(headRot=0, cheeks=1.7, mouth='puff', look=0, lookY=0, lid=1, eyes='wide', brows='sad', shake=1.2)
                o['yaw3'] = 0
                o['bumps'][-1]['u'] = 0.74 + 0.1 * seg(t, Y['hush'][0] + 0.8, Y['pop6'])
        else:
            st(Y['pop6'])
            o['bumps'].append(dict(u=lerp(0.84, 1, seg(t, Y['pop6'] - 3 * F2, Y['pop6'])), r=74 * (1 - seg(t, Y['pop6'], Y['pop6'] + 0.1)), spread=0.075))
            o.update(mouth='hic', cheeks=0, eyes='closed', earsUp=-0.6, headRot=lerp(-0.85, -0.2, ss(seg(t, Y['pop6'], Y['pop6'] + 0.8))))
            if t < Y['pop6'] + 0.5:
                o['yaw3'] = math.radians(40); o['pitch3'] = math.radians(25); o['earFold'] = 0.7
            if t >= Y['clonk']:
                o.update(eyes='wide', mouth='o', earsUp=1, lookY=-0.8, look=0.6, brows='up', headRot=-0.2)
                k = ss(seg(t, Y['clonk'], Y['clonk'] + 0.1)); o['yaw3'] = math.radians(40) * (1 - k); o['pitch3'] = math.radians(25) * (1 - k); o['earFold'] = 0
            if t >= Y['night']:
                o.update(eyes='normal', mouth='wobble', brows='sad', earsUp=0, look=0, lookY=0, headRot=0)
            L = Y['listen']
            if t >= L[0]:
                o.update(lookY=1, look=-0.3, headRot=0.25, mouth='o'); o['yaw3'] = -math.radians(20)
            if t >= L[1]:
                o.update(lookY=0.8, look=-0.6, headRot=0.15, brows='neutral')
            if t >= L[2]:
                o.update(lookY=0.5, look=-0.8, headRot=0.05, eyes='wide', brows='up')
            if t >= Y['phew']:
                o.update(eyes='happy', mouth='bigsmile', brows='up', flush=0.6, look=0, lookY=0,
                         headRot=0.1 * math.sin((t - Y['phew']) * 14) * (1 - seg(t, Y['phew'], Y['phew'] + 0.6)), earsUp=-0.4)
                o['yaw3'] = -math.radians(20) * (1 - ss(seg(t, Y['phew'], Y['phew'] + 0.15)))
        return finish(o, pops, t)
    # ---- BUTTON: asleep on the pink cloud; one tiny hic pops the sun back up
    o.update(eyes='normal', lid=0.6, mouth='smile', headRot=0.0)
    if t >= Y['moon'][0]:
        o.update(lookY=0.6, look=-0.5, lid=lerp(0.6, 0.3, seg(t, Y['moon'][0], Y['snore'])))
    if t >= Y['snore']:
        o.update(headRot=lerp(0, SLEEP_ROT, ss(seg(t, Y['snore'], Y['snore'] + 0.4))), eyes='closed', mouth='smile')
        o['headDrop'] = 0.03 * ss(seg(t, Y['snore'], Y['snore'] + 0.4))
    if Y['tick'] <= t < Y['eyeOpen']:
        k = ratchet(t, Y['tick'], Y['eyeOpen'] - 0.05, 2); o['bumps'].append(dict(u=lerp(0.7, 0.84, k), r=18)); o['cheeks'] = 0.5 * k
    if t >= Y['eyeOpen']:
        st(Y['eyeOpen'])
        o.update(eyes='wide', lid=1, mouth='o', brows='up', earsUp=0.6, headRot=lerp(-0.15, 0.05, seg(t, Y['eyeOpen'], Y['eyeOpen'] + 0.3)))
        o['headDrop'] = 0
        if t >= Y['sunUp'] + 0.08:
            o.update(look=1, lookY=0.3); o['yaw3'] = math.radians(20)
        if t >= Y['eyeCam']:
            o.update(look=0, lookY=0, eyes='normal', mouth='smile', flush=0.7, earsUp=0)
            o['yaw3'] = math.radians(20) * (1 - ss(seg(t, Y['eyeCam'], Y['eyeCam'] + 0.2)))
            o['bob3'] = 18 * abs(math.sin((t - Y['eyeCam']) * 12)) * (1 - seg(t, Y['eyeCam'], B(26)))
    return finish(o, pops, t)


def finish(o, pops, t):
    k = sum(popK(t, tp) for tp in pops)
    o['neckSquash'] = o.get('neckSquash', 1) * (1 + k)
    if k < 0:
        o['headRot'] = o.get('headRot', 0) + k * 2
    o['popk'] = k
    return o


# ---------------- the neck centreline (port of characters.js neckLine + widthAt) ----------------
S_SHOULDER = (72.0, -262.0)


def neck_line(o, N=90):
    """Returns list of (x, y, depth_m, u, loopflag) in the character's local px frame (y down)."""
    L = o.get('neckLen', 390) * o.get('neckSquash', 1) * o.get('neckLen3', 1)
    lean, bend = o.get('lean', 0.18), o.get('bend', 0.12)
    out = [(S_SHOULDER[0], S_SHOULDER[1], 0.0, 0.0, 0.0)]
    ds = L / N
    x, y = S_SHOULDER
    yb = o.get('ybend3', 0.0)
    for i in range(1, N + 1):
        u = i / N
        a = -math.pi / 2 + lean + bend * math.sin(u * math.pi) + o.get('tipBend', 0) * u * u
        x += math.cos(a) * ds; y += math.sin(a) * ds
        out.append((x, y, yb * u * u, u, 0.0))
    knot = o.get('knot', 0)
    if knot:
        # v6 knot (port of characters.js): the loop leaves the knot point going UP, curls forward over the top, down
        # the front and back in under the knot point. loopArc < 1: his head is travelling round it (the rest of the
        # neck is a straight tail from the loop's leading end). pullUp: his head poking back up through the loop.
        # Depth (m): the strand going in sits behind (+), the strand coming out in front (-), so they cross cleanly.
        R = o.get('knotR', 70) * knot; i0 = round(o.get('knotU', 0.45) * N)
        arc = o.get('loopArc', 1.0)
        M = out[i0]; Lp = 40; Dk = 0.12 * min(1, knot * 3)
        cx = M[0] + R * 1.15
        def at(th):
            return cx - R * math.cos(th) * 1.15, M[1] - R * math.sin(th) * 0.95
        def dep(f):
            return lerp(Dk, -Dk, f) + 0.1 * math.sin(math.pi * f) * min(1, knot * 3)
        loop = []
        for j in range(1, min(round(Lp * arc), Lp - 1) + 1):
            x, y = at(j / Lp * math.pi * 2)
            loop.append((x, y, dep(j / Lp), M[3], j / Lp))
        below = [(p[0], p[1], p[2] + Dk * ss(seg(p[3], M[3] - 0.25, M[3])), p[3], 0.0) for p in out[:i0]]
        if arc < 1:
            th = arc * math.pi * 2; ex, ey = at(th); ed = dep(arc)
            tx, ty = math.sin(th) * 1.15, -math.cos(th) * 0.95; tl = math.hypot(tx, ty) or 1
            tail_len = max(8.0, (1 - arc) * L * (1 - o.get('knotU', 0.45))); n = 14
            tail = [(ex, ey, ed, M[3], 0.99)]
            for j in range(1, n + 1):
                f = j / n
                tail.append((ex + tx / tl * tail_len * f, ey + ty / tl * tail_len * f, ed * (1 - ss(f)), M[3] + (1 - M[3]) * f, 0.0))
            return below + [(M[0], M[1], Dk, M[3], 0.0)] + _swing(loop + tail, M)
        pu = max(0.12, o.get('pullUp', 1.0)); shrink = R * 0.35
        above = [(M[0] + (p[0] - M[0]) * pu, M[1] + (p[1] - M[1]) * pu + shrink * pu, -Dk * (1 - ss(seg(p[3], M[3], M[3] + 0.3))), p[3], 0.0) for p in out[i0:]]
        return below + [(M[0], M[1], Dk, M[3], 0.0)] + _swing(loop, M) + above
    return out


LOOP_SWING = math.radians(55)   # 3D: the loop's plane turns toward the camera, so his head swings out at us, clear of the trunk


def _swing(pts, M):
    c, sn = math.cos(LOOP_SWING), math.sin(LOOP_SWING)
    return [(M[0] + (p[0] - M[0]) * c, p[1], p[2] - (p[0] - M[0]) / 500 * sn, p[3], p[4]) for p in pts]


def width_at(u, o, loop=0.0):
    w = lerp(60, 44, u)
    base = w
    for b in o.get('bumps') or []:
        if b['r'] <= 0:
            continue
        sp = b.get('spread', 0.06)
        if b.get('kind') == 'leaf':      # teardrop: point first (down), long tail above
            d = (u - b['u']) / (0.025 if u < b['u'] else 0.07)
        else:
            d = (u - b['u']) / sp
        add = b['r'] * math.exp(-d * d)
        if u > 0.78:                     # bumps flatten under the chin (never through the head)
            add *= ss(cl((1.0 - u) / 0.22))
        w += add
    if o.get('swell') and o.get('knot'):
        ku = o.get('knotU', 0.45); d = u - (ku - 0.12)
        if u < ku:
            w += o['swell'] * math.exp(-(d * d) / 0.012) * ss(cl((ku - u) / 0.12))
    zig = o.get('zig', 0)
    if zig and 0.08 < u < 0.92:          # 3D: accordion bellows instead of the 2D zigzag
        w *= 1 + 0.35 * zig * math.sin(u * math.pi * 12)
    if loop:
        w *= 0.45
    elif o.get('knot'):                  # the strands that cross at the knot thin down too
        du = abs(u - o.get('knotU', 0.45))
        if du < 0.09:
            w *= lerp(1, 0.45, min(1, o['knot'] * 3) * ss(1 - du / 0.09))
    return w / base
