import bpy as b, numpy as np, os, math
from mathutils import Vector,Quaternion
from math import sin,cos,pi,radians as rad
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.fps=60;sc.frame_start=1;sc.frame_end=180
d=np.load('pieces.npz')
dest=os.path.abspath('../../outputs/V5')
os.makedirs(dest,exist_ok=True)
def world(q):
 q=np.asarray(q)
 return np.stack((q[...,0],-q[...,2],742-q[...,1]),axis=-1)*.0024
rig=b.data.objects.new('Elys • Greeting',b.data.armatures.new('Elys'))
sc.collection.objects.link(rig)
rig.show_in_front=True;rig.data.display_type='OCTAHEDRAL'
b.context.view_layer.objects.active=rig
b.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
def bone(name,p,q,parent='Root'):
 a=eb.new(name);a.head=world(p);a.tail=world(q)
 if parent:a.parent=eb[parent]
 return name
bone('Root',(0,742,0),(0,677,0),None)
bone('Pelvis',(0,413,0),(0,330,0))
bone('Spine',(0,330,0),(0,243,0),'Pelvis')
bone('Chest',(0,243,0),(0,178,0),'Spine')
bone('Neck',(0,178,0),(0,148,0),'Chest')
bone('Head',(0,148,0),(0,63,0),'Neck')
def chain(label,points,parent):
 for i in range(len(points)-1):
  parent=bone(label+str(i),points[i],points[i+1],parent)
chain('Tail.',d['tail'][::30],'Pelvis')
for j,pts in enumerate(d['digits']):pass
for s,side in [(1,'.L'),(-1,'.R')]:
 bone('Ear'+side,(43*s,117,23),(73*s,108,21),'Head')
 bone('Drop'+side,(57*s,118,29),(57*s,148,31),'Ear'+side)
 chain('Wing'+side+'.',[(46*s,241,-33),(84*s,201,-51),(143*s,265,-73),(205*s,416,-91)],'Chest')
 chain('Leg'+side+'.',[(34*s,411,0),(34*s,522,5),(35*s,666,0),(35*s,722,51)],'Pelvis')
 arm=[(50,211,0),(103,308,21),(141,224,85),(144,193,91)] if s==1 else [(-50,211,0),(-80,302,35),(-55,353,56),(-33,371,48)]
 chain('Arm'+side+'.',arm,'Chest')
for j,pts in enumerate(d['digits']):chain('Finger'+str(j)+'.',pts,'Arm.L.2')
exec(compile(open('cages.py',encoding='utf-8-sig').read(),'cages.py','exec'))
proxy=Proxy();proxy.guides();proxy.cloth()
b.ops.object.mode_set(mode='OBJECT')
rig.hide_render=True
rig.hide_set(False)
objects={}
def ease(a,b,x):
 w=np.clip((x-a)/(b-a),0,1)
 return w*w*(3-2*w)
