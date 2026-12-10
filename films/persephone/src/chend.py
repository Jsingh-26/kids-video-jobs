"""Myths in Ink, film 1 (Persephone and Hades): the end card, after p69 ('... This has been Myths in Ink.').

One shot from TM.pe(69) + 1.0 to the end of the film: the night road at dawn (S5, already drawn), Demeter small at
lower left walking on with a torch in each hand while the dawn lifts behind the hills; on the right the end-card
panel inks in (meander border, 'Myths in Ink' just after the narration's last line, 'the old stories, told whole',
the red rule, 'Sources and line numbers are in the description.'). The lower right stays clear for YouTube's
end-screen video element. No voice, no arrows, no subscribe lettering.
"""
import numpy as np
from ink2 import Sketch, at_time
from myth import Shot, env
import cards
import cast
import sets

CLEAR = (1080, 600, 1840, 1030)       # kept clear for the end-screen element (screen = world: the camera is still)


def chend_set_items():
    sk = Sketch(3)
    an = sets.set_night_road(sk, 'dawn', pre=True, x0=-200, width=2600, layer=0, seed=51)
    return at_time(sk.items, 0.0), an


def end_shot(TM):
    t_start = TM.pe(69) + 1.0

    def draw(S):
        base, an = chend_set_items()
        road = an['ground']
        dawn, sea, wind = an['dyn']['dawn'], an['dyn']['sea'], an['dyn']['wind']
        cards.end_card(S.sk, t0=0.0, dur=2.2, lift=0.75)
        v = 26.0

        def dyn(u):
            k = 0.3 + 0.7 * min(1.0, u / max(1.0, S.dur - 1.0))
            out = list(base) + dawn(k) + sea(u) + wind(u, strength=0.6)
            x = 250 + v * u
            out += cast.dynfig(u, cast.demeter, x, road(x) + 4, 0.72, f=1, pose='torches', walk=1.3, layer=20,
                               light=0.85)
            return out
        S.dyn = dyn
        S.cam = (1.0, 960, 540)
        S.night = lambda u: env(u, [(0.0, 0.72), (S.dur, 0.6)])
    return Shot(t_start, draw, name='151 end card: Myths in Ink', seed=151)


def shots(TM):
    return [end_shot(TM)]
