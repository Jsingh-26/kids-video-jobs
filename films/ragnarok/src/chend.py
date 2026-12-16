"""Myths in Ink, film 2 (Ragnarok): the end card, after p79 ('... before any of it has begun.').

One shot from TM.pe(79) + 1.0 to the end of the film (myth.END_CARD seconds plus the 1 s tail). It continues shot
708's last picture without a visible change: the Hel-road (ch7.ch7_helroad, already drawn) under the same still
camera (ch7.HELROAD_CAM), the rider small at lower left still climbing at the same pace toward the thin grey light at
the top right, the hound sitting by the road. On the right the end card inks in: the runestone band, 'Myths in Ink',
one green rule, 'Subscribe for more' (cards.end_card, plan section 6). The lower right below the panel stays clear
for YouTube's end-screen element (one suggested video). No voice, no arrows.
"""
import myth
from myth import Shot, env
from ink2 import Sketch, at_time
import cards
import ch7
from ch0 import ch0_Rider, ch0_scr


def end_shot(TM):
    t_start = TM.pe(79) + 1.0

    def draw(S):
        base, an = ch7.ch7_helroad()
        rider = ch0_Rider(s=0.36, f=1, layer=40, pose='ride', nph=12)
        t_ride = TM.w(79, 'she goes back') - 0.25          # when the rider set out (shot 708's start)
        # the card is laid out in screen coordinates (right side, cards.END_RECT), carried into the world for the
        # still, zoomed-out camera so it lands exactly where the plan puts it
        ck = Sketch(164)
        cards.end_card(ck, t0=0.4, dur=2.6, lift=0.8)
        card = myth.soften_fades(ck.items)

        def dyn(u):
            return (list(base) + ch7.ch7_rider_items(rider, an, t_start + u, t_ride)
                    + ch0_scr(at_time(card, u), ch7.HELROAD_CAM))
        S.dyn = dyn
        S.cam = ch7.HELROAD_CAM
        S.night = an['night']
    return Shot(t_start, draw, name='164 end card: Myths in Ink / Subscribe for more', seed=164)


def shots(TM):
    return [end_shot(TM)]
