import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import clay
out = sys.argv[-1]
sc = clay.new_scene(res=(540, 960), samples=int(os.environ.get('SAMPLES', '12')))
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
SET = clay.build_meadow()
SET['stump'].location = (0.62, 0.36, clay.ground_z(0.62, 0.36))
hog = clay.build_hedgehog('Hog', (0.12, -0.12, clay.ground_z(0.12, -0.12)))
ele = clay.build_elephant('Ele', (-0.22, 0.12, clay.ground_z(-0.22, 0.12)))
hog['root'].rotation_euler.z = math.radians(-25)
ele['root'].rotation_euler.z = math.radians(30)
for e in (hog['eyeL'], hog['eyeR']):
    clay.set_lid(e, 1.0); e['root'].scale = (1.3,) * 3; e['pupil'].scale = (0.6, 1, 0.6)
for e in (ele['eyeL'], ele['eyeR']):
    clay.set_lid(e, 1.0)
# Nib surprised: brows up, o mouth; Toot worried: inner brow ends up
for s in 'LR':
    hog['brow' + s].location.z += 0.018
    ele['brow' + s].rotation_euler.y = math.radians(-18 if s == 'L' else 18)
hog['mouth'].hide_render = True
for o in [hog['ball']] + list(hog['ball'].children_recursive):
    o.hide_render = True
for c in ele['mouthO'].children:
    c.hide_render = True
ele['trunk'].data.splines[0].bezier_points[-1].co.z += 0.05
b = clay.balloon('B1', '#FF4D5E', (0.05, -0.02, 0.62), 0.15, 0.2)
cam = clay.camera(sc, (-0.05, -2.2, 0.33), (-0.05, 0.0, 0.43), lens=40, fstop=2.8)
cam.data.dof.focus_distance = 2.15
t = time.time(); sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 1))