def mesh(name):
 v=d[name+'_v'].copy();f=d[name+'_f'];c=d[name+'_c']
 x,y,z=v.T
 shapes={}
 if name=='Lips':
  shapes['Smile']=v.copy()
  shapes['Smile'][:,0]*=1.054
  shapes['Smile'][:,1]+=.2*x/9
  y[:]=143.6-.02*x*x+.135*(y-141);x*=.62;z[:]=43.22-.011*x*x+.51*(z-43)
 if name=='Lips':
  soft=v.copy();soft[:,1]+=.41-.81*(x/5.58)**2-.31*x/5.58;soft[:,0]*=1.13
  shapes['Warm']=soft
 if name=='Face':
  soft=v.copy()
  lift=np.exp(-((abs(x)-24)/10)**2-((y-132)/6)**2)*(z>22)
  soft[:,1]-=lift*1.1;soft[:,2]+=.53*lift
  shapes['Cheeks']=soft
 if name.startswith(('Eyes','Lash','Iris','Lower')):
  dx=abs(x)-19.2
  close=v.copy()
  close[:,1]=118.4+.026*dx**2-.078*dx
  if name.startswith('Lash'):
   close[:,1]+=np.clip((y-115)*.65,-2.6,1.15)-np.maximum(dx-10,0)*1.14
   center=y[:432].reshape(36,12).mean(1).repeat(12)
   close[:432,1]=118.7+.029*dx[:432]**2-.08*dx[:432]-np.maximum(dx[:432]-10,0)*1.15+(y[:432]-center)*.86
   close[:,2]=46.2-.0066*x*x+(z-46.4+.0066*x*x)*.83
  else:
   close[:,2]=41.98-.0066*x*x
  shapes['Blink'+name[-2:]]=close
  if name.startswith('Iris'):
   shapes['LookDown']=v+[0,.83,0]
   focus=v.copy();focus[:,0]=np.sign(x)*19.28+(x-np.sign(x)*19.28)*1.045
   shapes['Focus']=focus
   for sign,label in [(1,'GazeRight'),(-1,'GazeLeft')]:
    vv=v.copy();vv[:,0]+=sign*2.58;vv[:,2]+=.0066*(x*x-vv[:,0]**2)
    shapes[label]=vv
 if name.startswith('Brow'):
  shapes['Lift']=v+[0,-2.6,-.25]
  soft=v.copy();soft[:,1]+=(abs(x)-18)*.148
  shapes['Tilt']=soft
 m=b.data.meshes.new(name)
 m.vertices.add(len(v));m.vertices.foreach_set('co',world(v).astype('f').ravel())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
 m.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 m.update(calc_edges=True)
 ob=b.data.objects.new(name,m);sc.collection.objects.link(ob);objects[name]=ob
 att=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
 att.data.foreach_set('color_srgb',np.column_stack((c,np.ones(len(c),dtype='f'))).ravel())
 mat=b.data.materials.new(name+' • Pearl')
 mat.use_nodes=True;ns=mat.node_tree.nodes;sh=ns.get('Principled BSDF')
 col=ns.new('ShaderNodeVertexColor');col.layer_name='Tint';col.location=(-420,220)
 mat.node_tree.links.new(col.outputs['Color'],sh.inputs['Base Color'])
 sh.inputs['Roughness'].default_value=.47 if name in ['Horns','Jewels','Tail'] else .81
 sh.inputs['Specular IOR Level'].default_value=.16
 if name in ['Hoodie','Sleeve.L','Sleeve.R','Cord']:
  sh.inputs['Sheen Weight'].default_value=.29
  tex=ns.new('ShaderNodeTexCoord');tex.location=(-920,-260)
  grain=ns.new('ShaderNodeTexNoise');grain.location=(-694,-260)
  grain.inputs['Scale'].default_value=460;grain.inputs['Detail'].default_value=2
  bump=ns.new('ShaderNodeBump');bump.location=(-398,-260)
  bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00031
  mat.node_tree.links.new(tex.outputs['Object'],grain.inputs['Vector'])
  mat.node_tree.links.new(grain.outputs['Fac'],bump.inputs['Height'])
  mat.node_tree.links.new(bump.outputs['Normal'],sh.inputs['Normal'])
 elif name=='Silk':
  sh.inputs['Coat Weight'].default_value=.13
  sh.inputs['Coat Roughness'].default_value=.38
 m.materials.append(mat)
 if shapes:
  ob.shape_key_add(name='Basis')
  for label,p in shapes.items():
   k=ob.shape_key_add(name=label);k.data.foreach_set('co',world(p).astype('f').ravel())
 ob.parent=rig;mod=ob.modifiers.new('Deform','ARMATURE');mod.object=rig
 def assign(n,w):
  ix=np.flatnonzero(w>0)
  if not len(ix):return
  vg=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
  for val in np.unique(w[ix]):
   vg.add(ix[w[ix]==val].tolist(),float(val)/128,'REPLACE')
 def chainweight(names,t,mask=True):
  t=np.clip(t,0,len(names)-1)
  for i,n in enumerate(names):assign(n,np.rint(np.maximum(0,1-abs(t-i))*128)*mask)
 def rigid(n):assign(n,np.full(len(x),128))
 if name in ['Silk','Cord']:
  keys=d['locks'] if name=='Silk' else np.where(x>0,7,-7)
  for code,heights,names in proxy.hair:
   if (name=='Cord')!=(abs(code)==7):continue
   mask=keys==code
   if np.any(mask):chainweight(names,np.interp(y,heights,range(len(names))),mask)
 elif name=='Collar':chainweight(['Head','Neck','Chest'],np.interp(y,[138,158,180],[0,1,2]))
 elif name.startswith(('Drop','Ear')):rigid(name)
 elif name.startswith('Wings'):
  chainweight(['Wing'+name[-2:]+'.'+str(i) for i in range(3)],np.interp(abs(x),[64,110,171],[0,1,2]))
 elif name=='Tail':chainweight(['Tail.'+str(i) for i in range(12)],d['tailParam']/.75-.5)
 elif name=='Hoodie':proxy.apply(name,ob)
 elif name in ['Legs','Sneakers']:
  for side in ['.L','.R']:chainweight(['Leg'+side+'.'+str(i) for i in range(3)],ease(490,550,y)+ease(640,674,y),(x>=0)==(side=='.L'))
 elif name.startswith('Sleeve'):
  proxy.apply(name,ob)
  mask=np.arange(len(x))>=len(proxy.weights[name][0])
  assign('Arm'+name[-2:]+'.1',128*mask.astype(int))
 elif name=='Palm':chainweight(['Arm.L.1','Arm.L.2'],ease(235,216,y))
 elif name.startswith('Digit'):
  i=name[-1];pts=d['digits'][int(i)]
  direction=pts[-1]-pts[0];t=((v-pts[0])@direction)/(direction@direction)
  chainweight(['Finger'+i+'.'+str(k) for k in range(3)],t*3-.45)
 else:rigid('Head')
