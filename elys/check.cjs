const {chromium}=require('playwright-core')
;(async()=>{const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--enable-gpu']})
try{let p=await b.newPage({viewport:{width:850,height:820}}),errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(require('url').pathToFileURL(require('path').resolve('../../outputs/V5/Elys-05.html')).href)
await p.waitForFunction(()=>window.ready)
console.log('match',await p.evaluate(()=>window.bakeError))
await p.addStyleTag({content:'header,footer{display:none}'})
for (let wind of ['off','0','1','2.45']){
await p.evaluate(w=>{let s=document.querySelector('#wind');s.value=w;s.dispatchEvent(new Event('change'));},wind)
for(let [name,a,h,z,t] of [['front',0,1.285,1.79,.88],['back',2.76,1.26,1.64,1.18],['front2',0,1.285,1.79,2.7]]){
 await p.evaluate(([a,h,z,t])=>{view(a,h,z);seek(t)},[a,h,z,t])
 await p.screenshot({path:name+wind+'.png'})}}
console.log('errors',errors)
}finally{await b.close()}})()
