import bpy,os,sys,json,numpy as np,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
final='save' in args or 'extra' in args
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
scene.cycles.device='CPU' if 'cpu' in args else 'GPU'
scene.cycles.samples=86 if final else (3 if 'cpu' in args else 12)
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPTIX'
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=True
scene.render.use_persistent_data=True
scene.cycles.max_bounces=5
scene.cycles.use_auto_tile=False
scene.cycles.adaptive_threshold=.022
scene.cycles.diffuse_bounces=1
scene.view_settings.exposure=-.49
scene.cycles.glossy_bounces=3
scene.cycles.sample_clamp_indirect=3
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.use_persistent_data=True
scene.world=bpy.data.worlds.new('Cyclorama')
scene.world.use_nodes=True
def node(T,kind,x,y):
 a=T.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
def link(T,a,j,b,k):T.links.new(a.outputs[j],b.inputs[k])
T=scene.world.node_tree
T.nodes.clear()
o=node(T,'OutputWorld',520,0);mx=node(T,'MixShader',270,0);link(T,mx,0,o,0)
a=node(T,'Background',0,100);a.inputs[0].default_value=(.46,.45,.58,1);a.inputs[1].default_value=.39
b=node(T,'Background',0,-100);b.inputs[0].default_value=(.136,.103,.229,1)
link(T,a,0,mx,1);link(T,b,0,mx,2)
lightpath=node(T,'LightPath',0,400);link(T,lightpath,0,mx,0)
tex=node(T,'TexCoord',-850,-260)
dis=node(T,'VectorMath',-640,-260);dis.operation='DISTANCE';dis.inputs[1].default_value=(.5,.59,0)
link(T,tex,'Window',dis,0)
r=node(T,'ValToRGB',-380,-260);r.color_ramp.elements[0].color=(.24,.177,.355,1);r.color_ramp.elements[1].color=(.037,.025,.077,1);r.color_ramp.elements[1].position=.75
link(T,dis,'Value',r,0);link(T,r,0,b,0)
mats={}
for key,(rough,metal,em,coat,sheen) in {'skin':(.56,0,.214,.02,0),'ink':(.71,0,.30,0,0),'eye':(.35,0,.43,0,0),'shine':(.29,0,1.2,0,0),'hair':(.379,.073,.024,.151,.188),'brocade':(.43,.033,.022,.08,.23),'silk':(.39,.045,.032,.03,.29),'pearl':(.285,.28,.02,.35,.09),'horn':(.33,.18,.01,.18,.12),'metal':(.245,.78,.045,.21,0),'jewel':(.18,.54,.09,.4,0),'wing':(.46,.156,.172,.24,.16),'lining':(.51,0,.03,0,.15),'sole':(.46,.17,.01,0,0)}.items():
 mat=mats[key]=bpy.data.materials.new(key.title()+'  /  Opaline')
 mat.use_nodes=True
 T=mat.node_tree;P=T.nodes.get('Principled BSDF')
 src=node(T,'VertexColor',-620,230);src.layer_name='Tint'
 link(T,src,0,P,'Base Color')
 link(T,src,0,P,'Emission Color')
 for k,v in [('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Sheen Weight',sheen),('Emission Strength',em),('Specular IOR Level',.09 if key in ('ink','eye','skin') else .39)]:P.inputs[k].default_value=v
 if key in ('skin','silk','hair','wing','horn','pearl'):
  noise=node(T,'TexNoise',-607,-80);noise.inputs['Scale'].default_value=850 if key=='silk' else 450
  noise.inputs['Detail'].default_value=2.
  bump=node(T,'Bump',-342,-80);bump.inputs['Strength'].default_value=.17 if key=='silk' else .067;bump.inputs['Distance'].default_value=.00029
  link(T,noise,0,bump,'Height');link(T,bump,0,P,'Normal')
 if key=='brocade':
  src.location=(-900,361)
  tex=node(T,'TexImage',-1200,80);tex.image=bpy.data.images.load(os.path.abspath('Jasmine.png'));tex.image.pack()
  norm=node(T,'TexImage',-1200,-247);norm.image=bpy.data.images.load(os.path.abspath('Satin.png'));norm.image.colorspace_settings.name='Non-Color';norm.image.pack()
  vec=node(T,'TexCoord',-1460,127)
  link(T,vec,'UV',tex,0);link(T,vec,'UV',norm,0)
  bump=node(T,'NormalMap',-763,-198);bump.inputs['Strength'].default_value=.62
  link(T,norm,0,bump,'Color');link(T,bump,0,P,'Normal')
  color=node(T,'MixRGB',-491,247);color.blend_type='MULTIPLY';color.inputs[0].default_value=1
  link(T,src,0,color,1);link(T,tex,0,color,2);link(T,color,0,P,'Base Color')
  gloss=node(T,'MapRange',-439,-71);gloss.inputs[1].default_value=.775;gloss.inputs[2].default_value=1.
  gloss.inputs[3].default_value=.47;gloss.inputs[4].default_value=.268
  link(T,tex,0,gloss,0);link(T,gloss,0,P,'Roughness')
 if key=='skin':
  P.inputs['Subsurface Weight'].default_value=.095;P.inputs['Subsurface Scale'].default_value=.005
 if key in ('pearl','silk','brocade','horn'):P.inputs['Coat Tint'].default_value=(1,.84,.99,1)
