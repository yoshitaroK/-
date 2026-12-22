'use strict';
/* ============================================================
   三都ドライブ  （1単位 = 1m、x = 東、z = 南、y = 上）
   1. 道具  2. 道路網  3. 素材  4. 街づくり  5. 車と人
   6. 運転  7. 空と時間  8. 画面操作  9. くり返し処理
   ============================================================ */

/* ---------- 1. 道具 ---------- */
const T=window.THREE, $=id=>document.getElementById(id);
const PI=Math.PI, TAU=PI*2, {sin,cos,abs,min,max,hypot,sqrt,floor,round,atan2,exp}=Math;
const clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,t)=>a+(b-a)*t;
let seed=20261222;
const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const rr=(a,b)=>a+rnd()*(b-a), pick=a=>a[floor(rnd()*a.length)];
const angDiff=(a,b)=>{let d=(a-b)%TAU;if(d>PI)d-=TAU;if(d<-PI)d+=TAU;return d};
const colCache={};
const lin=h=>colCache[h]||(colCache[h]=(k=>[k.r,k.g,k.b])(new T.Color(h).convertSRGBToLinear()));
const tint=(h,k)=>{const c=lin(h);return[c[0]*k,c[1]*k,c[2]*k]};

/* 折れ線（道のり s から位置と向きを求める） */
class Poly{
  constructor(p){this.p=p;const c=this.c=[0];for(let i=1;i<p.length;i++)c.push(c[i-1]+hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]));this.len=c[c.length-1]}
  at(s,o){o=o||{};const p=this.p,c=this.c;let i=1;const n=p.length-1;while(i<n&&c[i]<s)i++;
    const a=p[i-1],b=p[i],L=c[i]-c[i-1]||1e-6,t=(s-c[i-1])/L;o.dx=(b[0]-a[0])/L;o.dz=(b[1]-a[1])/L;
    o.x=a[0]+(b[0]-a[0])*t;o.z=a[1]+(b[1]-a[1])*t;return o}
  sub(s0,s1){const r=[],a=this.at(s0),b=this.at(s1);r.push([a.x,a.z]);for(let i=0;i<this.p.length;i++)if(this.c[i]>s0+.4&&this.c[i]<s1-.4)r.push(this.p[i]);r.push([b.x,b.z]);return r}
}
const offs=(q,o)=>[q.x-q.dz*o,q.z+q.dx*o];           // 進行方向の右へ o だけずらす
function smooth(pts,step=5){                          // なめらかな曲線にする
  const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(p[0],0,p[1])),false,'centripetal');
  return c.getSpacedPoints(max(2,round(c.getLength()/step))).map(v=>[v.x,v.z])}

