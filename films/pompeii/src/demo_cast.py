"""Contact sheets of the Pompeii cast (cast.py) -> KIT_OUT_DIR (default /mnt/project-files/lost-worlds-in-ink/pompeii/kit).

    python3 demo_cast.py          all cast sheets
Tiles are 1920x1080 frames shrunk to a third; each is labelled with the calls that make it.
Rules held to: no faces for the named people (Pliny the Younger, his mother, Pliny the Elder are seen from behind or
small), no drawn bodies, plaster casts only as empty outlines (sets.lying_outline / set_after), elbows always bent."""
import sys
import numpy as np
from ink2 import Sketch
from demo_sets import render, sheet
import cast as C
import sets as S


def lineup(specs, s=1.25, y=900, x0=200, gap=None, paper=True, night=0.0, labels=True):
    """specs: [(who, pose, view, mode, kw)] -> a builder drawing them in a row on plain paper"""
    n = len(specs)
    gap = gap or (1520 / max(1, n - 1) if n > 1 else 0)

    def build(sk):
        sk.at(-10)
        sk.on(2)
        sk.add(np.array([(80, y + 6), (1840, y + 6)], float), w=2.0, a=0.5)
        for i, (who, pose, view, mode, kw) in enumerate(specs):
            x = x0 + i * gap
            F = C.figure(who, pose, view=view, **kw)
            C.put(sk, F, x, y, s=s, mode=mode, layer=10 + i)
            if labels:
                sk.on(90)
                sk.text('%s %s' % (who, pose), x, y + 60, size=34, a=0.8)
        return dict(night=night)
    return build


def _extra(an):
    import fx
    out = []
    for i, (x, y) in enumerate(an.get('torches', [])):
        out += fx.torch_items(3.0, x, y, s=1.0, seed=i)
    return out


