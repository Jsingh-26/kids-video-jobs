import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import clay
res = (int(sys.argv[-3]), int(sys.argv[-2])) if len(sys.argv) > 3 else (540, 960)
out = sys.argv[-1]
sc = clay.new_scene(res=res, samples=int(os.environ.get('SAMPLES','16')))
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
clay.build_meadow()
hog = clay.build_hedgehog('Hog', (-0.17, -0.1, clay.ground_z(-0.17, -0.1)))
ele = clay.build_elephant('Ele', (0.22, 0.2, clay.ground_z(0.22, 0.2)))
hog['root'].rotation_euler.z = math.radians(25)
ele['root'].rotation_euler.z = math.radians(-30)
for e in (hog['eyeL'], hog['eyeR'], ele['eyeL'], ele['eyeR']):
    clay.set_lid(e, 1.0)
b = clay.balloon('B1', '#FF4D5E', (0.02, -0.05, 0.75), 0.11, 0.3)
cam = clay.camera(sc, (0.02, -2.1, 0.5), (0.03, 0.05, 0.3), lens=40, fstop=4.0)
t = time.time()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 1))
