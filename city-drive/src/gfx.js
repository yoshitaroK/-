/* ============================================================
   光と質感のエンジン（空の写真で照らす・影・映り込み・仕上げの色）
   ============================================================ */
const V2=(x=0,y=0)=>new T.Vector2(x,y),V3=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),V4=(x=0,y=0,z=0,w=0)=>new T.Vector4(x,y,z,w);
const U={uNight:{value:0},uCar:{value:V3()},uDir:{value:V2(0,1)},uHead:{value:0},uGlow:{value:new T.Color(1,.7,.4)},uTime:{value:0},
  uSunD:{value:V3(0,1,0)},uSunC:{value:V3(1,1,1)},uSH:{value:Array.from({length:9},()=>V3())},uBnc:{value:V3()},
  uEnv:{value:null},uEnvK:{value:1},uShS:{value:null},uShSM:{value:new T.Matrix4()},uShD:{value:null},uShDM:{value:new T.Matrix4()},uShT:{value:V4()},
  uVis:{value:null},uLamp:{value:null},uReg:{value:V4(0,0,1/400,0)},uRefl:{value:null},uReflM:{value:new T.Matrix4()},uReflK:{value:0},
  uFogC:{value:V3()},uFogS:{value:V3()},uFogD:{value:.001},uWet:{value:.5},uPass:{value:0},uNoise:{value:null},uDet:{value:null},uLit:{value:0},uArch:{value:.375}};
let renderer,maxAniso=1,GQ={shadow:4096,dyn:1024,msaa:4,ao:1,refl:.5,bloom:1,fxaa:1,env:128,tex:1024};
const ASSET=window.ASSET||{};
const loadImg=n=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>j(new Error('image '+n));i.src=ASSET[n]});
const imgTex=(i,o={})=>{const t=new T.Texture(i);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=min(maxAniso,8);t.needsUpdate=true;return Object.assign(t,o)};

/* 画面いっぱいに1枚描くための道具 */
const fsG=new T.BufferGeometry();fsG.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));
const fsM=new T.Mesh(fsG),fsC=new T.Camera(),fsS=new T.Scene();fsM.frustumCulled=false;fsS.add(fsM);
const PM=(fs,u,o={})=>new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:'varying vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'precision highp sampler2D;varying vec2 v;\n'+fs,...o});
const blit=(m,rt)=>{fsM.material=m;renderer.setRenderTarget(rt);renderer.render(fsS,fsC)};
const RT=(w,h,o={})=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,format:T.RGBAFormat,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false,depthBuffer:false,stencilBuffer:false,...o});

/* 壁：色の絵とデータの絵から、GPUで「色+ざらつき」「凹凸+高さ+ガラス」の2枚を作る */
function packFacade(ai,di,S){const ta=imgTex(ai),td=imgTex(di),o={type:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,anisotropy:min(maxAniso,8)};
  const a=RT(S,S,o),b=RT(S,S,o),u={a:{value:ta},d:{value:td}};
  blit(PM(`uniform sampler2D a,d;void main(){vec3 c=pow(texture2D(a,v).rgb,vec3(2.2));float ao=texture2D(d,vec2(.5+v.x*.5,.3333+v.y*.6667)).r;float r=texture2D(d,vec2(clamp(v.x,.002,.998)*.25,v.y*.3333)).r;c*=mix(1.,ao,.75);gl_FragColor=vec4(pow(c,vec3(1./2.2)),r);}`,u),a);
  blit(PM(`uniform sampler2D d;float H(vec2 p){return texture2D(d,vec2(clamp(fract(p.x),.001,.999)*.5,.3333+clamp(fract(p.y),.001,.999)*.6667)).r;}
void main(){float e=1./1024.;vec2 g=vec2(H(v+vec2(e,0.))-H(v-vec2(e,0.)),H(v+vec2(0.,e))-H(v-vec2(0.,e)))*20.;vec3 n=normalize(vec3(-g,1.));float G=texture2D(d,vec2(.25+clamp(v.x,.002,.998)*.25,v.y*.3333)).r;gl_FragColor=vec4(n.xy*.5+.5,H(v),G);}`,u),b);
  ta.dispose();td.dispose();return[a.texture,b.texture]}
/* 地面：写真の明るさから細かい凹凸を作る */
function packGround(i,S,k){const ta=imgTex(i),o={type:T.UnsignedByteType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,anisotropy:maxAniso};
  const b=RT(S,S,o);blit(PM(`uniform sampler2D a;float H(vec2 p){return dot(texture2D(a,p).rgb,vec3(.33));}
void main(){float e=1./${S}.;vec2 g=vec2(H(v+vec2(e,0.))-H(v-vec2(e,0.)),H(v+vec2(0.,e))-H(v-vec2(0.,e)))*${k.toFixed(1)};vec3 n=normalize(vec3(-g,1.));gl_FragColor=vec4(n.xy*.5+.5,H(v),1.);}`,{a:{value:ta}}),b);return[ta,b.texture]}

