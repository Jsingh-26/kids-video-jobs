"""Contact sheets of the case board and the cards (board.py) -> films/bronze/kit/board_*.jpg (KIT_OUT_DIR overrides).

    python3 demo_board.py            all sheets
    python3 demo_board.py states     one sheet: states | cards | strips | overlays | closeups
Each tile is one 1920x1080 frame (board.frame), shrunk and labelled with what it shows. The accent ink (ink2.RED) is
set to this film's verdigris here, as the film must."""
import os, sys, io, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import Sketch, to_image
import board as B

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('KIT_OUT_DIR', os.path.join(HERE, '..', 'kit'))
ink2.RED = np.array(B.VERDIGRIS, np.float32)
TW, TH = 636, 358


def render(build, u=1e6, cam=None, big=False):
    sk = Sketch(7)
    an = build(sk) or {}
    c = cam(an) if callable(cam) else (cam or (1.0, 960, 540))
    t = time.time()
    im = to_image(B.frame(sk, u, c))
    dt = time.time() - t
    if big:
        print('  frame %.2fs' % dt)
    return im


def sheet(ents, name, cols=3, tw_=TW, th_=TH):
    rows = (len(ents) + cols - 1) // cols
    pad, lab = 6, 28
    out = Image.new('RGB', (cols * (tw_ + pad) + pad, rows * (th_ + lab + pad) + pad), (250, 246, 238))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(os.path.join(HERE, '..', 'fonts', 'EBGaramond[wght].ttf'), 19)
    for i, (im, text) in enumerate(ents):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw_ + pad), pad + r * (th_ + lab + pad)
        out.paste(im.resize((tw_, th_), Image.LANCZOS), (x, y + lab))
        d.text((x + 4, y + 4), text, fill=(60, 40, 30), font=f)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    q = 85
    while True:
        buf = io.BytesIO()
        out.save(buf, 'JPEG', quality=q, optimize=True)
        if buf.tell() <= 400 * 1024 or q <= 55:
            break
        q -= 5
    open(p, 'wb').write(buf.getvalue())
    print(p, buf.tell() // 1024, 'KB q', q)


ALL = B.SCENES + ('egypt',)
CH6 = [('c1', 'ugarit', 1, 'solid'), ('c1', 'pylos', 1, 'dotted'), ('c2', 'mycenae', 2, 'dotted'),
       ('c2', 'tiryns', 2, 'dotted'), ('c3', 'hattusa', 3, 'solid'), ('c4', 'hattusa', 4, 'dotted')]


def st_empty(sk):
    return B.board(sk, 0, 4, pre=True)


def st_pins(sk):
    return B.board(sk, 0, 4, pre=True, pins=ALL)


def st_one(sk):
    an = B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
    B.thread(sk, 'c1', 'ugarit', 0, 1, 1, pre=True)
    B.thread(sk, 'c1', 'egypt', 0, 1, 1, pre=True)
    B.thread(sk, 'c1', 'pylos', 0, 1, 1, style='dotted', pre=True)
    B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
    return an


def st_ch6(sk):
    an = B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1, 2, 3, 4), ground='clay')
    for a, b, n, s in CH6:
        B.thread(sk, a, b, 0, 1, n, style=s, pre=True)
    return an


def st_verdict(sk):
    an = B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1, 2, 3, 4), ground='cork')
    B.verdict_loop(sk, 0, 4, pre=True)
    return an


def st_empty_troy(sk, u=6.0):
    an = B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1, 2, 3, 4))
    ths = [B.thread(sk, a, b, 0, 1, n, style=s, pre=True) for a, b, n, s in CH6[:4]]
    B.empty_to(sk, an, keep=('troy',), t0=0.5, dur=3.0, threads=ths)
    return an


def states():
    ents = [(render(st_empty), 'board(pre) : empty, the map on the cork'),
            (render(st_pins, big=True), 'six scene pins + lapis survivor (Egypt)'),
            (render(st_one), "ch3 'stone' ground: card 1, threads, dotted, tag F"),
            (render(st_ch6, big=True), "end of ch6 'clay': four cards, six threads"),
            (render(st_verdict), "verdict: re-strung loop, bare cork"),
            (render(st_empty_troy, u=6.0), 'board emptied to the Troy pin'),
            (render(lambda sk: B.board(sk, 0, 4, pre=True, pins=ALL, ground='earth')), "ground 'earth'"),
            (render(lambda sk: B.board(sk, 0, 4, pre=True, pins=ALL, ground='straw')), "ground 'straw'"),
            (render(st_empty_troy, u=6.0, cam=lambda an: B.cam_pin('troy', 2.4)), 'cam_pin(troy, 2.4) after emptying')]
    sheet(ents, 'board_states.jpg')


def closeups():
    def c1(sk):
        an = st_ch6(sk)
        return an
    ents = [(render(st_ch6, cam=lambda an: B.cam_card(n, 2.4)), f'cam_card({n})') for n in (1, 2, 3, 4)]
    ents += [(render(st_pins, cam=lambda an: B.cam_pin('mycenae', 2.8)), "cam_pin('mycenae') : pins, burns, slips"),
             (render(st_ch6, cam=lambda an: B.cam_pin('hattusa', 2.4)), "cam_pin('hattusa') with threads")]
    sheet(ents, 'board_closeups.jpg')


