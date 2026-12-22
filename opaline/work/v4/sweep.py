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
  v=d['v']
  z=sel(*v.T)
  q[i]={k:d[k][z][::step] for k in d.files if k.startswith('key') or k=='v'}
 return q
def pos(a,j):
 def one(d):
  p=d['v'].copy()
  for k in d:
   if k.startswith('key_'):p+=d[k]*life.tracks[k[4:]][j]
  return p
 return np.vstack([one(d) for d in a.values()])
def test(A,B):
 for j in range(451):
  a=pos(A,j);b=pos(B,j);d=cKDTree(a).query(b,distance_upper_bound=4)[0]
  inside=b[d<1.45]
  if len(inside) or j%50==0:print(j,len(inside),round(float(d.min()),2),np.round(inside.min(0)) if inside.size else '',np.round(inside.max(0)) if inside.size else '')
print('Tail clearance by frame')
test(get(('12','13','28'),lambda x,y,z:(z>575)&(x<60)&(y>100),2),get('19',lambda x,y,z:(z>585)&(y>105),2))
print('Wing clearance by frame')
test(get(('23','24','25','26'),lambda x,y,z:(abs(x)>75)&(y>60)&(z<406),3),get(('17','18'),lambda x,y,z:(abs(x)>96)&(abs(x)<182)&(z>202),3))
