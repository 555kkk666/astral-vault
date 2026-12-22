from PIL import Image, ImageDraw, ImageFont
import random,math,os
os.makedirs('art',exist_ok=True)
random.seed(18)
ink='#17171d'; ivory='#fff5d5'; red='#c02c1b'; gold='#efb54b'; navy='#122436'
g='YuGothB.ttc'; brush='STKAITI.TTF'; sans='arialbd.ttf'
def canvas(w,h,bg):
 global im,d
 im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
def save(n): im.save('art/'+n+'.png')
def txt(x,y,t,s,col,face=g,b=0):
 f=ImageFont.truetype('C:/Windows/Fonts/'+face,round(s))
 a,c,u,v=d.textbbox((0,0),t,font=f)
 d.text((x-(a+u)/2,y-(c+v)/2),t,font=f,fill=col,stroke_width=b,stroke_fill=col)
def vert(x,y,t,s,col,face=brush,b=1):
 for i,c in enumerate(t):txt(x,y+s*(i-(len(t)-1)/2),c,s,col,face,b)
signs=[('焼鳥','とり松',red,ivory),('コインランドリー','星', '#a2faff',navy),('酒処','みずき',ivory,ink),('珈琲','月光','#203236',ivory),('高円寺','中華そば','#cc2014',ivory),('純喫茶','うぐいす','#ffe4a0','#64201e'),('おでん','花',ivory,ink),('居酒屋','とんぼ','#d36a15',ivory),('古着屋','千代','#073b42',ivory),('レコード','音楽堂','#16212a','#ed6597'),('旬菜','天ぷら',ivory,ink),('銭湯','梅の湯','#30689a',ivory),('餃子','一番',red,ivory)]
for i,(h,t,bg,fg) in enumerate(signs):
 canvas(320,1024,bg);d.rectangle((12,12,307,1011),outline=fg,width=4)
 txt(160,88,h,min(71,252/len(h)),fg)
 d.line((40,159,280,159),fg,width=3)
 vert(160,544,t,min(236,684/len(t)),fg,brush if i%3!=1 else g,3)
 txt(160,943,'•  KOENJI  •' if i%2 else '営 業 中',32,fg)
 save('s'+str(i))
 canvas(1280,272,bg)
 d.rectangle((12,12,1267,259),outline=fg,width=3)
 txt(209,130,h,min(89,365/len(h)),fg)
 d.line((423,48,423,224),fg,width=4)
 txt(839,130,' '.join(t),174,fg,brush,4);save('h'+str(i))
for i,(t,bg) in enumerate([('焼鳥','#ff4312'),('おでん','#ffdda1'),('酒','#fc3317'),('拉麺','#ff360d')]):
 canvas(1024,512,bg)
 for x in [0,512,1024]:vert(x,256,t,min(212,372/len(t)),ink,brush,3)
 for y in [39,45,469,475]:d.line((0,y,1024,y),'#651913',3)
 save('lan'+str(i))
for i,(bg,fg,t) in enumerate([(navy,ivory,'酒処みずき'),(red,ivory,'中華そば'),('#c9b184',ink,'旬の味'),('#153a34',ivory,'やきとり')]):
 canvas(1280,472,bg)
 for j,c in enumerate(t):txt(1280*(j+.5)/len(t),260,c,245,fg,brush,4)
 for y in [28,36,434,442]:d.line((0,y,1280,y),fg,4)
 save('curtain'+str(i))
for i in range(4):
 bg,fg,accent=[(ivory,ink,red),(navy,ivory,gold),(red,ivory,'#f6d581'),('#e8cf9a',ink,red)][i]
 canvas(530,800,bg)
 for a in [12,19]:d.rectangle((a,a,530-a,800-a),outline=fg,width=3)
 txt(265,87,['おすすめ','本日の献立','生ビール','炭火焼鳥'][i],84,fg,brush,2)
 d.line((45,156,485,156),accent,4)
 for j,t in enumerate(['豚バラ','ねぎま','つくね','砂肝','鶏皮','手羽先','ぼんじり','牛すじ']):
  x=465-j*57
  vert(x,300+random.randint(-6,6),t,47,fg,brush)
  vert(x,536,random.choice(['三五〇','四〇〇','二六〇','二〇〇']),34,fg,g)
 txt(265,695,'一 杯  特 価   ¥ 3 9 0',40,accent,g,1)
 txt(264,751,'高円寺北  三丁目    17:00 ～ 24:00',22,fg)
 save('menu'+str(i))
