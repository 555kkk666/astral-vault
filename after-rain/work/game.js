import * as T from 'three';
import {vertexShader,fragmentShader,quadVS,glowFS,postFS} from './shaders.js';
import {sound} from './sound.js';
const {sin,cos,PI,atan2,hypot,exp,min,max,random,abs}=Math,clamp=(x,a,b)=>max(a,min(x,b)),mix=(a,b,f)=>a+(b-a)*f;
const V=(...a)=>new T.Vector3(...a),uni=value=>({value}),el=id=>document.getElementById(id);
const D=JSON.parse(el('meta').textContent),canvas=el('street'),renderer=new T.WebGLRenderer({canvas,powerPreference:'high-performance',antialias:false,alpha:false});
const scene=new T.Scene(),camera=new T.PerspectiveCamera(63,1,.024,100),mirror=camera.clone(),G={},M={},tex={},ready=[];
const c3=h=>new T.Color('#'+h);
const target=()=>new T.WebGLRenderTarget(32,32,{type:T.HalfFloatType});
const screen=target(),refl=target(),blur1=target(),blur2=target(),atlas=target();
screen.samples=4;
screen.depthTexture=new T.DepthTexture(32,32,T.UnsignedIntType);
refl.texture.generateMipmaps=true;refl.texture.minFilter=T.LinearMipMapLinearFilter;
const res=new T.Vector2(),shadowIds=[1,3,4,5,6,7,20,21,22,23,26,35,36,44,45,46];
const LP=[],LC=[];
for(let [i,[x,y,z,h,w,r]] of D.lights.entries()){
 const c=c3(h).multiplyScalar(w*.0305);
 LP.push(new T.Vector4(x,y,z,r));LC.push(new T.Vector4(c.r,c.g,c.b,shadowIds.indexOf(i)));
}
let common={tm:uni(0),resolution:uni(res),lp:uni(LP),lc:uni(LC),reflection:uni(refl.texture),depthAtlas:uni(atlas.texture),lit:uni(1)};
const defaultMap=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);defaultMap.needsUpdate=true;
function makeMaterial(name,p,kind=0){
 return new T.ShaderMaterial({vertexShader,fragmentShader,side:T.DoubleSide,uniforms:{...common,
  tint:uni(c3(p.c)),albedo:uni(tex[p.img]||defaultMap),normalTex:uni(tex[p.nor]||defaultMap),surface:uni(tex[p.rm]||defaultMap),
  rough:uni(p.r),metal:uni(p.m),emission:uni(p.e),textured:uni(!!p.img),mapped:uni(!!p.nor),focus:uni(0),kind:uni(kind)}});
}
const heldGroup=new T.Group(),handLabel=[],dropLabel=[],buttons=[],prototypes=new Set(['Inspection','Ring pull','Open','Seal','Dispensed']);
let road,train,head;
async function build(){
 let loader=new T.TextureLoader();
 for(const [key,str] of Object.entries(JSON.parse(el('images').textContent))){
  ready.push(new Promise((resolve,reject)=>{
   const t=tex[key]=loader.load(str,resolve,undefined,reject);
   t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=key.includes('asphalt')?8:4;
  }));
 }
 el('images').remove();
 const gz=Uint8Array.from(atob(el('geometry').textContent.trim()),x=>x.charCodeAt(0));
 el('geometry').remove();
 const bytes=await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 await Promise.all(ready);
 for(let [name,p] of Object.entries(D.materials))M[name]=makeMaterial(name,p,name==='road'?1:['Kuro','Fur'].includes(name)?2:0);
 for(let [name,[p,a]] of Object.entries(D.groups)){
  let g=G[name]=new T.Group();g.position.fromArray(p);g.rotation.z=a;g.name=name;
  if(!name.startsWith('PH '))scene.add(g);
  if(prototypes.has(name))g.visible=false;
 }
 let offset=0;
 for(const [g,m,n,count] of D.meshes){
  const geo=new T.BufferGeometry(),data=new T.InterleavedBuffer(new Float32Array(bytes,offset,n*5),5);offset+=20*n;
  geo.setAttribute('position',new T.InterleavedBufferAttribute(data,3,0));
  geo.setAttribute('uv',new T.InterleavedBufferAttribute(data,2,3));
  geo.setIndex(new T.BufferAttribute(new Uint32Array(bytes,offset,count),1));offset+=count*4;
  geo.computeVertexNormals();geo.computeBoundingSphere();
  const mesh=new T.Mesh(geo,M[m]);mesh.name=m;G[g].add(mesh);
  if(m==='road')road=mesh;
  if(prototypes.has(g)){
   mesh.material=makeMaterial(m,D.materials[m],m==='beads'?4:3);
   if(m==='can0')(g==='Inspection'?handLabel:dropLabel).push(mesh.material);
  }
  if(g.startsWith('Button ')||g.startsWith('Annex ')){
   const i=Number(g.split(' ')[1])+(g.startsWith('Annex')?30:0);
   buttons[i]=mesh;mesh.material=makeMaterial(m,D.materials[m]);
  }
 }
 for(const [name,p,a,s] of D.instances){
  let g=G[name].clone();g.position.fromArray(p);g.rotation.z=a;g.scale.setScalar(s);scene.add(g);
 }
 for(let key of ['Inspection','Open','Seal','Ring pull']){
  G[key].visible=key!=='Open';heldGroup.add(G[key]);
 }
 scene.add(heldGroup);heldGroup.visible=false;
 G['Ring pull'].position.z=.0618;
 G['Ring pull'].children.forEach(m=>m.position.z=-.0618);
 head=G.Head;train=G['Chuo line'];
 scene.updateMatrixWorld(true);
}
function shadows(){
 atlas.setSize(1536,4096);atlas.texture.minFilter=atlas.texture.magFilter=T.NearestFilter;
 let c=new T.PerspectiveCamera(90,1,.064,10);
 const depth=new T.ShaderMaterial({side:T.DoubleSide,vertexShader,fragmentShader:'varying vec3 P; void main(){ gl_FragColor=vec4(length(P-cameraPosition),0.,0.,1.);}'});
 train.visible=false;scene.overrideMaterial=depth;renderer.autoClear=false;renderer.setRenderTarget(atlas);renderer.setClearColor(new T.Color(12,0,0));renderer.clear();
 for(let [k,i] of shadowIds.entries()){
  let p=LP[i];c.position.set(p.x,p.y,p.z);
  for(let f=0;f<6;f++){
   let dir=V();dir.setComponent(f>>1,f%2?-1:1);c.up.set(0,f>3?1:0,f>3?0:1);c.lookAt(dir.add(c.position));
   atlas.viewport.set(256*f,256*k,256,256);renderer.setRenderTarget(atlas);renderer.render(scene,c);
  }
 }
 scene.overrideMaterial=null;renderer.autoClear=true;renderer.setRenderTarget(null);train.visible=true;depth.dispose();renderer.setClearColor(new T.Color(.027,.058,.102));
}
const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1);
function filter(fragmentShader,uniforms){
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:quadVS,fragmentShader,uniforms,depthTest:false,depthWrite:false}));quad.frustumCulled=false;return quad;
}
let dx=new T.Vector2(),dy=new T.Vector2();
let blurX=filter(glowFS,{frame:uni(screen.texture),dir:uni(dx),first:uni(1)}),blurY=filter(glowFS,{frame:uni(blur1.texture),dir:uni(dy),first:uni(0)});
let post=filter(postFS,{tm:common.tm,resolution:uni(res),frame:uni(screen.texture),glow:uni(blur2.texture),zbuf:uni(screen.depthTexture),inspect:uni(0),focusD:uni(.24)});
let quality=1;
function resize(){
 let ratio=min(devicePixelRatio,1920/innerWidth,1216/innerHeight)*quality;
 let w=Math.round(innerWidth*ratio),h=Math.round(innerHeight*ratio);
 res.set(w,h);camera.aspect=mirror.aspect=w/h;camera.updateProjectionMatrix();mirror.updateProjectionMatrix();
 renderer.setSize(w,h,false);screen.setSize(w,h);refl.setSize(Math.floor(.56*w),Math.floor(.56*h));
 blur1.setSize(w>>2,h>>2);blur2.setSize(w>>2,h>>2);
 dx.set(5/w,0);dy.set(0,5/h);
}
function pass(dest,obj,cam=ortho){renderer.setRenderTarget(dest);renderer.render(obj,cam)}
function draw(){
 const held=heldGroup.visible;
 if(held!==screen.texture.generateMipmaps){
  screen.texture.generateMipmaps=held;screen.texture.minFilter=held?T.LinearMipMapLinearFilter:T.LinearFilter;screen.dispose();
 }
 // Disconnect the mirror sampler while writing its own mip chain.
 common.reflection.value=defaultMap;
 mirror.position.copy(camera.position);mirror.position.z*=-1;
 mirror.rotation.set(PI-camera.rotation.x,0,camera.rotation.z,'ZXY');mirror.fov=camera.fov;mirror.updateProjectionMatrix();
 road.visible=heldGroup.visible=rain.visible=spray.visible=false;
 pass(refl,scene,mirror);
 common.reflection.value=refl.texture;road.visible=rain.visible=spray.visible=true;heldGroup.visible=held;
 pass(screen,scene,camera);pass(blur1,blurX);pass(blur2,blurY);pass(null,post);
}
const rainGeo=new T.BufferGeometry(),rainData=new Float32Array(6*1700);
for(let i=0;i<rainData.length;i+=6){
 let x=random()*4.4-2.2,y=random()*24-12,z=random()*7.5,l=.012+random()*.067;
 rainData.set([x,y,z,x+.08*l,y,z+l],i);
}
rainGeo.setAttribute('position',new T.BufferAttribute(rainData,3));
let rain=new T.LineSegments(rainGeo,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{t:common.tm},
 vertexShader:`uniform float t;varying float k;void main(){vec3 v=position;v.y=mod(v.y+12.-cameraPosition.y,24.)-12.+cameraPosition.y;v.z=mod(v.z-t*5.94,7.5);v.x+=.018*v.z;k=.15*smoothstep(0.,.15,v.z)*smoothstep(.28,1.1,distance(v,cameraPosition));if(v.y>17.&&v.y<23.)k=0.;gl_Position=projectionMatrix*viewMatrix*vec4(v,1.);}`,
 fragmentShader:'varying float k; void main(){gl_FragColor=vec4(.53,.7,.85,k);}'}));