const COMMON=`
precision highp sampler2D;precision highp samplerCube;precision highp sampler2DShadow;
uniform float uNight,uHead,uTime,uEnvK,uReflK,uFogD,uWet,uPass,uLit;
uniform vec3 uCar,uGlow,uSunD,uSunC,uSH[9],uBnc,uFogC,uFogS;uniform vec2 uDir;uniform vec4 uReg,uShT;
uniform samplerCube uEnv;uniform sampler2DShadow uShS,uShD;uniform mat4 uShSM,uShDM,uReflM;
uniform sampler2D uVis,uLamp,uRefl,uNoise,uDet;uniform float uArch;
#define g2l(c) pow(c,vec3(2.2))
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
vec3 shI(vec3 n){return max(vec3(0.),uSH[0]*.886227+1.023328*(uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x)+.858086*(uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[7]*n.x*n.z)+uSH[6]*(.743125*n.z*n.z-.247708)+uSH[8]*.429043*(n.x*n.x-n.y*n.y));}
float pcf(sampler2DShadow t,vec3 c,float s){float r=0.;
#ifdef FAST
r=texture(t,c+vec3(-.6,-.6,0.)*s)+texture(t,c+vec3(.6,-.6,0.)*s)+texture(t,c+vec3(-.6,.6,0.)*s)+texture(t,c+vec3(.6,.6,0.)*s);return r*.25;
#else
for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)r+=texture(t,c+vec3(float(x),float(y),0.)*s*1.35)*(x==0?2.:1.)*(y==0?2.:1.);return r/16.;
#endif
}
float shadow(vec3 p,vec3 n,float ndl){float k=1.-clamp(ndl,0.,1.);vec4 a=uShSM*vec4(p+n*(.05+.16*k),1.);vec3 c=a.xyz*.5+.5;float s=1.;
vec2 q=abs(a.xy);float w=max(q.x,q.y);if(w<1.&&c.z<1.)s=mix(pcf(uShS,vec3(c.xy,c.z-uShT.z),uShT.x),1.,smoothstep(.9,1.,w));
if(uPass<.5){a=uShDM*vec4(p+n*.03,1.);c=a.xyz*.5+.5;q=abs(a.xy);if(max(q.x,q.y)<.98&&c.z<1.)s=min(s,pcf(uShD,vec3(c.xy,c.z-uShT.w),uShT.y));}return s;}
vec4 regUV(vec3 p,vec3 n){vec2 u=(p.xz+n.xz*1.1-uReg.xy)*uReg.z+.5;float in_=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);return vec4(u,in_,0.);}
float skyVis(vec3 p,vec3 n){vec4 u=regUV(p,n);vec4 a=texture2D(uVis,u.xy);float y=max(p.y,0.);float r=y<4.?mix(a.x,a.y,y*.25):y<12.?mix(a.y,a.z,(y-4.)*.125):y<28.?mix(a.z,a.w,(y-12.)*.0625):mix(a.w,1.,clamp((y-28.)/30.,0.,1.));return mix(1.,max(r,.04),u.z);}
vec3 lampL(vec3 p,vec3 n){if(uNight<.02)return vec3(0.);vec4 u=regUV(p,n*1.3);vec3 l=texture2D(uLamp,u.xy).rgb*u.z;float y=max(p.y,0.);float f=n.y>.5?exp(-y*.10):(.62+.25*smoothstep(0.,3.5,y))*exp(-max(y-3.5,0.)*.13);if(n.y<-.5)f*=.35;return l*f*uNight;}
vec3 headL(vec3 p,vec3 n){if(uHead<.02)return vec3(0.);vec2 d=p.xz-uCar.xz;float a=dot(d,uDir),b=d.x*uDir.y-d.y*uDir.x;float ab=abs(b);
float h=smoothstep(1.4,5.5,a)/(1.+a*a*.0042)*(1.-smoothstep(.14,.46,ab/(a+3.)))*(1.-smoothstep(.9,3.4+a*.02,p.y));float sp=.72+.5*exp(-pow((ab-a*.055-.55)*1.1,2.)*.6);
vec3 L=normalize(vec3(-uDir.x,.05,-uDir.y));float nl=n.y>.7?.55:max(dot(n,L),0.)*1.25;return vec3(1.,.93,.82)*h*sp*nl*uHead*9.;}
vec3 fogIt(vec3 c,vec3 p,float D,vec3 V){float y=cameraPosition.y,dy=p.y-y;float k=.012;float hf=exp(-max(y,0.)*k)*(abs(dy)>.01?(1.-exp(-dy*k))/(dy*k):1.);
float f=1.-exp(-D*uFogD*clamp(hf,0.,1.4));float s=max(dot(-V,uSunD),0.);vec3 fc=mix(uFogC,uFogS,pow(s,6.)*.75+pow(s,40.)*.25);return mix(c,fc,f);}
vec2 envB(float r,float nv){vec4 c0=vec4(-1.,-.0275,-.572,.022),c1=vec4(1.,.0425,1.04,-.04);vec4 q=r*c0+c1;float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return vec2(-1.04,1.04)*a+q.zw;}
float dgx(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.;return a2/(3.14159*d*d+1e-5);}
`;
const VERT=`
attribute float aEm,aTint;varying vec3 vP,vN,vC;varying vec2 vU;varying float vE,vM;varying vec3 vL;
#ifdef LEAF
uniform float uTime;varying float vSd;
#endif
#ifdef PED
attribute float iPh,aId;uniform highp sampler2D tPos,tNor;uniform vec4 uVat;
vec3 vat(highp sampler2D t,float f){return texture2D(t,vec2((aId+.5)/uVat.x,(f+.5)/uVat.y)).xyz;}
#endif
void main(){vec3 p=position,n=normal;
#ifdef PED
float ff=fract(iPh/6.28318)*uVat.z,f0=floor(ff),f1=mod(f0+1.,uVat.z);if(iPh<-.5){f0=f1=uVat.z;}p=mix(vat(tPos,f0),vat(tPos,f1),ff-f0);n=normalize(mix(vat(tNor,f0),vat(tNor,f1),ff-f0));
#endif
mat4 m=modelMatrix;
#ifdef USE_INSTANCING
m=modelMatrix*instanceMatrix;
#endif
vec4 w=m*vec4(p,1.);
#ifdef LEAF
float sd=fract(m[3].x*.137+m[3].z*.311);vSd=sd;if(p.y>1.5)w.xyz+=vec3(sin(uTime*1.3+sd*30.+p.x*2.),.3*sin(uTime*1.9+p.z*3.+sd*9.),cos(uTime*1.1+sd*20.+p.y*2.))*.022*(p.y-1.5);
#endif
vL=p;vP=w.xyz;vN=mat3(m)*n;vC=color;vE=aEm;vM=aTint;vU=uv;
#ifdef USE_INSTANCING_COLOR
#ifndef LEAF
if(aTint>.5&&aTint<1.5)vC*=instanceColor;
#else
if(aTint>.5)vC*=instanceColor;
#endif
#endif
gl_Position=projectionMatrix*viewMatrix*w;}`;
/* 表面の種類ごとの処理 → 最後に共通の光の計算 */
const FRAG=(body)=>COMMON+`
varying vec3 vP,vN,vC;varying vec2 vU;varying float vE,vM;varying vec3 vL;uniform sampler2D tA,tB,tC;
#ifdef LEAF
varying float vSd;
#endif
void main(){vec3 Ng=normalize(vN),V=cameraPosition-vP;float D=length(V);V/=D;
#ifdef TWOSIDE
if(!gl_FrontFacing)Ng=-Ng;
#endif
vec3 N=Ng,alb=vC,em=vec3(0.);float ro=.82,me=0.,ao=1.,cc=0.,wet=0.,trans=0.,sN=1.,spK=1.,gM=0.;vec3 gC=vec3(0.);float gF=.05;
if(vP.y<-900.)discard;
${body}
float nv=max(dot(N,V),.02),ndl=dot(N,uSunD);float vis=skyVis(vP,Ng);
float sh=(max(ndl,trans)>0.&&uSunC.x>.001)?shadow(vP,Ng,dot(Ng,uSunD))*sN:0.;
vec3 F0=mix(vec3(.04),alb,me),dif=alb*(1.-me);
vec3 amb=shI(N)*vis*mix(1.,.86,1.-vis)+uBnc*(.62-.38*N.y)*(.35+.65*vis);
amb+=lampL(vP,Ng)*3.1416+headL(vP,N)+uGlow*uNight*.10*(.4+.6*vis)*exp(-max(vP.y,0.)*.02);
vec3 Lo=dif*amb*ao*.31831;
Lo+=dif*uSunC*max(ndl,0.)*sh*.31831;
if(trans>0.)Lo+=dif*vec3(1.05,1.15,.55)*uSunC*max(-ndl*.75+.12,0.)*sh*trans*.31831;
float a=max(ro*ro,.004);vec3 Hh=normalize(V+uSunD);float nh=max(dot(N,Hh),0.),vh=max(dot(V,Hh),0.);
if(sh>0.&&ndl>0.){vec3 F=F0+(1.-F0)*pow(1.-vh,5.);float k=a*.5;Lo+=uSunC*ndl*sh*F*min(dgx(nh,a),90.)*.25/((nv*(1.-k)+k)*(ndl*(1.-k)+k))*spK;}
vec3 R=reflect(-V,N);float so=clamp(mix(vis,1.,.25)+R.y*.35,0.,1.)*ao;
if(spK>0.&&ro<.75){vec2 eb=envB(ro,nv);Lo+=textureLod(uEnv,R,ro*5.4).rgb*(F0*eb.x+eb.y)*so*spK;}else Lo+=shI(R)*.31831*(F0*envB(ro,nv).x+envB(ro,nv).y)*so*spK*.7;
if(cc>0.){float f=.04+.96*pow(1.-nv,5.);vec3 rc=textureLod(uEnv,R,.15).rgb;Lo=Lo*(1.-f*cc)+rc*f*cc*mix(.35,1.,so);if(sh>0.&&ndl>0.)Lo+=uSunC*ndl*sh*min(dgx(nh,.012),220.)*.012*cc;}
if(gM>0.){vec3 Rg=normalize(R);float f=gF+(1.-gF)*pow(1.-nv,5.);vec3 rr=textureLod(uEnv,Rg,.3).rgb;float sg=sh>0.&&ndl>0.?min(dgx(nh,.02),160.)*.03*sh:0.;Lo=mix(Lo,gC*(1.-f)+rr*f*mix(.45,1.,so)+uSunC*sg,gM);}
Lo+=em;
#ifdef WETTABLE
if(wet>0.&&uPass<.5){float f=.02+.98*pow(1.-max(dot(Ng,V),0.),5.);vec3 rc;if(uReflK>.5){vec4 q=uReflM*vec4(vP,1.);vec2 u=q.xy/q.w+N.xz*vec2(.05,.10);float sp=ro*.10+.004,l=ro*6.;rc=textureLod(uRefl,u,l*.6).rgb*.34;rc+=textureLod(uRefl,u+vec2(0.,sp),l).rgb*.22+textureLod(uRefl,u-vec2(0.,sp),l).rgb*.22+textureLod(uRefl,u+vec2(0.,sp*2.4),l+.6).rgb*.11+textureLod(uRefl,u-vec2(0.,sp*2.4),l+.6).rgb*.11;}
else rc=textureLod(uEnv,normalize(vec3(R.x,abs(R.y)+.02,R.z)),ro*5.).rgb;Lo=Lo*(1.-f*wet)+rc*f*wet;}
#endif
if(!(Lo.x>=0.&&Lo.y>=0.&&Lo.z>=0.))Lo=vec3(0.);
gl_FragColor=vec4(fogIt(min(Lo,vec3(60.)),vP,D,V),1.);}`;
/* 細かいざらつき（コンクリートなど、単色の物にも質感をつける） */
const DETAIL=`vec3 an=abs(Ng);vec2 du=an.y>.6?vP.xz:an.x>an.z?vP.zy:vP.xy;float d1=texture2D(uDet,du*.55).r,d2=texture2D(uNoise,du*.021).r,d3=texture2D(uNoise,vec2(du.x*.9,du.y*.05)).r;
alb*=(.62+.76*d1)*(.80+.4*d2)*(an.y>.6?1.:.90+.2*d3);ro=clamp(.72+.3*d1,.3,1.);`;
const SURF={
solid:DETAIL+`alb*=mix(.72,1.,smoothstep(0.,.9,vP.y));em=vC*vE*mix(.0,
#ifdef LAND
.75
#else
.9
#endif
,uNight);`,
prop:`float d2=texture2D(uNoise,vP.xz*.31+vP.y*.23).r;alb*=.82+.36*d2;ro=.42+.3*d2;me=.0;ao=mix(.6,1.,smoothstep(0.,.5,vP.y));em=vC*vE*mix(.35,5.,uNight);`,
facade:`vec4 A=texture2D(tA,vU),Bb=texture2D(tB,vU);alb=g2l(A.rgb)*vC;ro=A.a;vec2 nn=(Bb.rg*2.-1.)*1.05;gM=smoothstep(.35,.65,Bb.a);
vec3 Tn=normalize(cross(vec3(0.,1.,0.),Ng));N=normalize(Tn*nn.x+vec3(0.,1.,0.)*nn.y+Ng*sqrt(max(.05,1.-dot(nn,nn))));
float dt=texture2D(uDet,vec2(dot(vP,Tn),vP.y)*.6).r,lo=texture2D(uNoise,vec2(dot(vP,Tn)*.02,vP.y*.031)+vM).r;alb*=mix(1.,(.66+.68*dt),.65*(1.-gM))*(.78+.44*lo);alb*=mix(.66,1.,smoothstep(0.,2.2,vP.y+lo));
#ifndef FAST
if(uPass<.5&&D<90.&&gM<.5){vec3 S=vec3(dot(uSunD,Tn),uSunD.y,dot(uSunD,Ng));if(S.z>.02){float h=Bb.b;vec2 st=S.xy/S.z*.6/12.8;float o=0.;for(int i=1;i<=5;i++){float t=float(i)*.075;float hh=texture2D(tB,vU+st*t).b;o=max(o,(hh-h-t)*9.);}sN=1.-clamp(o,0.,1.);}}
#endif
if(gM>.01){vec2 cu=vU*vec2(CELLS,4.);vec2 id=floor(cu),f=fract(cu);float s=h21(id+floor(vM*97.)),s2=h11(s*91.7+3.),s3=h11(s*37.1+7.);
vec3 rd=vec3(dot(-V,Tn),-V.y,max(dot(-V,-Ng),.05)),sz=vec3(12.8/CELLS,3.2,3.4+2.*s2),r0=vec3(f*sz.xy,0.),iv=1./(rd+vec3(1e-4)),t3=max(-r0*iv,(sz-r0)*iv);float t=min(min(t3.x,t3.y),t3.z);vec3 q=(r0+rd*t)/sz;
vec3 wl=mix(vec3(.62,.58,.50),mix(vec3(.45,.50,.52),vec3(.66,.60,.52),s3),s2);vec3 c=wl;float zc=q.z;
if(t==t3.y){c=rd.y>0.?vec3(.78):vec3(.24,.17,.11);}
else if(t==t3.z){vec2 w=q.xy;if(s3<.4){vec2 g=vec2(fract(w.x*3.),fract(w.y*5.));if(w.y<.72){c=mix(vec3(.17,.11,.07),.15+.6*vec3(h21(floor(w*vec2(26.,5.))+id),h21(floor(w*vec2(26.,5.))+id+3.),h21(floor(w*vec2(26.,5.))+id+7.)),step(.12,g.y)*step(.05,g.x));}}else if(s3<.7){if(abs(w.x-.5)<.2&&abs(w.y-.58)<.13)c=vec3(.12,.2,.28)+.2*h21(floor(w*20.));if(w.y<.28&&abs(w.x-.5)<.38)c=vec3(.20,.16,.15)*(.6+.6*s);}else{if(w.x>.62&&w.x<.86&&w.y<.66)c=vec3(.30,.19,.11);}}
float lit=step(1.-uLit*(.35+.65*h11(s2*51.)),s)*step(.001,uLit);vec3 lc=s2<LCOOL?vec3(.82,.93,1.):mix(vec3(1.,.66,.36),vec3(1.,.82,.6),s3);
float ao2=smoothstep(0.,.22,min(min(q.x,1.-q.x)+.05,min(q.y,1.-q.y)+.05))*.5+.5;
vec3 day=shI(Ng)*.10*skyVis(vP,Ng)*exp(-zc*2.1);gC=c*ao2*day*.8;
if(lit>.5){float dl=length((q-vec3(.5,.96,.5))*sz);vec3 L=lc*(4.2+3.6*s3)/(.8+dl*dl*.55);gC+=c*ao2*L*(.55+.45*uNight);if(rd.y>0.&&t==t3.y&&length((q.xz-.5)*vec2(1.,1.6))<.16)gC+=lc*5.;}
float cw=s3<.62?.10+.22*h11(s*17.):0.,cu2=min(f.x,1.-f.x);float bl=(s3>.78)?step(1.-(.2+.6*h11(s*7.)),f.y):0.;if(cu2<cw||bl>.5){float fo=bl>.5?.75+.25*sin(f.y*170.):.72+.28*sin(f.x*110.+s*9.);vec3 k=mix(vec3(.72,.68,.60),vec3(.56,.60,.62),s2)*fo;gC=k*(shI(Ng)*.11*skyVis(vP,Ng)+uSunC*max(dot(Ng,uSunD),0.)*.02)+k*lc*lit*(.9+.6*uNight);}
gF=GF;vec2 wv=(vec2(h21(id*1.7+floor(f*2.)),h21(id*2.3+floor(f*2.)+5.))-.5)*.022;N=normalize(Ng+Tn*wv.x+vec3(0.,wv.y,0.));}`,
shop:`vec4 A=texture2D(tA,vU);alb=g2l(A.rgb);ro=.42;gM=1.-A.a;vec2 cu=vU*4.,id=floor(cu),f=fract(cu);vec3 Tn=normalize(cross(vec3(0.,1.,0.),Ng));float W=max(vM,3.);
vec3 rd=vec3(dot(-V,Tn),-V.y,max(dot(-V,-Ng),.05)),sz=vec3(W,4.,5.2),r0=vec3(f*sz.xy,0.),iv=1./(rd+vec3(1e-4)),t3=max(-r0*iv,(sz-r0)*iv);float t=min(min(t3.x,t3.y),t3.z);vec3 q=(r0+rd*t)/sz,c;
float nz=clamp(floor(W/3.4),1.,4.);if(t==t3.z)c=g2l(texture2D(tB,(id+clamp(vec2(fract(q.x*nz),q.y),.01,.99))*.25).rgb);else if(t==t3.x)c=g2l(texture2D(tB,(id+clamp(vec2(q.z,q.y),.01,.99))*.25).rgb)*.8;else if(rd.y>0.){vec2 g=fract(vec2(q.x*W*.5,q.z*3.));c=vec3(.7)+vec3(3.4)*step(.36,g.x)*step(g.x,.64)*step(.2,g.y)*step(g.y,.8);}else c=vec3(.30,.27,.24)*(.7+.3*step(.5,fract(q.x*W))*1.);
vec3 lc=mix(vec3(1.,.80,.56),vec3(1.,.96,.90),step(.5,h21(id+2.)));float k=mix(1.5,4.6,uNight);gC=c*lc*k*(1.-.35*q.z)*mix(.6,1.,smoothstep(0.,.5,f.y));gF=.055;
em=alb*mix(.0,1.5,uNight)*step(.74,f.y)*(1.-gM);alb*=.9;ao=mix(.55,1.,smoothstep(0.,.6,vP.y));`,
sign:`vec4 A=texture2D(tA,vU);alb=g2l(A.rgb);ro=.35;em=alb*mix(.0,2.6,smoothstep(.15,1.,uNight));alb*=.8;`,
ground:`
#ifdef DECAL
if(texture2D(tC,vU).a<.45)discard;
#endif
vec2 w=vP.xz;float n1=texture2D(uNoise,w*.013).r,n2=texture2D(uNoise,w*.057+.37).r,n3=texture2D(uNoise,w*.0037+.7).r;
vec2 u=w*SCL;vec3 c1=g2l(texture2D(tA,u).rgb),c2=g2l(texture2D(tA,mat2(.8,.6,-.6,.8)*u*.61+.31).rgb);float mx=smoothstep(.42,.6,n2);
#ifdef PATTERN
mx=0.;
#endif
alb=mix(c1,c2,mx)*vC;vec4 b=texture2D(tB,u);vec2 nn=(b.rg*2.-1.)*NK*exp(-D*.018);alb*=(.74+.52*n1)*(.86+.28*n3);ro=ROU-.12*n2;
#ifdef ROAD
if(vM>0.){float o=vU.x,hw=vM;float lw=hw>6.2?hw*.5:hw>2.6?hw:hw*2.;float lc=abs(mod(abs(o),lw)-lw*.5);float tr=exp(-pow((lc-.78)*2.6,2.));float ed=smoothstep(hw-1.1,hw,abs(o));alb*=1.-.20*tr*(.5+n1)-.10*exp(-lc*lc*3.);alb=mix(alb,vec3(.085,.075,.062),ed*.55*(.35+n1));ro-=tr*.10;}
float pa=texture2D(uNoise,floor(w*.11)*.37+.1).r;vec2 pf=fract(w*.11);if(pa>.60&&min(min(pf.x,1.-pf.x),min(pf.y,1.-pf.y))>.12)alb*=.74;
#endif
#ifdef MARKING
{vec2 r=w*.27;float g=texture2D(uDet,w*.9).r*.6+texture2D(uNoise,w*.33).r*.55;float wr=smoothstep(.30,.50,g+.12);vec3 as=c1*vec3(1.);alb=mix(as,vC*.86*(.72+.4*n1)*(.8+.35*texture2D(uDet,w*.7).r),wr*.93);ro=mix(ro,.55,wr);}
#endif
float pud=smoothstep(.50,.66,n2*.62+n1*.42+(vM>0.?smoothstep(vM-1.6,vM-.1,abs(vU.x))*.14:0.))*uWet*PUD;float damp=clamp(uWet*DMP*(.55+n1*.6),0.,1.);
alb*=mix(1.,.56,max(pud,damp*.8));ro=mix(ro,.36,damp);ro=mix(ro,.035,pud);nn*=1.-pud*.96;wet=max(pud,damp*.62);spK=1.-wet;N=normalize(vec3(nn.x,1.,nn.y));
#ifdef GRASS
alb*=mix(vec3(1.02,.90,.66),vec3(.66,.74,.64),smoothstep(.3,.7,n3*.6+n1*.4))*(.78+.5*texture2D(uDet,w*.35).r);
#endif`,
car:`float id=floor(vM+.5);if(vM>1.1&&vM<1.4&&length(vU)<uArch)discard;ao=clamp(.35+vL.y*1.5,.42,1.);ao*=mix(.72,1.,clamp(Ng.y*.5+.7,0.,1.));
if(id==1.){ro=.34;me=.25;cc=1.;float fl=h21(floor(vL.xy*260.)+floor(vL.z*260.));alb*=.97+.06*fl;}
else if(id==2.){ro=.05;gM=1.;gF=.06;gC=vC*(shI(vec3(0.,1.,0.))*.05*skyVis(vP,vec3(0.,1.,0.)))+vC*lampL(vP,vec3(0.,1.,0.))*.4;}
else if(id==3.){ro=.92;}
else if(id==4.){ro=.18;me=1.;}
else if(id==5.){ro=.5;}
else if(id==6.){ro=.08;cc=1.;em=vC*vE*mix(.35,7.,max(uNight,.0));}
else{ro=.6;em=vC*vE*mix(.2,5.,uNight);}`,
leaf:`if(vM>.5){vec4 A=texture2D(tA,vU);if(A.a<.42)discard;alb=g2l(A.rgb)*vC*1.25;ro=.62;trans=.85;ao=vE;spK=.45;N=normalize(Ng+(A.rgb-.35)*.25);}
else{float d=texture2D(uDet,vec2(atan(vL.z,vL.x)*.8,vL.y*.7)).r;alb*=.5+.95*d;ro=.95;ao=.8;}`,
ped:`vec4 A=texture2D(tA,vU);if(A.a<.4)discard;alb=g2l(A.rgb);ro=.78;ao=.55+.45*smoothstep(0.,1.2,vL.y);spK=.6;`
};
let wht;
function mat(kind,maps=[],defs={},o={}){if(!wht){wht=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1,T.RGBAFormat);wht.needsUpdate=true}
  const D={...defs};if(GQ.fast)D.FAST=1;
  const m=new T.ShaderMaterial({uniforms:{...U,tA:{value:maps[0]||wht},tB:{value:maps[1]||wht},tC:{value:maps[2]||wht},...(o.u||{})},defines:D,vertexColors:true,vertexShader:VERT,fragmentShader:FRAG(SURF[kind])});const{u,...r}=o;Object.assign(m,r);return m}

