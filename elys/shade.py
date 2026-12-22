import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
# Multi-scale surface density in rest pose. Smooth per-vertex tint keeps contact areas legible.
def bake(data):
 names=[n[:-2] for n in data if n.endswith('_v') and not n.startswith(('Iris','Lower','Lash','Eyes','Brow','Lips'))]
 xyz=np.concatenate([data[n+'_v'] for n in names])
 step=1.58
 low=xyz.min(0)-18
 ij=(xyz-low)/step
 shape=tuple((ij.max(0)+14).astype(int))
 field=np.zeros(shape,np.float32)
 field[tuple(np.rint(ij).astype(int).T)]=1
 for name in names:
  v=data[name+'_v'];f=data[name+'_f']
  a,b,c=[v[f[:,i]] for i in range(3)]
  p=np.round(((a+b+c)/3-low)/step).astype(int)
  field[tuple(p.T)]=1
 occ=np.zeros(len(xyz))
 for sigma,scale,base in [(1.6,.49,.28),(4.35,.51,.156)]:
  fog=gaussian_filter(field,sigma,truncate=2.7)
  q=map_coordinates(fog,ij.T,order=1)
  occ+=scale*np.clip((q-base)*3.34,0,1)
 i=0
 for name in names:
  rgb=data[name+'_c']
  ao=occ[i:i+len(rgb)];i+=len(rgb)
  scale=.27 if name=='Face' else .34 if name.startswith(('Ear','Drop','Palm','Digit','Jewels')) else 1
  if name.startswith(('Sleeve','Hoodie')):scale=.73
  if name=='Silk':scale=.47
  rgb*=1-ao[:,None]*scale*[.23,.273,.148]
  if name=='Hoodie':
   x,y,z=data[name+'_v'].T
   under=np.exp(-((abs(x)-22)/3.6)**2-((y-242)/28)**2)*(z>21)*(z<51)
   rgb*=1-under[:,None]*[.039,.049,.03]
 print('Ambient volume',shape,'sample levels',np.percentile(occ,[10,50,90]))

