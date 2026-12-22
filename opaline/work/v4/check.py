from pathlib import Path
from PIL import Image
import numpy as np,hashlib,json,struct,base64
out=Path('../../outputs/V4')
raw=(out/'Opaline.glb').read_bytes()
_,ver,total,jl,js=struct.unpack('<4sIII4s',raw[:20])
assert js==b'JSON' and total==len(raw) and ver==2 and _==b'glTF'
D=json.loads(raw[20:20+jl])
def read(n):
 a=D['accessors'][n];b=D['bufferViews'][a['bufferView']]
 q=np.frombuffer(raw,offset=28+jl+b['byteOffset'],dtype={5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']],count={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]*a['count']).reshape(a['count'],-1)
 assert q.nbytes==b['byteLength']
 return q
assert len(D['images'])==2
for img in D['images']:
 v=D['bufferViews'][img['bufferView']];offset=28+jl+v['byteOffset']
 assert raw[offset:offset+8]==bytes.fromhex("89504e470d0a1a0a")
pts=tri=nc=0
for part in D['meshes']:
 p=part['primitives'][0];a=p['attributes']
 v,n,c=[read(a[k]) for k in ('POSITION','NORMAL','COLOR_0')]
 f=read(p['indices'])
 assert len(n)==len(c)==len(v) and f.max()<len(v) and np.isfinite(v).all() and np.isfinite(n).all()
 assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
 if 'TEXCOORD_0' in a:
  uv=read(a['TEXCOORD_0'])
  material=D['materials'][p['material']]
  assert material['name']=='brocade' and 'normalTexture' in material
  assert len(uv)==len(v) and np.isfinite(uv).all()
  nc+=1
 pts+=len(v);tri+=len(f)//3
assert tri==5531160 and pts==2839220
assert nc==8
assert len(D['animations'])==1
anim=D['animations'][0]
names=set()
for ch in anim['channels']:
 data=D['meshes'][ch['target']['node']]
 motion=anim['samplers'][ch['sampler']]
 t=read(motion['input']).ravel()
 assert np.all(np.diff(t)>0) and t[0]==0 and t[-1]==15.
 tags=data['extras']['targetNames'];names.update(tags)
 w=read(motion['output']).reshape(-1,len(tags))
 assert len(w)==len(t) and np.allclose(w[0],w[-1],atol=.0001)
 assert np.max(w)<=1.00001 and np.min(w)>=-.00001
 attrs=data['primitives'][0]
 for k in attrs['targets']:
  assert np.isfinite(read(k['POSITION'])).all() and len(read(k['POSITION']))==len(read(attrs['attributes']['POSITION']))
assert len(names)==13
print('ANIMATION',names,len(anim['channels']))
print('GLB PASS',pts,tri,len(D['meshes']))
s=(out/'Opaline.html').read_bytes()
import gzip
assert gzip.decompress(base64.b64decode(s.split(b'id="embedded" type="application/octet-stream">')[1].split(b'</script>')[0]))==raw
print('Embedded GLB matches.')
for f in ['hero','wink','laugh','spread','profile','tail','front','side','back','bust','face','hand','scale','heel','detail','silk','Opaline-views','Comparison']:
 p=out/(f+'.png')
 with Image.open(p) as im:
  print(p,im.size)
  assert im.size[0]>1500 and im.size[1]>1200
  im.verify()
print('Images OK')

