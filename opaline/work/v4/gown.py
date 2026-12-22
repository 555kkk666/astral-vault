def trim(p,r=1.1,beads=True):
 closed=np.linalg.norm(p[-1,0]-p[-1,-1])<8
 draw=loopline if closed else tube
 draw(p[-1],r,white,'pearl',k=8)
 draw(p[-2],r*.36,'dcb8df','pearl',k=6)
 if beads:
  for a in p[-1,::12]:bead(a,1.09,white,8)
def edgelace(P,count,depth=4,closed=True):
 # build a delicate double scallop and tiny picots on arc-length parameterized edge
 e=P[-1];d=unit(e-P[-3])
 if closed:e=np.vstack([e,e[:1]]);d=np.vstack([d,d[:1]])
 s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]
 u=lin(count*11+1)
 a=pi*count*u
 c=CubicSpline(s/s[-1],e)(u)
 D=unit(CubicSpline(s/s[-1],d)(u))
 r=abs(sin(a))**.83
 for h,tone,size in [(depth,white,.456),(depth*.58,'e6c9e7',.303)]:
  thread=c+ext(.27+h*r)*D
  tube(thread,size,tone,'pearl',k=5)
 # little pearl drops following the scallops
 for p in (c+ext(.27+depth*r)*D)[5::22]:bead(p,.92,white,7)
def damask(p,n=14,rows=1):
 # form each blossom on a local surface patch measured in millimetres
 from scipy.ndimage import map_coordinates
 P=p
 closed=np.linalg.norm(p[-1,0]-p[-1,-1])<8
 if closed:P=np.concatenate([P,P[:,:1]],axis=1)
 nt,nq=P.shape[:2]
 N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
 if np.median(N[-1,:,0]*P[-1,:,0]+N[-1,:,1]*P[-1,:,1])<0:N=-N
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P[-1],axis=0),axis=1))]
 depth=np.zeros((nt,nq));depth[1:]=np.cumsum(np.linalg.norm(np.diff(P[::-1],axis=0),axis=2),axis=0)
 step=arc[-1]/n
 for i in range(n):
  u=(i+.5)*step
  scale=min(1.11,step/26)
  if part.startswith('11'):scale*=.88
  def surface(x,y,z=.41):
   # offset along the cloth normal to keep fine cords on the face
   a,b=np.broadcast_arrays(np.interp(u+x*scale,arc,np.arange(nq)),(y*scale+3.2))
   k=clip(a.astype(int),0,nq-2);f=a-k
   dep=depth[:,k]*(1-f)+depth[:,k+1]*f
   j=clip((dep<b).sum(0),1,nt-1)
   ii=np.arange(len(j));t=nt-j-(b-dep[j-1,ii])/maximum(1e-6,dep[j,ii]-dep[j-1,ii])
   return np.stack([map_coordinates(P[:,:,l]+z*N[:,:,l],[t,a],order=1) for l in range(3)],axis=1)
  if i%2:
   t=lin(22)
   for s in [-1,1]:
    frost(surface(5.29*s*sin(t*pi)*(.55+t),3+15.6*t),.43,'fdf0ff',k=5)
   bead(surface(A([0]),A([18]))[0],1.06*scale,'ebc991',7)
   continue
  t=lin(27)
  for s in [-1,1]:
   x=8.65*s*sin(pi*t)**1.14*(1-.132*sin(t*2*pi))
   frost(surface(x,2.22+23.4*t),.67,'d6b0df',k=5)
   frost(surface(x*.87,2.32+22.72*t),.32,white,k=5)
   q=lin(20)*pi*2
   tube(surface(s*(5.36+2.2*cos(q)),6.16+2.23*cos(q)+.91*sin(q)),.39,white,'pearl',k=5)
  for h in range(6):
   a=h*pi/3
   q=lin(19)*2*pi
   r=3.151+2.59*cos(q);w=1.44*sin(q)
   path=surface(r*cos(a)-w*sin(a),13.15+r*sin(a)+w*cos(a),.595)
   tube(path,.569,white,'pearl',k=5)
  bead(surface(A([0.]),A([13.15]),.68)[0],1.25*scale,white,9)
  bead(surface(A([0.]),A([25.49]))[0],1.01*scale,'efd2ac',8)
 # silver couching near the hem
 t=lin(4*n*8+1);height=2.33+1.34*cos(t*2*pi*n)
 f=np.interp(t*arc[-1],arc,np.arange(nq))
 pos=nt-1-height/maximum(.4,np.interp(f,np.arange(nq),depth[1]))
 ridge=np.stack([map_coordinates(P[:,:,l]+.42*N[:,:,l],[pos,f],order=1) for l in range(3)],axis=1)
 tube(ridge,.49,'f2d8d4','pearl',k=6)
