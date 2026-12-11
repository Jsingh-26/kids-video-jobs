"""One function per scene kind: scene(t, dur, p, beat) -> (PIL image, [click times in the beat])."""
import json, os, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from core import *
from ui import *

BARS = json.load(open(os.path.join(A, 'bars.json')))
REG = ['East', 'North', 'South', 'West']


def kt(b, key, dur, default):
    return key_time(b['narration'], key, dur, default=default)


# ------------------------------------------------------------------ title card
def title_card(t, dur, p, b):
    im = canvas()
    d = ImageDraw.Draw(im, 'RGBA')
    end = p.get('subscribe_prompt')
    a = fade_in(t, 0.0, 0.5)
    rise = (1 - eout(prog(t, 0, 0.7))) * 30
    cx = W / 2 if not end else 140
    if p.get('show_logo'):
        draw_mark(d, cx if not end else cx + 70, 240 + rise if end else 300 + rise, 150 if end else 190)
    tf = F('db', 84 if not end else 60)
    lines = [(x, 0) for x in p['title'].split('|')] if '|' in p['title'] else wrap(p['title'], tf, 1500 if not end else 720)
    y = (390 if end else 450) + rise
    al = 'lt' if end else 'mt'
    for ln, _ in lines:
        text(d, (cx, y), ln, tf, WHITE + (int(255 * a),), al)
        y += tf.size * 1.18
    sub = p.get('subtitle', '')
    if sub:
        sa = fade_in(t, 0.35, 0.5)
        text(d, (cx, y + 18), sub, F('dm', 40 if not end else 36), TEAL + (int(255 * sa),), al)
        y += 80
    if p.get('preview_strip'):
        for i in range(6):
            k = eout(prog(t, 0.6 + i * 0.25, 0.5))
            if k <= 0:
                continue
            th = slide_small(f'final-{i + 1}', 240, 135)
            x = 165 + i * 270
            yy = 700 + (1 - k) * 40 + 6 * math.sin(t * 1.3 + i)
            im.paste(Image.blend(Image.new('RGB', th.size, NAVY), th, k), (int(x), int(yy)))
        d = ImageDraw.Draw(im, 'RGBA')
    ny = 760
    anc = 'l' if end else 'c'
    if p.get('subscribe_prompt') and 'stay subscribed' in b['narration'].lower():
        sa2 = fade_in(t, key_time(b['narration'], 'stay subscribed', dur), 0.5)
        pill(d, cx, 700, 'Stay subscribed', F('s', 32), TEAL + (int(255 * sa2),), NAVY + (int(255 * sa2),), anchor=anc,
             outline=TEAL + (int(255 * sa2),))
        ny = 790
    if p.get('next_up') and end:
        na = fade_in(t, key_time(b['narration'], 'Next video', dur), 0.5)
        head, _, rest = p['next_up'].partition(': ')
        f1, f2 = F('s', 28), F('db', 36)
        wbox = max(tw(f1, head), tw(f2, rest)) + 56
        rr(d, (cx, ny, cx + wbox, ny + 120), 18, fill=AMBER + (int(255 * na),))
        text(d, (cx + 28, ny + 34), head, f1, NAVY + (int(255 * na),), 'lm')
        text(d, (cx + 28, ny + 82), rest, f2, NAVY + (int(255 * na),), 'lm')
    elif p.get('next_up'):
        na = fade_in(t, key_time(b['narration'], 'Next video', dur), 0.5)
        pill(d, cx, ny, p['next_up'], F('s', 34), NAVY + (int(255 * na),), AMBER + (int(255 * na),), anchor='c')
    if p.get('lower_third'):
        la = fade_in(t, 1.6, 0.5)
        pill(d, cx, 920, p['lower_third'], F('s', 30), NAVY + (int(255 * la),), AMBER + (int(255 * la),), anchor='c')
    return im, []


# ------------------------------------------------------------------ presentation app
def ppt_scene(t, dur, p, b, names=None, img=None):
    im = canvas()
    draw_ppt(im, {'cur': p.get('slide', 1), 'names': names or {}, 'img': img})
    return im


def tile_box(i):
    x = 86 + i * 446
    return (x, 245, x + 418, 576)


def deck_flip(t, dur, p, b):
    seq = p.get('slides', [1, 2, 3, 4, 5, 6])
    end_on = p.get('end_on', 3)
    per = min(p.get('seconds_per_slide', 1.4), (dur - 1.2) / len(seq))
    order = seq + [end_on]
    i = min(len(order) - 1, int(t / per))
    cur = order[i]
    k = prog(t - i * per, 0, 0.35)
    im = canvas()
    if i > 0 and k < 1:
        prev = slide_small(f'final-{order[i - 1]}', SL_W, SL_H)
        nxt = slide_small(f'final-{cur}', SL_W, SL_H)
        off = int(SL_W * ease(k))
        comp = Image.new('RGB', (SL_W, SL_H))
        comp.paste(prev, (-off, 0)); comp.paste(nxt, (SL_W - off, 0))
        draw_ppt(im, {'cur': cur, 'img': comp})
    else:
        draw_ppt(im, {'cur': cur})
    d = ImageDraw.Draw(im, 'RGBA')
    if p.get('overlay_text'):
        a = fade_in(t, 0.8, 0.4)
        pill(d, W / 2, 940, p['overlay_text'], F('s', 34), NAVY + (int(255 * a),), AMBER + (int(255 * a),), anchor='c')
    return im, []


def highlight_boxes_for(slide_no, labels):
    out = []
    for lab in labels:
        l = lab.lower()
        if slide_no == 2:
            idx = 0 if l.startswith('revenue') else 1 if l.startswith('orders') else 2 if l.startswith('average') else 3
            out.append(tile_box(idx))
        elif slide_no == 3:
            r = next((k for k, n in enumerate(REG) if n.lower() in l), 0)
            bb = BARS['final-3']
            rv, tg = bb['rev'][r], bb['tgt'][r]
            out.append((rv[0], min(rv[1], tg[1]), tg[2], tg[3]))
        elif slide_no == 5:
            r = next((k for k, n in enumerate(REG) if n.lower() in l), 0)
            y = 230 + 86 * (r + 1)
            out.append((86, y, 1814, y + 86))
        elif slide_no == 6:
            i = 0 if l.startswith('west') else 1 if l.startswith('south') else 2
            y = 241.5 + i * 80.5
            out.append((150, y, 1100, y + 56))
        elif slide_no == 1:
            out.append((100, 480, 1250, 650))
        elif slide_no == 4:
            out.append((90, 260, 1820, 1010))
    return out


SEQ_KEYS = {
    'b38': ['Revenue', 'orders', 'Average order'],
    'b39': ['East', 'North', 'West', 'South'],
    'b43': ['East', 'North', 'West', 'South'],
    'b44': ['West led', 'South missed'],
}


def deck_names(p):
    return {2: 'before-2'} if p.get('deck_version') == 'before' or p.get('variant') == 'before_fix' else {}


def deck_slide(t, dur, p, b):
    n = p.get('slide', 1)
    names = deck_names(p)
    im = canvas()
    if p.get('action') == 'open_file':
        k = eout(prog(t, 0, 0.6))
        draw_ppt(im, {'cur': n, 'names': names})
        if k < 1:
            bg = canvas()
            im = Image.blend(bg, im, k)
    else:
        draw_ppt(im, {'cur': n, 'names': names})
    d = ImageDraw.Draw(im, 'RGBA')
    clicks = []
    # highlights
    seq = p.get('highlight_sequence')
    if seq:
        boxes = highlight_boxes_for(n, seq)
        keys = SEQ_KEYS.get(b['id'], [s.split()[0] for s in seq])
        times = [kt(b, k_, dur, 0.4 + i * (dur - 1) / len(seq)) for i, k_ in enumerate(keys)]
        for i, bx in enumerate(boxes):
            on = times[i]
            off = times[i + 1] if i + 1 < len(times) else dur
            a = fade_in(t, on, 0.25) * (1 - fade_in(t, off, 0.25) * (0.75 if i + 1 < len(times) else 0))
            hl_box(d, s2box(bx), a, color=DECK_HL, width=6)
    if p.get('highlight_box') or p.get('zoom_target'):
        target = p.get('highlight_box') or p.get('zoom_target')
        if n == 2:
            bx = tile_box(3)
        elif n == 1:
            bx = (100, 480, 1250, 650)
        elif n == 4:
            bx = (90, 260, 1820, 1010)
        else:
            bx = highlight_boxes_for(n, [target])[0]
        hl_box(d, s2box(bx), fade_in(t, 0.9, 0.3), color=DECK_HL, width=6)
    if p.get('end_highlight_box'):
        bx = highlight_boxes_for(3, ['south'])[0]
        lab = p['end_highlight_box']
        a = fade_in(t, dur * 0.72, 0.3)
        sb = s2box(bx)
        callout(d, (sb[0] + sb[2]) / 2, sb[1] - 70, lab, a, anchor='c', fg=WHITE, bg=NAVY)
    if p.get('trace_line'):
        k = ease(prog(t, 0.5, dur * 0.6))
        x = s2p(90 + 1730 * k, 0)[0]
        if 0 < k < 1:
            d.line([(x, s2p(0, 260)[1]), (x, s2p(0, 1000)[1])], fill=AMBER + (200,), width=4)
    if p.get('caption'):
        a = fade_in(t, 1.0, 0.4)
        pill(d, W / 2, 965, p['caption'], F('s', 32), NAVY + (int(255 * a),), AMBER + (int(255 * a),), anchor='c')
    if b['id'] == 'b49':
        tn = kt(b, 'Now it', dur, 2.5)
        k = eout(prog(t, tn - 0.3, 0.5))
        if k < 1:
            old = canvas(); draw_ppt(old, {'cur': 2, 'names': {2: 'before-2'}})
            im = Image.blend(old, im, k)
            d = ImageDraw.Draw(im, 'RGBA')
            hl_box(d, s2box(tile_box(3)), fade_in(t, 0.9, 0.3), color=DECK_HL, width=6)
            if t < tn - 0.3:
                pill(d, W / 2, 965, 'Paste. Save. Build again.', F('s', 32), WHITE, NAVY, anchor='c')
    if b['id'] == 'b38':
        im = camera(im, s2box((40, 180, 1880, 640)), zoom_k(t, dur, 0.3, 0.8, out=False))
    # zoom
    zt = p.get('zoom_target')
    if zt:
        if n == 2:
            zb = s2box(tile_box(3))
            zb = (zb[0] - 260, zb[1] - 120, zb[2] + 80, zb[3] + 140)
        elif n == 1:
            zb = s2box((0, 150, 1500, 900))
        elif n == 5:
            zb = s2box((60, 150, 1860, 1163))   # whole table with a margin, 16:9 so no column is cut
        else:
            zb = None
        if zb:
            im = camera(im, zb, zoom_k(t, dur, start=0.4, out=False))
    return im, clicks


