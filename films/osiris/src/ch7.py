"""Myths in Ink, film 3 (Isis and Osiris): chapter 7 = 'What was left out' (p79-p82). No card; the first shot
starts at TM.ps(79) - 0.25. Every time comes from TM. The film's own voice: no source tag.

Shots
  701 p79  the four insets on the desk again (as at p6, now fully drawn): the camera passes along them and each
           blank is marked, with its teller lettered under it, as named: THE PRIESTS / the death, HERODOTUS / the
           name, PLUTARCH / the 'infamous' tales.
  702 p79  ('And the comic papyrus ...') the papyrus strip: Horus and Set arguing before Ra on the left, ruled dash
           columns on the right, and between them an unpainted stretch marked as the gap: 'the murder'.
  703 p80  the desk: the Loeb volume open, a limestone fragment laid against its right edge, edges touching; the
           camera pushes in on the join ('the outsider's book beside the insiders' walls').
  704 p80  ('The Greek has the murder ...') close on the join: paper on the left (the shut chest, Plutarch's
           picture), limestone on the right (Osiris enthroned as lord of the dead, cut in relief); 'the murder' and
           'the meaning' letter under each half on their words.
  705 p81  Philae at dusk, the temple doors shut; slow pull back over the water; 'Philae' / 'temple of Isis'
           top right on its name.
  706 p81  ('The story lived on in Plutarch's Greek ...') the Loeb volume close; a couch and the chest ink on the
           page on 'banquet' and 'chest'.
  707 p82  THE EMPTY REGISTER close: the blank band, very slow drift ('never a gap in what the Egyptians knew').
  708 p82  ('It was the one moment ...') the two kites over the bier, rising to the band's lower rule.
  709 p82  ('So they left it empty ...') the whole wall; on 'the eye' the blue wedjat inks beneath the band, in the
           lower register. chend.py continues this picture (same wall, same eye, camera from where this ends).

Helpers (prefixed ch7_; chend imports them): ch7_eye(sk, t0, dur), EYE_XY, END_CAM, ch7_join_panel(...)
"""
import numpy as np
from ink2 import W, H, Sketch, at_time, seg, smooth
import myth
from myth import Shot, drift, env
import cards as C
import cards_eg as CE
import sets_eg as SE
import props_eg as PR
import wall as WL
from ch0 import (ch0_wall, ch0_insets, ch0_desk_bg, ch0_page_pics, ch0_overlay, ch0_inset_boxes, _rect,
                 WALL_RECT)

EYE_XY = (1460.0, 835.0)        # the blue wedjat in the lower register, beneath the empty band
EYE_S = 0.8
END_CAM = (1.0, 960.0, 540.0)   # where shot 709 ends (chend starts here)


def ch7_eye(sk, t0=0.0, dur=1.6, layer=20):
    """the Eye of Horus (accent blue) beneath the empty band"""
    return PR.wedjat(sk, EYE_XY[0], EYE_XY[1], s=EYE_S, t0=t0, dur=dur, layer=layer)


def _ragged_v(x, y0, y1, rng, amp=7.0):
    ys = np.linspace(y0, y1, 40)
    xs = x + np.cumsum(rng.normal(0, amp * 0.3, len(ys)))
    xs = x + (xs - x) * 0.5
    return np.stack([np.clip(xs, x - amp * 2, x + amp * 2), ys], 1)


