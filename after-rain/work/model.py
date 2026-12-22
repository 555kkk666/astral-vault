import sys,os
sys.path.insert(0,'libs')
from math import *
import numpy as np, random as R,json,struct
from pathlib import Path
from array import array
R.seed(23);r=R.uniform; pick=R.choice
materials={}; batches={}; lights=[]; obstacles=[]; groups={}; instances=[]
def material(n,c='ffffff',rough=.47,metal=0,emit=0,img=None,nor=None,rm=None,scale=1):
 materials[n]=dict(c=c,r=rough,m=metal,e=emit,img=img,nor=nor,rm=rm,scale=scale)
 return n
def printmat(n,e=0,c='ffffff',met=0):
 if n not in materials:material(n,c,.31,met,e,'art/'+n+'.png')
 return n
for n,k,c,rough,scale in [('road','worn_asphalt','999b9e',.22,4.1),('slab','concrete_wall_004','bfc5ca',.55,2.4),('tile','rectangular_facade_tiles','c5bba6',.33,2.6),('stucco','plastered_wall_02','e0d2bf',.72,3.2),('cedar','japanese_wooden_wall','c49879',.49,2.7),('shutter','painted_metal_shutter','b2b8b4',.4,3.1),('oak','wood_table_001','996948',.34,1.6)]:
 material(n,c,rough,0,0,*['assets/'+k+'_'+suffix+'.jpg' for suffix in ['Diffuse','nor_gl','Rough']],scale)
for name,h in dict(black='111419',rubber='151618',iron='393f42',teal='1d4549',bronze='6f5335',rail='485459',chrome='c6cace',rust='6d3d26',milk='ebe4cf',red='ae2923',orange='f27617',blue='0e4c6c',glass='1b3038',shadow='0d1014',wood='412820',green='244530',copper='a0703b',leaf='a9722a',leaf2='723e1d',cream='ccbf96',yellow='e3ae37',salt='948e7d',vinyl='8c3020',al='dadbda',indigo='1e303c',paint='b7c3c7',soil='21191a').items():
 m=name in ['iron','rail','chrome','bronze','al','copper','rust'];material(name,h,.1 if name in ('glass','chrome') else .21 if name in ('al','teal','red','paint','blue','vinyl') else .42,.87 if m else .05)
for name,c,e in [('led','a2edff',6),('fluor','cefbff',12),('amber','ffc183',3),('warm','ff9654',1.45),('paper','ffd996',.57),('flat','92c6c8',.4),('ruby','ff2d08',5),('lamp','ffbc69',9),('dot','7effce',3),('signal','fd3424',3),('bottle','d4f5ff',1.3)]:material(name,c,.32,0,e)
def group(n='Street',p=(0,0,0),angle=0):
 global G
 G=n
 groups[n]=[p,angle]
group()
def size(m):return materials[m]['scale']
def data(m):
 if (G,m) not in batches:batches[G,m]=(array('f'),array('I'))
 return batches[G,m]
def geom(m,verts,faces):
 v,f=data(m);j=len(v)//5
 v.frombytes(np.asarray(verts,dtype='f').tobytes());f.frombytes((np.asarray(faces,dtype=np.uint32)+j).tobytes())
def quad(m,a,b,c,d,w=1,h=1,u=0,v=0):
 vs,fs=data(m);i=len(vs)//5
 vs.extend((*a,u,v,*b,u+w,v,*c,u+w,v+h,*d,u,v+h));fs.extend((i,i+1,i+2,i,i+2,i+3))
def box(m,x,y,z,w,d,h):
 a,b=x-w*.5,x+w*.5;c,e=y-d*.5,y+d*.5;l,t=z-h*.5,z+h*.5
 k=size(m);W,D,H=w/k,d/k,h/k
 quad(m,(a,c,l),(b,c,l),(b,c,t),(a,c,t),W,H,a/k,l/k)
 quad(m,(b,e,l),(a,e,l),(a,e,t),(b,e,t),W,H,-b/k,l/k)
 quad(m,(b,c,l),(b,e,l),(b,e,t),(b,c,t),D,H,c/k,l/k)
 quad(m,(a,e,l),(a,c,l),(a,c,t),(a,e,t),D,H,-e/k,l/k)
 quad(m,(a,c,t),(b,c,t),(b,e,t),(a,e,t),W,D,a/k,c/k)
 quad(m,(a,e,l),(b,e,l),(b,c,l),(a,c,l),W,D,a/k,-e/k)
def face(m,x,y,z,w,h,ang=0):
 a=cos(ang)*w*.5;b=sin(ang)*w*.5
 quad(m,(x-a,y-b,z-h/2),(x+a,y+b,z-h/2),(x+a,y+b,z+h/2),(x-a,y-b,z+h/2))
def grid(m,points,n,t,caps=False):
 vs,fs=data(m);off=len(vs)//5
 for v in points:vs.extend(v)
 for i in range(t):
  for j in range(n):
   a=off+i*(n+1)+j;b=a+n+1
   fs.extend((a,a+1,b,b,a+1,b+1))
 if caps:
  a=off;b=a+t*(n+1)
  for i in range(1,n-1):fs.extend((a,a+i+1,a+i,b,b+i,b+i+1))