def gowns():
 group('12  ·  Petal skirt')
 for j in range(2):
  a=circ(288)[None,:];t=lin(64)[:,None]
  x=47+34*ease(t*1.6)+19*t+12*j*t
  y=40+29*ease(t*1.65)+18*t+13*j*t
  q=11*a+1.28*sin(a*4+t*2)+.91*t+.26*j+.53*cos(t*5+a*3)*t
  w=t**1.55*(9*sin(q)+2.5*sin(q*2)+3.2*cos(7*a))+(1.18+1.34*t)*sin(q)
  z=mix(340-10*sin(a)**2,457+31*sin(a)**2+14*(1-cos(a))-11*j+9*sin(6*a+.5)+7.1*cos(q)+11*sin(a*3+1.12)-15*g((abs(sin(a))-.16)/.32),t)
  p=stack((x+w)*sin(a),-(y+w)*cos(a),z)
  brocade(p,grad('cbacdf',white if j else 'ebd4f7',.77+.12*sin(q)+.1*cos(a*5)+.067*sin(24*a+2*t)),'silk' if j else 'lining')
  trim(p,1.28)
  if j:damask(p,24)
  else:edgelace(p,78,4.51)
 # cascading side trains
 for s in [-1,1]:
  for j in range(4):
   group('13  ·  Cascades '+str(j+1))
   # each panel unfurls to the sides and narrows at its tip
   short=[743,601,495,402][j];long=[912,709,574,489][j]
   t=lin([160,118,109,73][j])[:,None]
   b=lin(184)[None,:]
   angle=(.719-.33*j/3)+(2.06+.31*j/3)*b
   ht=short+(long-short)*(1-abs(b-.48)*1.85)**1.22
   z=338-2*j-6*sin(angle)**2+t*(ht-335)+t**2*(14*sin(7*pi*b+j+.7)+6*sin(5*pi*b))
   v=clip((z-330)/320,0,1.8)
   phase=2*pi*(z-330)/(163+9*b)+1.17*sin(3*pi*b)-.5*s+.27*j
   curl=ease((v-.07)/.69)
   theta=angle+(.171*sin(phase+.56)+.048*sin(phase*1.9+.87))*curl*(1-b)**2+.062*sin(phase+b*4)*curl
   w=angle*12.1+.47*sin(phase)+.38*cos(angle*5+v)+v*1.15+.54*sin(3.56*v+7*b)
   q=cos(w)+.23*sin(w*2)+.075*sin(3*w+phase*.4)
   radius=46+148*(1-exp(-v*1.76))-35*ease((v-.98)/.68)
   base=(7.47+5.15*v)*q+9*sin(phase+.78*b)+2.87*sin(w*2-.41)+3.18*cos(4*phase+b)*b
   fullness=base*(1-exp(-5*v))+(11*j+4)*t**2.23+8*sin(5*pi*b+t)*t
   x=(radius+fullness)*sin(theta)+t*(10*sin(phase+.44)+3*q)*(1-b)**2+29*curl*(1-b)**3
   y=-(radius*.84+fullness)*cos(theta)+v**1.65*(38-5*j)+sin(phase)*t*23
   y-=t*(12+6*j)*(1-b)**3
   y=-100-7*j+np.logaddexp((y+100+7*j)/10,0)*10+12*cos(w)*t*(1-b)**2-8*curl*cos(phase)*(1-b)**2
   z+=curl*(6*cos(phase-.4)*(1-b)**3+5*sin(16*b+phase))
   x+=14*t**2*sin(phase+1.3)*b
   p=stack(s*x,y,z)
   tone=.702+.187*q+.074*cos(w*2-.25)+.088*cos(phase)+.084*t+.056*sin(w*4+phase)
   brocade(p,grad('b593d3' if j<2 else 'c7a1de',white,tone),'silk',False,rev=s<0)
   trim(p,1.35)
   for idx in [0,-1]:
    tube(p[:,idx],1.38,white,'pearl')
    tube(p[:,idx+(1 if not idx else -1)],.53,'efbfcd','pearl',k=6)
   # Fold back a slim bias binding; inset a pearl-thread scallop.
   for idx in [0,-1]:
    L=p[:,idx]
    B=unit(p[:,2 if idx==0 else -3]-L)
    T=unit(np.gradient(L,axis=0))
    N=unit(np.cross(T,B))
    e=lin(len(L))
    R=3.4+1.24*sin(2*pi*e*[25,17,13,6][j])
    tube(L+ext(R)*B+N*.23,.41,'f0c6d9','pearl',k=6)
    tube(L+ext(R+1.07)*B+N*.21,.36,white,'pearl',k=5)
    if not idx and j<3:
     for pt in (L+ext(R+.46)*B+N*.38)[17::7]:bead(pt,1.12,white,8)
   damask(p,13)
   if j<2:edgelace(p,52,4.36,False)
   if j in [1,2,3]:
    for bidx in ([9,112] if j==1 else ([6] if j==2 else [0,175])):
     pt=p[-1,bidx]
     B=(X,-Y if bidx<100 else Y,Z)
     anchor=pt+B[1]*(12 if bidx<100 else (15 if j==1 else 32))+Z*14
     if bidx>100 and j==1:anchor+=X*s*3.7
     line([pt,pt+B[1]*(7 if bidx<100 or j==1 else 18)+Z*3,anchor-Z*8],.89,gold,'metal',10)
     bead(pt,2.15)
     diamond(anchor,7.13,B=B)
     if j==3:
      old=anchor;anchor=anchor+Z*20
      line([old,anchor],.7,gold,'metal',4)
      diamond(anchor,6.71,B=B)
     tassel(anchor+Z*9,51 if j==1 else 38,6.25,B=B if bidx<100 else (X,unit(Y-.63*Z),unit(Z+.63*Y)))
  group('15  ·  Waist garlands')
  p0=A([s*36,-48,341])
  knot(p0,12.3)
  diamond(p0+Z*17-Y*19,5.56)
  tassel(p0+Z*24-Y*23,32,4.49,B=(X,unit(-Y-Z*.635),unit(Z-Y*.635)))
  P=spline([[0,-50,350],[s*14,-51,350],[s*25,-50,345],p0],lin(19))
  for p in P:bead(p,1.55)
  line([p0+Z*10,p0+Z*22-Y*14,p0+Z*35-Y*28],1.18,gold,'metal',13)
 group('16  ·  Grand ribbon')
 bow([0,174,366],55,(X,Y,Z))

def frost(P,r=.64,c=white,m='pearl',k=7):
 tube(P,[.045,r,r,r,.045],c,m,k=k)