/* 形をためて最後に1つのメッシュにする（描画回数を減らす） */
class Geo{
  constructor(){this.P=[];this.N=[];this.C=[];this.U=[];this.E=[];this.M=[];this.I=[];this.n=0}
  v(x,y,z,a,b,c,u,w,k,e,m){this.P.push(x,y,z);this.N.push(a,b,c);this.C.push(k[0],k[1],k[2]);this.U.push(u,w);this.E.push(e||0);this.M.push(m||0);return this.n++}
  quad(a,b,c,d,k,uv,e,m,k2){ // a左下 b右下 c右上 d左上（外から見て）
    const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2];
    let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;const l=hypot(x,y,z)||1;x/=l;y/=l;z/=l;
    uv=uv||[0,0,1,1];k2=k2||k;
    const i=this.v(a[0],a[1],a[2],x,y,z,uv[0],uv[1],k,e,m);this.v(b[0],b[1],b[2],x,y,z,uv[2],uv[1],k,e,m);
    this.v(c[0],c[1],c[2],x,y,z,uv[2],uv[3],k2,e,m);this.v(d[0],d[1],d[2],x,y,z,uv[0],uv[3],k2,e,m);
    this.I.push(i,i+1,i+2,i,i+2,i+3)}
  tri(a,b,c,k,e,m){const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
    let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;const l=hypot(x,y,z)||1;x/=l;y/=l;z/=l;
    const i=this.v(a[0],a[1],a[2],x,y,z,0,0,k,e,m);this.v(b[0],b[1],b[2],x,y,z,1,0,k,e,m);this.v(c[0],c[1],c[2],x,y,z,.5,1,k,e,m);this.I.push(i,i+1,i+2)}
  flat(pts,y,k,s=1){ // 上向きの面を中心から扇形に
    let cx=0,cz=0;for(const p of pts){cx+=p[0];cz+=p[1]}cx/=pts.length;cz/=pts.length;
    const c=this.v(cx,y,cz,0,1,0,0,0,k),b=this.n;for(const p of pts)this.v(p[0],y,p[1],0,1,0,0,0,k);
    for(let i=0;i<pts.length;i++){const a=b+i,d=b+(i+1)%pts.length;this.up(c,a,d)}}
  up(a,b,c){const P=this.P,q=(i,j)=>P[i*3+j];const ny=(q(b,2)-q(a,2))*(q(c,0)-q(a,0))-(q(b,0)-q(a,0))*(q(c,2)-q(a,2));ny>0?this.I.push(a,b,c):this.I.push(a,c,b)}
  ribbon(poly,s0,s1,o0,o1,y,k,hw=0,e=0){ // 道に沿った帯
    const pts=new Poly(poly.sub(s0,s1)),n=pts.p.length;let pa,pb;
    for(let i=0;i<n;i++){const A=i?pts.at(pts.c[i]-.01):pts.at(.01),B=i<n-1?pts.at(pts.c[i]+.01):A;let dx=A.dx+B.dx,dz=A.dz+B.dz;const l=hypot(dx,dz)||1;dx/=l;dz/=l;
      const p=pts.p[i],x0=p[0]-dz*o0,z0=p[1]+dx*o0,x1=p[0]-dz*o1,z1=p[1]+dx*o1;
      const a=this.v(x0,y,z0,0,1,0,o0,s0+pts.c[i],k,e,hw),b=this.v(x1,y,z1,0,1,0,o1,s0+pts.c[i],k,e,hw);
      if(i){this.up(pa,pb,b);this.up(pa,b,a)}pa=a;pb=b}}
  curb(pts,y0,y1,w,k){ // 縁石：車道側の立ち上がりと上の面。ptsは車道を左に見る向き
    const q=new Poly(pts),n=pts.length;let A,B2;for(let i=0;i<n;i++){const a=q.at(max(0,q.c[i]-.02)),b=q.at(min(q.len,q.c[i]+.02));let dx=a.dx+b.dx,dz=a.dz+b.dz;const l=hypot(dx,dz)||1;dx/=l;dz/=l;const p=pts[i],nx=-dz,nz=dx;
      const v0=this.v(p[0],y0,p[1],-nx,0,-nz,0,0,k),v1=this.v(p[0],y1-.02,p[1],-nx,.1,-nz,0,1,k),v2=this.v(p[0]+nx*.03,y1,p[1]+nz*.03,-nx*.5,.85,-nz*.5,0,1,k),v3=this.v(p[0]+nx*w,y1,p[1]+nz*w,0,1,0,1,1,k);
      if(i)for(let j=0;j<3;j++){const a0=A+j,a1=A+j+1,b0=v0+j,b1=v0+j+1;this.I.push(a0,b0,b1,a0,b1,a1)}A=v0}}
  box(x,y,z,w,h,d,r,k,o={}){ // y は底面
    const c=cos(r||0),s=sin(r||0),q=(a,b,u)=>[x+a*c+b*s,y+u,z-a*s+b*c],W=w/2,D=d/2,e=o.e,m=o.m,kb=o.ao?[k[0]*o.ao,k[1]*o.ao,k[2]*o.ao]:k;
    this.quad(q(-W,D,0),q(W,D,0),q(W,D,h),q(-W,D,h),kb,0,e,m,k);this.quad(q(W,D,0),q(W,-D,0),q(W,-D,h),q(W,D,h),kb,0,e,m,k);
    this.quad(q(W,-D,0),q(-W,-D,0),q(-W,-D,h),q(W,-D,h),kb,0,e,m,k);this.quad(q(-W,-D,0),q(-W,D,0),q(-W,D,h),q(-W,-D,h),kb,0,e,m,k);
    this.quad(q(-W,D,h),q(W,D,h),q(W,-D,h),q(-W,-D,h),k,0,e,m);if(o.b)this.quad(q(-W,-D,0),q(W,-D,0),q(W,D,0),q(-W,D,0),kb,0,e,m)}
  beam(a,b,t,k,e){ // 2点を結ぶ角材
    const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A).normalize(),u=abs(d.y)>.95?new T.Vector3(1,0,0):new T.Vector3(0,1,0);
    const r=d.clone().cross(u).normalize().multiplyScalar(t/2),v=r.clone().cross(d).normalize().multiplyScalar(t/2);
    const q=(P,i,j)=>[P.x+r.x*i+v.x*j,P.y+r.y*i+v.y*j,P.z+r.z*i+v.z*j];
    for(const[i,j,g,h]of[[1,-1,1,1],[1,1,-1,1],[-1,1,-1,-1],[-1,-1,1,-1]])this.quad(q(A,i,j),q(B,i,j),q(B,g,h),q(A,g,h),k,0,e)}
  cyl(x,y,z,r0,r1,h,k,n=8,o={}){for(let i=0;i<n;i++){const a=i/n*TAU,b=(i+1)/n*TAU,ca=sin(a),sa=cos(a),cb=sin(b),sb=cos(b);
      const s=this.v(x+ca*r0,y,z+sa*r0,ca,0,sa,i/n,0,k,o.e,o.m);this.v(x+cb*r0,y,z+sb*r0,cb,0,sb,(i+1)/n,0,k,o.e,o.m);
      this.v(x+cb*r1,y+h,z+sb*r1,cb,0,sb,(i+1)/n,1,k,o.e,o.m);this.v(x+ca*r1,y+h,z+sa*r1,ca,0,sa,i/n,1,k,o.e,o.m);this.I.push(s,s+1,s+2,s,s+2,s+3);
      if(r1>.02&&!o.open)this.tri([x+ca*r1,y+h,z+sa*r1],[x+cb*r1,y+h,z+sb*r1],[x,y+h,z],k,o.e,o.m)}}
  geom(g,m,k,e,t){const gi=g.index,gp=g.attributes.position,gn=g.attributes.normal,v=new T.Vector3(),n=new T.Vector3(),nm=new T.Matrix3().getNormalMatrix(m),b=this.n;
    for(let i=0;i<gp.count;i++){v.fromBufferAttribute(gp,i).applyMatrix4(m);n.fromBufferAttribute(gn,i).applyMatrix3(nm).normalize();
      const kk=typeof k==='function'?k(v,n):k;this.v(v.x,v.y,v.z,n.x,n.y,n.z,0,0,kk,e,t)}
    if(gi)for(let i=0;i<gi.count;i++)this.I.push(b+gi.getX(i));else for(let i=0;i<gp.count;i++)this.I.push(b+i)}
  ball(x,y,z,r,k,e,sy=1,det=1,t){this.geom(BALL[det],new T.Matrix4().makeScale(r,r*sy,r).setPosition(x,y,z),k,e,t)}
  build(){const g=new T.BufferGeometry(),f=(n,a,s)=>g.setAttribute(n,new T.BufferAttribute(new Float32Array(a),s));
    f('position',this.P,3);f('normal',this.N,3);f('color',this.C,3);f('uv',this.U,2);f('aEm',this.E,1);f('aTint',this.M,1);
    g.setIndex(new T.BufferAttribute(this.n>65535?new Uint32Array(this.I):new Uint16Array(this.I),1));g.computeBoundingSphere();return g}
}
let BALL;