/* ---------- 影・空の見え方・街灯の光（街の中を移動したときだけ作り直す） ---------- */
const shCamS=new T.OrthographicCamera(-1,1,1,-1,1,2400),shCamD=new T.OrthographicCamera(-1,1,1,-1,1,300),topCam=new T.OrthographicCamera(-200,200,200,-200,1,400);
shCamS.layers.set(3);shCamD.layers.set(2);topCam.layers.set(4);
let depthM,depthLeaf,depthPed,shRTs,shRTd,topRT,visRT,lampRT,visM,lampMesh,lampScene,reg={x:1e9,z:1e9},regTime='';
const REG=420;
function makeDepthRT(w,h){const rt=new T.WebGLRenderTarget(w,h,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,generateMipmaps:false,stencilBuffer:false});const d=new T.DepthTexture(w,h,T.UnsignedIntType);d.format=T.DepthFormat;d.minFilter=d.magFilter=T.LinearFilter;rt.depthTexture=d;return rt}
function setCompare(rt){const gl=renderer.getContext(),t=renderer.properties.get(rt.depthTexture).__webglTexture;if(!t)return;renderer.state.activeTexture(gl.TEXTURE0);renderer.state.bindTexture(gl.TEXTURE_2D,t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR)}
function initLight(leafT){
  const dv=f=>`attribute float aTint;varying vec2 q;varying float k;${f?'attribute float iPh,aId;uniform highp sampler2D tPos;uniform vec4 uVat;':''}void main(){vec3 p=position;q=uv;k=aTint;${f?'float ff=iPh<-.5?uVat.z:floor(fract(iPh/6.28318)*uVat.z);p=texture2D(tPos,vec2((aId+.5)/uVat.x,(ff+.5)/uVat.y)).xyz;':''}
mat4 m=modelMatrix;
#ifdef USE_INSTANCING
m=modelMatrix*instanceMatrix;
#endif
gl_Position=projectionMatrix*viewMatrix*m*vec4(p,1.);}`;
  depthM=new T.ShaderMaterial({vertexShader:dv(0),fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide});
  depthLeaf=new T.ShaderMaterial({uniforms:{t:{value:leafT}},vertexShader:dv(0),fragmentShader:'uniform sampler2D t;varying vec2 q;varying float k;void main(){if(k>.5&&texture2D(t,q).a<.42)discard;gl_FragColor=vec4(1.);}',side:T.DoubleSide});
  depthPed=pedU=>new T.ShaderMaterial({uniforms:pedU,vertexShader:dv(1),fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide});
  shRTs=makeDepthRT(GQ.shadow,GQ.shadow);shRTb=makeDepthRT(GQ.shadow,GQ.shadow);shRTd=makeDepthRT(GQ.dyn,GQ.dyn);topRT=makeDepthRT(512,512);topRT.depthTexture.minFilter=topRT.depthTexture.magFilter=T.NearestFilter;
  visRT=RT(512,512,{type:T.UnsignedByteType});lampRT=RT(512,512);visRTb=RT(512,512,{type:T.UnsignedByteType});lampRTb=RT(512,512);U.uVis.value=visRT.texture;U.uLamp.value=lampRT.texture;
  visM=PM(`uniform sampler2D t;void main(){vec4 h=vec4(.3,4.,12.,28.),s=vec4(0.);float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.067,.0058))));
for(int i=0;i<14;i++){float a=(float(i)+j)*.4488;vec2 d=vec2(cos(a),sin(a));vec4 mx=vec4(0.);for(int k=1;k<=11;k++){float r=1.1*pow(1.42,float(k));vec2 u=v+d*r/${REG}.;float H=(1.-texture2D(t,vec2(u.x,1.-u.y)).r)*399.+0.-20.;mx=max(mx,(vec4(H)-h)/r);}mx=max(mx,vec4(0.));s+=1./(1.+mx*mx);}gl_FragColor=s/14.;}`,{t:{value:topRT.depthTexture}});
  // 街灯の光を上から見た地図に足し込む
  const src=glows.map(a=>{const big=min(a[3],14),k=big*(a[1]>14?.10:1)*(a[1]<3?.4:1)*1.5;const m=(a[4]+a[5]+a[6])/3,q=.45,z=a[3]===7?k*.45:k;return[a[0],a[2],max(1.6,min(a[1],9)),min(26,7+big*2.2),lerp(a[4],m,q)*z,lerp(a[5],m,q)*z,lerp(a[6],m,q)*z]}).concat(pls.map(a=>{const m=(a[3]+a[4]+a[5])/3,q=.5,z=a[2]===1.5?4:8;return[a[0],a[1],4.5,a[2]*3+4,lerp(a[3],m,q)*z,lerp(a[4],m,q)*z,lerp(a[5],m,q)*z]})),n=src.length,g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);const P=new Float32Array(n*4),C=new Float32Array(n*3);
  src.forEach((a,i)=>{P.set(a.slice(0,4),i*4);C.set(a.slice(4),i*3)});g.setAttribute('p',new T.InstancedBufferAttribute(P,4));g.setAttribute('c',new T.InstancedBufferAttribute(C,3));g.instanceCount=n;
  lampMesh=new T.Mesh(g,new T.ShaderMaterial({uniforms:{r:U.uReg},transparent:true,blending:T.AdditiveBlending,depthTest:false,depthWrite:false,vertexShader:'attribute vec4 p;attribute vec3 c;uniform vec4 r;varying vec2 q;varying vec3 k;varying float h,R;void main(){q=position.xy;k=c;h=p.z;R=p.w;vec2 w=p.xy+position.xy*p.w;vec2 u=(w-r.xy)*r.z*2.;gl_Position=vec4(u,0.,1.);}',fragmentShader:'varying vec2 q;varying vec3 k;varying float h,R;void main(){float d=length(q);if(d>1.)discard;float m=d*R;gl_FragColor=vec4(k*h/pow(m*m+h*h,1.5)*h*.42*(1.-d*d)*(1.-d*d),1.);}'}));lampMesh.frustumCulled=false;lampScene=new T.Scene();lampScene.add(lampMesh)}
