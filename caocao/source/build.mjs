import {readFileSync,writeFileSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
const read=name=>readFileSync(new URL(name,import.meta.url),'utf8')
const world=read('world.ts').replace(/^export /gm,'')
const ui=read('ui.ts').replace(/^import [^\n]*\n/,'')
const js=stripTypeScriptTypes(world+'\n'+ui,{mode:'strip'})
writeFileSync(new URL('Demo.html',import.meta.url),read('index.html').replace('<script type="module" src="./ui.ts"></script>',()=>'<script type="module">'+js+'</script>'))

