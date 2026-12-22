import sys,os,json,time,math
sys.path.insert(0,'../deps')
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from numpy import cos,sin,pi,exp,sqrt,abs,maximum,minimum,clip,arctan2
from collections import defaultdict
np.seterr(under='ignore')
A=np.asarray
def lin(n):return np.linspace(0,1,n)
def circ(n):return np.arange(n)*2*pi/n
def g(x):return exp(-x*x)
def mix(a,b,v):return a+(b-a)*v
def stack(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def ext(x):return A(x)[...,None]
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def rgb(c):
 if isinstance(c,str):return np.array(list(bytes.fromhex(c)))/255.
 return A(c)
def grad(c,d,v):return mix(rgb(c),rgb(d),ext(v))
def spline(arr,t,mon=False):
 a=A(arr)
 return (PchipInterpolator if mon else CubicSpline)(lin(len(a)),a)(t)
def ramp(x,keys):return PchipInterpolator(A(keys)[:,0],A(keys)[:,1:])(x)
def ease(t):
 t=clip(t,0,1)
 return t*t*(3-2*t)
def seg(r,t):
 if callable(r):return r(t)
 if np.ndim(r)==0:return r+t*0
 return spline(r,t,True)
X=A([1.,0,0]);Y=A([0,1.,0]);Z=A([0,0,1.])
rng=np.random.default_rng(3481)
silkseed=np.random.default_rng(4166)
data=defaultdict(list)
fabricUV={}
part='01 Portrait'
def group(s):
 global part
 part=s
def grid(p,c,m='silk',loop=True,rev=False,lp=False):
 n,k,_=p.shape
 s=1 if loop else 0
 b=np.arange(n*k,dtype=np.int32).reshape(n,k)
 i=b[:n-1+int(lp),:k-1+s].reshape(-1);j=i+1
 if loop:j=i-i%k+(i+1)%k
 f=np.stack([i,j,(j+k)%(n*k),(i+k)%(n*k)],-1)
 if rev:f=f[:,::-1]
 co=np.broadcast_to(rgb(c),p.shape)
 data[part,m].append((p.reshape(-1,3).astype('f'),co.reshape(-1,3).astype('f'),f))
def brocade(p,c,m='silk',loop=True,rev=False):
 if m!='silk':return grid(p,c,m,loop,rev)
 # Woven repeat follows warp and weft in unposed pattern space.
 c=np.broadcast_to(c,p.shape)
 if loop:
  p=np.concatenate([p,p[:,:1]],axis=1)
  c=np.concatenate([c,c[:,:1]],axis=1)
 n,k=p.shape[:2]
 ds=lambda v:np.linalg.norm(v,axis=-1)
 widths=ds(np.diff(p,axis=1))
 heights=ds(np.diff(p,axis=0))
 u=np.r_[0,np.cumsum(np.mean(widths,0))]
 t=np.r_[0,np.cumsum(np.median(heights,axis=1))]
 rep=68 if part.startswith('13') else (47 if part.startswith('09') else 60)
 waves=max(2,round(u[-1]/rep))
 u=(lin(k)*.62+u/u[-1]*.38)*waves
 t=t/rep
 q=np.stack(np.broadcast_arrays(u[None,:],t[:,None]),axis=-1).reshape(-1,2)
 grid(p,c*A([1.041,1.056,1.038]),'brocade',False,rev)
 fabricUV[id(data[part,'brocade'][-1][0])]=q.astype('f')
def oval(o,r,c,m='silk',n=24,k=15,B=None):
 t=lin(k)[:,None]*pi-.5*pi+(.5-lin(k)[:,None])*.001
 q=circ(n)[None,:]
 v=stack(cos(t)*cos(q),cos(t)*sin(q),sin(t))*r
 if B is not None:v=v@A(B)
 p=v+o
 grid(p,c,m,rev=B is not None and np.linalg.det(B)<0)
def frame(P,ref=None):
 T=unit(np.gradient(P,axis=0))
 if ref is None:ref=np.eye(3)[np.argmin(abs(T[0]))]
 if np.ndim(ref)==1:
  u=unit(np.cross(T[0],np.cross(A(ref),T[0])))
  # Parallel transport by accumulated minimal rotations
  from scipy.spatial.transform import Rotation
  a,b=T[:-1],T[1:]
  qu=unit(np.column_stack([np.cross(a,b),1+(a*b).sum(1)]))
  mats=Rotation.from_quat(qu).as_matrix()
  v=[u]
  for M in mats:v.append(M@v[-1])
  U=A(v)
 else:U=unit(np.cross(T,np.cross(ref,T)))
 V=np.cross(T,U)
 return U,V
def tube(P,r,c,m='silk',n=0,k=9,ref=None,h=None,tw=0):
 if n:P=spline(P,lin(n))
 P=A(P)
 t=lin(len(P))
 U,V=frame(P,ref)
 a=circ(k)[None,:]+ext(seg(tw,t))
 v=ext(seg(r,t))*cos(a)
 w=ext(seg(h if h is not None else r,t))*sin(a)
 q=P[:,None]+U[:,None]*ext(v)+V[:,None]*ext(w)
 if callable(c):c=c(t[:,None],a)
 grid(q,c,m)
def line(P,r=.5,c='fffaff',m='silk',n=24,k=7,**kw):
 tube(P,r,c,m,n,k,**kw)
def loopline(P,r,c,m='silk',k=7):tube(np.concatenate([P,P[:1]]),r,c,m,0,k)
def ring(o,u,v,w,c,m='metal',n=32,k=8):
 a=np.linspace(0,2*pi,n+1)
 tube(o+ext(sin(a))*u+ext(cos(a))*v,w,c,m,k=k)
def bead(p,r=1.45,c='fff8fd',n=12):oval(p,r,c,'pearl',n,9)
white='fff9ff';lil='d6bcee';dark='82609a';shade='b99ad9';wine='572942';gold='ebb991';snow='f8eaff';skin='ffddda'
def diamond(o,r,c=gold,B=(X,-Y,Z),gem=True):
 u,v,w=B
 p=[o+u*r,o-w*1.24*r,o-u*r,o+w*1.24*r]
 for a,b in zip(p,p[1:]+p[:1]):line([a,b],r*.127,c,'metal',3,8)
 for a in p:bead(a,r*.132,c,10)
 if gem:
  t=ext(A([-.27,-.12,0,.092,.257,.284]))
  q=ext(A([.002,.51,.669,.64,.31,.003]))
  a=circ(12)[None,:];q=q*r*(.88+.12*cos(4*a))
  gemtone=grad('784391','ecd8ff',.54+.15*sin(a*4+.41)+.14*cos(3*a+.2)+t*.72)
  grid(o+ext(q*cos(a))*u+ext(q*sin(a)*1.127)*w+ext(t*r)*v,gemtone,'jewel',rev=np.linalg.det(A([u,w,v]))<0)
  for l in range(4):
   start=p[l];end=p[(l+1)%4]
   tube([start*.15+end*.85+v*r*.067,start*.85+end*.15+v*r*.067],r*.033,'fff1d6','metal',k=6)
  bead(o-w*r*.19-u*r*.12+v*r*.234,r*.062,white,7)
def knot(o,r,B=(X,-Y,Z)):
 u,v,w=B;o=A(o)
 # Five-loop cord. A single continuous strand alternates over and under.
 a=lin(231)*2*pi
 phase=5*a
 rho=.541+.297*cos(phase)
 theta=2*a+.049*sin(phase)+.35
 d=.204*sin(phase)-.036*cos(phase)
 p=o+r*(ext(rho*cos(theta))*u+ext(rho*sin(theta))*w+ext(d)*v)
 t=lin(len(p))
 rad=r*(.167-.019*g(sin(phase)/.46))
 tube(p,rad,lambda t,a:grad('9463ae','fff9ff',clip(.62+.286*cos(4*a+t*14*pi)+.17*cos(2*a-5*t),0,1)),'pearl',k=18)
 U,V=frame(p,v)
 for i in range(3):
  q=2*pi*i/3+6*a
  path=p+ext(rad*.977)*(ext(cos(q))*U+ext(sin(q))*V)
  tube(path,r*.0163,white if i<2 else 'c99ccf','pearl',k=5)
 # silk support loop and seed pearl
 ring(o-v*r*.132,u*r*.687,w*r*.687,r*.071,'c586be','pearl',n=68)
 ring(o-v*r*.095,u*r*.334,w*r*.334,r*.061,gold,n=45)
 bead(o+v*r*.064,r*.143,white,17)
def tassel(o,h,r=4,B=(X,-Y,Z)):
 u,v,w=B;o=A(o)
 for d in [0,.09]:ring(o+w*h*d,u*h*.079,w*h*.1,h*.018,gold,n=16,k=6)
 t=lin(17)[:,None];a=circ(40)[None,:]
 rad=ext(seg([.03,.54,.64,.74,.91,1,.98,.01],t[:,0]))*(1+.037*cos(a*14))*r
 P=o+ext(t*h*.9+.116*h)*w+ext(rad*cos(a))*u+ext(rad*sin(a))*v
 grid(P,grad('c6a0dc',white,.53+.25*cos(a*14)+.18*t),'silk',rev=np.linalg.det(B)<0)
 for i in range(0,40,4):
  tube(P[4:15,i],.037*r,white if i%3 else 'd4a9db','pearl',k=5)
 for i in range(20):
  q=i*pi/10
  dh=.023*sin(5.52*i)+.009*cos(2.62*i)
  th=lin(13)
  b=q+.04*sin(th*4+i)
  R=r*(.97-.185*(1-th)**2+.079*th)
  Q=o+ext(h*(.787+th*(.236+dh)))*w+ext(R*cos(b))*u+ext(R*sin(b))*v
  tube(Q,r*seg([.041,.126,.143,.029],th),('f6e2fc' if i%3 else 'e0bfe6'),'silk',k=6)
 ring(o+w*h*.151,u*r*.519,v*r*.519,.084*r,gold,n=24,k=6)
 for d,s in [(.24,.57),(.285,.59),(.885,1)]:
  ring(o+w*h*d,u*r*s,v*r*s,.085*r,gold if d<.5 else lil,n=24,k=5)
def bow(o,r,B=(X,-Y,Z)):
 u,v,w=B;o=A(o)
 for s in [-1,1]:
  t=lin(43)[:,None];a=circ(68)[None,:]
  q=sin(a)*(.215+(.506 if r>30 else .44)*ease(t*1.5))
  pos=o+ext(s*r*(.04+1.03*t+ .09*sin(pi*t)-.12*q*q-.07*cos(a*3)*t**4+.054*sin(4*q)*sin(pi*t)))*u+ext((q-.25*t)*r)*w+ext((cos(a)*(.06+.17*t)+.107*sin(q*11+1)*(1-t*.76)+.093*sin(pi*t)+.059*sin(16*q-t*2)+.075*sin(8*q+1.1)*t)*r)*v
  if r>30:
   brocade(pos,grad('b68bcc',white,.378+.518*t+.21*sin(q*11)),rev=s*np.linalg.det(B)>0)
   for i in [0,7,63]:
    tube(pos[:,i]+v*.52,[.13,.71,.33,.04],snow,'pearl',k=6)
  else:grid(pos,grad('b893d5',white,.39+.42*t+.16*sin(q*11)),rev=s*np.linalg.det(B)>0)
  loopline(pos[-4],r*.012,gold,'metal')
  loopline(pos[-7],r*.015,snow,'pearl')
  loopline(pos[-1],r*.034,white,'pearl')
  t=lin(32)[:,None];q=(lin(19)*2-1)[None,:]
  p=o+ext(s*r*(t*.58+sin(4*t)*.12+q*(.135+.19*t)))*u+ext((t*1.6-.19*t**6*abs(q))*r)*w+ext(r*(-.13+.158*sin(t*6)+.113*sin(4*q+3*t)))*v
  grid(p,grad('d7b8e5',white,.65+.25*cos(q*3)),loop=False)
  for a in [0,-1]:tube(p[:,a],.027*r,white,k=6)
 oval(o,[.26*r,.26*r,.3*r],snow,'pearl',B=B)
 diamond(o+v*r*.253,r*.176,B=B)
# portrait
F=[[47,1,0,0],[53,25,22,28],[76,47,44,53],[100,52,50,57],[118,50,50,55],[130,48.5,49,52],[143,45,48.4,47],[152,39,47.5,40],[161,29,45,28],[169,16,42,7],[175,6,38,-21],[176,0.5,35,-33]]
def facey(x,z):
 a,b,c=np.moveaxis(ramp(z,F),-1,0)
 u=clip(x/a,-1,1)
 y=-b+(1-maximum(0,1-abs(u)**2.48)**.50)*(b+c)/2
 return y-5.6*g(x/4.2)*g((z-141)/4.8)-2.85*g(x/3.5)*g((z-135)/10)-1.75*g(x/11)*g((z-154)/6)+1.25*g((abs(x)-22)/12)*g((z-126)/7)
def face():
 group('01  ·  Porcelain')
 z=lin(166)[:,None]*129+47
 a,b,c=np.moveaxis(ramp(z,F),-1,0)
 q=circ(224)[None,:]
 x=a*sin(q);y=np.where(cos(q)>0,facey(x,z),(c-b)*.5+(c+b)*.5*(-cos(q))**.84 if False else (c-b)*.5+(c+b)*.5*abs(cos(q))**.84)
 f=stack(x,y,z)
 blush=g((abs(x)-28)/15)*g((z-141)/6.7)
 col=grad('ffe5e1','ff8498',(.399*blush+.271*g((abs(x)-23)/15)*g((z-121)/5)+.32*g(x/7)*g((z-143)/4)+.21*g(x/12)*g((z-155)/6))*(cos(q)>0))
 grid(f,col,'skin')
 for s in [-1,1]:
  def on(x,z,d=.6):return stack(x*s,facey(x,z)-d,z)
  def ink(pts,w,c=wine,d=.59,n=24):
   x,z=spline(pts,lin(n)).T
   tube(on(x,z,d),w,c,'ink',k=8)
  for i in range(6):
   x=21.4+2.72*i
   ink([[x+1,137.8+sin(i)],[x-.6,140.1+sin(i)]],[.015,.157,.01],'f4959d',.29,10)
  ink([[.65,143.24],[1.56,142.95],[2.34,142.6]],[.03,.28,.02],'d48c90')
  group('01b  ·  Brows')
  ink([[8,112.6],[17,109.9],[29,109.1],[36,110.8]],[.09,1.04,.92,.01],'925771')
  ink([[11,112.2],[21,110.73],[31,110.52]],[.04,.19,.01],'b2728c')
  group('02  ·  Lilac gaze')
  t=lin(250)[None,:];v=lin(124)[:,None]
  def eye(t,v):
   x=9.2+27.5*t
   z=130.28-3.58*t+(-6.73+12.52*v)*maximum(0,sin(pi*t))**.68
   return x,z
  def depth(x,z):return .54+2.78*maximum(0,1-((x-23)/14.8)**2-((z-126.7)/10)**2)
  x,z=eye(t,v)
  f=on(x,z,depth(x,z))
  # Aurora iris, radial fibre pattern and glints
  px=x-22.1;pz=z-126.59
  iris=sqrt((px/8.66)**2+(pz/9.24)**2)
  clr=grad('fffefe','b77d9f',.60*g(v/.32)+.35*g((t-.98)/.16)+.11*g((1-v)/.12))
  h=arctan2(pz,px)
  spokes=(.48*sin(h*41+sin(h*14)*3+iris*4)+.24*sin(h*92+iris*3.5)+.20*cos(h*119-iris*4))
  b=clip((z-121.9)/10.9+.17*spokes*g((iris-.67)/.25),0,1)
  col=grad('31203e','8853ae',ease(b*1.77))
  col=mix(col,rgb('c8a9fc'),ext(.96*ease((b-.32)*2)))
  col=mix(col,rgb('ffdeec'),ext(.96*ease((b-.61)*2.9)))
  col=mix(col,rgb('6c539a'),ext(.54*g((iris-.64)/.28)*g((pz+.4)/2.1)))
  col=mix(col,rgb('ffbbcd'),ext(.34*g((iris-.44)/.034)*ease((pz+3.7)/5)))
  col=mix(col,rgb('422547'),ext(.84*ease((iris-.84)/.16)))
  col+=ext(.085*g((iris-.76)/.17)*spokes+.076*g((iris-.85)/.018))
  dd=sqrt((px/1.74)**2+((pz+.67)/4.17)**2)
  col=mix(col,rgb('331635'),ext(.84*ease((1.27-dd)*2.48)))
  col=mix(col,rgb('c784e0'),ext(.34*g(px/1.09)*g((pz-1.7)/2.13)))
  col=mix(col,rgb('fff0ff'),ext(.22*g((pz+2.92+.15*px*s)/.87)*g((px+3*s)/5.8)))
  col=mix(col,rgb('fff6cd'),ext(.59*g((iris-.63)/.045)*ease((pz-.61)/3.22)))
  col=mix(col,rgb('60488f'),ext(.25*g((iris-.804)/.1)*g((pz+1.26)/2.2)))
  col+=ext(.143*g((iris-.705)/.033)*ease((pz-2)/2)*(.44+.56*cos(h*7+.2)**2))
  col=mix(col,rgb('fff6ef'),ext(.18*g((pz+3.1-.32*s*px)/.6)*g((px-2.3*s)/3.1)))
  col=mix(col,rgb('fff4fe'),ext(.126*g((pz-4.5+.153*px)/.93)))
  grid(f,mix(clr,col,ext(ease((1.012-iris)*32))),'eye',False,rev=s<0)
  for X0,zz,r,c in [(-1.94,124.44,1.24,'ffffff'),(3.98,126.51,.55,white),(-.51,130.93,.59,'fff5da'),(3.58,131.05,.41,'ffecff'),(-4.37,130.12,.38,white),(-.22,123.94,.29,white),(-5.67,125.6,.33,'ffe0ef'),(5.39,129.67,.24,'fffded')]:
   xx=22.1+s*X0
   oval(on(xx,zz,depth(xx,zz)+.146),[r,.32*r,r*1.09],c,'shine',16,10)
  for r,xx,zz in [(.93,22.1+s*4.46,126.26),(.62,22.1-s*2.76,131.31)]:
   for dx,dz in [(1,0),(0,1.35)]:
    xx1=xx+np.linspace(-r,r,15)*dx;zz1=zz+np.linspace(-r,r,15)*dz
    tube(on(xx1,zz1,depth(xx1,zz1)+.139),[.008,.24,.008],white,'shine',k=6)
  # segmented lower lid and eyelashes
  for step in [(.225,.389),(.52,.668)]:
   xx,zz=eye(np.linspace(*step,22),.967)
   tube(on(xx,zz,depth(xx,zz)+.196),[.01,.14,.01],'fffdfb','shine',k=6)
  for j in range(8):
   a0=.213+j*.379
   r=.142+.065*cos(j*2.491)
   xx=22.1+s*6.07*cos(a0);zz=126.2+5.86*sin(a0)
   oval(on(xx,zz,depth(xx,zz)+.162),[r,.07,r*1.47],'fff4da','shine',11,6)
  for j in range(9):
   group('02f  ·  Lash fan')
   t0=.46+.0537*j
   xx,zz=eye(t0,0)
   k=j%3
   t1=lin(16)
   hx=xx+t1*(.46+.34*j+.53*k)
   hz=zz-.47-(2.4+.41*k+.134*j)*t1-.63*t1**3
   tube(on(hx,hz,depth(hx,hz)+.37),[.38,.27,.12,.006],'55263d','ink',k=7)
   if j>4:
    group('02d  ·  Lower lid')
    xx,zz=eye(t0,1)
    hx=xx+t1*(1.45+.25*k);hz=zz+(1.48-.048*j)*t1
    tube(on(hx,hz,depth(hx,hz)+.37),[.24,.12,.01],'8e425e','ink',k=6)
  group('02u  ·  Upper lid')
  xx,zz=eye(np.linspace(.14,.91,57),0)
  tube(on(xx,zz-1.51,depth(xx,zz)+.26),[.01,.18,.34,.01],'8f596b','ink',k=7)
  xx,zz=eye(np.linspace(.29,.76,44),0)
  tube(on(xx,zz-.73,depth(xx,zz)+1.92),[.01,.16,.08,.01],'86455e','ink',k=6)
  xx,zz=eye(lin(67),0)
  tube(on(xx,zz-.15,depth(xx,zz)+.16),[.064,.79,1.41,1.85,2.01,1.15],'452238','ink',k=11)
  group('02d  ·  Lower lid')
  xx,zz=eye(lin(49)*.84+.15,1)
  tube(on(xx,zz,depth(xx,zz)+.085),[.01,.17,.22,.49,.84],'94415b','ink',k=8)
  group('02f  ·  Lash fan')
  for P,W in [([[31,121.25],[36,122.3],[42,120.8]],[1.23,1.45,.01]),([[33,123],[37,123.8],[41,123.2]],[1.5,1.18,.01]),([[35,125.7],[37.7,124.8],[40,124]],[1.42,.97,.01]),([[31.7,121.9],[34.1,119.65],[35.2,117.2]],[.88,.53,.01]),([[27.9,120.6],[29,119],[29.9,117.3]],[.53,.36,.01]),([[34.6,129.3],[36.4,129.8],[37.2,130]],[.45,.24,.01])]:
   if P[0][1]>128:group('02d  ·  Lower lid')
   xx,zz=spline(P,lin(18)).T
   tube(on(xx,zz,depth(xx,zz)+.24),W,'401d38','ink',k=8)
  group('02c  ·  Lid crease')
  ink([[10,123.6],[18,119.12],[28,117.7],[33,118.5]],[.04,.28,.35,.01],'b0646e')
  group('02d  ·  Lower lid')
  ink([[18,135],[23,135.3],[29,134]],[.01,.21,.01],'d77981')
  group('01  ·  Porcelain')
  # pointed ears
  t=lin(43)[:,None];a=circ(38)[None,:]
  x=41+48*t
  w=ext(seg([7,12.2,8.35,4,.05],t[:,0]))
  z=140-6*t+3.3*sin(t*pi)+w*sin(a)
  y=-10-10*t-(1-.9*t)*(4.8*cos(a)-3*exp(-(sin(a)/.76)**6)*(cos(a)>0))
  f=stack(s*x,y,z)
  grid(f,grad('ffdfd7','db737d',(.19+.7*g(sin(a)/.65))*(1-.58*t)),'skin',rev=s>0)
  for j in [5,33]:
   tube(f[:,j]-Y*.38,[.2,1.41,1.23,.06],'ffdfd8','skin')
  tube(f[:32,0]+Z*2-Y*.64,[.01,1.39,.02],'ffbcb9','skin')
 group('03  ·  Smile')
 t=lin(68)[None,:]*2-1;v=lin(28)[:,None]
 x=t*7.84;top=152.05+1.01*t*t-1.28*t**8-.19*t
 z=top+v*8.26*(1-t*t)**.735
 col=grad('8c324d','ffa6ab',ease((v-.17-.31*t*t)*4.84))
 col=mix(col,rgb('fff8f0'),ext(ease(((.067+.232*g((abs(t)-.69)/.11))-v)*41)*(abs(t)<.8)))
 col=mix(col,rgb('ffced3'),ext(.62*g((v-.79)/.109)*g((t-.33)/.34)))
 col=mix(col,rgb('c44c62'),ext(.28*g((v-.9)/.16)*abs(t)))
 grid(stack(x,facey(x,z)-.55,z),col,'ink',False,False)
 for w,dy,rr,col in [(0,0,.33,'a24459'),(1,0,.22,'c76577'),(1,1.37,.286,'fffbef')]:
  xx=x[0];zz=(top+w*8.26*(1-t*t)**.735)[0]+dy
  if dy:xx=xx[27:43];zz=zz[27:43]
  tube(stack(xx,facey(xx,zz)-.58,zz),[.01,rr,.01],col,'ink')

def hair(ctrl,w,h=None,ref=X,tw=0,n=54,k=24,color='f4e5ff',extra=True):
 t=lin(n)
 ctr=spline(ctrl,t)
 u,v=frame(ctr,ref)
 q=ext(seg(tw,t))
 U=u*cos(q)+v*sin(q); V=v*cos(q)-u*sin(q)
 k=max(32,k) if part.startswith(('04','05','25','26')) else k
 a=circ(k)[None,:]
 wd=ext(seg(w,t));height=ext(seg(h,t)) if h is not None else wd*.59
 def pos(a,scale=1):
  L=cos(a)
  pleat=1+.063*cos(11*L+ext(sin(t*4)))+.026*sin(22*L+ext(t)*4)
  return ctr[:,None]+ext(scale*wd*L)*U[:,None]+ext(scale*height*sin(a)*pleat)*V[:,None]
 ca=cos(a)
 band=.094*sin(ca*14+ext(t*3))+.069*cos(ca*22+ext(t*4))
 tone= .07+.54*abs(sin(a))+.17*sin(ext(t)*pi)+band+.203*g((ext(t)-.375+ca*.026)/.051)
 phase=silkseed.uniform(0,6.283)
 sh=ext(t)+.015*sin(8*ca+phase)+.045*ca*ca
 shine=(g((sh-.41)/.061)+.6*g((sh-.79)/.091))*(.78+.21*sin(39*ca+phase))
 strand=.038*sin(ca*26+phase+sh*6)+.044*sin(ca*42-phase+sh*9)
 col=grad('ac8aba',color,clip(tone+strand,0,1))
 col=mix(col,rgb('fffaff'),ext(.57*shine))
 col=mix(col,rgb('ede4ff'),ext(.19*g((sh-.62)/.25)))
 grid(pos(a),col,'hair')
 if not extra:return
 for j in range(4):
  delta=rng.uniform(-.18,.18)
  aa=(-2.74+j*.689+delta+.18*sin(t*5+j*2.77))[:,None]
  P=pos(aa,1.012)[:,0]
  r=minimum(.326,wd[:,0]*.041)*sin(pi*t)**.65
  tube(P,r*(.66 if j%2==0 else 1),'c6a5da' if j%2==0 else 'fff8ff','hair',k=5)
 if part.startswith(('04','05','24','25','26','19c')):
  for j in range(5 if part.startswith(('04','05')) else 3):
   a0=silkseed.uniform(-1.14,1.14)+(-pi/2 if j%2==0 else pi/2)
   aa=(a0+.18*sin(t*5+phase+j))[:,None]
   P=pos(aa,1.008)[:,0]
   w0=minimum(.173,wd[:,0]*.025)*sin(pi*t)**.69
   tube(P,w0,'fdf5ff' if j!=2 else 'bfa7d6','hair',k=5)
  if part.startswith(('04','05')):
   aa=(silkseed.uniform(-2.99,-.1)+.24*sin(t*3+phase))[:,None]
   P=pos(aa,1.009)[:,0]
   for centre in [.31,.422]:
    radius=minimum(.36,wd[:,0]*.057)*g((t-centre)/.042)
    valid=radius>.014
    if valid.sum()>2:tube(P[valid],radius[valid],white,'pearl',k=6)
def coiffure():
 group('04  ·  Crown')
 a=circ(168)[None,:];t=lin(65)[:,None]
 b=t*(1.405+1.015*ease((.72-cos(a))/.94))+.001
 f=stack(60*sin(a)*sin(b),3-64*cos(a)*sin(b),111-69*cos(b))
 grid(f,grad('d1b4ed','f1e3ff',.58+.132*sin(41*a+b*4)+.058*cos(85*a)+.26*sin(b)),'hair')
 # layers of hair spanning the crown
 for s in [-1,1]:
  for j in range(10):
   q=.91+j*.25
   a=q+.27*s
   P=[[s*4*sin(a),-4*cos(a),45.2],[s*32*sin(a),-32*cos(a),48],[s*54*sin(q),-56*cos(q),70],[s*59*sin(q),-62*cos(q),103],[s*59*sin(q+.095),-63*cos(q+.095),136],[s*61*sin(q+.2),-64*cos(q+.2),160],[s*64*sin(q+.36),-68*cos(q+.36),188]]
   hair(P,[2,10,12.2,12,11,7,.09],[.26,3.8,5,5,5,4,.15],ref=[s*cos(a),sin(a),0],n=52,k=18,extra=j%3==0)
 # root wisps above the braid
 for s in [-1,1]:
  for j in range(9):
   q=.33+.32*j
   t=lin(58)
   a=q+.049*sin(6*t+.48*j)+.147*t*s
   h=.09+1.76*t
   z=111-70*cos(h)
   p=stack(s*(61.5+1.9*sin(pi*t))*sin(a)*sin(h),3-(65.7+2.12*sin(pi*t))*cos(a)*sin(h),z)
   tube(p,[.01,.41,.52,.26,.02],white if j%2 else 'd9bfe5','hair',k=6)
 # fringe
 group('05  ·  Silk fringe')
 bangs=[
 ([[-7,-18,48],[-26,-37,60],[-43,-44,83],[-44,-44,119],[-39,-45,143],[-31,-49,149]],[1,10,11,6,3,.08]),
 ([[-4,-13,46],[-27,-40,65],[-35,-51,86],[-36,-49,110],[-40,-43,129]],[1,12,10,4,.05]),
 ([[-7,-21,47],[-19,-43,59],[-28,-56,84],[-28,-54,103],[-34,-48,119]],[.7,8,9,6,.01]),
 ([[-8,-25,49],[-11,-49,66],[-18,-60,88],[-21,-58,110],[-18,-55,121]],[1,10,8,4,.015]),
 ([[-8,-16,46],[17,-39,54],[39,-45,78],[45,-44,107],[41,-48,134],[33,-49,142]],[.4,13,11,7,3,.03]),
 ([[-5,-17,46],[13,-47,60],[24,-56,81],[32,-54,102],[39,-44,115]],[.8,12,11,6,.02]),
 ([[-6,-27,48],[5,-49,60],[13,-62,83],[20,-59,102],[29,-52,116]],[.5,9.5,10,5,.01]),
 ([[-5,-28,49],[5,-53,64],[14,-61,82],[24,-56,95],[38,-52,106]],[.7,11,9,4,.01]),
 ([[-6,-27,48],[-14,-55,68],[-13,-64,94],[-9,-61,114],[2,-56,128]],[.1,9,8,4,.01]),
 ([[-7,-26,48],[-7,-55,68],[-3,-66,89],[4,-63,105],[14,-57,116]],[.7,8.5,7,3,.01])]
 for j,(P,w) in enumerate(bangs):
  hair(P,w,[1,4.5,4.43,1.89,.01],tw=[.12,-.26,.27],n=74,k=44)
  p=A(P)+A([3*(-1)**j,-4,2.1])
  p[-1]+=A([4.,.1,2])
  line(p,[.01,.49,.63,.03],snow,'hair',39,6)
 for s in [-1,1]:
  hair([[0,-21,46],[s*37,-34,60],[s*53,-39,96],[s*52,-36,136],[s*44,-37,169],[s*47,-53,196],[s*52,-66,220],[s*68,-62,240]],[1,10,10,9,8,6,4,.03],[.5,7,8,7,5,4,2,.01],tw=[0,.23*s,-.27*s,0],n=78)
  hair([[s*41,-37,73],[s*55,-36,106],[s*52,-44,147],[s*41,-42,175],[s*42,-59,207],[s*37,-83,229]],[1,6,5,4,3,.03],n=60)
  line([[s*50,-41,85],[s*59,-33,123],[s*56,-34,172],[s*63,-53,196],[s*61,-56,216]],[.01,.69,.83,.53,.03],snow,'hair',50)
 hair([[-9,-6,48],[-15,-8,31],[-9,-5,17],[5,-2,11],[19,0,15],[23,2,24],[19,2,30]],[1,3.1,3.9,3,1.7,.9,.01],n=55,k=16)
 hair([[-8,-24,49],[-1,-49,68],[10,-60,83],[19,-56,96],[27,-52,105]],[.3,9,7,3,.04],[.2,3.1,3.1,1.35,.01],n=59,extra=False)
 # Sweep narrow temple locks over the larger sections.
 for j in range(5):
  p=A([[-7,-26,49],[-9,-55,65],[-5,-69,85],[2,-66,101],[13,-61,114],[21,-54,115]],float)
  p[:,0]+=A([.3,1.2,2.1,3.2,3.6,4.1])*(j-2)
  p[:,1]+=A([0,0,1,1,1,1])*abs(j-2)
  p[:,2]+=A([0,0,-2,-4,-5,-6])*(j-2)*.8
  if j in [0,3]:hair(p,[.09,1.9,2.11,1.45,.53,.004],k=20,n=54,extra=False)
  line(p+[.89,-.77,1.1],[.01,.37,.49,.28,.01],'fff6ff','hair',52)
 for s in [-1,1]:
  for j in range(3):
   p=A([[44,-35,79],[53,-42,119],[51,-40,154],[44,-45,179],[44,-57,202],[53,-61,226],[65,-51,240],[76,-43,237]],float)
   p[:,0]=(p[:,0]+j*A([0,1,1.4,2.3,1.9,3,2.3,2]))*s
   p[4:,2]+=A([.5,1,1,1])*(5*j-7*s)
   p[:,1]+=1.6*j
   hair(p,[.07,3.4,3.36,2.76,2.4,1.66,.84,.01],[.08,2,2.1,1.55,1.41,.8,.44,.02],n=87,k=16,extra=j==0)
 # Catchlights following the forelock
 for j in range(3):
  path=A([[-11.,-6.,44.],[-14.,-7,31],[-8.,-4.,16.],[6.,-2.,10.],[18.,-2.,16.],[22.,3.,25.],[18.,1.,29.]])
  path[:,0]+=(j-1)*A([1.,3.6,2.9,1.3,-1.6,-.9,1.6])
  path[:,2]+=(j-1)*A([.1,1,2.6,3.9,1,.1,3.])
  line(path,[.01,.49,.35,.21,.01],white,'hair',66,6)
 # loose split ends and silk strands framing the face
 for s in [-1,1]:
  for j in range(3):
   path=[[s*30,-39,65],[s*46,-47,93],[s*(45+j*2),-45,122],[s*(40+j*3),-46,141],[s*(31+5*j),-43,148+j],[s*(25+6*j),-39,147+j*3]]
   hair(path,[.34,2.3,2.02,1.22,.87,.01],[.16,1.02,1.11,.65,.33,.01],n=56,k=10,extra=False)
  for j in range(3):
   path=[[s*50,-28,89],[s*(57+j),-34,124],[s*(57+j*2),-33,153],[s*(45+j*4),-43,185],[s*(48+j*3),-59,211],[s*(64+sin(j*3.7)*6),-65,226+j*2],[s*(68+j*3),-61,232+j*4]]
   line(path,[.01,.39,.51,.36,.17,.01],['ead2fd','f6efff','dfc8ea'][j],'hair',64,6)
  line([[s*8,-49,67],[s*14,-64,88],[s*13,-59,107],[s*17,-53,116]],[.01,.61,.32,.01],'fcecff','hair',42)
  line([[s*32,-46,77],[s*33,-52,95],[s*34,-53,111],[s*39,-48,122]],[.01,.42,.22,.01],'fbefff','hair',45)
  line([[s*8,-7,44],[s*15,-1,38],[s*32,1,42],[s*43,0,51],[s*54,3,74]],[.01,.49,.68,.39,.02],snow,'hair',45)
 group('06  ·  Amethyst horns')
 for s in [-1,1]:
  T=lin(130)
  P=spline([[s*43,5,83],[s*63,9,70],[s*68,16,54],[s*58,25,40],[s*54,32,26],[s*60,37,15],[s*74,40,10]],T)
  R=seg([17,16,14.7,11.7,8.1,4.2,.05],T)
  U,V=frame(P,-Y)
  a=circ(44)[None,:]
  h=ext(T)*8.2-.14*sin(2*a+ext(T)*7)
  d=(h+.5)%1-.5
  fac=1-.081*g(d/.068)+.043*sin(d*2*pi)+.023*cos(a*9)
  pp=P[:,None]+ext(ext(R)*fac)*(ext(cos(a))*U[:,None]+ext(sin(a))*V[:,None])
  grid(pp,grad('9d73b5','fff4ff',.71+.09*cos(a*9)+.15*sin(d*pi*2)-.61*g(d/.079)+.08*ext(T)),'horn')
  for j in range(1,8):
   a=np.linspace(0,pi*2,49)
   t=(j+.14*sin(2*a+j*.85)+.089)/8.2
   I=(t*129).astype(int)
   B=spline(P,t)+ext(spline(R,t)*1.018)*(ext(cos(a))*U[I]+ext(sin(a))*V[I])
   tube(B,.35*(1-j/10),snow,'pearl',k=6)
 group('07  ·  Woven coronet')
 for s in [-1,1]:
  for i in range(3):
   a=lin(194)*2.04
   q=a*10.7+i*pi*2/3
   D=66.55+4.14*sin(2*q)
   P=stack(s*D*sin(a),4+D*cos(a),145-48*(a/2.04)**1.42+6.17*cos(q))
   tube(P,4.43,lambda t,a:grad('b599ca',white,.665+.20*cos(a*7+t*8)),'hair',k=20)
   for shift in [-.3,.36]:
    path=P+4.27*stack(s*sin(a)*cos(shift),cos(a)*cos(shift),sin(shift))
    tube(path,.26,white,'hair',k=6)
  B=(X*.81+Y*.585*s,X*.585*s-Y*.81,Z)
  o=A([s*54,-53,96])
  knot(o,14,B)
  ob=o+B[1]*4
  ring(ob+Z*13.4,B[0]*1.29,Z*2.55,.45,gold,n=18,k=6)
  diamond(ob+Z*18,4.39,B=B)
  tassel(ob+Z*24,25,3.8,(B[0],unit(B[1]+.13*Z),unit(Z-.13*B[1])))
 backB=(X,unit(Y-.49*Z),unit(Z+.49*Y))
 knot([0,80,156],15,backB)
 diamond(91*Y+Z*174,5.33,B=backB)
 line([[0,85,166],[0,87,169],[0,88,170]],.63,gold,'metal',13)
 ring([0,86,168],2*X,2.31*backB[2],.56,gold,n=20,k=7)
 bead(Y*94+Z*180,1.68)
 tassel([0,95,181],37,4.86,(X,unit(Y-.62*Z),unit(Z+.62*Y)))
exec(open('express.py',encoding='utf-8-sig').read())
def tilt():
 a=-.131;b=.053
 mat=A([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])@A([[cos(b),sin(b),0],[-sin(b),cos(b),0],[0,0,1]])
 for groupid in data:
  for v,c,f in data[groupid]:
   v[:]=(v-Z*126)@mat+Z*126-X*4-Y*6
   if id(v) in face_offsets:face_offsets[id(v)][:]=face_offsets[id(v)]@mat
import life
def write():
 os.makedirs('pieces',exist_ok=True)
 contents=[]
 for j,((name,mat),items) in enumerate(data.items()):
  fs=[];count=0
  for v,c,f in items:
   fs.append(f+count);count+=len(v)
  v=np.concatenate([x[0] for x in items]);c=np.concatenate([x[1] for x in items])
  f=np.concatenate(fs)
  assert np.isfinite(v).all() and np.isfinite(c).all()
  import offset
  offset.reshape(name,v)
  extra=life.motion(name,v)
  if id(items[0][0]) in face_offsets:
   delta=np.concatenate([face_offsets[id(d[0])] for d in items])
   if name.startswith('03'):extra['key_Smile']=delta
   else:
    extra['key_BlinkR']=delta*ext(v[:,0]<-5)
    extra['key_BlinkL']=delta*ext(v[:,0]>=-5)
  if mat=='brocade':
   extra['uv']=np.concatenate([fabricUV[id(d[0])] for d in items])
   assert len(v)==len(extra['uv'])
  np.savez('pieces/%d'%j,v=v,c=clip(c,0,1),f=f,**extra)
  contents.append([name,mat,len(v),len(f)])
 json.dump(contents,open('pieces/index.json','w'))
 print(len(contents),sum(a[2] for a in contents),'vertices',sum(a[3] for a in contents)*2,'triangles')
if __name__=='__main__':
 face();drawkeys();coiffure();tilt()
 if 'head' not in sys.argv:exec(open('gown.py',encoding='utf-8-sig').read())
 write()
