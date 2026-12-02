import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix, Euler
import scene, logo3d, giffy, savanna
sc, S, g, cam = scene.assemble()
L = logo3d.build(sc)
t = float(sys.argv[2])
L['root'].location = (-2.6, -3.0, 5.0)
logo3d.set_logo(L, t)
savanna.set_sky(S, sunset=0.3)
for o in g['col'].all_objects:
    if not (o == g['head'] or o.parent and (o.parent == g['head'] or o.parent.name.startswith('GF_face') or (o.parent.parent and o.parent.parent.name.startswith('GF_face')))):
        pass
bpy.context.view_layer.update()
# hide body, legs, neck; move head onto the logo
for o in g['col'].all_objects:
    o.hide_render = True
def unhide(o):
    o.hide_render = False
    for c in o.children: unhide(c)
unhide(g['head'])
giffy.set_face(g, eyes='happy', mouth='o', mouthK=0.2)
for o in g['col'].all_objects:
    if o.name.startswith('GF_eyehappy') or o.name.startswith('GF_m_o') or o.name.startswith('GF_blush'):
        pass
bpy.context.view_layer.update()
A = L['anchor'].matrix_world.translation
k = min(max((t - 0.42) / 0.3, 0), 1)
g['head'].matrix_world = Matrix.Translation(A) @ Euler((0, 0.15 - 0.15 * k, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((0.62, 0.62, 0.62, 1))
# re-apply face visibility (unhide turned everything on)
giffy.set_face(g, eyes='happy', mouth='smile')
scene.aim(cam, (0.0, -9.0, 4.5), (0.0, -3.0, 4.5), 35)
scene.setup_render(sc, 'BLENDER_EEVEE', 360, 16)
sc.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True)