def pose(label,rx=0,ry=0,rz=0):
 p=rig.pose.bones[label];Q=p.bone.matrix_local.to_quaternion()
 p.rotation_mode='QUATERNION'
 p.rotation_quaternion=Q.inverted()@Quaternion((0,0,1),rad(rz))@Quaternion((0,1,0),rad(ry))@Quaternion((1,0,0),rad(rx))@Q
 p.keyframe_insert('rotation_quaternion',frame=frame,group=label)
for frame in list(range(1,181,3))+[180]:
 t=(frame-1)/60
 turn=ease(.43,1.16,t);hand=ease(.74,1.46,t)
 joy=ease(1.74,2.16,t)
 wave=ease(1.24,1.55,t)*(1-ease(2.35,2.87,t))
 overshoot=sin((t-1.14)*8)*math.exp(-max(0,t-1.14)*4)*ease(.91,1.14,t)
 pose('Spine',-1.6*joy,-1.5*turn,-5*(1-turn))
 pose('Chest',.85*sin(t*3),1.5*turn,-5*(1-turn))
 pose('Neck',1.25*sin(t*4),-2*joy, -5*(1-turn))
 yaw=-22*(1-turn)+2.3*overshoot
 pose('Head',-4+5*turn-5*joy+1.25*sin(t*5)+2.4*ease(.14,.43,t)*(1-ease(.48,1,t))+2.3*ease(2.15,2.69,t),-1.4*turn-5.3*joy+1.2*overshoot,yaw)
 pose('Arm.L.0',-7*(1-hand),-5*(1-hand),2*sin(t*3))
 pose('Arm.L.1',44*(1-hand),-26*(1-hand)+4*wave*sin(t*9),-36*(1-hand))
 pose('Arm.L.2',-26*(1-hand)+4*wave*sin(t*9),-6-18*(1-hand)+13*wave*sin(t*10.7),-10*(1-hand)+3.5*wave*sin(t*9))
 for j in range(5):
  for i in range(3):
   pose('Finger'+str(j)+'.'+str(i),(1.4+1.7*j)*(1.16 if i==1 else .77)+(10+1.42*j)*(1-hand)+(1.62+j*.39)*sin(t*9.3-j*.56-i*.22),((-2.65*(j-2)*wave+2.05*sin(t*6-j)+(-3.3 if j==1 else 2.9 if j==4 else 0)) if i==0 else 0),0)
 for s,side in [(1,'.L'),(-1,'.R')]:
  twitch=sin((t-.1)*18)*ease(.08,.19,t)*(1-ease(.23,.55,t))
  pose('Ear'+side,0,-s*(9*twitch+3*joy))
  pose('Drop'+side,3*sin(t*6),s*6*twitch+12*overshoot+3*sin(t*7))
  for i in range(3):
   pose('Wing'+side+'.'+str(i),0,s*(1.8*sin(t*3.8-i*.5)-1.9*joy),s*3*sin(t*4-i*.45))
 for i in range(12):
  pose('Tail.'+str(i),1.3*sin(t*3-i*.66),2.5*sin(t*3.3-i*.57),2.1*sin(t*3.4-i*.52))
 blink=ease(.55,.65,t)*(1-ease(.665,.77,t))
proxy.bake()
for key in d.files:
 if key.endswith('_v'):mesh(key[:-2])
