"""Myths in Ink, film 3 (Isis and Osiris): the end card, after p82 ('... they carved the eye that came back.').

One shot from TM.pe(82) + 1.0 to the end of the film (myth.END_CARD seconds plus the 1 s tail). It continues shot
709's last picture without a visible change: the same wall (ch0.ch0_wall), the middle register empty, the small
blue wedjat beneath it (ch7.ch7_eye, already drawn); the camera starts exactly where 709 ended (ch7.END_CAM) and
draws back and aside over the first 2.6 s so the wall sits on the left as a plate on the paper. On the right the end
card inks in (design 6): the lotus-bud border, 'Myths in Ink', the one blue rule, 'Subscribe for more'. The card
never touches the wall, so the empty band stays empty. The lower right below the panel stays clear for YouTube's
end-screen element (one suggested video). No voice.
"""
import myth
from myth import Shot, env
from ink2 import Sketch
import cards as C
import cards_eg as CE
from ch0 import ch0_wall, ch0_overlay
import ch7

PANEL = (1236, 214, 1856, 590)          # screen px: right of the wall, above YouTube's element
CLEAR = (1090, 620, 1840, 1030)         # left clear (lower right)
FINAL_CAM = (0.62, 1524.0, 560.0)       # the wall (x 40..1880) lands at screen x 40..1180


def end_shot(TM):
    t_start = TM.pe(82) + 1.0

    def draw(S):
        sk = S.sk
        ch0_wall(sk, pre=True)
        ch7.ch7_eye(sk, t0=0.0, dur=0.1, layer=20)
        myth.predrawn(sk, 0)
        keys = [(0.0, ch7.END_CAM), (2.6, FINAL_CAM), (S.dur, (0.615, 1528.0, 560.0))]
        S.cam = lambda u: env(u, keys)
        ck = Sketch(800)
        ck.on(90)
        x0, y0, x1, y1 = PANEL
        CE.lotus_border(ck, rect=PANEL, t0=1.6, dur=1.2, inset=0, gap=10)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ck.at(2.4)
        C._text(ck, 'Myths in Ink', cx, cy - 50, size=84, font='serif', dur=0.6)
        CE.blue_rule(ck, cx, cy + 16, w=110, t0=2.9, dur=0.4)
        ck.at(3.2)
        C._text(ck, 'Subscribe for more', cx, cy + 78, size=44, font='serif', dur=0.5)
        ch0_overlay(S, ck.items)
    return Shot(t_start, draw, name='800 end card: the wall, the empty band, the blue eye; Myths in Ink / Subscribe',
                seed=800)


def shots(TM):
    return [end_shot(TM)]
