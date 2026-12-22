from test import *
with sync_playwright() as pw:
 b,p=openpage(pw,1280,720)
 try:
  motion=p.evaluate("""()=>{
   let out=[];probe.toggleTour();
   for(let j=0;j<864;j++){
    probe.step(1/48,false);probe.step(1/48,false);out.push(probe.track());
   }
   return out;
  }""")
  print(motion[0],motion[521]['can'],motion[521]['state'],len(motion))
  pathlib.Path('motion.json').write_text(json.dumps(motion))
 finally:b.close()
