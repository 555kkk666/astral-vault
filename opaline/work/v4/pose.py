# Pose in pattern-space, preserving all ornament attachments.
def footprints(v,s):
 x,y,z=v.T
 fall=ease((z-452)/353)
 lean=ease((z-635)/197)
 step=ease((z-447)/385)
 # left leg bears the weight, the other leg recedes
 x+=s*1.06*g((z-442)/76)+(-3.4*s*fall-7.35*s*lean+1.25*lean)
 y+=s*(34.5*step-3.4*g((z-642)/105))
 # gently turn the rear foot outward, the front foot inward
 phi=(.161 if s==1 else .121)*ease((z-679)/149)
 U=x.copy()-(s*7.25+1.25)
 V=y.copy()-s*48.5-4.5
 x+=U*(cos(phi)-1)-V*sin(phi)
 y+=V*(cos(phi)-1)+U*sin(phi)
 if s==1:
  z+=1.65*g((z-771)/55)
def shape():
 for (name,mat),records in data.items():
  for v,col,F in records:
   if name.startswith('27') and v[0,2]>786:
    footprints(v,np.sign(v[0,0]))
   x,y,z=v.T
   a=clip((z-121)/823,0,1)
   # from shoulder to pelvis, knees and arch
   shift=-3.35*g((z-217)/65)+8.7*g((z-401)/146)+3.88*g((z-647)/97)+6.75*ease((z-708)/142)
   twist=-.037*g((z-224)/97)+.052*g((z-397)/107)
   if name.startswith(('17','18','19','23','24','25','26','13','16','28')):twist*=.55
   if name.startswith(('11','14')):
    s=np.sign(v[0,0])
    x+=s*(5.1*ease((z-284)/150)+.9)*(.82-.32*s)
    y+=s*10.1*ease((z-250)/190)
    z+=s*2.5*ease((z-290)/143)
   # bias the drape under its own weight
   if name.startswith('13'):
    x+=(9.6*sin(z/72+.66)+4.5*sin(z/23+x/29))*ease((z-367)/238)
    y+=12*sin(z/55+x/63)*ease((z-417)/211)
   bx=x.copy()
   x[:]=x*cos(twist)-y*sin(twist)+shift
   y[:]=y*cos(twist)+bx*sin(twist)
   z+=bx*(-.029*g((z-227)/79)+.043*g((z-396)/102)-.014*g((z-559)/72))
shape()
