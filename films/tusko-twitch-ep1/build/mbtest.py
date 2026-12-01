import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
mb=bpy.data.metaballs.new("m"); mb.resolution=0.02; mb.render_resolution=0.02; mb.threshold=0.6
e=mb.elements.new(type='ELLIPSOID'); e.co=(0,0,0); e.radius=1.0; e.size_x=0.43; e.size_y=0.30; e.size_z=0.25
o=bpy.data.objects.new("m",mb); bpy.context.collection.objects.link(o)
bpy.context.view_layer.objects.active=o; o.select_set(True)
dg=bpy.context.evaluated_depsgraph_get()
me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
import numpy as np
v=np.array([x.co for x in me.vertices]); print(len(v), v.min(0), v.max(0))
