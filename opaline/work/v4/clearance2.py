import sys,json
sys.path.insert(0,'../deps')
from scipy.spatial import cKDTree
import life,numpy as np
D=json.load(open('pieces/index.json'))
def get(pat,sel,step):
 q={}
 for i,(name,k,n,f) in enumerate(D):
  if not name.startswith(pat):continue
  d=np.load('pieces/'+str(i)+'.npz')
  v=d['v']; import offset; offset.reshape(name,v)
  z=sel(*v.T)
  u=v[z][::step]
  if len(u):q[i]=dict(v=u,**life.motion(name,u))
 return q
def pos(a,j):
 def one(d):
  p=d['v'].copy()
  for k in d:
   if k.startswith('key_'):p+=d[k]*life.tracks[k[4:]][j]
  return p
 return np.vstack([one(d) for d in a.values()])
def test(A,B):
 for j in [0,40,80,120,160,200,240,280,320,360,400,440]:
  a=pos(A,j);b=pos(B,j);d=cKDTree(a).query(b,distance_upper_bound=4)[0]
  inside=b[d<1.45]
  print(j,len(inside),round(float(d.min()),2),np.round(inside.min(0)) if inside.size else '',np.round(inside.max(0)) if inside.size else '')
print('Tail clearance by frame')
test(get(('12','13','28'),lambda x,y,z:z>560,2),get('19',lambda x,y,z:z>585,2))
print('Wing clearance by frame')
test(get(('23','24','25','26'),lambda x,y,z:(abs(x)>75)&(y>60)&(z<420),3),get(('17','18'),lambda x,y,z:abs(x)>96,3))