def shots(TM):
    out = []
    labels = [('THE PRIESTS', 'the death'), ('HERODOTUS', 'the name'), ('PLUTARCH', "the 'infamous' tales"),
              ('THE PAPYRUS', 'the murder')]

    # ---------------------------------------------------------------- 701 the insets, the blanks named
    t_comic = TM.w(79, 'And the comic') - 0.25

    def s701(S):
        sk = S.sk
        ch0_desk_bg(sk)
        i0 = len(sk.items)
        boxes = ch0_inset_boxes(y0=300)
        names = [S.t(TM.w(79, 'priests')), S.t(TM.w(79, 'Herodotus')), S.t(TM.w(79, 'Plutarch left')), 999.0]
        an = ch0_insets(sk, t0=0.0, dur=0.4, boxes=boxes, marks_t=[n + 0.3 for n in names],
                        labels=labels, labels_t=[n + 0.1 for n in names])
        # the insets themselves are already known (p6): fully drawn at the cut; marks and labels keep their times
        for k in range(i0, len(sk.items)):
            it = sk.items[k]
            if it[-2] < 0.5:
                sk.items[k] = it[:-2] + (-1.0, 0.0)
        cx = [(b[0] + b[2]) / 2 for b in boxes]
        cy = (boxes[0][1] + boxes[0][3]) / 2 + 90
        keys = [(0.0, (1.0, 960.0, 480.0)), (names[0] - 0.6, (1.0, 960.0, 480.0)), (names[0] + 0.4, (1.55, cx[0] + 40, cy)),
                (names[1] - 0.2, (1.55, cx[0] + 120, cy)), (names[1] + 0.6, (1.55, cx[1], cy)),
                (names[2] - 0.2, (1.55, cx[1] + 80, cy)), (names[2] + 0.6, (1.55, cx[2], cy)),
                (S.dur, (1.6, cx[2] + 40, cy))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.ps(79) - 0.25, s701, name='701 the four insets: the priests / Herodotus / Plutarch, each blank named',
                    seed=701))

    # ---------------------------------------------------------------- 702 the papyrus and its gap
    def s702(S):
        sk = S.sk
        sk.on(0)
        i0 = len(sk.items)
        WL.papyrus_ground(sk, -160, 2900, 200, 880, t0=0.0, dur=0.3, seed=21)
        myth.predrawn(sk, i0)
        sk.on(10)
        base = 760
        ra = WL.eg_figure(380, base, 330, face=1, head='ra', seat='throne', z=0)
        horus = WL.eg_figure(700, base, 360, face=-1, head='falcon', crown='double', pose='argue', z=10)
        setf = WL.eg_figure(1000, base, 360, face=-1, head='set', pose='argue', z=20)
        sk.add(seg((120, base), (1220, base)), w=2.2, dur=0.3)
        WL.paint(sk, [ra, horus, setf], t0=0.0, dur=1.0)
        myth.predrawn(sk, i0)
        sk.on(30)
        WL.text_columns(sk, 2020, 300, 2780, base, 12, 'dash', t0=0.0, dur=0.6, seed=23)
        myth.predrawn(sk, i0)
        gx0, gx1 = 1300, 1940
        t_m = S.t(TM.w(79, 'the murder.'))
        sk.on(40)
        from ch0 import _dashed
        _dashed(sk, (gx0, 300, gx1, base), t_m - 0.2)
        sk.at(t_m)
        C._text(sk, 'the murder', (gx0 + gx1) / 2, 540, size=54, font='serif_i', dur=0.3)
        keys = [(0.0, (1.0, 900.0, 540.0)), (max(1.0, t_m - 1.6), (1.0, 1400.0, 540.0)),
                (S.dur, (1.08, 1620.0, 540.0))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(t_comic, s702, name="702 the papyrus: Horus and Set before Ra, and a blank where the murder would be",
                    seed=702))

    # ---------------------------------------------------------------- 703 the book beside the stone
    def s703(S):
        sk = S.sk
        an = SE.set_desk_eg(sk, 'desk', pre=True)
        p = an['pages'][1]
        r = (p[2] + 6, p[1] - 14, p[2] + 270, p[3] + 10)
        sk.on(20)
        sk.at(0.6)
        sk.wash(_rect(r[0] + 8, r[1] + 10, r[2] + 12, r[3] + 14), (90, 66, 46), a=0.35, dur=0.4)
        i0 = len(sk.items)
        WL.wall_slab(sk, r, t0=0.6, dur=0.8, seed=31, joints=False)
        sk.on(24)
        k1 = WL.kite(r[0] + 130, r[1] + 120, 110, face=-1)
        bd = WL.bier(r[0] + 135, r[1] + 250, 200, face=-1)
        WL.sink(sk, [k1, bd], t0=1.4, dur=1.6)
        t_walls = S.t(TM.w(80, "insiders'"))
        jx, jy = p[2] + 4, (p[1] + p[3]) / 2
        keys = [(0.0, (1.0, 960.0, 560.0)), (t_walls, (1.6, jx, jy)), (S.dur, (1.75, jx, jy))]
        S.cam = lambda u: env(u, keys)
    out.append(Shot(TM.ps(80) - 0.25, s703, name="703 the desk: the Loeb volume and a limestone fragment, edges touching",
                    seed=703))

    # ---------------------------------------------------------------- 704 the two halves, the murder / the meaning
    def s704(S):
        sk = S.sk
        rng = np.random.default_rng(74)
        J = _ragged_v(960, -80, 1160, rng)
        # paper on the left: the shut chest, Plutarch's picture
        sk.on(0)
        sk.wash(_rect(-200, -100, 980, 1180), (244, 236, 216), a=0.5, dur=0.1)
        # limestone on the right: Osiris enthroned, lord of the dead
        sk.on(30)
        right = np.vstack([J, [(2200, 1160), (2200, -80)]])
        sk.occ(right, dur=0.1)
        WL.wall_slab(sk, (950, -80, 2200, 1160), t0=0.0, dur=0.2, seed=41, joints=True)
        sk.on(30)
        sk.occ(np.vstack([_ragged_v(940, -80, 1160, rng), [(-300, 1160), (-300, -80)]]), dur=0.1)
        sk.on(34)
        os_ = WL.mummy(1430, 760, 520, face=-1, seated=True)
        sk.add(seg((1080, 762), (1800, 762)), w=2.0, dur=0.1)
        WL.sink(sk, os_, t0=0.0, dur=0.2)
        sk.on(38)
        sk.add(J, w=2.4, dur=0.1)
        PR.chest(sk, 500, 700, s=1.0, state='closed', t0=0.0, dur=0.1, layer=44)
        sk.on(43)
        sk.add(seg((150, 702), (860, 702)), w=2.0, dur=0.1)
        myth.predrawn(sk, 0)
        sk.on(50)
        sk.at(S.t(TM.w(80, 'the chest;')) + 0.3)
        C._text(sk, 'the banquet', 500, 820, size=56, font='serif_i', dur=0.3)
        sk.at(S.t(TM.w(80, 'the meaning.')) + 0.3)
        C._text(sk, 'the meaning', 1430, 860, size=56, font='serif_i', dur=0.3)
        S.cam = drift(1.06, (960, 560), 1.16, (960, 580), S.dur)
    out.append(Shot(TM.w(80, 'The Greek has') - 0.25, s704,
                    name='704 the join: the shut chest on paper / Osiris enthroned in stone; the banquet, the meaning',
                    seed=704))

    # ---------------------------------------------------------------- 705 Philae
    def s705(S):
        sk = S.sk
        an = SE.set_sais(sk, 'philae_dusk', t0=0.0, dur=2.4)
        S.night = an['night']
        dx, dy = an['doors']
        wat = an['dyn'].get('water') if isinstance(an.get('dyn'), dict) else None
        S.cam = drift(1.45, (dx + 60, dy - 90), 1.0, (960, 540), S.dur)
        if wat:
            S.dyn = lambda u: list(wat(u))
        ck = Sketch(705)
        ck.on(90)
        ck.at(S.t(TM.w(81, 'Philae,')))
        C._text(ck, 'PHILAE', 1560, 130, size=46, dur=0.3, track=6)
        ck.at(S.t(TM.w(81, 'Philae,')) + 0.3)
        C._text(ck, 'the temple of Isis', 1560, 186, size=44, font='serif_i', dur=0.3)
        ch0_overlay(S, ck.items)
    out.append(Shot(TM.ps(81) - 0.25, s705, name='705 Philae at dusk, the temple doors shut', seed=705))

    # ---------------------------------------------------------------- 706 the book remembers a banquet and a chest
    def s706(S):
        sk = S.sk
        an = SE.set_desk_eg(sk, 'book', pre=True)
        page = an['pages'][1]
        ch0_page_pics(sk, page, (S.t(TM.w(81, 'a banquet')) + 0.1, S.t(TM.w(81, 'a chest.')) + 0.1, None),
                      layer=30)
        S.cam = drift(1.0, (960, 560), 1.3, ((page[0] + page[2]) / 2, (page[1] + page[3]) / 2 - 20), S.dur)
    out.append(Shot(TM.w(81, 'The story lived') - 0.25, s706,
                    name="706 the Loeb volume: a couch and the chest ink on the page", seed=706))

    # ---------------------------------------------------------------- 707-709 the wall, the blank, the eye
    def s707(S):
        ch0_wall(S.sk, pre=True)
        S.cam = drift(1.85, (900, 546), 1.75, (1060, 546), S.dur)
    out.append(Shot(TM.ps(82) - 0.25, s707, name='707 THE EMPTY REGISTER close: the blank band', seed=707))

    def s708(S):
        ch0_wall(S.sk, pre=True)
        S.cam = drift(2.0, (965, 850), 1.7, (965, 760), S.dur)
    out.append(Shot(TM.w(82, 'The spells hurry') - 0.25, s708, name='708 the two kites over the bier, up to the band',
                    seed=708))

    def s709(S):
        sk = S.sk
        ch0_wall(sk, pre=True)
        t_eye = S.t(TM.w(82, 'the eye'))
        ch7_eye(sk, t0=t_eye - 0.1, dur=1.6, layer=20)
        S.cam = drift(1.18, (1000, 560), END_CAM[0], END_CAM[1:], S.dur)
    out.append(Shot(TM.w(82, 'And beneath the') - 0.25, s709,
                    name='709 the whole wall: the band left empty; the blue eye inks beneath it', seed=709))
    return out
