face_offsets={}
def drawkeys():
 for (name,m),items in data.items():
  if not name.startswith(('02','03','01b')):continue
  tag=name.split(' ')[0]
  for V,C,I in items:
   x,y,z=V.astype('d').T;ax=abs(x)
   if tag=='03':
    X1=x*1.077
    Z1=154.53-2.436*(ax/8.)**1.83+.334*(z-152.12)-.06*x
    Y1=facey(X1,Z1)+(y-facey(x,z))
    M=stack(X1,Y1,Z1)
   elif tag=='01b':
    M=V+stack(0,.03,-1.98*g((ax-26)/12))
   else:
    t=clip((ax-9.2)/27.5,0,1)
    d=maximum(0,sin(pi*t))**.68
    u=130.28-3.58*t
    a=u-6.73*d;b=u+5.79*d
    arch=131.1-2.12*t-4.65*sin(t*pi)**.81-.13*maximum(0,ax-36.7)
    if tag=='02':
     Z1=arch+.025*(z-arch)
     Y1=facey(ax,Z1)+.94+(y-facey(x,z))*.056
    elif tag=='02d':
     Z1=arch+.22+.374*(z-b)
     Y1=facey(ax,Z1)+.49
    elif tag=='02c':
     Z1=arch-3.94+.452*(z-a+3)
     Y1=facey(ax,Z1)-.21
    else:
     extra=z-a
     if tag=='02f':Z1=arch+.75*extra+.86*ease((ax-31)/6)
     else:Z1=arch+.668*extra
     Y1=facey(ax,Z1)-.74+.33*(y-facey(x,z)+.71)
    M=stack(x,Y1,Z1)
   face_offsets[id(V)]=(M-V).astype('f')