const stat=[];                       // 動かない影の持ち主
const swapDraw=(list,cam,rt,all=list,keep=false)=>{const s=[],hid=[];if(all!==list){const k=new Set(list);for(const o of all)if(!k.has(o)&&o.visible){o.visible=false;hid.push(o)}}for(const o of list){s.push(o.material,o.visible);o.material=o.userData.dm||depthM;o.visible=o.userData.on===undefined?true:o.userData.on}const ac=renderer.autoClear;renderer.autoClear=false;renderer.setRenderTarget(rt);if(!keep)renderer.clear();renderer.render(scene,cam);renderer.autoClear=ac;list.forEach((o,i)=>{o.material=s[i*2];o.visible=s[i*2+1]});for(const o of hid)o.visible=true};
function fitShadow(cam,x,y,z,R,hy,far){const d=U.uSunD.value,up=abs(d.y)>.98?V3(1,0,0):V3(0,1,0);cam.up.copy(up);cam.position.set(x+d.x*far*.5,y+d.y*far*.5,z+d.z*far*.5);cam.lookAt(x,y,z);const el=Math.asin(clamp(d.y,.02,1)),v=R*sin(el)+hy*cos(el);cam.left=-R;cam.right=R;cam.top=v+hy*.5*cos(el);cam.bottom=-v*.9;cam.near=1;cam.far=far;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);cam.matrixWorldInverse.copy(cam.matrixWorld).invert()}
/* 影・空の見え方・街灯の地図。走行中は裏で数コマに分けて作り、できたら差し替える（一瞬の重さを出さないため） */
let shRTb,visRTb,lampRTb,regJob=null;
function regBegin(x,z){const j={x:round(x/8)*8,z:round(z/8)*8,s:0};fitShadow(shCamS,j.x,0,j.z,REG*.46,46,2200);j.m=new T.Matrix4().multiplyMatrices(shCamS.projectionMatrix,shCamS.matrixWorldInverse);
  j.near=stat.filter(o=>{const s=o.userData.bs;return s&&hypot(s.x-j.x,s.z-j.z)-s.r<REG*(U.uSunD.value.y<.3?1.3:.8)});j.low=j.near.filter(o=>!o.userData.tree);
  topCam.position.set(j.x,380,j.z);topCam.up.set(0,0,-1);topCam.lookAt(j.x,0,j.z);topCam.left=-REG/2;topCam.right=REG/2;topCam.top=REG/2;topCam.bottom=-REG/2;topCam.near=1;topCam.far=400;topCam.updateProjectionMatrix();topCam.updateMatrixWorld(true);return j}
