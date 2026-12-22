import sys,pathlib,time,json;sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'testing')
from playwright.sync_api import sync_playwright
def openpage(play,w=1080,h=608,name='test.html'):
 b=play.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--enable-gpu','--use-angle=d3d11','--disable-background-timer-throttling','--ignore-gpu-blocklist','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--allow-file-access-from-files'])
 p=b.new_page(viewport={'width':w,'height':h})
 p.on('console',lambda e:print(e.type,e.text[:2000],flush=True))
 p.on('pageerror',lambda e:print('ERROR',e,flush=True))
 p.goto(pathlib.Path(name).resolve().as_uri(),wait_until='networkidle',timeout=110000)
 print('page',p.title(),p.evaluate("() => {let gl=document.querySelector('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}"),flush=True)
 p.wait_for_function("document.title.includes('高円寺')",timeout=110000)
 return b,p
if __name__=='__main__':
 with sync_playwright() as pw:
  b,p=openpage(pw)
  try:
   def shot(n,expr):
    print(n,p.evaluate(expr),flush=True)
    p.screenshot(path=n+'.png')
   shot('view','probe.step()')
   p.mouse.click(508,303)
   p.evaluate('probe.toggleTour()')
   last=0
   for n,t in [('cat',7.85),('store',14.73),('panel',15.45),('drop',17.17),('drink',18.73),('fizz',22.04),('bridge',31.1)]:
    shot(n,f'probe.sim({round((t-last)*60)-2})');last=t
   print(p.evaluate('probe.sim(358)'))
  finally:b.close()

