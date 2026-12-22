import bpy,numpy as np,os
bpy.ops.wm.read_factory_settings(use_empty=True)
code=bpy.ops.import_scene.gltf(filepath=os.path.abspath('../../outputs/V4/Opaline.glb'),import_shading='NORMALS')
assert code=={'FINISHED'},code
ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
tris=sum(len(o.data.loop_triangles) for o in ms)
print('Imported',len(ms),tris)
assert len(ms)==105 and tris==5531160
assert all(len(o.data.color_attributes)>=1 for o in ms)
assert len([m for m in ms if m.data.uv_layers])==8
shaped=[m.data.shape_keys for m in ms if m.data.shape_keys]
assert len(shaped)>60
assert all(k.animation_data for k in shaped)
eyes=next(k for k in shaped if 'BlinkR' in k.key_blocks)
scene=bpy.context.scene
vals=[]
for t in (0,round(13.46*scene.render.fps)):
 scene.frame_set(t)
 vals.append(eyes.key_blocks['BlinkR'].value)
print('Imported keys',len(shaped),vals)
assert vals[0]<.01 and vals[1]>.87
print('GLB REIMPORT PASS')
