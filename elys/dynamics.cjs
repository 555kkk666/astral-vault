// Shared position-based solver. Blender units: metres, Z up.
function simulate(model,wind=1){
 const {points,edges,frames}=model,n=points.length
 const dt=1/240, velocities=new Float64Array(n*3),x=Float64Array.from(frames[0]),before=x.slice(),goals=x.slice(),out=[]
 const inv=points.map(p=>p.mass?1/p.mass:0)
 const links=edges.map(([a,b,k,l])=>[a*3,b*3,k/(inv[a]+inv[b]||1),l,inv[a],inv[b]])
 for(let f=-40;f<frames.length;f++){
  const from=frames[Math.max(0,f-1)],to=frames[Math.max(f,0)]
  for(let sub=1;sub<=4;sub++){
   const h=sub*.25,t=(f-1+h)/60
   before.set(x)
   for(let j=0;j<n;j++){
    let i=j*3,p=points[j],phase=p.phase
    let gust=wind*(.28+.43*Math.sin(3.8*t+phase)+.24*Math.sin(7.8*t-.5*phase)+.44*Math.exp(-((t-1.41)**2)/.068))
    for(let u=0;u<3;u++){
     let a=i+u,q=from[a]+(to[a]-from[a])*h;goals[a]=q
     if(!inv[j]){x[a]=q;continue}
     const g=u===2?-9.81*p.gravity:(u===0?gust*p.drag:wind*.25*p.drag*Math.sin(t*4.2+phase))
     velocities[a]+=(g+(q-x[a])*p.k-p.damp*velocities[a])*dt
     x[a]+=velocities[a]*dt
    }
   }
   for(let it=0;it<6;it++){
    for(let m=0;m<links.length;m++){
     let [a,b,strength,rest,wa,wb]=links[m]
     let dx=x[b]-x[a],dy=x[b+1]-x[a+1],dz=x[b+2]-x[a+2]
     let len=Math.sqrt(dx*dx+dy*dy+dz*dz)+1e-12
     let s=(1-rest/len)*strength
     x[a]+=dx*s*wa;x[a+1]+=dy*s*wa;x[a+2]+=dz*s*wa
     x[b]-=dx*s*wb;x[b+1]-=dy*s*wb;x[b+2]-=dz*s*wb
    }
    for(let j=0;j<n;j++){
     if(!inv[j])continue
     let i=3*j,p=points[j],dx=x[i]-goals[i],dy=x[i+1]-goals[i+1],dz=x[i+2]-goals[i+2]
     // One-sided contact at the front of the hoodie and the underside of the hair.
     if(p.kind==='Cord'&&dy>-.012) {
      const elbowBand=Math.max(0,1-Math.abs(goals[i+2]-1.212)/.09)
      x[i+1]=Math.min(x[i+1],goals[i+1]+.0015-.0045*elbowBand)
     }
     if(p.front && dy>p.front)x[i+1]=goals[i+1]+p.front
     if(p.back && dy< -p.back)x[i+1]=goals[i+1]-p.back
     let d=Math.sqrt(dx*dx+dy*dy+dz*dz)
     if(d>p.limit){let r=p.limit/d;for(let k=i;k<i+3;k++)x[k]=goals[k]+(x[k]-goals[k])*r}
    }
   }
   for(let i=0;i<x.length;i++)velocities[i]=(x[i]-before[i])/dt
  }
  if(f>=0)out.push(Array.from(x,(q,i)=>q-to[i]))
 }
 return out
}
module.exports=simulate
if(typeof window==='undefined' && typeof process!=='undefined' && process.argv[1]?.endsWith('dynamics.cjs')){
 const fs=require('fs'),model=JSON.parse(fs.readFileSync('anchors.json'))
 const cache=simulate(model,1)
 fs.writeFileSync('motion.json',JSON.stringify(cache))
}
