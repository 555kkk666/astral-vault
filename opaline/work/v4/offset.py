import numpy as np
def reshape(name,v):
 x,y,z=v.T
 def s(t):
  t=t.clip(0,1)
  return t*t*(3-2*t)
 if name.startswith('19'):
  y+=s((z-626)/166)*(50+37*s((z-803)/87))
  x+=12*s((z-805)/65)
 if name.startswith(('17','18')):
  y+=s((abs(x)-31)/65)*(36+22*s((z-190)/140))

