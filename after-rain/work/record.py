from test import *
import base64,wave
with sync_playwright() as pw:
 b,p=openpage(pw,1920,1080)
 try:
  if 'audio' not in sys.argv:
   print(p.evaluate("""async()=>{
    window.encoded=[];window.encoder=new VideoEncoder({output(c){let a=new Uint8Array(c.byteLength);c.copyTo(a);encoded.push(a)},error:console.error});
    const config={codec:'avc1.64002a',width:1920,height:1080,framerate:30,bitrate:21500000,latencyMode:'realtime',avc:{format:'annexb'}};
    const ok=await VideoEncoder.isConfigSupported(config);if(!ok.supported)return false;
    encoder.configure(config);probe.toggleTour();return true}"""))
   with open('tour.h264','wb') as file:
    for i in range(36):
     raw=p.evaluate("""async i=>{
       for(let j=0;j<30;j++){
        probe.step(1/60,false);probe.step(1/60,true);
        let n=30*i+j,f=new VideoFrame(document.querySelector('canvas'),{timestamp:Math.round(n*1000000/30),duration:33333});
        encoder.encode(f,{keyFrame:j===0&&i%2===0});f.close();
        if(encoder.encodeQueueSize>6)await new Promise(r=>encoder.addEventListener('dequeue',r,{once:true}));
       }
       await encoder.flush();let s='';for(let a of encoded){for(let j=0;j<a.length;j+=32768)s+=String.fromCharCode(...a.subarray(j,j+32768))}encoded.length=0;
       return btoa(s)}""",i)
     file.write(base64.b64decode(raw));print(i+1,file.tell(),flush=True)
   p.evaluate("encoder.close()")
   p.evaluate("probe.action('KeyR')")
  print('render audio',flush=True)
  raw=p.evaluate("""async()=>{
    const offline=new OfflineAudioContext(2,48000*36,48000);
    window.AudioContext=function(){return offline};
    document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyT',bubbles:true}));
    const waits=[];for(let i=1;i<1080;i++)waits.push(offline.suspend(i/30));
    let buf=offline.startRendering();
    for(let w of waits){await w;probe.step(1/30,false);await offline.resume()}
    let res=await buf;
    let a=res.getChannelData(0),b=res.getChannelData(1);
    const pcm=new Int16Array(a.length*2);for(let i=0;i<a.length;i++){pcm[2*i]=Math.min(1,Math.max(-1,a[i]))*32767;pcm[i*2+1]=Math.min(1,Math.max(-1,b[i]))*32767}
    let bytes=new Uint8Array(pcm.buffer);let s='';for(let i=0;i<bytes.length;i+=32768)s+=String.fromCharCode(...bytes.subarray(i,i+32768));return btoa(s);
  }""")
  with wave.open('tour.wav','wb') as wav:
   wav.setparams((2,2,48000,0,'NONE',''));wav.writeframes(base64.b64decode(raw))
  print('done')
 finally:b.close()
