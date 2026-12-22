const {chromium}=require('playwright-core'),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs')
;(async()=>{
 const probe=process.argv.includes("preview")
 const template=fs.readFileSync("viewer.js","utf8")
 const script=template.replace("let last=performance.now()",fs.readFileSync("turn.js","utf8")+"\nlet last=performance.now()").replace("ctrl.update(dt)","if(ready)return;ctrl.update(dt)")
 const bundle=require("esbuild").buildSync({stdin:{contents:script,resolveDir:process.cwd()},format:"iife",write:false,bundle:true,minify:true,nodePaths:[process.env.NODE_PATH]}).outputFiles[0].text
 const source=fs.readFileSync("../../outputs/V4/Opaline.html","utf8")
 const tmp=source.slice(0,source.indexOf("<script>")+8)+bundle+source.slice(source.indexOf('</script>\n<script id="embedded"')<0?source.indexOf("</script>"):source.indexOf('</script>\n<script id="embedded"'))
 fs.writeFileSync("filming.html",tmp)
 const browser=await chromium.launch({channel:"chrome",headless:true,args:["--enable-webgl","--ignore-gpu-blocklist","--allow-file-access-from-files","--use-angle=d3d11","--disable-background-timer-throttling"]})
 try{
 const page=await browser.newPage({viewport:{width:820,height:1220}})
 page.on('pageerror',e=>console.error(e))
 page.on('console',m=>console.log(m.type(),m.text().slice(0,320)))
 await page.context().setOffline(true)
 await page.goto(pathToFileURL(path.resolve("filming.html")).href)
 await page.waitForSelector("#status[hidden]",{state:'attached',timeout:55000})
 const start=Date.now(),total=900
 fs.mkdirSync("cine",{recursive:true})
 for(const k of probe?[0,1,2,90,147,214,320,350,393,410,430,449]:Array.from({length:total},(_,i)=>i)){
  let p="cine/t"+String(k).padStart(4,"0")+".jpg"
  if(!probe&&fs.existsSync(p))continue
  const data=await page.evaluate(([i,total])=>window.turnFrame(i,total),[k,total])
  if(data.length<45000)throw Error("Bad frame "+k)
  fs.writeFileSync(p,Buffer.from(data,'base64'))
  if(probe||k%20===0)console.log(k,data.length,(Date.now()-start)/1000)
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
