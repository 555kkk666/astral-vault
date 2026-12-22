import bpy,math,os,sys,json,numpy as np,random
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
dest=(root/'../outputs').resolve()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
except Exception:pass
sc.cycles.samples=40;sc.cycles.use_denoising=True
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=3;sc.cycles.sample_clamp_direct=32
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.render.fps=24;sc.frame_end=720
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.25
sc.world=bpy.data.worlds.new('Rain • midnight')
sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.042,.078,.142,1)
sc.render.image_settings.file_format='PNG'
sc.render.filepath='//Night-'
def rgb(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])
D=json.load(open('scene.json'));M={};G={};O={}
def node(t,x,y):
 n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
def link(a,i,b,j):nt.links.new(a.outputs[i],b.inputs[j])
def tex(f,y,nc=False):
 n=node('TexImage',-976,y);n.image=bpy.data.images.load(str(root/f),check_existing=True)
 if nc:n.image.colorspace_settings.name='Non-Color'
 return n
for name,p in D['materials'].items():
 m=M[name]=bpy.data.materials.new(name);m.use_nodes=True
 nt=m.node_tree;b=nt.nodes.get('Principled BSDF');b.location=(0,0)
 col=(*rgb(p['c']),1);m.diffuse_color=col
 for i,x in [('Base Color',col),('Roughness',p['r']),('Metallic',p['m']),('Emission Color',col),('Emission Strength',p['e'])]:b.inputs[i].default_value=x
 if p['img']:
  t=tex(p['img'],430)
  mix=node('MixRGB',-395,450);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=col
  link(t,0,mix,1);link(mix,0,b,'Base Color')
  if p['e']:link(mix,0,b,'Emission Color')
 if p['nor']:
  t=tex(p['nor'],-420,True);normal=node('NormalMap',-333,-460);link(t,0,normal,'Color');link(normal,0,b,'Normal')
  normal.inputs['Strength'].default_value=.72
 if p['rm']:
  t=tex(p['rm'],-44,True);s=node('SeparateColor',-666,-120);link(t,0,s,'Color')
  mult=node('Math',-430,-44);mult.operation='MULTIPLY';mult.inputs[1].default_value=p['r']*1.38
  link(s,1,mult,0);link(mult,0,b,'Roughness')
 if name=='road':
  noise=node('TexNoise',-985,-884);noise.inputs['Scale'].default_value=1.18;noise.inputs['Detail'].default_value=6;noise.inputs['Roughness'].default_value=.61
  pos=node('NewGeometry',-1260,-850);link(pos,'Position',noise,0)
  ramp=node('ValToRGB',-669,-799);ramp.color_ramp.elements[0].position=.443;ramp.color_ramp.elements[0].color=(.025,.025,.025,1)
  ramp.color_ramp.elements[1].position=.545;ramp.color_ramp.elements[1].color=(.7,.7,.7,1)
  link(noise,0,ramp,0);link(ramp,0,normal,0)
  rmix=node('MixRGB',-196,-68);link(ramp,0,rmix,0);rmix.inputs[1].default_value=(.054,.054,.054,1);link(mult,0,rmix,2);link(rmix,0,b,'Roughness')
  b.inputs['Coat Weight'].default_value=.32;b.inputs['Coat Roughness'].default_value=.108
 if name in ['Kuro','Fur']:
  b.inputs['Sheen Weight'].default_value=.13;b.inputs['Sheen Tint'].default_value=(.16,.17,.19,1)
 if name=='beads':
  b.inputs['Transmission Weight'].default_value=.87;b.inputs['Metallic'].default_value=0;b.inputs['IOR'].default_value=1.333
 if name.startswith('can') or name=='al':
  b.inputs['Coat Weight'].default_value=.36;b.inputs['Coat Roughness'].default_value=.16
  n=node('TexNoise',-744,-336);n.inputs['Scale'].default_value=465
  bump=node('Bump',-247,-402);bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.000031;link(n,0,bump,'Height');link(bump,0,b,'Normal')
def new(n,d=None,par=None):
 obj=bpy.data.objects.new(n,d);sc.collection.objects.link(obj);obj.parent=par;return obj
for name,(pos,angle) in D['groups'].items():
 o=G[name]=new(name);o.location=pos;o.rotation_euler.z=angle;o.empty_display_size=.1;O[name]=[]