for i,(bg,fg,t) in enumerate([('#30639e','white','つめた～い  150円'),('#d42520','white','あったかい  140円'),('#102834',ivory,'高円寺北 三丁目'),('#172125','#9cf7a2','  販売中    ¥150 '),('#1d435a',ivory,'取り出し口   PUSH'),('#d72525',ivory,'止まれ'),('#09273e','#fcfafd','青 空 飲 料   A O Z O R A'),('#faede1',red,'消火器'),('#111518','#fcc575','中央線    東京'),('#095b50','white','高円寺駅   →  180m'),('#e8efdd','#296878','高円寺電器'),('#ce1b22','white','営業中'),('#172434','white','注 意    頭 上  3.8m')]):
 canvas(720,128,bg); txt(360,62,t,min(90,680/len(t)),fg,g,2); save('l'+str(i))
for i,(bg,fg,ac,t,eng) in enumerate([('#087a99','white','#ffde61','柚子','YUZU  •  SODA'),('#dd531c','#fff6db','#ffe54b','蜜柑','MIKAN  SPARK'),('#11243b','#e1eeff','#93dded','天然水','SODA  WATER'),('#a6203d','#fff5d4','#f9b2ae','白桃','WHITE  PEACH'),('#4a661e','#fff5cc','#d5ed6b','青林檎','GREEN  APPLE'),('#483e83','#fff5ea','#ecbafb','葡萄','GRAPE  FIZZ')]):
 canvas(1536,820,bg)
 for j in range(1100):
  x=random.randint(0,1535);y=random.randint(0,820)
  if abs(x-768)<212 and y<478:continue
  r=random.choice([1,2,3,5,9,12]);d.ellipse((x-r,y-r,x+r,y+r),outline=fg,width=1)
 for k in range(8):d.line([(x,round(565+17*k+65*math.sin(x*.007+1.8+k*.12))) for x in range(0,1536,3)],fill=ac,width=6)
 for x in [585,950]:
  y=544 if x>700 else 230
  d.ellipse((x-97,y-97,x+97,y+97),ac,fg,5)
  for angle in range(0,360,40):d.line((x,y,x+85*math.cos(math.radians(angle)),y+85*math.sin(math.radians(angle))),fg,3)
 txt(770,73,'A O Z O R A',42,fg,sans);vert(766,310,t,min(205,413/len(t)),fg,brush,4)
 txt(766,729,eng,41,fg,sans);txt(766,780,'国産果汁   •   炭酸飲料    350 ml',23,fg)
 for x in [281,1255]:
  d.rectangle((x-118,122,x+118,668),bg,fg,3)
  for j,t2 in enumerate(['栄養成分表示','エネルギー  44kcal','炭水化物      10g','たんぱく質       0g','果汁 10% 未満','開封後はすぐに','お飲みください。','製造所   東京都杉並区','青空飲料株式会社']):txt(x,159+j*37,t2,19,fg)
  d.rectangle((x-95,510,x+95,625),'white')
  for k in range(x-87,x+87,4):d.line((k,519,k,618),ink,random.randint(1,4))
  txt(x,645,'4  900015   162882',16,fg)
 save('can'+str(i))
canvas(360,960,'#154570')
d.rectangle((14,14,345,945),outline=ivory,width=4)
d.ellipse((75,64,285,274),'#f0a63a')
for i in range(4):d.arc((45,135+i*20,315,242+i*20),10,170,ivory,width=9)
vert(180,558,'青空飲料',118,ivory,g,2)
txt(180,866,'A O Z O R A',36,ivory,sans)
save('ao')