exec(open('porcelain.py',encoding='utf-8-sig').read())
def torso():
 group('08  ·  Porcelain torso')
 F=[[148,17,16,17],[171,16,16,17],[185,19,18,21],[193,39,24,27],[203,62,30,33],[213,71,35,36],[228,62,44,40],[238,57,55,40],[252,56,65,39],[263,56,68,38],[275,52,60,38],[287,46,42,36],[303,43,35,34],[315,42,34,34],[334,46,39,40],[357,55,42,48],[386,64,44,54],[418,56,37,47]]
 def sample(a,z,dr=0):
  w,f,b=np.moveaxis(ramp(z,F),-1,0)
  x=(w+dr)*sin(a)
  y=-(np.where(cos(a)>0,f,b)+dr)*cos(a)
  y-=g((z-255)/24)*(9*g((abs(x)-30)/18)-6.4*g(x/6))*ease(cos(a)*3)
  return stack(x,y,z)
 a=circ(168)[None,:]
 def top(a):return 247+12*g(sin(a)/.22)-8*g((abs(sin(a))-.63)/.32)+8*ease((.45-cos(a))/.6)
 t=lin(57)[:,None];z=mix(150,top(a)+2,t)
 p=sample(a,z)
 sculpt_shoulder(F)
 group('09  ·  Fleur corsage')
 a=circ(200)[None,:]
 def body(a,t):
  z=mix(top(a),350-15*sin(a)**2,t)
  return sample(a,z,1.72+.46*sin(6*a+z*.28)+.42*cos(8*a-z*.41)+.95*g((z-281)/9))
 t=lin(79)[:,None];p=body(a,t)
 brocade(p,grad('c19eda',white,.79+.15*cos(8*a)+.076*cos(17*a+sin(t*11))-.38*g((p[:,:,2]-287)/6)))
 for tt,r,c,m in [(0,1.55,white,'pearl'),(.043,.53,gold,'metal'),(.94,.79,lil,'pearl'),(.987,1.8,snow,'pearl')]:
  loopline(body(a[0],tt),r,c,m)
 a=circ(536)[None,:];t=lin(10)[:,None]
 p=body(a,0)+ext(2*t+1.3*t*cos(a*62))*stack(sin(a),-cos(a),0)-ext(t*(4.3+1.36*sin(31*a)))*Z
 grid(p,grad('d0a6d6',white,.5+.5*t),'silk',rev=True)
 loopline(p[-1],.57,white,'pearl')
 for pt in p[0,::6]:bead(pt,1.17,white,9)
 for s in [-1,1]:
  t=lin(55)
  for ang in [.51,.99,1.19,2.18,2.37]:
   a=s*ang*(.85+.20*t+.07*sin(pi*t))
   p=body(a,t)+stack(sin(a),-cos(a),0)*.47
   tube(p,.94 if ang==.51 else 1.43,'e1c2ef','pearl')
   tube(p+stack(sin(a),-cos(a),0)*.75,.32,gold if ang in [.99,2.18] else white,'metal')
  for i in range(5):
   p=body(s*(.18+.59*t),.43+i*.104-.102*t+.04*sin(pi*t)) + stack(s*.4,-.8,0)
   frost(p,.69,'d0a6da')
  P=[[s*7,-38,209],[s*26,-39,219],[s*41,-41,229],[s*49,-40,245],[s*55,-32,252],[s*70,-17,252]]
  line(P,1.7,lil,'pearl',45)
  for p in spline(P,lin(24)):bead(p-Y*1.45,1.07,white,9)
  for i in range(5):
   a0=.05+i*.186
   b=lin(23)
   a=s*(a0+.186*b)
   strand=body(a,.071+.065*(sin(pi*b))**.86)+stack(sin(a),-cos(a),0)*1.21
   tube(strand,.39,'ebc8aa','metal',k=6)
   bead(strand[0],1.11,white,9)
   bead(strand[11],.85,white,9)
  # silk lacing with bound eyelets
  for i in range(4):
   t0=.546+i*.101
   p=body(s*.498,t0)+A([s*.71,-1.19,0])
   ring(p,A([1.32,s*.6,0]),1.45*Z,.32,gold,'metal',n=13,k=5)
   bead(p,1.02,snow,8)
  t=lin(47)
  band=body(s*(.32+.51*t),.32+.068*sin(t*pi))+stack(s*(.34+.54*t),-1,0)
  frost(band,.48,lil)
  # paired buds in the channels
  for j in range(3):
   q=lin(32)*2*pi
   centre=.68+.041*j
   pos=.56+j*.122
   for side in [1,-1]:
    angles=s*(centre+side*(.049+.051*cos(q)))
    petal=body(angles,pos+.041*cos(q)+.014*sin(q))+stack(sin(angles),-cos(angles),0)*.94
    tube(petal,.41,white,'pearl',k=6)
 for z,r in [(270,5.75),(296,8)]:
  p=body(0.,(z-top(0))/(350-top(0)))-Y*3
  diamond(p,r)
  if z==296:tassel(p+Z*11,29,5)
  else:
   for s in [-1,1]:line([p+X*5*s,[s*24,-72,266],[s*43,-51,258],[s*50,-40,248]],.73,white,'pearl')
 group('10  ·  Choker')
 t=lin(20)[:,None];a=circ(112)[None,:]
 p=sample(a,178+t*(20+12*cos(a)**4),1.37+1.7*t+.88*cos(25*a)*t)
 grid(p,grad('b991d0',snow,.54+.21*sin(25*a)+.22*t))
 for j in [0,-1]:loopline(p[j],.82,gold,'metal')
 edgelace(p,47,2.77)
 knot([0,-35,203],13.4)
 diamond(-Y*43+Z*220,6.1)
 for s in [-1,1]:
  for p in spline([[0,-37,211],[s*8,-39,217],[s*19,-38,216],[s*26,-29,211]],lin(14)):bead(p,1.29)
