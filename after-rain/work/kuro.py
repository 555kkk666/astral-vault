from skimage.measure import marching_cubes
material('Kuro','232328',.76);material('Fur','26262a',.8)
material('Inner ear','422b2a',.73);material('Iris','b8b251',.157,0,.19)
material('Nose','2d1e22',.39);material('Pupil','050608',.08)
material('Glint','fafdea',.07,0,1.82);material('Whisker','73665c')
def field(mn,mx,d):
 global X,Y,Z,A,base,ds
 ds=d;base=np.array(mn)
 X,Y,Z=np.ogrid[tuple(slice(a,b,d) for a,b in zip(mn,mx))]
 A=1.
def blob(x,y,z,w,l,h,blend=.01,tilt=0,lean=0,cut=False):
 global A
 q=(np.sqrt(((X-x-(Z-z)*lean)/w)**2+((Y-y-(Z-z)*tilt)/l)**2+((Z-z)/h)**2)-1)*min(w,l,h)
 if cut:
  A=np.maximum(A,-q)
 else:A=np.minimum(A,q)-np.maximum(blend-np.abs(A-q),0)**2/(4*blend)
def coat(n,length):
 V,F,N,_=marching_cubes(A,0,spacing=(ds,)*3,gradient_direction='ascent',allow_degenerate=False)
 V+=base
 if (np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*N[F[:,0]]).sum()>0:F=F[:,::-1]
 geom('Kuro',np.column_stack((V,V[:,[0,2]]*9)),F)
 rng=np.random.default_rng(49)
 T=V[F];NN=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);areas=np.linalg.norm(NN,axis=1)
 idx=rng.choice(len(F),size=n,p=areas/areas.sum())
 w=rng.exponential(size=(n,3,1));w/=w.sum(axis=1)[:,None]
 p=(w*T[idx]).sum(axis=1);norm=NN[idx]/areas[idx,None]
 a=rng.normal(size=(n,3));a/=np.linalg.norm(a,axis=1)[:,None]
 direction=norm*.78+np.array([0,.38,-.52])+a*.31
 if G=='Head':
  direction[:,2]+=np.where(p[:,2]>.034,.94,.41)
  length=length*np.where(p[:,1]<-.042,.36,1)[:,None]
 end=p+direction*rng.uniform(.37,1.2,(n,1))*length
 p-=norm*.00045;d=np.cross(a,direction)*.00032
 P=np.stack((p+d,p-d,end),axis=1).reshape((-1,3))
 geom('Fur',np.column_stack((P,P[:,[1,2]]*15)),np.arange(3*n))
cx,cy=-1.292,2.405
group('Cat',(cx,cy,0),1.14)
field((-.185,-.21,-.03),(.185,.396,.505),.0038)
blob(0,.153,.153,.112,.142,.149,.019,-.11)
blob(0,.073,.264,.088,.089,.143,.031,-.52)
blob(0,.011,.348,.071,.071,.091,.02,-.06)
for s in [-1,1]:
 blob(.083*s,.14,.108,.063,.105,.105,.023,.36)
 blob(.084*s,.069,.04,.053,.106,.037,.012,.09)
 blob(.041*s,-.009,.16,.027,.032,.144,.015,.18)
 blob(.045*s,-.031,.072,.024,.025,.062,.006,.073)
 for i in range(3):blob(.045*s+.016*(i-1),-.058,.023,.014,.038,.019,.005,.042)
 blob(.048*s,-.035,.029,.027,.036,.025,.012)
coat(24000,.008)
# curved tail
pts=[(.035+.132*sin(t*3.9),.139+.17*cos(3.9*t),.026+.045*max(0,1-5*t)) for t in np.linspace(0,1,32)]
for p,q in zip(pts,pts[1:]):tube('Kuro',p,q,.024,14);egg('Kuro',q,(.024,.024,.024),12,8)
block(cx+.04,cy+.066,.45,.353)
group('Head',(cx,cy,.41),.87)
field((-.12,-.11,-.09),(.12,.104,.151),.00215)
blob(0,0,0,.075,.065,.068)
blob(0,-.024,-.016,.071,.053,.049,.015)
blob(0,-.051,-.047,.031,.031,.017,.007)
for s in [-1,1]:
 blob(.016*s,-.069,-.029,.023,.022,.018,.006)
 blob(.047*s,-.033,-.012,.031,.029,.028,.008)
 blob(.03*s,-.044,.017,.033,.021,.014,.006,.36,.31*s)
 blob(.051*s,.006,.049,.027,.021,.048,.005,.039,.336*s)
 blob(.065*s,.009,.077,.013,.012,.026,.004,.058,.299*s)
 blob(.030*s,-.065,.001,.015,.012,.0105,.002,cut=True)
coat(25500,.0042)
for s in [-1,1]:
 a=.38*s
 # velvet ear folds
 for i in range(11):
  t=i*.086
  x=.05*s+t*.021*s;z=.041+.068*t
  egg('Inner ear',(x,-.017+t*.017,z),(.015*(1-t),.003,.005),12,6,.38*s)
 egg('black',(.03*s,-.059,.002),(.016,.012,.011),28,16,a)
 egg('Iris',(.029*s,-.063,.002),(.0131,.0088,.0097),28,16,a)
 egg('Pupil',(.028*s,-.067,.002),(.0079,.0057,.0092),24,16,a*.6)
 egg('Glint',(.027*s-.003,-.0724,.0055),(.00188,.00115,.00189),12,7)
 for side in [-1,1]:
  line('Kuro',[(s*(.029+.0145*t),-.0724+.0045*t+.005*t*t,.002+.003*t+side*(.0095-.0065*t*t)) for t in np.linspace(-.98,.98,15)],.0024,7)
 for j in range(9):
  u=r(.075,.099);v=r(-.044,.016)
  P=[(s*(.023+t*u),-.084-t*.026+t*t*.029,-.029+(j-4)*.0015+t*.015+t*t*v) for t in np.linspace(0,1,7)]
  for h,(p,q) in enumerate(zip(P,P[1:])):tube('Whisker',p,q,.000225-h*.000029,4)
 line('Pupil',[(0,-.091,-.021),(0,-.087,-.036),(.014*s,-.087,-.041),(.026*s,-.083,-.038)],.00091)
egg('Nose',(0,-.089,-.019),(.011,.005,.006),18,10)
for s in [-1,1]:egg('black',(.0056*s,-.0938,-.02),(.0028,.001,.0017),10,6)

