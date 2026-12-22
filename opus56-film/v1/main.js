import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=1920,H=1080,N=16000,FOV=35,PX=H/(2*20*Math.tan(FOV*Math.PI/360));
await Promise.all([['900 50px JP','考書動。か業務自化操作倍科学研究設計'],['500 50px JP','映像も音'],['900 50px IT','5.6'],['600 50px IT','Claude']].map(a=>document.fonts.load(...a)));
let seed=7;const R=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const io=u=>u<.5?16*u**5:1-(-2*u+2)**5/2,out=u=>1-(1-u)**4,TAU=Math.PI*2;
const lin=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
const IV=lin('#f3ece0'),CLAY=lin('#e06a3e'),SAND=lin('#c9a77c'),SAGE=lin('#7f9a86'),BLUE=lin('#6d8fb0'),INK=lin('#2a211c');
const rnd=Array.from({length:N},()=>[R(),R(),R(),R()]);

// ---------- text
const PROMPT='すごさが伝わる、かっこいい動画を15秒で作って';
const tc=document.createElement('canvas');tc.width=W;tc.height=H;const g=tc.getContext('2d');
const PF='500 58px JP';g.font=PF;const pw=g.measureText(PROMPT).width,PL=(W-pw)/2-20;
const typed=t=>Math.floor(cl((t-.2)/1.1)*PROMPT.length+1e-6);
const cursorX=t=>{g.font=PF;return(PL+g.measureText(PROMPT.slice(0,typed(t))).width+26-W/2)/PX};

// ---------- formations: write [px,py,pz, sx,sy,sz, ax(rot y),az(rot z), r,g,b, glow] to o
const FA=(i,t,o)=>{const a=i%16,b=(i>>4)%40,c=(i/640)|0;const u=io(cl((t-1.55)/.42));
 const k=mix(1,4.6,u),w=.36*k/16,h=.86*k/40,d=.36*k/25,x=(a-7.5)*w,y=(b-19.5)*h,z=(c-12)*d,r=u*u*1.9,C=Math.cos(r),S=Math.sin(r);
 const blink=t<.2?(t<.1?0:1):1,gap=mix(1.01,.86,u);
 o[0]=mix(cursorX(t),0,u)+x*C+z*S;o[1]=y;o[2]=-x*S+z*C;o[3]=w*gap*blink;o[4]=h*gap*blink;o[5]=d*gap*blink;o[6]=r;o[7]=0;
 o[8]=CLAY[0];o[9]=CLAY[1];o[10]=CLAY[2];o[11]=mix(1.1,.55,u)};
const rings=Array.from({length:15},(_,k)=>({r:2.1+k*.42+(k%3)*.12,ax:R()*TAU,tilt:R()*1.5+.2,sp:(k%2?1:-1)*(2.6-k*.1),col:[IV,SAND,IV,CLAY,IV][k%5]}));
const FB=(i,t,o)=>{const q=rnd[i];if(i<2200){const y=1-2*(i+.5)/2200,rr=Math.sqrt(1-y*y),a=i*2.39996+t*1.4,p=1.15+.14*Math.sin(y*9+t*11)+.1*Math.sin(a*3+t*7);
  o[0]=Math.cos(a)*rr*p;o[1]=y*p;o[2]=Math.sin(a)*rr*p;o[3]=o[4]=o[5]=.062;o[6]=-a;o[7]=0;o[8]=CLAY[0];o[9]=CLAY[1];o[10]=CLAY[2];o[11]=1.5+Math.sin(y*9+t*11);return}
 const k=i%15,g=rings[k],a=q[0]*TAU+t*g.sp,lane=((q[1]*5|0)-2)*.085,ly=((q[2]*3|0)-1)*.085,r=g.r+lane;
 let x=Math.cos(a)*r,y=ly,z=Math.sin(a)*r;const T=g.tilt+t*.35*(k%2?1:-1),c=Math.cos(T),s=Math.sin(T);[y,z]=[y*c-z*s,y*s+z*c];const A=g.ax+t*.5,C=Math.cos(A),S=Math.sin(A);[x,z]=[x*C+z*S,-x*S+z*C];
 o[0]=x;o[1]=y;o[2]=z;o[3]=.07;o[4]=.07;o[5]=.07+q[3]*.06;o[6]=-a+A;o[7]=T;o[8]=g.col[0];o[9]=g.col[1];o[10]=g.col[2];
 o[11]=1.25*Math.pow(.5+.5*Math.cos(a*2-t*9+k),14)};
