"""The fake-but-faithful app screens: spreadsheet, chat, code editor, presentation app."""
import json, os, functools
from PIL import Image, ImageDraw, ImageFilter
from pygments import lex
from pygments.lexers import JavascriptLexer, HtmlLexer
from pygments.token import Token
from core import *

WIN = (80, 50, 1840, 1030)

# ---------------------------------------------------------------- spreadsheet
ROWS = json.load(open(os.path.join(A, 'rows.json')))
W13 = json.load(open(os.path.join(A, 'week13.json')))
HEAD = ['Week', 'Region', 'Revenue', 'Orders', 'Returns', 'Target']
COLW = [200, 150, 170, 140, 140, 150, 200, 200]
MENUS = ['File', 'Edit', 'View', 'Insert', 'Format', 'Data', 'Tools', 'Extensions', 'Help']
SHEET_TITLE = 'Quillmoor Outfitters - weekly sales'
GRID_TOP, ROW_H, NUM_W = 286, 40, 62


def us_date(iso):
    return f"{int(iso[5:7])}/{int(iso[8:10])}/{iso[:4]}"


def fmt_row(r):
    return [us_date(r['week']), r['region'], f"{r['revenue']:,}", f"{r['orders']:,}", f"{r['returns']:,}", f"{r['target']:,}"]


def menu_positions(reports):
    x0, y = WIN[0] + 24, 160
    f = F('r', 21)
    out = {}
    names = MENUS + (['Reports'] if reports else [])
    for n in names:
        w = tw(f, n)
        out[n] = (x0 - 10, y, x0 + w + 10, y + 34)
        x0 += w + 26
    return out


def col_x(c):
    return WIN[0] + NUM_W + sum(COLW[:c])


def cell_box(r, c, scroll=0.0):
    """r: sheet row number (1 = header)."""
    y = GRID_TOP + 30 + (r - 1 - scroll) * ROW_H
    return (col_x(c), y, col_x(c) + COLW[c], y + ROW_H)


