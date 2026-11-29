"""Vertical Shorts cover for a Stories Of Kabir film, drawn with the film's own pen engine and figures,
so Kabir is the same Kabir as in the video. Usage: python3 kabir_cover.py <film source dir> <out png>"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, SRC)
import ink
from ink import Sketch, darkness, compose, seg, quad, bez, W, H
import figs as F, figs2 as G, detail as D

ink.BOIL = None
BIG = 99.0                                   # draw every stroke fully

def strokes(sk):
    return [(P, w, a, 0.0, 0.01) for P, w, a, _t, _d in sk.strokes]

# ---- far layer (camera 1.0): the film's hook scene - Kashi's temple behind him, the road, the sign for Maghar, a donkey
import math
far = Sketch(seed=11, speed=2600)
GY = 1500
F.ground(far, 100, 980, GY)
for x in range(130, 960, 70):
    far.add(seg((x, GY + 30), (x + 34, GY + 30)), w=2.2, a=0.7, double=False)
F.temple(far, 165, GY, 0.8)
GLOW = (165, GY - 185)
for k in range(5):
    ang = math.radians(230 + k * 20)
    p = np.array(GLOW) + 82 * np.array([math.cos(ang), math.sin(ang)])
    q = np.array(GLOW) + 122 * np.array([math.cos(ang), math.sin(ang)])
    far.add(seg(p, q), w=2.0, a=0.6, double=False)
from ink import poly
SB = int(os.environ.get("SB", "1060"))        # sign board top
PX = float(os.environ.get("PX", "660")); BL = float(os.environ.get("BL", "650")); BR = float(os.environ.get("BR", "880"))
far.add(seg((PX, GY), (PX - 4, SB + 90)), w=3.6)
far.add(poly((BL, SB), (BR, SB), (BR + 45, SB + 45), (BR, SB + 90), (BL, SB + 90), (BL, SB)), w=3.2)
DX = float(os.environ.get("DX", "855")); DS = float(os.environ.get("DS", "0.6"))
G.donkey(far, DX, GY, DS)
for P, w, a in G.ear_pts(DX, GY, DS, 0.0):
    far.add(P, w=w, a=a, double=False)
D.shadow(far, DX, GY, 70 * DS / 0.6)
D.thorn_bush(far, 640, GY, 0.5)
from ink import ell
# his footsteps on the road, from Kashi's temple to where he stands: he has walked away from heaven
KX = float(os.environ.get("KX", "385"))
for j, x in enumerate(range(238, int(KX - 80), 24)):
    far.add(ell(x, GY + 14 + (j % 2) * 10, 9, 4.5), w=2.4, a=0.85, double=False)
D.tufts(far, [(320, GY), (620, GY), (720, GY)])
D.stones(far, [(600, GY + 50, 10), (300, GY + 54, 8)])
D.birds(far, [(560, 760, 0.8), (620, 790, 0.6)])
D.shadow(far, KX, GY, 120)
dk_far = darkness(strokes(far), BIG, (1.0, W / 2, H / 2))

# ---- Kabir: the film's walking Kabir in profile (kabir_walk, as in the hook and the road scene), nearer the camera,
# mid-stride toward the Maghar sign with his back to Kashi
kb = Sketch(seed=77, speed=2600)
G.kabir_walk(kb, 420, 1430, 1.45, f=1, stride=float(os.environ.get("STRIDE", "0.8")))
z = float(os.environ.get("Z", "1.35"))
cx = 420 - (KX - W / 2) / z
cy = 1430 - (GY - H / 2) / z
dk_k = darkness(strokes(kb), BIG, (z, cx, cy))
dk = np.maximum(dk_far, dk_k)
# ---- title, written in the film's title face (FreeSerif Bold), ink on paper
FONT = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"
tl = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(tl)
lines = [("He walked away", 112), ("from heaven.", 128)]
y = 235
for txt, sz in lines:
    f = ImageFont.truetype(FONT, sz)
    bw = d.textlength(txt, font=f)
    d.text(((W - bw) / 2, y), txt, font=f, fill=255)
    y += int(sz * 1.12)
title = np.asarray(tl, np.float32) / 255
img = compose(np.maximum(dk, 0))
arr = np.asarray(img).astype(np.float32)
# title colours: ink, with "heaven." in saffron (the cover's one accent)
INK = np.array([44, 38, 33.0]); SAF = np.array([176, 78, 20.0])
col = np.zeros_like(arr) + INK
f2 = ImageFont.truetype(FONT, 128)
w2 = d.textlength("from heaven.", font=f2); wf = d.textlength("from ", font=f2)
x0 = (W - w2) / 2 + wf
yy0 = 235 + int(112 * 1.12)
col[yy0 - 10:yy0 + 170, int(x0) - 4:int((W + w2) / 2) + 10] = SAF
# soft paper halo behind title so hatching never crosses it
halo = np.asarray(tl.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
P, _G = ink.paper()
arr = arr * (1 - halo[..., None] * 0.85) + P * halo[..., None] * 0.85
a = title[..., None]
arr = arr * (1 - a) + col * a
# brand line, small, in the film's italic
fi = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", 44)
out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
dd = ImageDraw.Draw(out)
bt = "Stories Of Kabir"
bw = dd.textlength(bt, font=fi)
dd.text(((W - bw) / 2, 520), bt, font=fi, fill=(90, 70, 52))
fs = ImageFont.truetype(FONT, 46)
mw = dd.textlength("MAGHAR", font=fs)
dd.text(((BL + BR) / 2 - mw / 2, SB + 20), "MAGHAR", font=fs, fill=(44, 38, 33))
out.save(OUT)
out.convert("RGB").save(OUT.replace(".png", ".jpg"), quality=92)
print("ok", z, cx, cy)
