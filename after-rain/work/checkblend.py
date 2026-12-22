import bpy
from pathlib import Path
d=bpy.data;sc=bpy.context.scene
print(sc.camera.name,sc.frame_end,len(d.meshes),len(d.materials),len(d.objects),sc.render.engine)
print('Missing resources',[im.name for im in d.images if im.source=='FILE' and not im.packed_file and im.name!='Render Result'])
print('Packed sounds',[s.name for s in d.sounds if s.packed_file])
assert all(s.packed_file for s in d.sounds)
print('Render defaults',sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.cycles.samples);sc.render.resolution_percentage=47;sc.cycles.samples=6
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for dev in p.devices:dev.use=dev.type=='OPTIX'
sc.cycles.device='GPU'
for f in [176,400,447,529,835]:
 sc.frame_set(f)
 print('frame',f,'hero',not d.objects['Inspection • can0'].hide_render,sc.camera.location,sc.camera.data.lens)
 if f in [176,400,529]:
  sc.render.filepath=str(Path(__file__).resolve().parent/('check'+str(f)+'.png'));bpy.ops.render.render(write_still=True)

