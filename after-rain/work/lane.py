# Road, gutters, worn paint, wind-blown leaves
group('Pavement')
quad('road',(-3,-14,0),(3,-14,0),(3,43,0),(-3,43,0),6/4.1,57/4.1)
for s in [-1,1]:
 for j in range(-16,65):
  y=j*.62
  box('slab',s*2.37,y,.017,.87,.612,.074)
  box('slab',s*1.8,y,.003,.26,.615,.035)
  if j%5==0:
   box('iron',s*1.79,y,.025,.205,.407,.01)
   for h in range(-8,9):box('shadow',s*1.79,y+.022*h,.031,.165,.012,.002)
  if j%9 and r(0,1)<.95:
   a=s*1.575
   for i in range(13):
    w=r(.041,.055)
    if r(0,1)<.92:box('salt',a,y+i*.048,.0006,w,r(.044,.048),.0009)
for y in [-1.4,8.8,15.3,24.7]:prop('water_manhole_cover',r(-.86,.86),y,-.034,r(-3,3))
for j in range(45):
 x=r(-1.8,1.8);y=r(-9,27);a=r(-3,3)
 for i in range(R.randint(6,24)):
  a+=r(-.89,.89);X=x+cos(a)*r(.04,.19);Y=y+sin(a)*r(.06,.23);t=r(.001,.005)
  quad('shadow',(x-t,y,.001),(x+t,y,.001),(X+t,Y,.001),(X-t,Y,.001));x=X;y=Y
for j in range(360):
 x=pick([-1,1])*r(.9 if j%4 else 0,1.94);y=r(-7,28);a=r(-pi,pi);w=r(.018,.051);z=.004 if abs(x)<1.67 else .037
 def pt(u,v,h):return x+w*(u*cos(a)-v*sin(a)),y+w*(v*cos(a)+u*sin(a)),z+w*h
 m=pick(['leaf','leaf2','leaf2','brown' if False else 'copper'])
 for s in [-1,1]:quad(m,pt(-1,0,.2),pt(0,-.46*s,.03),pt(1,0,.18),pt(0,0,.09))
 tube('bronze',pt(-1.25,0,.24),pt(-.2,0,.11),.0007,4)
group()
def lantern(x,y,z,k,sz=.155,turn=.85):
 m=printmat('lan'+str(k),4.6,'ffddbd')
 h=sz*1.38
 lathe(m,(x,y,z),[(h*cos(pi-i*pi/24),sz*(.50+.5*sin(i*pi/24))*(1+(.018 if i%2 else 0))) for i in range(25)],32,turn)
 for i in range(-10,11):
  f=i/11;rad=sz*(.515+.5*sqrt(1-f*f))
  ring('bronze',(x,y,z+f*h),rad,.00145,'z',24,4)
 for a in [-1,1]:lathe('black',(x,y,z+a*h),[(-.018,sz*.58),(.018,sz*.58)],24)
 tube('iron',(x,y,z+h),(x,y,2.58),.007)
def sign(s,b,y,z,i):
 w=.49 if i%2 else .55;h=w*3
 x=s*(b-.61)
 for dz in [-.53,.53]:box('rail',s*(b-.28),y,z+dz,.62,.05,.04)
 box('iron',x,y,z,w+.04,.21,h+.04)
 for a in [1,-1]:face(printmat('s'+str(i),2.8 if i%3 else 3.5),x,y+.108*a,z,w,h,pi if a>0 else 0)
 box('bronze',x,y,z+h/2+.04,w+.09,.26,.05)
