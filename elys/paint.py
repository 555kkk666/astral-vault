from geometry import *
from scipy.spatial import cKDTree
data={}
locks=[]
def bell(x,w):return np.exp(-(x/w)**2)
for name,pieces in D.items():
 vert=[];faces=[];colors=[];off=0
 for i,(v,f,c) in enumerate(pieces):
  v=v.copy();c=c.astype(float)
  x,y,z=v.T
  if name=='Face' and i==0:
   front=(z>20)
   blush=bell(abs(x)-24,10)*bell(y-131,5.7)*front
   c+=blush[:,None]*[0,-24,-16]
   # shallow cast shadows beneath fringe and around cheek locks
   fx=abs(x)
   fringe=np.interp(x,[-38,-32,-27,-22,-16,-10,-6,1,5,9,17,24,32,37],[124,112,108,104,108,111,116,113,118,110,109,111,116,126])
   c-=(bell(np.maximum(y-fringe,0),3.7)*bell(y-105,19)*front)[:,None]*[10,18,10]
   c-=bell(y-107,11)[:,None]*[5,22,16]
   c-=bell(y-149,6)[:,None]*[0,6,4]
   c-=(bell(x,3.6)*bell(y-131.6,2.36)*front)[:,None]*[2,26,24]
   c-=(bell(x,5.4)*bell(y-146.3,1.34)*front)[:,None]*[0,17,11]
   c-=(bell(abs(x)-20,14)*bell(y-113,5)*front)[:,None]*[9,27,17]
   c-=(bell(abs(x)-20,8)*bell(y-127,2)*front)[:,None]*[3,16,11]
   c-=(bell(abs(x)-36,6)*bell(y-124,15)*front)[:,None]*[3,15,10]
  if name=='Collar' and i==0:
   c-=bell(y-155,14)[:,None]*[16,42,39]
  if name=='Silk':
   # Keep every ring of each sweep on one chain, including accent strands.
   sample=(y>=y.max()-28)
   sx=1 if np.median(x[sample])>=0 else -1
   if y.max()<132:idx=6
   elif y.max()<290 and np.median(z[sample])>24:idx=4 if abs(np.median(x[sample]))<42 else 5
   else:idx=1 if abs(np.median(x[sample]))<46 else 2 if abs(np.median(x[sample]))<81 else 3
   if y.max()<64:idx=6
   locks.append(np.full(len(x),sx*idx,dtype='i'))
   c+=np.array([8.,8.,5.])
   c-=np.clip((y-105)/240,0,1)[:,None]*[18,22,6]
   c-=bell(y-164,34)[:,None]*[7,11,4]
   c-=bell(y-51,7)[:,None]*[3,7,6]
   c-=(bell(abs(x)-44,13)*bell(y-94,11)*(x>25)*(z>18))[:,None]*[15,19,11]
   c-=(bell(y-203,48)*(z<24))[:,None]*[11,16,6]
   c-=(bell(y-153,14)*(z<47))[:,None]*[9,11,4]
   c-=(bell(y-176,13)*bell(x,45)*(z>0))[:,None]*[9,12,5]
  if name=='Hoodie' and i==0:
   t=np.arctan2(x,z)
   folds=(np.sin(18*t+sin(.05*y)*2)+.6*np.cos(24*t+.11*y))*bell(y-370,40)*.034
   folds+=.036*np.sin(16*t-.04*y)*bell(y-274,65)*np.clip((abs(x)-23)/15,0,1)
   folds+=.029*np.sin(28*t+cos(.084*y))*bell(y-394,18)
   folds+=.028*sin(23*t+.13*y)*bell(y-207,21)
   x*=1+folds;z*=1+folds
   c-=(bell(abs(x)-19,3.4)*bell(y-241,29)*(z>15))[:,None]*[20,25,13]
   c-=(bell(abs(x)-40,6.5)*bell(y-209,21)*(z>15))[:,None]*[22,30,13]
   c-=(bell(abs(x)-46,8)*bell(y-345,45)*(z>20))[:,None]*[20,27,9]
   c-=np.maximum(-folds,0)[:,None]*[292,369,143]
   c-=(bell(y-197,13)*bell(abs(x)-26,32))[:,None]*[23,31,11]
   c-=(bell(x,50)*bell(y-313,2)*(z>0))[:,None]*[30,40,19]
   c-=(bell(abs(x)-48,9)*bell(y-261,60))[:,None]*[28,38,14]
  if name.startswith('Sleeve') and i==0:
   n=112;A1=v.reshape(-1,n,3);b=A1.mean(1)
   a=np.linspace(0,1,len(b))[:,None];t=np.arange(n)[None,:]*2*pi/n
   # two woven bands follow the sleeve surface around the bent elbow
   center=np.interp(a,[0,.21,.39,.5,.61,.8,1],[5.24,5.56,5.75,6.55,8.34,8.71,8.63]) if name=='Sleeve.L' else 3.32+.1*sin(a*5)
   dangle=(t-center+pi)%(2*pi)-pi
   fold=(.057*sin(a*53+1.22*sin(3*t+1.9*a))+.038*sin(81*a+2*cos(t*2-3*a)))*bell(a-.71,.24)
   fold+=.047*cos(a*32+2.2*cos(2*t))*bell(a-.32,.22)
   fold-=.071*bell(a-.89+.04*sin(3*t),.017)
   fold+=.057*bell(a-.91+.04*sin(3*t),.02)
   band=np.clip((.128-abs(dangle))/.04,0,1)+np.clip((.055-abs(dangle-.234))/.035,0,1)
    # continuous double stripes with a diamond motif in the upper sleeve
   cx=.236
   q0=abs(dangle)*.92+abs(a-cx)*6.6
   k0=np.clip((.445-q0)/.095,0,1)
   crest=np.clip(1-abs(q0-.46)*13,0,1)+np.clip(1-abs(q0-.205)*15,0,1)
   band=(band*(1-k0)+crest)*np.minimum(1,np.maximum(0,(a-.053)*21))
   A1+=(A1-b[:,None,:])*(fold+.006*band)[:,:,None]
   c-=band.reshape(-1,1)*[58,72,10]
   c-=bell(dangle+.22,.026).reshape(-1,1)*[63,68,32]
   c-=np.maximum(-fold.ravel(),0)[:,None]*[226,300,119]
   pinch=bell(a-.85+.04*sin(2*t),.011)+.81*bell(a-.76+.044*cos(t*2+.8),.023)
   c-=pinch.reshape(-1,1)*[18,23,8]
   c-=bell(a-.97,.041).repeat(n,axis=1).reshape(-1,1)*[19,27,12]
   c-=((1+cos(t))*bell(a-.85,.14)).reshape(-1,1)*[6,10,1]
  if name.startswith('Digit') and i==0:
   u=np.linspace(0,1,len(x)//24).repeat(24)
   c-=(bell(u-.29,.045)+bell(u-.545,.05))[:,None]*[3,15,12]
   c-=(u**2)[:,None]*[0,24,16]
  if name=='Palm' and i==0:
   c-=(bell(x-132,5)*bell(y-208,7)+bell(x-155,4)*bell(y-202,8))[:,None]*[0,28,25]
   c-=bell(y-196,3)[:,None]*[0,16,13]
  if name=='Legs':
   c-=bell(y-523,19)[:,None]*[0,23,19]+bell(y-416,38)[:,None]*[24,46,35]
  if name.startswith('Wings') and i in (0,4,8):
   c+=bell(y-336,37)[:,None]*[25,22,7]
  if name=='Tail':
   c-=np.clip((y-490)/190,0,1)[:,None]*[21,27,10]
  vert.append(v);faces.append(f+off);colors.append(c);off+=len(v)
 v=np.vstack(vert)
 data[name+'_v']=v
 data[name+'_f']=np.vstack(faces)[:,::-1].astype('i')
 data[name+'_c']=np.clip(np.vstack(colors)/255,0,1).astype('f')
data['tail']=CubicSpline(range(10),p)(np.linspace(0,9,361))
data['tailParam']=cKDTree(data['tail']).query(data['Tail_v'])[1]/40
data['digits']=A(fingers)
data['locks']=np.concatenate(locks)
from shade import bake
bake(data)
np.savez('pieces.npz',**data)
print(list(D),sum(len(v) for k,v in data.items() if k.endswith('_f')))