def sleeves(s):
 group('11  ·  Bell sleeves')
 def path(z):return stack(s*(60+.239*(z-216)+.00109*(z-216)**2),-.31*(z-220),z)
 t=lin(64)[:,None]
 a=circ(96)[None,:];u=stack(s*sin(a),-cos(a),-.43*sin(a)+.12*cos(a))
 z=260+t*180
 p=path(z)+u*ext(ramp(z,[[201,.2],[207,13.8],[222,17.5],[250,17.2],[277,15.7],[307,14.6],[330,13],[354,14.6],[387,12.1],[433,8.6],[438,7],[440,5]])[:,:,0])
 grid(p,grad('ffdfda','ff9caa',.195*g((z-228)/8)+.32*g((z-435)/9)),'skin',rev=s<0)
 for j,(st,end,r0,r1,mat) in enumerate([(249,284,18,25,'silk'),(265,315,18,33,'silk'),(275,441,17,44,'lining'),(277,421,19,47,'silk')]):
  t=lin(75 if j>=2 else 24)[:,None];a=circ(144)[None,:]
  u=stack(s*sin(a),-cos(a),-.501*sin(a)-.09*cos(a))
  q=a*(9 if j<=1 else 8)+t*1.42+.48*sin(a*3+.47*j+t)+j*1.46+.76*sin(a*2+4*t)*t
  wave=sin(q)+.218*sin(q*2+.43)+.07*cos(q*3+.75)
  z=mix(st,end,t)+(3+j*1.02)*t**3*cos(q)
  r=r0+(r1-r0)*t**1.4+t**1.24*(3+j*1.68)*wave+.84*sin(q-.28)*t
  if j==3:r+=3.75*sin(t*pi)+1.06*sin(q*2+sin(3*t))*sin(pi*t)+1.78*sin(q*.5+t*7)*t
  p=path(z)+u*ext(r)
  brocade(p,grad('c5a0df',white if j!=2 else 'efdcff',.745+.15*wave-.19*g((t-.05)/.17)+.104*sin(q*2)*t+.056*cos(q*3-.9)*t),mat,rev=s<0)
  for ix in ([-1,-3] if j==3 else [-1]):loopline(p[ix],.84 if ix==-1 else .38,white if ix==-1 else 'dfb9df','pearl')
  if j>=2:
   for i in range(0,144,8):bead(p[-1,i],1.07,white,9)
   if j==3:damask(p,14)
   if j==2:edgelace(p,47,4.25)
  if j==1:edgelace(p,28,3.32)
  if j==0:
   for ix in [0,4]:loopline(p[ix],1.2,lil,'pearl')
   for pt in p[0,::5]:bead(pt,1.56)
 o=path(254)-Y*23+X*s*3
 knot(o,9.6)
 diamond(o+Z*13-Y*6,4.37)
 tassel(o+Z*18-Y*9,19,3.4)
 sculpt_hand(s,path(435))
exec(open('hands.py',encoding='utf-8-sig').read())
torso();sleeves(1);sleeves(-1);gowns()
def legs(s):
 group('20  ·  Porcelain legs')
 off=s*14
 L=[[380,32,3,28,36],[406,34,4,34,43],[447,36,1,36.3,44.6],[485,37,-3,36.4,43.8],[525,35,-5,33,38],[561,31,-4,28.2,33],[600,27,-6,24,27.1],[618,25,-8,23.1,25.1],[630,24,-6,22.6,24.6],[646,24,0,21.9,24],[672,24.2,6,23.6,27.7],[703,24.4,11,24.1,29.7],[731,23,12,21.8,26],[775,20,10,16.65,20],[820,18,5,13.9,16.8],[852,18,4,13.6,16.2],[867,18,5,13.4,16.5],[879,18,7,11.3,14],[888,18,10,1,1]]
 def leg(z,a,r=0):
  x,y,rx,ry=np.moveaxis(ramp(z,L),-1,0)
  return stack(s*x+(rx+r)*sin(a),y+off*ease((z-397)/380)-(ry+r)*cos(a)-1.6*g((z-624)/10)*cos(a)**6,z)
 a=circ(92)[None,:];z=lin(158)[:,None]*460+380
 p=leg(z,a)
 grid(p,grad('ffe2de','f59ea7',.15*g((z-475)/53)+.30*g((z-623)/22)+.17*g((z-843)/16)+.15*sin(a)**4),'skin')
 group('21  ·  Venetian lace')
 for zz in ([501,837] if s==1 else [837]):
  N=23 if zz==501 else 12
  t=lin(16)[:,None];a=circ(12*N)[None,:];z=zz+(t-.5)*(15.1+4.08*cos(a*N))
  p=leg(z,a,2.2+.93*sin(a*2*N)*cos(pi*t))
  grid(p,grad('c49bdb','fffaff',.66+.28*sin(a*N*2+t*5)),'silk')
  for j in [0,4,-5,-1]:loopline(p[j],.68,white,'pearl',k=6)
  for j in range(N):
   q=lin(23)*2*pi
   loopline(leg(zz+4.76*cos(q),(j+sin(q)*.46)*pi*2/N,3.17),.64,snow,'pearl',k=5)
   bead(leg(zz,j*pi*2/N,3.6),1.35,white,9)
  if zz==501:
   edgelace(p,32,2.55)
   pt=leg(zz,.16,5)
   knot(pt,10.78)
   diamond(pt+Z*14,4.46)
   tassel(pt+Z*20,28,4.6)
  else:
   bow(leg(zz,1.26*s,5),17,(X*.716+Y*s*.698,X*s*.698-Y*.716,Z))
   knot(leg(zz,0,4),6)
 group('22  ·  Ballet heels')
 # pitched foot, sole and closed vamp
 def foot(x,y,z):return stack(s*18+x-s*.092*y,y+off,z)
 # profile runs from toe to heel
 f=[[-82,.03,951,951.1],[-81.5,4,945,954],[-80,7.6,940,955],[-78,10,936,955],[-74,13,933,955],[-67,16,929,955],[-56,19,925,956],[-46,19,918,956],[-37,18,908,953],[-28,16,894,944],[-18,14.5,875,929],[-11,14,862,918],[-4,14,855,911],[7,13,855,905],[16,14,857,902],[22,13,871,898],[26,8,880,894],[28,5,884,892],[29,.1,888,888.4]]
 a=circ(80)[None,:];y=(-26.5-55.5*cos(pi*lin(126)))[:,None]
 toe=ease((y+82)/2.6)*ease((29-y)/2.1)
 r,top,bot=np.moveaxis(ramp(y,f),-1,0)
 bot=mix(955.64,bot,ease((y+82)/6.9))
 m=lambda q:np.sign(q)*abs(q)**.77
 # Blend the arch and heel into the lower leg under the lace.
 def distance(x,y,z):
  rr,zt,zb=np.moveaxis(ramp(clip(y,-82,29),f),-1,0)
  low=maximum(.1,rr-.84)
  h=maximum(.1,(zb-zt)*.5-.49)
  mid=.5*(zt+zb)
  pf=((abs((x+s*.092*y)/low)**2.595+abs((z-mid)/h)**2.595)**(1/2.595)-1)*minimum(low,h)
  pf=maximum(pf,maximum(-81.66-y,y-28.3))
  xc,yc,rx,ry=np.moveaxis(ramp(clip(z,829,888),L),-1,0)
  legdist=(sqrt(((x-(xc-18)*s)/rx)**2+((y-yc)/ry)**2)-1)*minimum(rx,ry)
  legdist=maximum(legdist,maximum(z-887,833.11-z))
  fusion=7*ease((z-844)/11)
  return minimum(pf,legdist)-maximum(fusion-abs(pf-legdist),0)**2/(4*maximum(.01,fusion))
 size=.61
 xx,yy,zz=np.ogrid[-32:34:size,-85:35:size,830:962:size]
 field=distance(xx,yy,zz).astype('f')
 verts,quads=surface(field,A([-32.,-85.,830.]),size)
 verts+=A([s*18,off,0])
 heelTone=grad('ffe2de','f59ea7',.16*g((verts[:,2]-842)/16)+.098*g((verts[:,2]-884)/20))
 data[part,'skin'].append((verts.astype('f'),heelTone.astype('f'),quads))
 del xx,yy,zz,field
 lip=clip(.05+.96*ease((-y-31)/18)+.948*ease((y-8)/15),0,1)
 up=mix(1.55-.33*ease((y+30)/50),pi,lip)
 a=(lin(53)[None,:]*2-1)*up
 p=foot((r+.91*toe)*m(sin(a)),y,mix(top-1.46*toe,bot+1.17*toe,.5+.5*m(cos(a))))
 grid(p,grad('c39ddb',white,.67+.29*cos(2*a)),'pearl',False,False)
 for i in [0,-1]:tube(p[49:106,i],1.06,white,'pearl')
 a=circ(54)[None,:]
 p=foot((r+1.2*toe)*m(sin(a)),y,bot-.22*toe+2.98*toe*m(cos(a)))
 grid(p,grad('90609c','e6c4f0',.33+.43*sin(a)**2),'sole',rev=False)
 for i in [12,42]:tube(p[0:-2,i],.62,gold,'metal')
 z=lin(52)[:,None]*61+898
 w=ext(seg([11,8,6.3,5.12,4.48,4.22,4.23,5,5],lin(52)))
 p=foot(w*sin(a),13+2.1*sin(z/30)-w*1.04*cos(a),z)
 grid(p,grad('b182c1',snow,.68+.185*sin(a*6)),'pearl')
 for i in [3,47,50]:loopline(p[i],.84,gold,'metal')
 # flat satin binding following the arch of the foot
 cap=lin(8)[:,None];a=circ(48)[None,:]
 grid(foot(5*(1-cap)*sin(a),13+2.1*sin(959/30)-5.2*(1-cap)*cos(a),959+cap*.4),'9773a0','sole')
 for side in [-1,1]:
  # Trace the piping over the instep by projecting the ribbon onto the foot.
  u=lin(83)
  cy,cz=spline([[-48,933],[-38,920],[-23,901],[-13,878],[-8,858],[-5.3,839]],u).T
  tangent=unit(np.column_stack([np.gradient(cz),-np.gradient(cy)]))
  q=lin(13)[None,:]*2-1
  yy=ext(cy)+q*2.27*ext(tangent[:,0])
  zz=ext(cz)+q*2.27*ext(tangent[:,1])
  lo=-s*.092*yy
  hi=lo+25*side
  for _ in range(14):
   x=(lo+hi)*.5
   valid=distance(x,yy,zz)<0
   lo=np.where(valid,x,lo);hi=np.where(valid,hi,x)
  p=stack(hi+side*(.89-.42*q*q)+s*18,yy+off,zz)
  grid(p,grad('c698d9',white,.93-.23*q*q),'pearl',False,rev=side>0)
  for idx in [0,-1]:tube(p[:,idx],.375,gold,'metal',k=6)
  for a in [.21,.42,.65,.834]:bead(p[int(82*a),6]+side*.4*X,.963,white,9)
  diamond(leg(844,side*.94,3.34),2.77,B=(X*.69+Y*side*.724,X*side*.724-Y*.69,Z))
 # petite shoe buckle
 B=(X,-Y*.76-Z*.65,Z*.76-Y*.65)
 toept=foot(0,-65,924)
 bow(toept,10.56,B)
 knot(toept+B[1]*3.42,4.78,B)
 for i in range(7):
  a=pi*(.19+.103*i)
  bead(toept+cos(a)*X*13+sin(a)*B[2]*6.36-B[1]*1.4,.923,white,8)
