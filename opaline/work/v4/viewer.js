import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
const $=id=>document.getElementById(id),q=s=>document.querySelector(s)
async function studio(){
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,12)
 const r=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'})
 const V=T.Vector3,canvas=r.domElement
 document.body.append(canvas)
 const ctrl=new OrbitControls(cam,canvas)
 ctrl.minPolarAngle=.46;ctrl.maxPolarAngle=2.04;ctrl.zoomToCursor=true
 ctrl.enableDamping=false;ctrl.zoomSpeed=1.3;ctrl.rotateSpeed=.65;ctrl.autoRotateSpeed=.9
 ctrl.minZoom=.68;ctrl.maxZoom=12;ctrl.screenSpacePanning=true
 const views=[
 ['全身',-11,3,0,12,478,1056,558],
 ['正面',0,0,0,0,478,1056,546],
 ['侧面',-90,0,0,64,478,1056,485],
 ['背面',180,0,0,27,478,1056,544],
 ['面容',-4,1,-4,-10,124,271,216],
 ['礼服',20,1,0,-31,326,379,348],
 ['编发',161,2,0,87,198,415,326],
 ['龙尾',151,3,-20,165,636,687,397],
 ['手部',-14,3,-170,-69,429,181,163],
 ['鞋履',-31,6,4,-14,866,250,223]]
 const reduceMotion=window.matchMedia('(prefers-reduced-motion:reduce)').matches
 let active=0,motion=null,dirty=true,loaded=false,auto=false,baseH=1
 let live=!reduceMotion,seconds=0,mixer=null,mood=0,faces=[],previousTick=-1
 function setLive(){
  $('idle').setAttribute('aria-pressed',String(live))
  $('idle').title=live?'暂停角色动作（A）':'播放角色动作（A）'
  $('idle').querySelector('span').textContent=live?'暂停':'播放'
  dirty=true
 }
 setLive()
 $('idle').onclick=()=>{live=!live;setLive()}
 let easing=1,from=[0,0,0],expression=[0,0,0]
 const moods=[null,[0,0,0],[1,0,.69],[1,1,.25]]
 const buttons=Array.from(document.querySelectorAll('#moods button'))
 buttons.forEach((b,i)=>{b.onclick=()=>{
   from=expression.slice()
   mood=i;easing=reduceMotion?1:0
   buttons.forEach((node,j)=>node.setAttribute('aria-pressed',String(j===i)))
   dirty=true
 }})
 function sampleClip(t,dt=0){
  if(!mixer)return
  mixer.setTime(t%15)
  if(!faces.length)return
  const names=['BlinkR','BlinkL','Smile']
  const natural=[0,0,0]
  for(const obj of faces)for(let j=0;j<3;j++){
   const id=obj.morphTargetDictionary[names[j]]
   if(id!==undefined)natural[j]=obj.morphTargetInfluences[id]
  }
  const target=moods[mood]||natural
  easing=Math.min(1,easing+dt/.203)
  const s=easing*easing*(3-2*easing)
  expression=target.map((q,j)=>q*s+from[j]*(1-s))
  for(const obj of faces)for(let j=0;j<3;j++){
   const id=obj.morphTargetDictionary[names[j]]
   if(id!==undefined)obj.morphTargetInfluences[id]=expression[j]
  }
 }
 function size(){
  const a=innerWidth/innerHeight,small=innerWidth<=800&&a<1
  r.setPixelRatio(Math.min(2,Math.sqrt(4450000/(innerWidth*innerHeight)),Math.max(1.75,devicePixelRatio)))
  r.setSize(innerWidth,innerHeight)
  baseH=.0018*(small?1286:1056)
  cam.left=-a*baseH/2;cam.right=-cam.left;cam.top=baseH/2;cam.bottom=-cam.top
  go(active,true)
 }
 function stop(){auto=false;ctrl.autoRotate=false;$('spin').setAttribute('aria-pressed','false')}
 function go(i,instant=false){
  stop()
  active=i
  document.body.classList.toggle('detail',i>=4)
  const [_,az,el,x,y,z,h,w]=views[i]
  const end=new V(x,960-z,-y).multiplyScalar(.0018)
  const offset=cam.position.clone().sub(ctrl.target),theta=Math.atan2(offset.x,offset.z)
  const d=az*Math.PI/180-theta
  const zoom=Math.min(1056/h,(cam.right-cam.left)/(.0018*w))
  motion={time:performance.now(),begin:ctrl.target.clone(),end,z0:cam.zoom,z1:zoom,theta,dt:Math.atan2(Math.sin(d),Math.cos(d)),el0:Math.asin(offset.y/(offset.length()||1)),el1:el*Math.PI/180}
  document.querySelectorAll('nav button').forEach((b,k)=>b.setAttribute('aria-pressed',i===k))
  if(instant||window.matchMedia('(prefers-reduced-motion:reduce)').matches)travel(1)
 }
 function travel(t){
  const s=t*t*(3-2*t),m=motion
  const a=m.theta+m.dt*s,b=m.el0*(1-s)+m.el1*s
  ctrl.target.lerpVectors(m.begin,m.end,s)
  cam.position.set(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(4).add(ctrl.target)
  cam.zoom=Math.exp(Math.log(m.z0)*(1-s)+Math.log(m.z1)*s)
  cam.updateProjectionMatrix();cam.lookAt(ctrl.target)
  if(t>=1)motion=null
  dirty=true
 }
 views.forEach(([label],i)=>{
  const b=document.createElement('button')
  b.innerText=label;b.onclick=()=>go(i)
  q('nav').append(b)
 })
 function spin(){auto=!auto;ctrl.autoRotate=auto;$('spin').setAttribute('aria-pressed',auto)}
 $('spin').onclick=spin
 $('day').onclick=()=>{$('day').setAttribute('aria-pressed',document.body.classList.toggle('day'))}
 $('full').onclick=async()=>{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else $('hide').click()}
 $('hide').onclick=$('unhide').onclick=()=>document.body.classList.toggle('clean')
 canvas.addEventListener('dblclick',()=>go(0))
 window.addEventListener('keydown',e=>{
 if(e.code==='KeyA')$('idle').click()
 if(e.code==='KeyE')buttons[(mood+1)%buttons.length].click()
 if(e.code==='KeyL')$('ink').click()
 if(e.code==='KeyH')$('hide').click()
 if(e.code==='Space'&&document.activeElement.tagName!=='BUTTON'){e.preventDefault();spin()}
 if(e.key==='Escape')document.body.classList.remove('clean')
 if(+e.key>0&&+e.key<=views.length)go(+e.key-1)
 if(e.key==='0')go(9)
 })
 ctrl.addEventListener('start',()=>{motion=null;stop();document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed','false'))})
 ctrl.addEventListener('change',()=>{dirty=true})
 window.addEventListener('resize',size)
 size()
 const code=$('embedded')
 const packed=Uint8Array.fromBase64?Uint8Array.fromBase64(code.textContent.trim()):decode(code.textContent.trim())
 function decode(s){const txt=atob(s),bin=new Uint8Array(txt.length);for(let i=0;i<bin.length;i++)bin[i]=txt.charCodeAt(i);return bin}
 code.remove()
 const buffer=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const vertexShader=`
 #include <morphtarget_pars_vertex>
 varying vec3 N;
 varying vec3 C;
 varying vec3 vp;
 varying vec2 tc;
 void main(){
 tc=uv;
 vec3 transformed=position;
 #include <morphtarget_vertex>
 vp=(modelViewMatrix*vec4(transformed,1.)).xyz;
 N=normalMatrix*normal;
 C=color.rgb;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(transformed,1.);
 }`
 const fragmentShader=`
 varying vec3 N;
 varying vec3 C;
 varying vec2 tc;
 varying vec3 vp;
 uniform float sharp,gloss,rim,flatness,metal;
 #ifdef JACQUARD
 uniform sampler2D fabric;
 uniform sampler2D thread;
 vec3 micro(vec3 n){
  vec3 dx=dFdx(vp),dy=dFdy(vp);
  vec2 a=dFdx(tc),b=dFdy(tc);
  vec3 v=cross(dy,n),w=cross(n,dx);
  vec3 U=v*a.x+w*b.x,V=v*a.y+w*b.y;
  float s=inversesqrt(max(1e-24,max(dot(U,U),dot(V,V))));
  vec3 h=texture2D(thread,tc).rgb*2.-1.;
  return normalize(n*h.z+.51*s*(h.x*U+h.y*V));
 }
 #endif
 float pos(float a){return clamp(a,0.,1.);}
 void main(){
 vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
 vec3 alb=C;
 #ifdef JACQUARD
 alb*=texture2D(fabric,tc).rgb;
 n=micro(n);
 #endif
 vec3 l=normalize(vec3(-.62,.93,.86)),v=vec3(0.,0.,1.);
 float d=dot(n,l);
 float soft=smoothstep(-.59,1.,d);
 vec3 base=vec3(.476,.429,.559)+vec3(.545,.562,.47)*soft+vec3(.10,.104,.126)*pos(-.33*n.y+.75*n.x);
 float edge=pow(pos(1.-abs(n.z)),2.45);
 float bloom=.74*pow(pos(dot(n,normalize(vec3(.78,.44,-.42)))),2.)+.51*pow(pos(dot(n,normalize(vec3(-.69,-.25,-.25)))),2.);
 float h=pow(pos(dot(n,normalize(l+v))),sharp);
 float h2=pow(pos(dot(n,normalize(vec3(.86,.42,.68)))),sharp*.71);
 vec3 b=alb*mix(base,vec3(1.06),flatness);
 b+=mix(vec3(1.,.91,.98),C,metal)*(h+h2*.72)*gloss;
 b+=(b*.71+vec3(.31,.275,.44))*rim*(bloom+.15*edge);
 b*=1.-.17*rim*edge;
 #ifdef TRESSES
 float band=exp(-pow(abs(n.y+.152*n.x-.35-.065*sin(n.x*6.))/.125,2.));
 b+=vec3(.122,.109,.124)*band*(.26+.74*soft)*pos(n.z);
 b*=.981-.148*edge;
 #endif
 #ifdef SHELL
 b+=.054*vec3(.92+.43*n.y,.79+.29*n.x,1.)*smoothstep(.14,.95,edge);
 #endif
 b+=metal*(.36*smoothstep(.86,.98,sin(n.y*12.+n.x*4.))-.13)*C;
 b=mix(b,1.-.1*exp(-10.*max(b-.9,vec3(0.))),step(.9,b));
 gl_FragColor=vec4(b,1.);
 #include <colorspace_fragment>
 }`
 const map={}
 new GLTFLoader().parse(buffer,'',g=>{
  let count=0
  g.scene.traverse(o=>{
   if(!o.isMesh)return
   count+=o.geometry.index.count/3
   if(o.morphTargetDictionary&&('BlinkR' in o.morphTargetDictionary||'Smile' in o.morphTargetDictionary))faces.push(o)
   const id=o.material.name
   if(!map[id]){
    const [sharp,gloss,rim,flatness,metal]=({ink:[40,0,0,1,0],skin:[24,.038,.59,.47,0],shine:[12,.16,0,1,0],eye:[53,.024,0,.94,0],pearl:[38,.26,.95,.1,.08],hair:[29,.139,.97,.16,0],horn:[37,.19,1,.01,.1],metal:[32,.74,1,.09,1],jewel:[42,.7,.97,.06,.62],wing:[29,.085,.57,.35,0]})[id]||[21,.095,.65,.16,0]
    const uniforms={},defines={}
    if(id==='brocade'){
     const m=o.material
     defines.JACQUARD=1
     m.map.anisotropy=m.normalMap.anisotropy=Math.min(8,r.capabilities.getMaxAnisotropy())
     uniforms.fabric={value:m.map}
     uniforms.thread={value:m.normalMap}
    }
    if(id==='hair')defines.TRESSES=1
    if(['wing','pearl','horn'].includes(id))defines.SHELL=1
    for(const [k,value] of Object.entries({sharp,gloss,rim,flatness,metal}))uniforms[k]={value}
    map[id]=new T.ShaderMaterial({vertexShader,fragmentShader,uniforms,defines,vertexColors:true,side:T.DoubleSide})
   }
   o.material=map[id]
  })
  mixer=new T.AnimationMixer(g.scene)
  mixer.clipAction(g.animations[0]).play()
  console.info('Idle',g.animations[0].duration,g.animations[0].tracks.length,faces.length)
  scene.add(g.scene);dirty=true;loaded=true
  console.info('Opaline',count)
 },err=>{$('status').textContent='模型读取失败，请重新打开完整的网页文件。';console.error(err)})
 // The line weight is measured in CSS pixels. Depth comparisons separate overlapping locks.
 let lines=false,rt,pass,quad
 const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
 $('ink').onclick=()=>{
  lines=!lines
  $('ink').setAttribute('aria-pressed',String(lines))
  dirty=true
 }
 function paint(){
  if(!lines){r.render(scene,cam);return}
  let w=canvas.width,h=canvas.height
  if(!rt){
   rt=new T.WebGLRenderTarget(w,h,{samples:Math.min(4,r.capabilities.maxSamples),depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType)})
   const mat=new T.ShaderMaterial({
    uniforms:{rgbImage:{value:rt.texture},zImage:{value:rt.depthTexture},stepUV:{value:new T.Vector2()},sensitivity:{value:1}},
    vertexShader:`
     varying vec2 tc;
     void main(){tc=uv;gl_Position=vec4(position.xy,0.,1.);}
    `,
    fragmentShader:`
     varying vec2 tc;
     uniform sampler2D rgbImage,zImage;
     uniform vec2 stepUV;
     uniform float sensitivity;
     float samplePair(vec2 off,float center){
      float p=texture2D(zImage,tc+off).r-center;
      float q=texture2D(zImage,tc-off).r-center;
      return smoothstep(.00034,.00255,(p+q)*sensitivity);
     }
     void main(){
      vec4 col=texture2D(rgbImage,tc);
      if(col.a<.001){gl_FragColor=vec4(0.);return;}
      float z=texture2D(zImage,tc).r;
      float dx=samplePair(vec2(stepUV.x,0.),z);
      float dy=samplePair(vec2(0.,stepUV.y),z);
      float d1=samplePair(stepUV*.737,z);
      float d2=samplePair(stepUV*vec2(-.737,.737),z);
      float edge=smoothstep(.1,3.35,dx+dy+d1+d2);
      vec3 color=col.rgb/col.a;
      vec3 highlight=.124*(vec3(1.)-color)*smoothstep(.27,.82,color.g)*vec3(1.,.86,.96);
      color+=highlight;
      color=mix(color,color*vec3(.21,.094,.25)+vec3(.028,.009,.038),.61*edge);
      gl_FragColor=vec4(color,col.a);
      #include <colorspace_fragment>
      gl_FragColor.rgb*=gl_FragColor.a;
     }
    `,
    depthTest:false,depthWrite:false,blending:T.NoBlending
   })
   quad=new T.Mesh(new T.PlaneGeometry(2,2),mat)
   quad.frustumCulled=false
   pass=new T.Scene();pass.add(quad)
  }
  if(w!==rt.width||h!==rt.height)rt.setSize(w,h)
  const u=quad.material.uniforms
  const weight=r.getPixelRatio()*(.571+.46*Math.min(cam.zoom/4,1))
  u.stepUV.value.set(weight/w,weight/h)
  u.sensitivity.value=Math.sqrt(Math.min(6,cam.zoom))
  r.setRenderTarget(rt);r.render(scene,cam);r.setRenderTarget(null)
  r.render(pass,ortho)
 }
 let last=performance.now()
 function draw(now){
  let dt=Math.min(.075,(now-last)/1000);last=now
  if(motion)travel(Math.min(1,Math.max(0,(now-motion.time)/670)))
  ctrl.update(dt)
  if(loaded&&(live||easing<1)&&!document.hidden){
   if(live)seconds=(seconds+dt)%15
   if(now-previousTick>31||easing<1)dirty=true
  }
  if(loaded&&dirty){
   previousTick=now;sampleClip(seconds,dt)
   dirty=false
   paint()
   const p=new V(0,0,.013).project(cam)
   const floor=$('floor').style
   floor.left=(.5+p.x*.5)*innerWidth+'px';floor.top=(.5-p.y*.5)*innerHeight+'px'
   floor.width=cam.zoom*innerHeight*.224+'px'
   floor.opacity=Math.min(1,Math.max(0,2-cam.zoom))
   $('status').hidden=true
  }
  requestAnimationFrame(draw)
 }
 requestAnimationFrame(draw)
}
window.addEventListener('DOMContentLoaded',async()=>{try{await studio()}catch(err){$('status').textContent='无法启动 3D 预览。请在启用硬件加速的 Chrome 或 Edge 中打开。';console.error(err)}})