// code page -> city
const cells=[],CP=.34,LS=.95,LN=42;{let ind=0;for(let l=0;l<LN;l++){if(l%9==8)continue;ind=cl(ind+[0,2,2,-2,0,-2,3][R()*7|0],0,12);let x=ind+(R()*2|0);const n=2+(R()*6|0);for(let k=0;k<n;k++){const w=2+(R()*8|0);if(x+w>66)break;const col=[IV,IV,CLAY,SAND,SAGE,BLUE][R()*6|0],h=4+(R()**2.4*34|0);for(let j=0;j<w;j++)cells.push([x+j,l,h,col]);x+=w+1}}}
const FCd=[];{let f=1;const tot=cells.reduce((s,c)=>s+c[2],0);f=N/tot;for(const c of cells){const h=Math.max(2,Math.floor(c[2]*f));for(let j=0;j<h&&FCd.length<N;j++)FCd.push([c[0],c[1],j,c[3]])}while(FCd.length<N)FCd.push(null);
 for(let i=N-1;i>0;i--){const j=R()*(i+1)|0;[FCd[i],FCd[j]]=[FCd[j],FCd[i]]}}
const FC=(i,t,o)=>{const d=FCd[i];if(!d){o.fill(0);return}const x=(d[0]-24)*CP,z=(d[1]-LN/2)*LS+(d[1]>8?.55:-.55),dist=Math.hypot(x,z);
 const e=out(cl((t-4.55-dist*.018)/.55));o[0]=x;o[1]=d[2]*CP*e+.1;o[2]=z;o[3]=o[5]=.3;o[4]=mix(.06,.3,e);o[6]=o[7]=0;o[8]=d[3][0];o[9]=d[3][1];o[10]=d[3][2];
 const scan=Math.exp(-(((x+13)-(t-4.05)*44)**2)*.25);const run=Math.pow(.5+.5*Math.sin(d[2]*.55-t*16+d[1]*1.7),24);
 o[11]=mix(.32+scan*2,run*2.2+(rnd[i][0]>.965?1.8:0),e)};
const FD=(i,t,o)=>{if(i>=15876){o.fill(0);return}const a=i%126,b=(i/126)|0,x=(a-62.5)*.31,z=(b-62.5)*.31,r=Math.hypot(x,z),s=(t-5.95)*15;
 let h=0,gl=0;for(let k=0;k<3;k++){const q=r-(s-k*5.2);if(s-k*5.2>0){const e=Math.exp(-q*q*.32);h+=e*(3.1-k*.4)*Math.exp(-r*.035);gl+=e}}
 h+=.35*Math.sin(x*.7+t*4)*Math.cos(z*.6-t*3);const H2=.5+Math.max(0,h+.4);
 o[0]=x;o[1]=H2/2-1;o[2]=z;o[3]=o[5]=.27;o[4]=H2;o[6]=o[7]=0;const m=cl(gl*1.1);o[8]=mix(IV[0]*.55,CLAY[0],m);o[9]=mix(IV[1]*.55,CLAY[1],m);o[10]=mix(IV[2]*.55,CLAY[2],m);o[11]=gl*gl*1.1};
