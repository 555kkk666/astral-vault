const fs=require('fs')
const app=require('esbuild').buildSync({entryPoints:['viewer.js'],write:false,format:'iife',bundle:true,minify:true,nodePaths:[process.env.NODE_PATH],legalComments:'inline'}).outputFiles[0].text
const model=fs.readFileSync('../../outputs/V4/Opaline.glb')
fs.writeFileSync('../../outputs/V4/Opaline.html',fs.readFileSync('index.html','utf8').replace('/*APP*/',()=>app.replaceAll('</script','<\\/script')).replace('@@GLB@@',()=>require('zlib').gzipSync(model,{level:5}).toString('base64')))