def build_sheets(only=None):
    sheets = {}
    # 1. the named people, from behind (back view, wash)
    sheets['cast_named.jpg'] = [
        (lineup([('boy', 'stand', 'back', 'wash', dict(held='scroll')), ('boy', 'walk', 'back', 'wash', dict(phase=0.3)),
                 ('boy', 'seated_write', 'back', 'wash', {}), ('boy', 'rail', 'back', 'wash', {}),
                 ('boy', 'raise_hands', 'back', 'wash', {})]),
         "figure('boy', pose, view='back')  stand+scroll, walk, seated_write, rail, raise_hands"),
        (lineup([('mother', 'stand', 'back', 'wash', {}), ('mother', 'point', 'back', 'wash', {}),
                 ('mother', 'hand_out', 'back', 'wash', {}), ('mother', 'walk', 'back', 'wash', dict(phase=0.6)),
                 ('mother', 'seated', 'back', 'wash', {})]),
         "figure('mother', pose, view='back')  stand, point, hand_out, walk, seated"),
        (lineup([('admiral', 'stand', 'back', 'wash', {}), ('admiral', 'turn', 'back', 'wash', {}),
                 ('admiral', 'gesture', 'back', 'wash', {}), ('admiral', 'climb', 'back', 'wash', dict(pillow=True)),
                 ('admiral', 'stand', 'side', 'sil', dict(pillow=True))]),
         "figure('admiral', ...)  heavy cloak; back views; pillow=True; side only as small silhouette"),
        (lineup([('admiral', 'recline', 'side', 'wash', dict(held='cup')), ('pomponianus', 'gesture', 'side', 'sil', {}),
                 ('friend', 'arms_spread', 'side', 'sil', {}), ('titus', 'stand', 'side', 'sil', {}),
                 ('admiral', 'lie', 'side', 'pale', {})], gap=360, x0=230),
         "recline + cup (wash), pomponianus, friend, titus (sil); lie (alive, on the sailcloth) only in mode='pale'"),
    ]
    # 2. townspeople, side silhouettes
    sheets['cast_people.jpg'] = [
        (lineup([('townsman', 'walk', 'side', 'sil', dict(phase=0.1, held='bundle')),
                 ('townswoman', 'walk', 'side', 'sil', dict(phase=0.6, held='lamp')),
                 ('child', 'walk', 'side', 'sil', dict(phase=0.3)), ('old', 'walk', 'side', 'sil', dict(phase=0.8)),
                 ('townsman', 'run', 'side', 'sil', dict(phase=0.3)), ('runner', 'run', 'side', 'sil', dict(phase=0.7))]),
         "walk / run with phase; held='bundle'|'lamp'"),
        (lineup([('baker', 'peel', 'side', 'sil', dict(held='peel')), ('porter', 'shoulder_jar', 'side', 'sil', dict(held='jar')),
                 ('fuller', 'tread', 'side', 'sil', {}), ('worker', 'push', 'side', 'sil', {}),
                 ('servant', 'kneel', 'side', 'sil', {}), ('sailor', 'steer', 'side', 'sil', {})]),
         "trades: peel, shoulder_jar, tread, push, kneel, steer"),
        (lineup([('townsman', 'hold_overhead', 'side', 'sil', dict(held='cushion')),
                 ('townswoman', 'shield_head', 'side', 'sil', {}), ('townsman', 'look_up', 'side', 'sil', {}),
                 ('townsman', 'knock', 'side', 'sil', {}), ('servant', 'ladle', 'side', 'sil', dict(held='pan')),
                 ('townsman', 'carry', 'side', 'sil', dict(held='basket'))]),
         "the ash fall: hold_overhead + cushion, shield_head, look_up; knock, ladle, carry"),
        (lineup([('toga', 'stand', 'side', 'wash', {}), ('townswoman', 'seated_read', 'side', 'wash', dict(held='scroll')),
                 ('townsman', 'sit_ground', 'side', 'wash', {}), ('visitor', 'lean', 'side', 'wash', {}),
                 ('townsman', 'raise_cup', 'side', 'wash', dict(held='cup')), ('sailor', 'pass_up', 'side', 'wash', {})]),
         "mode='wash' side figures: stand, seated_read, sit_ground, lean, raise_cup, pass_up"),
    ]
    # 3. modes
    modes = ('wash', 'sil', 'line', 'dotted', 'grey', 'pale')
    sheets['cast_modes.jpg'] = [
        (lineup([('townswoman', 'walk', 'side', m, dict(phase=0.4, held='lamp')) for m in modes]),
         "put(..., mode=) wash | sil | line | dotted | grey | pale"),
        (lineup([('boy', 'stand', 'back', m, {}) for m in modes]), "back view in each mode"),
        (lineup([('townsman', 'walk', 'side', 'sil', dict(phase=0.2, held='lamp')),
                 ('townswoman', 'walk', 'side', 'sil', dict(phase=0.7, held='bundle')),
                 ('child', 'walk', 'side', 'sil', dict(phase=0.5))], night=0.75, labels=False),
         "night=0.75: silhouettes still read; lamp held"),
        (lineup([('old', 'lie', 'side', 'dotted', {}), ('townsman', 'lie', 'side', 'pale', {})], gap=700, x0=560),
         "where the people were: dotted / pale only (casts: sets.lying_outline)"),
    ]

    # 4. groups, animals, hands
    def groups(sk):
        sk.at(-10)
        sk.on(2)
        sk.add(np.array([(80, 906), (1840, 906)], float), w=2.0, a=0.5)
        C.child_on_shoulders(sk, 260, 900, s=1.1, mode='sil', layer=10)
        C.hand_in_hand(sk, 620, 900, s=1.1, mode='wash', layer=12)
        C.family(sk, 1050, 900, s=1.0, mode='sil', layer=14)
        C.crowd(sk, 1350, 1840, 900, n=8, s=0.7, mode='sil', lamps=2, layer=20)
        return {}

    def animals(sk):
        sk.at(-10)
        sk.on(2)
        sk.add(np.array([(80, 806), (1840, 806)], float), w=2.0, a=0.5)
        for i, (F, md) in enumerate([(C.mule(0.2), 'sil'), (C.mule(0.0, kind='donkey'), 'wash'), (C.mule(0.0, pose='lie'), 'pale'),
                                      (C.sheep(0), 'wash'), (C.sheep(1), 'sil')]):
            C.put(sk, F, 230 + i * 360, 800, s=1.2, mode=md, layer=10 + i)
        for i in range(3):
            C.put(sk, C.fish(i), 600 + i * 300, 980, s=1.2, mode='wash', layer=30 + i)
        return {}

    def hands(sk):
        sk.at(-10)
        out = []
        for i, (pose, dr, tool) in enumerate([('write', 'young', 'stylus'), ('write', 'old', 'pen'), ('open', 'plain', 'pumice'),
                                              ('write', 'cuff19', 'pen'), ('pour', 'young', 'jug'), ('point', 'modern', None)]):
            x, y = 170 + (i % 3) * 600, 300 + (i // 3) * 460
            C.big_hand(sk, x, y, s=1.05, pose=pose, dressing=dr, tool=tool, layer=10 + i)
            sk.on(90)
            sk.text('%s / %s / %s' % (pose, dr, tool), x + 160, y + 190, size=30, a=0.8)
        return {}

    def mill(u):
        def b(sk):
            an = S.set_street(sk, 'bakery', pre=True, tod='noon')
            return an
        return b
    sheets['cast_groups.jpg'] = [
        (groups, "child_on_shoulders, hand_in_hand (back, wash), family, crowd(lamps=2)"),
        (animals, "mule(phase), mule(kind='donkey'), mule(pose='lie') pale, sheep(0/1), fish(0..2)"),
        (hands, "big_hand(pose, dressing, tool)"),
    ]

    # 5. figures placed in sets
    def in_set(setfn, variant, kw, figs, night=None):
        def b(sk):
            an = setfn(sk, variant, pre=True, **kw)
            sk.at(-10)
            for (who, pose, view, mode, fk, x, y, s, L) in figs:
                C.put(sk, C.figure(who, pose, view=view, **fk), x, y, s=s, mode=mode, layer=L)
            if night is not None:
                an['night'] = night
            return an
        return b
    def torch_shore(sk):
        an = S.set_stabiae(sk, 'shore', pre=True, tod='black')
        sk.at(-10)
        S.sailcloth(sk, 880, 950)
        an['torches'] = []
        for i, (who, x, ph) in enumerate((('sailor', 1250, 0.3), ('servant', 1420, 0.75))):
            F = C.figure(who, 'walk', view='side', phase=ph, held='torch')
            C.put(sk, F, x, 930, s=0.9, mode='sil', layer=61 + i)
            an['torches'].append(C.anchor(F, 'flame', x, 930, s=0.9))
        return an

    sheets['cast_in_sets.jpg'] = [
        (in_set(S.set_misenum, 'terrace', dict(tod='noon'),
                [('boy', 'seated_write', 'back', 'wash', {}, 760, 930, 1.1, 40), ('mother', 'point', 'back', 'wash', {}, 1100, 960, 1.15, 41)]),
         "S1 terrace: boy writing, mother pointing (back views)"),
        (in_set(S.set_street, 'wide', dict(tod='grey', ash=0.3),
                [('townsman', 'hold_overhead', 'side', 'sil', dict(held='cushion'), 700, 930, 0.9, 60),
                 ('townswoman', 'walk', 'side', 'sil', dict(phase=0.5, held='bundle'), 1000, 935, 0.85, 60),
                 ('child', 'walk', 'side', 'sil', dict(phase=0.2), 1120, 935, 0.85, 60)]),
         "S3 street, grey, ash 0.3 m: walkers with cushion and bundle"),
        (in_set(S.set_sea, 'deck', dict(tod='grey'),
                [('admiral', 'gesture', 'back', 'wash', {}, 980, 900, 1.1, 60), ('sailor', 'steer', 'side', 'sil', {}, 1500, 880, 1.0, 60)]),
         "S8 deck: the admiral from behind, steersman"),
        (torch_shore, "S10 shore, black: torch carriers (fx.torch_items at anchor 'flame'); the sailcloth he lay on, empty"),
        (in_set(S.set_misenum_night, 'road', dict(tod='night'),
                [('mother', 'walk', 'back', 'wash', dict(phase=0.6), 860, 930, 1.0, 60),
                 ('boy', 'walk', 'back', 'wash', dict(phase=0.1), 1000, 935, 0.95, 61)]),
         "S12 road at night: mother and son walking away"),
        (in_set(S.set_after, 'case', dict(tod='modern'),
                [('visitor', 'lean', 'side', 'sil', {}, 1500, 960, 1.0, 60)]),
         "S14 case: a modern visitor at the glass; cast as outline only"),
    ]
    for name, ents in sheets.items():
        if only and only not in name:
            continue
        ims = [(render(b, extra=_extra), lab) for b, lab in ents]
        sheet(ims, name, cols=2 if len(ims) <= 4 else 3)


if __name__ == '__main__':
    build_sheets(sys.argv[1] if len(sys.argv) > 1 else None)