const EP=.126,ED=[];{const c=document.createElement('canvas');c.width=112;c.height=60;const x=c.getContext('2d',{willReadFrequently:true});x.font='900 57px IT';x.textAlign='center';x.textBaseline='alphabetic';x.fillText('5.6',56,50);const d=x.getImageData(0,0,112,60).data,p=[];let y0=99,y1=0;
 for(let y=0;y<60;y++)for(let X=0;X<112;X++)if(d[(y*112+X)*4+3]>127){p.push([X,y]);y0=Math.min(y0,y);y1=Math.max(y1,y)}
 const D=Math.min(9,Math.floor(15000/p.length));window.info={cells:p.length,D};for(const q of p)for(let k=0;k<D;k++)ED.push([(q[0]-55.5)*EP,((y0+y1)/2-q[1])*EP,-k*EP,k]);
 while(ED.length<N)ED.push(null);for(let i=N-1;i>0;i--){const j=R()*(i+1)|0;[ED[i],ED[j]]=[ED[j],ED[i]]}}
const FE=(i,t,o)=>{const d=ED[i],q=rnd[i],s=t-13;if(!d){if(q[2]>.22){o.fill(0);return}const a=q[0]*TAU,r=6.5+q[1]*8*out(cl(s/1.2+.2)),z=q[2]*30-6;o[0]=(q[0]<.5?-1:1)*(r-.6)+Math.sin(s*.3+q[1]*9)*.3;o[1]=(q[3]*7.7%1-.5)*13+s*.15;o[2]=z;const w=.04+q[3]**3*.2;o[3]=o[4]=o[5]=w;o[6]=q[0]*9+s;o[7]=q[1]*9+s*.7;o[8]=IV[0];o[9]=IV[1];o[10]=IV[2];o[11]=.05;return}
 const r=Math.hypot(d[0],d[1]),wv=s>0?Math.exp(-((r-s*9)**2)*.8)*Math.exp(-s*1.2):0;const sw=Math.exp(-((d[0]+d[1]*.5-(s-1)*13+4)**2)*.9);
 o[0]=d[0];o[1]=d[1]+.1;o[2]=d[2]+wv*1.5*(1-d[3]*.06)+sw*.22;o[3]=o[4]=o[5]=EP*.93;o[6]=o[7]=0;const c=d[3]==0?IV:INK;o[8]=c[0];o[9]=c[1];o[10]=c[2];o[11]=d[3]==0?.1+sw*.3:0};

// ---------- data charts (Anthropic official figures, Opus 5.5 -> 5.6)
const GREY=lin('#94897c'),BASE=-3.75,TILE=lin('#3a302a');
const perm=Array.from({length:N},(_,i)=>i);for(let i=N-1;i>0;i--){const j=R()*(i+1)|0;[perm[i],perm[j]]=[perm[j],perm[i]]}
const mkChart=(t0,full,w,n,bars)=>{const L=[];bars.forEach((b,bi)=>{const h=b.v/100*full,lv=Math.round(h/(w/n)),ph=h/lv,pw=w/n;
  for(let j=0;j<lv;j++)for(let a=0;a<n;a++)for(let c=0;c<n;c++)L.push([b.x+(a-(n-1)/2)*pw,(j+.5)*ph,(c-(n-1)/2)*pw,pw*.93,ph*.93,b.n?CLAY:GREY,b.n,h,a==0||a==n-1||c==n-1||j==lv-1])});
 if(L.length>N)throw Error('too many '+L.length);const bn=L.length;
 for(let i=0;L.length<N&&i<6000;i++){const a=i%100,b=(i/100)|0;L.push([(a-49.5)*.42,-.1,(b-40)*.42,.38,.08,TILE,-1,0,1])}
 while(L.length<N)L.push(null);return{t0,full,bars,L,bn}};
