def sculpt_shoulder(profile):
 cache='porcelain.npz'
 if os.path.exists(cache):
  with np.load(cache) as stored:
   data[part,'skin'].append(tuple(stored[n] for n in ('p','c','f')))
  return
 m=.94
 x,y,z=np.ogrid[-105:105:m,-91:62:m,144:278:m]
 x=x.astype('f');y=y.astype('f');z=z.astype('f')
 w,front,back=np.moveaxis(ramp(clip(z,148,271),profile),-1,0).astype('f')
 r=np.where(y<0,front,back)
 tx=abs(x)/w
 cy=sqrt(clip(1-tx*tx,0,1))*(y<0)
 y0=y+g((z-255)/24)*(9*g((abs(x)-30)/18)-6.4*g(x/6))*ease(cy*3)
 y0+=ease(-y/16)*(.67*g((z-210+abs(x)*.206)/2.75)*g((abs(x)-24)/18)-.53*g((z-205+abs(x)*.17)/4.25))
 torso=(sqrt(tx**2+(y0/r)**2)-1)*minimum(r,w)
 torso=maximum(torso,maximum(151-z,z-262.5))
 # Slightly sloped shoulder head and deltoid
 q=clip(z,198,270)
 arm=60+.239*(q-216)+.00109*(q-216)**2
 R=ramp(q,[[198,.15],[199,4.4],[202,10.3],[207,14.4],[216,16.95],[227,17.54],[243,17.5],[260,17.1],[271,16.3]])[...,0].astype('f')
 d=maximum(sqrt(((abs(x)-arm)*.974)**2+((y+.31*(q-220))*.978)**2)-R,maximum(198-z,z-270))
 k=6.77+5.7*g((z-211)/14)
 field=minimum(d,torso)-maximum(k-abs(d-torso),0)**2/(4*k)
 p,f=surface(field,[-105,-91,144],m)
 x,y,z=p.T
 a=.253*g((z-237)/21)*g((abs(x)-20)/25)+.131*g((z-205+abs(x)*.16)/3.33)
 a+=.221*g((abs(x)-68)/12)*g((z-211)/17)+.072*g((abs(x)-48)/7)*g((z-233)/11)
 c=grad('ffe0d9','ffa5ae',a)
 p=p.astype('f');c=c.astype('f')
 data[part,'skin'].append((p,c,f))
 np.savez(cache,p=p,c=c,f=f)