with open('scene.bin','rb') as buf:
 for g,m,n,l in D['meshes']:
  v=np.fromfile(buf,dtype='f',count=n*5).reshape(n,5);idx=np.fromfile(buf,dtype='I',count=l)
  mesh=bpy.data.meshes.new(g+' • '+m);mesh.vertices.add(n);mesh.loops.add(l);mesh.polygons.add(l//3)
  mesh.vertices.foreach_set('co',v[:,:3].flatten());mesh.loops.foreach_set('vertex_index',idx.astype('i'))
  mesh.polygons.foreach_set('loop_start',np.arange(0,l,3,dtype='i'));mesh.update()
  uv=mesh.uv_layers.new();uv.uv.foreach_set('vector',v[idx,3:].flatten())
  mesh.materials.append(M[m]);o=new(mesh.name,mesh,G[g]);O[g].append(o)
  if g in ['Cat','Head','Inspection','Ring pull','Dispensed','Seal','Open'] or m.startswith(('lan','can','PH ','exterior_','water_','potted_')):mesh.polygons.foreach_set('use_smooth',np.ones(l//3,dtype=bool))
  if m in ['rail','paint','iron','wood','chrome','glass','blue','oak','rubber','slab','cedar','milk','black','bronze','red','teal'] and n<40000 and g not in ['Cat','Head','Inspection','Ring pull','Dispensed','Seal','Open'] and not g.startswith('PH '):
   bevel=o.modifiers.new('Milled edges','BEVEL');bevel.width=.0035;bevel.segments=2;bevel.harden_normals=True
  if g.startswith('PH ') or g in ['Inspection','Ring pull','Seal','Open','Dispensed']:
   o.hide_render=True;o.hide_set(True)
for name,pos,angle,sz in D['instances']:
 par=new(name+' • instance');par.location=pos;par.rotation_euler.z=angle;par.scale=(sz,sz,sz);par.empty_display_size=.1
 for prototype in O[name]:new(prototype.name,prototype.data,par)
def lamp(n,p,col,power,sz,kind='POINT'):
 d=bpy.data.lights.new(n,kind);d.energy=power;d.color=rgb(col)
 if kind=='POINT':d.shadow_soft_size=sz
 else:d.shape='DISK';d.size=sz
 o=new(n,d);o.location=p;return o
for i,(x,y,z,c,w,rad) in enumerate(D['lights']):
 o=lamp('Practical %02d'%i,(x,y,z),c,w,rad)
 if c in ['90dfff','a4e5ff']:
  for f in [1,137,138,140,141,142,340,341,343,720]:
   o.data.energy=w*(.77 if f in [138,141,341] else 1);o.data.keyframe_insert(data_path='energy',frame=f)
for y in [-5,4,13,23,31]:lamp('Sky bounce',(0,y,8.5),'7fafff',222,5,'AREA')
# Rain strands
random.seed(5)
for j in range(3):
 vs=[];fs=[]
 for i in range(940):
  x=random.uniform(-2,2);y=random.uniform(-8,30);z=random.uniform(.05,8.5);s=random.uniform(.012,.082)
  idx=len(vs);vs.extend([(x-.00083,y,z),(x+.00083,y,z),(x+.07*s,y,z+s)]);fs.append((idx,idx+1,idx+2))
 me=bpy.data.meshes.new('Spray');me.from_pydata(vs,[],fs);me.materials.append(M['flat']);obj=new('Fine rain',me)
 obj.driver_add('location',2).driver.expression='-((frame*0.29+'+str(j)+')%3)'
def cam(name,p,t,lens):
 c=new(name,bpy.data.cameras.new(name));c.data.lens=lens;c.data.clip_start=.014;c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return c
street=cam('01 • After the rain',(.27,-3.53,1.56),(-.13,5.69,1.59),23)
cat=cam('02 • Kuro',(-.76,1.56,.614),(-1.29,2.415,.268),35)
vend=cam('03 • Aozora',(-.59,4.11,1.415),(1.50,6.325,1.019),31)
walk=cam('Walk • 30 s',(0,0,0),(0,1,0),22)
for f,p,t in [(1,(.24,-4.54,1.59),(-.2,6,1.75)),(91,(.17,-.45,1.57),(-.98,3.7,1.29)),(141,(-.51,1.21,1.43),(-1.29,2.4,.45)),(186,(-.74,1.61,.712),(-1.29,2.41,.33)),(237,(-.72,1.63,.71),(-1.29,2.41,.33)),(300,(.04,3.12,1.58),(1.4,6.18,1.22)),(365,(.46,5.84,1.56),(1.51,6.04,1.34)),(420,(.45,5.98,1.55),(1.49,6.01,1.3)),(480,(-.4,8.57,1.6),(-1.32,10.14,1.86)),(582,(.14,13.29,1.59),(.15,20,5.7)),(666,(.23,16.18,1.58),(0,20,5.4)),(720,(.06,18.33,1.6),(0,27,1.51))]:
 walk.location=p;walk.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 walk.keyframe_insert(data_path='location',frame=f);walk.keyframe_insert(data_path='rotation_euler',frame=f)
for f,a,bx in [(1,1.72,0),(97,1.72,0),(152,.536,-.57),(186,.578,-.207),(238,.61,-.21),(300,1.38,-.21),(387,1.63,-.13),(720,1.81,-.05)]:
 G['Head'].rotation_euler=(bx,0,a);G['Head'].keyframe_insert(data_path='rotation_euler',frame=f)
G['Chuo line'].driver_add('location',0).driver.expression='((frame+99)*0.38%158)-20'
sc.camera=street;sc.frame_set(1)
if hasattr(sc,'compositing_node_group'):
 tree=bpy.data.node_groups.new('Halation','CompositorNodeTree');sc.compositing_node_group=tree
 tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 out=tree.nodes.new('NodeGroupOutput')
else:
 sc.use_nodes=True;tree=sc.node_tree;tree.nodes.clear();out=tree.nodes.new('CompositorNodeComposite')
inp=tree.nodes.new('CompositorNodeRLayers');gl=tree.nodes.new('CompositorNodeGlare');gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
if gl.inputs.get('Threshold'):gl.inputs['Threshold'].default_value=1.5;gl.inputs['Strength'].default_value=.24
else:gl.threshold=1.5;gl.mix=-.78
tree.links.new(inp.outputs['Image'],gl.inputs[0]);tree.links.new(gl.outputs[0],out.inputs[0])
inp.location.x=-340;out.location.x=330
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
if 'save' in args:
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(dest/'After Rain.blend'),compress=True)
quality='final' in args
sc.render.resolution_percentage=100 if quality else 49;sc.cycles.samples=64 if quality else 6
for shot,camera,frame in [('Street',street,1),('Kuro',cat,188),('Aozora',vend,360)]:
 if shot in args:
  sc.frame_set(frame);sc.camera=camera;sc.render.filepath=str((dest if quality else root)/(shot+'.png'));bpy.ops.render.render(write_still=True)


if 'Yuzu' in args:exec(open('macro.py',encoding='utf-8-sig').read())
if 'guided' in args:exec(open('guided.py',encoding='utf-8-sig').read())