def lathe(m,p,rings,n=24,turn=0,caps=True):
 x,y,z=p
 grid(m,((x-s*sin(a),y+s*cos(a),z+h,i/n,(h-rings[0][0])/max(.00001,rings[-1][0]-rings[0][0])) for h,s in rings for i in range(n+1) for a in [turn+i*tau/n]),n,len(rings)-1,caps)
def egg(m,p,sz,n=14,t=9,rot=0):
 x,y,z=p;w,d,h=sz;C=cos(rot);S=sin(rot)
 grid(m,((x+C*a-S*b,y+S*a+C*b,z+h*sin(v),i/n,j/t) for j in range(t+1) for v in [j*pi/t-pi/2] for i in range(n+1) for a,b in [(w*cos(v)*cos(i*tau/n),d*cos(v)*sin(i*tau/n))]),n,t)
def tube(m,p,q,rad,n=8,end=None,caps=True):
 x,y,z=p;u,v,w=q[0]-x,q[1]-y,q[2]-z
 d=hypot(u,v);l=hypot(d,w)
 if l<.000001:return
 a,b=(-v/d,u/d) if d else (1,0)
 A,B,C=-b*w/l,a*w/l,(u*b-v*a)/l
 grid(m,((X+s*(a*c+A*t),Y+s*(b*c+B*t),Z+s*C*t,i/n,h) for X,Y,Z,s,h in [(*p,rad,0),(*q,end if end!=None else rad,l)] for i in range(n+1) for c,t in [(cos(i*tau/n),sin(i*tau/n))]),n,1,caps)
def line(m,ps,s=.012,n=7):
 for a,b in zip(ps,ps[1:]):tube(m,a,b,s,n,caps=False)
def ring(m,p,rad,s,axis='z',n=40,t=7,ratio=1):
 x,y,z=p
 def pt(a,b):
  u=(rad+s*cos(b))*cos(a);v=(rad*ratio+s*cos(b))*sin(a);w=s*sin(b)
  return (x+u,y+v,z+w) if axis=='z' else (x+w,y+u,z+v) if axis=='x' else (x+v,y+w,z+u)
 grid(m,((*pt(i*tau/n,j*tau/t),i/n,j/t) for j in range(t+1) for i in range(n+1)),n,t)
def light(x,y,z,c,power,radius=.26):
 lights.append([x,y,z,c,power,radius])
def block(x,y,w,d):obstacles.append([x-w/2,y-d/2,x+w/2,y+d/2])
def prop(k,x,y,z,ang=0,scale=1):
 name='PH '+k
 instances.append([name,[x,y,z],ang,scale])
 if name in groups:return
 old=G;group(name)
 folder='assets/'+k+'/';j=json.load(open(folder+k+'.gltf'));buff=open(folder+j['buffers'][0]['uri'],'rb').read()
 def acc(i,n):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]
  return np.frombuffer(buff,dtype=dt,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
 def tex(o):
  if not o:return None
  return folder+j['images'][j['textures'][o['index']]['source']]['uri']
 for nd in j['nodes']:
  if k=='exterior_aircon_unit' and nd['mesh']!=0:continue
  if k=='potted_plant_02' and nd['mesh']==2:continue
  for prim in j['meshes'][nd['mesh']]['primitives']:
   mat=j['materials'][prim['material']];info=mat['pbrMetallicRoughness'];m=mat['name']
   material(m,'ffa040' if k=='plastic_crate_02' else 'ffffff',.49,.25 if 'aircon' in m or 'cover' in m else .03,0,tex(info['baseColorTexture']),tex(mat.get('normalTexture')),tex(info.get('metallicRoughnessTexture')))
   at=prim['attributes'];p=acc(at['POSITION'],3)+(np.array(nd.get('translation',[0]*3)) if k!='exterior_aircon_unit' else 0)
   uv=acc(at['TEXCOORD_0'],2)
   geom(m,np.column_stack((p[:,0],-p[:,2],p[:,1],uv[:,0],1-uv[:,1])),acc(prim['indices'],1))
 if k=='potted_plant_02':lathe('soil',(0,0,0),[(.299,.206),(.302,.206)])
 globals()['G']=old
def finish():
 info=[];total=0
 with open('scene.bin','wb') as out:
  for (g,m),(v,f) in batches.items():
   info.append([g,m,len(v)//5,len(f)]);v.tofile(out);f.tofile(out);total+=len(f)//3
 print('meshes',len(info),'triangles',total,'lights',len(lights))
 json.dump(dict(meshes=info,groups=groups,materials=materials,lights=lights,colliders=obstacles,instances=instances),open('scene.json','w'))
exec(open('lane.py',encoding='utf-8-sig').read())
exec(open('details.py',encoding='utf-8-sig').read())
exec(open('kuro.py',encoding='utf-8-sig').read())
finish()