def draw_sheet(im, st):
    d = ImageDraw.Draw(im, 'RGBA')
    box = app_window(im, WIN, 'docs.google.com  ·  ' + SHEET_TITLE if st.get('url') else SHEET_TITLE)
    x0, y0, x1, y1 = box
    # title row
    rr(d, (x0 + 24, y0 + 14, x0 + 56, y0 + 50), 6, fill=(33, 163, 102))
    for i in range(3):
        d.line([(x0 + 30, y0 + 24 + i * 9), (x0 + 50, y0 + 24 + i * 9)], fill=WHITE, width=2)
    text(d, (x0 + 72, y0 + 32), st.get('title', SHEET_TITLE), F('m', 25), INK, 'lm')
    if st.get('badge'):
        pill(d, x1 - 24, y0 + 14, st['badge'], F('s', 20), NAVY, AMBER, anchor='r')
    # menu bar
    mp = menu_positions(st.get('reports'))
    for n, b in mp.items():
        if st.get('open') and st['open'][0] == n:
            rr(d, b, 6, fill=(225, 232, 241))
        col = INK
        if n == 'Reports' and st.get('reports_pulse', 0) > 0:
            a = st['reports_pulse']
            rr(d, (b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4), 8, outline=AMBER + (int(255 * a),), width=4)
        text(d, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), n, F('r', 21), col, 'mm')
    # toolbar
    rr(d, (x0 + 18, y0 + 102, x1 - 18, y0 + 146), 22, fill=(237, 242, 250))
    gx = x0 + 44
    for w in [22, 22, 22, 0, 60, 0, 22, 22, 0, 90, 0, 22, 22, 22, 22, 0, 22, 22]:
        if w == 0:
            d.line([(gx, y0 + 112), (gx, y0 + 136)], fill=(200, 208, 220), width=2); gx += 18; continue
        rr(d, (gx, y0 + 116, gx + w, y0 + 132), 4, fill=(176, 186, 200)); gx += w + 18
    # formula bar
    d.line([(x0, y0 + 156), (x1, y0 + 156)], fill=RULE, width=2)
    text(d, (x0 + 24, y0 + 176), st.get('cell', 'A1'), F('m', 19), MUTED, 'lm')
    d.line([(x0 + 110, y0 + 162), (x0 + 110, y0 + 190)], fill=RULE, width=2)
    text(d, (x0 + 126, y0 + 176), 'fx', F('m', 19), (160, 168, 180), 'lm')
    text(d, (x0 + 170, y0 + 176), st.get('fx', 'Week'), F('r', 20), INK, 'lm')
    d.line([(x0, y0 + 196), (x1, y0 + 196)], fill=RULE, width=2)
    # grid
    gy0 = GRID_TOP
    scroll = st.get('scroll', 0.0)
    d.rectangle([x0, gy0, x1, gy0 + 30], fill=(248, 249, 250))
    data = [HEAD] + [fmt_row(r) for r in ROWS] + [fmt_row(r) for r in st.get('extra', [])]
    clip_top, clip_bot = gy0 + 30, y1 - 62
    sub = Image.new('RGB', (x1 - x0, clip_bot - clip_top), WHITE)
    sd = ImageDraw.Draw(sub, 'RGBA')
    first = int(scroll)
    for i in range(first, min(len(data), first + 24)):
        y = (i - scroll) * ROW_H
        rnum = i + 1
        if i == 0:
            sd.rectangle([NUM_W, y, sum(COLW[:6]) + NUM_W, y + ROW_H], fill=QGREEN)
        new = st.get('new_alpha') if i > len(ROWS) else None
        if new is not None:
            sd.rectangle([NUM_W, y, sum(COLW[:6]) + NUM_W, y + ROW_H], fill=(255, 244, 214, int(255 * new)))
        sd.rectangle([0, y, NUM_W, y + ROW_H], fill=(248, 249, 250))
        sd.text((NUM_W / 2, y + ROW_H / 2), str(rnum), font=F('r', 18), fill=MUTED, anchor='mm')
        for c, v in enumerate(data[i]):
            cx = NUM_W + sum(COLW[:c])
            f = F('b' if i == 0 else 'r', 21)
            colr = WHITE if i == 0 else INK
            if new is not None:
                colr = INK + (int(255 * new),)
            if (c >= 2 or c == 0) and i > 0:
                sd.text((cx + COLW[c] - 12, y + ROW_H / 2), v, font=f, fill=colr, anchor='rm')
            else:
                sd.text((cx + 12, y + ROW_H / 2), v, font=f, fill=colr, anchor='lm')
        sd.line([(0, y + ROW_H), (x1 - x0, y + ROW_H)], fill=(228, 232, 238), width=1)
    if scroll > 0:  # frozen header row
        sd.rectangle([0, 0, sub.size[0], ROW_H], fill=WHITE)
        sd.rectangle([NUM_W, 0, sum(COLW[:6]) + NUM_W, ROW_H], fill=QGREEN)
        sd.rectangle([0, 0, NUM_W, ROW_H], fill=(248, 249, 250))
        sd.text((NUM_W / 2, ROW_H / 2), '1', font=F('r', 18), fill=MUTED, anchor='mm')
        for c, v in enumerate(HEAD):
            sd.text((NUM_W + sum(COLW[:c]) + 12, ROW_H / 2), v, font=F('b', 21), fill=WHITE, anchor='lm')
        sd.line([(0, ROW_H), (sub.size[0], ROW_H)], fill=(160, 170, 182), width=3)
    for c in range(len(COLW) + 1):
        cx = NUM_W + sum(COLW[:c])
        sd.line([(cx, 0), (cx, sub.size[1])], fill=(228, 232, 238), width=1)
    sd.line([(NUM_W, 0), (NUM_W, sub.size[1])], fill=(200, 206, 214), width=2)
    # highlights inside grid
    for hb in st.get('hl', []):
        kind, idx, a = hb
        if a <= 0:
            continue
        if kind == 'col':
            bx = (NUM_W + sum(COLW[:idx]), 0, NUM_W + sum(COLW[:idx + 1]), sub.size[1])
            sd.rectangle(bx, fill=(255, 181, 71, int(60 * a)))
            sd.rectangle(bx, outline=(255, 181, 71, int(255 * a)), width=4)
        elif kind == 'row':
            y = (idx - 1 - scroll) * ROW_H
            bx = (NUM_W, y, NUM_W + sum(COLW[:6]), y + ROW_H)
            sd.rectangle(bx, fill=(255, 181, 71, int(55 * a)))
            sd.rectangle(bx, outline=(255, 181, 71, int(255 * a)), width=4)
    im.paste(sub, (x0, clip_top))
    # column letters
    for c in range(len(COLW)):
        cx = x0 + NUM_W + sum(COLW[:c])
        text(d, (cx + COLW[c] / 2, gy0 + 15), 'ABCDEFGH'[c], F('m', 17), MUTED, 'mm')
    d.line([(x0, gy0 + 30), (x1, gy0 + 30)], fill=(200, 206, 214), width=2)
    # tabs
    d.rectangle([x0, y1 - 62, x1, y1 - 14], fill=(248, 249, 250))
    d.line([(x0, y1 - 62), (x1, y1 - 62)], fill=RULE, width=2)
    text(d, (x0 + 34, y1 - 38), '+', F('m', 30), MUTED, 'mm')
    tb = (x0 + 70, y1 - 58, x0 + 190, y1 - 16)
    rr(d, tb, 8, fill=(225, 240, 232))
    text(d, ((tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2), 'Sales', F('s', 21), (24, 110, 70), 'mm')
    if st.get('tab_hl', 0) > 0:
        hl_box(d, tb, st['tab_hl'], pad=6)
    # open menu
    if st.get('open'):
        name, items, sel = st['open']
        b = mp.get(name)
        if b:
            mw = 380
            mx, my = b[0], b[3] + 6
            mh = 18 + 48 * len(items)
            shadow(im, (mx, my, mx + mw, my + mh), r=10, blur=14, alpha=80, off=(0, 6))
            d = ImageDraw.Draw(im, 'RGBA')
            rr(d, (mx, my, mx + mw, my + mh), 10, fill=WHITE, outline=(220, 225, 232))
            for i, it in enumerate(items):
                iy = my + 9 + i * 48
                if i == sel:
                    d.rectangle([mx + 1, iy, mx + mw - 1, iy + 48], fill=(232, 240, 254))
                text(d, (mx + 24, iy + 24), it.rstrip('>'), F('r', 21), INK, 'lm')
                if it.endswith('>'):
                    text(d, (mx + mw - 24, iy + 24), '›', F('m', 24), MUTED, 'mm')
    return mp


def menu_item_xy(mp, name, i):
    b = mp[name]
    return b[0] + 150, b[3] + 6 + 9 + i * 48 + 24


# ---------------------------------------------------------------- chat
PROMPT = open(os.path.join(A, 'prompt.txt')).read().strip()
TWEAK = 'Make the return rate tile red when it goes up, because lower is better.'


def draw_chat_frame(im, title='Claude'):
    d = ImageDraw.Draw(im, 'RGBA')
    box = app_window(im, WIN, 'Claude')
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x0 + 70, y1 - 14], fill=(244, 245, 247))
    for i in range(4):
        rr(d, (x0 + 21, y0 + 30 + i * 60, x0 + 49, y0 + 58 + i * 60), 8, fill=(214, 219, 226))
    return box