const grow=(G,n,t)=>out(cl((t-G.t0-.12-(n>0?.12:0))/(n>0?.75:.5)));
const chartF=G=>(i,t,o)=>{const d=G.L[perm[i]];if(!d||(!d[8])){o.fill(0);return}
 o[0]=d[0];o[2]=d[2];o[3]=o[5]=d[3];o[6]=o[7]=0;o[8]=d[5][0];o[9]=d[5][1];o[10]=d[5][2];
 if(d[6]<0){const q=Math.hypot(d[0]-3,d[2]),w=Math.exp(-((q-(t-G.t0-.3)*16)**2)*.25);o[1]=BASE+d[1]+w*.35;o[4]=d[4];o[11]=w*3;return}
 const e=grow(G,d[6],t),H=d[7]*e;o[1]=BASE+d[1]*e;o[4]=d[4]*e;const sw=Math.exp(-((d[1]*e-((t-G.t0-.5)*11))**2)*.7);o[11]=d[6]?.42+sw*1.2:.1+sw*.25};
const G1=mkChart(7,8.2,2.3,13,[{x:3,v:27,n:0},{x:6.6,v:63,n:1}]),G2=mkChart(9,8.2,2.3,13,[{x:3,v:39.4,n:0},{x:6.6,v:82.2,n:1}]);
const G3=mkChart(10.5,5.8,1.35,8,[[-6.3,58.7,79.3],[0,65.3,91.4],[6.3,47.3,57.6]].flatMap(([x,a,b])=>[{x:x-.95,v:a,n:0},{x:x+.95,v:b,n:1}]));
const FG1=chartF(G1),FG2=chartF(G2),FG3=chartF(G3);
const trans=[[2,FA,FB,.02,.12,.75],[3.72,FB,FC,0,.12,.36],[5.86,FC,FD,0,.12,.36],[6.78,FD,FG1,0,.14,.36],[8.72,FG1,FG2,0,.12,.34],[10.2,FG2,FG3,0,.12,.34],[12.48,FG3,FE,0,.16,.36]];
const P=new Float32Array(12),Q=new Float32Array(12);
function state(i,t){const q=rnd[i];for(let k=trans.length-1;k>=0;k--){const[T,A,B,,dl,du]=trans[k];const u=(t-T-q[3]*dl)/du;if(u<=0)continue;
  if(u>=1){B(i,t,P);return}
  const e=k==0?out(u):io(u);A(i,k==0?2:t,P);B(i,t,Q);const m=Math.sin(Math.PI*e);
  let bx=0,by=0,bz=0;if(k==0){const n=Math.hypot(P[0],P[1],P[2])+.01,f=m*(3+q[0]*8);bx=P[0]/n*f+(q[1]-.5)*3*m;by=P[1]/n*f+(q[2]-.5)*3*m;bz=P[2]/n*f+m*q[1]*7}
  else{const a=q[0]*TAU,f=m*1.6;bx=Math.cos(a)*f;by=Math.sin(a)*f+(k==2?0:0);bz=(q[1]-.5)*f*2}
  for(let j=0;j<12;j++)P[j]=mix(P[j],Q[j],e);P[0]+=bx;P[1]+=by;P[2]+=bz;P[6]+=m*q[1]*2.4;P[7]+=m*q[2]*2.4;if(k){const z=1-.62*m;P[3]*=z;P[4]=Math.min(P[4],mix(P[4],.35,m))*z;P[5]*=z}return}
 FA(i,t,P)}