exec(open("pose.py",encoding="utf-8-sig").read().split("\nshape()")[0])
for s in [1,-1]:
 start={key:len(rec) for key,rec in data.items()}
 legs(s)
 for key,records in data.items():
  for v,c,f in records[start.get(key,0):]:footprints(v,s)
def wing(s):
 group('17  ·  Violet membrane')
 # leading arm and fan
 ribs=[[[143,108,185],[116,96,215],[81,79,235],[51,61,246],[32,33,250]],
       [[143,108,185],[137,114,223],[126,121,257],[105,127,299],[80,129,339]],
       [[143,108,185],[146,117,226],[149,138,275],[144,151,319],[133,159,365]],
       [[143,108,185],[166,124,223],[180,146,265],[186,162,314],[182,172,359]],
       [[143,108,185],[187,127,223],[224,163,279],[242,184,341],[239,199,404]]]
 for j in range(4):
  a=lin(109)[None,:];t=lin(99)[:,None]
  lo=spline(ribs[j],lin(99))[:,None];hi=spline(ribs[j+1],lin(99))[:,None]
  f=mix(lo,hi,ext(a))
  arch=maximum(0,sin(pi*a))**.66
  f[:,:,2]-=arch*t**2.35*[16,54,61,70][j]
  f[:,:,1]+=arch*(sin(t*pi*.84)*9+t*3)+1.47*sin(a*6*pi+t*2)*sin(t*pi)*arch
  wave=.06*sin(5*a+t*6)+.09*sin(pi*a)+.025*sin(a*17+t*11)
  fibres=cos(48*a+1.9*sin(t*4+.1*j)+.3*sin(91*a+2*t))
  wave+=.03*fibres*arch+.054*g((t-.955)/.028)+.107*g((sin(pi*a)-.15)/.089)
  col=grad('8061a7','f9d9ff',clip(.33+.62*t+wave-.169*g(sin(pi*a)/.13),0,1))
  col=mix(col,rgb('ffeaea'),ext(.19*g((t-.877)/.176)))
  col=mix(col,rgb('b2abe8'),ext(.27*g((t-.32)/.28)))
  f[:,:,0]*=s
  grid(f,col,'wing',False,rev=s<0)
  tube(f[-1],1.47,'b98ad7','pearl',k=9)
  tube(f[-1]-Y*.9,.58,snow,'pearl',k=6)
  for ii in [4,104]:frost(f[8:,ii]-Y*.46,.47,'f3d9ff','wing')
  # veins in pairs flowing into an opalescent hem
  from scipy.ndimage import map_coordinates
  def along(v,u):
   return np.stack([map_coordinates(f[:,:,l],[v*98,u*108],order=1) for l in range(3)],axis=1)
  for sign in [-1,1]:
   for branch in range(3):
    q=lin(48)
    v=.31+.13*branch+q*(.644-.13*branch)
    u=.485+sign*(.47-(.413-.114*branch)*q**1.54+.018*sin(q*6.28))
    path=along(v,u)
    tube(path-Y*.33,[.041,.264,.32,.02],'e0b7ed','wing',k=6)
    tube(path+Y*.29,[.035,.224,.29,.02],snow,'pearl',k=5)
  tube(f[-4],.38,snow,'pearl',k=6)
  for d in range(18):
   q=lin(1)+.81+.15*((d*.583+j*.327)%1)
   u=lin(1)+.088+.824*((d*.32+j*.143)%1)
   c=along(q,u)[0]
   bead(c,.42+.294*sin(d*5.37)**4,'fff7ff',7)
 group('18  ·  Wing ivory')
 for j,Q in enumerate(ribs):
  p=spline(Q,lin(57))*[s,1,1]
  w=[8,5.6,4.2,5,7] if j==0 else ([7,5,3.8,3,1.9,.23] if j==4 else [5,3.12,2.32,1.5,.2])
  tube(p,w,lambda t,a:grad('a279c6',snow,.67+.17*cos(a*4)+.12*t),'pearl',k=18)
  frost(p-ext(seg(w,lin(57))*.98)*Y,.87,white)
 # Overlapping shields at the wing knuckle
 for k in range(3):
  a=circ(20)[None,:]
  t=lin(28)[:,None]
  ctr=stack(s*(140+k*3+(16+k)*t),108+k*1.9+5*t+1.56*sin(pi*t),185-3.7*k+(14+k)*t)
  h=(.34+3.44*sin(pi*t)**.64)*(1.21-.47*t)
  p=ctr+ext(h*sin(a))*Y+ext(h*cos(a))*unit(A([s,0,-.98]))
  grid(p,grad('c5a7d8',white,.51+.25*sin(a)+.19*t),'horn',rev=s<0)
  frost(p[:,4],.36,snow)
 hair([[s*147,112,196],[s*142,107,184],[s*136,104,171],[s*123,102,161]],[3,9,5.5,.01],n=28,k=18,extra=False)
 for j in range(2):
  P=[[s*(138+5*j),106+6*j,186],[s*(150+6*j),111+6*j,192],[s*(162+7*j),119+7*j,204]]
  line(P,[6,4,.01],snow,'horn',20,12)
