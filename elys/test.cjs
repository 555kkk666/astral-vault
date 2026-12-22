const {chromium}=require('playwright-core')
;(async()=>{const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--enable-gpu']})
try{let p=await b.newPage({viewport:{width:1200,height:870}}),errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(require('url').pathToFileURL(require('path').resolve('../../outputs/V5/Elys-05.html')).href)
await p.waitForFunction(()=>window.ready)
const canvas=()=>p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',.74));await p.locator('#seek').fill('95');let ref=await canvas();await p.locator('#seek').fill('0');let initial=await canvas();await p.click('#play')
await p.waitForFunction(()=>document.querySelector('#play').innerText=='重播')
console.log(await p.locator('#frame').innerText())
let end=await canvas();await p.selectOption('#speed','.25');await p.click('#play');await p.waitForTimeout(550);await p.click('#play');console.log('slow',await p.locator('#frame').innerText())
await p.locator('#seek').fill('95')
let later=await canvas();console.log('repeat equality',ref===later,initial!==later,later!==end);if(ref!==later||initial===later||end===later)throw Error('Replay frame mismatch');for(let name of ['全身','侧面','背面','面部','衣装','描边','描边','半身'])await p.getByText(name,{exact:true}).click()
const one=await canvas()
await p.click('#studio');let two=await canvas()
await p.click('#spin');await p.waitForTimeout(500);await p.click('#spin')
let three=await canvas()
if(one===two||two===three)throw Error('studio or turntable not updating')
await p.click('#studio')
await p.getByText('半身',{exact:true}).click()
const runs=new Set()
for(const w of ['off','0','2.45','1']){await p.selectOption('#wind',w);runs.add(await canvas())}
console.log('modes',runs.size,'bake',await p.evaluate(()=>window.bakeError))
if(runs.size!==4)throw Error('wind controls failed')

await p.screenshot({path:'ui.jpg'})
console.log('errors',errors)
}finally{await b.close()}})()