/* ---------- 2. 道路網 ---------- */
const TOWN={
  T:{id:'T',name:'東京風の街',side:-1,x0:-150,x1:150,z0:180,z1:480,spawn:[-20,452,PI],sign:'#0b4ea2',glow:[1,.62,.42]},
  L:{id:'L',name:'ロンドン風の街',side:-1,x0:-530,x1:-190,z0:-330,z1:10,spawn:[-360,-2,PI],sign:'#00603a',glow:[1,.66,.34]},
  D:{id:'D',name:'ワシントンDC風の街',side:1,x0:190,x1:610,z0:-360,z1:20,spawn:[400,6,PI],sign:'#6b3a1e',glow:[1,.8,.55]}
};
const bankN=x=>-97+5*sin((x+360)/62), bankS=x=>-47+5*sin((x+345)/70);
const rect=(a,b,c,d)=>[[a,b],[c,b],[c,d],[a,d]];
{ // 島の形（ロンドンは川で2つに分かれる）
  TOWN.T.slabs=[rect(-150,180,150,480)];TOWN.D.slabs=[rect(190,-360,610,20)];
  const n=[],s=[];for(let x=-190;x>=-530;x-=10)n.push([x,bankN(x)]);for(let x=-530;x<=-190;x+=10)s.push([x,bankS(x)]);
  TOWN.L.slabs=[[[-530,-330],[-190,-330],...n],[...s,[-190,10],[-530,10]]];
}
const roads=[];
const R=(t,pts,w,sw,o={})=>roads.push({t,w,sw,cls:2,...o,poly:new Poly(o.curve?smooth(pts):pts)});
// 東京風：大通りと路地
R('T',[[-150,330],[150,330]],14,4,{cls:3});
R('T',[[-20,200],[-20,460]],13.4,3.6,{cls:3});
R('T',[[75,200],[75,460]],19,3.6,{cls:3,med:3});
R('T',[[-105,200],[-105,460]],8.6,2.4);R('T',[[130,200],[130,460]],8.6,2.4);
R('T',[[-105,200],[130,200]],8.6,2.4);R('T',[[-105,460],[130,460]],8.6,2.4);
for(const a of[[[-62,200],[-62,330]],[[-105,262],[-20,262]],[[28,200],[28,330]],[[-20,268],[75,268]],[[28,330],[28,460]],[[-20,392],[75,392]],[[75,262],[130,262]],[[75,398],[130,398]]])R('T',a,5,0,{cls:1});
// ロンドン風：曲がった道と円形交差点
const RC=[-365,-180],RR=17;
R('L',[[-360,10],[-360,-22],[-358,-72],[-362,-118],[-365,-163]],11,3,{cls:3,curve:1});
R('L',Array.from({length:33},(_,i)=>{const a=PI/4+i/32*TAU;return[RC[0]+cos(a)*RR,RC[1]+sin(a)*RR]}),8.6,2.6,{ring:1,oneway:1});
R('L',[[-348,-180],[-305,-192],[-248,-166],[-190,-170]],10.6,3,{cls:3,curve:1});
R('L',[[-382,-180],[-430,-166],[-478,-188],[-503,-235],[-478,-290],[-420,-304],[-372,-298]],9,2.6,{curve:1});
R('L',[[-365,-197],[-352,-245],[-372,-298]],9,2.6,{curve:1});
R('L',[[-372,-298],[-300,-306],[-236,-290],[-215,-235],[-248,-166]],9,2.6,{curve:1});
R('L',[[-430,-166],[-440,-132],[-405,-117],[-362,-118],[-300,-121],[-249,-118]],9,2.8,{curve:1});
R('L',[[-248,-166],[-249,-118],[-250,-72],[-256,-22]],9.6,2.4,{curve:1});
R('L',[[-360,-22],[-310,-16],[-256,-22]],9,2.6,{curve:1});
// DC風：広い碁盤目と斜めの大通り
R('D',[[190,-205],[590,-205]],17,5,{cls:3});R('D',[[215,-95],[590,-95]],17,5,{cls:3});
R('D',[[215,-342],[215,-4]],12,4);R('D',[[590,-342],[590,-4]],12,4);
R('D',[[215,-342],[590,-342]],12,4);R('D',[[215,-4],[590,-4]],12,4);
R('D',[[400,20],[400,-342]],13.4,4.5,{cls:3});
for(const x of[300,500]){R('D',[[x,-342],[x,-205]],11.4,4);R('D',[[x,-95],[x,-4]],11.4,4)}
R('D',[[215,-273.5],[590,-273.5]],11.4,4);R('D',[[215,-49.5],[590,-49.5]],11.4,4);
R('D',[[500,-205],[300,-342]],14,4.5,{cls:3});R('D',[[500,-95],[300,-4]],14,4.5,{cls:3});
// 3つの橋
R('TL',[[-150,330],[-232,322],[-325,232],[-360,110],[-360,10]],12,1.6,{curve:1,bridge:1,cls:3});
R('LD',[[-190,-170],[-60,-182],[60,-205],[190,-205]],12,1.6,{curve:1,bridge:2,cls:3,nojam:1});
R('DT',[[400,20],[398,112],[335,250],[232,322],[150,330]],12,1.6,{curve:1,bridge:3,cls:3,nojam:1});
const zoneAt=(x,z)=>{for(const k in TOWN){const t=TOWN[k];if(x>=t.x0&&x<=t.x1&&z>=t.z0&&z<=t.z1)return k}return''};
const sideAt=(x,z)=>{const k=zoneAt(x,z);return k?TOWN[k].side:x>0&&z<190?1:-1};     // その場所の通行ルール（1=右側、-1=左側）