rain.frustumCulled=false;
const spray=new T.InstancedMesh(new T.IcosahedronGeometry(.00072,1),new T.MeshBasicMaterial({color:0xd6eeff,transparent:true,opacity:.71}),210);
spray.frustumCulled=false;spray.count=0;
const particles=[],tmp=new T.Object3D();
function bubble(dt){
 let count=0;
 for(let j=particles.length-1;j>=0;j--){
  let b=particles[j];b.v.z-=dt*9.81;b.p.addScaledVector(b.v,dt);b.life-=dt;
  if(b.life<=0||b.p.z<camera.position.z-.62){particles.splice(j,1);continue}
  tmp.position.copy(b.p);tmp.scale.setScalar(b.s*min(1,b.life*13));tmp.updateMatrix();spray.setMatrixAt(count++,tmp.matrix);
 }
 spray.count=count;spray.instanceMatrix.needsUpdate=true;
}

const keyboard=new Set();
let mode='walk',x=.19,y=-3.59,height=1.572,yaw=.036,pitch=-.025,wantYaw=yaw,wantPitch=pitch,phase=0,bob=0,velX=0,velY=0;
let clock=0,lastStep=0,stepNo=0,select=-1,chosen=0,machine=0,flavor=0,startTime=0,canYaw=0,canPitch=.28,canRoll=0,canZoom=.225,opened=-100,dropZ=0,dropV=0,dropX=0,glide=0;
let clickStart=null,locked=false,loaded=false,flatLook=false,isTour=false,tourTime=0,lastTrain=0;
const TAU=PI*2,now=()=>clock-startTime,wrap=a=>a-TAU*Math.floor((a+PI)/TAU),ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
D.colliders.push([1.226,5.32,2.42,8.03]);
const C=V(-1.292,2.405,.41);
function state(s){mode=s;startTime=clock}
function faceTarget(X,Y,Z){
 wantYaw=yaw+wrap(atan2(x-X,Y-y)-yaw);
 wantPitch=atan2(Z-height,hypot(X-x,Y-y));
}
function targetButton(){
 if(mode!=='walk'||x<-.61||y<4.53||y>8.83)return -1;
 let k=-1,err=.104;
 const d=V(-sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch));
 if(d.x<.12)return -1;
 let u=(1.36-x)/d.x;
 if(u>2.09||u<.04)return -1;
 for(let i=0;i<60;i++){
  let z=1.588-.277*Math.floor((i%30)/10),Y=(i<30?6:7.355)-(i%10-4.5)*.111;
  let e=hypot(y+d.y*u-Y,(height+d.z*u-z-.04)*.64);
  if(e<err){err=e;k=i}
 }
 return k;
}
function pointTo(i){
 select=i;machine=i<30?6:7.355;
 faceTarget(1.365,machine-(i%10-4.5)*.111,1.645-.277*Math.floor((i%30)/10));
}
function choose(i){
 chosen=i;machine=i<30?6:7.355;
 flavor=(Math.floor((i%10)/2)+Math.floor((i%30)/10)*2)%6;
 for(const mat of [...handLabel,...dropLabel])mat.uniforms.albedo.value=M['can'+flavor].uniforms.albedo.value;
 pointTo(i);state('push');sound.pay(machine);
}
function interact(){
 if(isTour)return;
 if(mode==='walk'){
  const id=targetButton();
  if(id>=0){choose(id);return}
  if(hypot(x-1.33,clamp(y,5.43,7.92)-y)<1.95){
   pointTo(y<6.677?4:34);return;
  }
  if(hypot(x-C.x,y-C.y)<2.3){faceTarget(C.x,C.y,.32);flatLook=true;return}
 }
 if(mode==='tray'){
  state('lift');heldGroup.visible=true;G.Dispensed.visible=false;
  canPitch=.29;canRoll=-.066;canYaw=0;opened=-100;canZoom=.225;
  G.Open.visible=false;G.Seal.visible=true;G['Ring pull'].rotation.x=0;
  sound.take();
 }else if(mode==='inspect'){
  state('pop');opened=clock+.24;sound.open();
 }
}
function release(){
 G.Dispensed.visible=heldGroup.visible=false;particles.length=0;
 if(mode!=='walk'){wantPitch=-.133;state('walk')}
 flatLook=false;select=-1;
}
function returnHome(){
 release();x=.19;y=-3.59;height=1.572;wantYaw=yaw=.036;wantPitch=pitch=-.025;velX=velY=phase=0;stepNo=0;clock=0;lastTrain=0;
}
function vending(dt){
 let age=now(),t=clock-opened;
 if(mode==='walk')select=targetButton();
 for(let i=0;i<buttons.length;i++){
  let b=buttons[i];b.material.uniforms.focus.value=(i===select&&(mode==='walk'||mode==='push'))?.8+sin(clock*6)*.17:0;
  b.position.x=mode==='push'&&chosen===i?.009*max(0,sin(PI*clamp(age/.29,0,1))):0;
 }
 if(mode==='push'){
  if(age>.33&&!isTour)faceTarget(1.417,machine+.112,.343);
  if(age>.71){
   state('drop');age=0;dropZ=.452;dropV=-.25;dropX=1.473;glide=.32;
   G.Dispensed.visible=true;
  }
 }
 if(mode==='drop'){
  let h=dt/5;
  for(let i=0;i<5;i++){
   dropV-=9.81*h;dropZ+=dropV*h;
   if(dropZ<.296){
    if(dropV<-.24)sound.clank(machine,-dropV);
    dropV*=-.31;dropZ=.296;
   }
   dropX-=glide*h;glide*=1-3.8*h;
   if(dropX<1.402){dropX=1.402;glide*=-.32}
  }
  G.Dispensed.position.set(dropX,machine+.112,dropZ);G.Dispensed.rotation.set(PI/2,0,1.6+min(age,.4)*5.1,'XYZ');
  if(age>.69)state('tray');
 }
 if(mode==='lift'){
  if(!isTour)wantPitch=mix(-.79,-.147,ease(age/.59));
  if(age>.72)state('inspect')
 }
 if(mode==='pop'){
  canPitch=mix(canPitch,.667,min(1,dt*8));canYaw=mix(wrap(canYaw),0,min(1,dt*10));
  if(t>0&&!G.Open.visible){
   G.Open.visible=true;G.Seal.visible=false;
   for(let i=0;i<145;i++){
    let a=TAU*random(),s=.11+random()*.45;
    particles.push({p:heldGroup.localToWorld(V(0,-.011,.061)),v:V(s*cos(a),s*sin(a),.36+random()*1.09),s:.35+random()*.94,life:.11+.24*random()})
   }
  }
  G['Ring pull'].rotation.x=.94*ease(age/.24)-.73*ease(t/.5);
  if(t>1.05)state('opened')
 }
 if(heldGroup.visible){
  if(mode==='inspect'||mode==='opened'){
   canYaw+=((keyboard.has('KeyA')?1:0)-(keyboard.has('KeyD')?1:0))*dt*2;
   canPitch=clamp(canPitch+((keyboard.has('KeyW')?1:0)-(keyboard.has('KeyS')?1:0))*dt*1.64,-1.6,1.6);
  }
  let v=mode==='lift'?ease(age/.7):1;
  let dest=V(.006+sin(clock*1.7)*.0016,-.006+sin(clock*1.31)*.0019,-canZoom).applyQuaternion(camera.quaternion).add(camera.position);
  heldGroup.position.copy(G.Dispensed.position).lerp(dest,v);heldGroup.position.x-=.15*sin(v*PI);
  heldGroup.quaternion.copy(camera.quaternion).multiply(new T.Quaternion().setFromEuler(new T.Euler(canPitch-PI/2,canRoll,canYaw,'XYZ')));
  if(v<1)heldGroup.quaternion.slerp(G.Dispensed.quaternion,1-v);
 }
 let u=post.material.uniforms;
 u.focusD.value=canZoom;u.inspect.value=mix(u.inspect.value,heldGroup.visible?(mode==='lift'?ease(age/.7):1):0,1-exp(-9*dt));
 bubble(dt);
}
function move(dx,dy){
 const c=height<1?.212:.216;
 x=clamp(x+dx,-2.05,2.05);y=clamp(y+dy,-7.7,32.02);
 for(let j=0;j<3;j++)for(let [u,v,X,Y] of D.colliders){
  let a=x-clamp(x,u,X),b=y-clamp(y,v,Y),l=hypot(a,b);
  if(l<c&&l>.0001){x+=a*(c/l-1);y+=b*(c/l-1)}
 }
}
const tourKeys=[
 [0,.19,-3.59,1.57,0,7,1.68],[2,.22,-2,1.59,1.69,.72,1.91],
 [4,-.21,.54,1.55,-1.19,2.62,.73],[5.83,-.74,1.54,.77,-1.31,2.42,.287],
 [8.73,-.73,1.64,.63,-1.29,2.41,.275],[10.12,-.29,2.05,1.35,-1.36,3.34,1.41],
 [12.63,.09,4.97,1.578,1.48,6.34,1.15],[14.48,.55,6.04,1.527,1.36,6.05,1.524],
 [15.27,.57,6.04,1.54,1.365,6.497,1.645],
 [16.59,.57,6.04,1.18,1.426,6.112,.323],[17.62,.57,6.04,1.18,1.426,6.112,.323],
 [18.44,.57,6.04,1.563,1.39,6.117,1.44],[24.6,.57,6.04,1.563,1.39,6.117,1.44],
 [26.12,.14,6.57,1.57,-.25,11.7,1.46],[30,.09,12.32,1.604,.3,19.95,5.744],
 [33,.03,15.31,1.56,.27,20,5.61],[36,.03,16.49,1.56,0,22,1.56]
];
function tour(dt){
 let t=tourTime+=dt;
 if(t>=36){isTour=false;return}
 let j=tourKeys.findIndex(a=>a[0]>t),a=tourKeys[j-1],b=tourKeys[j],s=(t-a[0])/(b[0]-a[0]);
 const vals=a.map((f,i)=>{
  let m=tourKeys[max(0,j-2)],n=tourKeys[min(tourKeys.length-1,j+1)];
  let u=(b[i]-m[i])*(b[0]-a[0])/(b[0]-m[0]),v=(n[i]-a[i])*(b[0]-a[0])/(n[0]-a[0]);
  if((b[i]-a[i])*(a[i]-m[i])<=0)u=0;
  if((b[i]-a[i])*(n[i]-b[i])<=0)v=0;
  if(b[i]===a[i])u=v=0;
  return mix(f,b[i],ease(s))+s*(1-s)*((1-s)*u-s*v);
 });
 [,x,y,height]=vals;faceTarget(...vals.slice(4));
 if(t>15.34&&t<15.7&&mode==='walk')choose(0);
 if((t>17.51&&mode==='tray')||(t>21.68&&mode==='inspect')){
  isTour=false;interact();isTour=true;
 }
 if(mode==='inspect'){canYaw=-TAU*ease((t-18.79)/2.51);canPitch=.263+.23*sin((t-18.29)*1.67);canZoom=.197}
 if(t>24.52&&mode==='opened')release()
}
const isDown=k=>+keyboard.has(k);
function update(dt){
 clock+=dt;common.tm.value=clock;
 let ox=x,oy=y;
 if(isTour)tour(dt);
 else{
  let f=isDown('KeyW')-isDown('KeyS'),r=isDown('KeyD')-isDown('KeyA'),walk=mode==='walk';
  let crouch=flatLook||isDown('KeyC')||isDown('ControlLeft');
  if(walk&&(f||r))flatLook=false;
  let speed=walk?(crouch?.78:isDown('ShiftLeft')?2.6:1.52)/max(1,hypot(r,f)):0;
  let k=1-exp(-10*dt);
  velX=mix(velX,speed*(r*cos(yaw)-f*sin(yaw)),k);velY=mix(velY,speed*(f*cos(yaw)+r*sin(yaw)),k);
  move(velX*dt,velY*dt);
  height=mix(height,mode==='drop'||mode==='tray'?1.151:crouch?.641:1.57,1-exp(-5*dt));
  if(flatLook)faceTarget(C.x,C.y,.322);
  if(mode==='tray'||mode==='drop')faceTarget(1.42,machine+.112,.31);
  if(mode==='walk'){
   wantYaw+=(isDown('ArrowLeft')-isDown('ArrowRight'))*dt*1.574;
   wantPitch=clamp(wantPitch+(isDown('ArrowUp')-isDown('ArrowDown'))*dt*1.29,-1.49,1.49);
  }
 }
 let moved=hypot(x-ox,y-oy);
 phase+=min(moved,.109)*PI/.734;bob=mix(bob,min(1,moved/max(.001,dt)/1.34),1-exp(-9*dt));
 if(Math.floor(phase/PI)>stepNo){stepNo=Math.floor(phase/PI);sound.step(x,y,stepNo)}
 const inertia=1-exp(-(isTour?7:mode==='walk'?22:6.5)*dt);
 yaw+=wrap(wantYaw-yaw)*inertia;pitch=mix(pitch,wantPitch,inertia);
 let roll=sin(phase)*bob*.008;
 camera.position.set(x+.022*cos(yaw)*sin(phase)*bob,y+.022*sin(yaw)*sin(phase)*bob,height+.023*cos(2*phase)*bob+.005*sin(clock*1.59));
 camera.rotation.set(PI/2+pitch+roll*.43,roll,yaw,'ZXY');
 let nearCat=hypot(x-C.x,y-C.y);
 let fov=heldGroup.visible?46:nearCat<1.53&&height<1.18?43:mode==='tray'||mode==='drop'?46:isDown('KeyZ')?34:61;
 camera.fov=mix(camera.fov,fov,1-exp(-6*dt));camera.updateProjectionMatrix();
 let target=nearCat<3.09?clamp(atan2(x-C.x,C.y-y),-.22,2.62):1.79+.078*sin(clock*1.15);
 head.rotation.order='ZXY';head.rotation.z=mix(head.rotation.z,target,1-exp(-4.9*dt));
 head.rotation.x=mix(head.rotation.x,nearCat<3.09?-min(.97,atan2(height-C.z,nearCat)):-.049,1-exp(-4.25*dt));
 head.rotation.y=.04*sin(clock*1.83);head.position.z=C.z+.0027*sin(clock*3.206);
 train.position.x=((clock+1.59)%14.4)*10.8-22;
 let flick=(clock%9.72);
 common.lit.value=.992+.008*sin(clock*67)-(flick>4.06&&flick<4.34?.156*max(0,sin(clock*56)):0);
 vending(dt);sound.update(camera,train.position.x,clock);
}
function wheel(dir){
 if(heldGroup.visible){canZoom=clamp(canZoom+dir*.016,.16,.36);return}
 if(mode==='walk'&&hypot(x-1.33,clamp(y,5.43,7.92)-y)<2.08){
  let base=(select===-1?y<6.677?0:30:select<30?0:30);
  pointTo(base+(((select<0?4:select%30)+dir+30)%30));
 }
}
function toggleTour(){isTour=!isTour;if(isTour){returnHome();tourTime=0}}
function action(code){
 if(code==='KeyT'){toggleTour();return}
 if(code==='KeyR'){isTour=false;returnHome();return}
 if(code==='KeyM'){sound.mute();return}
 if(code==='KeyQ'){isTour=false;release();return}
 if(isTour)return;
 if(code==='KeyE'||code==='Space'||code==='Enter')interact();
 if(code==='KeyF')document.fullscreenElement?document.exitFullscreen():canvas.requestFullscreen().catch(()=>{});
 if(code==='KeyP'){quality=quality===1?.71:1;resize()}
 if(/^Digit[1-6]$/.test(code)&&mode==='walk'&&hypot(x-1.33,clamp(y,5.43,7.92)-y)<1.93){
  const i=+code[5]-1;pointTo((y<6.677?0:30)+(i<5?i*2:16));
 }
}
function start(){
 sound.init();if(!locked)canvas.requestPointerLock()?.catch(()=>{});
}
function attach(){
 window.addEventListener('keydown',e=>{
  if(!loaded)return;
  keyboard.add(e.code);if(e.code==='Space'||e.code.startsWith('Arrow'))e.preventDefault();
  if(!e.repeat){sound.init();action(e.code)}
 });
 window.addEventListener('keyup',e=>keyboard.delete(e.code));
 window.addEventListener('blur',()=>{keyboard.clear();clickStart=null});
 document.addEventListener('pointerlockchange',()=>{locked=!!document.pointerLockElement;clickStart=null});
 canvas.addEventListener('contextmenu',e=>e.preventDefault());
 canvas.addEventListener('mousedown',e=>{
  if(!loaded)return;
  if(!locked){start();return}
  if(e.button===2){action('KeyQ');return}
  if(e.button===0)clickStart=0;
 });
 window.addEventListener('mouseup',e=>{
  if(e.button===0&&clickStart!==null&&clickStart<6)interact();
  clickStart=null;
 });
 window.addEventListener('mousemove',e=>{
  if(!locked||isTour)return;
  let a=e.movementX,b=e.movementY;
  if(clickStart!==null)clickStart+=abs(a)+abs(b);
  if(mode==='inspect'||mode==='opened'){
   if(clickStart!==null){canYaw+=a*.012;canPitch=clamp(canPitch+b*.011,-1.63,1.63)}
  }else if(mode==='walk'){
   if(abs(a)+abs(b)>1)flatLook=false;
   wantYaw-=a*.00205;wantPitch=clamp(wantPitch-b*.00205,-1.49,1.49)
  }
 });
 canvas.addEventListener('wheel',e=>{if(!isTour)wheel(Math.sign(e.deltaY))},{passive:true});
 window.addEventListener('resize',resize);
}
let prev=0;
function loop(ms){
 let dt=prev?clamp((ms-prev)/1000,.0001,.065):1/60;prev=ms;
 if(!document.hidden){update(dt);draw()}
 requestAnimationFrame(loop);
}
async function main(){
 await build();resize();shadows();scene.add(rain,spray);attach();
 update(.001);draw();loaded=true;el('loading').remove();document.title='After Rain • 高円寺';
 /* TEST_HOOK */
 requestAnimationFrame(loop);
}
main().catch(e=>{console.error(e);el('loading').textContent='Unable to start. Open in Chrome or Edge with hardware acceleration enabled.'});
