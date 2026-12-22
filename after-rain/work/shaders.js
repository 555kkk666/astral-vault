export const vertexShader=`
varying vec3 P,N;
varying vec2 U;
void main(){
  vec4 p=modelMatrix*vec4(position,1.);
  P=p.xyz; N=normalize(mat3(modelMatrix)*normal); U=uv;
  gl_Position=projectionMatrix*viewMatrix*p;
}`;
export const fragmentShader=`
varying vec3 P,N;
varying vec2 U;
uniform sampler2D albedo,normalTex,surface,reflection,depthAtlas;
uniform vec4 lp[48],lc[48];
uniform vec3 tint;
uniform vec2 resolution;
uniform float tm,rough,metal,emission,lit,kind,focus;
uniform bool textured,mapped;
float hash(vec2 v){
 vec3 p=fract(v.xyx*.1031);
 p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
float noise(vec2 uv){
 vec2 p=floor(uv),f=fract(uv);f=f*f*(3.-2.*f);
 return mix(mix(hash(p),hash(p+vec2(1.,0.)),f.x),mix(hash(p+vec2(0.,1.)),hash(p+1.),f.x),f.y);
}
float shadow(vec3 D,float row,float bias){
 vec3 A=abs(D);float face,dep;vec2 q;
 if(A.x>max(A.y,A.z)){
  face=D.x>0.?0.:1.;dep=A.x;q=vec2(-sign(D.x)*D.y,D.z);
 }else if(A.y>A.z){
  face=D.y>0.?2.:3.;dep=A.y;q=vec2(sign(D.y)*D.x,D.z);
 }else{
  face=D.z>0.?4.:5.;dep=A.z;q=vec2(-sign(D.z)*D.x,D.y);
 }
 vec2 uv=(vec2(face,row)+clamp(q/dep*.5+.5,.007,.993))/vec2(6.,16.);
 vec2 px=vec2(1./1536.,1./4096.);
 float z=length(D)-bias;
 float s=0.;
 for(int i=0;i<4;i++){
  vec2 k=vec2((i==0||i==2)?-.69:.69,i<2?-.69:.69);
  s+=smoothstep(-.045,.045,texture2D(depthAtlas,uv+px*k).r-z);
 }
 return .12+.22*s;
}
float splashes(vec2 p){
 vec2 b=floor(p);
 float age=fract(tm*.92+hash(b));
 vec2 c=fract(p)-.25-.5*vec2(hash(b+31.),hash(b+8.25));
 float d=length(c)-age*.25;
 return sin(d*150.)*exp(-abs(d)*69.)*(1.-age);
}
void main(){
 vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
 vec3 V=cameraPosition-P;float dist=length(V);V/=max(dist,.001);
 vec3 c=tint;
 if(textured)c*=pow(texture2D(albedo,U).rgb,vec3(2.2));
 float r=rough,m=metal,water=0.;
 vec2 ripple=vec2(0.);
 if(mapped){
  vec3 bump=texture2D(normalTex,U).xyz*2.-1.;
  vec3 a=dFdx(P),b=dFdy(P);vec2 u=dFdx(U),v=dFdy(U);
  vec3 e=cross(b,n),f=cross(n,a);
  vec3 T=e*u.x+f*v.x,B=e*u.y+f*v.y;
  float mag=inversesqrt(max(max(dot(T,T),dot(B,B)),.00000000000000000001));
  float strength=.75;
  r*=texture2D(surface,U).g*1.51;
  if(kind==1.){
   vec2 p=P.xy*vec2(1.18,.81);
   float mask=.61*noise(p*1.53)+.23*noise(p*3.7)+.1*noise(p*11.)+.06*noise(p*34.);
   water=1.-smoothstep(.39,.54,mask);
   vec2 st=P.xy*1.95;float q=splashes(st);
   ripple=vec2(splashes(st+vec2(.006,0.))-q,splashes(st+vec2(0.,.006))-q)*.084;
   strength=mix(.55,.033,water);
   r=mix(max(.175,r),.063,water);
   c*=mix(.91,.46,water);
  }
  n=normalize(n+strength*(T*bump.x+B*bump.y)*mag+vec3(ripple,0.));
 }
 r=clamp(r,.061,.97);
 float nv=max(.001,dot(n,V));
 vec3 R=reflect(-V,n);
 vec3 F=mix(vec3(.044),c,m);
 vec3 base=c*(1.-m);
 vec3 indirect=vec3(.061,.097,.151)*(.74+.37*n.z);
 indirect+=vec3(.061,.037,.023)*max(0.,1.-P.z*.28);
 vec3 col=base*indirect+F*(.07+.17*max(R.z,0.));
 if(kind==2.)col+=vec3(.015,.018,.027)*pow(1.-nv,3.)+vec3(.002);
 for(int j=0;j<48;j++){
  vec4 l=lp[j];
  float dy=l.y-P.y;
  if(abs(dy)>7.5)continue;
  vec3 d=l.xyz-P;
  float ds=dot(d,d);
  if(ds>56.)continue;
  float inv=inversesqrt(ds+.00001);
  vec3 L=d*inv;
  float nl=dot(n,L);
  if(nl<0.)continue;
  vec3 H=normalize(V+L);
  float nh=max(0.,dot(n,H)),vh=max(0.,dot(V,H));
  float a=max(.024,r*r+min(.58,l.w*inv*.38));
  float aa=a*a;
  float D=aa/pow(max(.001,1.+nh*nh*(aa-1.)),2.);
  vec3 fres=F+(1.-F)*pow(1.-vh,5.);
  float k=.5*a;
  float spec=D*.25/(mix(nv,1.,k)*mix(nl,1.,k));
  vec4 ll=lc[j];
  float att=pow(1.-ds/56.,2.)/(ds+l.w*l.w*1.31);
  if(ll.w>=0.&&ds<52.)att*=shadow(-d,ll.w,.031+.018*sqrt(ds)+.026*(1.-nl));
  if(j==44||j==45||j==4)att*=lit;
  if(abs(l.x)>3.&&abs(P.x)<2.4)att*=.31;
  col+=(base+min(vec3(6.),spec*fres))*nl*ll.xyz*att;
 }
 if(kind==1.){
  vec2 uv=gl_FragCoord.xy/resolution;
  vec2 uv2=vec2(uv.x,1.-uv.y)+vec2(n.x,n.y)*vec2(.068,.134)+ripple*.4;
  float blur=mix(3.74,.89,water);
  vec3 reflected=textureLod(reflection,clamp(uv2,.002,.998),blur).rgb;
  col*=.75;
  col+=reflected*mix(.142,.395,water)*(.74+2.04*pow(1.-nv,3.));
 }
 if(kind==3.||kind==4.){
  float card=smoothstep(.934,.985,abs(R.x))+.47*smoothstep(.84,.99,abs(R.z));
  col+=vec3(.92,.96,1.)*pow(max(0.,dot(R,normalize(vec3(-.65,-.25,.7)))),12.)*m*1.5;col+=vec3(.96,.96,1.)*(card*(m*.48+.072)+.03)+base*.31;
  if(kind==4.)col+=vec3(.68,.79,.92)*(.035+pow(1.-nv,3.)*.72);
 }
 if(emission>0.)col=col*.18+c*emission*((emission==12.||emission==6.)?lit:1.);
 if(emission>4.55&&emission<4.65)col+=vec3(.18,.142,.047)*max(0.,c.r-.12);
 if(focus>0.)col=mix(col,vec3(7.,2.82,.46),focus);
 vec3 fog=mix(vec3(.031,.058,.086),vec3(.048,.087,.142),max(0.,n.z));
 col=mix(fog,col,exp(-.017*max(dist-3.,0.)));
 gl_FragColor=vec4(col,1.);
}
`;
export const quadVS=`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export const glowFS=`
varying vec2 st;
uniform sampler2D frame;
uniform vec2 dir;
uniform float first;
void main(){
 vec3 b=vec3(0.);float w=0.;
 for(int i=-6;i<=6;i++){
  float a=float(i),k=exp(-a*a*.069);
  vec3 c=texture2D(frame,st+a*dir).rgb;
  if(first>.5)c=max(vec3(0.),c-.74);
  b+=min(c,vec3(9.))*k;w+=k;
 }
 gl_FragColor=vec4(b/w,1.);
}`;
export const postFS=`
varying vec2 st;
uniform sampler2D frame,glow,zbuf;
uniform vec2 resolution;
uniform float tm,inspect,focusD;
float depth(vec2 p){return .024/(1.-texture2D(zbuf,p).x*.99976);}
vec3 film(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec2 px=1./resolution;
 float d=depth(st),rnd=hash(gl_FragCoord.xy);
 float ao=0.;
 vec3 color=texture2D(frame,st).rgb;
 float dof=inspect*smoothstep(.056,.44,abs(d-focusD));
 float weight=1.;
 for(int j=0;j<12;j++){
  float a=2.4*float(j)+rnd*6.28;
  vec2 q=vec2(cos(a),sin(a))*sqrt((float(j)+.5)/12.);
  float h=d-depth(st+q*px*clamp(54./d,4.,62.));
  ao+=smoothstep(.004,.067,h)*(1.-smoothstep(.068,.43,h));
  if(dof>.001){
   vec2 pt=st+q*px*dof*7.;
   if(depth(pt)>focusD+.05){
    color+=textureLod(frame,pt,2.).rgb;weight++;
   }
  }
 }
 color=color/weight*(1.-ao*.049);
 color+=texture2D(glow,st).rgb*.228;
 color+=.05*max(vec3(0.),color-1.5).rrr;
 color=film(max(color-.0007,vec3(0.))*.827);
 color=pow(color,vec3(.473,.46,.452));
 vec2 p=st-.5;
 color*=1.-.48*dot(p,p);
 float grain=hash(gl_FragCoord.xy+fract(tm)*246.);
 gl_FragColor=vec4(color+(grain-.5)*.012,1.);
}`;
