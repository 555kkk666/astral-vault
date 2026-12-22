const img=document.createElement('canvas')
 img.width=1080;img.height=1620
 const c=img.getContext('2d',{alpha:false})
 const backdrop=document.createElement('canvas')
 backdrop.width=1080;backdrop.height=1620
 const bg=backdrop.getContext('2d',{alpha:false})
 bg.save()
 bg.scale(1,1.48)
 let grad=bg.createRadialGradient(540,484,30,540,510,815)
 grad.addColorStop(0,'#756188');grad.addColorStop(.44,'#594568');grad.addColorStop(.92,'#271d3e');grad.addColorStop(1,'#201831')
 bg.fillStyle=grad;bg.fillRect(0,0,1080,1110)
 bg.restore()
 let ready=false
 window.turnFrame=(i,total)=>{
  if(!ready){
   r.setPixelRatio(1.5);r.setSize(1080,1620,false)
   ready=true;motion=null;auto=false
   ctrl.enabled=false
  }
  const sat=x=>Math.max(0,Math.min(1,x)),soft=x=>sat(x)*sat(x)*(3-2*sat(x))
  let t=i/(total-1)
  const orbit=sat(t/.742)
  const phase=.447*orbit+.553*soft(orbit)
  const drift=soft((t-.702)/.256)
  const close=soft((t-.77)/.23)
  let theta=(-17+360*phase+28*close)*Math.PI/180
  let elev=(2.55+1.45*Math.sin(phase*3*Math.PI)-1.48*drift)*Math.PI/180
  cam.top=1056*.0018/2;cam.bottom=-cam.top;cam.left=-cam.top*2/3;cam.right=-cam.left
  let height=1048*Math.exp(Math.log(375/1048)*drift)
  cam.zoom=1056/height;cam.updateProjectionMatrix()
  let cx=-5*drift,cy=(15+43*Math.sin(theta)**2)*(1-drift)-17*drift,cz=height*.454+3+5*drift
  const mid=new V(cx,960-cz,-cy).multiplyScalar(.0018)
  cam.position.set(Math.sin(theta)*Math.cos(elev),Math.sin(elev),Math.cos(theta)*Math.cos(elev)).multiplyScalar(4).add(mid)
  cam.lookAt(mid)
  cam.updateMatrixWorld()
  sampleClip(15*t)
  lines=true
  paint()
  c.drawImage(backdrop,0,0)
  const shadow=(x,y,scale,amount)=>{
   const p=new V(x*.0018,.002,-y*.0018).project(cam)
   c.save()
   c.translate((p.x*.5+.5)*1080,(.5-p.y*.5)*1620)
   c.scale(1,.098)
   let radius=scale*cam.zoom
   let grad=c.createRadialGradient(0,0,0,0,0,radius)
   grad.addColorStop(0,'rgba(16,6,33,'+amount+')')
   grad.addColorStop(1,'rgba(19,5,37,0)')
   c.fillStyle=grad;c.fillRect(-radius,-radius,2*radius,2*radius)
   c.restore()
  }
  shadow(5,-12,287,.51)
  shadow(6,-83,94,.59);shadow(18,13,92,.57)
  c.imageSmoothingQuality='high'
  c.drawImage(canvas,0,0,1080,1620)
  return img.toDataURL("image/jpeg",.975).split(',')[1]
 }
 
