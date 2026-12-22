from test import *
with sync_playwright() as pw:
 b,p=openpage(pw)
 try:
  p.mouse.click(500,307)
  def sim(n=0):return p.evaluate(f'probe.sim({n})')
  def press(key):p.keyboard.press(key)
  def pose(y):press('q');p.evaluate(f'probe.pose(.44,{y},-Math.PI/2,-.12)')
  p.keyboard.down('w');a=sim(196);p.keyboard.up('w');print('walk',a);assert a[2]>1
  press('e');a=sim(100);print('look',a);assert a[4]<-.08
  for y in [6,7.355]:
   pose(y);p.keyboard.down('w');a=sim(60);p.keyboard.up('w');print('collision',a);assert .95<a[1]<1.02
   for k in range(1,7):
    pose(y);press(str(k));a=sim(48);assert a[-1]>=0,(y,k,a)
    press('e');a=sim(54);assert a[5]=='drop',(y,k,a)
    a=sim(45);print('Machine',y,'flavor',k,'tray',a[5:8])
    assert a[5]=='tray' and a[7]==k-1 and (a[6]>=30)==(y>7)
    press('e');a=sim(49);assert a[5]=='inspect'
    p.mouse.down();p.mouse.move(710 if k%2 else 411,381,steps=6);p.mouse.up();p.mouse.wheel(0,120)
    a=sim(20);assert a[5]=='inspect',(y,k,a)
    press('e');a=sim(17);assert a[8]>60
    a=sim(82);assert a[5]=='opened'
    press('q');assert sim()[5]=='walk'
  press('t');a=sim(452);p.screenshot(path='cat2.png')
  a=sim(863);print('guided pop',a);assert a[5]=='pop'
  a=sim(885);print('guided end',a);assert a[5]=='walk'
  print('PASS')
 finally:b.close()


