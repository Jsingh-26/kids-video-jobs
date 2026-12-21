"""Myths in Ink, film 2 (Ragnarok): the end card, after p79 ('... before any of it has begun.').

One shot from TM.pe(79) + 1.0 to the end of the film (myth.END_CARD seconds plus the 1 s tail). It continues shot
708's last picture without a visible change: the Hel-road (ch7.ch7_helroad, already drawn); the camera starts
exactly where shot 708 ended (close behind the rider) and draws back over the first seconds to the whole road
(ch7.HELROAD_CAM, fix round 1), the rider small at lower left still climbing at the same pace toward the thin grey light at
the top right, the hound sitting by the road. On the right the end card inks in: the runestone band, 'Myths in Ink',
one green rule, 'Subscribe for more' (cards.end_card, plan section 6). The lower right below the panel stays clear
for YouTube's end-screen element (one suggested video). No voice, no arrows.
"""
import myth
from myth import Shot, env, ss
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
        cards.end_card(ck, t0=1.0, dur=2.4, lift=0.8)
        card = myth.soften_fades(ck.items)

        z0 = ch7.ch7_ride_zoom(t_start, t_ride, t_start)
        c1 = ch7.HELROAD_CAM
        world = ch7.ch7_Culled(base)

        def cam(u):
            # fix round 2: the camera keeps following the rider as it draws back (it used to start from a camera
            # parked at the cut, so the road stopped scrolling there and the picture all but held still)
            c0 = ch7.ch7_follow_cam(an, t_start + u, t_ride, z0)
            k = ss(u / 2.8)
            return tuple(a + (b - a) * k for a, b in zip(c0, c1))

        def dyn(u):
            return (world.visible(cam(u)) + ch7.ch7_rider_items(rider, an, t_start + u, t_ride)
                    + ch0_scr(at_time(card, u), cam(u)))
        S.dyn = dyn
        S.cam = cam
        S.night = an['night']
    return Shot(t_start, draw, name='164 end card: Myths in Ink / Subscribe for more', seed=164)


def shots(TM):
    return [end_shot(TM)]
