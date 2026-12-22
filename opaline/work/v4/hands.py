def surface(F,o,h):
 dims=A(F.shape)-1
 ids=np.arange(np.prod(dims),dtype='i').reshape(dims)
 sums=np.zeros((ids.size,3),'f');ct=np.zeros(ids.size,'i')
 quads=[];B=np.eye(3,dtype='i')
 for k in range(3):
  U,V=B[(k+1)%3],B[(k+2)%3]
  p=np.array(np.where(np.diff(F<0,axis=k))).T
  q=np.stack([p,p-U,p-U-V,p-V],1)
  assert q.min()>=0 and np.all(q<dims)
  face=ids[tuple(q.transpose(2,0,1))]
  a=F[tuple(p.T)];b=F[tuple((p+B[k]).T)]
  v=p+B[k]*ext(a/(a-b))
  face[a>0]=face[a>0,::-1]
  quads.append(face)
  for l in range(4):
   np.add.at(sums,face[:,l],v);np.add.at(ct,face[:,l],1)
 ok=ct>0
 v=sums[ok]/ext(ct[ok]);faces=(np.cumsum(ok)-1).astype('i')[np.concatenate(quads)]
 for amt in [.42,-.29,.42,-.29,.38]:
  w=np.zeros_like(v);cnt=np.zeros(len(v))
  for i in range(4):
   np.add.at(w,faces[:,i],v[faces[:,(i+1)%4]])
   np.add.at(cnt,faces[:,i],1)
  v+=amt*(w/ext(cnt)-v)
 return v*h+o,faces
