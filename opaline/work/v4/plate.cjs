const {chromium}=require("playwright-core"),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs')
;(async()=>{
const browser=await chromium.launch({channel:"chrome",headless:true})
try{
const html=`<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}
body{background:#251733;margin:0;width:1800px;height:800px;display:flex}
section{position:relative;overflow:hidden;display:flex;justify-content:center;align-items:center;flex-shrink:0;height:100%;width:461px}
section:first-child{width:463px}section:nth-child(2){width:445px}section:nth-child(3){width:466px}
section img{width:480px;height:800px;object-fit:contain}
section+section:before,aside:before{content:'';position:absolute;left:0;width:1px;top:0;bottom:0;background:linear-gradient(#d3b8dd22,#f6cfe47e 50%,#d3b8dd22);z-index:2}
aside{position:relative;width:426px;display:grid;grid-template-rows:426px 373px;gap:1px;background:#dfbbdacc}
aside img{width:100%;height:426px;object-fit:cover;object-position:center top}aside img:last-child{height:373px;object-position:center 49%}
em{position:absolute;left:-5px;top:421px;transform:rotate(45deg);width:11px;height:11px;background:#40284d;outline:1px solid #f7dec8;z-index:3}
em:after{content:'';position:absolute;inset:3px;background:#f7dec8}
</style>
<section><img src="../../outputs/V4/front.png"></section>
<section><img src="../../outputs/V4/side.png"></section>
<section><img src="../../outputs/V4/back.png"></section>
<aside><em></em><img src="../../outputs/V4/face.png"><img src="../../outputs/V4/hero.png"></aside>`
fs.writeFileSync("proof.html",html)
for(let res of [1,2]){
const page=await browser.newPage({viewport:{width:1800,height:800},deviceScaleFactor:res})
await page.goto(pathToFileURL(path.resolve('proof.html')).href)
await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
await page.screenshot({path:res===1?'review.jpg':'../../outputs/V4/Opaline-views.png'})
await page.close()
}
}finally{await browser.close()}
})()