/* 交差点を自動で見つけ、道を区間(edge)に分ける */
const nodes=[],edges=[];
(function network(){
  const hits=roads.map(()=>[]),pts=[];
  const nodeFor=(x,z)=>{for(const n of pts)if(hypot(n.x-x,n.z-z)<8){n.x=(n.x*n.k+x)/(n.k+1);n.z=(n.z*n.k+z)/(n.k+1);n.k++;return n}const n={x,z,k:1,arms:[],id:pts.length};pts.push(n);return n};
  for(let i=0;i<roads.length;i++)for(let j=i+1;j<roads.length;j++){
    const A=roads[i].poly,B=roads[j].poly;
    for(const[sa,pa]of[[0,A.p[0]],[A.len,A.p[A.p.length-1]]])for(const[sb,pb]of[[0,B.p[0]],[B.len,B.p[B.p.length-1]]])
      if(hypot(pa[0]-pb[0],pa[1]-pb[1])<2){const n=nodeFor(pa[0],pa[1]);hits[i].push([sa,n]);hits[j].push([sb,n])}
    for(let a=1;a<A.p.length;a++)for(let b=1;b<B.p.length;b++){
      const p=A.p[a-1],q=A.p[a],r=B.p[b-1],s=B.p[b],dx=q[0]-p[0],dz=q[1]-p[1],ex=s[0]-r[0],ez=s[1]-r[1],D=dx*ez-dz*ex;if(abs(D)<1e-6)continue;
      const t=((r[0]-p[0])*ez-(r[1]-p[1])*ex)/D,u=((r[0]-p[0])*dz-(r[1]-p[1])*dx)/D,la=hypot(dx,dz),lb=hypot(ex,ez);
      const ta=a===1?-1.6/la:-1e-6,tb=a===A.p.length-1?1+1.6/la:1+1e-6,ua=b===1?-1.6/lb:-1e-6,ub=b===B.p.length-1?1+1.6/lb:1+1e-6;
      if(t<ta||t>tb||u<ua||u>ub)continue;
      const n=nodeFor(p[0]+dx*t,p[1]+dz*t);hits[i].push([clamp(A.c[a-1]+t*la,0,A.len),n]);hits[j].push([clamp(B.c[b-1]+u*lb,0,B.len),n])}}
  roads.forEach((r,i)=>{
    if(r.ring){const n=nodeFor(...r.poly.p[0]);hits[i].push([0,n],[r.poly.len,n])}
    const h=hits[i].sort((a,b)=>a[0]-b[0]),L=[];
    for(const q of h){const l=L[L.length-1];if(l&&l[1]===q[1]&&q[0]-l[0]<20)continue;L.push(q)}
    if(!L.length||L[0][0]>3)L.unshift([0,nodeFor(...r.poly.p[0])]);
    if(L[L.length-1][0]<r.poly.len-3)L.push([r.poly.len,nodeFor(...r.poly.p[r.poly.p.length-1])]);
    for(let k=1;k<L.length;k++){const[s0,a]=L[k-1],[s1,b]=L[k];
      const e={id:edges.length,r,t:r.t,w:r.w,sw:r.sw,cls:r.cls,med:r.med||0,oneway:!!r.oneway,ring:!!r.ring,bridge:r.bridge||0,a,b,poly:new Poly(r.poly.sub(s0,s1)),tr:[0,0],cw:[0,0],stop:[0,0],lanes:{}};
      e.len=e.poly.len;edges.push(e);
      const q0=e.poly.at(min(7,e.len/2)),q1=e.poly.at(max(e.len-7,e.len/2));
      a.arms.push({e,end:0,ang:atan2(q0.z-a.z,q0.x-a.x)});b.arms.push({e,end:1,ang:atan2(q1.z-b.z,q1.x-b.x)})}});
  for(const n of pts){n.arms.sort((a,b)=>a.ang-b.ang);nodes.push(n);
    const A=n.arms,deg=A.length;n.ring=A.some(a=>a.e.ring);n.t=A[0].e.t.length>1&&A[1]?A[1].e.t:A[0].e.t;
    n.sig=deg>=3&&!n.ring&&A.filter(a=>a.e.cls>=2).length>=3;
    for(const a of A){let t=deg===1?5:.2;for(const b of A){if(a===b)continue;const d=angDiff(a.ang,b.ang),s=abs(sin(d)),c=cos(d);if(s<.3){if(c>0)t=max(t,20);continue}
        t=max(t,(b.e.w/2+max(0,c)*a.e.w/2)/s+1.6)}
      a.tr=min(t,40,a.e.len*.42);a.e.tr[a.end]=a.tr;a.n=n;
      const zebra=deg>=3&&!a.e.ring&&a.e.cls>=2&&!(a.e.bridge);
      a.e.cw[a.end]=zebra?1:0;a.e.stop[a.end]=a.tr+(zebra?5.2:.8);
      a.minor=deg>=3&&!n.sig&&(n.ring?!a.e.ring:A.some(b=>b.e.cls>a.e.cls||(b.e.w>a.e.w+.1)))}
    if(n.sig){const g=[];for(const a of A){const o=((a.ang%PI)+PI)%PI;let k=g.findIndex(v=>{let d=abs(v-o);d=min(d,PI-d);return d<.42});if(k<0){k=g.length;g.push(o)}a.grp=k}
      n.phases=max(2,g.length);n.ph=0;n.st='g';n.tm=rr(2,9)}
  }
})();
const G_T=9,Y_T=2.6,R_T=1.6;
const sigOf=a=>!a.n.sig?'g':a.n.ph===a.grp?a.n.st:'r';
const armOf=(e,end)=>(end?e.b:e.a).arms.find(a=>a.e===e&&a.end===end);

