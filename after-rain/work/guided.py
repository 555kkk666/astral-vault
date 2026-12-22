# Bake recorded controller transforms onto editable Blender objects.
from mathutils import Quaternion
sc.render.resolution_percentage=100;sc.cycles.samples=64;sc.render.resolution_x=1920;sc.render.resolution_y=1080
motion=json.load(open('motion.json'));sc.frame_end=len(motion)
walk.animation_data_clear();G['Head'].animation_data_clear();G['Chuo line'].animation_data_clear()
walk.name='00 • Guided walk | 36 s';walk.data.sensor_fit='VERTICAL';walk.data.sensor_height=24
walk.data.dof.use_dof=True;walk.data.dof.aperture_fstop=6.3
walk.data.clip_start=.017
hero=new('Yuzu | inspection');hero.empty_display_size=.05
for g in ['Inspection','Ring pull','Open','Seal']:
 G[g].parent=hero
G['Ring pull'].location.z=.0618
for obj in O['Ring pull']:obj.location.z=-.0618
for g in ['Inspection','Ring pull','Seal','Open','Dispensed']:
 for obj in O[g]:obj.hide_set(False)
def key(o,field,f):o.keyframe_insert(data_path=field,frame=f)
prevrot={}
def pose(o,tr,f):
 o.rotation_mode='QUATERNION';o.location=tr[:3]
 q=Quaternion([tr[6],*tr[3:6]])
 if o in prevrot and q.dot(prevrot[o])<0:q.negate()
 prevrot[o]=q;o.rotation_quaternion=q
 key(o,'location',f);key(o,'rotation_quaternion',f)
def show(o,vis,f):
 if f==1 or vis==o.hide_render:
  o.hide_render=not vis;o.hide_viewport=not vis
  key(o,'hide_render',f);key(o,'hide_viewport',f)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.00072)
seed=bpy.context.object;seed.data.materials.append(M['beads']);seed.name='Effervescence'
balls=[seed]+[new('Effervescence',seed.data) for i in range(144)]
for obj in balls:show(obj,False,1)
for f,d in enumerate(motion,1):
 pose(walk,d['cam'],f);pose(G['Head'],d['head'],f)
 walk.data.lens=12/math.tan(math.radians(d['fov']/2));key(walk.data,'lens',f)
 dof=walk.data.dof
 if d['canSeen']:dist=max(.12,(Vector(d['cam'][:3])-Vector(d['can'][:3])).length-.021)
 elif d['state'] in ['drop','tray']:dist=1.16
 elif 4.75<f/24<10.21:dist=max(.5,(Vector(d['cam'][:3])-Vector(d['head'][:3])).length)
 elif 11.5<f/24<18:dist=max(.59,(Vector(d['cam'][:3])-Vector((1.37,6,1.47))).length)
 else:dist=5.4
 dof.focus_distance=dist;key(dof,'focus_distance',f)
 G['Chuo line'].location.x=d['train'];key(G['Chuo line'],'location',f)
 if d['canSeen']:
  pose(hero,d['can'],f);G['Ring pull'].rotation_euler.x=d['tab'];key(G['Ring pull'],'rotation_euler',f)
 if d['dropSeen']:pose(G['Dispensed'],d['drop'],f)
 if f in range(362,397):
  G['Button 0'].location.x=d['button'];key(G['Button 0'],'location',f)
 for g in ['Inspection','Ring pull','Open','Seal','Dispensed']:
  on=d['dropSeen'] if g=='Dispensed' else d['canSeen'] and (g!='Seal' or d['seal']) and (g!='Open' or not d['seal'])
  for obj in O[g]:show(obj,on,f)
 if 21<f/24<23:
  for j,obj in enumerate(balls):
   show(obj,j<len(d['parts']),f)
   if j<len(d['parts']):
    p=d['parts'][j];obj.location=p[:3];obj.scale=(p[3],)*3
    key(obj,'location',f);key(obj,'scale',f)
for f,n in [(1,'Lanterns'),(138,'Kuro'),(288,'Aozora'),(368,'Selection'),(389,'Delivery'),(421,'Inspection'),(525,'Opening'),(708,'Chuo line')]:
 sc.timeline_markers.new(n,frame=f)
strip=sc.sequence_editor_create().strips.new_sound('After Rain • binaural walk',str(root/'tour.wav'),1,1)
sc.sync_mode='AUDIO_SYNC';sc.camera=walk;sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');walk.select_set(True);bpy.context.view_layer.objects.active=walk
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'After Rain.blend'),compress=True)
print('Baked timeline',sc.frame_end,'frames','Sound packed',bool(strip.sound.packed_file))

