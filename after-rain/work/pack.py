from pathlib import Path
import subprocess,json,gzip,base64,sys
def b(data):return base64.b64encode(data).decode()
data=Path('scene.json').read_text()
D=json.loads(data);files={}
for m in D['materials'].values():
 for k in ['img','rm','nor']:
  f=m[k]
  if f and f not in files:
   files[f]='data:image/'+('jpeg' if f.endswith('jpg') else 'png')+';base64,'+b(Path(f).read_bytes())
code=Path('game.js').read_text(encoding='utf-8-sig')
debug='test' in sys.argv
if debug:code=code.replace('/* TEST_HOOK */',Path('hook.js').read_text(encoding='utf-8-sig'))
Path('entry.js').write_text(code,encoding='utf-8')
subprocess.run(['node','node_modules/esbuild/bin/esbuild','entry.js','--bundle','--minify','--outfile=bundle.js'],check=True)
name='test.html' if debug else '../outputs/After Rain.html'
with open(name,'w',encoding='utf8') as out:
 out.write("""<!doctype html><html lang="en"><meta charset="utf-8"><title>After Rain</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>
body{margin:0;background:#080f15;overflow:hidden}canvas{width:100vw;height:100vh;display:block;cursor:default}
#loading{pointer-events:none;position:fixed;inset:0;background:#080f15;color:#d7d3c0;display:grid;place-items:center;letter-spacing:.25em;font:18px Georgia,serif}
</style><body><canvas id="street"></canvas><div id="loading">雨上がり　 /　 AFTER RAIN</div>""")
 for key,value in [('meta',data),('geometry',b(gzip.compress(Path('scene.bin').read_bytes(),compresslevel=2))),('images',json.dumps(files))]:
  out.write('<script type="application/json" id="'+key+'">'+value+'</script>')
 out.write('<!-- '+Path('node_modules/three/LICENSE').read_text()+' -->')
 out.write('<script>'+Path('bundle.js').read_text(encoding='utf-8').replace('</script','<\\/script')+'</script></body></html>')
print(name,Path(name).stat().st_size)
