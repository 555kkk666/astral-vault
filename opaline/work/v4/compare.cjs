const {chromium}=require("playwright-core"),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs')
;(async()=>{
const browser=await chromium.launch({channel:"chrome",headless:true})
try{
function card(v,title){
 const src="../../outputs/V"+v+"/"
 const pic=(name,tag)=>'<div class="'+tag+'"><img src="'+src+name+'.png"></div>'
 return '<section><header><i></i>'+title+'<i></i></header><article>'+pic("front","front")+'<aside>'+pic(v===4?"wink":"face","face")+pic("bust","hand")+pic("scale","heel")+'</aside></article></section>'
}
const html=`<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{background:#241932;color:#fff3e4;margin:0;width:1842px;height:1080px;display:flex;gap:12px;padding:0 12px 12px}
section{width:903px;overflow:hidden;background:#b39ac5}
header{height:68px;background:#241932;font:23px Georgia,SimSun,serif;display:flex;gap:25px;align-items:center;justify-content:center;letter-spacing:4px}
i{height:1px;width:152px;background:linear-gradient(90deg,transparent,#ac8b83);position:relative}
i:after{content:'';position:absolute;width:7px;height:7px;top:-4px;right:-5px;transform:rotate(45deg);border:1px solid #deb58e}i:last-child{transform:rotate(180deg)}
article{display:grid;grid-template-columns:540px 362px;gap:1px;height:1000px}
aside{display:grid;grid-template-rows:362px 333px 303px;gap:1px}
div{overflow:hidden;position:relative}
img{position:absolute;width:100%;left:0;top:0}
.front img{width:600px;left:-30px;}
.hand img{width:394px;left:-16px;top:-90px}
.heel img{width:362px;top:-69px}
</style>`+card(3,'V3　提花版')+card(4,'V4　动态版')
fs.writeFileSync('compare.html',html)
for(const res of [1,2]){
 const page=await browser.newPage({viewport:{width:1842,height:1080},deviceScaleFactor:res})
 await page.goto(pathToFileURL(path.resolve('compare.html')).href)
 await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
 await page.screenshot({path:res===1?'compare.jpg':'../../outputs/V4/Comparison.png'})
 await page.close()
}
}finally{await browser.close()}
})()
