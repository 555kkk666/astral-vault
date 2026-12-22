hero=new('Cold yuzu • product study')
hero.location=(.678,5.82,1.308)
hero.rotation_euler=(.12,-.17,-1.735)
for g in ['Inspection','Ring pull','Open']:
 G[g].parent=hero
 for o in O[g]:
  o.hide_render=False;o.hide_set(False)
G['Ring pull'].location=(0,0,.0618)
for o in O['Ring pull']:o.location.z=-.0618
G['Ring pull'].rotation_euler.x=.41
G['Ring pull'].location.y=-.001
macro=cam('04 • Yuzu',(.324,5.83,1.438),hero.location+Vector((0,0,.009)),45)
macro.data.dof.use_dof=True;macro.data.dof.focus_distance=.353;macro.data.dof.aperture_fstop=10.5
for i in range(94):
 t=random.uniform(0,1);z=.061+t*random.uniform(0.01,.059)
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.00015,.00093))
 o=bpy.context.object;o.data.materials.append(M['beads']);o.parent=hero;o.location=(random.gauss(0,.013)*t,-.011+random.gauss(0,.018)*t,z)
for y,z,w in [(5.63,1.495,1.32),(6.03,1.446,.77)]:
 ob=lamp('Reflection card',(.535,y,z),'e4f9ff',w,.05,'AREA')
 ob.data.shape='RECTANGLE';ob.data.size_y=.317;ob.rotation_euler=(hero.location-ob.location).to_track_quat('-Z','Y').to_euler()
sc.camera=macro;sc.render.filepath=str((dest if quality else root)/'Yuzu.png');bpy.ops.render.render(write_still=True)