def col(name):
 x=bpy.data.collections.get(name)
 if not x:x=bpy.data.collections.new(name);scene.collection.children.link(x)
 return x
def obj(n,d,c):
 ob=bpy.data.objects.new(n,d);col(c).objects.link(ob);return ob
morphs=[]
def world(v):return Vector((v[0]*.0018,v[1]*.0018,(960-v[2])*.0018))
for j,(name,key,n,k) in enumerate(json.load(open('pieces/index.json'))):
 d=np.load('pieces/%d.npz'%j)
 xyz=d['v'].copy();xyz[:,2]=960-xyz[:,2];xyz*=.0018
 faces=d['f'][:,::-1].copy()
 mesh=bpy.data.meshes.new(name+' • '+key)
 mesh.vertices.add(n);mesh.vertices.foreach_set('co',xyz.ravel())
 mesh.loops.add(4*k);mesh.loops.foreach_set('vertex_index',faces.ravel())
 mesh.polygons.add(k);mesh.polygons.foreach_set('loop_start',np.arange(k,dtype='i')*4)
 mesh.update(calc_edges=True)
 if key=='brocade':
  uv=mesh.uv_layers.new(name='Jacquard')
  values=d['uv'];values[:,1]=1-values[:,1]
  uv.data.foreach_set('uv',values[faces].astype('f').ravel())
 mcol=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
 ao=np.load('ao/%d.npy'%j) if final or 'baked' in args else np.zeros(n,'f')
 strength=.15 if key=='skin' else (.39 if key in ('hair','pearl','horn') else .314)
 tint=d['c']*(1-np.clip(ao[:,None]-.065,0,1)*strength*np.array([.40,.51,.33]))
 mcol.data.foreach_set('color_srgb',np.column_stack((tint,np.ones(n))).astype('f').ravel())
 mesh.polygons.foreach_set('use_smooth',np.full(k,key!='jewel',dtype=bool))
 mesh.materials.append(mats[key]);ob=obj(mesh.name,mesh,name)
 if any(s.startswith('key_') for s in d.files):
  basis=ob.shape_key_add(name='Basis',from_mix=False)
  for keyname in d.files:
   if not keyname.startswith('key_'):continue
   kn=keyname[4:]
   raw=d[keyname].copy()
   raw[:,2]*=-1
   ctrl=ob.shape_key_add(name=kn,from_mix=False)
   ctrl.data.foreach_set('co',(xyz+raw*.0018).ravel())
   morphs.append(ctrl)
 if name.startswith(('11','12','13','17','18','19','21','28')) and key in ('silk','brocade','lining','wing'):
  mod=ob.modifiers.new('Silk edge','SOLIDIFY');mod.thickness=.00084;mod.offset=0
 if key in ('shine','ink','eye'):ob.visible_shadow=False
