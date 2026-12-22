import av
from PIL import Image
import numpy as np
from pathlib import Path
dest=Path('../../outputs/V5')
out=dest/'Elys-05.mp4'
with av.open(str(out),'w',options={'movflags':'+faststart'}) as container:
 stream=container.add_stream('libx264',rate=60)
 stream.width=1920;stream.height=1440;stream.pix_fmt='yuv420p'
 stream.options={'crf':'15','preset':'fast'}
 for frame in range(180):
  im=Image.open(f'frames/{frame}.jpg')
  t=(frame/179);u=t*t*(3-2*t)
  w,h=im.size
  # gentle push in while the hand rises
  crop=1.07+.23*u
  x=w*(.471+.037*u);y=h*(.489-.079*u)
  box=(x-w*.5/crop,y-h*.5/crop,x+w*.5/crop,y+h*.5/crop)
  im=im.resize((1920,1440),Image.Resampling.LANCZOS,box=box)
  if frame==90:im.save(dest/'Elys-05.jpg',quality=96)
  f=av.VideoFrame.from_image(im)
  f.pts=frame
  for p in stream.encode(f):container.mux(p)
 for p in stream.encode():container.mux(p)
with av.open(str(out)) as a:
 st=a.streams.video[0]
 print(st.average_rate,st.duration*st.time_base,st.width,st.height)
 frames=list()
 for i,fr in enumerate(a.decode(video=0)):
  if i in [0,90,179]:frames.append(fr.to_image().resize((480,360)))
 assert i==179
 print('Verified',i+1)
 image=Image.new('RGB',(1440,360))
 for k,f in enumerate(frames):image.paste(f,(480*k,0))
 image.save('verify.jpg',quality=96)