const part=(L,i,n)=>L.slice(floor(L.length*i/n),floor(L.length*(i+1)/n));
function regStep(j,n,m){const s=j.s++;
  if(s<n){swapDraw(part(j.near,s,n),shCamS,shRTb,stat,s>0);return false}
  if(s<n+m){swapDraw(part(j.low,s-n,m),topCam,topRT,stat,s>n);return false}
  if(s===n+m){const r=U.uReg.value,o=r.clone();blit(visM,visRTb);r.set(j.x,j.z,1/REG,0);renderer.setRenderTarget(lampRTb);renderer.setClearColor(0,1);renderer.clear();renderer.render(lampScene,fsC);r.copy(o);return false}
  [shRTs,shRTb]=[shRTb,shRTs];[visRT,visRTb]=[visRTb,visRT];[lampRT,lampRTb]=[lampRTb,lampRT];setCompare(shRTs);
  U.uShS.value=shRTs.depthTexture;U.uShSM.value.copy(j.m);U.uShT.value.x=1/GQ.shadow;U.uShT.value.z=.35/2200;U.uVis.value=visRT.texture;U.uLamp.value=lampRT.texture;U.uReg.value.set(j.x,j.z,1/REG,0);reg.x=j.x;reg.z=j.z;return true}
function updateRegion(x,z,force){const key=timeIdx+'',d=hypot(x-reg.x,z-reg.z);
  if(force||regTime!==key||d>REG*.34){regJob=null;regTime=key;const j=regBegin(x,z);while(!regStep(j,1,1));return true}
  if(!regJob&&d>=REG*.17)regJob=regBegin(x,z);if(regJob&&regStep(regJob,8,4))regJob=null;return false}
