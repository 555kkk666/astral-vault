import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import simulate from './dynamics.cjs'
const $=s=>document.querySelector(s)
const R=new T.WebGLRenderer({antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'}),S=new T.Scene(),C=new T.OrthographicCamera(-1,1,1,-1,.01,10)
document.body.prepend(R.domElement)
const O=new OrbitControls(C,R.domElement)
O.minZoom=.4;O.maxZoom=12
let W,H,target,screen=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
let seed=42
function rand(){seed=(seed*16807)%2147483647;return seed/2147483647}
const bg=document.createElement('canvas');bg.width=1800;bg.height=1200
const ctx=bg.getContext('2d')
function fill(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
let grad=ctx.createLinearGradient(0,0,0,1200)
;['#121835','#334782','#927aaa','#f9aeab','#4b487a','#1a2245'].forEach((c,i)=>grad.addColorStop([0,.34,.52,.63,.74,1][i],c))
fill(0,0,1800,1200,grad)
function glow(x,y,r,c){
 let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,c.slice(0,7)+'00');fill(x-r,y-r,r*2,r*2,g)
}
glow(1200,260,550,'#bda7ff66');glow(240,740,470,'#ffaeaa66')
for(let j=0;j<2;j++){
 for(let x=-20;x<1800;){
  let w=30+rand()*110,y=570-rand()*192+j*115
  fill(x,y,w,1100-y,j?'#252449':'#595581')
  for(let xx=x+6;xx<x+w-10;xx+=17)for(let yy=y+9;yy<980;yy+=26)if(rand()<.32)fill(xx,yy,9,10,rand()>.5?'#ffc5a2':'#9eeaff')
  x+=w+4
 }
}
for(let x=0;x<1800;x+=356)fill(x,0,18,1200,'#151737aa')
fill(0,812,1800,30,'#232143')
fill(0,855,1800,352,'#282649')
ctx.filter='blur(17px)';ctx.drawImage(bg,0,0);ctx.filter='none'
for(let i=0;i<380;i++){
 let x=rand()*1800,y=475+rand()*460,r=3+rand()**4*36
 let c=['#fff5bd','#ffbbd5','#99e9ff','#cab3ff'][i%4]
 glow(x,y,r*2,c+'50')
 ctx.fillStyle=c+(rand()>.55?'48':'88');ctx.beginPath();ctx.arc(x,y,r*.6,0,7);ctx.fill()
}
for(let i=0;i<270;i++){
 let x=rand()*1800,y=rand()*1200,r=.45+rand()**6*3.8
 glow(x,y,r*4,'#b3dfff73');glow(x,y,r*1.6,'#fff8fffa')
 if(r>3.3){fill(x-.55,y-r*2,1.1,r*4,'#ffffffbb');fill(x-r*1.7,y-.55,r*3.4,1.1,'#ffffffb0')}
}
const tex=new T.CanvasTexture(bg)
let U={colorMap:{value:null},depthMap:{value:null},sky:{value:tex},px:{value:new T.Vector2()},zoom:{value:1},clock:{value:0},style:{value:1},studio:{value:0}}
let mat=new T.ShaderMaterial({uniforms:U,vertexShader:`
varying vec2 v;
void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`
varying vec2 v;
uniform sampler2D colorMap,depthMap,sky;
uniform vec2 px;
uniform float zoom,clock,style,studio;
float D(vec2 p){return texture2D(depthMap,p).x;}
void main(){
 float d=D(v);
 vec2 uv=(v-.5)*vec2(min(1.,px.y/px.x/1.5),min(1.,1.5*px.x/px.y))+.5;
 vec3 skyc=texture2D(sky,uv).rgb;
 skyc*=1.-.78*pow(length(v-.5),2.);
 float halo=exp(-3.9*dot(v-vec2(.57,.71),v-vec2(.57,.71)));
 skyc=skyc*vec3(.86,.94,1.02)+halo*vec3(.075,.028,.057);
 skyc=mix(skyc,vec3(.32,.289,.421)+halo*vec3(.34,.31,.315),studio);
 float fleck=0.;
 for(int j=0;j<2;j++){
  vec2 p=uv*vec2(18.,12.)+float(j)*.5+vec2(.042,-.121)*clock*(1.+float(j));
  vec2 id=floor(p);
  vec2 offset=fract(sin(vec2(dot(id,vec2(126.1,291.3)),dot(id,vec2(42.4,129.5))))*4375.12);
  vec2 local=fract(p)-.28-.44*offset;
  float flicker=.55+.44*sin(clock*2.7+offset.x*37.);
  fleck+=step(.67,offset.y)*flicker*(.47*exp(-dot(local,local)*1700.)+.16*exp(-dot(local,local)*220.));
 }
 skyc+=fleck*(1.-studio)*vec3(.82,.79,.98);

 vec3 col=texture2D(colorMap,v).rgb;
 vec2 step1=px*max(1.,.00116/px.y);
 float edge=0.,ao=0.;
 for(int i=0;i<8;i++){
 float a=float(i)*.785398;
 vec2 dir=vec2(cos(a),sin(a));
 float diff=d-D(v+dir*step1);
 edge+=smoothstep(.00055,.00185,diff);
 float blocker=d-D(v+dir*step1*9.+vec2(-3.2,5.4)*step1);
 ao+=.84*smoothstep(.0017,.0038,blocker)*(1.-smoothstep(.01,.024,blocker));
 float delta=d-D(v+dir*step1*4.);
 ao+=smoothstep(.00055,.0025,delta)*(1.-smoothstep(.009,.027,delta));
 }
 if(d>.9999){col=skyc;}else{
 float edgeLight=0.;
 for(int i=0;i<6;i++){
  vec2 r=step1*vec2(-.78,1.35)*float(i+1);
  edgeLight+=step(.99,D(v+r));
 }
 col+=edgeLight*vec3(.018,.014,.009);

 col*=vec3(1.)-vec3(.013,.018,.010)*ao;
 col=mix(col,vec3(.18,.094,.26),min(.455,edge*.145)*style);
 }
 gl_FragColor=vec4(col,1.);
}`})
screen.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
function resize(){
 let a=innerWidth/innerHeight;C.left=-a;C.right=a;C.updateProjectionMatrix()
 let k=window.capture?1.45:Math.min(devicePixelRatio*1.35,2,2100/Math.max(innerWidth,innerHeight))
 W=Math.round(innerWidth*k);H=Math.round(innerHeight*k);R.setSize(W,H,false)
 if(target)target.dispose()
 target=new T.WebGLRenderTarget(W,H,{depthTexture:new T.DepthTexture(W,H),minFilter:T.LinearFilter,magFilter:T.LinearFilter})
 U.px.value.set(1/W,1/H);U.colorMap.value=target.texture;U.depthMap.value=target.depthTexture;draw()
}
function draw(){
 if(!target)return
 R.setRenderTarget(target);R.render(S,C);R.setRenderTarget(null);R.render(screen,ortho)
}
window.onresize=resize;resize();O.addEventListener('change',draw)
window.view=(a=0,h=.89,z=.98,x=0)=>{endspin();O.target.set(x,h,0);C.position.set(x+4*Math.sin(a),h,4*Math.cos(a));C.zoom=z*Math.min(1,innerWidth/innerHeight*1.54);C.updateProjectionMatrix();O.update();draw()}
let firstStart=true,mixer,clip,action,time=0,playing=false,prev=0
let drivers,model,table=null
const cache=new Map(),v3=new T.Vector3(),quat=new T.Quaternion()
function mode(key){
 if(key!=='off'&&!cache.has(key))cache.set(key,simulate(model,Number(key)))
 table=cache.get(key)
}
function apply(t,validate=false){
 let frame=Math.min(179,t*60),f=Math.floor(frame),g=Math.min(179,f+1),a=frame-f,max=0
 for(let i=0;i<drivers.length;i++){
  const {bone,origin}=drivers[i]
  v3.copy(origin)
  if(table){
   const j=3*i,at=k=>table[f][j+k]*(1-a)+table[g][j+k]*a
   v3.set(at(0),at(2),-at(1)).applyQuaternion(bone.parent.getWorldQuaternion(quat).invert()).add(origin)
  }
  if(validate)max=Math.max(max,v3.distanceTo(bone.position))
  bone.position.copy(v3)
 }
 return max
}
$('#wind').onchange=()=>{mode($('#wind').value);seek(time);prev=performance.now()}
window.seek=t=>{time=Math.min(t,179/60);action.paused=false;mixer.setTime(Math.min(2.99999,time+1/60));apply(time);U.clock.value=time;$('#seek').value=Math.round(time*60);$('#frame').innerText=String(Math.round(time*60)+1).padStart(3,'0')+' / 180';draw()}
function animate(now){
 if(!playing)return
 let dt=(now-prev)*.001;prev=now
 seek(time+dt*Number($("#speed").value))
 if(time>2.969){seek(179/60);playing=false;$('#play').innerText='重播';return}
 requestAnimationFrame(animate)
}
function stop(){playing=false;$('#play').innerText='播放'}
$('#play').onclick=()=>{if(playing){stop();return}if(time>=2.968||firstStart)time=0;firstStart=false;playing=true;prev=performance.now();$('#play').innerText='暂停';requestAnimationFrame(animate)}
$('#seek').oninput=e=>{firstStart=false;stop();seek(+e.target.value/60)}
$('#studio').onclick=()=>{U.studio.value=1-U.studio.value;$('#studio').textContent=U.studio.value?'夜景':'影棚';draw()}
let spinning=false,last=0
function spin(now){
 if(!spinning)return
 O.autoRotate=true;O.autoRotateSpeed=3.2;O.update(Math.min(.08,(now-last)/1000));last=now;requestAnimationFrame(spin)
}
function endspin(){spinning=O.autoRotate=false;$('#spin').textContent='转台'}
$('#spin').onclick=()=>{if(spinning){endspin();return}spinning=true;$('#spin').textContent='停转';last=performance.now();requestAnimationFrame(spin)}
O.addEventListener('start',endspin)
$('#ink').onclick=()=>{U.style.value=1-U.style.value;draw()}
new GLTFLoader().parse(Uint8Array.from(atob($('#data').textContent),c=>c.charCodeAt(0)).buffer,'',g=>{
 S.add(g.scene);clip=g.animations[0];
 model=JSON.parse($('#physics').textContent)
 drivers=model.points.map(({name})=>{const bone=g.scene.getObjectByName(name);return {bone,origin:bone.position.clone()}})
 mode('1')
 mixer=new T.AnimationMixer(g.scene);action=mixer.clipAction(clip);action.clampWhenFinished=true;action.setLoop(T.LoopOnce,1);action.play()
 console.log('animation',clip.duration,clip.tracks.length)
 let err=0
 for(const f of [1,38,62,83,98,154,179]){mixer.setTime(f/60);err=Math.max(err,apply((f-1)/60,true))}
 console.log('physics match in m',err);window.bakeError=err
 
 g.scene.traverse(m=>{
 if(!m.isMesh)return
 m.frustumCulled=false
 const face=/Face|Palm|Digit|Ear|Legs/.test(m.name),eye=/Iris|Eyes|Lash|Lower|Lips|Brow/.test(m.name),silk=/Silk/.test(m.name),cloth=/Hoodie|Sleeve/.test(m.name),metal=/Drop|Horns|Jewels|Collar|Tail|Cord/.test(m.name),iris=/Iris/.test(m.name)
 m.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.78,side:T.DoubleSide})
 m.material.onBeforeCompile=sh=>{
 sh.vertexShader='varying vec3 restP;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nrestP=position;')
 sh.fragmentShader='varying vec3 restP;\n'+sh.fragmentShader
 sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
 vec3 N=normalize(normal);
 float light=dot(N,normalize(vec3(-.43,.64,.67)));
 float rim=pow(1.-max(N.z,0.),3.);
 float ramp=.56*smoothstep(-.09,.12,light)+.44*smoothstep(-.44,.6,light);
 vec3 c=pow(diffuseColor.rgb,vec3(.45455));
 vec3 shaded=c*mix(vec3(.76,.70,.87),vec3(.98,.957,1.),ramp)*(.94+.08*light);
 ${face?'shaded=mix(c*vec3(.94,.82,.88),c, .44+.55*smoothstep(-.44,.41,light));':''}
 ${eye?'shaded=c;':''}
 ${silk?'float gloss=pow(max(0.,dot(normalize(vec3(.18,.23,1.)),N)),10.);float band=exp(-pow(abs((restP.y-1.58+restP.x*restP.x*2.3+.009*N.x)/.018),2.));shaded=c*mix(vec3(.80,.759,.924),vec3(1.04,1.022,1.05),ramp)*(.981+.037*light)+.028*smoothstep(.675,.93,light)+gloss*band*.071;':''}
 ${cloth?'vec2 yarn=(restP.xy+restP.z*vec2(.48,.25))*vec2(2840.,3530.);float atten=1.-smoothstep(1.1,3.8,max(fwidth(yarn.x),fwidth(yarn.y)));float ribs=sin(yarn.x+1.08*sin(yarn.y))*.74+cos(yarn.y*1.16)*.27;float fleece=sin(yarn.x*.208+cos(yarn.y*.17))*sin(yarn.y*.263);shaded*=.964+.033*atten*ribs+.007*fleece;shaded+=vec3(.059,.045,.05)*pow(1.-max(.0,N.z),1.15)+.021*pow(max(.0,N.z),4.);':''}
 ${metal?'shaded+=vec3(1.,.95,.76)*.29*pow(max(.0,dot(N,normalize(vec3(-.38,.63,.76)))),18.)+.12*vec3(.65,.81,1.)*pow(max(0.,dot(N,normalize(vec3(.69,-.31,.62)))),11.);':''}
 ${iris?'shaded+=.055*vec3(.55,.74,1.)*pow(max(0.,dot(N,normalize(vec3(.25,.46,.89)))),16.);':''}
 ${silk?'shaded+=vec3(.11,.076,.046)*pow(max(0.,dot(N,normalize(vec3(-.75,.73,.035)))),4.)+vec3(.068,.112,.16)*pow(max(0.,dot(N,normalize(vec3(.82,.33,.02)))),6.);':''}
 shaded+=vec3(.48,.50,.95)*rim*${eye?'.03':'.27'};
 gl_FragColor=vec4(min(shaded,vec3(1.)),1.);
 return;
 `)
 }
 m.material.customProgramCacheKey=()=>''+face+eye+silk+cloth+metal+iris
 })
 view(0,1.312,1.63,.045);seek(1.52);window.ready=true
},console.error)





