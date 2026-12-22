import sys,os,numpy as np,struct,json,time
sys.path.insert(0,'../deps')
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from pathlib import Path
start=time.time()
D=json.load(open('pieces/index.json'))
sc=EmbreeScene()
meshes=[]
def geom(j):
 d=np.load('pieces/%d.npz'%j)
 v=d['v']
 f=d['f']
 return v,d['c'],np.concatenate([f[:,[0,1,2]],f[:,[2,3,0]]])
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
for j,(name,m,n,k) in enumerate(D):
 if m in ('shine','ink','eye'):continue
 v,c,f=geom(j)
 meshes.append(TriangleMesh(sc,v,f))
print('BVH',sc.run(np.zeros((1,3),'f'),np.ones((1,3),'f'),query='DISTANCE'),time.time()-start,flush=True)
rng=np.random.default_rng(783)
def ambient(v,N,n=32):
 # stratified cosine hemisphere
 u=unit(np.cross(N,np.where(abs(N[:,2:3])<.82,np.array([0,0,1],'f'),np.array([1,0,0],'f'))))
 vv=np.cross(N,u)
 o=np.ascontiguousarray(v+.155*N)
 shift=rng.uniform(0,2*np.pi,(len(o),1)).astype('f')
 occ=np.zeros(len(v),'f')
 for i in range(n):
  z=((i+.5)/n)**.5
  h=(1-z*z)**.5
  a=shift+2.399963*i
  d=np.ascontiguousarray(np.cos(a)*h*u+np.sin(a)*h*vv+z*N,'f')
  hit=sc.run(o,d,query='DISTANCE')
  occ+=np.maximum(0,1-hit/49)**2
 return occ/n