def shop(s,b,y,W,i,story,style):
 group('East shops' if s==1 else 'West shops')
 a=-s*pi/2;L=y-W*.5;E=y+W*.5
 def B(m,offset,v,z,deep,w,h):box(m,s*(b-offset),y+v,z,deep,w,h)
 def F(m,offset,v,z,w,h):face(m,s*(b-offset),y+v,z,w,h,a)
 wall=['stucco','tile','slab','stucco','cedar'][i%5]
 H=story*2.78+.38
 B(wall,-2.21,0,(H+2.77)/2,4.38,W-.04,H-2.77)
 B('slab',-.39,0,.073,1.1,W-.04,.13)
 B('slab',-.32,0,2.91,1.05,W-.035,.21)
 B('rail',-.17,0,H,.52,W,.105)
 for v in [-W/2+.10,W/2-.10]:
  B('slab' if style!=0 else 'cedar',-1.11,v,1.46,2.41,.19,2.82)
 B('cedar' if style==0 else 'slab',-2.39,0,1.46,.16,W,2.86)
 for level in range(1,story):
  z=level*2.78+1.58
  for side in [-1,1]:
   v=side*W*.218;w=W*.327
   B('iron',.014,v,z,.11,w+.16,1.35)
   pane=pick(['glass']*6+['paper','flat','glass'])
   B(pane,.078,v,z,.025,w,1.19)
   for j in [-.5,0,.5]:B('rail',.105,v+w*j,z,.05,.045,1.25)
   if pane!='glass':
    for j in range(8):B('bronze',.098,v,z-.49+.14*j,.009,w,.008)
   B('slab',.1,v,z-.7,.32,w+.22,.087)
   if (i+level)%3!=2:
    B('rail',.34,v,z-.17,.038,w+.11,.035)
    for j in range(12):B('rail',.34,v+w*(j/11-.5),z-.425,.013,.013,.51)
    for j in [-1,1]:B('rail',.18,v+w*.5*j,z-.17,.32,.027,.033)
  B('slab',.014,0,z+1.08,.13,W,.08)
 for d in [-.115,-.04]:
  v=E+d-.1
  line('rail' if d<-.1 else 'iron',[(s*(b-.16),v,.06),(s*(b-.16),v,2.62),(s*(b-.11),v,2.82),(s*(b-.11),v,H)],.043 if d<-.1 else .022,10)
  for j in range(1,story*2):box('iron',s*(b-.145),v,j*1.31,.137,.11,.035)
 if i not in [6,8]:
  prop('exterior_aircon_unit',s*(b-.3),E-.82,3.34,a,1.02)
  B('rail',.26,W/2-.82,3.013,.58,.94,.058)
  line('cream',[(s*(b-.24),E-.45,3.4),(s*(b-.24),E-.31,3.4),(s*(b-.24),E-.31,4.44),(s*b,E-.34,4.68)],.031,10)
 if style==0:
  B('wood',-.68,0,2.67,1.65,W,.21)
  B('cedar',-.21,0,.448,.23,W,.7)
  B('oak',-.92,0,.926,.65,W-.48,.09)
  B('wood',-.92,0,.47,.42,W-.48,.86)
  for z in [1.23,1.82,2.28]:
   B('wood',-2,0,z,.39,W-.52,.06)
   B('amber',-2.27,0,z+.15,.035,W-.5,.28)
   for j in range(int(W*7)):
    v=r(-W*.44,W*.44)
    h=r(.18,.32)
    lathe(pick(['green','bronze','glass','teal']),(s*(b+1.98),y+v,z+.03),[(0,.046),(h*.69,.046),(h*.84,.022),(h,.021)],8)
    lathe('cream',(s*(b+1.98),y+v,z+.074),[(0,.047),(.095,.047)],8)
  B('lamp',-1,0,2.485,.11,W-.5,.042)
  light(s*(b+1.01),y,2.31,'ffac5e',72,.6)
  for j in range(5):
   v=(j-2)*(W-.24)/5
   B('oak',.012,v,1.32,.16,.089,2.4)
   if j!=3:
    for q in range(1,7):B('wood',-.018,v-(W-.24)/5*q/7,1.52,.046,.027,1.68)
  for j in [.84,1.38,2.15,2.39]:B('oak',.03,0,j,.19,W,.064)
  # split cotton doorway curtain
  m=printmat('curtain'+str([3,1,0,2][i%4]))
  for j in range(36):
   u=j/36;v=(j+.98)/36 if j%9!=8 else (j+.68)/36
   def dr(f,k):return s*(b-.224-sin(45*f)*.018-k*.034),y-s*(f-.5)*1.62,2.29-k*(.555+.011*sin(f*23))
   quad(m,dr(u,1),dr(v,1),dr(v,0),dr(u,0),v-u,1,u,0)
  for j in [-1,1]:
   B('oak',.12,j*(W*.5-.53),1.51,.09,.6,.9)
   F(printmat('menu'+str((i+j)%4)),.168,j*(W*.5-.53),1.51,.545,.831)
  for j in range(int(W/.174)):
   B('wood',.3,j*.174-W*.5+.1,2.52,.9,.072,.088)
  B('cedar',.29,0,2.625,1.09,W,.15)
  B('rail',.806,0,2.579,.078,W,.12)
  for j in range(int(W/.165)):
   v=L+.09+.165*j
   tube('iron',(s*b,v,2.88),(s*(b-.86),v,2.67),.081,10)
  for j in [-1,1]:
   v=y+j*(W/2-.62)
   lantern(s*(b-.64),v,1.98,(i+j+1)%4,.162,-s*.86)
   light(s*(b-.87),v,1.91,'ff722e' if (i+j+1)%4!=1 else 'ffa453',26,.23)
  if i in [0,4,7]:
   for j in range(3):lantern(s*(b-.61),y+(j-1)*.4,2.22,0 if i==0 else 3,.104,-s*1.02)
 elif style==1:
  B('rail',-.12,0,1.41,.17,W-.29,2.58)
  B('shutter',-.011,0,1.39,.078,W-.46,2.46)
  for j in range(36):B('rail',.033,0,.211+j*.065,.012,W-.46,.008)
  for v in [-W*.39,W*.39]:
   B('iron',.04,v,.32,.03,.17,.051)
   B('chrome',.056,v,.318,.022,.142,.012)
  B('iron',.24,0,2.55,.72,W,.25)
  if i in [1,9,8]:
   B('fluor',.47,0,2.39,.072,1.43,.064);light(s*(b-.63),y,2.26,'90dfff',48,.5)
 else:
  B('glass',-.12,0,1.45,.21,W-.27,2.61)
  for j in range(5):B('rail',.025,(j-2)*W*.225,1.45,.1,.056,2.61)
  for j in [1,2.32,.32]:B('chrome',.03,0,j,.08,W-.28,.06)
  for j in range(3):F(printmat('menu'+str((i+j)%4)),.06,(j-1)*.55,.68,.41,.535)
  for j in range(4):B('flat' if j%3 else 'paper',0,(j-1.5)*W*.225,1.659,.018,W*.205,1.18)
  B('vinyl' if i%2 else 'teal',.41,0,2.54,.94,W,.24)
  B('fluor',.67,0,2.38,.068,1.58,.05)
  light(s*(b-.74),y,2.24,'cff8ff',45,.47)
 if i%3!=2:
  B('iron',.095,0,2.986,.23,W*.62+.072,.546)
  F(printmat('h'+str(i),1.74 if style!=1 else .58),.22,0,2.986,W*.62,.48)
 if i!=8:sign(s,b,L+.28,3.31+(i%3)*.52,i)
 if style!=1 and i not in [2,0]:
  x=s*(b-.51);v=L+.53
  prop('potted_plant_02',x,v,.058,r(-3,3),r(.69,1.1));block(x,v,.5,.5)
 if i in [0,4,2,12]:
  x=s*(b-.43);v=E-.51
  for j in range(2):prop('plastic_crate_02',x,v,.058+j*.253,a+(.04 if j else 0))
  block(x,v,.46,.54)
 if i in [10,4,6]:
  x=s*(b-.86);v=y-.62
  prop('standing_chalkboard_01',x,v,.044,a*.46,.66);block(x,v,.58,.57)
  def cp(u,w):return (x+u*cos(a*.46)-w*sin(a*.46),v+u*sin(a*.46)+w*cos(a*.46))
  quad(printmat('menu'+str(i%4)),(*cp(-.208,-.21),.271),(*cp(.208,-.21),.271),(*cp(.208,-.065),.889),(*cp(-.208,-.065),.889))