for frame in list(range(1,181,3))+[180]:
 t=(frame-1)/60
 turn=ease(.43,1.16,t);joy=ease(1.74,2.16,t)
 blink=ease(.55,.65,t)*(1-ease(.665,.77,t))
 for ob in objects.values():
  if not ob.data.shape_keys:continue
  for k in list(ob.data.shape_keys.key_blocks)[1:]:
   side=.018 if ob.name.endswith('.L') else 0
   notice=ease(.115,.375,t)*(1-ease(.52,1.16,t))
   fond=ease(1.1,1.68,t)
   shut=max(ease(.56+side,.642+side,t)*(1-ease(.675+side,.785+side,t)),ease(1.83+side,2.115+side,t))
   values={'Smile':.02+.175*ease(.69,1.34,t)+.79*joy-.145*ease(2.23,2.86,t),
    'GazeRight':.94*ease(.22,.352,t)*(1-ease(.49,1.13,t))+.075*ease(1.29,1.44,t)*(1-ease(1.55,1.72,t)),
    'GazeLeft':.125*(1-ease(.12,.226,t))+.073*ease(1.04,1.14,t)*(1-ease(1.15,1.29,t)),
    'Lift':(.95-side*7)*notice+.46*joy,'Tilt':.69*fond,'Warm':.87*ease(.81,1.47,t)*(1-.8*joy),
    'Cheeks':.31*fond+.69*joy,'Focus':.95*notice+.4*fond,
    'LookDown':.87*(1-ease(.16,.3,t))+.2*ease(1.14,1.25,t)*(1-ease(1.31,1.63,t))}
   k.value=values.get(k.name,shut)
   k.keyframe_insert('value',frame=frame)
for frame,title in [(1,'Listening'),(8,'Ear flick'),(16,'Look'),(34,'Turn'),(67,'Wave'),(124,'Smile')]:sc.timeline_markers.new(title,frame=frame)
sc.frame_set(96)
for part in ['Hair','Fringe','Cord','Cloth','Sleeve']:
 collection=rig.data.collections.new(part+' | simulation')
 for bn in rig.data.bones:
  if bn.name.startswith('Dyn'+part):collection.assign(bn)
 collection.is_visible=False
rig['solver']='PBD | 240 Hz | 6 iterations | default breeze baked'
rig['proxy_nodes']=len(proxy.pts)
rig['proxy_links']=len(proxy.edges)

rig.show_in_front=False
for ob in objects.values():
 if not all(len(v.groups) and abs(sum(g.weight for g in v.groups)-1)<.001 for v in ob.data.vertices):raise RuntimeError(ob.name)
print('CHECKED WEIGHTS',len(rig.data.bones),len(objects), flush=True)
b.ops.object.select_all(action='DESELECT')
for ob in list(objects.values())+[rig]:ob.select_set(True)
b.ops.export_scene.gltf(filepath=dest+'/Elys-05.glb',use_selection=True,export_format='GLB',export_animation_mode='ACTIVE_ACTIONS',export_nla_strips_merged_animation_name='Greeting',export_frame_range=True,export_frame_step=1,export_force_sampling=True,export_morph_normal=False,export_vertex_color='ACTIVE',export_cameras=False,export_lights=False)
sc.world=b.data.worlds.new('Periwinkle');sc.world.color=(.18,.15,.26)
sc.view_settings.view_transform='Standard'
def aim(ob):
 ob.rotation_euler=(Vector((0,0,.9))-ob.location).to_track_quat('-Z','Y').to_euler()
for pos,w in [((-2,-3,4),315),((3,-2,2),200),((1,2,3),301)]:
 b.ops.object.light_add(type='AREA',location=pos)
 l=b.context.object;l.data.energy=w;l.data.shape='DISK';l.data.size=4;aim(l)
b.ops.object.camera_add(location=(0,-5,.9))
cam=b.context.object;aim(cam);cam.data.type='ORTHO';cam.data.ortho_scale=2.05;sc.camera=cam
sc.render.resolution_x=1200;sc.render.resolution_y=1500
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=rig
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False
  sp.shading.type='SOLID';sp.shading.color_type='VERTEX';sp.shading.light='STUDIO';sp.shading.show_cavity=True
  reg=sp.region_3d;reg.view_rotation=Quaternion((1,0,0),pi/2);reg.view_distance=3.05;reg.view_location=(0,0,.89);reg.view_perspective='ORTHO'
b.context.preferences.filepaths.save_version=0
out=dest+'/Elys-05.blend'
b.ops.wm.save_as_mainfile(filepath=out,compress=True)
b.ops.wm.open_mainfile(filepath=out)
print('REOPENED',len(b.data.armatures[0].bones),len(b.data.shape_keys),len(b.data.actions))


