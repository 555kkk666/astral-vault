import bpy,sys,math,numpy as np,os,json
sc=bpy.context.scene
ms=[o for o in sc.objects if o.type=='MESH']
tot=0
for o in ms:
 m=o.data
 n=len(m.vertices)
 assert m.color_attributes['Tint'].domain=='POINT' and len(m.materials)>0
 p=np.empty(n*3,'f');m.vertices.foreach_get('co',p)
 assert np.isfinite(p).all()
 tot+=len(m.loop_triangles)
assert tot==5531160,(tot,len(ms))
assert len(ms)==105
assert len([m for m in ms if m.data.uv_layers])==8
assert len([im for im in bpy.data.images if im.packed_file])==2
assert len([o for o in sc.objects if o.type=='CAMERA'])==17
assert len([o for o in sc.objects if o.type=='LIGHT'])==6
assert bpy.context.scene.camera.type=='CAMERA'
assert sc.render.fps==30 and sc.frame_start==1 and sc.frame_end==450
assert sc.camera.animation_data.action and sc.camera.data.animation_data.action
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
for t in [1,63,101,147,178,222,269,300,316,347,422,450]:
 sc.frame_set(t)
 cam=sc.camera
 p=world_to_camera_view(sc,cam,Vector((-.009,-.02,1.503)))
 assert .07<p.x<.93 and .02<p.y<.99 and p.z>0
 if t<316:
  foot=world_to_camera_view(sc,cam,Vector((.004,-.159,.002)))
  assert .04<foot.x<.96 and .003<foot.y<.153, (t,foot)
  assert cam.data.ortho_scale>1.85
 if t==450:assert cam.data.ortho_scale<.7
 print('Camera',t,round(p.x,3),round(p.y,3),round(cam.data.ortho_scale,3))
sc.frame_set(1)
eyes=next(o.data.shape_keys for o in ms if o.name.startswith('02 ') and 'eye' in o.name)
sc.frame_set(405)
assert eyes.key_blocks['BlinkR'].value>.98 and eyes.key_blocks['BlinkL'].value<.02
sc.frame_set(43)
assert eyes.key_blocks['BlinkL'].value>.85 and eyes.key_blocks['BlinkR'].value>.85
sc.frame_set(1)
keys=[m.data.shape_keys for m in ms if m.data.shape_keys]
assert all(k.animation_data and k.animation_data.action for k in keys)
print('Pose check',len(keys),sum(len(k.key_blocks)-1 for k in keys))
print('REOPEN PASS',len(ms),tot,len(sc.collection.children),len(bpy.data.materials),sc.render.engine,sc.camera.name,sc.render.resolution_x,sc.render.resolution_y)