# lots
for s,start,lots in [(-1,-10,[(5,3,3,2),(5.3,0,2,0),(4.25,8,3,1),(4.5,2,2,0),(4.4,9,4,2),(4.5,6,2,0)]),(1,-10.4,[(4.4,12,2,0),(4.35,5,4,2),(5.15,4,2,0),(4.8,1,3,1),(4.6,7,2,0),(4.55,10,3,0)])]:
 y=start
 for W,i,h,t in lots:
  shop(s,r(2.4,2.64),y+W/2,W,i,h,t);y+=W
 for j in range(3):shop(s,2.62,25.3+j*4.7,4.68,(j+9+s)%13,4,j%3)
group('Utilities')
for s,y in [(-1,-5.2),(1,-1.7),(-1,4.7),(1,8.17),(-1,13.5),(1,17.08),(-1,23.62),(1,29)]:
 x=s*1.94;block(x,y,.3,.31)
 lathe('slab',(x,y,0),[(.03,.149),(8.36,.096)],16)
 for z in [.43,1.38,2.75,4.6,5.12,6.24,7.22,7.98]:
  tube('iron',(x,y,z),(x,y,z+.064),.153 if z<3 else .132,14)
 for j in range(10):
  z=1.91+j*.32
  tube('rail',(x,y,z),(x,y+.23*(-1)**j,z),.013)
 for z in [5.31,6.29,7.84]:
  box('iron',x,y,z,1.17,.076,.077)
  for j in [-.48,-.24,.24,.48]:
   lathe('cream',(x+j,y,z),[(.013,.049),(.14,.031),(.155,.05),(.182,.04)],8)
 for j in [-1,1]:
  lathe('rail',(x+.244*j,y,5.6),[(-.21,.162),(.2,.162),(.216,.173)],14)
 face(printmat('l2'),x,y-.149,1.56,.27,.082)
 for j in range(4):
  tube('yellow' if j%2 else 'iron',(x,y,.385+j*.089),(x,y,.474+j*.089),.153,20)
 if y not in [8.17,-5.2,17.08]:
  line('rail',[(x,y,3.61),(x-.33*s,y,3.98),(x-.91*s,y,4.13)],.042,10)
  X=x-.86*s
  box('iron',X,y,4.06,.33,.94,.14);box('fluor',X,y,3.978,.254,.83,.063)
  light(X,y,3.78,'ace3ff',99,.48)
 if y in [4.7,-1.7,13.5]:
  prop('utility_box_01',s*2.19,y+.4,.054,-s*1.57,.84);block(s*2.19,y+.4,.37,.46)
