"""Contact sheets of the Bronze Age figures (cast_ba.py) -> films/bronze/kit/cast_*.jpg

    python3 demo_cast_ba.py
Tiles are 1920x1080 frames shrunk to a third, each labelled with the call that makes it."""
import numpy as np
from demo_props_ba import render, dyn, sheet
import cast_ba as CB
import props_ba as P


def lineup(specs, s=1.4, y=900, x0=260, gap=None, label=True, wall=False):
    n = len(specs)
    gap = gap or (1400 / max(1, n - 1) if n > 1 else 0)

    def b(sk):
        sk.at(-900)
        if wall:
            sk.on(1)
            sk.wash(np.array([(40, 150), (1880, 150), (1880, 1000), (40, 1000)]), (204, 188, 160), 0.55)
            for yy in (180, 960):
                sk.add(np.array([(60, yy), (1860, yy)], float), w=2.4, a=0.8)
        sk.on(2)
        sk.add(np.array([(80, y + 4), (1840, y + 4)], float), w=2.0, a=0.5)
        for i, (kind, pose, kw) in enumerate(specs):
            x = x0 + i * gap
            mode = kw.pop('mode', None)
            F = CB.fig(kind, pose, **kw)
            CB.put(sk, F, x, y, s, 1, mode, layer=10 + i, pre=True)
            if label:
                sk.on(90)
                sk.text('%s %s' % (kind.replace('_', ' '), pose), x, y + 50, size=32, a=0.8)
                sk.items[-1] = sk.items[-1][:-2] + (-900, 0.0)
        return {}
    return render(b)


def main():
    ents = [
        (lineup([('eg_soldier', 'stand', {}), ('eg_soldier', 'spear', {}), ('eg_soldier', 'charge', {}),
                 ('eg_archer', 'draw_bow', {}), ('eg_archer', 'aim', {}), ('pharaoh', 'draw_bow', {})]),
         "fig('eg_soldier'|'eg_archer'|'pharaoh', pose)  mode='wash'"),
        (lineup([('eg_soldier', 'stand', dict(mode='relief')), ('eg_soldier', 'charge', dict(mode='relief')),
                 ('eg_archer', 'draw_bow', dict(mode='relief')), ('eg_archer', 'aim', dict(mode='relief')),
                 ('pharaoh', 'draw_bow', dict(mode='relief'))], wall=True), "mode='relief' (carved on the wall)"),
        (lineup([('sea_warrior', 'stand', {}), ('sea_warrior', 'shield_up', {}), ('sea_warrior', 'sword_up', {}),
                 ('sea_horned', 'stand', {}), ('sea_horned', 'charge', {}), ('sea_sailor', 'point', {})]),
         "Sea Peoples: 'sea_warrior', 'sea_horned', 'sea_sailor' (silhouettes)"),
        (lineup([('sea_woman', 'walk', dict(phase=0.2)), ('sea_child', 'walk', dict(phase=0.5)), ('sea_old', 'staff', {}),
                 ('refugee_man', 'walk', dict(phase=0.7)), ('refugee_woman', 'walk', dict(phase=0.1)),
                 ('refugee_child', 'walk', dict(phase=0.6))]), "families and refugees ('sil')"),
        (lineup([('scribe', 'press', {}), ('scribe', 'write', {}), ('hittite', 'stand', {}), ('hittite', 'walk', dict(phase=0.3)),
                 ('hittite', 'point', {})]), "'scribe' press/write; 'hittite' (tall cap, upturned shoes)"),
        (lineup([('porter', 'shoulder_jar', {}), ('porter', 'shoulder', {}), ('porter', 'shoulder', dict(held='sack')),
                 ('porter', 'carry', {}), ('sea_warrior', 'fall', {}), ('rower', 'row', dict(phase=0.3))]),
         "porters (jar, ingot, sack, basket); 'fall' (sil, small/wide only); rower"),
    ]
    sheet(ents, 'cast_figures.jpg', cols=2)
    # walk cycle strip
    ents = []
    for i in range(6):
        ph = i / 6
        ents.append((dyn(lambda ph=ph: CB.fig_items(CB.fig('sea_warrior', 'walk', ph), 700, 900, 2.0) +
                         CB.fig_items(CB.fig('eg_soldier', 'walk', ph), 1250, 900, 2.0)), 'walk phase %.2f' % ph))
    sheet(ents, 'cast_walk.jpg')
    ents = [
        (dyn(lambda: CB.chariot_items(0.3, 900, 900, 1.6)), 'chariot_items(u): pharaoh drawing a bow'),
        (dyn(lambda: CB.chariot_items(0.6, 900, 900, 1.6, mode='relief')), "chariot_items(mode='relief')"),
        (dyn(lambda: CB.family_cart_items(0.5, 1000, 860, 1.5)), 'family_cart_items(u): Sea Peoples families'),
        (dyn(lambda: CB.rowers_items(0.4, 960, 640, 1.6, n=8)), 'rowers_items(u, n=8)'),
        (dyn(lambda: CB.rowers_items(0.9, 960, 640, 1.6, n=8)), 'rowers_items: the other end of the stroke'),
        (dyn(lambda: CB.warriors_items(0, 960, 900, 1.2, n=6)), 'warriors_items(n=6)'),
        (render(lambda sk: CB.gate(sk, 500, 900, 1.2), extra=lambda an: CB.refugees_items(24.0, 500, 905, 1.2, n=10)),
         'gate() + refugees_items(u): the column leaving'),
        (dyn(lambda: CB.porters_items(1.0, 200, 1700, 900, 1.1)), 'porters_items(u)'),
        (dyn(lambda: P.ship_items('sea', 960, 760, 1.4, 1, 0.5)[0] + CB.fig_items(CB.fig('sea_warrior', 'stand'), 1500, 980, 0.6)
             + CB.fig_items(CB.fig('porter', 'shoulder'), 300, 980, 0.6)), 'scale: figures at s=0.6 beside a ship at s=1.4'),
    ]
    sheet(ents, 'cast_groups.jpg')


if __name__ == '__main__':
    main()
