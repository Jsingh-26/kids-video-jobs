#!/usr/bin/env python3
"""P3 (snout pop + Pico's take) = P2's ball and legs + Bola's head cut from the round-3 armadillo + Pico from the take edit."""
import sys, numpy as np
from PIL import Image
wd = sys.argv[1]
p2 = np.asarray(Image.open(f'{wd}/p2.png')).copy()
arm = np.asarray(Image.open(f'{wd}/r3arm.png'))
pk = np.asarray(Image.open(f'{wd}/p3pico.png'))
H, W = p2.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
def circ(cx, cy, r): return (xx - cx) ** 2 + (yy - cy) ** 2 <= r ** 2
# head from the round-3 armadillo (shell centre ~ (730, 580), r ~ 162)
a = arm[..., 3] > 0
b = arm[..., 2].astype(int)
head = a & (xx > 785) & (yy < 700) & ((~circ(730, 580, 158)) | ((b > 110) & (yy < 560)))
head_rgba = arm.copy(); head_rgba[..., 3] = np.where(head, arm[..., 3], 0)
# Pico from the take edit: everything above the ball circle, plus non-orange pixels on the ball's top (feet, tail)
ball = circ(731, 597, 166)
r, g, bb = pk[..., 0].astype(int), pk[..., 1].astype(int), pk[..., 2].astype(int)
orange = (r > 150) & (g > 70) & (g < 175) & (bb < 110)
pico = (pk[..., 3] > 0) & (yy < 640) & ((~ball) | (~orange & (yy < 520)))
pico_rgba = pk.copy(); pico_rgba[..., 3] = np.where(pico, pk[..., 3], 0)
# ball + legs from p2 (drop p2's Pico)
p2pico = (p2[..., 3] > 0) & (yy < 640) & ((~ball) | (yy < 470))
body = p2.copy(); body[..., 3] = np.where(p2pico & ~ball, 0, p2[..., 3])
out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
out.alpha_composite(Image.fromarray(head_rgba, 'RGBA'), dest=(0, 17))   # head first: it comes out from inside the shell
out.alpha_composite(Image.fromarray(body, 'RGBA'))
out.alpha_composite(Image.fromarray(pico_rgba, 'RGBA'))
out.save(f'{wd}/p3.png')
print('p3 written')
