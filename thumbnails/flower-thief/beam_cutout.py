"""Cut Beam out of storyboard frame 0010 (Beam laughing against a clear blue sky) by keying the sky.
Soft alpha from how blue a pixel is (b - r), so the see-through wings stay faintly glassy.
Only sky connected to the frame edge is removed (flood fill), so nothing inside Beam is keyed."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC = '/mnt/project-files/pip-glim-ep2/chase2/board_frames/0010.png'
OUT = '/mnt/project-files/pip-glim-ep2/thumbnail/src/beam_0010_cutout.png'
im = Image.open(SRC).convert('RGB').crop((240, 30, 730, 400))
a = np.asarray(im).astype(np.int16)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
blue = (b - r)                                   # sky ~ 70-130, clouds ~ 30-60, Beam yellow < 0
hard = (blue > 22).astype(np.uint8) * 255        # candidate sky
m = Image.fromarray(hard).copy()
# keep only sky reachable from the border
for xy in [(0, 0), (m.width - 1, 0), (0, m.height - 1), (m.width - 1, m.height - 1), (m.width // 2, 0), (0, m.height // 2), (m.width - 1, m.height // 2)]:
    if m.getpixel(xy) == 255: ImageDraw.floodfill(m, xy, 128)
sky = (np.asarray(m) == 128)
# soft alpha inside the sky region: wings (sky seen through glass) keep a little opacity
soft = np.clip((60 - blue) / 60.0, 0, 1)         # 1 = opaque
alpha = np.where(sky, np.where(blue > 30, 0.0, soft * 0.55), 1.0)
# wings: the membranes are see-through glass, so keying drops them. Redraw them as faint frosted glass
# inside hand-placed ellipses that trace the four wings in this frame (crop coordinates).
wm = Image.new('L', im.size, 0); dw = ImageDraw.Draw(wm)
for box in [(18, 144, 205, 170), (98, 164, 156, 183), (318, 133, 468, 166), (322, 161, 398, 181)]:
    dw.ellipse(box, fill=255)
wing = np.asarray(wm.filter(ImageFilter.GaussianBlur(1.5))) / 255.0
alpha = np.maximum(alpha, wing * 0.55)
alpha = np.clip(alpha, 0, 1)
A = Image.fromarray((alpha * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.8))
# despill: pull blue tint out of semi-transparent edge pixels
rgb = a.copy().astype(np.float32)
edge = (alpha < 0.95)[..., None]
wing3 = wing[..., None]
grey = rgb.mean(axis=2, keepdims=True)
rgb = np.where(edge, rgb * 0.5 + np.concatenate([grey * 1.02, grey * 1.02, grey * 0.96], 2) * 0.5, rgb)
rgb = rgb * (1 - wing3 * sky[..., None] * 0.55) + 240 * wing3 * sky[..., None] * 0.55   # frosted, off-white
out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB'); out.putalpha(A)
out = out.crop(out.getbbox())
out.save(OUT); print(OUT, out.size)