const dynCast=[];
function updateDyn(x,z){fitShadow(shCamD,x,0,z,30,3,240);const s=60/GQ.dyn;pedLim(1);swapDraw(dynCast,shCamD,shRTd);pedLim(0);if(!shRTd.cmp){setCompare(shRTd);shRTd.cmp=1}U.uShD.value=shRTd.depthTexture;U.uShDM.value.multiplyMatrices(shCamD.projectionMatrix,shCamD.matrixWorldInverse);U.uShT.value.y=1/GQ.dyn;U.uShT.value.w=.06/240}

/* ---------- 映り込み：周囲360°（車やガラス用）と、路面の鏡 ---------- */
let envA,envB_,envCam,envI=0,envFace=0,reflRT,mirCam=new T.PerspectiveCamera();
mirCam.layers.set(1);
function initEnv(){const mk=()=>new T.WebGLCubeRenderTarget(GQ.env,{type:T.HalfFloatType,format:T.RGBAFormat,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter});envA=mk();envB_=mk();envCam=new T.CubeCamera(.5,1500,envA);for(const c of envCam.children)c.layers.set(1);U.uEnv.value=envB_.texture}
const pedLim=n=>{for(const k of pedM)k.m.count=(n?k.n1:k.n2)|0};
function envStep(x,y,z,all){const n=all?6:1,hid=(GQ.fast?dynCast.concat(heroG):[heroG]).filter(o=>o.visible);for(const o of hid)o.visible=false;for(let i=0;i<n;i++){const rt=envI?envB_:envA,f=envFace;if(f===0){envCam.position.set(x,y,z);envCam.updateMatrixWorld(true)}const g=rt.texture.generateMipmaps;rt.texture.generateMipmaps=f===5;U.uPass.value=1;renderer.setRenderTarget(rt,f);renderer.render(scene,envCam.children[f]);rt.texture.generateMipmaps=true;U.uPass.value=0;envFace=(f+1)%6;if(envFace===0){U.uEnv.value=rt.texture;envI^=1}}for(const o of hid)o.visible=true}
const _bias=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function drawMirror(){const c=camera,Y=.06;mirCam.matrixAutoUpdate=false;const m=new T.Matrix4().set(1,0,0,0,0,-1,0,2*Y,0,0,1,0,0,0,0,1);mirCam.matrixWorld.multiplyMatrices(m,c.matrixWorld);
  // 上下をひっくり返した分、画面の上下も入れ替えて面の表裏を保つ
  mirCam.matrixWorld.multiply(new T.Matrix4().makeScale(1,-1,1));mirCam.matrixWorldInverse.copy(mirCam.matrixWorld).invert();mirCam.projectionMatrix.copy(c.projectionMatrix);const pe=mirCam.projectionMatrix.elements;pe[9]*=-1;
  U.uReflM.value.copy(_bias).multiply(mirCam.projectionMatrix).multiply(mirCam.matrixWorldInverse);
  // 路面より下を切り取る
  const n=V3(0,1,0).transformDirection(mirCam.matrixWorldInverse),p=V3(0,Y,0).applyMatrix4(mirCam.matrixWorldInverse),q=V4(n.x,n.y,n.z,-p.dot(n)),s=V4((Math.sign(q.x)+pe[8])/pe[0],(Math.sign(q.y)+pe[9])/pe[5],-1,(1+pe[10])/pe[14]);q.multiplyScalar(2/q.dot(s));pe[2]=q.x;pe[6]=q.y;pe[10]=q.z+1;pe[14]=q.w;
  mirCam.projectionMatrixInverse.copy(mirCam.projectionMatrix).invert();mirCam.updateMatrixWorld=()=>{};U.uPass.value=1;U.uRefl.value=null;pedLim(1);renderer.setRenderTarget(reflRT);renderer.render(scene,mirCam);pedLim(0);U.uPass.value=0;U.uRefl.value=reflRT.texture}