def strips():
    def run(sk):
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(3,))
        B.thread(sk, 'c3', 'hattusa', 0.0, 1.4, 3)
    cam = B.cam_point(1300, 300, 1.7)
    ents = [(render(run, u=u, cam=cam), f'thread runs  u={u:.2f}') for u in (0.2, 0.5, 0.9, 1.6)]
    sheet(ents, 'board_strip_thread.jpg', cols=4)

    def cutb(sk):
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(2,))
        th = B.thread(sk, 'c2', 'mycenae', 0, 1, 2, pre=True)
        B.cut(sk, th, 0.3, at=0.45, fall=1.3)
    cam = B.cam_point(560, 560, 1.6)
    ents = [(render(cutb, u=u, cam=cam), f'cut  u={u:.2f}') for u in (0.2, 0.5, 0.8, 1.2, 1.7, 2.4)]
    sheet(ents, 'board_strip_cut.jpg', cols=3)

    def stp(sk):
        B.board(sk, 0, 4, pre=True, pins=ALL)
        B.stamp(sk, 960, 560, 0.2)
    ents = [(render(stp, u=u, cam=B.cam_point(960, 560, 1.5)), f'stamp  u={u:.2f}') for u in (0.25, 0.3, 0.34, 0.4, 0.6, 1.5)]
    sheet(ents, 'board_strip_stamp.jpg', cols=3)

    def tg(sk):
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(4,))
        B.tag(sk, 'L', 1866, 820, 0.0, tie=(1800, 720))
        B.tag(sk, 'D', 1340, 620, 0.0)
    ents = [(render(tg, u=u, cam=B.cam_point(1560, 780, 1.9)), f'tag tied / pinned  u={u:.2f}') for u in (0.25, 0.5, 0.7, 0.9, 1.3, 3.0)]
    sheet(ents, 'board_strip_tag.jpg', cols=3)

    def ink(sk):
        B.board(sk, 0, 6, pins=ALL)
    ents = [(render(ink, u=u), f'board inks in  u={u:.1f}') for u in (0.3, 0.9, 1.6, 2.4, 3.6, 5.0)]
    sheet(ents, 'board_strip_inking.jpg', cols=3)


def overlays():
    def tr(sk):
        an = B.board(sk, 0, 4, pre=True)
        B.trade_routes(sk, an['m'], 0, 4)
    def tr2(sk):
        m = B.paper_map(sk, 0, 3, pre=True)
        B.trade_routes(sk, m, 0, 4, colour=True)
    def fl(sk):
        an = B.board(sk, 0, 4, pre=True, pins=ALL, ground='earth')
        B.fault_lines(sk, an['m'], 0, 4)
    def rw(k):
        def b(sk):
            m = B.paper_map(sk, 0, 3, pre=True)
            B.rain_wash(sk, m, 0, 3)
        return b
    def gr(sk):
        an = B.board(sk, 0, 4, pre=True, pins=ALL, ground='straw')
        B.grain_routes(sk, an['m'], 0, 3)
    ents = [(render(tr, u=2.0), 'trade_routes (ink) drawing  u=2'), (render(tr), 'trade_routes, done (board)'),
            (render(tr2), 'trade_routes colour=True on paper_map'),
            (render(fl, u=2.2), 'fault_lines lighting in turn  u=2.2'), (render(fl), 'fault_lines done'),
            (render(rw(0), u=0.0), 'rain_wash k=0 (green)'), (render(rw(1), u=1.5), 'rain_wash mid'),
            (render(rw(1), u=4), 'rain_wash k=1 (straw)'), (render(gr), 'grain_routes Nile -> Ura')]
    sheet(ents, 'board_overlays.jpg')


def cards_():
    ents = [(render(lambda sk: B.file_card(sk, 1, 0, 3.5)), 'file_card(1)'),
            (render(lambda sk: B.file_card(sk, 3, 0, 3.5)), 'file_card(3)'),
            (render(lambda sk: B.file_card(sk, 6, 0, 3.5), u=1.2), 'file_card(6) at u=1.2 (lettering on)'),
            (render(lambda sk: B.title_card(sk, 0, 3.6)), 'title_card'),
            (render(lambda sk: B.quote_card(sk, ['Not one stood before their hands,', 'from Kheta, Kode, Carchemish,',
                                                 'Arvad, Alasa, they were wasted.'],
                                            'J. H. Breasted, Ancient Records of Egypt IV (1906)', 0, 4,
                                            note='demo wording: check against the 1906 text')), 'quote_card (demo line)'),
            (render(lambda sk: B.name_card(sk, [('Peleset', 'the Philistines'), ('Tjeker', 'unplaced'),
                                                ('Shekelesh', 'perhaps Sicily'), ('Denyen', 'unplaced'),
                                                ('Weshesh', 'unknown')], 0, 3, title='Medinet Habu, year 8')), 'name_card'),
            (render(lambda sk: (B.board(sk, 0, 4, pre=True, pins=('troy',)), B.end_card(sk, 0, 3))[0]), 'end_card over the board'),
            (render(lambda sk: B.name_card(sk, [('Sherden', 'raiders, then the guard of Ramesses II')], 0, 2)), 'name_card, one name'),
            (render(lambda sk: B.paper_map(sk, 0, 3)), 'paper_map (clean)')]
    sheet(ents, 'board_cards.jpg')


if __name__ == '__main__':
    G = {'states': states, 'closeups': closeups, 'strips': strips, 'overlays': overlays, 'cards': cards_}
    for k in (sys.argv[1:] or list(G)):
        G[k]()