def soft(name,loc,power,size,color,target=(0,0,400)):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color
 o=obj(name,l,'90  ·  Lighting');o.location=world(loc);o.rotation_euler=(world(target)-o.location).to_track_quat('-Z','Y').to_euler()
soft('Ivory',(-620,-750,-360),69,1.09,(1,.918,.879))
soft('Iris',(650,-520,240),18,1.38,(.72,.82,1))
soft('Peach',(0,-650,770),11,1.45,(1,.74,.79))
soft('Moon',(410,440,-160),48,1,(1,.905,.993))
soft('Sky',(-430,580,610),39,1,(.71,.77,1))
soft('Beauty',(-100,-560,80),6,.85,(1,.925,.855),(0,-35,129))
def camera(name,az,elev,cx,cy,cz,height,width,H):
 d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=height*.0018*max(1,width/H)
 o=obj(name,d,'91  ·  Cameras')
 a=math.radians(az);b=math.radians(elev)
 cen=world([cx,cy,cz]);o.location=cen+Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*5
 o.rotation_euler=(cen-o.location).to_track_quat('-Z','Y').to_euler()
 return o,width,H
cams={'face':camera('Cam • Bloom',-6,1.5,-5,-15,121,252,1152,1152),'profile':camera('Cam • Filigree',-65,2,0,0,135,305,900,900),'hero':camera('Cam • Opal',-16,3,0,15,478,1030,920,1380),'front':camera('Cam • Dawn',0,0,0,0,480,1030,870,1450),'back':camera('Cam • Dusk',180,0,0,0,480,1030,870,1450),'side':camera('Cam • Lilac',-90,0,0,48,480,1030,870,1450),'bust':camera('Cam • Lace',-22,2,0,-14,213,446,1100,1200),'tail':camera('Cam • Plume',132,4,0,80,478,1030,920,1380)}
cams.update({'hand':camera('Cam • Wrist',-16,3,-174,-62,430,160,950,1040),'silk':camera('Cam • Brocade',-11,0,0,-28,342,332,1270,1050),'heel':camera('Cam • Slippers',-36,9,0,-22,865,242,929,1030),'detail':camera('Cam • Braids',159,2,0,94,203,434,1200,1260),'scale':camera('Cam • Nacre',194,2,-33,181,647,605,905,1210)})
cams.update({'wink':camera('Cam • Wink',-8,1,-5,-30,123,263,1120,1120),'laugh':camera('Cam • Laugh',17,1,-4,-10,138,294,1120,1120),'spread':camera('Cam • Pinions',-164,4,0,93,475,1041,920,1380),'half':camera('Cam • Blink',-2,2,-4,-14,137,160,940,880)})
def setcam(cam,q=1):
 scene.camera,w,h=cams[cam];scene.render.resolution_x=int(w*q);scene.render.resolution_y=int(h*q);scene.render.resolution_percentage=100
setcam('hero',2)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.overlay.show_overlays=False;s.shading.color_type='VERTEX';s.shading.light='STUDIO';s.shading.studio_light='paint.sl';s.shading.show_cavity=True;s.shading.cavity_type='WORLD'
  s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=1
if 'save' in args:
 scene.render.filepath='//Opaline_'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('../../outputs/V4/Opaline.blend'),compress=True)
for cam in args:
 if cam not in cams:continue
 for ctrl in morphs:
  ctrl.value={'spread':{'Spread':1,'Fold':1,'TailArc':1,'TailCurl':.4,'Hem':1,'Ripple':.7,'Wisps':1},'wink':{'BlinkR':1,'Smile':.69,'Breath':.55},'laugh':{'BlinkR':1,'BlinkL':1,'Smile':.25},'half':{'BlinkL':.48,'BlinkR':.48,'Smile':1}}.get(cam,{}).get(ctrl.name,0)
 setcam(cam,2 if final else .77)
 scene.render.filepath=os.path.abspath(('../../outputs/V4/' if final else '')+cam+'.png')
 bpy.ops.render.render(write_still=True)

