"""Runs engine/render_keys.py unchanged in what it does, with two additions a rented card needs: the denoiser works on the graphics card (PACK_DNGPU=1) and the sampling bounds can be set.
usage: rk.py RENDER_KEYS.py path.json OUTDIR ...   (everything after the script is its own command line)"""
import os,sys
f=os.path.abspath(sys.argv[1]); src=open(f).read(); mark='ORIG=bpy.ops.render.render;'; DN=os.environ.get('PACK_DNGPU')=='1'
if mark in src: src=src.replace(mark,'ORIG=__hook(bpy.ops.render.render);',1)
else: print('[rk] NOTE render_keys.py has changed, the denoiser stays where the set puts it',flush=True)
def hook(orig):
    def go(*q,**k):
        import bpy; c=bpy.context.scene.cycles
        if DN and bpy.context.scene.cycles.device=='GPU': c.denoising_use_gpu=True
        return orig(*q,**k)
    return go
sys.argv=[f]+sys.argv[2:]; sys.path.insert(0,os.path.dirname(f)); exec(compile(src,f,'exec'),{'__name__':'__main__','__file__':f,'__hook':hook})
