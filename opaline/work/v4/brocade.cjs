const {chromium}=require('playwright-core'),fs=require('fs')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage()
 const textures=await page.evaluate(()=>{
   const N=1024,S=512, create=()=>{const c=document.createElement('canvas');c.width=N;c.height=N;return c.getContext('2d',{willReadFrequently:true})}
   let g=create()
   g.fillStyle='#000';g.fillRect(0,0,N,N);g.scale(2,2)
   g.lineJoin='round';g.lineCap='round'
   const grey=t=>'rgb('+[t,t,t].join(',')+')'
   function curve(raw,w=2,v=206,fill=false){
    const p=new Path2D(raw)
    if(fill){g.fillStyle=grey(fill);g.fill(p)}
    if(w){g.lineWidth=w;g.strokeStyle=grey(v);g.stroke(p)}
   }
   function dot(x,y,r=3.6,v=230){g.fillStyle=grey(v);g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fill()}
   function repeat(n,f){for(let k=0;k<n;k++){g.save();g.rotate(2*Math.PI*k/n);f(k);g.restore()}}
   function motif(){
    repeat(4,()=>{
     for(const s of [-1,1]){
      g.save();g.scale(s,1)
      curve('M0 -228 Q16 -184 61 -172 C144 -152 123 -94 96 -100 C82 -103 87 -121 97 -118 C106 -114 96 -109 95 -112',3,168)
      curve('M7 -235 Q24 -193 59 -184 C98 -174 131 -147 125 -120',1.7,149)
      curve('M16 -223 C45 -213 30 -238 60 -239 Q48 -234 48 -220 C50 -200 24 -210 16 -223 Z',2,195,162)
      curve('M29 -216 Q39 -216 43 -227',2,45)
      curve('M31 -200 C84 -209 53 -236 98 -230 C67 -224 82 -184 31 -200 Z',2.4,179,139)
      curve('M40 -199 Q61 -196 72 -217',1.8,40)
      curve('M128 -126 Q130 -187 69 -194 C116 -209 141 -173 128 -126 Z',2.1,174,123)
      curve('M9 -197 C19 -178 48 -172 66 -157 Q31 -158 9 -197 Z',1.7,226,173)
      curve('M0 -171 C27 -130 74 -162 84 -130 C64 -144 19 -121 0 -171 Z',2,152,121)
      curve('M9 -132 Q39 -146 64 -117 Q34 -94 9 -132 Z',2.7,209,151)
      curve('M17 -130 Q43 -124 55 -117',2,33)
      curve('M74 -105 C66 -149 17 -82 7 -117 C16 -77 66 -136 74 -105Z',1.6,145,138)
      dot(86,-151,3.1,210);dot(92,-144,2.1,206)
      dot(119,-195,3,171);dot(108,-201,2.4,176)
      dot(25,-190,2);dot(33,-185,2)
      g.restore()
     }
     curve('M0 -251 Q-11 -233 0 -215 Q11 -233 0 -251 Z',1.7,208,122)
     curve('M0 -168 C-5 -136 -18 -139 0 -125 C18 -139 5 -136 0 -168Z',2,241,163)
     dot(0,-184,4.2)
    })
    repeat(8,j=>{
      g.save();g.scale(.82,j%2?.96:1.13)
      curve('M0 -107 C35 -88 55 -53 0 -19 C-55 -53 -35 -88 0 -107 Z',3.7,193,89)
      curve('M0 -94 Q47 -56 0 -33 Q-47 -56 0 -94 Z',1.94,216,160)
      curve('M0 -87 C-2 -76 -20 -51 0 -42 C20 -51 2 -76 0 -87 Z',1.2,245,215)
      curve('M0 -72 Q-5 -50 0 -52 Q5 -50 0 -72 Z',1.23,103,130)
      dot(0,-30,3)
      g.restore()
    })
    dot(0,0,26,192);dot(0,0,22,64);repeat(8,()=>dot(0,-16,4.5,198));dot(0,0,9,243)
   }
   for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
    g.save();g.translate(256+512*i,256+512*j);motif();g.restore()
    g.save();g.translate(512*i,512*j)
    repeat(8,j=>{
     g.save();g.scale(.66,j%2?1.63:1.84)
     curve('M0 -91 C11 -64 57 -45 0 -15 C-57 -45 -11 -64 0 -91 Z',2.8,150,84)
     curve('M0 -74 Q31 -50 0 -30 Q-31 -50 0 -74 Z',2.4,237,142)
     curve('M0 -64 Q17 -44 0 -38 Q-17 -44 0 -64 Z',1.5,89,49)
     dot(0,-97,3.2,203);g.restore()
    })
    dot(0,0,33,210);dot(0,0,28,62);repeat(8,()=>dot(0,-21,5,184));dot(0,0,12,216);g.restore()
   }
   const read=g.getImageData(0,0,N,N).data
   const tex=create(),norm=create(),a=tex.createImageData(N,N),b=norm.createImageData(N,N)
   const val=(x,y)=>read[4*((x+N)%N+N*((y+N)%N))]/255
   for(let j=0;j<N;j++)for(let i=0;i<N;i++){
    const k=4*(i+j*N),h=val(i,j)
    let dx=(val(i-2,j)-val(i+2,j))*.54,dy=(val(i,j+2)-val(i,j-2))*.54
    let grain=Math.sin(i*Math.PI*.5)*Math.cos(j*Math.PI*.5)
    dx+=.064*grain;dy+=.054*Math.sin((j+i)*Math.PI*.5)
    const len=1/Math.hypot(dx,dy,1)
    let p=h*1.41-.1+.098*grain+.05*Math.sin((i-j)*Math.PI/4)
    a.data.set([239+19*p,228+31*p,247+15*p,255].map(x=>Math.min(255,x)),k)
    b.data.set([127.5*(1+dx*len),127.5*(1+dy*len),127.5*(1+len),255],k)
   }
   tex.putImageData(a,0,0);norm.putImageData(b,0,0)
   return [tex,norm].map(x=>x.canvas.toDataURL().split(',')[1])
 })
 for(let [i,n] of ['Jasmine','Satin'].entries())fs.writeFileSync(n+'.png',Buffer.from(textures[i],'base64'))
 }finally{await browser.close()}
})()