def draw_text_block(d, x, y, s, font, width, fill, lh, spans=(), span_a=1.0, max_chars=None):
    """Draw wrapped text; highlight char spans [(start,end)] with amber. Returns (lines, line_boxes)."""
    lines = wrap(s, font, width)
    boxes = []
    shown = len(s) if max_chars is None else max_chars
    for li, (ln, st0) in enumerate(lines):
        yy = y + li * lh
        for (a, b) in spans:
            lo, hi = max(a, st0), min(b, st0 + len(ln))
            if lo < hi and span_a > 0:
                px0 = x + tw(font, ln[:lo - st0])
                px1 = x + tw(font, ln[:hi - st0])
                d.rounded_rectangle([px0 - 6, yy - 4, px1 + 6, yy + lh - 6], radius=6,
                                    fill=(255, 181, 71, int(110 * span_a)))
        vis = ln
        if st0 >= shown:
            vis = ''
        elif st0 + len(ln) > shown:
            vis = ln[:shown - st0]
        if vis:
            d.text((x, yy), vis, font=font, fill=fill)
        boxes.append((x, yy, x + tw(font, ln), yy + lh))
    return lines, boxes


def span_of(s, sub):
    i = s.find(sub)
    if i < 0:
        i = s.lower().find(sub.lower()[:30])
        return (i, i + len(sub)) if i >= 0 else (0, 0)
    return (i, i + len(sub))


