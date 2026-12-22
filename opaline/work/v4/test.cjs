const {chromium}=require("playwright-core"),{pathToFileURL}=require('url'),path=require('path')
;(async()=>{
const browser=await chromium.launch({channel:"chrome",headless:true,args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files']})
try{
const page=await browser.newPage({viewport:{width:1250,height:860}})
page.setDefaultTimeout(60000)
const errors=[]
page.on('pageerror',e=>{console.log('err',e);errors.push(e)})
page.on('console',m=>{if(m.type()=='error')errors.push(m.text());console.log(m.type(),m.text().slice(0,600))})
await page.context().setOffline(true)
await page.goto(pathToFileURL(path.resolve('../../outputs/V4/Opaline.html')).href)
await page.waitForSelector('#status[hidden]',{state:'attached'})
const snap=async(name,ms=200)=>{await page.waitForTimeout(ms); await page.screenshot({path:name+'.jpg',quality:92});console.log('saved',name)}
await snap('landing')
await page.locator('#ink').click();await snap('outlined',650)
if(await page.locator('#ink').getAttribute('aria-pressed')!=='true')throw Error('outline')
await goInk()
async function goInk(){
 await page.getByRole('button',{name:'面容',exact:true}).click();await snap('drawn',1350)
 await page.keyboard.press('l')
 if(await page.locator('#ink').getAttribute('aria-pressed')!=='false')throw Error('shortcut')
}
const go=async(label)=>{await page.getByRole('button',{name:label,exact:true}).click();await page.waitForTimeout(940)}
await go('面容');await snap('close')
await page.locator('#idle').click()
await go('单眼笑');await snap('wink')
await go('闭眼笑');await snap('laugh')
await go('微笑');await snap('smile')
await page.keyboard.press('a')
await go('自然')
if((await page.locator('#idle').getAttribute('aria-pressed'))!=='true')throw Error("idle")

await go('编发');await snap('braids');await go('手部');await snap('fingers');await go('鞋履');await snap('pump');await go('礼服');await snap('silk');await go('龙尾');await snap('plume');await go('侧面');await snap('profile');await go('正面');await snap('front');await go('背面');await snap('reverse')
await page.mouse.move(610,430);await page.mouse.down();await page.mouse.move(762,420,{steps:2});await page.mouse.up();await page.mouse.wheel(0,-390)
await snap('rotated',300)
await page.locator('#spin').click()
await page.waitForTimeout(510)
await page.locator('#spin').click()
await go('切换背景')
await go('全身')
await page.setViewportSize({width:390,height:844})
await snap('mobile',480);await page.locator('#ink').click();await snap('mobileInk',660)
await go('面容');await snap('phone');await go('单眼笑');await snap('phoneWink');await page.keyboard.press('h');await page.waitForTimeout(400)
if(await page.locator('nav').isVisible())throw Error('hide')
await page.keyboard.press('h')
if(errors.length)throw Error(String(errors))
console.log('PASS')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