# ------------------------------------------------------------------ Edit Data
def chart_img(south_k):
    """Slide 3 with the South revenue bar between 33,670 (k=0) and 40,000 (k=1)."""
    base = slide('final-3')
    if south_k <= 0:
        return base
    a = BARS['final-3']['rev'][2]
    b_ = BARS['south40k-3']['rev'][2]
    top = int(lerp(a[1], b_[1], ease(south_k)))
    im = base.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([a[0], top, a[2], a[3]], fill=QGREEN)
    return im


def edit_data(t, dur, p, b):
    steps = p.get('steps', [])
    change = p.get('change_value')
    T = {}
    T['rc'] = 0.9
    T['menu'] = T['rc'] + 0.2
    T['pick'] = kt(b, 'Edit Data', dur, 2.4) + 0.2
    T['grid'] = T['pick'] + 0.5
    T['type'] = kt(b, 'Change one', dur, dur * 0.7) if change else None
    sk = 0.0
    if change and t > T['type'] + 0.9:
        sk = prog(t, T['type'] + 0.9, 0.8)
    big = chart_img(sk).resize((SL_W, SL_H), Image.LANCZOS) if sk > 0 else None
    im = canvas()
    draw_ppt(im, {'cur': 3, 'img': big, 'names': deck_names(p)})
    d = ImageDraw.Draw(im, 'RGBA')
    chart_pt = s2p(1200, 760)
    menu_xy = (chart_pt[0] + 6, chart_pt[1] + 6)
    items = ['Cut', 'Copy', 'Paste', 'Edit Data', 'Change Chart Type...', 'Format Chart Area...']
    pick_xy = (menu_xy[0] + 120, menu_xy[1] + 10 + 3 * 46 + 23)
    pts = [(0.0, 1500, 950, False), (T['rc'] - 0.05, chart_pt[0], chart_pt[1], True),
           (T['pick'] - 0.4, chart_pt[0], chart_pt[1], False), (T['pick'], pick_xy[0], pick_xy[1], True)]
    gx0, gy0 = 100, 520
    cell = None
    if change:
        cell = (gx0 + 60 + 140, gy0 + 58 + 30 + 3 * 52)
        pts += [(T['type'] - 0.5, pick_xy[0], pick_xy[1], False), (T['type'], cell[0] + 80, cell[1] + 26, True)]
    cur = Cursor(pts)
    # selection handles on the chart after right-click
    if t > T['rc']:
        cb = s2box((86, 200, 1814, 1010))
        d.rectangle(cb, outline=(120, 120, 120, 200), width=2)
        for hx, hy in [(cb[0], cb[1]), (cb[2], cb[1]), (cb[0], cb[3]), (cb[2], cb[3]), ((cb[0] + cb[2]) / 2, cb[1]),
                       ((cb[0] + cb[2]) / 2, cb[3]), (cb[0], (cb[1] + cb[3]) / 2), (cb[2], (cb[1] + cb[3]) / 2)]:
            d.rectangle([hx - 6, hy - 6, hx + 6, hy + 6], fill=WHITE, outline=(90, 90, 90))
    if T['menu'] <= t < T['pick'] + 0.25:
        mx, my = menu_xy
        shadow(im, (mx, my, mx + 330, my + 20 + 46 * len(items)), r=8, blur=12, alpha=90, off=(0, 6))
        d = ImageDraw.Draw(im, 'RGBA')
        rr(d, (mx, my, mx + 330, my + 20 + 46 * len(items)), 8, fill=WHITE, outline=(210, 214, 220))
        for i, it in enumerate(items):
            iy = my + 10 + i * 46
            hot = i == 3 and t > T['pick'] - 0.35
            if hot:
                d.rectangle([mx + 2, iy, mx + 328, iy + 46], fill=(255, 236, 200))
            text(d, (mx + 22, iy + 23), it, F('s' if i == 3 else 'r', 21), INK, 'lm')
    if t >= T['grid']:
        a = eout(prog(t, T['grid'], 0.35))
        cw = [140, 190, 190]
        gw, gh = 60 + sum(cw) + 20, 58 + 30 + 52 * 5 + 16
        y = gy0 + (1 - a) * 30
        shadow(im, (gx0, y, gx0 + gw, y + gh), r=10, blur=20, alpha=int(110 * a))
        d = ImageDraw.Draw(im, 'RGBA')
        A_ = int(255 * a)
        rr(d, (gx0, y, gx0 + gw, y + gh), 10, fill=(255, 255, 255, A_), outline=(200, 206, 214, A_))
        d.rectangle([gx0 + 1, y + 1, gx0 + gw - 1, y + 44], fill=(33, 115, 70, A_))
        text(d, (gx0 + 20, y + 23), 'Chart data', F('s', 22), WHITE + (A_,), 'lm')
        cx = gx0 + 60
        for c, L in enumerate('ABC'):
            d.rectangle([cx, y + 50, cx + cw[c], y + 80], fill=(243, 244, 246, A_))
            text(d, (cx + cw[c] / 2, y + 65), L, F('m', 18), MUTED + (A_,), 'mm')
            cx += cw[c]
        grid = p['grid']
        for r, row in enumerate([grid['headers']] + grid['rows']):
            ry = y + 88 + r * 52
            d.rectangle([gx0 + 10, ry - 4, gx0 + 58, ry + 46], fill=(243, 244, 246, A_))
            text(d, (gx0 + 34, ry + 21), str(r + 1), F('m', 18), MUTED + (A_,), 'mm')
            cx = gx0 + 60
            for c, v in enumerate(row):
                val = v
                editing = False
                if change and r - 1 == 2 and c == 1 and t > T['type'] + 0.15:
                    typed = str(change['to'])
                    n = int(len(typed) * prog(t, T['type'] + 0.15, 0.5))
                    val = typed[:n] if n < len(typed) else change['to']
                    editing = True
                s_ = f'{val:,}' if isinstance(val, int) else str(val)
                d.rectangle([cx, ry - 4, cx + cw[c], ry + 48], outline=(220, 224, 230, A_), width=1)
                if editing:
                    d.rectangle([cx, ry - 4, cx + cw[c], ry + 48], outline=(33, 115, 70, 255), width=3)
                text(d, (cx + (cw[c] - 14 if c else 12), ry + 22), s_, F('s' if (r == 0 or c == 0) else 'r', 23),
                     INK + (A_,), 'rm' if c else 'lm')
                cx += cw[c]
    x, y, pr = cur.at(t)
    cursor(im, x, y, pr)
    d = ImageDraw.Draw(im, 'RGBA')
    if p.get('caption'):
        a = fade_in(t, T['grid'] + 0.3, 0.4)
        pill(d, W / 2, 965, p['caption'], F('s', 32), NAVY + (int(255 * a),), AMBER + (int(255 * a),), anchor='c')
    if change and sk > 0:
        bb = s2box(BARS['south40k-3']['rev'][2])
        callout(d, (bb[0] + bb[2]) / 2, bb[1] - 66, 'South: 40,000', fade_in(t, T['type'] + 1.0, 0.3), anchor='c', fg=WHITE, bg=NAVY)
        note = change.get('note')
        if note:
            a = fade_in(t, T['type'] + 1.4, 0.4)
            pill(d, W / 2, 1030, 'Demo edit inside PowerPoint only. The sheet is not changed.', F('m', 26),
                 WHITE + (int(255 * a),), NAVY + (int(230 * a),), anchor='c')
    return im, cur.clicks()


