"""Test of the free CC0 assets on Giffy in HIC! 3D (does not touch the real render).

Renders the same frames three ways, 540x960 Eevee 16 samples:
  A  the film as approved (no CC0 assets)
  B  + Poly Haven HDRI lighting (camera still sees the film's painted sky; fill light halved)
  C  B + subtle ambientCG grass detail blended into the toon grass colour
Usage (inside bpy): python3 cc0_test.py OUTDIR [frames, 60 fps numbers, comma-separated]
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'build')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import bpy
import film3d, scene
import cc0_assets, blender_cc0

OUT = sys.argv[1]
FRAMES = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '360,1500,2700').split(',')]
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault('CC0_CREDITS', os.path.join(OUT, 'CREDITS-cc0.txt'))
HDRI = os.environ.get('TEST_HDRI', 'kloofendal_48d_partly_cloudy_puresky')
GRASS = os.environ.get('TEST_GRASS', 'Grass004')


def render(F, tag):
    for f in FRAMES:
        film3d.apply(F, f / 60)
        F.sc.render.filepath = os.path.join(OUT, f'{tag}_f{f:05d}.png')
        bpy.ops.render.render(write_still=True)
        print('rendered', tag, f, flush=True)


F = film3d.build()
scene.setup_render(F.sc, 'BLENDER_EEVEE', 540, 16)
F.sc.render.image_settings.file_format = 'PNG'
render(F, 'A')

h = cc0_assets.hdri(HDRI, '2k')
blender_cc0.hdri_light(F.sc, h['path'], strength=float(os.environ.get('TEST_HDRI_STRENGTH', '0.6')))
fill = bpy.data.objects.get('L_fill')
if fill:
    fill.data.energy *= 0.5
render(F, 'B')

g = cc0_assets.material(GRASS, '1K')
m = bpy.data.objects['S_ground'].active_material
nt = m.node_tree; N, L = nt.nodes, nt.links
p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
base = tuple(p.inputs['Base Color'].default_value)
coord = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.6, 0.6, 0.6)
L.new(coord.outputs['Object'], mp.inputs['Vector'])
tex = N.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(g['maps']['diffuse']); L.new(mp.outputs['Vector'], tex.inputs['Vector'])
mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'OVERLAY'
mix.inputs['Factor'].default_value = float(os.environ.get('TEST_GRASS_DETAIL', '0.3'))
mix.inputs['A'].default_value = base
L.new(tex.outputs['Color'], mix.inputs['B']); L.new(mix.outputs['Result'], p.inputs['Base Color'])
if 'normal' in g['maps']:
    nt_img = N.new('ShaderNodeTexImage'); nt_img.image = bpy.data.images.load(g['maps']['normal'])
    nt_img.image.colorspace_settings.name = 'Non-Color'; L.new(mp.outputs['Vector'], nt_img.inputs['Vector'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.25
    L.new(nt_img.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
render(F, 'C')
json.dump({'hdri': h, 'grass': g, 'frames': FRAMES}, open(os.path.join(OUT, 'cc0-test.json'), 'w'), indent=1)
print('done')
