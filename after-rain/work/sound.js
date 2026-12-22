let a,master,noise,muted=false,train,trainP,tracks,drops=0,clack=0,chime=0;
function at(x,y,z,ref=1.3){
 let p=a.createPanner();p.panningModel='HRTF';p.distanceModel='inverse';p.refDistance=ref;p.rolloffFactor=1.07;p.maxDistance=60;
 p.positionX.value=x;p.positionY.value=y;p.positionZ.value=z;p.connect(master);return p
}
function wave(freq,volume,dur,dest=master,delay=0,end=0,type='sine',q=.64){
 let t=a.currentTime+delay,s=type==='noise'?a.createBufferSource():a.createOscillator(),g=a.createGain();
 if(type==='noise'){
  s.buffer=noise;s.loop=true;
  let f=a.createBiquadFilter();f.type='bandpass';f.frequency.value=freq;f.Q.value=q;s.connect(f);f.connect(g);
  if(end&&dur)f.frequency.exponentialRampToValueAtTime(end,t+dur)
 }else{
  s.type=type;s.frequency.setValueAtTime(freq,t);if(end&&dur)s.frequency.exponentialRampToValueAtTime(end,t+dur);s.connect(g)
 }
 g.connect(dest);g.gain.setValueAtTime(.00001,t);g.gain.linearRampToValueAtTime(volume,t+(dur?Math.min(.009,.1*dur):.6));
 if(dur){g.gain.exponentialRampToValueAtTime(.00001,t+dur)}
 s.start(t,type==='noise'?Math.random()*4:0);if(dur)s.stop(t+dur+.02);return g;
}
const hiss=(f,v,t,p,d,e,q)=>wave(f,v,t,p,d,e,'noise',q);
function init(){
 if(a){if(a.state==='suspended')a.resume();return}
 a=new AudioContext();noise=a.createBuffer(2,a.sampleRate*5,a.sampleRate);
 for(let j=0;j<2;j++){const data=noise.getChannelData(j);for(let i=0;i<data.length;i++)data[i]=2*Math.random()-1}
 master=a.createGain();master.gain.value=.64;
 let limiter=a.createDynamicsCompressor();limiter.threshold.value=-13;limiter.ratio.value=5;
 master.connect(limiter);limiter.connect(a.destination);
 const impulse=a.createBuffer(2,a.sampleRate*1.43,a.sampleRate);
 for(let j=0;j<2;j++){let buf=impulse.getChannelData(j);for(let i=1100;i<buf.length;i++)buf[i]=(Math.random()-.5)*Math.exp(-6*i/buf.length)}
 let con=a.createConvolver(),send=a.createGain();con.buffer=impulse;send.gain.value=.28;master.connect(send);send.connect(con);con.connect(limiter);
 hiss(2340,.065,0);hiss(740,.072,0);hiss(162,.088,0);hiss(7900,.018,0);
 for(let y of [6,7.355]){
  let p=at(1.487,y,1.26);
  wave(50+y*.12,.063,0,p);wave(100+y*.16,.026,0,p);wave(252+y*.3,.009,0,p);
  hiss(460,.079,0,p);hiss(2700,.014,0,p)
 }
 for(let y of [-3.5,4.7,10.1,18.2,25.5])hiss(6600,.047,0,at(-1.66,y,1.4));
 trainP=at(0,19.9,5.88,4.9);train=a.createGain();train.gain.value=.01;train.connect(trainP);
 hiss(137,.63,0,train);hiss(624,.22,0,train);hiss(2931,.084,0,train);wave(80,.042,0,train);wave(558,.018,0,train);
 tracks=at(-1,19.4,5,5);wave(91.3,.019,0,tracks);hiss(211,.084,0,tracks);
}
function update(c,X,t){
 if(!a)return;
 let l=a.listener,dir=c.getWorldDirection(c.position.clone()),up=c.up.clone().applyQuaternion(c.quaternion);
 l.positionX.value=c.position.x;l.positionY.value=c.position.y;l.positionZ.value=c.position.z;
 l.forwardX.value=dir.x;l.forwardY.value=dir.y;l.forwardZ.value=dir.z;
 l.upX.value=up.x;l.upY.value=up.y;l.upZ.value=up.z;
 let U=X-37;
 trainP.positionX.value=U*.25;train.gain.setTargetAtTime(Math.max(.018,Math.min(1,1.84-Math.abs(U)/30)),a.currentTime,.092);
 if(t>=clack||clack>t+.6){
  clack=t+.318;
  if(Math.abs(U)<44){hiss(290,.52,.18,train);hiss(1650,.14,.09,train,.088);wave(143,.106,.16,train,0,62)}
 }
 if(t>=drops||drops>t+.6){
  drops=t+Math.random()*.23+.077;
  let p=at(c.position.x+Math.random()*4-2,c.position.y+Math.random()*6-3,Math.random()*.68);
  const f=1080+Math.random()*2500;
  wave(f,.012,.088,p,0,f*1.42);hiss(4400,.068,.091,p,.002);
 }
}
export const sound={init,update,
 mute(){if(a){muted=!muted;master.gain.setTargetAtTime(muted?0:.64,a.currentTime,.04)}},
 step(x,y,k){if(!a)return;let p=at(x+(k%2?.146:-.146),y+.07,.055);
 const f=92+27*Math.random();wave(f,.156,.182,p,0,42);hiss(204,.57,.242,p,0,74);hiss(1820,.113,.186,p,.018,561);hiss(5380,.13,.151,p,.066,1456);
 for(let i=0;i<6;i++)hiss(4700+Math.random()*1900,.091,.062,p,.043+Math.random()*.107)},
 pay(y){if(!a)return;let p=at(1.33,y,1.33);wave(1245,.081,.123,p,.048);wave(1660,.046,.146,p,.126);hiss(2468,.31,.13,p);hiss(289,.33,.31,p,.376);wave(103,.064,.68,p,.26,56)},
 clank(y,v){if(!a)return;let p=at(1.37,y,.298);wave(386,.092*v,.245,p,0,173);hiss(735,.46*v,.181,p);wave(1458,.028*v,.273,p,.01,984)},
 take(){if(a){hiss(764,.19,.36);wave(711,.034,.22,master,.051,254)}},
 open(){if(!a)return;
  wave(2461,.046,.176,master,.03,1529);hiss(5118,.252,.067);
  wave(1092,.184,.139,master,.227,285);hiss(2580,.55,.18,master,.222);hiss(6777,.42,.96,master,.24,3313);hiss(6800,.047,2.82,master,.56);
  for(let i=0;i<87;i++){let f=1370+Math.random()*6780;wave(f,.016,.056,master,.252+Math.random()**3*1.66,f*1.51)}
 }
}