/* ---------- 仕上げ：陰り(AO)・光のにじみ・写真の色 ---------- */
let adA,adB,adN=0,mainRT,aoRT,aoRT2,ldrRT,bl=[],pm={},pw=0,ph=0;
function initPost(){const D=n=>({value:n});
  pm.ao=PM(`uniform sampler2D d;uniform mat4 pi;uniform vec2 px;uniform float k;vec3 P(vec2 u){vec4 q=pi*vec4(vec3(u,texture2D(d,u).r)*2.-1.,1.);return q.xyz/q.w;}
void main(){float z=texture2D(d,v).r;if(z>=.99999){gl_FragColor=vec4(1.);return;}vec3 p=P(v),a=P(v+vec2(px.x,0.))-p,b=p-P(v-vec2(px.x,0.)),c=P(v+vec2(0.,px.y))-p,e=p-P(v-vec2(0.,px.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));
float R=1.1,r=min(R*k/-p.z,.22);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,s=0.;
for(int i=0;i<10;i++){float t=(float(i)+.5)/10.,an=float(i)*2.39996+j;vec2 u=v+vec2(cos(an),sin(an)*px.y/px.x)*r*t*t*1.0;vec3 w=P(u)-p;float dd=dot(w,w);s+=max(0.,dot(w,n)-.02-.0012*-p.z)/(dd+.05)*step(dd,R*R*4.);}
float ao=clamp(1.-s*.20,0.,1.);ao=mix(ao*ao,1.,smoothstep(45.,110.,-p.z));gl_FragColor=vec4(ao,-p.z/200.,0.,1.);}`,{d:D(null),pi:D(new T.Matrix4()),px:D(V2()),k:D(1)});
  pm.aob=PM(`uniform sampler2D t;uniform vec2 s;void main(){vec2 c=texture2D(t,v).rg;float a=0.,w=0.;for(int i=-3;i<=3;i++){vec2 q=texture2D(t,v+s*float(i)).rg;float k=exp(-abs(q.g-c.g)*260.)*exp(-float(i*i)*.12);a+=q.r*k;w+=k;}gl_FragColor=vec4(a/w,c.g,0.,1.);}`,{t:D(null),s:D(V2())});
  pm.dn=PM(`uniform sampler2D t;uniform vec2 p;uniform float f;vec3 S(vec2 o){vec3 c=min(texture2D(t,v+o*p).rgb,vec3(40.));return f>.5?c/(1.+max(c.r,max(c.g,c.b))*.25):c;}
void main(){vec3 c=S(vec2(0.))*.25+(S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.)))*.125+(S(vec2(-2.,0.))+S(vec2(2.,0.))+S(vec2(0.,-2.))+S(vec2(0.,2.)))*.0625;gl_FragColor=vec4(c,1.);}`,{t:D(null),p:D(V2()),f:D(0)});
  pm.up=PM(`uniform sampler2D t,b;uniform vec2 p;uniform float k;void main(){vec3 c=texture2D(t,v).rgb*4.;c+=(texture2D(t,v+vec2(p.x,0.)).rgb+texture2D(t,v-vec2(p.x,0.)).rgb+texture2D(t,v+vec2(0.,p.y)).rgb+texture2D(t,v-vec2(0.,p.y)).rgb)*2.+texture2D(t,v+p).rgb+texture2D(t,v-p).rgb+texture2D(t,v+vec2(p.x,-p.y)).rgb+texture2D(t,v+vec2(-p.x,p.y)).rgb;gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*k,1.);}`,{t:D(null),b:D(null),p:D(V2()),k:D(1)});
  pm.fin=PM(`uniform sampler2D t,b,o,dp,ad;uniform vec2 ae;uniform float ex,bk,ak,ti,vg,sat;uniform vec3 lf,gn;uniform vec4 sun;uniform vec3 sc;
vec3 agx(vec3 c){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);
c=A*c;c=clamp((log2(max(c,vec3(1e-10)))+12.47393)/16.5,0.,1.);vec3 x=c,x2=x*x,x4=x2*x2;c=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;float l=dot(c,vec3(.2126,.7152,.0722));c=pow(max(c,vec3(0.)),vec3(1.28));c=l*.0+mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,sat);c=B*c;return clamp(c,0.,1.);}
void main(){vec2 q=v-.5;vec3 c=texture2D(t,v).rgb;
#ifdef AO
float a=texture2D(o,v).r;float lm=max(c.r,max(c.g,c.b));c*=mix(1.,a,ak*(1.-smoothstep(1.5,5.,lm)));
#endif
#ifdef BLOOM
vec3 g=texture2D(b,v).rgb*.22;c=mix(c,g,bk);
if(sun.w>0.){vec2 d=(sun.xy-v)/14.;float s=0.,w=1.,h=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00583))));vec2 u=v+d*h;for(int i=0;i<13;i++){s+=step(.99999,texture2D(dp,u).r)*w;w*=.93;u+=d;}float m=1.-smoothstep(0.,.95,length((sun.xy-v)*vec2(sun.z,1.)));c+=sc*s*.075*m*m*sun.w;}
#endif
c*=ex*clamp(pow(ae.x/max(texture2D(ad,vec2(.5)).r,.002),ae.y),.36,1.7);c=agx(c);c=c*gn+lf*(1.-c);float vv=1.-dot(q,q)*vg;c*=vv;c+=(fract(sin(dot(gl_FragCoord.xy+ti,vec2(12.9898,78.233)))*43758.5453)-.5)*.016;gl_FragColor=vec4(clamp(c,0.,1.),1.);}`,{t:D(null),b:D(null),o:D(null),dp:D(null),ad:D(null),ae:D(V2(.5,.6)),ex:D(1),bk:D(.08),ak:D(.9),ti:D(0),vg:D(.42),sat:D(1.22),lf:D(V3()),gn:D(V3(1,1,1)),sun:D(V4()),sc:D(V3())});
  // 目が慣れるように、画面の明るさに合わせて露出を変える
  pm.ad=PM(`uniform sampler2D t,p;uniform float k;void main(){float s=0.,w=0.;for(int y=0;y<6;y++)for(int x=0;x<6;x++){vec2 u=(vec2(float(x),float(y))+.5)/6.;float q=1.2-length((u-vec2(.5,.45))*vec2(1.,1.3));vec3 c=texture2D(t,u).rgb;s+=log(dot(c,vec3(.3,.6,.1))+.002)*q;w+=q;}float l=exp(s/w);float o=texture2D(p,vec2(.5)).r;gl_FragColor=vec4(k>.99?l:mix(o,l,k),0.,0.,1.);}`,{t:D(null),p:D(null),k:D(1)});adA=RT(1,1,{minFilter:T.NearestFilter,magFilter:T.NearestFilter});adB=RT(1,1,{minFilter:T.NearestFilter,magFilter:T.NearestFilter});
  pm.fx=PM(`uniform sampler2D t;uniform vec2 p;float L(vec3 c){return dot(c,vec3(.299,.587,.114));}void main(){vec3 m=texture2D(t,v).rgb,nw=texture2D(t,v+vec2(-1.,1.)*p).rgb,ne=texture2D(t,v+p).rgb,sw=texture2D(t,v-p).rgb,se=texture2D(t,v+vec2(1.,-1.)*p).rgb;float M=L(m),a=L(nw),b=L(ne),c=L(sw),d=L(se),lo=min(M,min(min(a,b),min(c,d))),hi=max(M,max(max(a,b),max(c,d)));
vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float r=max((a+b+c+d)*.03125,.0078),i=1./(min(abs(g.x),abs(g.y))+r);g=clamp(g*i,-8.,8.)*p;vec3 A=.5*(texture2D(t,v+g*(1./3.-.5)).rgb+texture2D(t,v+g*(2./3.-.5)).rgb),B=A*.5+.25*(texture2D(t,v-g*.5).rgb+texture2D(t,v+g*.5).rgb);float l=L(B);vec3 o=(l<lo||l>hi)?A:B;if(hi-lo<.045)o=m;
vec3 bl=(nw+ne+sw+se)*.25;o+=clamp((m-bl)*.28,-.05,.05);gl_FragColor=vec4(clamp(o,0.,1.),1.);}`,{t:D(null),p:D(V2())})}
let msMax=-1;
function sizePost(w,h){w=max(2,w|0);h=max(2,h|0);if(w===pw&&h===ph&&mainRT&&mainRT.q===JSON.stringify(GQ))return;pw=w;ph=h;for(const r of[mainRT,aoRT,aoRT2,ldrRT,reflRT,...bl])r&&r.dispose();
  const o={type:T.HalfFloatType,format:T.RGBAFormat,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false,stencilBuffer:false,depthBuffer:true};const mk=n=>{const t=n>1&&T.WebGLMultisampleRenderTarget?new T.WebGLMultisampleRenderTarget(w,h,o):new T.WebGLRenderTarget(w,h,o);if(n>1)t.samples=n;t.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType);return t};
  // 機種によって使えるなめらかさ（MSAA）が違うので、確かめてから使う
  const gl=renderer.getContext();if(msMax<0){let a=null;try{a=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES)}catch(e){}msMax=a&&a.length?max(...a):0}
  let ns=min(GQ.msaa,msMax);mainRT=mk(ns);if(ns>1){renderer.setRenderTarget(mainRT);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){mainRT.dispose();msMax=0;mainRT=mk(0)}renderer.setRenderTarget(null)}mainRT.q=JSON.stringify(GQ);
  const hw=max(2,w>>1),hh=max(2,h>>1),b={type:T.UnsignedByteType};aoRT=RT(hw,hh,{type:T.HalfFloatType});aoRT2=RT(hw,hh,{type:T.HalfFloatType});ldrRT=RT(w,h,b);reflRT=GQ.refl?RT(max(2,w*GQ.refl|0),max(2,h*GQ.refl|0),{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,depthBuffer:true}):null;U.uRefl.value=reflRT?reflRT.texture:null;U.uReflK.value=reflRT?1:0;
  bl=[];let x=hw,y=hh;for(let i=0;i<6&&min(x,y)>6;i++){bl.push(RT(x,y));bl[bl.length-1].u=RT(x,y);x>>=1;y>>=1}
  const F=pm.fin.defines||(pm.fin.defines={});delete F.AO;delete F.BLOOM;if(GQ.ao)F.AO=1;if(GQ.bloom)F.BLOOM=1;pm.fin.needsUpdate=true}