# ---------------------------------------------------------------- code editor
CODE = {'Code.gs': open(os.path.join(A, 'Code.gs')).read().rstrip('\n').split('\n'),
        'DeckBuilder.html': open(os.path.join(A, 'DeckBuilder.html')).read().rstrip('\n').split('\n')}
HTML_STUB = ['<!DOCTYPE html>', '<html>', '  <head>', '    <base target="_top">', '  </head>', '  <body>', '', '  </body>',
             '</html>']
GS_STUB = ['function myFunction() {', '  ', '}']
TOKC = {Token.Keyword: (167, 29, 93), Token.Keyword.Declaration: (167, 29, 93), Token.Name.Function: (111, 66, 193),
        Token.Name.Other: (36, 41, 47), Token.Literal.String: (3, 106, 7), Token.Literal.Number: (9, 105, 218),
        Token.Comment: (110, 119, 129), Token.Name.Tag: (34, 134, 58), Token.Name.Attribute: (111, 66, 193),
        Token.Name.Builtin: (9, 105, 218), Token.Operator: (36, 41, 47), Token.Punctuation: (36, 41, 47)}


def tok_color(tt):
    while tt not in TOKC and tt.parent is not None:
        tt = tt.parent
    return TOKC.get(tt, (36, 41, 47))


@functools.lru_cache(maxsize=None)
def colored_lines(fname, which='full'):
    lines = CODE[fname] if which == 'full' else (HTML_STUB if fname.endswith('html') else GS_STUB)
    lexer = HtmlLexer() if fname.endswith('html') else JavascriptLexer()
    out, cur = [], []
    for tt, v in lex('\n'.join(lines) + '\n', lexer):
        parts = v.split('\n')
        for j, part in enumerate(parts):
            if part:
                cur.append((part, tok_color(tt)))
            if j < len(parts) - 1:
                out.append(cur); cur = []
    return out


ED_LH, ED_FS = 34, 22
ED_TOP = WIN[1] + 46 + 70


