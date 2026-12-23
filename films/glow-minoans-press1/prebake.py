"""Bakes the sky and the ash cloud one skysea picture needs, on the processor, and stops before anything is built or rendered.   prebake.py SKYSEA_DIR [scene.py arguments]"""
import os,sys
d=os.path.abspath(sys.argv[1]); os.chdir(d); sys.path.insert(0,d); src=open('scene.py').read(); mark="ocean.tune(L['sea'])"
if mark not in src: print('prebake: scene.py has changed, baking will happen inside the render'); sys.exit(0)
src=src.replace(mark,'raise SystemExit(0)\n    '+mark,1); sys.argv=[d+'/scene.py','/tmp/none.png']+sys.argv[2:]; exec(compile(src,d+'/scene.py','exec'),{'__name__':'__main__','__file__':d+'/scene.py'})
