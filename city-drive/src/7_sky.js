/* ---------- 7. 空と時間 ---------- */
/* 空は写真（CC0）。A=太陽の方角、el=高さ、sun=日ざし、mul=空の明るさ */
const TIMES=[
 {n:'朝',k:'m',el:32.4,sun:[13.4,11.9,8.6],mul:[1,1,1],bnc:[1.9,1.75,1.4],fog:[.62,.78,.98],fogS:[1.9,1.7,1.35],fd:.00055,night:0,head:0,wet:.22,lit:.10,disk:[90,80,60],
  g:{ae:[.5,.62],ex:.98,bk:.10,sat:1.24,lf:[0,.001,.003],gn:[1.01,1,.985],vg:.40,ray:.5,sc:[1,.86,.6]}},
 {n:'夕方',k:'e',el:8.2,sun:[11.5,5.2,1.7],mul:[1,.93,.86],bnc:[.62,.50,.50],fog:[.62,.54,.62],fogS:[4.4,2.0,.72],fd:.0009,night:.42,head:.35,wet:.55,lit:.42,disk:[70,34,9],
  g:{ae:[.35,.5],ex:1.45,bk:.16,sat:1.26,lf:[.004,.001,.005],gn:[1.02,.995,.965],vg:.48,ray:1.5,sc:[1.5,.72,.25]}},
 {n:'夜',k:'n',el:41.5,sun:[.13,.17,.27],mul:[.008,.012,.012],bnc:[.03,.03,.036],fog:[.020,.022,.032],fogS:[.024,.026,.036],fd:.0012,night:1,head:1,wet:.95,lit:.56,disk:[1.2,1.3,1.5],
  g:{ae:[.06,.25],ex:2.1,bk:.24,sat:1.2,lf:[.001,.002,.006],gn:[1,1,1.01],vg:.5,ray:0,sc:[0,0,0]}}];
