from test import *
with sync_playwright() as play:
 b,p=openpage(play,1440,810,'../outputs/After Rain.html')
 try:
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  print('test hook present',p.evaluate('!!window.probe'))
  p.mouse.click(744,415)
  print('lock',p.evaluate('document.pointerLockElement===document.querySelector("canvas")'))
  p.keyboard.press('t')
  t=time.time()
  for frame,seconds in [('walk',3),('kuro',7),('button',15.2),('can',19),('opened',23.2),('rail',30.3),('end',36.5)]:
   time.sleep(max(0,seconds-time.time()+t));p.screenshot(path='proof-'+frame+'.png')
   print(frame,p.evaluate("document.title"),errors)
  p.keyboard.press('q');p.keyboard.press('r');p.keyboard.down('w');time.sleep(1.5);p.keyboard.up('w')
  assert not errors,errors
  print('PASS')
 finally:b.close()
