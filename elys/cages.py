# Sparse guide and fabric topology, using the same units as geometry.py.
import json,subprocess
class Proxy:
 def __init__(self):
  self.pts=[];self.edges=[];self.weights={}
 def add(self,kind,parent,p,mass,k,damp,gravity,drag,limit,phase=0,front=0,back=0):
  i=len(self.pts)
  name='Dyn'+kind+str(i).zfill(3)
  a=world(p)
  self.pts.append(dict(name=name,kind=kind,parent=parent,xyz=a.tolist(),mass=mass,k=k,damp=damp,gravity=gravity,drag=drag,limit=limit,phase=phase,front=front,back=back))
  bone(name,p,np.array(p)+[0,0,-4],parent)
  return i
 def link(self,i,j,k):
  a,b=self.pts[i],self.pts[j]
  if a['mass'] or b['mass']:
   self.edges.append([int(i),int(j),k,np.linalg.norm(np.subtract(a['xyz'],b['xyz']))])
 def line(self,ids):
  for j in range(1,len(ids)):
   self.link(ids[j-1],ids[j],.83)
   if j>=2:self.link(ids[j-2],ids[j],.095)
 def surface(self,ids):
  for i,row in enumerate(ids):
   for j,q in enumerate(row):
    self.link(q,row[j-1],.28)
    self.link(q,row[j-2],.037)
    if i:
     self.link(q,ids[i-1][j],.24)
     self.link(q,ids[i-1][j-1],.095)
     self.link(row[j-1],ids[i-1][j],.095)
    if i>=2:self.link(q,ids[i-2][j],.045)
 def bind(self,obj,rows,cols,ids,index):
  # periodic bilinear cage coordinates, at most four weights per point
  a=np.asarray(ids);r=np.clip(rows,0,len(a)-1-1e-6)
  i=r.astype(int);j=cols.astype(int)%a.shape[1];j2=(j+1)%a.shape[1]
  y=r-i;x=cols%1
  handles=np.stack([a[i,j],a[i,j2],a[i+1,j],a[i+1,j2]],1)
  w=np.stack([(1-y)*(1-x),(1-y)*x,y*(1-x),x*y],1)
  vals=np.rint(w*128).astype(int)
  vals[np.arange(len(vals)),w.argmax(1)]+=128-vals.sum(1)
  self.weights[obj]=(index,handles,vals)
 def cloth(self):
  levels=[203,243,284,323,359,393,424]
  cols=12;ids=[]
  for i,Y in enumerate(levels):
   row=[];rx=[52,62,60,72,81,81,75][i];rz=[40,50,48,53,58,60,54][i]
   for j in range(cols):
    a=j*2*pi/cols
    row.append(self.add('Cloth',['Chest','Chest','Spine','Spine','Pelvis','Pelvis','Pelvis'][i],[rx*sin(a),Y,rz*cos(a)],0 if i==0 else 1,320-i*31,10,.29,1.8+i*.82,.006+i*.0028,a*.7-i*.22))
   ids.append(row)
  self.surface(ids)
  x,y,z=d['Hoodie_v'].T
  self.bind('Hoodie',np.interp(y,levels,range(len(ids))),np.arctan2(x,z)*cols/(2*pi)%cols,ids,np.arange(len(x)))
  for side,num in [('.L',174),('.R',133)]:
   name='Sleeve'+side;verts=d[name+'_v'][:112*num].reshape(num,112,3)
   ids=[];cols=8
   for i in range(9):
    u=i/8;row=[]
    parent='Chest' if i==0 else 'Arm'+side+('.0' if i<(5 if side=='.L' else 6) else '.1')
    for j in range(cols):
     p=verts[round(u*(num-1)),j*14]
     row.append(self.add('Sleeve',parent,p,0 if i in [0,8] else 1,400,13,.52,3.4,.014 if i!=4 else .008,i*.21+j*.19))
    ids.append(row)
   self.surface(ids)
   self.bind(name,np.linspace(0,8,num).repeat(112),np.tile(np.arange(112)/14,num),ids,np.arange(112*num))
 def guides(self):
  self.hair=[]
  for sign in [1,-1]:
   for k in range(6):
    if k<3:
     angle=[.29,.94,1.38][k]
     h=[112,154,201,254,311,360,415]
     pos=[[sign*sin(angle)*r,y,-cos(angle)*rr-13] for y,r,rr in zip(h,[48,56,77,90,92,98,105],[49,60,75,84,97,97,88])]
     parents=['Head','Head','Neck','Chest','Chest','Chest','Chest']
    elif k<5:
     h=[114,146,174,205,231,254]
     pos=[[sign*(x+(-6 if k==3 else 5)),y,z] for x,y,z in zip([39,40,39,44,42,43],h,[33,38,49,60,64,66])]
     parents=['Head','Head','Neck','Chest','Chest','Chest']
    else:
     h=[60,83,101,122];pos=[[sign*x,y,z] for x,y,z in zip([11,16,18,22],h,[43,52,49,44])];parents=['Head']*4
    row=[]
    for j,p in enumerate(pos):
     u=j/(len(pos)-1)
     root=k==5
     w=(.0038 if root else .045 if k>=3 else .079)
     row.append(self.add('Fringe' if root else 'Hair',parents[j],p,0 if j==0 else .6+u*.39,(1150 if root else 380-287*u)*(1+.14*(k%3)),12 if root else 7.8,.19 if root else .33,1.9 if root else 6.9+u*2.8,w*u**1.16,.3*k-.83*u+.3*sign,.002 if root else .006 if k>=3 else 0,.01 if k<3 else 0))
    self.line(row)
    self.hair.append((sign*(k+1),h,[self.pts[q]['name'] for q in row]))
   row=[]
   for i,(x,y,z) in enumerate([(16,191,47),(19,210,56),(21,228,61),(22,248,61),(21,266,57),(21,279,57)]):
    row.append(self.add('Cord','Chest' if i<4 else 'Spine',[sign*x,y,z],0 if not i else 1,137,6.7,.85,4.5,.006*i,sign*.47,.0016))
   self.line(row)
   self.hair.append((sign*7,[191,210,228,248,266,279],[self.pts[q]['name'] for q in row]))
 def apply(self,obj,ob):
  index,handles,weights=self.weights[obj]
  for q in np.unique(handles):
   r,j=np.where(handles==q);w=weights[r,j]
   vg=ob.vertex_groups.new(name=self.pts[q]['name'])
   for val in np.unique(w):
    if val:vg.add(index[r[w==val]].tolist(),float(val)/128,'REPLACE')
 def bake(self):
  points=self.pts;rest=np.array([p['xyz'] for p in points])
  parents=sorted(set(p['parent'] for p in points))
  ix=[parents.index(p['parent']) for p in points]
  mats=[]
  for f in range(1,181):
   sc.frame_set(f)
   mats.append([np.asarray(rig.pose.bones[key].matrix@rig.data.bones[key].matrix_local.inverted()) for key in parents])
  mats=np.array(mats)[:,ix]
  anchors=np.einsum('fnij,nj->fni',mats[:,:,:3,:3],rest)+mats[:,:,:3,3]
  model=dict(points=points,edges=self.edges,frames=np.round(anchors.reshape(180,-1),7).tolist())
  with open('anchors.json','w') as h:json.dump(model,h,separators=(',',':'))
  subprocess.run(['node','dynamics.cjs'],check=True)
  delta=np.array(json.load(open('motion.json'))).reshape(180,len(points),3)
  assert np.isfinite(delta).all()
  local=np.einsum('fnji,fnj->fni',mats[:,:,:3,:3],delta)
  for kind in sorted(set(p['kind'] for p in points)):
   subset=delta[:,[j for j,p in enumerate(points) if p['kind']==kind]]
   print('DYNAMICS',kind,subset.shape[1],round(np.linalg.norm(subset,axis=2).max()*1000,2),'mm; travel',round(np.linalg.norm(np.ptp(subset,axis=0),axis=1).max()*1000,2),'mm')
  for i,p in enumerate(points):
   if not p['mass']:continue
   pb=rig.pose.bones[p['name']]
   for f in range(180):
    pb.location=local[f,i];pb.keyframe_insert('location',frame=f+1,group=p['name'])
  print('SOLVER',len(points),len(self.edges))