G=dict(asset={'version':'2.0','generator':'Opaline • Atelier'},scenes=[{'nodes':[]}],scene=0,nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[])
blob=bytearray()
def accessor(a,mode=34962,norm=False,box=False):
 while len(blob)%4:blob.extend(b'\0')
 view=len(G['bufferViews'])
 G['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,target=mode))
 if mode is None:del G['bufferViews'][-1]['target']
 blob.extend(a.tobytes())
 q=dict(bufferView=view,count=len(a),type='SCALAR' if a.ndim==1 else 'VEC%d'%a.shape[1],componentType={'f':5126,'B':5121,'H':5123,'I':5125}[a.dtype.char])
 if norm:q['normalized']=True
 if box:q.update(min=a.min(0).tolist(),max=a.max(0).tolist())
 G['accessors'].append(q)
 return len(G['accessors'])-1
M={}
G['samplers']=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)]
G['images']=[]; G['textures']=[]
for idx,name in enumerate(('Jasmine','Satin')):
 while len(blob)%4:blob.append(0)
 part=Path(name+'.png').read_bytes()
 G['images'].append(dict(name=name,bufferView=len(G['bufferViews']),mimeType='image/png'))
 G['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(part)))
 G['textures'].append(dict(sampler=0,source=idx))
 blob.extend(part)
import life
action=dict(name='Opaline · Idle',samplers=[],channels=[])
G['animations']=[action]
tidx=accessor(life.times,mode=None)
G['accessors'][tidx].update(min=[0],max=[15])
sampler_map={}
os.makedirs('ao',exist_ok=True)
for j,(name,m,n,k) in enumerate(D):
 v,c,f=geom(j)
 a,b,d=v[f[:,0]],v[f[:,1]],v[f[:,2]]
 norm=unit(np.cross(b-a,d-a))
 N=np.zeros_like(v)
 for i in range(3):np.add.at(N,f[:,i],norm)
 N=unit(N);N[np.linalg.norm(N,axis=-1)<.1]=[0,0,1]
 fn='ao/%d.npy'%j
 if 'cached' in sys.argv and not name.startswith('13  ·  Cascades 2') and os.path.exists(fn):ao=np.load(fn)
 elif m in ('ink','eye','shine'):ao=np.zeros(n,'f')
 else:
  ao=ambient(v,N)
  # one ring bilateral smoothing
  for i in range(2):
   ne=np.zeros(n,'f');ct=np.zeros(n,'f')
   for h in range(3):
    for l in (1,2):
     ix=f[:,h];iy=f[:,(h+l)%3]
     wt=1/(1+np.linalg.norm(v[ix]-v[iy],axis=1)*.45)
     np.add.at(ne,ix,ao[iy]*wt)
     np.add.at(ct,ix,wt)
   ao=(ao*4+ne)/(ct+4)
 np.save(fn,ao)
 weight={'skin':.55,'wing':.69,'horn':.89,'pearl':.79,'metal':.66,'hair':.86}.get(m,1)
 if name.startswith('01'):weight=.21
 if name.startswith('14'):weight=.34
 col=c*(1-np.clip((ao-.035)[:,None],0,1)*np.array([.40,.48,.32])*weight)
 col=np.clip(col,0,1)
 col=np.where(col<.04045,col/12.92,((col+.055)/1.055)**2.4)
 if m not in M:
  metal,rough={'metal':(.53,.28),'jewel':(.35,.2),'pearl':(.16,.32),'hair':(.06,.42),'wing':(.04,.52),'horn':(.12,.38),'eye':(0,.63),'skin':(0,.81),'ink':(0,.85)}.get(m,(.02,.51))
  M[m]=len(G['materials'])
  G['materials'].append(dict(name=m,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=metal,roughnessFactor=rough)))
 if m=='brocade':
   G['materials'][M[m]]['normalTexture']=dict(index=1,scale=.64)
   G['materials'][M[m]]['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
 v[:,2]=960-v[:,2];v=v[:,[0,2,1]]*.0018;v[:,2]*=-1
 N=N[:,[0,2,1]];N[:,1:]*=-1
 rgba=np.round(np.column_stack([col,np.ones(n)])*255).astype('B')
 ids=f[:,::-1].astype('H' if n<65535 else 'I').ravel()
 p=dict(attributes=dict(POSITION=accessor(v,box=True),NORMAL=accessor(N),COLOR_0=accessor(rgba,norm=True)),indices=accessor(ids,34963),material=M[m])
 if m=='brocade':p['attributes']['TEXCOORD_0']=accessor(np.load('pieces/%d.npz'%j)['uv'])
 G['meshes'].append(dict(name=name+' • '+m,primitives=[p]));G['nodes'].append(dict(name=name+' • '+m,mesh=j))
 with np.load('pieces/%d.npz'%j) as arc:
  names=tuple(tag[4:] for tag in arc.files if tag.startswith('key_'))
  if names:
   G['meshes'][-1].update(extras=dict(targetNames=names),weights=[0.]*len(names))
   p['targets']=[]
   for tag in names:
    move=arc['key_'+tag][:,[0,2,1]]*.0018
    move[:,1:]*=-1
    move=np.round(move,6)
    p['targets'].append({'POSITION':accessor(move,box=True)})
   if names not in sampler_map:
    values=np.column_stack([life.tracks[t] for t in names]).astype('f')
    sampler_map[names]=len(action['samplers'])
    action['samplers'].append(dict(input=tidx,output=accessor(values.ravel(),mode=None),interpolation='LINEAR'))
   action['channels'].append(dict(sampler=sampler_map[names],target=dict(node=j,path='weights')))
 G['scenes'][0]['nodes'].append(j)
 print(j,name,n,np.mean(ao),round(time.time()-start,2),flush=True)
G['buffers'].append(dict(byteLength=len(blob)))
while len(blob)%4:blob+=b'\0'
js=json.dumps(G,separators=(',',':')).encode()
while len(js)%4:js+=b' '
with open('../../outputs/V4/Opaline.glb','wb') as f:
 f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON'))
 f.write(js);f.write(struct.pack('<I4s',len(blob),b'BIN\0'));f.write(blob)
print('GLB',len(blob),time.time()-start)