const sky={};let timeIdx=0,timeT=1,skyM,seaM,glowM,seaMeshes=[];
function noiseTex(){const S=256,d=new Uint8Array(S*S*4),lay=[];for(const n of[8,16,32,64]){const a=new Float32Array(n*n);for(let i=0;i<n*n;i++)a[i]=rnd();lay.push([n,a])}
  const sm=t=>t*t*(3-2*t);for(let y=0;y<S;y++)for(let x=0;x<S;x++){let v=0,w=.5;for(const[n,a]of lay){const fx=x/S*n,fy=y/S*n,i=floor(fx),j=floor(fy),u=sm(fx-i),t=sm(fy-j),g=(p,q)=>a[(q%n)*n+p%n];v+=w*lerp(lerp(g(i,j),g(i+1,j),u),lerp(g(i,j+1),g(i+1,j+1),u),t);w*=.5}const o=(y*S+x)*4,b=clamp(v*270,0,255);d[o]=d[o+1]=d[o+2]=b;d[o+3]=255}
  const t=new T.DataTexture(d,S,S,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
const SKYF=`uniform sampler2D sA;uniform float sAz,sNight;uniform vec3 sMul,sDisk;
vec3 skyC(vec3 d,float lod){float el=asin(clamp(d.y,0.,1.))/1.5708;vec2 u=vec2((atan(d.x,-d.z)-sAz)/6.28318+.5,clamp(el,.004,.996));vec3 t=pow(textureLod(sA,u,lod).rgb,vec3(2.2));vec3 c=4.*t/(1.-min(t,vec3(.985)))*sMul;if(sNight>.5)c=mix(vec3(dot(c,vec3(.33))),c,.55);
float s=max(dot(d,uSunD),0.);vec3 fc=mix(uFogC,uFogS,pow(s,6.)*.75+pow(s,40.)*.25);return mix(fc,c,smoothstep(-.005,.16,d.y)*.92+.08*step(.16,d.y));}`;
const skyT={};
function makeSky(im){for(const q of TIMES){const t=new T.Texture(im['sky_'+q.k]);t.wrapS=T.RepeatWrapping;t.wrapT=T.ClampToEdgeWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;skyT[q.k]=t}
  const u={...U,sA:{value:null},sAz:{value:0},sNight:{value:0},sMul:{value:V3(1,1,1)},sDisk:{value:V3()}};sky.u=u;
  skyM=new T.Mesh(new T.SphereGeometry(2000,32,18),new T.ShaderMaterial({uniforms:u,side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.999999;}',
    fragmentShader:COMMON+SKYF+`varying vec3 d;void main(){vec3 n=normalize(d);vec3 c=skyC(n,0.);float s=dot(n,uSunD);
if(sNight>.5){float up=smoothstep(.05,.35,n.y);vec2 q=n.xz/(n.y+.35)*120.;vec2 i=floor(q),f=fract(q)-.5;float h=h21(i+3.1);c+=step(.976,h)*smoothstep(.13,0.,length(f))*(h-.97)*22.*up*vec3(.8,.9,1.);c+=sDisk*smoothstep(.99990,.99994,s)+vec3(.05,.06,.09)*pow(max(s,0.),260.);c+=vec3(.030,.021,.017)*exp(-max(n.y,0.)*6.);}
else c+=sDisk*smoothstep(.99990,.99996,s)+sDisk*.02*pow(max(s,0.),900.);gl_FragColor=vec4(min(c,vec3(90.)),1.);}`}));skyM.renderOrder=-10;skyM.frustumCulled=false;skyM.layers.enable(1);scene.add(skyM);
  seaM=new T.ShaderMaterial({uniforms:u,vertexShader:'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:COMMON+SKYF+`varying vec3 w;void main(){vec3 v=w-cameraPosition;float D=length(v);v/=D;vec2 p=w.xz;float t=uTime;vec2 g=vec2(0.);float am=1.,fr=.012;for(int i=0;i<4;i++){float e=.5/256./fr*fr;vec2 q=p*fr+t*vec2(.013,.009)*(i==1||i==3?-1.:1.)*(1.+float(i)*.4);float a=texture2D(uNoise,q).r;g+=am*vec2(texture2D(uNoise,q+vec2(.006,0.)).r-a,texture2D(uNoise,q+vec2(0.,.006)).r-a);p=mat2(.8,.6,-.6,.8)*p;fr*=2.7;am*=.62;}
float fa=1./(1.+D*.004);vec3 n=normalize(vec3(g.x*1.9*fa,1.,g.y*1.9*fa));vec3 r=reflect(v,n);r.y=abs(r.y)+.01;float F=.02+.98*pow(1.-max(dot(-v,n),0.),5.);vec3 s=skyC(normalize(r),2.5);
vec3 deep=(vec3(.018,.045,.052)*(shI(vec3(0.,1.,0.))+uSunC*max(uSunD.y,0.)))*.31831*(1.+g.x*3.);vec3 c=mix(deep,s,F);vec3 h=normalize(uSunD-v);float nh=max(dot(n,h),0.);c+=uSunC*min(dgx(nh,.03+.05*(1.-fa)),60.)*.06*F*max(uSunD.y,.1)*3.;
c+=lampL(vec3(w.x,.3,w.z),vec3(0.,1.,0.))*F*.9;gl_FragColor=vec4(fogIt(min(c,vec3(60.)),w,D,-v),1.);}`});
  const add=(x,z,w,h,y)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h).rotateX(-PI/2),seaM);m.position.set(x,y,z);m.layers.enable(1);scene.add(m);seaMeshes.push(m);return m};sky.sea=add(0,0,5200,5200,-2.7);
  for(const p of pools)add((p[0]+p[2])/2,(p[1]+p[3])/2,p[2]-p[0],p[3]-p[1],.3)}
function applyTime(i){const q=TIMES[i],J=SKYJ[q.k],u=sky.u,A=J.az*PI/180,el=q.el*PI/180;U.uSunD.value.set(sin(A)*cos(el),sin(el),-cos(A)*cos(el));U.uSunC.value.set(...q.sun);
  u.sA.value=skyT[q.k];u.sAz.value=A;u.sNight.value=q.night;u.sMul.value.set(...q.mul);u.sDisk.value.set(...q.disk);J.sh.forEach((c,k)=>U.uSH.value[k].set(c[0]*q.mul[0],c[1]*q.mul[1],c[2]*q.mul[2]));
  U.uBnc.value.set(...q.bnc);U.uFogC.value.set(...q.fog);U.uFogS.value.set(...q.fogS);U.uFogD.value=q.fd;U.uNight.value=q.night;U.uHead.value=q.head;U.uWet.value=q.wet;U.uLit.value=q.lit;
  const g=q.g;GRADE.ex=g.ex;GRADE.ae=g.ae;GRADE.bk=g.bk;GRADE.sat=g.sat;GRADE.lf.set(...g.lf);GRADE.gn.set(...g.gn);GRADE.vg=g.vg;GRADE.ray=g.ray;GRADE.sc.set(...g.sc);
  if(glowM)glowM.uniforms.o.value=q.night*q.night*.55+q.night*.12;envT_=0}

/* 遠くの海岸に見えるかすんだ街並み */
function farCity(){cur='F';for(let i=0;i<300;i++){const a=i/300*TAU+rr(-.01,.01),R=rr(1050,1500),cx=20,cz=60,x=cx+cos(a)*R,z=cz+sin(a)*R,c=.5+.5*sin(a*3+1)*cos(a*5),h=rr(12,34)+(rnd()<.35*c?rr(30,130)*c:0),w=rr(24,60),r=-a-PI/2;bld({x,z,r,w,d:rr(20,40),h:round(h/3.2)*3.2,fac:pick(['ribbon','glass','punch','stone','tile']),tint:pick(['#fff','#dfe6ea','#e9dfd0']),nosolid:1,y:-1})}
  const g=B('soilT',0,0),n=90;for(let i=0;i<n;i++){const p=(j,R)=>{const a=j/n*TAU,q=R+(R<1200?40*sin(a*7)+25*sin(a*17):0);return[20+cos(a)*q,60+sin(a)*q]},A=p(i,1010),C=p(i+1,1010),D=p(i+1,1700),E=p(i,1700),v=[A,C,D,E].map(q=>g.v(q[0],-1.4,q[1],0,1,0,0,0,[.35,.42,.3]));g.up(v[0],v[1],v[2]);g.up(v[0],v[2],v[3])}}

/* ---------- 木：幹・枝と、葉の絵を貼った面 ---------- */
function leafTex(){const S=512,c=canvas(S,S),g=c.getContext('2d');g.clearRect(0,0,S,S);const rad=S*.47;
  g.strokeStyle='#5a4b38';for(let i=0;i<9;i++){const a=i/9*TAU+rr(-.2,.2);g.lineWidth=rr(2,5);g.beginPath();g.moveTo(S/2,S/2);g.quadraticCurveTo(S/2+cos(a+.3)*rad*.5,S/2+sin(a+.3)*rad*.5,S/2+cos(a)*rad*.86,S/2+sin(a)*rad*.86);g.stroke()}
  for(let L=0;L<3;L++)for(let i=0;i<330;i++){const r=sqrt(rnd())*rad*.93,a=rnd()*TAU,x=S/2+cos(a)*r,y=S/2+sin(a)*r,l=rr(9,17),w=l*rr(.36,.5),v=(L===0?88:L===1?132:172)+rr(-18,24),h=rr(-14,16);g.save();g.translate(x,y);g.rotate(a+rr(-1.1,1.1));g.fillStyle=`rgb(${v+h|0},${v+4|0},${v*.78-h*.5|0})`;g.beginPath();g.moveTo(-l,0);g.quadraticCurveTo(-l*.2,-w*1.3,l,0);g.quadraticCurveTo(-l*.2,w*1.3,-l,0);g.fill();g.fillStyle='rgba(0,0,0,.16)';g.beginPath();g.moveTo(-l,0);g.quadraticCurveTo(-l*.2,w*1.3,l,0);g.fill();g.strokeStyle='rgba(255,255,220,.28)';g.lineWidth=1;g.beginPath();g.moveTo(-l,0);g.lineTo(l*.9,0);g.stroke();g.restore()}
  const t=tex(c,false);t.anisotropy=min(maxAniso,4);return t}
function treeGeo(v){const g=new Geo(),bk=lin(['#8a7a68','#7d7264','#6f6354'][v]),limb=(a,b,r0,r1,n=6)=>{const A=V3(...a),B2=V3(...b),d=B2.clone().sub(A).normalize(),u=abs(d.y)>.9?V3(1,0,0):V3(0,1,0),x=u.cross(d).normalize(),y=d.clone().cross(x);let p=null;for(const[Q,r]of[[A,r0],[B2,r1]]){const s=g.n;for(let i=0;i<=n;i++){const t=i/n*TAU,c=cos(t),e=sin(t),N=[x.x*c+y.x*e,x.y*c+y.x*0+y.y*e,x.z*c+y.z*e];g.v(Q.x+N[0]*r,Q.y+N[1]*r,Q.z+N[2]*r,...N,i/n,Q.y,bk,0,0)}if(p!==null)for(let i=0;i<n;i++)g.I.push(p+i,p+i+1,s+i+1,p+i,s+i+1,s+i);p=s}};
  const th=[2.3,2.6,2.1][v],lean=rr(-.12,.12);limb([0,-.1,0],[lean*.4,.35,0],.24,.155,8);limb([lean*.4,.35,0],[lean,th,.04],.155,.115,8);const tips=[];const nb=[5,6,5][v];
  for(let i=0;i<nb;i++){const a=i/nb*TAU+rr(-.3,.3),up=rr(1.0,1.9),o=rr(.8,1.35)*[1,.8,1.15][v],s=[lean,th-rr(0,.35),.04],m=[lean+cos(a)*o*.6,th+up*.55,sin(a)*o*.6],e=[lean+cos(a)*o*1.25,th+up*1.15,sin(a)*o*1.25];limb(s,m,.075,.05,5);limb(m,e,.05,.02,5);tips.push(e,m);const a2=a+rr(.4,.9),e2=[m[0]+cos(a2)*.8,m[1]+rr(.4,.9),m[2]+sin(a2)*.8];limb(m,e2,.036,.014,4);tips.push(e2)}
  limb([lean,th,.04],[lean,th+2.3,0],.095,.025,6);tips.push([lean,th+2.2,0],[lean,th+1.4,0]);
  const cy=th+1.35,rx=[1.85,1.6,2.1][v],ry=[1.75,2.0,1.45][v],n=[112,108,116][v],q=V3(),n1=V3(),x=V3(),y=V3();
  const lobes=[];for(let i=0;i<9;i++){const a=i*2.4,h=1-2*(i+.5)/9,r=sqrt(1-h*h);lobes.push([lean+cos(a)*r*rx*.62,cy+h*ry*.62,sin(a)*r*rx*.62,rr(.62,.92)])}
  for(let i=0;i<n;i++){const L=lobes[i%9],a=rnd()*TAU,h=rr(-.75,1),r=sqrt(max(0,1-h*h)),R=L[3]*rr(.72,1.05);q.set(L[0]+cos(a)*r*R,L[1]+h*R*.85,L[2]+sin(a)*r*R);
    const out=V3((q.x-lean)/rx,(q.y-cy)/ry,q.z/rx),dp=out.length();n1.copy(out).normalize().multiplyScalar(.75).add(V3(cos(a)*r,h,sin(a)*r).multiplyScalar(.6)).normalize();
    // 葉の面の向きは外向きから少しばらす
    const f=n1.clone().add(V3(rr(-.8,.8),rr(-.5,.9),rr(-.8,.8))).normalize();x.set(f.z,0,-f.x);if(x.lengthSq()<.01)x.set(1,0,0);x.normalize();y.copy(f).cross(x).normalize();const ro=rnd()*TAU,s=rr(.52,.78),X=x.clone().multiplyScalar(cos(ro)*s).addScaledVector(y,sin(ro)*s),Y=x.clone().multiplyScalar(-sin(ro)*s).addScaledVector(y,cos(ro)*s);
    const ao=clamp(.28+dp*.55+(q.y-cy)/ry*.22,.25,1),k=[1,1,1].map(()=>rr(.86,1.12)),b=g.n;for(const[u,w]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=q.clone().addScaledVector(X,u).addScaledVector(Y,w),nn=n1.clone().addScaledVector(X,u*.35).addScaledVector(Y,w*.35).normalize();g.v(p.x,p.y,p.z,nn.x,nn.y,nn.z,(u+1)/2,(w+1)/2,k,ao,1)}g.I.push(b,b+1,b+2,b,b+2,b+3)}
  return g.build()}

/* ---------- 仕上げ：ためた形をメッシュにする ---------- */
const chunks=[];let lensM,lensDirty=true,stars;
function finish(){
  for(const[k,g]of bins){const[t,m]=k.split('|');if(!g.n)continue;const o=new T.Mesh(g.build(),M[m]);o.matrixAutoUpdate=false;const flat=/^(soil|pave|curb|road|mark|rtext)/.test(m),far=t==='F';
    o.renderOrder=m.startsWith('soil')?3:m.startsWith('pave')?2:m==='curb'?2:m==='road'?2:m==='mark'?4:m==='rtext'?5:0;if(m!=='rtext'&&m!=='mark'&&!(m==='prop'&&GQ.fast))o.layers.enable(1);scene.add(o);const s=o.geometry.boundingSphere,c={o,x:s.center.x,z:s.center.z,r:s.radius,k:far?1e9:m==='prop'?170:m==='land'||m.startsWith('soil')?1e9:m==='rtext'?160:m==='mark'?300:560};chunks.push(c);
    if(!flat&&!far){o.layers.enable(3);if(m!=='prop'&&m!=='sign')o.layers.enable(4);o.userData.bs=c;stat.push(o)}}
  bins.clear();
  // 木（インスタンス描画）
  const TG=[0,1,2].map(treeGeo);
  for(const t in TOWN){const cells={};for(const a of trees){if(a[0]!==t)continue;const v=floor(abs(a[1]*7.3+a[2]*3.1))%3,c=floor((a[1]+3000)/110)+'_'+floor((a[2]+3000)/110)+'_'+v;(cells[c]=cells[c]||[]).push(a)}
    for(const c in cells){const A=cells[c],m=new T.InstancedMesh(TG[+c.slice(-1)],M.leaf,A.length);let x0=0,z0=0;A.forEach((a,i)=>{mt.makeRotationY(a[4]).scale(V3(a[3],a[3]*rr(.95,1.15),a[3])).setPosition(a[1],0,a[2]);m.setMatrixAt(i,mt);const k=tint(a[5],rr(.8,1.15));if(k[0]>k[1]*1.25){k[0]=k[0]*.6+1.15;k[1]=k[1]*.6+.80;k[2]=k[2]*.6+.92}m.setColorAt(i,new T.Color(...k));x0+=a[1];z0+=a[2]});m.frustumCulled=false;m.matrixAutoUpdate=false;m.layers.enable(1);m.layers.enable(3);scene.add(m);
      x0/=A.length;z0/=A.length;const q={o:m,x:x0,z:z0,r:max(...A.map(a=>hypot(a[1]-x0,a[2]-z0)))+6,k:300,tree:1};chunks.push(q);m.userData.bs=q;m.userData.tree=1;m.userData.dm=depthLeaf;stat.push(m)}}
  // 電線
  for(const t in wires)if(wires[t].length){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(wires[t],3));const o=new T.LineSegments(g,new T.LineBasicMaterial({color:0x050506,transparent:true,opacity:.85}));o.matrixAutoUpdate=false;scene.add(o);g.computeBoundingSphere();const s=g.boundingSphere;chunks.push({o,x:s.center.x,z:s.center.z,r:s.radius,k:60})}
  // 光のにじみ
  {const g=new T.BufferGeometry(),P=[],C=[],S=[];for(const a of glows){P.push(a[0],a[1],a[2]);C.push(a[4],a[5],a[6]);S.push(a[3])}g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setAttribute('s',new T.Float32BufferAttribute(S,1));
    glowM=new T.ShaderMaterial({uniforms:{o:{value:0},h:{value:800},t:{value:softTex()}},transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:'attribute float s;attribute vec3 color;uniform float h;varying vec3 c;varying float f;void main(){vec4 p=modelViewMatrix*vec4(position,1.);float d=-p.z;c=color;f=exp(-d*.0036)*smoothstep(1.,5.,d);p.xyz*=1.-min(.6/d,.2);gl_Position=projectionMatrix*p;gl_PointSize=min(s*.8*h*projectionMatrix[1][1]*.5/d,h*.3);if(d<.5)gl_PointSize=0.;}',fragmentShader:'uniform sampler2D t;uniform float o;varying vec3 c;varying float f;void main(){float a=texture2D(t,gl_PointCoord).a;gl_FragColor=vec4(c*(a*a*.7+pow(a,8.)*1.6)*o*f,1.);}'});
    stars=new T.Points(g,glowM);stars.frustumCulled=false;stars.renderOrder=20;stars.layers.enable(1);scene.add(stars)}
  // 信号の灯
  lensM=new T.InstancedMesh(new T.CircleGeometry(.17,16),new T.MeshBasicMaterial({color:0xffffff}),heads.length);lensM.instanceColor=new T.InstancedBufferAttribute(new Float32Array(heads.length*3),3);lensM.frustumCulled=false;lensM.layers.enable(1);heads.forEach((h,i)=>{mt.makeRotationY(h.face).setPosition(h.x,h.y,h.z);lensM.setMatrixAt(i,mt);h.i=i});scene.add(lensM)}
const LC={r:[7,.35,.18],y:[7,3.2,.2],g:[.25,5.2,2.9]},LD={r:[.05,.008,.006],y:[.05,.03,.006],g:[.006,.04,.03]};
function drawSignals(){let d=lensDirty;for(const n of nodes)if(n.dirty){d=true;n.dirty=false}if(!d)return;lensDirty=false;for(const h of heads){const s=h.n.ph===h.grp?h.n.st:'r',on=(s==='x'?'r':s)===h.L;lensM.instanceColor.setXYZ(h.i,...(on?LC:LD)[h.L])}lensM.instanceColor.needsUpdate=true}
let cullT=0;
function cull(dt){cullT-=dt;if(cullT>0)return;cullT=.35;const x=camera.position.x,z=camera.position.z,q=quality.far;for(const c of chunks){const d=hypot(c.x-x,c.z-z)-c.r;let v=d<c.k*q;if(v&&c.tree){const f=(c.x-x)*camF.x+(c.z-z)*camF.z;v=f>-c.r-14}c.o.visible=v}stars.visible=U.uNight.value>.05}

