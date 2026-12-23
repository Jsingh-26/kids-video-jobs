import bpy, math; from cfg import *; from util import *
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; t=NT(w)
sky=t.n('TexSky',sky_type='MULTIPLE_SCATTERING',sun_disc=False,sun_elevation=SUN_EL,sun_rotation=SUN_AZ,altitude=1,air_density=1.0,aerosol_density=.9,ozone_density=2.2); t.end(t.n('Background',{0:sky,1:1.}))
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o.rotation_euler=(math.pi/2,0,0)
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.resolution_x,sc.render.resolution_y=4096,2048; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.view_settings.view_transform='Raw'; sc.render.filepath=__import__('os').path.abspath(SKY_FILE); bpy.ops.render.render(write_still=True)
