const fs=require('fs'),dir='../../outputs/V5/'
const code=require('esbuild').buildSync({entryPoints:['viewer.js'],write:false,bundle:true,external:["fs"],minify:true}).outputFiles[0].text
fs.writeFileSync(dir+'Elys-05.html',fs.readFileSync('viewer.html','utf8').replace('__PHYSICS__',()=>fs.readFileSync('anchors.json','utf8')).replace('__DATA__',()=>fs.readFileSync(dir+'Elys-05.glb').toString('base64')).replace('__CODE__',()=>code))
const movie=process.argv.includes('video')
;(async()=>{let b=await require('playwright-core').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--enable-gpu']});try{
 let p=await b.newPage({viewport:movie?{width:1920,height:1440}:{width:800,height:760}})
 p.on('pageerror',console.log);p.on('console',msg=>console.log(msg.text().slice(0,400)));await p.addInitScript(()=>window.capture=true)
 await p.goto(require('url').pathToFileURL(require('path').resolve(dir+'Elys-05.html')).href);await p.waitForFunction(()=>window.ready)
 await p.addStyleTag({content:'header,footer{display:none}'})
 for(let [name,a,h,z,t] of (movie?[]:[['start',0,1.35,1.85,0],['shoes',.58,.158,4.6,1.56],['gesture',0,1.306,2.02,1.46],['wave',0,1.35,1.85,1.56],['smile',0,1.35,1.85,2.51],['all',0,.89,1,1.4],['side',1.4,1.26,1.5,.37],['back',2.83,.89,1,1],['face',.05,1.54,4,1.46],['mid',0,1.35,1.85,.98],['blink',.05,1.54,4,.65],['partial',.05,1.54,4,1.95],['look',-.35,1.54,4,1.56],['sweater',0,1.128,2.83,1.56]])){
 await p.evaluate(([a,h,z,t])=>{view(a,h,z);seek(t)},[a,h,z,t]);await p.screenshot({path:name+'.png'})
 }
 if(movie){fs.mkdirSync('frames',{recursive:true})
 await p.evaluate(()=>view(0,1.324,1.79,.052))
 for(let i=0;i<180;i++){
 let jpg=await p.evaluate(frame=>{seek(frame/60);return document.querySelector('canvas').toDataURL('image/jpeg',.97).split(',')[1]},i)
 fs.writeFileSync('frames/'+i+'.jpg',Buffer.from(jpg,'base64'))
 if(i%30===0)console.log(i,Date.now())
 }}
}finally{await b.close()}})()