def tail():
 group('19a  ·  Dragon tail')
 C=[[0,56,391],[2,118,435],[18,176,488],[31,216,541],[32,232,592],[11,240,631],[-41,247,667],[-86,243,703],[-100,234,745],[-96,212,784],[-72,192,826],[-64,161,863],[-73,145,896],[-93,130,910],[-116,121,906]]
 # reparameterize
 x=spline(C,lin(500));dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]
 curve=CubicSpline(dist/dist[-1],x)
 def R(t):return seg([21,31,36,35,33,29,24,20,15,10,5,.01],t)
 T=lin(245)
 P=curve(T)
 U,V=frame(P,X)
 fun=CubicSpline(T,np.stack([U,V],1))
 def place(t,a,d=0):
  x=fun(t)
  return curve(t)+ext(R(t)+d)*(ext(cos(a))*x[...,0,:]+ext(sin(a))*x[...,1,:])
 a=circ(60)[None,:]
 grid(place(T[:,None],a),grad('af83d1','f6e7ff',ease((T[:,None]-.6)*4)),'horn')
 group('19b  ·  Overlapping scales')
 rows=np.linspace(.028,.75,28)
 for j,t in enumerate(rows):
  n=12
  for i in range(n):
   a=(i+.5*(j%2))*pi*2/n
   v=lin(17)[None,:]*2-1;u=lin(19)[:,None]
   wd=(1-.95*ease((u-.5)/.5)**1.44)*(.82+.18*sin(pi*u))+.025
   ang=a+v*wd*1.117*pi/n
   tt=t+(u-.42)*(.054-.009*t)-.004*v*v
   lift=(.3+2.84*sin(u*1.95)+1.97*(1-abs(v)**1.4)*sin(u*pi)+1.26*g(v/.174)*sin(u*pi))*(1-.52*t)
   p=place(tt,ang,lift)
   col=grad('a97bc8','fffaff',.29+.35*sin(u*pi*.87)+.25*g(v/.69)+.19*g(v/.098)-.125*abs(v)+.063*cos(i*33+j)+.10*g((u-.86)/.062))
   col=mix(col,rgb('eee3ff'),ext(.165+.111*sin(v*5+u*4+i)))
   col+=ext(.044*sin(34*v-5*u+2*sin(v*11))*g(v/.75))
   col=mix(col,rgb('fbcfed'),ext(.27*g((v+.52)/.29)*g((u-.68)/.31)))
   col=mix(col,rgb('d8eeff'),ext(.48*g((v-.44)/.36)*g((u-.57)/.26)))
   col+=ext(.115*g((u-.782+.049*cos(3.4*v))/.047)*g((v-.08)/.68))
   grid(p,col,'horn',False)
   frost(p[5:16,8],.265,'ffeefe',k=5)
   for jj in [0,-1]:frost(p[6:,jj],.38,'f6defc')
 group('19c  ·  Tail plume')
 for j in range(12):
  a=j*pi/6;T=lin(9);t=.68+.32*T
  d=-.4+10.55*sin(pi*T*.91)+T*.2+sin(3*pi*T+j)*2.51
  p=place(t,a+2.4*T,d)
  p[-3:]+=ext(A([.67,1.,1.16]))*A([-10+9*cos(a),9*sin(a),13*sin(a)])
  p[-1,2]-=7+6*cos(a)+sin(a*5)*4
  p[-2,0]-=3*sin(a*3)
  hair(p,[.1,6.3,10.3,9.12,8,5,.03],[.3,5,5,4,2,.1],n=83,k=26,extra=True)
 for j in range(13):
  a=j*2*pi/13
  u=lin(12)
  tip=place(.69+.31*u,a+.72*sin(4.7*u)+1.21*u,-2+15.7*sin(2.89*u)+1.2*cos(11*u+3*a))
  tip[-4:]+=ext(A([.2,.5,.85,1.04]))*A([-15+9*cos(3*a),9*sin(a),9*sin(2*a)-3])
  tip[-1,2]-=7+9*sin(3*a+.17)
  hair(tip,[.05,2.1,3.57,3.5,4.1,2.1,.07],n=85,k=18,tw=[0,.41,1.32],extra=False)
  line(tip+A([-2,1.2,1]),[.01,.51,.68,.21,.01],white,'hair',78,6)