# ------------------------------------------------------------------ diagram
def node_icon(d, kind, cx, cy, s, col):
    if kind == 'sheet':
        rr(d, (cx - s, cy - s * 0.8, cx + s, cy + s * 0.8), 8, outline=col, width=5)
        for i in range(1, 4):
            d.line([(cx - s, cy - s * 0.8 + i * s * 0.4), (cx + s, cy - s * 0.8 + i * s * 0.4)], fill=col, width=3)
        d.line([(cx - s * 0.3, cy - s * 0.8), (cx - s * 0.3, cy + s * 0.8)], fill=col, width=3)
    elif kind == 'code':
        text(d, (cx, cy), '{ }', F('monob', int(s * 1.3)), col, 'mm')
    elif kind == 'browser':
        rr(d, (cx - s, cy - s * 0.8, cx + s, cy + s * 0.8), 8, outline=col, width=5)
        d.line([(cx - s, cy - s * 0.4), (cx + s, cy - s * 0.4)], fill=col, width=4)
        for i in range(3):
            d.ellipse([cx - s + 10 + i * 14, cy - s * 0.65, cx - s + 18 + i * 14, cy - s * 0.65 + 8], fill=col)
        text(d, (cx, cy + s * 0.22), 'JS', F('monob', int(s * 0.6)), col, 'mm')
    elif kind == 'deck':
        rr(d, (cx - s, cy - s * 0.75, cx + s, cy + s * 0.75), 8, outline=col, width=5)
        for i, h in enumerate([0.5, 0.8, 0.35, 1.0]):
            bx = cx - s * 0.7 + i * s * 0.38
            d.rectangle([bx, cy + s * 0.55 - h * s * 0.9, bx + s * 0.26, cy + s * 0.55], fill=col if i != 3 else AMBER)
    elif kind == 'ai':
        draw_mark(d, cx, cy, s * 1.6)


ICON = {'Google Sheet': 'sheet', 'Apps Script': 'code', 'PptxGenJS (in your browser)': 'browser', 'PowerPoint file': 'deck'}


def diagram(t, dur, p, b):
    im = canvas()
    d = ImageDraw.Draw(im, 'RGBA')
    if p.get('variant') == 'flow':
        nodes = p['nodes']
        lo = p.get('reveal_from', 1)
        hi = p.get('reveal_until', len(nodes))
        n = len(nodes)
        xs = [W / 2 + (i - (n - 1) / 2) * 455 for i in range(n)]
        cy = 450
        for i, name in enumerate(nodes):
            idx = i + 1
            if idx < lo:
                a = 1.0
            elif idx <= hi:
                k = (idx - lo) / max(1, hi - lo + 1)
                start = 0.3 + k * (dur - 1.2)
                if b['id'] == 'b06':
                    start = 0.15 if idx == 1 else kt(b, 'small script', dur, start) - 0.2
                a = fade_in(t, start, 0.4)
            else:
                a = 0.0
            if a <= 0:
                continue
            box = (xs[i] - 205, cy - 160, xs[i] + 205, cy + 160)
            rr(d, box, 22, fill=CARD + (int(255 * a),), outline=(TEAL if idx == hi and lo <= idx else CARDLINE) + (int(255 * a),), width=3)
            node_icon(d, ICON.get(name, 'code'), xs[i], cy - 50, 60, (TEAL if i < 3 else WHITE) + (int(255 * a),))
            nf = F('s', 34)
            lines = wrap(name, nf, 380)
            for j, (ln, _) in enumerate(lines):
                text(d, (xs[i], cy + 62 + j * 40), ln, nf, WHITE + (int(255 * a),), 'mm')
            note = p.get('note_under', {}).get(name)
            if note:
                na = fade_in(t, (start if lo <= idx <= hi else 0) + 0.6, 0.4)
                for j, (ln, _) in enumerate(wrap(note, F('m', 30), 420)):
                    text(d, (xs[i], cy + 200 + j * 38), ln, F('m', 30), GREY + (int(255 * na),), 'mt')
            if i > 0:
                ca = a
                x0_, x1_ = xs[i - 1] + 208, xs[i] - 208
                d.line([(x0_, cy), (x1_ - 14, cy)], fill=TEAL + (int(255 * ca),), width=6)
                d.polygon([(x1_, cy), (x1_ - 18, cy - 12), (x1_ - 18, cy + 12)], fill=TEAL + (int(255 * ca),))
                ph = (t * 0.7 + i * 0.3) % 1
                dx = lerp(x0_, x1_ - 20, ph)
                d.ellipse([dx - 8, cy - 8, dx + 8, cy + 8], fill=AMBER + (int(255 * ca),))
        if p.get('end_pulse'):
            k = (t * 1.4) % 1
            i = nodes.index(p['end_pulse'])
            r = 220 + 40 * k
            d.rounded_rectangle([xs[i] - r, cy - r * 0.78, xs[i] + r, cy + r * 0.78], radius=28,
                                outline=AMBER + (int(160 * (1 - k) * fade_in(t, dur * 0.6, 0.3)),), width=4)
        return im, []
    # build once vs runs
    hl = p.get('highlight')
    la = 1.0 if hl != 'right' else 0.45
    ra = 1.0 if hl != 'left' else 0.45
    if p.get('animate') == 'left_then_right':
        la *= fade_in(t, 0.2, 0.45)
        ra *= fade_in(t, kt(b, 'After that', dur, dur * 0.4), 0.45)
    L = (170, 250, 870, 760)
    R = (1050, 250, 1750, 760)
    for box, a, title, kind in [(L, la, p['left'], 'ai'), (R, ra, p['right'], 'runs')]:
        if a <= 0:
            continue
        rr(d, box, 28, fill=CARD + (int(255 * a),), outline=((AMBER if kind == 'runs' else TEAL) + (int(255 * a),)), width=4)
        cx = (box[0] + box[2]) / 2
        if kind == 'ai':
            draw_mark(d, cx, 410, 170)
            pill(d, cx, 520, 'Apps Script, written by Claude', F('s', 26), NAVY, TEAL, anchor='c')
        else:
            days = ['Mon', 'Mon', 'Mon', 'Mon']
            for i, dd in enumerate(days):
                bx = cx - 250 + i * 128
                k = (t * 0.9 - i * 0.25) % 2.4
                on = k < 1.2 if p.get('loop_animation') else True
                rr(d, (bx, 330, bx + 104, 450), 14, fill=(TEAL if on else CARDLINE) + (int(255 * a),))
                text(d, (bx + 52, 370), dd, F('s', 26), NAVY + (int(255 * a),), 'mm')
                tick(d, bx + 52, 418, 34, NAVY + (int(255 * a),), 1.0, 6)
            pill(d, cx, 520, '$0', F('db', 40), NAVY, AMBER, anchor='c')
        lines = wrap(title, F('db', 44), 600)
        for j, (ln, _) in enumerate(lines):
            text(d, (cx, 640 + j * 54), ln, F('db', 44), WHITE + (int(255 * a),), 'mm')
    if la > 0 and ra > 0:
        d.line([(890, 505), (1030, 505)], fill=TEAL + (int(255 * min(la, ra)),), width=6)
        d.polygon([(1032, 505), (1012, 492), (1012, 518)], fill=TEAL + (int(255 * min(la, ra)),))
    if p.get('caption'):
        a = fade_in(t, 1.0, 0.4)
        text(d, (W / 2, 890), p['caption'], F('db', 52), AMBER + (int(255 * a),), 'mm')
    return im, []


