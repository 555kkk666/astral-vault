import bpy,math,os
from math import sin,cos,radians,pi,exp,log
from mathutils import Vector
sc=bpy.context.scene
old=sc.camera
cam=old.copy()
cam.data=old.data.copy()
cam.name='Cam • 360° Tour'
cam.data.name='Opaline • Orbit'
old.users_collection[0].objects.link(cam)
sc.camera=cam
sc.frame_start=1
sc.frame_end=450
sc.render.fps=30
sc.render.fps_base=1
cam.rotation_mode='XYZ'
def soft(x):
 x=min(1,max(0,x))
 return x*x*(3-2*x)
def pose(t):
 o=min(1,t/.742)
 phase=.447*o+.553*soft(o)
 approach=soft((t-.702)/.256)
 close=soft((t-.77)/.23)
 a=radians(-17+360*phase+28*close)
 e=radians(2.55+1.45*sin(phase*3*pi)-1.48*approach)
 h=1048*exp(log(375/1048)*approach)
 x=-5*approach
 y=(15+43*sin(a)**2)*(1-approach)-17*approach
 z=h*.454+3+5*approach
 origin=.0018*Vector((x,y,960-z))
 cam.location=origin+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*4
 cam.rotation_euler=(pi/2-e,0,a)
 cam.data.ortho_scale=h*.0018
for frame in sorted(set(list(range(1,451,8))+[316,334,347,432,450])):
 pose((frame-1)/449)
 for name in ('location','rotation_euler'):cam.keyframe_insert(data_path=name,frame=frame)
 cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
for asset in [cam,cam.data]:
 for f in asset.animation_data.action.fcurves:
  for k in f.keyframe_points:k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
sc.timeline_markers.new('环绕 · Orbit',frame=1)
sc.timeline_markers.new('背面 · Wings',frame=180)
sc.timeline_markers.new('推近 · Portrait',frame=316)
import sys
sys.path.insert(0,os.getcwd())
import life
import numpy as np
from mathutils import Vector
def add_track(action,ctrl):
 v=life.tracks[ctrl.name]
 # Omit collinear keys while preserving the sampled motion.
 idx=np.where(np.r_[True,np.abs(np.diff(v,n=2))>1.e-6,True])[0]
 fc=action.fcurves.new(data_path=ctrl.path_from_id("value"),action_group=ctrl.name)
 fc.keyframe_points.add(len(idx))
 fc.keyframe_points.foreach_set("co",np.column_stack((idx+1,v[idx])).astype('f').ravel())
 for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 fc.update()
 fc.modifiers.new(type='CYCLES')
counter=0
for obj in sc.objects:
 if obj.type!='MESH' or not obj.data.shape_keys:continue
 block=obj.data.shape_keys
 block.name=obj.name
 anim=block.animation_data_create()
 action=bpy.data.actions.new('Opaline • '+obj.name)
 anim.action=action
 for ctrl in list(block.key_blocks)[1:]:
  add_track(action,ctrl)
  counter+=1
print('Morph drivers',counter)
sc.timeline_markers.new('眨眼 · Blink',frame=43)
sc.timeline_markers.new('单眼笑 · Wink',frame=405)
sc.frame_set(1)
sc.render.filepath='//renders/Opaline_'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tour.blend'),compress=True)
print('Camera track saved')