const GRADE={ex:1,bk:.06,sat:1.2,lf:V3(),gn:V3(1,1,1),vg:.42,ray:0,sc:V3()};
let envT_=0;const _sp=V3();
function draw(){const r=renderer;r.info.reset();scene.updateMatrixWorld();r.setClearColor(0,1);
  const cx=menuOpen?camera.position.x+camF.x*70:me.x+camF.x*24,cz=menuOpen?camera.position.z+camF.z*70:me.z+camF.z*24;const ch=updateRegion(menuOpen?cx:me.x+camF.x*40,menuOpen?cz:me.z+camF.z*40);updateDyn(menuOpen?cx:me.x+camF.x*12,menuOpen?cz:me.z+camF.z*12);
  const hv=heroG.visible;if(GQ.env){heroG.visible=false;const ex=menuOpen?cx:me.x,ez=menuOpen?cz:me.z;if(ch||envT_===0){envStep(ex,1.7,ez,1);envStep(ex,1.7,ez,1);envT_=1}else if(++envT_%GQ.envN===0)envStep(ex,1.7,ez);heroG.visible=hv}
  camera.updateMatrixWorld();if(reflRT&&camera.position.y<60)drawMirror();
  r.setRenderTarget(mainRT);r.render(scene,camera);
  if(GQ.ao){const u=pm.ao.uniforms;u.d.value=mainRT.depthTexture;u.pi.value.copy(camera.projectionMatrixInverse);u.px.value.set(1/aoRT.width,1/aoRT.height);u.k.value=camera.projectionMatrix.elements[0]*.5;blit(pm.ao,aoRT);const b=pm.aob.uniforms;b.t.value=aoRT.texture;b.s.value.set(1/aoRT.width,0);blit(pm.aob,aoRT2);b.t.value=aoRT2.texture;b.s.value.set(0,1/aoRT.height);blit(pm.aob,aoRT)}
  if(GQ.bloom){let s=mainRT.texture,sw=pw,sh=ph;const d=pm.dn.uniforms;bl.forEach((t,i)=>{d.t.value=s;d.p.value.set(1/sw,1/sh);d.f.value=i?0:1;blit(pm.dn,t);s=t.texture;sw=t.width;sh=t.height});const u=pm.up.uniforms;let p=bl[bl.length-1];for(let i=bl.length-2;i>=0;i--){u.t.value=p.texture;u.b.value=bl[i].texture;u.p.value.set(1/p.width,1/p.height);u.k.value=.85;blit(pm.up,bl[i].u);p=bl[i].u}pm.fin.uniforms.b.value=p.texture;const a=pm.ad.uniforms;a.t.value=bl[min(3,bl.length-1)].texture;a.p.value=adA.texture;a.k.value=envT_<=2?1:.05;blit(pm.ad,adB);[adA,adB]=[adB,adA];pm.fin.uniforms.ad.value=adA.texture;pm.fin.uniforms.ae.value.set(...GRADE.ae)}
  const f=pm.fin.uniforms;f.t.value=mainRT.texture;f.o.value=aoRT.texture;f.dp.value=mainRT.depthTexture;f.ex.value=GRADE.ex*fade;f.bk.value=GRADE.bk;f.sat.value=GRADE.sat;f.lf.value.copy(GRADE.lf);f.gn.value.copy(GRADE.gn);f.vg.value=GRADE.vg;f.ti.value=(U.uTime.value*60%97);
  _sp.copy(U.uSunD.value).multiplyScalar(900).add(camera.position).project(camera);const vis=_sp.z<1&&abs(_sp.x)<1.6&&abs(_sp.y)<1.6&&U.uSunD.value.dot(camera.getWorldDirection(V3()))>0;f.sun.value.set(_sp.x*.5+.5,_sp.y*.5+.5,pw/ph,vis?GRADE.ray:0);f.sc.value.copy(GRADE.sc);
  if(GQ.fxaa){blit(pm.fin,ldrRT);pm.fx.uniforms.t.value=ldrRT.texture;pm.fx.uniforms.p.value.set(1/pw,1/ph);blit(pm.fx,null)}else blit(pm.fin,null)}