// ---------- three
const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setSize(W,H,false);document.body.append(r.domElement);
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;r.toneMapping=THREE.NoToneMapping;r.setClearColor(0,0);r.autoClear=false;
const sc=new THREE.Scene();sc.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.22;
sc.fog=new THREE.Fog(new THREE.Color('#0e0b0a'),14,46);
const key=new THREE.DirectionalLight('#ffe9d2',2.6);key.castShadow=true;key.shadow.mapSize.set(1536,1536);Object.assign(key.shadow.camera,{left:-15,right:15,top:15,bottom:-15,near:1,far:70});key.shadow.bias=-.0006;key.shadow.normalBias=.02;sc.add(key,key.target);
const rim=new THREE.DirectionalLight('#ff8a5c',1.5);rim.position.set(-8,3,-10);sc.add(rim);
const mat=new THREE.MeshStandardMaterial({roughness:.42,metalness:.1});
mat.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float glow;varying float vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=glow;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vG;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vColor.rgb*vG;')};
const geo=new THREE.BoxGeometry(1,1,1),glow=new THREE.InstancedBufferAttribute(new Float32Array(N),1);geo.setAttribute('glow',glow);
const im=new THREE.InstancedMesh(geo,mat,N);im.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(N*3),3);im.castShadow=im.receiveShadow=true;im.frustumCulled=false;sc.add(im);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.MeshStandardMaterial({color:'#1a1512',roughness:.35,metalness:.3}));floor.rotation.x=-Math.PI/2;floor.position.y=-.06;floor.receiveShadow=true;sc.add(floor);
const M=im.instanceMatrix.array,Cc=im.instanceColor.array;
function fill(t){for(let i=0;i<N;i++){state(i,t);const cy=Math.cos(P[6]),sy=Math.sin(P[6]),cz=Math.cos(P[7]),sz=Math.sin(P[7]),m=i*16;
 M[m]=cy*cz*P[3];M[m+1]=sz*P[3];M[m+2]=-sy*cz*P[3];M[m+4]=-cy*sz*P[4];M[m+5]=cz*P[4];M[m+6]=sy*sz*P[4];M[m+8]=sy*P[5];M[m+9]=0;M[m+10]=cy*P[5];M[m+12]=P[0];M[m+13]=P[1];M[m+14]=P[2];M[m+15]=1;
 Cc[i*3]=P[8];Cc[i*3+1]=P[9];Cc[i*3+2]=P[10];glow.array[i]=P[11]}im.instanceMatrix.needsUpdate=im.instanceColor.needsUpdate=glow.needsUpdate=true}

const cam=new THREE.PerspectiveCamera(FOV,W/H,.05,200),V=(x,y,z)=>new THREE.Vector3(x,y,z),m4=new THREE.Matrix4();
const look=(p,t,up=V(0,1,0),fov=FOV)=>({p,q:new THREE.Quaternion().setFromRotationMatrix(m4.lookAt(p,t,up)),fov});
const SZ=(8-LN/2)*LS;
const gc=(t0,a0,v,dy=0)=>t=>{const a=a0+v*(t-t0),d=23-(t-t0)*.35;return look(V(Math.sin(a)*d,1.6-dy,Math.cos(a)*d),V(0,.1-dy,0),V(0,1,0),29)};
const cams=[t=>look(V(0,0,20),V(0,0,0)),
 t=>{const s=t-2,a=.15+s*.55,d=19-out(cl(s/2))*5;return look(V(Math.sin(a)*d,2.2+s*1.3,Math.cos(a)*d),V(-1.2,-.2,0),V(Math.sin(s*.12),1,0),40)},
 t=>{const y=25-(t-3.8)*2.2;return look(V(-1.5,y,0),V(-1.5,0,0),V(.12,0,-1),36)},
 t=>{const s=t-4.9;return look(V(-17+s*11,8.6-s*4.2,SZ+.4),V(-6+s*13,3.2+s*.6,SZ+3.2-s*3),V(0,1,-.1+s*.16),58)},
 t=>{const s=t-5.95,a=.78-s*.3;return look(V(Math.sin(a)*19,4.5+s*5.5,Math.cos(a)*19),V(0,-.6+s*.2,0),V(0,1,0),42)},
 gc(7,-.34,.1),gc(9,-.12,-.1),gc(10.5,.13,-.07,.7),
 t=>{const s=Math.max(0,t-12.9),a=-.75+out(cl(s/2.6))*.42+.02*s;return look(V(Math.sin(a)*17.5,2.6-s*.5,Math.cos(a)*17.5-s*.25),V(0,.25,0),V(0,1,0),34)}];