for s,ys in [(-1,[-12,-5.2,4.7,13.5,23.62,36]),(1,[-12,-1.7,8.17,17.08,29,38])]:
 for y,Y in zip(ys,ys[1:]):
  for j in range(17):
   h=[5.46,6.44,8,4.89][j%4];x=s*(1.94+[-.48,-.24,0,.24,.48][j//4]);dip=r(.28,1.06)
   line('rubber',[(x+.13*sin(pi*t)*sin(y),y+(Y-y)*t,h-4*t*(1-t)*dip) for t in np.linspace(0,1,17)],r(.006,.019),5)
  for j in range(5):
   x=s*1.94;v=y+r(-2.5,2.5);h=r(3.7,5.7)
   line('rubber',[(x*(1-2.29*t),y+(v-y)*t,5.36+(h-5.36)*t-3.3*t*(1-t)) for t in np.linspace(0,1,15)],.008,5)
# Railway bridge
group('Viaduct')
for s in [-1,1]:
 box('slab',s*4.64,20.15,2,4.6,5.65,4.1)
 box('tile',s*2.329,20.15,1.91,.052,5.6,3.89)
 for j in range(3):box('iron',s*2.23,20.15,2.26+j*.155,.074,5.7,.069)
 for j in [18.35,21.83]:
  box('yellow',s*2.063,j,.43,.11,.11,.84);box('black',s*2.063,j,.64,.122,.121,.091)
box('slab',0,20.15,4.115,17,5.76,.57)
for j in range(15):box('rail',0,17.4+j*.386,3.78,8,.125,.16)
for y in [17.25,23.05]:
 box('teal',0,y,4.16,18,.16,.65)
 for x in range(-15,16):
  box('rail',x*.52,y,4.38,.051,.24,1.24)
 for z in [3.84,4.53,4.97]:box('rail',0,y,z,18,.28,.048)
face(printmat('l12',.5),0,17.159,4.18,2.06,.38)
for y in [18.2,22]:
 box('fluor',0,y,3.64,1.25,.11,.072);light(0,y,3.52,'90d8c6',102,.46)
for s in [-1,1]:
 box('slab',s*6,17.8,6.1,6.5,1,4.4)
 for j in range(5):box('rail',s*(3.25+j*.88),17.21,6.28,.18,.27,4.68)
group('Chuo line',(-14,19.87,4.66))
for car in range(5):
 x=-car*15.2
 box('rail',x,0,1.62,14.91,2.63,3.13)
 box('paint',x,-1.316,.69,14.9,.057,1.04)
 box('orange',x,-1.357,1.08,14.9,.033,.3)
 box('orange',x,-1.355,2.72,14.9,.035,.085)
 box('iron',x,-1.33,1.91,14.93,.028,1.26)
 for j in range(12):
  u=x+1.225*(j-5.5)
  if j%4 in [0,1]:box('chrome',u,-1.37,1.448,1.21,.042,2.46)
  box('black',u,-1.421,1.91,1.086,.043,1.14)
  box('bottle',u,-1.45,1.91,.977,.029,.988)
  box('fluor',u,-1.47,2.33,.913,.023,.047)
  if j%4>1:
   if (j+car)%3:egg('iron',(u+.15,-1.48,1.6),(.165,.021,.195),10,7)
   box('iron',u,-1.49,1.71,1.03,.024,.031)
 for j in [-1,1]:
  box('iron',x+j*5.3,0,.066,2.6,2.32,.49)
  box('slab',x+j*3.5,0,3.34,2.9,1.79,.34)
 face(printmat('l8',2),x+4.83,-1.38,2.918,1.54,.29)
 box('lamp',x+7.44,-1.21,1,.1,.37,.31)
group('Skyline')
for y in [-11,38]:
 box('slab',0,y,5,19,1,12)
 for j in range(5):
  for i in range(8):box(pick(['glass','flat','glass','paper']),-7+i*1.85,y+(.55 if y<0 else -.55),1.5+j*2,1.46,.034,1.3)
for s in [-1,1]:
 for y in range(-12,40,5):
  H=r(10,25);box('slab',s*9,y,H/2,5,4.87,H)
  for h in np.arange(6,H-.5,2.65):
   for j in [-1,0,1]:box(pick(['glass','glass','paper','flat']),s*6.46,y+1.42*j,h,.07,1.18,1.2)
  lathe('iron',(s*8,y,H),[(0,.04),(2,.04)],6)
  egg('signal',(s*8,y,H+2),(.07,.07,.097),8,5)
group('Station access')
for s in [-1,1]:
 y=34 if s==1 else -9.6
 for i in range(-2,3):
  x=i*.995
  box('teal',x,y,1.35,.99,.46,2.63)
  box('rail',x,y-.26*s,1.52,.938,.09,1.81)
  box('flat',x,y-.31*s,1.52,.812,.03,1.66)
  for z in [.93,1.89]:box('chrome',x,y-.36*s,z,.87,.027,.052)
  face(printmat('menu'+str(i%4)),x,y-.38*s,1.35,.428,.68,0 if s==1 else pi)
 box('iron',0,y,2.86,5,1.25,.76)
 face(printmat('l9',2.1),0,y-.64*s,2.86,3.843,.623,0 if s==1 else pi)
 light(0,y-s*1.19,2.64,'80eddc',84,.35)
 for j in range(2):
  x=(j-.5)*1.24
  line('yellow',[(x-.54,y-1.57*s,.01),(x-.54,y-1.57*s,.61),(x-.41,y-1.57*s,.76),(x+.41,y-1.57*s,.76),(x+.54,y-1.57*s,.61),(x+.54,y-1.57*s,.01)],.044,12)
  for u in [-.27,.27]:tube('black',(x+u-.086,y-1.57*s,.76),(x+u+.086,y-1.57*s,.76),.045,12)

