const fs=require('fs'),path=require('path')
;(async()=>{let b=await require('playwright-core').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--enable-gpu']})
try{
 let p=await b.newPage({viewport:{width:1080,height:1350}})
 p.on('pageerror',console.log);p.on('console',m=>console.log(m.text().slice(0,320)))
 await p.addInitScript(()=>window.capture=true)
 await p.goto(require('url').pathToFileURL(path.resolve('../../outputs/V5/Elys-05.html')).href)
 await p.waitForFunction(()=>window.ready)
 await p.click('#studio')
 await p.addStyleTag({content:'header,footer{display:none}'})
 await p.evaluate(()=>{seek(1.56);window.frame=(a,h,z,x)=>{view(a,h,z,x);return document.querySelector('canvas').toDataURL('image/jpeg',.974).split(',')[1]}})
 fs.mkdirSync('reel',{recursive:true})
 for(let i=0;i<420;i++){
 let pose
 if(i<240){const u=i/239;pose=[2*Math.PI*(u-.68*Math.sin(u*2*Math.PI)/(2*Math.PI)),.89,1.015,0]}
 else if(i<330){let u=(i-240)/89;pose=[.55-.91*u,1.505+.03*u,3.43+.33*u,.009]}
 else{let u=(i-330)/89;pose=[-.44+.72*u,1.113+.11*u,2.173-.34*u,.051]}
 let jpg=await p.evaluate(v=>window.frame(...v),pose)
 fs.writeFileSync('reel/'+i+'.jpg',Buffer.from(jpg,'base64'))
 if(i%120===0)console.log(i)
 }
}finally{await b.close()}})()