const cutT=[[1.95,.5],[3.6,.4],[4.6,.5],[5.75,.42],[6.76,.42],[8.7,.4],[10.18,.4],[12.48,.46]];
function camera(t){let c=cams[0](t);cutT.forEach(([T,d],k)=>{if(t>T){const n=cams[k+1](t),u=io(cl((t-T)/d));if(u>=1)c=n;else c={p:c.p.lerp(n.p,u),q:c.q.slerp(n.q,u),fov:mix(c.fov,n.fov,u)}}});
 let sh=0;for(const[T,a]of[[2,.22],[4,.07],[5.05,.06],[6,.12],[7.1,.08],[9.1,.08],[10.6,.06],[13,.2]])if(t>=T)sh+=a*Math.exp(-(t-T)*7);
 cam.position.copy(c.p);cam.quaternion.copy(c.q);cam.fov=c.fov;cam.translateX(sh*Math.sin(t*97));cam.translateY(sh*Math.cos(t*83));cam.updateProjectionMatrix();cam.updateMatrixWorld()}

// ---------- post
const rt=(w,h,d)=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:!!d});
const S0=rt(W,H,1),AC=rt(W,H),b1=[rt(W/4,H/4),rt(W/4,H/4)],b2=[rt(W/16|0,H/16|0),rt(W/16|0,H/16|0)];
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm);
const sm=(u,f,x={})=>new THREE.ShaderMaterial({uniforms:u,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;'+f,depthTest:false,depthWrite:false,...x});
const pass=(m,t)=>{qm.material=m;r.setRenderTarget(t);r.render(qs,qc)};
const add=sm({a:{value:S0.texture},k:{value:1}},'uniform sampler2D a;uniform float k;void main(){gl_FragColor=min(texture2D(a,v),vec4(12.))*k;}',{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneFactor,transparent:true});
const blur=sm({a:{value:null},d:{value:new THREE.Vector2()},th:{value:0}},'uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/22.);vec3 s=texture2D(a,v+d*float(i)).rgb;s*=th>0.?smoothstep(th,th*2.2,max(s.r,max(s.g,s.b))):1.;c+=s*g;w+=g;}gl_FragColor=vec4(c/w,1.);}');
const tt=new THREE.CanvasTexture(tc);tt.colorSpace=THREE.NoColorSpace;tt.generateMipmaps=false;tt.minFilter=THREE.LinearFilter;tt.premultiplyAlpha=true;
const fin=sm({a:{value:AC.texture},b:{value:b1[0].texture},c:{value:b2[0].texture},x:{value:tt},f:{value:0},fl:{value:0},inv:{value:0},ca:{value:0}},`uniform sampler2D a,b,c,x;uniform float f,fl,inv,ca;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 p=v-.5;p.x*=1.777;float l=length(p);vec2 o=(v-.5)*ca*l;vec4 s=texture2D(a,v);s.r=texture2D(a,v+o).r;s.b=texture2D(a,v-o).b;
vec3 bl=texture2D(b,v).rgb*.5+texture2D(c,v).rgb*.55;vec3 col=pow(aces(s.rgb*.95+bl*(1.-inv*.93)),vec3(1./2.2));
vec3 dk=mix(vec3(.082,.066,.058),vec3(.03,.024,.022),smoothstep(0.,1.05,l));vec3 lt=mix(vec3(.90,.475,.33),vec3(.76,.33,.2),smoothstep(.1,1.1,l));
float al=clamp(s.a,0.,1.);col+=mix(dk,lt,inv)*(1.-al);col*=1.-.28*smoothstep(.55,1.1,l)*(1.-inv);col+=fl*vec3(1.,.9,.78);
vec4 T=texture2D(x,v);col=col*(1.-T.a)+T.rgb;col+=(h(gl_FragCoord.xy+f*vec2(17.3,9.1))-.5)*.028;gl_FragColor=vec4(col,1.);}`);

function text(t){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);g.textBaseline='alphabetic';g.textAlign='left';
 if(t<1.95){g.font=PF;g.globalAlpha=1-ss(1.55,1.8,t);g.fillStyle='#f3ece0';const u=io(cl((t-1.55)/.42));g.save();g.translate(W/2,H/2);g.scale(1-u*.9,1-u*.3);g.translate(-W/2,-H/2);g.fillText(PROMPT.slice(0,typed(t)),PL,H/2+21);g.restore();g.globalAlpha=1}
 for(const[s,a,b]of[['考える。',2.25,3.6],['書く。',4,5.72],['動かす。',6.02,7]]){if(t<a||t>b)continue;g.font='900 168px JP';let x=108;[...s].forEach((ch,k)=>{const w=g.measureText(ch).width,u=out(cl((t-a-k*.045)/.32)),v=ss(b-.16,b,t);g.save();g.beginPath();g.rect(x-20,775,w+40,215);g.clip();g.shadowColor='rgba(10,7,6,.75)';g.shadowBlur=34;g.fillStyle=ch=='。'&&s!='動かす。'?'#e8703f':'#f7f1e6';g.fillText(ch,x,950+(1-u)*215-v*215);g.restore();x+=w*(ch=='。'?1:.97)})}
 chartText(t);if(t>=13){const s=t-13;g.textAlign='center';let u=out(cl((s-.18)/.5));g.globalAlpha=u;g.fillStyle='#1c1512';g.font='600 84px IT';g.letterSpacing=mix(24,-1,u)+'px';g.fillText('Claude Opus',W/2,168);g.letterSpacing='0px';
  u=out(cl((s-.5)/.4));g.globalAlpha=u;g.font='500 52px JP';g.fillText('この15秒は、映像も音も、すべてコード。',W/2,960+(1-u)*26);g.globalAlpha=1}}

const pr=(x,y,z)=>{const v=V(x,y,z).project(cam);return[(v.x*.5+.5)*W,(.5-v.y*.5)*H]};
function chartText(t){const IVs='#f7f1e6',MU='#cfc3b3';
 const src=(a,s)=>{g.globalAlpha=a;g.textAlign='left';g.font='500 25px JP';g.fillStyle=MU;g.fillText(s,108,1046);g.globalAlpha=1};
 const val=(G,b,t,a,sz)=>{const e=grow(G,b.n,t),h=b.v/100*G.full*e,[x,y]=pr(b.x,BASE+h,G==G3?.68:1.15);g.globalAlpha=a;g.textAlign='center';g.fillStyle=IVs;g.shadowColor='rgba(10,7,6,.9)';g.shadowBlur=16;
  g.font='900 '+sz+'px IT';g.fillText((b.v*e).toFixed(1)+'%',x,y-(G==G3?26:40));const[X,Y]=pr(b.x,BASE,G==G3?.68:1.15);g.font='600 '+(G==G3?34:42)+'px IT';g.fillStyle=b.n?IVs:MU;g.fillText(G==G3?(b.n?'5.6':'5.5'):(b.n?'Opus 5.6':'Opus 5.5'),X,Y+(G==G3?42:56));g.shadowBlur=0;g.globalAlpha=1};
 for(const[G,end,ja,en,ft]of[[G1,8.86,'業務の自動化','AutomationBench 1.5','出典:Anthropic公式発表(2026年12月21日)'],[G2,10.34,'ロボット操作','RoboDojo Sim','出典:Anthropic公式発表(2026年12月21日)・同社による測定']]){
  if(t<G.t0-.02||t>end)continue;const s=t-G.t0,off=ss(end-.14,end,t),al=1-off,u=k=>out(cl((s-k)/.32));
  for(const b of G.bars)val(G,b,t,al*u(.1),76);
  g.textAlign='left';g.shadowColor='rgba(10,7,6,.9)';g.shadowBlur=24;
  g.globalAlpha=al*u(0);g.fillStyle=IVs;g.font='900 92px JP';g.fillText(ja,104,300+(1-u(0))*40);
  g.globalAlpha=al*u(.05);g.fillStyle=MU;g.font='600 42px IT';g.fillText(en,110,366+(1-u(.05))*40);
  const e=grow(G,1,t),ratio=G.bars[1].v/G.bars[0].v,m=(1+(ratio-1)*e).toFixed(1);
  g.globalAlpha=al*u(.1);g.fillStyle='#ff8250';g.font='900 380px IT';g.letterSpacing='-10px';g.fillText(m,88,720);const w=g.measureText(m).width;g.letterSpacing='0px';g.font='900 170px JP';g.fillText('倍',88+w+14,716);
  g.globalAlpha=al*u(.2);g.fillStyle=IVs;g.font='500 42px JP';g.fillText('Opus 5.5 と比べたスコア',110,812);g.shadowBlur=0;src(al*u(.2),ft)}
 if(t>=10.48&&t<=12.62){const s=t-10.5,al=1-ss(12.46,12.62,t),u=k=>out(cl((s-k)/.32));g.shadowColor='rgba(10,7,6,.9)';g.shadowBlur=20;
  g.textAlign='center';g.globalAlpha=al*u(0);g.fillStyle=IVs;g.font='900 84px JP';g.fillText('ほかの分野も、伸びた。',W/2,142+(1-u(0))*40);g.shadowBlur=0;
  for(const b of G3.bars)val(G3,b,t,al*u(.1),52);
  [['科学研究','Terminal-Bench-Science 0.1'],['3D設計','BenchCAD 2.1 (with tools)'],['コーディング','FrontierCode 2.0 Main']].forEach(([a,b],k)=>{const x=pr((k-1)*6.3,BASE,.68)[0];g.globalAlpha=al*u(.1);g.textAlign='center';g.fillStyle=IVs;g.font='900 46px JP';g.fillText(a,x,964);g.fillStyle=MU;g.font='600 27px IT';g.fillText(b,x,1002)});
  src(al*u(.2),'出典:Anthropic公式発表(2026年12月21日)')}}
window.renderFrame=(n,fps=60,K=6)=>{const t0=n/fps;r.setRenderTarget(AC);r.clear();add.uniforms.k.value=1/K;
 for(let k=0;k<K;k++){let t=t0+(k/K)*.6/fps;fill(t);camera(t);cam.setViewOffset(W,H,((k*.618+.3)%1)-.5,((k*.382+.1)%1)-.5,W,H);
  floor.visible=t>4.15&&t<5.95;const E=t>=12.86,GG=t>6.95&&!E;sc.fog.near=E||GG?90:t>4.9&&t<5.9?6:16;sc.fog.far=E||GG?200:t>4.9&&t<5.9?34:50;sc.environmentIntensity=E?.7:.22;
  im.castShadow=key.castShadow=t>4.4;const f=t>4.7&&t<5.9?V(cam.position.x+8,0,SZ):V(0,0,0);key.target.position.copy(f);key.position.copy(f).add(E?V(7,10,16):V(9,20,11));key.intensity=E?2.2:2.6;
  r.setRenderTarget(S0);r.clear();r.render(sc,cam);pass(add,AC)}
 const B=(s,a,b,th)=>{blur.uniforms.a.value=s.texture;blur.uniforms.th.value=th;blur.uniforms.d.value.set(1.3/a.width,0);pass(blur,b);blur.uniforms.a.value=b.texture;blur.uniforms.th.value=0;blur.uniforms.d.value.set(0,1.3/a.height);pass(blur,a)};
 B(AC,b1[0],b1[1],.85);B(b1[0],b2[0],b2[1],0);
 text(t0);tt.needsUpdate=true;const u=fin.uniforms;u.f.value=n;u.inv.value=t0>=13?1:0;let fl=0;for(const[T,a]of[[2,.5],[4,.12],[6,.14],[7.1,.08],[9.1,.08],[10.6,.06],[13,.38]])if(t0>=T-1e-4)fl+=a*Math.exp(-(t0-T)*13);u.fl.value=fl;u.ca.value=.004+fl*.03;
 pass(fin,null);return r.domElement.toDataURL('image/jpeg',.97)};
window.ready=1;
