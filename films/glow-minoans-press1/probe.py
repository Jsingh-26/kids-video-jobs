"""One tiny lit scene on one card: does DEV (OPTIX or CUDA) render here, with the denoiser on the card (1) or the processor (0)?   probe.py DEV DNGPU OUT.png"""
import sys,time,bpy
dev,dn,out=sys.argv[1],sys.argv[2]=='1',sys.argv[3]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.mesh.primitive_monkey_add(); bpy.ops.object.light_add(type='SUN',rotation=(.6,.3,0)); bpy.context.object.data.energy=3; bpy.ops.object.camera_add(location=(0,-5,0),rotation=(1.5708,0,0)); s.camera=bpy.context.object
s.render.engine='CYCLES'; c=s.cycles; c.samples=16; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=dn
if dev!='CPU':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices(); g=[d for d in p.devices if d.type==dev]
    for d in p.devices: d.use=d.type==dev
    assert g,'no '+dev+' device'; c.device='GPU'; print('PROBE devices',[d.name for d in g])
s.render.resolution_x,s.render.resolution_y=320,180; s.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); px=bpy.data.images.load(out).pixels[:]; assert .02<sum(px[0::4])/len(px[0::4])<.98 or max(px[0::4])>.1,'black picture'; print('PROBE ok %.1fs'%(time.time()-t))