/* 空き地の地図（2mごとに「道からどれだけ離れているか」を記録） */
const RES=2;
function inPoly(p,x,z){let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const a=p[i],b=p[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c}
function segD(x,z,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return hypot(x-a[0]-dx*t,z-a[1]-dz*t)}
for(const k in TOWN){const t=TOWN[k];t.nx=(t.x1-t.x0)/RES;t.nz=(t.z1-t.z0)/RES;t.free=new Float32Array(t.nx*t.nz);t.gap=new Float32Array(t.nx*t.nz);
  const E=edges.filter(e=>e.t.includes(k));t.edges=E.filter(e=>e.t===k);
  t.free.fill(99);t.gap.fill(99);
  for(const e of E)for(let i=1;i<e.poly.p.length;i++){const a=e.poly.p[i-1],b=e.poly.p[i],m=40;
    const i0=max(0,floor((min(a[0],b[0])-m-t.x0)/RES)),i1=min(t.nx-1,floor((max(a[0],b[0])+m-t.x0)/RES)),j0=max(0,floor((min(a[1],b[1])-m-t.z0)/RES)),j1=min(t.nz-1,floor((max(a[1],b[1])+m-t.z0)/RES));
    for(let j=j0;j<=j1;j++)for(let q=i0;q<=i1;q++){const d=segD(t.x0+(q+.5)*RES,t.z0+(j+.5)*RES,a,b)-e.w/2,o=j*t.nx+q;if(d<t.gap[o])t.gap[o]=d;if(d-e.sw<t.free[o])t.free[o]=d-e.sw}}
  if(k==='L')for(let j=0;j<t.nz;j++)for(let q=0;q<t.nx;q++){const x=t.x0+(q+.5)*RES,z=t.z0+(j+.5)*RES,d=max(bankN(x)-z,z-bankS(x))-2;t.free[j*t.nx+q]=min(t.free[j*t.nx+q],d)}
}
const cell=(t,x,z)=>{const i=floor((x-t.x0)/RES),j=floor((z-t.z0)/RES);return i<1||j<1||i>=t.nx-1||j>=t.nz-1?-1:j*t.nx+i};
const freeAt=(t,x,z)=>{const c=cell(t,x,z);return c<0?-9:t.free[c]},gapAt=(t,x,z)=>{const c=cell(t,x,z);return c<0?-9:t.gap[c]};
function footprint(t,x,z,r,w,d,fn){const c=cos(r),s=sin(r),n=max(1,round(w/1.6)),m=max(1,round(d/1.6));for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const a=(i/n-.5)*w,b=(j/m-.5)*d;if(fn(x+a*c+b*s,z-a*s+b*c)===false)return false}return true}
const fits=(t,x,z,r,w,d,g=.15)=>footprint(t,x,z,r,w-.8,d-.8,(a,b)=>freeAt(t,a,b)>g);
const occupy=(t,x,z,r,w,d)=>footprint(t,x,z,r,w,d,(a,b)=>{const c=cell(t,a,b);if(c>=0)t.free[c]=-5});

/* 当たり判定の壁（回転した長方形） */
const HC=16,hash=new Map();
function solid(x,z,w,d,r=0){const o={x,z,w:w/2,d:d/2,c:cos(r),s:sin(r)},R=hypot(w,d)/2;
  for(let i=floor((x-R)/HC);i<=floor((x+R)/HC);i++)for(let j=floor((z-R)/HC);j<=floor((z+R)/HC);j++){const k=i*4096+j;let l=hash.get(k);if(!l)hash.set(k,l=[]);l.push(o)}return o}
const near=(x,z)=>hash.get(floor(x/HC)*4096+floor(z/HC))||[];