# ------------------------------------------------------------------ compare
def compare(t, dur, p, b):
    im = canvas()
    d = ImageDraw.Draw(im, 'RGBA')
    L, R = (120, 150, 920, 940), (1000, 150, 1800, 940)
    left, right = p['left'], p['right']
    if p.get('right_uses_slide'):
        # screenshot vs native chart
        sl = slide('final-3')
        flat = sl.resize((320, 180)).resize((700, 394), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
        flat = ImageEnhance.Color(flat).enhance(0.35)
        sharp = sl.resize((700, 394), Image.LANCZOS)
        for box, img, lab, traits, good, a0 in [(L, flat, left['label'], left['traits'], False, 0.2),
                                                 (R, sharp, right['label'], right['traits'], True, kt(b, 'This', dur, 1.5))]:
            a = fade_in(t, a0, 0.4)
            rr(d, box, 24, fill=CARD + (int(255 * a),), outline=((TEAL if good else CARDLINE) + (int(255 * a),)), width=3)
            text(d, ((box[0] + box[2]) / 2, box[1] + 50), lab, F('db', 40), WHITE + (int(255 * a),), 'mm')
            if a > 0.05:
                im.paste(Image.blend(Image.new('RGB', img.size, CARD), img, a), (box[0] + 50, box[1] + 100))
                d = ImageDraw.Draw(im, 'RGBA')
            ix0, iy0 = box[0] + 50, box[1] + 100
            if not good:
                for k in range(0, 700, 28):
                    d.line([(ix0 + k, iy0), (ix0 + k + 14, iy0)], fill=GREY + (int(200 * a),), width=3)
                    d.line([(ix0 + k, iy0 + 394), (ix0 + k + 14, iy0 + 394)], fill=GREY + (int(200 * a),), width=3)
            else:
                d.rectangle([ix0, iy0, ix0 + 700, iy0 + 394], outline=(90, 90, 90, int(255 * a)), width=2)
                for hx, hy in [(ix0, iy0), (ix0 + 700, iy0), (ix0, iy0 + 394), (ix0 + 700, iy0 + 394)]:
                    d.rectangle([hx - 6, hy - 6, hx + 6, hy + 6], fill=WHITE, outline=(90, 90, 90))
            for i, tr in enumerate(traits):
                ta = fade_in(t, a0 + 0.5 + i * 0.45, 0.3)
                ty = box[1] + 560 + i * 62
                if good:
                    tick(d, box[0] + 80, ty, 34, TEAL + (int(255 * ta),), eout(prog(t, a0 + 0.5 + i * 0.45, 0.4)))
                else:
                    cross(d, box[0] + 80, ty, 26, (232, 120, 110, int(255 * ta)))
                text(d, (box[0] + 120, ty), tr, F('m', 32), WHITE + (int(255 * ta),), 'lm')
        return im, []
    # by hand vs one click
    li = left['items']
    a = fade_in(t, 0.1, 0.4)
    rr(d, L, 24, fill=CARD + (int(255 * a),), outline=CARDLINE + (int(255 * a),), width=3)
    text(d, ((L[0] + L[2]) / 2, L[1] + 60), left['label'], F('db', 42), WHITE + (int(255 * a),), 'mm')
    keys = ['Export', 'paste', 'fix', 'repeat']
    for i, it in enumerate(li):
        st = kt(b, keys[i], dur, 0.6 + i * 0.8)
        ia = fade_in(t, st, 0.3)
        y = L[1] + 170 + i * 120
        rr(d, (L[0] + 60, y, L[2] - 60, y + 90), 16, fill=(30, 52, 88, int(255 * ia)))
        text(d, (L[0] + 100, y + 45), f'{i + 1}', F('db', 34), AMBER + (int(255 * ia),), 'mm')
        text(d, (L[0] + 140, y + 45), it, F('m', 32), WHITE + (int(255 * ia),), 'lm')
    ra = fade_in(t, kt(b, "That routine", dur, dur * 0.7), 0.4)
    rr(d, R, 24, fill=CARD + (int(255 * ra),), outline=TEAL + (int(255 * ra),), width=4)
    text(d, ((R[0] + R[2]) / 2, R[1] + 60), right['label'], F('db', 42), WHITE + (int(255 * ra),), 'mm')
    y = R[1] + 300
    rr(d, (R[0] + 80, y, R[2] - 80, y + 120), 18, fill=(255, 255, 255, int(255 * ra)))
    text(d, ((R[0] + R[2]) / 2, y + 60), right['items'][0], F('s', 34), INK + (int(255 * ra),), 'mm')
    if ra > 0:
        x, yy, pr = Cursor([(0, R[2] - 200, y + 200, False), (0.6, R[2] - 220, y + 70, True)]).at(t - kt(b, "That routine", dur, dur * 0.7))
        cursor(im, x, yy, pr)
    return im, []


# ------------------------------------------------------------------ checklist
def checklist(t, dur, p, b):
    im = canvas()
    d = ImageDraw.Draw(im, 'RGBA')
    a = fade_in(t, 0, 0.4)
    text(d, (260, 200), p['title'], F('db', 64), WHITE + (int(255 * a),), 'lm')
    d.line([(260, 250), (420, 250)], fill=AMBER + (int(255 * a),), width=6)
    items = p['items']
    n = len(items)
    gap = 120 if n > 3 else 170
    for i, it in enumerate(items):
        st = 0.5 + i * (dur - 1.2) / n
        if b['id'] == 'b53':
            st = kt(b, ['internet', 'follows'][i], dur, st)
        ia = fade_in(t, st, 0.35)
        y = 340 + i * gap
        amber = p.get('amber_item') == i + 1 or p.get('markers') == 'numbers'
        col = AMBER if amber else TEAL
        if p.get('big'):
            y = 380 + i * 190
        rr(d, (260, y - 40, 340, y + 40), 18, fill=(col if ia > 0 else CARD) + (int(255 * ia),))
        if p.get('markers') == 'numbers':
            text(d, (300, y), str(i + 1), F('db', 46), NAVY + (int(255 * ia),), 'mm')
        else:
            tick(d, 300, y, 48, NAVY + (int(255 * ia),), eout(prog(t, st + 0.1, 0.4)), 8)
        ff = F('db', 72) if p.get('big') else F('m', 40)
        wl = wrap(it, ff, 1280)
        for j, (ln, _) in enumerate(wl):
            text(d, (380, y - (25 if len(wl) > 1 else 0) + j * 52), ln, ff,
                 (AMBER if (amber and p.get('markers') != 'numbers') else WHITE) + (int(255 * ia),), 'lm')
    return im, []


# ------------------------------------------------------------------ CTA
def cta(t, dur, p, b):
    im = canvas()
    d = ImageDraw.Draw(im, 'RGBA')
    a = fade_in(t, 0, 0.4)
    rr(d, (260, 150, 1660, 900), 30, fill=CARD + (int(255 * a),), outline=AMBER + (int(255 * a),), width=4)
    text(d, (W / 2, 240), 'Free template', F('db', 70), WHITE + (int(255 * a),), 'mm')
    items = p.get('show_items', [])
    icons = ['sheet', 'code', 'code', 'ai']
    for i, it in enumerate(items):
        ia = fade_in(t, 0.5 + i * 0.5, 0.3)
        x = 420 + i * 360
        rr(d, (x - 140, 340, x + 140, 600), 20, fill=(30, 52, 88, int(255 * ia)))
        if icons[i] == 'ai':
            text(d, (x, 440), '“ ”', F('db', 90), TEAL + (int(255 * ia),), 'mm')
        else:
            node_icon(d, icons[i], x, 440, 50, TEAL + (int(255 * ia),))
        text(d, (x, 550), it, F('s', 28), WHITE + (int(255 * ia),), 'mm')
    sa = fade_in(t, 2.4, 0.4)
    text(d, (W / 2, 700), p.get('sub', ''), F('m', 36), GREY + (int(255 * sa),), 'mm')
    la = fade_in(t, kt(b, 'description', dur, 3.0), 0.4)
    pill(d, W / 2, 780, 'Link in the description', F('s', 38), NAVY + (int(255 * la),), AMBER + (int(255 * la),), anchor='c')
    bob = math.sin(t * 5) * 10
    d.polygon([(W / 2 - 30, 950 + bob), (W / 2 + 30, 950 + bob), (W / 2, 990 + bob)], fill=AMBER + (int(255 * la),))
    return im, []


# ------------------------------------------------------------------ spreadsheet
REPORTS_ON = {'b30': None, 'b31': True, 'b34': True, 'b50': True, 'b51': True}


def sheet(t, dur, p, b):
    im = canvas()
    st = {'title': p.get('sheet_title', SHEET_TITLE), 'reports': REPORTS_ON.get(b['id'], False)}
    if b['id'] in ('b10', 'b11', 'b12', 'b13'):
        st['badge'] = 'Made-up company and data'
    act = p.get('action')
    clicks = []
    cur = None
    callouts = []
    if act == 'open_and_scroll':
        k = eout(prog(t, 0, 0.6))
        st['scroll'] = 4.0 * ease(prog(t, dur * 0.55, dur * 0.35))
        draw_sheet(im, st)
        if k < 1:
            im = Image.blend(canvas(), im, k)
        return im, []
    if act == 'highlight_columns_in_turn':
        cols = p['columns']
        times = [kt(b, c, dur, 0.4 + i * 0.6) for i, c in enumerate(cols)]
        last = kt(b, 'One row per region', dur, dur * 0.45)
        hl = []
        for i, tt in enumerate(times):
            nxt = times[i + 1] if i + 1 < len(times) else last
            a = fade_in(t, tt, 0.2) * (1 - fade_in(t, nxt, 0.2))
            hl.append(('col', i, a))
        st['hl'] = hl
        st['scroll'] = 40.0 * ease(prog(t, kt(b, 'forty eight', dur, dur * 0.7) - 1.2, 1.4))
        draw_sheet(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        callout(d, 1500, 960, p.get('counter', ''), fade_in(t, kt(b, 'Four regions', dur, dur * 0.6), 0.3), anchor='c')
        return im, []
    if act == 'highlight_sequence':
        tg = p['targets']
        keys = {'b12': ['Headers', 'one row per', 'real dates'], 'b13': ['tab name', 'column names']}.get(b['id'])
        times = [kt(b, k, dur, 0.4 + i * 1.5) for i, k in enumerate(keys)]
        hl = []
        d_items = []
        for i, name in enumerate(tg):
            nxt = times[i + 1] if i + 1 < len(times) else dur + 1
            a = fade_in(t, times[i], 0.25) * (1 - fade_in(t, nxt, 0.25))
            if name == 'header_row':
                hl.append(('row', 1, a)); d_items.append((cell_box(1, 0), a, p['callouts'][i]))
            elif name == 'one_data_row':
                hl.append(('row', 6, a)); d_items.append((cell_box(6, 0), a, p['callouts'][i]))
            elif name == 'Week_column':
                hl.append(('col', 0, a)); d_items.append((cell_box(8, 0), a, p['callouts'][i]))
            elif name == 'tab_name':
                st['tab_hl'] = a; d_items.append(((WIN[0] + 230, WIN[3] - 59, 0, 0), a, p['callouts'][i]))
        st['hl'] = hl
        draw_sheet(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        for bx, a, lab in d_items:
            x = bx[0] + 1060 if bx[2] else bx[0]
            y = bx[1] - 6 if bx[2] else bx[1]
            callout(d, x, y, lab, a)
        return im, []
    if act in ('open_menu',) or act == 'show_menu_bar_missing_then_reload':
        path = p.get('menu_path', ['Reports', 'Build Monday deck'])
        top, item = path[0], path[1]
        if act == 'show_menu_bar_missing_then_reload':
            rl = kt(b, 'Reload', dur, dur * 0.65)
            st['reports'] = t >= rl + 0.6
            mp = menu_positions(False)
            ex = mp['Extensions']
            cur = Cursor([(0, 1500, 700, False), (0.8, ex[2] + 60, ex[1] + 17, False), (rl - 0.6, ex[2] + 60, ex[1] + 17, False),
                          (rl, 205, 73, True), (rl + 1.2, menu_positions(True)['Reports'][0] + 40, 180, False)])
            # a reload: the browser's reload button area top-left
            st['reports_pulse'] = 0.5 + 0.5 * math.sin((t - rl) * 6) if t > rl + 0.6 else 0
            draw_sheet(im, st)
            d = ImageDraw.Draw(im, 'RGBA')
            if rl <= t < rl + 0.6:
                d.rectangle([WIN[0], WIN[1] + 46, WIN[2], WIN[3]], fill=(255, 255, 255, 235))
                ang = (t - rl) * 720
                d.arc([W / 2 - 40, H / 2 - 40, W / 2 + 40, H / 2 + 40], ang, ang + 270, fill=(26, 115, 232), width=8)
            if t < rl:
                a = fade_in(t, 1.2, 0.3)
                hp = mp['Help']
                callout(d, hp[2] + 40, hp[3] + 70, 'No Reports menu yet', a, leader=(hp[2] + 40, hp[3] - 14))
            else:
                rp = menu_positions(True)['Reports']
                callout(d, rp[2] + 40, rp[3] + 70, p.get('callout', 'Reload the sheet once'), fade_in(t, rl + 0.7, 0.3),
                        leader=((rp[0] + rp[2]) / 2, rp[3] + 4))
            rcx, rcy = 205, 73
            d.arc([rcx - 13, rcy - 13, rcx + 13, rcy + 13], 40, 330, fill=(75, 85, 99), width=4)
            d.polygon([(rcx + 13, rcy - 14), (rcx + 15, rcy + 1), (rcx + 2, rcy - 5)], fill=(75, 85, 99))
            x, y, pr = cur.at(t)
            cursor(im, x, y, pr)
            return im, cur.clicks()
        items = {'Extensions': ['Add-ons>', 'Macros>', 'Apps Script', 'AppSheet>'],
                 'Reports': ['Build Monday deck']}[top]
        sel = items.index(item) if item in items else 0
        mp = menu_positions(st['reports'])
        tb = mp[top]
        t_open = 0.6 if b['id'] != 'b31' else kt(b, 'Reports', dur, 0.6)
        t_pick = t_open + 1.1
        if b['id'] == 'b31':
            t_pick = kt(b, 'Build Monday deck', dur, t_open + 1.0) + 0.3
        ix, iy = menu_item_xy(mp, top, sel)
        cur = Cursor([(0, 1300, 700, False), (t_open, (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2, True),
                      (t_pick - 0.1, ix, iy, False), (t_pick, ix, iy, True)])
        if t >= t_open and t < t_pick + 0.3:
            st['open'] = (top, items, sel if t > t_pick - 0.5 else -1)
        if b['id'] == 'b50':
            pass
        draw_sheet(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        if p.get('callout'):
            callout(d, tb[2] + 430, tb[1] - 2, p['callout'], fade_in(t, t_pick + 0.2, 0.3), size=26)
        after = p.get('then')
        if after == 'new_tab_transition_to_code_editor' and t > t_pick + 0.4:
            k = ease(prog(t, t_pick + 0.4, 0.5))
            ed = canvas()
            draw_editor(ed, {'files': ['Code.gs'], 'active': 'Code.gs', 'which': 'stub'})
            im = Image.blend(im, ed, k)
        elif after == 'auth_prompt_appears' and t > t_pick + 0.4:
            im, _ = auth_overlay(im, 0, fade_in(t, t_pick + 0.4, 0.4))
        elif after == 'dialog_with_download_chip' and t > t_pick + 0.3:
            k = t - (t_pick + 0.3)
            im = dialog_overlay(im, k, ['Reading the sheet...', 'Building 52 rows into slides...',
                                        'Done: ' + p['download_chip'] + ' is in your Downloads.'],
                                p['download_chip'], timer=p.get('timer_overlay'))
            ck = eout(prog(k, 3.4, 0.5))
            if ck > 0:
                cov = slide_small('week13-1', 768, 432)
                x0c, y0c = 1080, 560 + (1 - ck) * 40
                shadow(im, (x0c, y0c, x0c + 768, y0c + 432), r=8, blur=20, alpha=int(150 * ck))
                im.paste(Image.blend(Image.new('RGB', cov.size, (60, 60, 60)), cov, ck), (int(x0c), int(y0c)))
                dd = ImageDraw.Draw(im, 'RGBA')
                pill(dd, x0c + 384, y0c - 70, 'New cover: week of Dec 14', F('s', 28), WHITE + (int(255 * ck),), NAVY + (int(255 * ck),), anchor='c')
        x, y, pr = cur.at(t)
        cursor(im, x, y, pr)
        return im, cur.clicks()
    if act == 'append_rows':
        st['scroll'] = 38.0
        n = 4
        k = prog(t, 1.0, 2.0)
        rows_shown = int(n * k + 0.999) if k > 0 else 0
        st['extra'] = W13[:rows_shown]
        st['new_alpha'] = 1.0
        st['reports'] = True
        draw_sheet(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        if rows_shown:
            bx = cell_box(50, 0, 38.0)
            callout(d, bx[0] + 1080, bx[1] + 30, p.get('callout', '4 new rows'), fade_in(t, 1.4, 0.3))
        return im, []
    draw_sheet(im, st)
    return im, []


# ------------------------------------------------------------------ dialog and auth over the sheet
def dim(im, a):
    if a <= 0:
        return im
    return Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), 0.45 * a)


def sheet_bg(reports=True):
    im = canvas()
    draw_sheet(im, {'reports': reports})
    return im


def dialog_overlay(im, k, statuses, chip, focus=False, parts=(), timer=None):
    im = dim(im, eout(prog(k, 0, 0.3)))
    d = ImageDraw.Draw(im, 'RGBA')
    a = eout(prog(k, 0, 0.3))
    bx = (W / 2 - 330, 330, W / 2 + 330, 680)
    shadow(im, bx, r=12, blur=22, alpha=int(140 * a))
    d = ImageDraw.Draw(im, 'RGBA')
    rr(d, bx, 12, fill=(255, 255, 255, int(255 * a)))
    text(d, (bx[0] + 36, bx[1] + 52), 'Building your deck', F('s', 30), INK + (int(255 * a),), 'lm')
    text(d, (bx[2] - 40, bx[1] + 52), '×', F('m', 36), MUTED + (int(255 * a),), 'mm')
    n = len(statuses)
    seg = [0.5, 1.6, 2.6]
    idx = 0
    for i, s in enumerate(seg[:n]):
        if k >= s:
            idx = i
    s = statuses[idx]
    for j, (ln, _) in enumerate(wrap(s, F('r', 26), 580)):
        text(d, (bx[0] + 36, bx[1] + 130 + j * 38), ln, F('r', 26), INK + (int(255 * a),), 'lm')
    if idx < n - 1 and k > 0.5:
        for i in range(3):
            ph = (k * 2 + i * 0.33) % 1
            d.ellipse([bx[0] + 40 + i * 26, bx[1] + 250, bx[0] + 54 + i * 26, bx[1] + 264],
                      fill=TEAL + (int(255 * (0.3 + 0.7 * ph)),))
    if k >= seg[min(2, n - 1)]:
        ca = eout(prog(k, seg[min(2, n - 1)], 0.35))
        cb = (60, 960 + (1 - ca) * 40, 60 + tw(F('m', 26), chip) + 120, 1040 + (1 - ca) * 40)
        shadow(im, cb, r=14, blur=14, alpha=int(120 * ca))
        d = ImageDraw.Draw(im, 'RGBA')
        rr(d, cb, 14, fill=(255, 255, 255, int(255 * ca)), outline=(210, 214, 220))
        rr(d, (cb[0] + 18, cb[1] + 18, cb[0] + 62, cb[3] - 18), 8, fill=(196, 67, 30, int(255 * ca)))
        text(d, (cb[0] + 40, (cb[1] + cb[3]) / 2), 'P', F('db', 26), WHITE + (int(255 * ca),), 'mm')
        text(d, (cb[0] + 80, (cb[1] + cb[3]) / 2), chip, F('m', 26), INK + (int(255 * ca),), 'lm')
        if parts:
            x = cb[0] + 80
            for pt in parts:
                i = chip.find(pt)
                if i >= 0:
                    px0 = x + tw(F('m', 26), chip[:i]); px1 = x + tw(F('m', 26), chip[:i + len(pt)])
                    d.line([(px0, cb[3] - 14), (px1, cb[3] - 14)], fill=AMBER, width=5)
    if timer:
        ta = fade_in(k, 0.2, 0.3)
        pill(d, 1700, 120, timer[0].upper() + timer[1:], F('s', 32), NAVY + (int(255 * ta),), AMBER + (int(255 * ta),), anchor='r')
    return im


def dialog(t, dur, p, b):
    im = sheet_bg()
    if p.get('focus') == 'download_chip':
        im = dialog_overlay(im, 10, p.get('status_sequence', ['Done: ' + p['download_chip'] + ' is in your Downloads.'] * 3)[-1:] * 3,
                            p['download_chip'], parts=p.get('highlight_parts', ()) if t > 0.8 else ())
        cb = (60, 960, 60 + tw(F('m', 26), p['download_chip']) + 120, 1040)
        return camera(im, (0, 700, 1300, 1080), zoom_k(t, dur, 0.2, 0.8, out=False)), []
    # time the status lines to the words
    k = t
    seq = p['status_sequence']
    im = dialog_overlay(im, k * (2.6 / max(0.1, kt(b, 'a few seconds later', dur, dur * 0.7))), seq, p['download_chip'])
    return im, []


def auth_overlay(im, step, a, sel=None):
    """step 0: authorization required; 3: choose account; 1: unverified; 2: access with checkboxes (sel = ticked)."""
    im = dim(im, a)
    d = ImageDraw.Draw(im, 'RGBA')
    A_ = int(255 * a)
    BLUE = (26, 115, 232, A_)
    if step == 0:
        bx = (W / 2 - 360, 330, W / 2 + 360, 640)
        shadow(im, bx, r=12, blur=22, alpha=int(140 * a)); d = ImageDraw.Draw(im, 'RGBA')
        rr(d, bx, 12, fill=(255, 255, 255, A_))
        text(d, (bx[0] + 40, bx[1] + 56), 'Authorization required', F('s', 32), INK + (A_,), 'lm')
        for j, ln in enumerate(['A script attached to this document needs', 'your permission to run.']):
            text(d, (bx[0] + 40, bx[1] + 120 + j * 36), ln, F('r', 26), MUTED + (A_,), 'lm')
        rr(d, (bx[2] - 330, bx[3] - 84, bx[2] - 40, bx[3] - 30), 8, fill=BLUE)
        text(d, (bx[2] - 185, bx[3] - 57), 'Review permissions', F('s', 24), WHITE + (A_,), 'mm')
        text(d, (bx[2] - 410, bx[3] - 57), 'Cancel', F('s', 24), BLUE, 'mm')
        return im, (bx[2] - 185, bx[3] - 57)
    bx = (W / 2 - 470, 170, W / 2 + 470, 900)
    shadow(im, bx, r=14, blur=22, alpha=int(140 * a)); d = ImageDraw.Draw(im, 'RGBA')
    rr(d, bx, 14, fill=(255, 255, 255, A_))
    X = bx[0] + 64
    if step == 3:
        text(d, (X, bx[1] + 90), 'Choose an account', F('s', 40), INK + (A_,), 'lm')
        text(d, (X, bx[1] + 145), 'to continue to Untitled project', F('r', 27), MUTED + (A_,), 'lm')
        ry = bx[1] + 230
        d.line([(X, ry), (bx[2] - 64, ry)], fill=(226, 232, 240, A_), width=2)
        d.ellipse([X, ry + 30, X + 56, ry + 86], fill=(45, 212, 191, A_))
        text(d, (X + 28, ry + 58), 'Q', F('s', 28), NAVY + (A_,), 'mm')
        text(d, (X + 84, ry + 58), 'Your Google account', F('m', 28), INK + (A_,), 'lm')
        d.line([(X, ry + 116), (bx[2] - 64, ry + 116)], fill=(226, 232, 240, A_), width=2)
        text(d, (X + 84, ry + 164), 'Use another account', F('r', 26), MUTED + (A_,), 'lm')
        return im, (X + 300, ry + 58)
    if step == 1:
        text(d, (X, bx[1] + 90), "Google hasn't verified this app", F('s', 40), INK + (A_,), 'lm')
        for j, ln in enumerate(['The app is requesting access to sensitive info in your', 'Google Account. Until the developer (your email)',
                                "verifies this app with Google, you shouldn't use it."]):
            text(d, (X, bx[1] + 170 + j * 40), ln, F('r', 27), MUTED + (A_,), 'lm')
        text(d, (X, bx[1] + 330), 'Advanced', F('s', 27), BLUE, 'lm')
        adv = (X + 60, bx[1] + 330)
        go = None
        if sel:
            text(d, (X, bx[1] + 410), 'Go to Untitled project (unsafe)', F('s', 27), BLUE, 'lm')
            d.line([(X, bx[1] + 428), (X + tw(F('s', 27), 'Go to Untitled project (unsafe)'), bx[1] + 428)], fill=BLUE, width=2)
            go = (X + 200, bx[1] + 410)
        rr(d, (bx[2] - 320, bx[3] - 100, bx[2] - 64, bx[3] - 44), 8, fill=BLUE)
        text(d, (bx[2] - 192, bx[3] - 72), 'Back to safety', F('s', 24), WHITE + (A_,), 'mm')
        return im, (adv, go)
    # step 2: what the script may do
    text(d, (X, bx[1] + 80), 'Untitled project wants access to', F('s', 36), INK + (A_,), 'lm')
    text(d, (X, bx[1] + 126), 'your Google Account', F('s', 36), INK + (A_,), 'lm')
    rows = [('Select all', True), ('View and manage spreadsheets that this application', False),
            ('Display and run third-party web content in prompts', False)]
    subs = [None, 'has been installed in', 'and sidebars inside Google applications']
    pos = {}
    for j, (lab, bold) in enumerate(rows):
        y = bx[1] + 220 + j * 120
        on = bool(sel)
        rr(d, (X, y, X + 34, y + 34), 6, fill=(BLUE if on else (255, 255, 255, A_)), outline=(BLUE if on else (120, 126, 136, A_)), width=3)
        if on:
            tick(d, X + 17, y + 17, 24, WHITE + (A_,), 1.0, 4)
        text(d, (X + 60, y + 17), lab, F('s' if bold else 'r', 27), INK + (A_,), 'lm')
        if subs[j]:
            text(d, (X + 60, y + 55), subs[j], F('r', 27), INK + (A_,), 'lm')
        pos[j] = (X + 17, y + 17)
    rr(d, (bx[2] - 260, bx[3] - 100, bx[2] - 64, bx[3] - 44), 8, fill=BLUE)
    text(d, (bx[2] - 162, bx[3] - 72), 'Continue', F('s', 25), WHITE + (A_,), 'mm')
    text(d, (bx[2] - 340, bx[3] - 72), 'Cancel', F('s', 25), BLUE, 'mm')
    return im, (pos[0], (bx[2] - 162, bx[3] - 72))


def auth(t, dur, p, b):
    base = sheet_bg()
    d = None
    if b['id'] == 'b32':
        t_rev = kt(b, 'Click Review', dur, dur * 0.5) + 0.3
        t_acc = kt(b, 'pick your', dur, dur * 0.8) + 0.6
        if t < t_rev + 0.3:
            im, btn = auth_overlay(base, 0, 1.0)
        else:
            im, acc = auth_overlay(base, 3, fade_in(t, t_rev + 0.3, 0.3))
        btn = (W / 2 + 175, 583)
        acc = (W / 2 - 470 + 64 + 300, 170 + 230 + 58)
        cur = Cursor([(0, 1300, 800, False), (t_rev, btn[0], btn[1], True), (t_acc, acc[0], acc[1], True)])
        lab = ['Your script', 'Your account']
        d = ImageDraw.Draw(im, 'RGBA')
        la = fade_in(t, 1.0, 0.4)
        x = 300
        for L in lab:
            bxp = pill(d, x, 955, L, F('s', 30), NAVY + (int(255 * la),), TEAL + (int(255 * la),))
            x = bxp[2] + 24
    elif b['id'] == 'b33':
        t_adv = kt(b, 'Advanced', dur, dur * 0.6) + 0.2
        t_go = kt(b, 'go to the project', dur, dur * 0.85) + 0.3
        im, (adv, go) = auth_overlay(base, 1, fade_in(t, 0, 0.3), sel=t > t_adv + 0.2)
        go = (W / 2 - 470 + 64 + 200, 170 + 410)
        cur = Cursor([(0, 1300, 800, False), (t_adv, adv[0], adv[1], True), (t_go, go[0], go[1], True)])
    else:
        t_sel = kt(b, 'Tick Select all', dur, dur * 0.6) + 0.4
        t_cont = kt(b, 'click Continue', dur, dur * 0.85) + 0.5
        im, (sa, cont) = auth_overlay(base, 2, fade_in(t, 0, 0.3), sel=t > t_sel + 0.05)
        cur = Cursor([(0, 1300, 800, False), (t_sel, sa[0], sa[1], True), (t_cont, cont[0], cont[1], True)])
    d = ImageDraw.Draw(im, 'RGBA')
    if p.get('caption'):
        a = fade_in(t, 0.6, 0.4)
        pill(d, W / 2, 955, p['caption'], F('s', 30), NAVY + (int(255 * a),), AMBER + (int(255 * a),), anchor='c')
    x, y, pr = cur.at(t)
    cursor(im, x, y, pr)
    return im, cur.clicks()


# ------------------------------------------------------------------ chat
def chat_layout():
    return 300, 1440


def chat(t, dur, p, b):
    im = canvas()
    box = draw_chat_frame(im)
    d = ImageDraw.Draw(im, 'RGBA')
    cx0, cx1 = chat_layout()
    f = F('r', 25)
    lh = 37
    msg = p.get('message')
    clicks = []
    if msg in ('user_prompt',):
        # composer holding the prompt
        top = box[1] + 60
        rr(d, (cx0, top, cx1, box[3] - 60), 22, fill=(250, 250, 251), outline=(210, 214, 222), width=2)
        text(d, (cx0 + 30, top + 34), 'Message Claude', F('s', 20), MUTED, 'lm')
        if p.get('badge'):
            pill(d, cx1 - 24, top + 14, p['badge'], F('s', 22), NAVY, AMBER, anchor='r')
        maxc = None
        if p.get('action') == 'type_in':
            maxc = int(len(PROMPT) * ease(prog(t, 0.6, dur - 1.5)))
        spans = []
        sa = 0.0
        act = p.get('action')
        if act == 'highlight':
            spans = [span_of(PROMPT, p['highlight_text'])]
            sa = fade_in(t, 0.5, 0.3)
        elif act == 'highlight_two':
            ts = [kt(b, 'menu', dur, 0.5), kt(b, 'no AI', dur, dur * 0.6)]
            spans = [span_of(PROMPT, s) for i, s in enumerate(p['highlight_texts']) if t >= ts[i]]
            sa = 1.0
        elif act == 'highlight_lines_in_turn':
            keys = ['cover', 'Four headline', 'by region', 'twelve week', 'region table', 'summary']
            idx = sum(1 for k in keys if t >= kt(b, k, dur, 99))
            if idx:
                start = PROMPT.find('Slides, 16:9')
                lines_ = PROMPT[start:].split('\n')
                pos = start + sum(len(l) + 1 for l in lines_[:idx])
                ln = lines_[idx]
                spans = [(pos, pos + len(ln))]
                sa = 1.0
        lines, lboxes = draw_text_block(d, cx0 + 30, top + 70, PROMPT, f, cx1 - cx0 - 60, INK, lh, spans, sa, maxc)
        if p.get('action') == 'type_in' and maxc is not None and maxc < len(PROMPT):
            # caret
            for li, (ln, s0) in enumerate(lines):
                if s0 <= maxc <= s0 + len(ln):
                    x = cx0 + 30 + tw(f, ln[:maxc - s0])
                    d.line([(x + 2, top + 70 + li * lh), (x + 2, top + 70 + li * lh + 30)], fill=INK, width=2)
                    break
        if p.get('side_thumbnails') and act == 'highlight_lines_in_turn':
            keys = ['cover', 'Four headline', 'by region', 'twelve week', 'region table', 'summary']
            for i, n in enumerate(p['side_thumbnails']):
                a = fade_in(t, kt(b, keys[i], dur, 99), 0.3)
                if a > 0:
                    thumb = slide_small(f'final-{n}', 240, 135)
                    y = 150 + i * 145
                    blend = Image.blend(Image.new('RGB', thumb.size, WHITE), thumb, a)
                    im.paste(blend, (1500, y))
                    ImageDraw.Draw(im).rectangle([1500, y, 1740, y + 135], outline=(210, 214, 222), width=2)
        cb = p.get('callout') or None
        if act == 'highlight_two':
            for i, s in enumerate(p['highlight_texts']):
                sp = span_of(PROMPT, s)
                for li, (ln, s0) in enumerate(lines):
                    if s0 <= sp[0] < s0 + len(ln) + 1:
                        callout(d, cx1 + 24, top + 64 + li * lh, p['callouts'][i], fade_in(t, [kt(b, 'menu', dur, 0.5), kt(b, 'no AI', dur, dur * 0.6)][i], 0.3), size=26)
                        break
        elif cb and spans:
            sp = spans[0]
            for li, (ln, s0) in enumerate(lines):
                if s0 <= sp[0] < s0 + len(ln) + 1:
                    callout(d, cx1 + 24, top + 64 + li * lh, cb, fade_in(t, 0.9, 0.3), size=26)
                    break
        if p.get('zoom') and spans and spans[0][1] > 0:
            sp = spans[0]
            ys = [top + 70 + li * lh for li, (ln, s0) in enumerate(lines) if s0 <= sp[1] and s0 + len(ln) >= sp[0]]
            if ys:
                im = camera(im, (cx0 - 30, min(ys) - 200, cx1 + 400, max(ys) + 220), 0.5 * zoom_k(t, dur, 0.4, 0.8, out=False))
        return im, clicks
    if msg == 'claude_reply':
        top = box[1] + 40
        # user bubble (short)
        ub = (cx1 - 760, top, cx1, top + 120)
        rr(d, ub, 20, fill=(240, 242, 245))
        for j, ln in enumerate(['Write a Google Apps Script that builds an editable', 'PowerPoint deck from my Google Sheet. ...']):
            text(d, (ub[0] + 26, ub[1] + 30 + j * 36), ln, F('r', 23), INK, 'lt')
        reply = ("This runs entirely inside your Google account. Code.gs adds the Reports menu and reads the Sales tab; "
                 "DeckBuilder.html builds the slides in your browser with PptxGenJS, so every chart stays a native, editable chart.")
        y = top + 160
        d.ellipse([cx0, y, cx0 + 44, y + 44], fill=(226, 232, 240)); text(d, (cx0 + 22, y + 22), 'C', F('s', 24), INK, 'mm')
        k = prog(t, 0.8, dur * 0.85)
        nchar = int(len(reply) * min(1, k * 3))
        lines, _ = draw_text_block(d, cx0 + 70, y, reply, F('r', 25), cx1 - cx0 - 90, INK, 37, max_chars=nchar)
        y += len(lines) * 37 + 24
        blocks = [('Code.gs', CODE['Code.gs'][8:20]), ('DeckBuilder.html', CODE['DeckBuilder.html'][3:7] + ['  ...'])]
        for bi, (name, src) in enumerate(blocks):
            ba = prog(k, 0.3 + bi * 0.25, 0.2)
            if ba <= 0:
                break
            h = 50 + min(len(src), 12 if bi == 0 else 5) * 28 + 20
            rr(d, (cx0 + 70, y, cx1, y + h), 14, fill=(30, 34, 42))
            text(d, (cx0 + 96, y + 26), name, F('s', 21), (200, 206, 214), 'lm')
            rr(d, (cx1 - 110, y + 10, cx1 - 18, y + 42), 8, outline=(110, 118, 130), width=2)
            text(d, (cx1 - 64, y + 26), 'Copy', F('m', 18), (200, 206, 214), 'mm')
            shown = int(len(src) * clamp(ba * 1.2))
            maxw = cx1 - cx0 - 60
            for li, ln in enumerate(src[:shown][:12]):
                while ln and tw(F('mono', 20), ln) > maxw:
                    ln = ln[:-2]
                text(d, (cx0 + 96, y + 56 + li * 28), ln, F('mono', 20), (220, 226, 232), 'lt')
            y += h + 18
        sa = prog(k, 0.85, 0.15)
        if sa > 0:
            for j, ln in enumerate(['1. In your sheet: Extensions > Apps Script.', '2. Paste Code.gs, add an HTML file named DeckBuilder.',
                                    '3. Save, reload the sheet, then Reports > Build Monday deck.']):
                text(d, (cx0 + 70, y + j * 36), ln, F('r', 24), INK + (int(255 * sa),), 'lt')
        return im, clicks
    if msg == 'user_tweak':
        top = box[1] + 40
        rr(d, (cx1 - 760, top, cx1, top + 90), 20, fill=(240, 242, 245))
        text(d, (cx1 - 734, top + 45), 'Write a Google Apps Script that builds an...', F('r', 23), MUTED, 'lm')
        y = top + 130
        d.ellipse([cx0, y, cx0 + 44, y + 44], fill=(226, 232, 240)); text(d, (cx0 + 22, y + 22), 'C', F('s', 24), INK, 'mm')
        text(d, (cx0 + 70, y + 8), 'Here are your two files. ...', F('r', 25), MUTED, 'lt')
        rr(d, (cx0 + 70, y + 60, cx1, y + 300), 14, fill=(30, 34, 42))
        for li, ln in enumerate(CODE['DeckBuilder.html'][36:42]):
            text(d, (cx0 + 96, y + 84 + li * 34), ln[:80], F('mono', 20), (150, 156, 166), 'lt')
        comp = (cx0, box[3] - 220, cx1, box[3] - 50)
        rr(d, comp, 22, fill=(250, 250, 251), outline=(26, 115, 232), width=2)
        k = ease(prog(t, kt(b, 'Make the return', dur, 2.0), dur * 0.45))
        n = int(len(TWEAK) * k)
        text(d, (comp[0] + 30, comp[1] + 40), TWEAK[:n] + ('|' if n < len(TWEAK) else ''), F('r', 27), INK, 'lt')
        if n >= len(TWEAK):
            pill(d, comp[2] - 30, comp[3] - 64, 'Send', F('s', 22), WHITE, (26, 115, 232), anchor='r')
        im = camera(im, (comp[0] - 40, comp[1] - 300, comp[2] + 40, comp[3] + 40), 0.5 * zoom_k(t, dur, 0.6, 0.9, out=False))
        return im, clicks
    return im, clicks


# ------------------------------------------------------------------ code editor
def parse_lines(s):
    a, _, b_ = str(s).partition('-')
    return int(a), int(b_ or a)


def scroll_for(first, last, n):
    mid = (first + last) / 2
    return clamp(mid - 12, 0, max(0, n - 24))


def code(t, dur, p, b):
    im = canvas()
    fname = p['file']
    act = p.get('action')
    files = ['Code.gs'] + (['DeckBuilder.html'] if fname == 'DeckBuilder.html' and act != 'create_file' else [])
    st = {'files': files, 'active': fname, 'which': 'full'}
    clicks = []
    if act == 'select_all_delete_then_paste':
        t_sel = 0.8
        t_del = 1.4
        t_paste = kt(b, 'paste', dur, dur * 0.6)
        if t < t_del:
            st['which'] = 'stub'
            st['select_all'] = fade_in(t, t_sel, 0.15)
        elif t < t_paste:
            st['which'] = 'empty'
        else:
            st['reveal'] = eout(prog(t, t_paste, 0.7))
        clicks = [t_sel, t_paste]
        if p.get('then_highlight'):
            ln = int(p['then_highlight'])
            th = t_paste + 1.6
            st['hl'] = (ln, ln, fade_in(t, th, 0.3))
        geo = draw_editor(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        if p.get('callout') and t > t_paste + 1.6:
            ln = int(p['then_highlight'])
            y = line_y(0, ln, geo['area'][1])
            callout(d, geo['area'][2] - 30, y + 40, p['callout'], fade_in(t, t_paste + 1.8, 0.3), size=26, anchor='r',
                    leader=(geo['area'][2] - 200, y + 12))
        if t_paste <= t < t_paste + 0.8:
            pill(d, 1180, 104, 'Ctrl+V (Cmd+V)', F('monob', 28), WHITE, (40, 44, 52), anchor='c')
        elif t_sel <= t < t_del + 0.4:
            pill(d, 1180, 104, 'Ctrl+A (Cmd+A), then Delete' if t > t_del - 0.1 else 'Ctrl+A (Cmd+A)', F('monob', 28), WHITE, (40, 44, 52), anchor='c')
        return im, clicks
    if act == 'highlight':
        a_, b2 = parse_lines(p['lines'])
        n = len(CODE[fname])
        sc = scroll_for(a_, b2, n)
        st['scroll'] = sc
        st['hl'] = (a_, b2, fade_in(t, 0.3, 0.3))
        emph = p.get('emphasis_lines') or ([p['emphasis_line']] if p.get('emphasis_line') else [])
        if p.get('then_highlight'):
            ln = int(p['then_highlight'])
            th = kt(b, 'one extra flag', dur, dur * 0.6)
            if t > th:
                st['hl'] = (ln, ln, fade_in(t, th, 0.3))
                st['scroll'] = sc + ease(prog(t, th - 0.3, 0.6)) * (scroll_for(ln, ln, n) - sc)
                st['xscroll'] = 330 * ease(prog(t, th + 0.4, 0.8))
        st['emph'] = emph
        st['emph_a'] = fade_in(t, 0.9, 0.3)
        before = p.get('optional_before_state') and t < kt(b, 'used to assume', dur, 2.0) + 0.6
        geo = draw_editor(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        area = geo['area']
        if before:
            # first version of change(): no lowerIsBetter flag (what Claude wrote before the request)
            old = ['function change(now, before) {', '  const p = (now - before) / before;',
                   "  return { text: pct(p, 1) + ' vs last week', color: p >= 0 ? GOOD : BAD };", '}']
            y0 = line_y(st['scroll'], 30, area[1]) - ED_LH / 2
            d.rectangle([area[0] + 66, y0 - 2, area[2], y0 + ED_LH * 5], fill=(255, 238, 238))
            for i, ln in enumerate(old):
                text(d, (area[0] + 86, y0 + i * ED_LH), ln, F('mono', ED_FS), (120, 40, 40), 'lt')
            pill(d, area[2] - 30, y0 + ED_LH * 4 - 10, 'Before', F('s', 22), WHITE, (192, 57, 43), anchor='r')
        elif p.get('optional_before_state'):
            y0 = line_y(st['scroll'], 30, area[1]) - ED_LH / 2
            pill(d, area[2] - 30, y0 + ED_LH * 4 - 10, 'After', F('s', 22), NAVY, TEAL, anchor='r')
        cl = list((p.get('callouts') or {}).items())
        for j, (ln_s, lab) in enumerate(cl):
            ln = int(ln_s)
            y = line_y(st['scroll'], ln, area[1])
            ca = fade_in(t, kt(b, 'company name' if ln == 10 else 'name of the tab', dur, 1.0), 0.3)
            py = y - 62 - ED_LH if j == 0 else y + ED_LH + 18
            if ca > 0:
                d.line([(area[0] + 1010, y), (area[0] + 1080, py + 20)], fill=AMBER + (int(255 * ca),), width=3)
            callout(d, area[0] + 1080, py, lab, ca, size=26)
        if p.get('callout'):
            ln = emph[0] if emph else a_
            y = line_y(st['scroll'], ln, area[1])
            callout(d, area[2] - 30, y - 70, p['callout'], fade_in(t, 1.2, 0.3), anchor='r')
        inset = p.get('inset')
        if inset:
            ia = fade_in(t, kt(b, 'menu called Reports', dur, 1.5), 0.4)
            if ia > 0:
                bx = (1260, 640, 1780, 900)
                shadow(im, bx, r=14, blur=16, alpha=int(120 * ia))
                d = ImageDraw.Draw(im, 'RGBA')
                rr(d, bx, 14, fill=(255, 255, 255, int(255 * ia)), outline=AMBER + (int(255 * ia),), width=3)
                text(d, (bx[0] + 24, bx[1] + 36), 'In your sheet:', F('m', 22), MUTED + (int(255 * ia),), 'lm')
                x = bx[0] + 24
                for m in ['Extensions', 'Help', 'Reports']:
                    text(d, (x, bx[1] + 90), m, F('s' if m == 'Reports' else 'r', 24), INK + (int(255 * ia),), 'lm')
                    x += tw(F('r', 24), m) + 34
                rr(d, (bx[0] + 220, bx[1] + 120, bx[0] + 500, bx[1] + 180), 8, fill=(232, 240, 254, int(255 * ia)))
                text(d, (bx[0] + 240, bx[1] + 150), 'Build Monday deck', F('r', 24), INK + (int(255 * ia),), 'lm')
        if p.get('zoom'):
            ys = [line_y(st['scroll'], a_, area[1]), line_y(st['scroll'], b2, area[1])]
            im = camera(im, (area[0] - 20, ys[0] - 140, area[2], ys[1] + 140), 0.85 * zoom_k(t, dur, 0.5, 0.9, out=False))
        return im, clicks
    if act == 'create_file':
        t_plus = 0.7
        t_html = kt(b, 'choose', dur, 2.0) + 0.3
        t_name = kt(b, 'name it', dur, 3.0)
        t_enter = kt(b, "Don't type", dur, dur * 0.7)
        st['files'] = ['Code.gs']
        st['active'] = 'Code.gs'
        if t >= t_plus and t < t_html + 0.3:
            st['plus_menu'] = 1 if t > t_html - 0.4 else -1
            st['plus_hot'] = True
        if t >= t_html + 0.3 and t < t_enter:
            typed = 'DeckBuilder'
            n = int(len(typed) * prog(t, t_name, 1.0))
            st['naming'] = typed[:n]
            st['caret'] = int(t * 2) % 2 == 0
        if t >= t_enter:
            st['files'] = ['Code.gs', 'DeckBuilder.html']
            st['active'] = 'DeckBuilder.html'
            st['which'] = 'stub'
        geo = draw_editor(im, st)
        d = ImageDraw.Draw(im, 'RGBA')
        plus = geo['plus']
        mx, my = geo['menu_xy']
        pts = [(0, 900, 600, False), (t_plus, (plus[0] + plus[2]) / 2, (plus[1] + plus[3]) / 2, True),
               (t_html - 0.1, mx + 80, my + 10 + 48 + 24, False), (t_html, mx + 80, my + 10 + 48 + 24, True),
               (t_enter, mx + 80, my + 10 + 48 + 24, True)]
        cur = Cursor(pts)
        if t >= t_html + 0.3:
            nb = geo['rows'].get('__naming') or geo['rows'].get('DeckBuilder.html')
            if nb:
                callout(d, WIN[0] + 700, nb[1] + 60, p['callout'], fade_in(t, t_name + 0.4, 0.3), size=26,
                        leader=(nb[2] - 6, (nb[1] + nb[3]) / 2))
        if t >= t_enter:
            pill(d, 1180, 104, 'Enter', F('monob', 28), WHITE, (40, 44, 52), anchor='c') if t < t_enter + 0.8 else None
        x, y, pr = cur.at(t)
        cursor(im, x, y, pr)
        return im, cur.clicks()
    if act == 'save':
        t_save = 0.8
        st['saved'] = fade_in(t, t_save + 0.2, 0.2) * (1 - fade_in(t, t_save + 2.2, 0.3))
        st['save_hot'] = t > t_save - 0.3
        geo = draw_editor(im, st)
        sv = geo['save']
        cur = Cursor([(0, 1400, 700, False), (t_save, (sv[0] + sv[2]) / 2, (sv[1] + sv[3]) / 2, True)])
        x, y, pr = cur.at(t)
        cursor(im, x, y, pr)
        d = ImageDraw.Draw(im, 'RGBA')
        callout(d, 820, WIN[1] + 52, 'Two files: Code.gs + DeckBuilder.html', fade_in(t, 1.6, 0.3), size=24)
        return im, cur.clicks()
    draw_editor(im, st)
    return im, clicks


KINDS = {'title_card': title_card, 'deck_flip': deck_flip, 'deck_slide': deck_slide, 'edit_data': edit_data,
         'diagram': diagram, 'compare': compare, 'checklist': checklist, 'cta': cta, 'sheet': sheet, 'dialog': dialog,
         'auth': auth, 'chat': chat, 'code': code}
