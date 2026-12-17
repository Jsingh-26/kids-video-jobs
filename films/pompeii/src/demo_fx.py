"""Contact sheets of the effects (fx.py) in motion: each row is a strip of frames at increasing shot time u, so the
motion reads. -> kit/fx_*.jpg      python3 demo_fx.py"""
import sys
import numpy as np
from demo_sets import render, sheet
import sets as S
import fx
import cards as K


def frames(build, extra_u, us, label, night=None, cam=(1.0, 960, 540)):
    out = []
    for u in us:
        out.append((render(build, extra=lambda an, u=u: extra_u(an, u), night=night, cam=cam), '%s  u=%.1f' % (label, u)))
    return out


def col_build(sk, tod='noon'):
    return S.set_mountain(sk, 'long', pre=True, tod=tod)


def main():
    # 1. the column grows (trunk, then the pine), drifts, then sags and collapses at night
    ents = frames(col_build, lambda an, u: fx.column_items(u, an['summit'], h=600, k=fx.column_grow(u, 0, 8), glow=0.8),
                  (1.5, 3.0, 5.0, 6.5, 8.0, 10.0), 'column_items(k=column_grow(u, 0, 8))')
    ents += frames(lambda sk: col_build(sk, 'night'),
                   lambda an, u: fx.column_items(u, an['summit'], h=600, k=1.0, night=0.66, lightning=1.0, sag=min(1, u / 3),
                                                 collapse=max(0.0, (u - 2) / 3), seed=3), (0.5, 2.0, 3.5, 5.0, 6.5, 8.0),
                   'night: sag, collapse, lightning')
    sheet(ents, 'fx_column.jpg', cols=3)
    # 2. pumice and ash on the street; the stone curtain; the darkness
    st = lambda sk: S.set_street(sk, 'bar', pre=True, tod='grey', ash=0.35)
    ents = frames(st, lambda an, u: fx.pumice_items(u, (0, 0, 1920, 1080), rate=1.3, weight='white', ground=an['ground']),
                  (0.4, 0.8, 1.2), "pumice_items(weight='white', ground=...)")
    ents += frames(st, lambda an, u: fx.pumice_items(u, (0, 0, 1920, 1080), rate=1.6, weight='mixed', ground=an['ground']) +
                   fx.ash_items(u, (0, 0, 1920, 1080), dens=2.0), (0.4, 0.8, 1.2), "weight='mixed' + ash_items")
    ents += frames(lambda sk: col_build(sk, 'night'), lambda an, u: fx.column_items(u, an['summit'], h=760, night=0.66) +
                   fx.stone_curtain(u, (0, 0, 1920, 1080)), (0.5, 1.0), 'stone_curtain over the column (163)')
    ents += frames(lambda sk: S.set_darkness(sk, 'black', pre=True, room_=True), lambda an, u: an['dyn']['ash'](u),
                   (1.0,), 'darkness_items (pale ash in the dark)')
    sheet(ents, 'fx_falling.jpg', cols=3)
    # 3. the surge: down the slope, into a house, across the plan, closing the boat-shed arches
    sl = lambda sk: S.set_mountain(sk, 'slope', pre=True, tod='night')
    ents = frames(sl, lambda an, u: fx.surge_items(u, an['gully'], min(1.0, u / 4), h=180, persp=0.9, spread=0.6), (1.0, 2.0, 3.0, 4.0),
                  'surge_items(gully, k, persp=0.9, spread=0.6)')
    pl = lambda sk: S.set_plan(sk, 'town', pre=True)
    ents += frames(pl, lambda an, u: an['dyn']['dots'](0, 'solid', 1.0, 300) + an['dyn']['surge'](u, min(1, u / 3), heavy=True),
                   (1.0, 2.0, 3.0), 'plan dyn surge(heavy=True): dots to outlines')
    sh = lambda sk: S.set_herculaneum(sk, 'sheds', pre=True, tod='night')
    ents += frames(sh, lambda an, u: sum([fx.surge_blind(u, b, min(1, u / 2)) for b in an['arches']], []), (0.6, 1.2, 2.0),
                   'surge_blind on each arch (178)')
    tw = lambda sk: S.set_gate(sk, 'tombs', pre=True, tod='dawn', ash=1.5)
    ents += frames(tw, lambda an, u: fx.surge_items(u, [(2000, an['road_y'] - 30), (-100, an['road_y'] - 30)], min(1, u / 3), h=420),
                   (1.5, 3.0), 'surge_items along the road of tombs')
    sheet(ents, 'fx_surge.jpg', cols=3)
    # 4. fire and light: slope fire, cracks in the black bank, beach fire, lamps, torches, swing, rings
    win = lambda sk: S.set_stabiae(sk, 'window', pre=True, tod='night')
    ents = frames(win, lambda an, u: fx.slope_fire_items(u, an['slope'], k=min(1, u / 2)), (0.5, 1.5, 3.0), 'slope_fire_items (130)')
    rd = lambda sk: S.set_misenum_night(sk, 'road', pre=True, tod='dawn')
    ents += frames(rd, lambda an, u: [('w', S.rect(0, 120, 1920, 640), (82, 66, 56), 0.85, 30)] + fx.cracks_items(u, (200, 220, 1700, 560)),
                   (0.6, 1.4), 'a black bank with cracks_items (228)')
    shr = lambda sk: S.set_stabiae(sk, 'shore', pre=True, tod='dawn', ash=0.4)
    ents += frames(shr, lambda an, u: fx.beach_fire_items(u, 700, 1920, 900, k=min(1, u)), (1.0,), 'beach_fire_items (209)')
    at = lambda sk: S.set_house(sk, 'atrium', pre=True, tod='lamp')
    ents += frames(at, lambda an, u: fx.lamp_items(u, 700, 500, r=200) + fx.torch_items(u, 1300, 520), (0.2, 0.5), 'lamp_items, torch_items')
    cp = lambda sk: S.set_street(sk, 'cup', pre=True, tod='lamp')
    ents += frames(cp, lambda an, u: fx.rings_items(u, an['cup'], 80, 16) + fx.swing_items(u, an['lamp_hang'], 360, s=2.0),
                   (0.4, 1.0), 'rings_items + swing_items (050)')
    sheet(ents, 'fx_fire_light.jpg', cols=3)
    # 5. sea and ships, carts, section jet, shake
    sd = lambda sk: S.set_sea(sk, 'side', pre=True, tod='dusk')
    ents = frames(sd, lambda an, u: fx.oars_items(u, an['ship']), (0.0, 0.4, 0.8), 'warship + oars_items (107)')
    so = lambda sk: S.set_misenum_night(sk, 'shore', pre=True, tod='dawn')
    ents += frames(so, lambda an, u: an['dyn']['sea'](u, min(1, u / 3)), (0.5, 1.5, 3.0), 'sea_back_items: the sea drawn back (226)')
    ents += frames(rd, lambda an, u: fx.carts_items(u, 960, 900, s=1.2), (0.3, 1.2), 'carts_items (225)')
    se = lambda sk: S.set_section(sk, 'chamber', pre=True)
    ents += frames(se, lambda an, u: fx.section_jet(u, an['jet'], k=1.0), (0.5,), 'section_jet (068)')
    ents += frames(se, lambda an, u: fx.section_jet(u, an['jet'], k=1.0, thin=0.8, dark=1.0), (0.5,), 'section_jet thin=0.8 (165)')
    ents += [(render(lambda sk: S.set_misenum(sk, 'colonnade', pre=True), cam=fx.shake((1.0, 960, 540), 0.5, 0, 1, amp=18)),
              'shake(cam, u, t0, dur, amp=18): one frame of the shake')]
    sheet(ents, 'fx_sea_motion.jpg', cols=3)


if __name__ == '__main__':
    main()