for s in [-1,1]:wing(s)
tail()
def tresses():
 group('23  ·  Waterfall')
 for s in [-1,1]:
  for j in range(7):
   a=(j+.38)*1.46/7
   w=rng.uniform(-.4,.4)
   x=sin(a)*s;y=cos(a)
   p=[[x*44,y*46,92],[x*49,y*49,128],[x*65,y*62,176],[x*86+s*4,y*61+25,225],[x*103+s*9,y*80+42,276],[x*114+s*19,y*91+66,321],[x*112+s*33,y*79+85,344],[x*91+s*59,y*57+101,368+j*3],[x*75+s*79,y*42+98,404+j*10],[x*65+s*92,y*33+89,425+j*13],[x*57+s*99,y*31+83,453+j*16]]
   p=A(p)
   f=j/6
   p[4:,0]+=s*A([1,6,10,16,26,25,12])*sin(2.34*f+.16)
   p[3:8,1]-=A([8,11,9,7,4])*f
   p[7:,1]+=A([11,14,19,27])*sin(3*f+.31)
   p[7:,2]+=A([5,18,23,31])*(1+.27*s)
   p[8:,0]+=s*12*cos(4.68*f+lin(3)*pi)
   hair(p,[4,9,14,18,19,17,14,12,8,4,.01],[3,8,11,12,9,10,10,11,9,6,.01],ref=[s*y,-abs(x),0],tw=[.02,w,.3+w,-.6+w,.3],n=109,k=31,extra=j%2==1)
 group('24  ·  Cathedral curls')
 for s in [-1,1]:
  for j in range(7):
   f=j/6
   p=A([[55,18,119],[63,17,173],[80,32,218],[92,35,274],[102,32,314],[147,54,357],[197,67,392],[207,89,427],[180,108,466],[151,119,512],[170,125,556],[192,115,555],[195,106,536]])
   p=p*A([s,1,1]) + (f-.5)*A([s*23,55,19])
   p[0]=[s*46,7,111]
   p[1,0]=s*(60+j*1.14)
   p[5:,0]-=s*f*18
   p[6:,2]+=f*53-16+s*6
   p[8:,0]-=s*f*29
   p[10:,0]+=s*6*sin(j*3.6)*A([1.1,1.8,1.])
   p[9:,2]+=A([8,11,16,9])*cos(j*4.62+s)
   p[9:,1]+=A([9,14,11,3])*cos(j*1.76)
   p[:,0]+=s*13*sin(lin(len(p))*pi*2.61+j*2.39+s*.6)
   p[:,1]+=14*cos(lin(len(p))*pi*4+j*2.47)
   h=.83-.368*(j%3==0)
   hair(p,A([1,11,12,15,18,16,15,18,14,11,9,5,.01])*h,A([2,6,8,8,11,9,7,7,8,8,6,4,.01])*h,ref=[1,.39*s,.06],tw=[0,.35*s,-.4*s,.36*s,-.76*s,.68*s,1.14*s],n=149,k=31,extra=True)
   line(p+A([s*9,-10,-3])*ext(ease(lin(len(p))*5)),[.03,.92,1.1,.66,.02],snow,'hair',104,6)
  for j in range(4):
   p=[[s*48,-5,121],[s*(69+j*3),10,194],[s*(88+j*3),23,244],[s*(108+j*4),25,298],[s*(139+j*7),15,340],[s*(163+j*9),16,368],[s*(161+j*10),24,406],[s*(144+j*9),25,439]]
   hair(p,[.5,4,8.1,7,8.66,6,3,.01],tw=[.2,-.49,.21],n=81,k=18)
  # narrow S-shaped outer locks fall across the body of the hair
  for j in range(5):
   p=A([[s*52,14,125],[s*69,21,196],[s*88,29,255],[s*107,19,301],[s*146,31,344],[s*202,48,384],[s*222,58,417],[s*212,64,450],[s*177,65,482],[s*164,71,522],[s*177,80,546],[s*200,89,550],[s*214,94,528]],float)
   tt=lin(len(p))
   p[:,0]+=s*((j-2)*3.81+10.68*sin(tt*13.56+1.99*j+.3*s))*ease(tt*2)
   p[:,1]+=(5*j-6+9*sin(tt*14.7+j*3.9))*ease(tt*2.61)
   p[:,2]+=(sin(j*1.8-.52*s)*21.5+3.61*j)*tt**1.53
   if j in (1,3):
    p[-3:,0]+=s*A([11,7,-7])
    p[-3:,2]+=A([17,13,7])
    p[-1,0]-=s*19
   hair(p,A([.1,4.2,5.1,7.1,11,10,8,9,8,6,5,2,.01])*(1 if j in [1,4] else .52),tw=[-.42,.39,.1,-.34,.72,-.47,1.3],n=155,k=26,extra=j in [1,4])
   line(p+[3*s,-3,0],[.01,.42,.69,.54,.34,.01],'fef6ff','hair',146,6)
 group('25  ·  Braided cascade')
 for s in [-1,1]:
  for j in range(7):
   f=j/6
   p=[[s*(2+42*f),56-16*f,118],[s*(6+44*f),54-14*f,163],[s*(3+43*f),77-17*f,216],[s*(7+57*f),110-21*f,258],[s*(3+69*f),138-10*f,296],[s*(18+62*f),148-9*f,307],[s*(26+42*f),163-7*f,331],[s*(18+40*f),162-5*f,353],[s*(2+31*f),156,356]]
   p=A(p);p[0,:]=[s*(2+40*f),42-17*f,116];p[:,0]+=s*8*sin(lin(len(p))*pi*2.62+j*3.59)
   p[:,1]+=7*cos(j*4+lin(len(p))*pi*3)
   if j%2:p[-3:,2]-=18
   hair(p,[1,9,12,15,16,15,11,6,.03],[2,7,9,10,12,11,10,8,.1],tw=[-2.99,-3.23,-2.7,-3.52],n=86,k=23)
   if j%2:line(p+Y*11+X*4*s,[.03,.87,1,.48,.03],snow,'hair',73,6)
