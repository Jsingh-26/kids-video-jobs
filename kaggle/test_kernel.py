# kids-video-jobs: GPU test kernel. Renders 48 frames of a spinning cube with Cycles on the GPU,
# writes test.mp4 and test.json to /kaggle/working. Holds no keys; installs public packages only.
import glob, json, os, shutil, subprocess, sys, time
W, T = '/kaggle/working', '/kaggle/temp'
os.makedirs(T, exist_ok=True)
def sh(c):
    print('$', c, flush=True); return subprocess.run(c, shell=True, check=True)
t0 = time.time()
gpu = subprocess.run('nvidia-smi --query-gpu=name --format=csv,noheader', shell=True,
                     capture_output=True, text=True).stdout.strip()
print('GPU', gpu, flush=True)
sh('pip -q install uv')
sh(f'uv venv -q -p 3.13 {T}/venv && uv pip install -q -p {T}/venv/bin/python bpy==5.3.0 numpy')
open(f'{T}/scene.py', 'w').write("""
import bpy, math, sys
out = sys.argv[-1]
sc = bpy.context.scene
cube = bpy.data.objects['Cube']
cube.rotation_euler = (0, 0, 0); cube.keyframe_insert('rotation_euler', frame=1)
cube.rotation_euler = (0, 0, math.pi); cube.keyframe_insert('rotation_euler', frame=48)
sc.frame_start, sc.frame_end = 1, 48
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'; p.get_devices()
for dv in p.devices: dv.use = (dv.type == 'OPTIX')
sc.cycles.device = 'GPU'
print('DEVICES', [(dv.name, dv.type, dv.use) for dv in p.devices], flush=True)
sc.render.filepath = out + '/'
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
""")
os.makedirs(f'{T}/frames', exist_ok=True)
t1 = time.time()
sh(f'{T}/venv/bin/python -W ignore {T}/scene.py {T}/frames 2>&1 | grep -E "DEVICES|Error" | head -5')
n = len(glob.glob(f'{T}/frames/*.png'))
secs = round(time.time() - t1, 1)
ff = shutil.which('ffmpeg')
if not ff:
    sh(f'{sys.executable} -m pip -q install imageio-ffmpeg')
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
sh(f'{ff} -y -v error -framerate 24 -i {T}/frames/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p {W}/test.mp4')
json.dump({'gpu': gpu, 'frames': n, 'render_s': secs, 'setup_s': round(t1 - t0, 1)},
          open(f'{W}/test.json', 'w'), indent=1)
print('RENDERED', n, 'frames in', secs, 's', flush=True)
