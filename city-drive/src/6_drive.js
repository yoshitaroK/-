/* ---------- 6. 運転 ---------- */
const me={x:0,z:0,h:0,fx:0,fz:1,vx:0,vz:0,v:0,st:0,roll:0,pitch:0,y:0,spin:0,ax:0};
const input={steer:0,gas:0,brake:0,keys:{}};
let heroG,wheelsM=[],cockpit,steerM,brakeM,gaugeM,needleV,needleR,rpmS=0;
function makeHero(){heroG=new T.Group();const p=CARS.hero,g=carGeo(p,false),c=[.44,.018,.012];for(let i=0;i<g.n;i++)if(g.M[i]>=1&&g.M[i]<1.5&&g.C[i*3]>.99&&g.C[i*3+1]>.99)for(let j=0;j<3;j++)g.C[i*3+j]*=c[j];
  const reg=m=>{m.layers.enable(1);m.layers.enable(2);dynCast.push(m);return m},body=reg(new T.Mesh(g.build(),M.car));heroG.add(body);heroG.body=body;
  for(const[s,z]of[[1,1.22],[-1,1.22],[1,-1.2],[-1,-1.2]]){const w=new Geo();wheelAt(w,0,0,0,.32,.215,s,CHR);const m=reg(new T.Mesh(w.build(),M.car));m.position.set(s*.735,.32,z);m.rotation.order='YXZ';heroG.add(m);wheelsM.push(m)}
  const ca=caster(g),hz=p.W/2,TL=p.tail,bk=new Geo();for(const s of[-1,1])patch(bk,ca,'r',s>0?sq(hz*.68,TL-.27,hz*.90,TL-.12):sq(-hz*.90,TL-.27,-hz*.68,TL-.12),3,3,.016,[1,1,1],0,0,.008);patch(bk,ca,'r',sq(-.2,1.335,.2,1.352),2,1,.02,[1,1,1],0);
  brakeM=new T.Mesh(bk.build(),new T.MeshBasicMaterial({color:new T.Color(9,.5,.25)}));heroG.add(brakeM);
  const pl=new Geo();for(const d of['r','f']){const q=ca(d==='r'?[0,TL-.24,-9]:[0,.405,9],[0,0,d==='r'?1:-1]),z=q[2]+(d==='r'?-.022:.03),y=d==='r'?TL-.285:.36,s=d==='r'?1:-1;pl.quad([s*.165,y,z],[-s*.165,y,z],[-s*.165,y+.165,z],[s*.165,y+.165,z],[1,1,1],SG.plate)}
  const pm_=new T.Mesh(pl.build(),M.sign);body.add(pm_);
  // 運転席（右ハンドル）
  cockpit=new T.Group();const d=new Geo(),dk=lin('#3a3f46'),dk2=lin('#4d545d'),rd=lin('#e0452b');
  loft(d,[[1.02,.72,.84,.92,.8,.8,.76],[.62,.62,.85,.955,.8,.8,.78],[.46,.6,.78,.9,.8,.8,.78]],dk);d.box(0,.62,.44,1.5,.1,.06,0,dk2);d.box(0,.52,.55,.3,.36,.16,0,dk2);
  loft(d,[[1.95,.6,.7,.74,.62,.66,.6],[1.7,.66,.78,.82,.7,.74,.68],[1,.7,.84,.9,.74,.78,.74]],rd);for(const s of[-.3,.3])d.box(s,.86,1.35,.16,.03,.7,0,lin('#f4efe2'));
  for(const s of[-1,1]){d.beam([s*.76,.9,.98],[s*.6,1.42,.36],.06,dk);d.box(s*.78,.45,-.1,.08,.5,1.2,0,dk2)}d.box(0,1.4,.12,1.24,.05,.5,0,dk,{b:1});d.box(-.10,1.315,.36,.205,.058,.022,0,lin('#0c0d0f'),{b:1});d.beam([-.10,1.35,.37],[-.10,1.41,.42],.012,lin('#0c0d0f'));
  d.box(-.36,.94,.52,.32,.02,.14,0,dk2);const gg=lin('#ffe6b0');
  const dm=new T.Mesh(d.build(),M.prop);cockpit.add(dm);
  // 鏡の面と、メーターの絵
  const mg=new Geo();mg.quad([-.006,1.320,.347],[-.194,1.320,.347],[-.194,1.368,.347],[-.006,1.368,.347],[.75,.77,.8],0,0,4);cockpit.add(new T.Mesh(mg.build(),M.car));
  {const c=canvas(512,192),g=c.getContext('2d');g.fillStyle='#050607';g.fillRect(0,0,512,192);const dial=(x,r,n,lab,mx,red)=>{const G=g.createRadialGradient(x,96,r*.2,x,96,r);G.addColorStop(0,'#15181c');G.addColorStop(.86,'#090b0d');G.addColorStop(1,'#2a2e34');g.fillStyle=G;g.beginPath();g.arc(x,96,r,0,7);g.fill();g.strokeStyle='#6d747c';g.lineWidth=2;g.stroke();g.textAlign='center';g.textBaseline='middle';for(let i=0;i<=n*2;i++){const a=(-225+270*i/(n*2))*PI/180,big=i%2===0;g.strokeStyle=red&&i>n*2*.8?'#ff5a3c':'#eef2f5';g.lineWidth=big?3:1.4;g.beginPath();g.moveTo(x+cos(a)*r*.92,96+sin(a)*r*.92);g.lineTo(x+cos(a)*r*(big?.78:.84),96+sin(a)*r*(big?.78:.84));g.stroke();if(big){g.fillStyle='#eef2f5';g.font='600 '+r*.17+'px sans-serif';g.fillText(i/(n*2)*mx,x+cos(a)*r*.60,96+sin(a)*r*.60)}}g.fillStyle='#9aa3ab';g.font=r*.13+'px sans-serif';g.fillText(lab,x,96+r*.42)};dial(150,88,6,'km/h',120);dial(362,88,8,'x1000rpm',8,1);
   const nd=(x,r)=>{const m=new Geo();m.quad([-.0022,-.008,0],[.0022,-.008,0],[.0008,r,0],[-.0008,r,0],[1,.25,.12]);const o=new T.Mesh(m.build(),new T.MeshBasicMaterial({color:new T.Color(1.6,.28,.12),side:T.DoubleSide}));return o};
   const t=new T.CanvasTexture(c);t.anisotropy=4;gaugeM=new T.MeshBasicMaterial({map:t,color:0x999999});const w=.33,q=new T.Mesh(new T.PlaneGeometry(w,w*192/512),gaugeM),G=new T.Group();G.add(q);needleV=nd(0,.044);needleR=nd(0,.044);needleV.position.set(-.33/2+150/512*.33,0,.002);needleR.position.set(-.33/2+362/512*.33,0,.002);G.add(needleV,needleR);G.position.set(-.36,.985,.452);G.rotation.set(-.30,PI,0,'YXZ');cockpit.add(G)}
  const sw=new Geo();sw.geom(new T.TorusGeometry(.175,.019,8,28),new T.Matrix4(),lin('#17191c'));sw.box(0,-.012,0,.34,.03,.02,0,dk2,{b:1});sw.box(0,-.17,0,.035,.17,.02,0,dk2);sw.geom(new T.CylinderGeometry(.045,.045,.03,14).rotateX(PI/2),new T.Matrix4(),lin('#3b4149'));sw.box(0,.158,-.004,.022,.034,.034,0,rd,{b:1});
  steerM=new T.Mesh(sw.build(),M.prop);const h=new T.Group();h.position.set(-.36,.93,.36);h.rotation.set(-.42,PI,0,'YXZ');h.add(steerM);cockpit.add(h);cockpit.visible=false;heroG.add(cockpit);scene.add(heroG)}