tresses()
def accents():
 group('26  ·  Loose tendrils')
 for s in [-1,1]:
  for j in range(4):
   p=A([[s*8,50,141],[s*7,66,190],[s*14,109,241],[s*25,146,277],[s*34,171,308],[s*21,180,329],[s*4,181,337],[-s*11,173,333]],float)
   p[:,0]+=s*(j*9-14)*sin(lin(8)*pi*.95)
   p[:,1]+=sin(lin(8)*pi)*j*1.92
   p[:,2]+=cos(lin(8)*pi*1.9+j*1.62)*7
   hair(p,[1,6,9.6,10.1,9.6,7.9,5,.12],tw=[2.82,3.45,3.,2.96],n=74,k=19)
  for j in range(3):
   p=A([[s*57,-8,155],[s*82,11,238],[s*132,32,319],[s*186,75,378],[s*209,98,415],[s*194,115,455],[s*153,128,504],[s*150,133,539],[s*166,126,559],[s*188,112,545]],float)
   p[:,2]+=j*12*sin(lin(len(p))*pi*.82)
   p[:,1]+=j*13*sin(lin(len(p))*pi*.88)
   p[:,0]+=s*16*sin(lin(len(p))*pi*2.6+j)
   p[0,0]=s*51
   hair(p,[.2,3,4.1,6.4,5.6,5,3.8,2,.02],tw=[3.1,2.7,3.35,2.75],n=93,k=16)
 group('26b  ·  Under braid')
 for j in range(5):
  r=j-2
  P=[[r*7,54,141],[r*9,76,207],[r*8+8,116,256],[r*9-4,148,293],[r*7,156,320],[r*5+3,160,346],[r*6+9,164,374]]
  hair(P,[4,11,14,13,12,11,.02],tw=[3.2,2.65,3.56],n=64,k=18,extra=False)
 for s in [-1,1]:
  for j in range(4):
   p=A([[s*(19+j*6),51,142],[s*(16+j*7),72,190],[s*(9+j*9),115,240],[s*(13+j*10),154,272],[s*(31+j*9),179,298],[s*(28+j*9),186,325],[s*(10+j*9),185,339],[s*(4+j*6),181,342]],float)
   p[:,0]+=s*6*sin(lin(8)*pi*2.4+j*1.73)
   p[:,2]+=sin(lin(8)*pi*1.53+j*1.54)*6
   p[:,1]+=s*5*cos(lin(8)*pi*2+j*3.04)
   hair(p,[.1,3.6,5.7,4.8,3.93,2.83,1.25,.02],tw=[3,3.35,2.83],n=77,k=18,extra=False)
   line(p+Y*3+X*s*4,[.01,.48,.71,.46,.05],white,'hair',69,6)
 group('27  ·  Folded silk')
 # obi wrapped beneath the bow
 line([[0,51,341],[0,87,344],[0,131,354],[0,176,364]],[24,28,23,17],lil,'silk',32,20,ref=X,h=[14,19,14,8])
 for s in [-1,1]:
  for j in range(3):
   P=[[0,186,364],[s*19,185,361+8*j],[s*36,181,347+18*j],[s*50,174,337+25*j]]
   line(P,[1,.84,.53,.02],white,'pearl',21)
  line([[s*10,167,363],[s*37,163,391],[s*49,157,423],[s*64,149,441],[s*66,132,462]],[4,7,10,11,9],snow,'silk',49,16,ref=X,h=1.62,tw=[0,.55,-.51,.57])
  # extra ankle ribbon tails
  y=s*14
  for j in range(2):
   P=[[s*35,y,839],[s*(37+j*4),y+5-j*13,860],[s*(34+j*6),y+4-j*11,877],[s*(39+j*5),y+8-j*14,890-j*11]]
   line(P,[4,6,6,7],snow,'silk',31,14,ref=[s*.51,.79,0],h=1.29,tw=[.06,-.5,.01])
accents()
def train():
 group('28  ·  Organza train')
 t=lin(78)[:,None]
 v=2*lin(111)[None,:]-1
 z=402+t*(232-42*abs(v)**2+14*cos(v*9))
 x=v*(49+43*t+9*sin(pi*t))
 y=72+t*(45+16*cos(v*14+t*3)+7*sin(v*22))-v**2*27
 p=stack(x,y,z)
 grid(p,grad('a78aca','e6d2fa',.61+.18*cos(v*14+t*3)+.15*cos(t*8+v)),'lining',False,True)
 trim(p,1.21)
 damask(p,14)
 for s in [-1,1]:
  o=A([s*43,114,638])
  line([o-Z*28,o-Z*8],.86,gold,'metal',4)
  diamond(o,5.1,B=(X,Y,Z))
  tassel(o+Z*6,31,4.51,(X,Y,Z))
train()
shape()
