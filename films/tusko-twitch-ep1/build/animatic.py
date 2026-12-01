"""Workbench animatic from a baked .blend. Usage: python3 animatic.py BAKED.blend OUTDIR F0 F1 STEP [RESX] [sheet]"""
import sys, os
import bpy
blend, outdir, f0, f1, step = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
resx = int(sys.argv[6]) if len(sys.argv) > 6 else 480
sheet = len(sys.argv) > 7
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        p = m.node_tree.nodes['Principled BSDF']
        bc = p.inputs['Base Color']
        if bc.is_linked:
            # take the first constant colour found in the tree (mix input) as the display colour
            for n in m.node_tree.nodes:
                if n.type == 'MIX' and n.data_type == 'RGBA':
                    m.diffuse_color = n.inputs[7].default_value if n.inputs[7].is_linked is False else n.inputs[6].default_value
                    break
        else:
            m.diffuse_color = bc.default_value
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.color_type = 'MATERIAL'; sh.light = 'STUDIO'; sh.show_shadows = True; sh.show_cavity = False
sh.show_object_outline = False
sc.render.resolution_x = resx; sc.render.resolution_y = resx * 9 // 16
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'
os.makedirs(outdir, exist_ok=True)
paths = []
for f in range(f0, f1, step):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outdir, f'f{f:05d}.png')
    bpy.ops.render.render(write_still=True)
    paths.append((f, sc.render.filepath))
if sheet:
    from PIL import Image, ImageDraw
    cols = 5
    ims = [(f, Image.open(p)) for f, p in paths]
    w, h = ims[0][1].size
    for k in range(0, len(ims), 20):
        chunk = ims[k:k + 20]
        rows = (len(chunk) + cols - 1) // cols
        W = Image.new('RGB', (w * cols, h * rows), 'black')
        for i, (f, im) in enumerate(chunk):
            W.paste(im, ((i % cols) * w, (i // cols) * h))
            ImageDraw.Draw(W).text(((i % cols) * w + 6, (i // cols) * h + 4), str(f), fill=(255, 255, 0))
        W.save(os.path.join(outdir, f'sheet_{chunk[0][0]:05d}.jpg'), quality=80)