function teleport(x,z,h){Object.assign(me,{x,z,h,vx:0,vz:0,v:0,st:0,fx:sin(h),fz:cos(h)});envT_=0;camP.set(x-sin(h)*8,4,z-cos(h)*8);camH=h;for(const c of cars){c.on=false;placeCar(c,16,200)}for(const p of peds){p.on=false;placePed(p,8,110)}cullT=0}
function goTown(k){const[x,z,h]=TOWN[k].spawn;let best=null,bd=1e9;for(const e of edges){if(e.t!==k||e.cls<3||e.ring)continue;for(let s=e.tr[0]+8;s<e.len-e.tr[1]-20;s+=3){const q=e.poly.at(s),d=hypot(q.x-x,q.z-z);if(d<bd){bd=d;best=[e,s]}}}
  const[e,s]=best,q=e.poly.at(s),dir=cos(h)*q.dz+sin(h)*q.dx>=0?1:-1,L=lane(e,dir,e.w>=13?1:0);let t=0,m=1e9;for(let i=0;i<L.len;i+=1){const p=L.at(i),d=hypot(p.x-q.x,p.z-q.z);if(d<m){m=d;t=i}}const p=L.at(t);teleport(p.x,p.z,atan2(p.dx,p.dz))}
function backToRoad(){let best=null,bd=1e9;for(const e of edges){if(e.ring)continue;for(let s=e.tr[0]+2;s<e.len-e.tr[1]-2;s+=2){const q=e.poly.at(s,q1),d=hypot(q.x-me.x,q.z-me.z);if(d<bd){bd=d;best=[q.x,q.z,q.dx,q.dz,e]}}}if(!best)return;let[x,z,dx,dz,e]=best;if(dx*me.fx+dz*me.fz<0){dx=-dx;dz=-dz}const o=e.cls===1?0:e.w/4*sideAt(x,z);x-=dz*o;z+=dx*o;Object.assign(me,{x,z,h:atan2(dx,dz),vx:0,vz:0,v:0,fx:dx,fz:dz})}
const WB=2.42;let bump=0;
function stepMe(dt){const k=input.keys,kl=(k.ArrowLeft||k.a?1:0),kr=(k.ArrowRight||k.d?1:0);
  const gas=max(input.gas,k.ArrowUp||k.w?1:0),brk=max(input.brake,k.ArrowDown||k.s||k[' ']?1:0);
  // ハンドル：キーは徐々に切れて、離すと戻る
  if(kl||kr){const t=kr-kl;input.steer+=clamp(t-input.steer,-dt*(input.steer*t<0?5:2.6),dt*(input.steer*t<0?5:2.6));input.kb=true}else if(input.kb&&!input.drag){input.steer-=clamp(input.steer,-dt*4.2,dt*4.2);if(abs(input.steer)<.005){input.steer=0;input.kb=false}}
  const v=me.v,av=abs(v),maxA=min(.6,Math.atan(WB*8.6/(v*v+.01))*1.12),tgt=Math.sign(input.steer)*Math.pow(abs(input.steer),1.25)*maxA;me.st+=(tgt-me.st)*min(1,dt*11);
  let a=0;if(gas){a+=v<-.2?9*gas:5*gas*max(0,1-Math.pow(max(0,v)/33,1.7))*(v<2?.75:1)}if(brk&&!gas){if(v>.25)a-=9.5*brk;else a-=3.2*brk*max(0,1+v/6)}if(brk&&gas)a-=6;
  a-=v*.02+Math.sign(v)*(v*v*.0006+(gas||brk?0:.55));
  let nv=v+a*dt;if(!gas&&!brk&&abs(nv)<.06)nv=0;if(brk&&!gas&&v>.25&&nv<0)nv=0;
  let lat=me.vx*-me.fz+me.vz*me.fx;                 // 横すべりの速さ
  me.h-=nv*Math.tan(me.st)/WB*dt;                    // 右へ切ると右へ曲がる
  me.fx=sin(me.h);me.fz=cos(me.h);
  const lx=me.vx*-me.fz+me.vz*me.fx;lat=lx*exp(-dt*(av>14&&brk?4.5:8.5));
  me.vx=me.fx*nv-me.fz*lat;me.vz=me.fz*nv+me.fx*lat;me.x+=me.vx*dt;me.z+=me.vz*dt;me.ax=a;
  // 建物・柵との当たり判定（車を3つの円とみなす）
  for(const o of[1.22,0,-1.22]){const px=me.x+me.fx*o,pz=me.z+me.fz*o;for(const b of near(px,pz))push(px,pz,o,b.x,b.z,b.w,b.d,b.c,b.s,.86)}
  for(const c of cars)if(c.on&&(c.x-me.x)**2+(c.z-me.z)**2<90)for(const o of[1.22,0,-1.22])if(push(me.x+me.fx*o,me.z+me.fz*o,o,c.x,c.z,c.wid/2,c.len/2,c.dz,c.dx,.82))c.hit=1.6;
  me.v=me.vx*me.fx+me.vz*me.fz}
function push(px,pz,o,bx,bz,w,d,c,s,r){const dx=px-bx,dz=pz-bz;let u=dx*c-dz*s,v=dx*s+dz*c;const cu=clamp(u,-w,w),cv=clamp(v,-d,d);let nu=u-cu,nv=v-cv,l=hypot(nu,nv),pen;
  if(l>=r)return false;if(l<1e-4){const a=w-abs(u),b=d-abs(v);if(a<b){nu=u<0?-1:1;nv=0;pen=a+r}else{nu=0;nv=v<0?-1:1;pen=b+r}}else{nu/=l;nv/=l;pen=r-l}
  const nx=nu*c+nv*s,nz=-nu*s+nv*c;me.x+=nx*pen;me.z+=nz*pen;const vn=me.vx*nx+me.vz*nz;if(vn<0){me.vx-=nx*vn*1.15;me.vz-=nz*vn*1.15;const f=min(.5,-vn*.03);me.vx*=1-f;me.vz*=1-f;if(vn<-2){bump=min(1,-vn/14);thud(bump)}
    if(o)me.h+=clamp((nx*me.fz-nz*me.fx)*o*-vn*.006,-.03,.03)}return true}

