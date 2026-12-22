import fs from 'node:fs';
import path from 'node:path';
const root=path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/,'$1'));
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
let html=read('src/index.html');
for(const [key,file] of [['CSS','src/style.css'],['THREE','vendor/three.min.js'],['SIMULATION','src/simulation.js'],['WORLD','src/world.js'],['APP','src/app.js']]) html=html.replace('/*'+key+'*/',()=>read(file).replace(/<\/script/gi,'<\\/script'));
html=html.replace('<head>','<head><!--\n'+read('vendor/THREE-LICENSE.txt')+'\n-->');
fs.mkdirSync(path.join(root,'dist'),{recursive:true});fs.writeFileSync(path.join(root,'dist/index.html'),html);
console.log('Built single-file offline game:',Buffer.byteLength(html),'bytes');
