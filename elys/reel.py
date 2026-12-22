import av
from pathlib import Path
from PIL import Image
dest=Path('../../outputs/V5')
p=dest/'Showcase.mp4'
with av.open(str(p),'w',options={'movflags':'+faststart'}) as vid:
 s=vid.add_stream('libx264',rate=30)
 s.width=1080;s.height=1350;s.pix_fmt='yuv420p';s.options={'crf':'15','preset':'fast'}
 for i in range(420):
  im=Image.open('reel/%d.jpg'%i).resize((1080,1350),Image.Resampling.LANCZOS)
  f=av.VideoFrame.from_image(im)
  f.pts=i
  for pkt in s.encode(f):vid.mux(pkt)
 for pkt in s.encode():vid.mux(pkt)
sheet=Image.new('RGB',(1440,600))
with av.open(str(p)) as vid:
 print(vid.duration,vid.streams.video[0].frames)
 shots=[0,48,75,92,119,165,191,240,290,329,345,419]
 for i,f in enumerate(vid.decode(video=0)):
  if i in shots:
   j=shots.index(i)
   sheet.paste(f.to_image().resize((240,300)),(240*(j%6),300*(j//6)))
 assert i==419
sheet.save('reel-check.jpg',quality=96)
board=Image.new('RGB',(3000,1840),'#29243c')
for i,k in enumerate([0,60,91,119,152]):
 board.paste(Image.open('reel/%d.jpg'%k).resize((596,745)),(i*601,0))
for i,k in enumerate([248,296,382]):
 board.paste(Image.open('reel/%d.jpg'%k).resize((996,1245)).crop((0,80,996,1170)),(i*1002,750))
board.save(dest/'Views.jpg',quality=96,subsampling=0)
