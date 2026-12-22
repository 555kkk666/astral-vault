import numpy as np
import math
# Rest coordinates are millimetre pattern units. Each morph is evaluated on the complete
# matching assembly, including pins, lace, fringe and scale rims.
def motion(name,p):
 kind=name.split()[0]
 x,y,z=p.T
 a=np.abs(x)
 sign=np.sign(x)
 def smooth(q):
  q=q.clip(0,1)
  return q*q*(3.-2.*q)
 def bell(v):return np.exp(-v*v)
 keys={}
 def put(n,xx,yy,zz):
  target=np.stack(np.broadcast_arrays(xx,yy,zz),axis=-1).astype('f')
  if np.abs(target).max()<.035:return
  keys['key_'+n]=target
 if z.min()<364:
  # Small lift at the clavicle, an arcing tilt centred at the base of the neck.
  lift=smooth((363-z)/128)
  tilt=smooth((208-z)/62)
  put('Breath',lift*.58+tilt*(.018*(z-174)-.018*y),lift*(-2.62+1.2*tilt)+tilt*x*.018,-lift*3.4-tilt*x*.018)
 if kind in ('17','18'):
  arm=np.maximum(0,a-34)
  u=smooth(arm/144)
  w=smooth((a-35)/92)
  # Rotate the leading arm and fold the web back at the tips.
  put('Spread',sign*w*(.115*(z-244)-3.75*u),u*11.8,-.123*arm*w)
  put('Fold',-sign*(y-36)*w*.132,arm*w*.115,w*(z-251)*.019)
 if kind.startswith('19'):
  u=smooth((z-445)/439)
  q=1.8+3.5*(z-621)/411
  dx=(3+23*u)*u
  dy=(2+17*u)*u
  put('TailArc',dx*np.cos(q),dy*np.sin(q),-12*u*u*(.65+.35*np.cos(q))-(x+84)*.067*u)
  put('TailCurl',(.45*dx+12*u)*np.sin(q),-dy*np.cos(q),u*(4.7+6.8*np.sin(q)))
 if kind in ('23','24','25','26','26b','05'):
  side=smooth((a-39)/86)
  u=smooth((z-169)/324)*side
  if kind=='05':u=.31*smooth((z-135)/110)+.065*bell((z-114)/33)
  lag=z/83+x/161
  put('Ripple',u*(9.4+3.5*np.sin(lag)),u*(5.4+4.92*sign),-u*(1+3.61*sign))
  if kind in ('24','26','05'):
   put('Wisps',6.55*u*np.cos(lag),5.34*u*np.sin(lag),3.79*u*np.sin(lag+1.21))
 if kind=='07':
  t=smooth((z-109)/41)*smooth((-y-29)/29)
  u=smooth((z-169)/44)*smooth((y-69)/28)
  put('Pendant',3.9*t-3.4*u,t*1.19+u*2.37,-t*.49-u*.45)
 if kind=='13':
  u=smooth((z-486)/395)
  phase=z/92.+.7*sign
  put('Hem',u*(8.45+3.65*np.cos(phase)),6*u*np.cos(phase),u*(1.61+1.55*np.cos(phase+.91)))
 if kind=='11' or kind.startswith('14'):
  t=smooth((z-270)/174)
  put('Wrist',.86*t*sign,-5.8*t,-1.15*t)
 return keys
def channels(seconds):
 t=np.asarray(seconds)
 w=t*math.tau/15
 def gentle(x):
  x=np.clip(x,0,1);return x*x*(3-2*x)
 def pulse(st,span,hold,out):
  return gentle((t-st)/span)*gentle((st+span+hold+out-t)/out)
 blink=pulse(1.27,.090,.047,.131)+pulse(4.74,.099,.046,.158)+pulse(8.31,.089,.032,.15)+pulse(11.61,.113,.05,.175)
 smile=.14*pulse(.35,1,.41,.94)+.51*pulse(5.55,.73,.93,.78)+.74*pulse(12.52,.71,.91,.67)
 wink=pulse(13.06,.133,.644,.194)
 return {'BlinkL':blink,'BlinkR':blink+wink,'Smile':smile,'Breath':.5-.46*np.cos(4*w)-.04*np.cos(8*w),
  'Spread':.5-.41*np.cos(3*w)-.09*np.cos(6*w),'Fold':.45+.445*np.sin(3*w),
  'Ripple':.49+.37*np.sin(3*w-.92)+.11*np.sin(6*w+.31),
  'Wisps':.46+.35*np.sin(3*w-1.99)+.102*np.sin(7*w-.63),
  'Hem':.49+.44*np.sin(2*w-1.15),
  'Pendant':.5+.26*np.sin(6*w)+.216*np.sin(4*w-.69),
  'TailArc':.49-.46*np.cos(2*w),'TailCurl':.48+.46*np.sin(2*w),
  'Wrist':.49+.46*np.sin(4*w-.81)}
times=np.linspace(0,15,451,dtype='f')
tracks=channels(times)
