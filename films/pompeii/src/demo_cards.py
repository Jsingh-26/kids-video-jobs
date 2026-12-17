"""Contact sheets of the Lost Worlds cards (the LW section of cards.py) -> KIT_OUT_DIR
(default /mnt/project-files/lost-worlds-in-ink/pompeii/kit).

    python3 demo_cards.py          all card sheets (and a copy of the thumbnail as thumb.jpg)
Each tile is one finished 1920x1080 frame at the end of its card's draw (dynamic parts shown at a sample time)."""
import os, sys, shutil, subprocess
from demo_sets import render, sheet, OUT
import cards as K
import sets as S


def _only(fn):
    def b(sk):
        r = fn(sk)
        return r if isinstance(r, dict) else {}
    return b


def _dyn(name, *args):
    return lambda an: an['dyn'][name](*args)


def sheets():
    G = {}

    def opening(sk):
        an = S.set_misenum(sk, 'terrace', pre=True)
        sk.on(80)
        K.opening_title_lw(sk, 0)
        return an

    def ending(sk):
        an = S.set_horizon(sk, 'ships', pre=True)
        K.end_card_lw(sk, 0, 3)
        return an
    G['cards_titles.jpg'] = [
        (_only(lambda sk: K.title_card(sk, 0, 3.6)), None, "title_card(sk, t0, dur)"),
        (_only(lambda sk: K.hour_card(sk, 'II', 0, 3.6)), _dyn('shadow', 4.0), "hour_card(sk, 'II')  + dyn['shadow'](u)"),
        (_only(lambda sk: K.hour_card(sk, 'VII', 0, 3.6)), None, "hour_card(sk, 'VII')"),
        (_only(lambda sk: K.roman_day_card(sk, 0, 4)), _dyn('shadow', 5), "roman_day_card(sk, hour=7)  + dyn['shadow']"),
        (opening, None, "opening_title_lw(sk) over set_misenum('terrace')"),
        (ending, None, "end_card_lw(sk) over set_horizon('ships'): next, the Sea Peoples"),
    ]

    def strip_on_street(sk):
        an = S.set_street(sk, 'wide', pre=True, tod='grey', ash=0.3)
        sk.on(80)
        sk.at(-50)
        an['strip'] = K.clock_strip(sk, 'top', -50, 1, hour=15.5, deposit=0.3)
        return an

    def strip_night(sk):
        an = S.set_misenum_night(sk, 'courtyard', pre=True, tod='night')
        sk.on(80)
        sk.at(-50)
        an['strip'] = K.clock_strip(sk, 'top', -50, 1, hour=26, deposit=0.8, night=True)
        return an

    def seals(sk):
        sk.on(5)
        K.seal(sk, 'seen', 500, 500, t0=0)
        K.seal(sk, 'ground', 960, 500, t0=0.5)
        K.seal(sk, 'later', 1420, 480, t0=1)
        return {}
    G['cards_clock.jpg'] = [
        (_only(lambda sk: K.clock_strip(sk, 'full', 0, 2, hour=24, deposit=0.6)), _dyn('marker', 1, 24),
         "clock_strip(sk, 'full', hour=24, deposit=0.6)"),
        (_only(lambda sk: K.clock_strip(sk, 'full', 0, 2, hour=20, split=1.0)), _dyn('marker', 1, 20),
         "clock_strip('full', split=1.0): the lanes apart"),
        (_only(lambda sk: K.clock_strip(sk, 'full', 0, 2, hour=31, both=True, deposit=1.0)), _dyn('marker', 1, 31),
         "clock_strip('full', both=True): one marker, both lanes"),
        (strip_on_street, lambda an: an['strip']['dyn']['marker'](1, 15.5),
         "clock_strip('top', hour=15.5) over set_street('wide', grey)"),
        (strip_night, lambda an: an['strip']['dyn']['marker'](1, 26), "clock_strip('top', night=True) over S12 night"),
        (seals, None, "seal(sk, 'seen' | 'ground' | 'later', x, y)"),
    ]

    def bay(sk):
        m = K.lw_map(sk, 'bay', 0, 4)
        K.map_wind(sk, m)
        K.map_track(sk, m, ['misenum', (m['pts']['herculaneum'][0] - 80, m['pts']['herculaneum'][1] + 120), 'stabiae'])
        return {'m': m}

    def bay_clocks(sk):
        m = K.lw_map(sk, 'bay', 0, 4)
        K.map_clocks(sk, m)
        K.map_ring(sk, m, 'stabiae')
        return {'m': m}

    def bay_night(sk):
        m = K.lw_map(sk, 'bay', 0, 4, night=True)
        mx, my = m['pts']['misenum']
        K.map_ships(sk, m, [(mx + 60, my + 30), (mx + 130, my + 10)])
        return {'m': m, 'night': 0.6}
    G['cards_maps.jpg'] = [
        (bay, lambda an: K.map_fan(an['m'], 0.9) + K.map_tongue(an['m'], 0.8),
         "lw_map('bay') + map_wind, map_track, map_fan(k), map_tongue(k)"),
        (bay_clocks, None, "lw_map('bay') + map_clocks, map_ring('stabiae')"),
        (bay_night, None, "lw_map('bay', night=True) + map_ships"),
        (_only(lambda sk: K.lw_map(sk, 'campania', 0, 4)), None, "lw_map('campania')"),
        (_only(lambda sk: K.lw_map(sk, 'med', 0, 4, labels=False)), None, "lw_map('med', labels=False)"),
        (_only(lambda sk: K.lw_map(sk, 'bay', 0, 4, labels=False)), None, "lw_map('bay', labels=False): it inks itself"),
    ]
    G['cards_quotes.jpg'] = [
        (_only(lambda sk: K.quote_lw(sk, 'Q1', 0, 4)), None, "quote_lw(sk, 'Q1')"),
        (_only(lambda sk: K.quote_lw(sk, 'Q2', 0, 4, latin='FORTES FORTVNA IVVAT')), None, "quote_lw('Q2', latin=...)"),
        (_only(lambda sk: K.quote_lw(sk, 'Q3', 0, 4)), None, "quote_lw('Q3')"),
        (_only(lambda sk: K.words_card(sk, 0, 4)), None, "words_card(sk)"),
        (_only(lambda sk: K.blank_ring(sk, 960, 480, r=180)), None, "blank_ring(sk, x, y, r, txt='not known')"),
        (_only(lambda sk: K.sundial(sk, 960, 640, r=360, hour=7, labels=True)), None, "sundial(sk, x, y, r, hour, labels)"),
    ]
    G['cards_numbers.jpg'] = [
        (_only(lambda sk: K.count_card(sk, 0, 3, pale=4, dark=6, caption='about 6 in 10 of those found: in the surge layers')),
         None, "count_card(pale=4, dark=6, caption)"),
        (_only(lambda sk: K.count_card(sk, 0, 3, tally=23, caption='about 1,150 found')), None, "count_card(tally=23)"),
        (_only(lambda sk: K.calendar_card(sk, 0, 3, rings=(('AUG', 24, 'dotted'), ('OCT', 17, 'dotted'), ('OCT', 17, 'dotted_prev')),
                                          two_years=True, caption='17 October 79, or 78?')), None,
         "calendar_card(rings, two_years=True)"),
        (_only(lambda sk: K.calendar_card(sk, 0, 3, rings=(('AUG', 24, 'solid'), ('OCT', 17, 'solid')), balance=True,
                                          caption='August, or October?')), None, "calendar_card(two rings, balance=True)"),
        (_only(lambda sk: K.diagram_three(sk, 0, 4)), None, "diagram_three(struck=(0, 1))"),
        (_only(lambda sk: K.speed_bars(sk, 0, 3)), _dyn('bars', 2.0), "speed_bars(sk)  + dyn['bars'](u)"),
    ]
    return G


def main(only=None):
    for name, ents in sheets().items():
        if only and only not in name:
            continue
        ims = [(render(b, extra=ex), lab) for b, ex, lab in ents]
        sheet(ims, name, cols=3)
    if not only or only == 'thumb':
        here = os.path.dirname(os.path.abspath(__file__))
        tmp = '/tmp/lw_thumb.jpg'
        subprocess.run([sys.executable, os.path.join(here, 'thumb.py'), tmp], check=True)
        shutil.copy(tmp, os.path.join(OUT, 'thumb.jpg'))
        print(os.path.join(OUT, 'thumb.jpg'), os.path.getsize(tmp) // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