def sculpt_hand(s,base):
 group('14  ·  Fingers')
 D=unit(A([s*(.73 if s==1 else .594),-.237,.834]))
 U=unit(A([s*.812,0,-.59]))
 V=unit(np.cross(U,D))*s;U=unit(np.cross(D,V))*s
 curl=(.47 if s==1 else .127)
 U,V=U*cos(curl)+V*sin(curl),V*cos(curl)-U*sin(curl)
 def to(v):return A(v)@A([U,V,D])+base
 h=.29;origin=A([-25,-21,-14.])
 xx,yy,zz=np.ogrid[-25:20:h,-21:16:h,-14:56:h]
 field=np.full((len(xx),yy.shape[1],zz.shape[2]),40,'f')
 def fuse(layer,k,region=None):
  if region is None:region=(slice(None),)*3
  f=field[region]
  f[:]=minimum(f,layer)-maximum(k-abs(f-layer),0)**2/(4*k)
 def ell(x,y,z,r,e,b,blend,lean=0):
  q=(sqrt(((xx-x-lean*(zz-z))/r)**2+((yy-y)/e)**2+((zz-z)/b)**2)-1)*minimum(r,e)
  fuse(q,blend)
 def tendon(p,q,r1,r2,k):
  margin=max(r1,r2)+k+1.3
  low=maximum(0,((minimum(p,q)-margin-origin)/h).astype(int))
  high=minimum(field.shape,((maximum(p,q)+margin-origin)/h+1).astype(int))
  sl=tuple(slice(i,j) for i,j in zip(low,high))
  x,y,z=xx[sl[0]]-p[0],yy[:,sl[1]]-p[1],zz[:,:,sl[2]]-p[2]
  dx,dy,dz=q-p
  t=clip((x*dx+y*dy+z*dz)/(dx*dx+dy*dy+dz*dz),0,1)
  d=sqrt((x-dx*t)**2+(y-dy*t)**2+(z-dz*t)**2)-r1-(r2-r1)*t
  fuse(d,k,sl)
 ell(0,.15,6,8.8,6.42,14.8,1.7)
 ell(.8,.23,15.1,10.57,5.85,11.07,2.32)
 ell(-5.76,-1.47,12.2,5.37,5.02,10.8,1.94,-.24)
 ell(6.3,-.34,12.6,4.33,4.89,11,2.1,.18)
 fingers=[];joints=[]
 for i,(x,l,root,spread,bend) in enumerate([(-7.49,23.5,22.8,-1.65,.54),(-2.34,25.4,23.8,-.38,.92),(2.82,23.9,22.9,1.01,1.01),(7.75,18.8,20.6,2.54,.94)]):
  spread*=.778 if s>0 else .974
  bend*=1.38 if s>0 else 1.17
  px=[x*.745,x,x+spread*.52,x+spread*.82,x+spread]
  py=A([1.1,1.35,1.21,-2.09,-7.17])*bend-abs(i-1)*.59
  pz=A([root-7,root,root+.438*l,root+.759*l,root+l])
  p=stack(px,py,pz)
  r=A([3.41,2.76,2.31,1.97,1.69])*[1,1.04,.97,.86][i]
  for n in range(4):tendon(p[n],p[n+1],r[n],r[n+1],[2.33,1.07,.55,.43][n])
  ell(x,py[1]+1.31,root-.64,r[1],2.15,3.01,1.21)
  for n in [2,3]:
   ell(*p[n],r[n]*1.017,r[n]*.986,2.1,.31)
   joints.append((p[n],r[n]))
  fingers.append((p,r))
 thumb=A([[-5,-1.55,7],[-9.72,-1.96,15.35],[-14.24,-2.07,21.36],[-16.92,-3.62,26.4],[-18.79,-5.48,30.]])
 radii=[4.8,3.74,3.12,2.62,2.03]
 for i in range(4):tendon(thumb[i],thumb[i+1],radii[i],radii[i+1],[2.7,1.8,.83,.53][i])
 fingers.append((thumb,radii))
 v,f=surface(field,origin,h)
 if s>0:f=f[:,::-1]
 x,y,z=v.T
 flush=.21*ease((z-21)/20)+.14*g((z-23)/3.4)+.16*g((x+13)/3)
 for p,r in joints:flush+=.19*g((x-p[0])/r)*g((z-p[2])/1.81)
 tone=grad('ffdfda','ff868b',flush)
 data[part,'skin'].append((to(v).astype('f'),tone.astype('f'),f))
 group('14a  ·  Opal nails')
 for i,(P,R) in enumerate(fingers):
  t=lin(22)[:,None];q=(lin(15)*2-1)[None,:]
  d=unit(P[-1]-P[-2]);u=unit(np.cross(Y,d));v=np.cross(d,u)
  if i==4:u,v=u*.63+v*.777,v*.63-u*.777
  rr=R[-1]
  w=rr*.727*(.5+.49*maximum(.0001,sin(t*pi))**.45)
  nail=P[-1]+ext(q*w)*u+ext((t-.658)*rr*2.57)*d+ext(rr*(1.27-.269*t-.247*q*q-.165*t**6))*v
  col=grad('f3a6b5','ffefee',.04+.84*ease((t-.71)/.18)+.42*g((t-.07)/.093))
  grid(to(nail),col,'pearl',False,rev=s<0)
  tube(to(nail[5:16,4]+.039*v),[.01,.086,.02],white,'pearl',k=5)
  for n in [2,3]:
   cc=P[n];v0=unit(P[n+1]-P[n-1]);v1=unit(np.cross(v0,u))
   q=lin(13)*2-1
   p=cc+ext(q*R[n]*.56)*u+ext(R[n]*(.997-.155*q*q))*v1+ext(.17*q*q)*v0
   tube(to(p),[.01,.095,.01],'ea969a','skin',k=5)

 group('14b  ·  Cuff lace')
 a=circ(91)[None,:];t=lin(16)[:,None]
 rad=9.49+.57*sin(a*14+.12)*t+.59*cos(t*pi*2)
 cuff=to(stack(rad*sin(a),(.923*rad-.75*t)*cos(a),-1+t*(9+1.21*cos(a*14))))
 grid(cuff,grad('d6bfea','fffaff',.68+.23*cos(a*7)+.15*sin(t*pi)),'silk',rev=s<0)
 for j in [0,6,14]:loopline(cuff[j],.58,gold if j==6 else white,'pearl',k=6)
 for p in cuff[12,::7]:bead(p,1.05,white,9)
 knot(to([-.4,9.96,4.41]),4.26,(U,V,D))