def draw_editor(im, st):
    """st: files (list), active, which ('full'/'stub'/'empty'), scroll (line), reveal (0..1 lines shown),
    hl (first,last,alpha), emph (line list), select_all (alpha), plus_menu (sel or None), naming (text),
    saved (alpha), dirty."""
    d = ImageDraw.Draw(im, 'RGBA')
    box = app_window(im, WIN, 'script.google.com  ·  Apps Script')
    x0, y0, x1, y1 = box
    # top bar
    d.rectangle([x0, y0, x1, y0 + 70], fill=WHITE)
    text(d, (x0 + 24, y0 + 35), 'Apps Script', F('s', 24), (26, 115, 232), 'lm')
    text(d, (x0 + 190, y0 + 35), 'Untitled project', F('m', 24), INK, 'lm')
    d.line([(x0, y0 + 70), (x1, y0 + 70)], fill=RULE, width=2)
    # files panel
    fx1 = x0 + 290
    d.rectangle([x0, y0 + 72, fx1, y1 - 14], fill=(248, 249, 251))
    d.line([(fx1, y0 + 72), (fx1, y1 - 14)], fill=RULE, width=2)
    text(d, (x0 + 24, y0 + 108), 'Files', F('s', 22), INK, 'lm')
    plus = (fx1 - 58, y0 + 90, fx1 - 20, y0 + 126)
    rr(d, plus, 8, fill=(232, 240, 254) if st.get('plus_hot') else None)
    text(d, ((plus[0] + plus[2]) / 2, (plus[1] + plus[3]) / 2 - 2), '+', F('m', 32), (26, 115, 232), 'mm')
    fy = y0 + 150
    rows = {}
    for f in st['files']:
        b = (x0 + 12, fy, fx1 - 12, fy + 46)
        if f == st['active']:
            rr(d, b, 8, fill=(232, 240, 254))
        text(d, (x0 + 30, fy + 23), f, F('m' if f == st['active'] else 'r', 21), INK, 'lm')
        rows[f] = b
        fy += 52
    if st.get('naming') is not None:
        b = (x0 + 12, fy, fx1 - 12, fy + 46)
        rr(d, b, 6, fill=WHITE, outline=(26, 115, 232), width=2)
        text(d, (x0 + 26, fy + 23), st['naming'] + ('|' if st.get('caret', True) else ''), F('r', 21), INK, 'lm')
        text(d, (fx1 - 24, fy + 23), '.html', F('r', 19), MUTED, 'rm')
        rows['__naming'] = b
    # tabs + toolbar inside editor
    ex0 = fx1 + 2
    d.rectangle([ex0, y0 + 72, x1, y0 + 124], fill=WHITE)
    tx = ex0 + 20
    for f in st['files']:
        w = tw(F('m', 20), f) + 40
        tb = (tx, y0 + 80, tx + w, y0 + 122)
        if f == st['active']:
            d.rectangle([tb[0], tb[3] - 4, tb[2], tb[3]], fill=(26, 115, 232))
        text(d, ((tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2), f, F('m', 20), INK if f == st['active'] else MUTED, 'mm')
        tx += w + 10
    # save / run buttons
    save = (x1 - 330, y0 + 82, x1 - 282, y0 + 118)
    rr(d, save, 8, fill=(232, 240, 254) if st.get('save_hot') else None)
    d.rectangle([save[0] + 13, save[1] + 9, save[2] - 13, save[3] - 9], outline=(60, 64, 67), width=3)
    d.rectangle([save[0] + 18, save[1] + 9, save[2] - 18, save[1] + 16], fill=(60, 64, 67))
    rr(d, (x1 - 266, y0 + 82, x1 - 166, y0 + 118), 8, outline=(200, 206, 214), width=2)
    text(d, (x1 - 216, y0 + 100), '▶ Run', F('m', 19), (60, 64, 67), 'mm')
    rr(d, (x1 - 154, y0 + 82, x1 - 34, y0 + 118), 8, outline=(200, 206, 214), width=2)
    text(d, (x1 - 94, y0 + 100), 'Debug', F('m', 19), (60, 64, 67), 'mm')
    d.line([(ex0, y0 + 124), (x1, y0 + 124)], fill=RULE, width=2)
    # code area
    top = y0 + 136
    area = (ex0, top, x1, y1 - 14)
    which = st.get('which', 'full')
    lines = [] if which == 'empty' else colored_lines(st['active'], which)
    n = len(lines)
    shown = n if st.get('reveal') is None else int(n * st['reveal'])
    scroll = st.get('scroll', 0.0)
    sub = Image.new('RGB', (area[2] - area[0], area[3] - area[1]), WHITE)
    sd = ImageDraw.Draw(sub, 'RGBA')
    f = F('mono', ED_FS)
    hl = st.get('hl')
    if st.get('select_all', 0) > 0:
        sd.rectangle([70, 0, sub.size[0], ED_LH * n], fill=(173, 214, 255, int(200 * st['select_all'])))
    first = max(0, int(scroll))
    for i in range(first, min(n, first + 30)):
        y = (i - scroll) * ED_LH + 8
        ln = i + 1
        if hl and hl[0] <= ln <= hl[1] and hl[2] > 0:
            sd.rectangle([66, y - 2, sub.size[0], y + ED_LH - 2], fill=(255, 181, 71, int(55 * hl[2])))
        if ln in st.get('emph', []) and st.get('emph_a', 0) > 0:
            sd.rectangle([66, y - 2, sub.size[0], y + ED_LH - 2], fill=(255, 181, 71, int(90 * st['emph_a'])))
            sd.rectangle([66, y - 2, 72, y + ED_LH - 2], fill=AMBER)
        if i >= shown:
            sd.rectangle([0, y - 2, 64, y + ED_LH - 2], fill=WHITE)
            sd.text((54, y + ED_LH / 2 - 2), str(ln), font=F('mono', 18), fill=(150, 156, 166), anchor='rm')
            continue
        x = 86 - st.get('xscroll', 0)
        for part, colr in lines[i]:
            sd.text((x, y), part, font=f, fill=colr)
            x += f.getlength(part)
        sd.rectangle([0, y - 2, 64, y + ED_LH - 2], fill=WHITE)
        sd.text((54, y + ED_LH / 2 - 2), str(ln), font=F('mono', 18), fill=(150, 156, 166), anchor='rm')
    if hl and hl[2] > 0:
        a0 = (hl[0] - 1 - scroll) * ED_LH + 8
        a1 = (hl[1] - scroll) * ED_LH + 8
        sd.rectangle([66, a0 - 2, 72, a1 - 2], fill=AMBER + (int(255 * hl[2]),))
    im.paste(sub, (area[0], area[1]))
    d = ImageDraw.Draw(im, 'RGBA')
    if st.get('saved', 0) > 0:
        a = st['saved']
        pill(d, (ex0 + x1) / 2, y1 - 90, 'Saved', F('s', 22), WHITE + (int(255 * a),), (40, 44, 52, int(230 * a)), anchor='c')
    if st.get('plus_menu') is not None:
        mx, my = plus[0], plus[3] + 6
        items = ['Script', 'HTML']
        shadow(im, (mx, my, mx + 220, my + 116), r=10, blur=12, alpha=80, off=(0, 6))
        d = ImageDraw.Draw(im, 'RGBA')
        rr(d, (mx, my, mx + 220, my + 116), 10, fill=WHITE, outline=(220, 225, 232))
        for i, it in enumerate(items):
            iy = my + 10 + i * 48
            if i == st['plus_menu']:
                d.rectangle([mx + 1, iy, mx + 219, iy + 48], fill=(232, 240, 254))
            text(d, (mx + 24, iy + 24), it, F('r', 21), INK, 'lm')
    return {'plus': plus, 'save': save, 'rows': rows, 'area': area, 'menu_xy': (plus[0], plus[3] + 6)}


def line_y(st_scroll, line, area_top):
    return area_top + (line - 1 - st_scroll) * ED_LH + 8 + ED_LH / 2


# ---------------------------------------------------------------- presentation app
PPT_NAME = 'Quillmoor_Outfitters_Weekly_2026-12-07.pptx'
SL_BOX = (WIN[0] + 300, WIN[1] + 46 + 92, 0, 0)
SL_W = 1440
SL_H = SL_W * 1080 // 1920
SL_X = WIN[0] + 290 + (WIN[2] - WIN[0] - 290 - SL_W) // 2
SL_Y = WIN[1] + 46 + 70 + (WIN[3] - WIN[1] - 46 - 70 - SL_H) // 2


def s2p(x, y):
    """Slide-image pixel (1920x1080) to screen."""
    return SL_X + x * SL_W / 1920, SL_Y + y * SL_H / 1080


def s2box(b):
    a = s2p(b[0], b[1]); c = s2p(b[2], b[3])
    return (a[0], a[1], c[0], c[1])


@functools.lru_cache(maxsize=None)
def slide_small(name, w, h):
    return slide(name).resize((w, h), Image.LANCZOS)


def draw_ppt(im, st):
    d = ImageDraw.Draw(im, 'RGBA')
    box = app_window(im, WIN, st.get('file', PPT_NAME))
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y0 + 70], fill=(250, 250, 251))
    for i, n in enumerate(['File', 'Home', 'Insert', 'Design', 'Transitions', 'Slide Show', 'View']):
        text(d, (x0 + 30 + i * 120, y0 + 35), n, F('r', 21), INK, 'lm')
    d.line([(x0, y0 + 70), (x1, y0 + 70)], fill=RULE, width=2)
    d.rectangle([x0, y0 + 72, x0 + 290, y1 - 14], fill=(243, 244, 246))
    cur = st.get('cur', 1)
    names = st.get('names', {})
    for i in range(1, 7):
        ty = y0 + 92 + (i - 1) * 132
        tb = (x0 + 56, ty, x0 + 56 + 208, ty + 117)
        if i == cur:
            rr(d, (tb[0] - 6, tb[1] - 6, tb[2] + 6, tb[3] + 6), 6, outline=(196, 67, 30), width=4)
        im.paste(slide_small(names.get(i, f'final-{i}'), 208, 117), (tb[0], tb[1]))
        text(d, (x0 + 34, ty + 10), str(i), F('m', 19), MUTED, 'mm')
    d.rectangle([x0 + 292, y0 + 72, x1, y1 - 14], fill=(228, 230, 234))
    main = st.get('img') or slide_small(names.get(cur, f'final-{cur}'), SL_W, SL_H)
    shadow(im, (SL_X, SL_Y, SL_X + SL_W, SL_Y + SL_H), r=2, blur=10, alpha=60, off=(0, 4))
    im.paste(main, (SL_X, SL_Y))
    return box
