/* ============================================================
   車の形：なめらかな面を計算で作り、灯火・窓・溝を面に沿って貼る
   色分け番号  1=塗装 2=ガラス 3=ゴム 4=メッキ 5=黒い樹脂 6=灯火
   ============================================================ */
const BODY=[1,1,1],GLASS=[.02,.024,.028],TIRE=[.012,.012,.013],PLAS=[.018,.018,.02],CHR=[.72,.73,.75],LENS=[1,.96,.88],RED=[.55,.012,.008],AMB=[.9,.3,.02];
/* 断面をつないで車体を作る。st=[z,下y,中y,上y,下幅,中幅,上幅] */
function loft(g,st,k,m=0,e=0){const pt=(s,i)=>i<3?[[s[4],s[1]],[s[5],s[2]],[s[6],s[3]]][i]:[[-s[6],s[3]],[-s[5],s[2]],[-s[4],s[1]]][i-3];
  for(let i=0;i<6;i++){const j=(i+1)%6,q=[];for(let a=1;a<st.length;a++){const A=pt(st[a-1],i),B2=pt(st[a-1],j),C=pt(st[a],i),z0=st[a-1][0],z1=st[a][0];const u=[B2[0]-A[0],B2[1]-A[1],0],v=[C[0]-A[0],C[1]-A[1],z1-z0];let n=[u[1]*v[2],-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=-(hypot(...n)||1);q.push(n.map(t=>t/l))}
    let pa=0;st.forEach((s,a)=>{const n0=q[max(0,a-1)],n1=q[min(q.length-1,a)],n=[n0[0]+n1[0],n0[1]+n1[1],n0[2]+n1[2]],l=hypot(...n)||1,A=pt(s,i),B2=pt(s,j);const x=g.v(A[0],A[1],s[0],n[0]/l,n[1]/l,n[2]/l,0,0,k,e,m);g.v(B2[0],B2[1],s[0],n[0]/l,n[1]/l,n[2]/l,0,0,k,e,m);if(a)g.I.push(pa,x,pa+1,x,x+1,pa+1);pa=x})}
  for(const[s,f]of[[st[0],1],[st[st.length-1],-1]]){const p=[0,1,2,3,4,5].map(i=>[pt(s,i)[0],pt(s,i)[1],s[0]]);for(let i=1;i<5;i++)f>0?g.tri(p[0],p[i],p[i+1],k,e,m):g.tri(p[0],p[i+1],p[i],k,e,m)}}
const spl=(k,x)=>{ // [位置,値] の並びをなめらかにつなぐ
  const n=k.length-1;if(x<=k[0][0])return k[0][1];if(x>=k[n][0])return k[n][1];let i=0;while(x>k[i+1][0])i++;const a=k[i],b=k[i+1],h=b[0]-a[0],s=(b[1]-a[1])/h,m=j=>j<=0||j>=n?(j<=0?(k[1][1]-k[0][1])/(k[1][0]-k[0][0]):(k[n][1]-k[n-1][1])/(k[n][0]-k[n-1][0])):((l,r)=>l*r<=0?0:2*l*r/(l+r))((k[j][1]-k[j-1][1])/(k[j][0]-k[j-1][0]),(k[j+1][1]-k[j][1])/(k[j+1][0]-k[j][0]));
  const t=(x-a[0])/h,m0=m(i)*h,m1=m(i+1)*h,t2=t*t,t3=t2*t;return(2*t3-3*t2+1)*a[1]+(t3-2*t2+t)*m0+(-2*t3+3*t2)*b[1]+(t3-t2)*m1};
/* 格子の点から、なめらかな法線つきの面を作る。idf(i,j) が材質番号と色を返す（-1で面なし） */
function skin(g,P,ni,nj,idf,uvf){const at=(i,j)=>P[i*nj+j],N=[];
  for(let i=0;i<ni;i++)for(let j=0;j<nj;j++){let ax=0,ay=0,az=0;const c=at(i,j);
    for(const[a,b]of[[[i+1,j],[i,j+1]],[[i,j+1],[i-1,j]],[[i-1,j],[i,j-1]],[[i,j-1],[i+1,j]]]){if(a[0]<0||b[0]<0||a[1]<0||b[1]<0||a[0]>=ni||b[0]>=ni||a[1]>=nj||b[1]>=nj)continue;const p=at(...a),q=at(...b),ux=p[0]-c[0],uy=p[1]-c[1],uz=p[2]-c[2],vx=q[0]-c[0],vy=q[1]-c[1],vz=q[2]-c[2];let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;const l=hypot(x,y,z);if(l<1e-7)continue;ax+=x/l;ay+=y/l;az+=z/l}
    const l=hypot(ax,ay,az)||1;N.push([ax/l,ay/l,az/l])}
  const cache=new Map(),V=(i,j,m,k,e)=>{const key=i*1000+j+'_'+m+'_'+k[0].toFixed(3);let v=cache.get(key);if(v===undefined){const p=at(i,j),n=N[i*nj+j],u=uvf?uvf(p):[9,9];v=g.v(p[0],p[1],p[2],n[0],n[1],n[2],u[0],u[1],k,e||0,m);cache.set(key,v)}return v};
  for(let i=0;i<ni-1;i++)for(let j=0;j<nj-1;j++){const f=idf(i,j);if(!f)continue;const[m,k,e]=f,a=V(i,j,m,k,e),b=V(i+1,j,m,k,e),c=V(i+1,j+1,m,k,e),d=V(i,j+1,m,k,e);g.I.push(a,b,c,a,c,d)}}
/* 面へ向けて線を飛ばし、当たった点を返す（部品を面に沿わせるため） */
function caster(g){const P=g.P,I=g.I,tr=[];for(let i=0;i<I.length;i+=3)tr.push([I[i]*3,I[i+1]*3,I[i+2]*3]);
  return(o,d)=>{let best=1e9;for(const[a,b,c]of tr){const ex=P[b]-P[a],ey=P[b+1]-P[a+1],ez=P[b+2]-P[a+2],fx=P[c]-P[a],fy=P[c+1]-P[a+1],fz=P[c+2]-P[a+2],px=d[1]*fz-d[2]*fy,py=d[2]*fx-d[0]*fz,pz=d[0]*fy-d[1]*fx,D=ex*px+ey*py+ez*pz;if(abs(D)<1e-9)continue;const tx=o[0]-P[a],ty=o[1]-P[a+1],tz=o[2]-P[a+2],u=(tx*px+ty*py+tz*pz)/D;if(u<-1e-5||u>1.00001)continue;const qx=ty*ez-tz*ey,qy=tz*ex-tx*ez,qz=tx*ey-ty*ex,v=(d[0]*qx+d[1]*qy+d[2]*qz)/D;if(v<-1e-5||u+v>1.00001)continue;const t=(fx*qx+fy*qy+fz*qz)/D;if(t>1e-4&&t<best)best=t}
    return best<1e8?[o[0]+d[0]*best,o[1]+d[1]*best,o[2]+d[2]*best]:null}}
/* 面に沿った部品。dir: f前 r後 s横(+x) o横(-x) t上。q=[[a,b]×4] 左下→右下→右上→左上（外から見て） */
let LO=0; // 1のとき、遠くの車・影・映り込み用の軽い形を作る
function patch(g,cast,dir,q,nu,nv,off,k,m,e=0,bulge=0){if(LO){if(dir==='s'||dir==='o')return;nu=min(nu,2);nv=1}const D={f:[0,0,-1],r:[0,0,1],s:[-1,0,0],o:[1,0,0],t:[0,-1,0]}[dir],O=(a,b)=>dir==='f'?[a,b,9]:dir==='r'?[-a,b,-9]:dir==='s'?[9,b,-a]:dir==='o'?[-9,b,a]:[a,9,-b];const pts=[];let last=null;
  for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){const u=i/nu,v=j/nv,a=lerp(lerp(q[0][0],q[1][0],u),lerp(q[3][0],q[2][0],u),v),b=lerp(lerp(q[0][1],q[1][1],u),lerp(q[3][1],q[2][1],u),v);let h=cast(O(a,b),D);if(!h)h=last?[last[0],last[1],last[2]]:null;if(!h)return;last=h;const w=off+bulge*Math.pow(4*u*(1-u)*4*v*(1-v),.4);pts.push([h[0]-D[0]*w,h[1]-D[1]*w,h[2]-D[2]*w])}
  skin(g,pts,nu+1,nv+1,()=>[m,k,e])}
/* 車輪：丸い肩のタイヤ＋5本スポーク */
function wheelAt(g,x,y,z,r,w,sd=1,rim=[.42,.43,.45]){rim=rim===CHR?[.62,.63,.65]:rim;if(LO){const pr=[[-.5,.55],[-.5,.92],[-.15,1],[.15,1],[.5,.92],[.5,.68],[.3,.0]],n=9,pt=[];for(const q of pr)for(let j=0;j<=n;j++){const a=j/n*TAU;pt.push([x+q[0]*w*sd,y+sin(a)*q[1]*r,z+cos(a)*q[1]*r*sd])}skin(g,pt,pr.length,n+1,i=>i>=5?[5,[.2,.2,.21]]:[3,TIRE]);return}const pr=[[.0,.62],[-.5,.64],[-.5,.90],[-.40,.985],[-.2,1],[.2,1],[.40,.985],[.5,.90],[.5,.70],[.44,.66]],n=20,pt=[];
  for(let i=0;i<pr.length;i++)for(let j=0;j<=n;j++){const a=j/n*TAU,q=pr[i];pt.push([x+q[0]*w*sd,y+sin(a)*q[1]*r,z+cos(a)*q[1]*r*sd])}skin(g,pt,pr.length,n+1,i=>i>=8?[5,rim]:[3,TIRE]);
  // ホイール（奥の暗い皿、縁、スポーク）
  const d=(ox,r0,r1,ox1,k,m)=>{const p=[];for(const[o,q]of[[ox,r0],[ox1,r1]])for(let j=0;j<=n;j++){const a=j/n*TAU;p.push([x+o*w*sd,y+sin(a)*q*r,z+cos(a)*q*r*sd])}skin(g,p,2,n+1,()=>[m,k])};
  d(.44,.665,.60,.30,rim,5);d(.30,.60,.0,.16,[.02,.02,.022],5);
  for(let i=0;i<5;i++){const a=i/5*TAU,c=cos(a),s=sin(a),q=(u,v,o)=>[x+o*w*sd,y+(s*u+c*v)*r,z+(c*u-s*v)*r*sd];const A=.075,Bq=.05,X=.47,Y=.38;g.quad(q(.08,-A,X),q(.08,A,X),q(.63,Bq,Y),q(.63,-Bq,Y),rim,0,0,5);g.quad(q(.08,-A,.2),q(.08,-A,X),q(.63,-Bq,Y),q(.63,-Bq,.2),rim,0,0,5);g.quad(q(.08,A,X),q(.08,A,.2),q(.63,Bq,.2),q(.63,Bq,Y),rim,0,0,5)}
  d(.47,.15,.0,.50,rim,5)}
/* 乗用車 */
function carGeo(p,wheels=true){const g=new Geo(),{L,W,H,b}=p,l=L/2,hw=W/2,y0=p.y0||.17,wr0=p.wr0||.32,Ra=wr0+.055,cw=l-p.hood,rb=-l+p.trunk,rc=p.rc||.34;
  // 高さの線（前→後ろの形）
  const top=[[-l,p.tail-.05],[-l+.16,p.tail+.0],[min(rb,-l+.4),max(p.tail,b-.03)],[rb+.35,b],[0,b+.005],[cw-.1,b],[lerp(cw,l,.45),lerp(b,p.nose,.42)],[l-.18,p.nose+.015],[l,p.nose-.05]].filter((q,i,A)=>!i||q[0]>A[i-1][0]+.02);
  const wid=z=>{const f=clamp((z-(l-1.15))/1.15,0,1),r=clamp((-z-(l-.95))/.95,0,1);return hw*(1-.12*f*f-.085*r*r)};
  const zs=[],add=z=>{if(!zs.some(q=>abs(q-z)<.045))zs.push(z)};for(const w of[p.wf,p.wr]){add(w);for(const d of LO?[.40]:[.2,.33,.42,.55])for(const s of[-1,1])if(abs(w+s*d)<l-rc*.9)add(w+s*d)}add(cw);add(rb+.05);for(let z=-l+rc;z<=l-rc+.01;z+=LO?.62:.24)add(z);zs.sort((a,b)=>a-b);
  const sec=(z,inset)=>{const w=wid(z)-inset*.94,t=spl(top,z),y1=y0+(abs(z)>l-.7?.05*clamp((abs(z)-l+.7)/.7,0,1):0),cr=.035+.02*clamp((abs(z)-1)/1,0,1),sh=t-.05;
    const near=min(abs(z-p.wf),abs(z-p.wr)),fl=.018*(1-smooth01((near-Ra)/.2));return[[w*.90,y1],[w*.965,y1+.05],[w*.985+fl,lerp(y1,sh,.25)],[w*1+fl,lerp(y1,sh,.5)],[w*.995+fl*.5,lerp(y1,sh,.72)],[w*.975,sh-.045],[w*.945,sh+.005],[w*.88,t-.012],[w*.6,t+cr*.6],[w*.3,t+cr*.92],[0,t+cr]]};
  const smooth01=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};const nj=23,rows=[];
  const row=(z,ins,pull)=>{const s=sec(clamp(z,-l,l),ins),t=spl(top,clamp(z,-l,l)),yc=lerp(y0,t,.52),r=[];for(let j=0;j<21;j++){const a=j<=10?j:20-j,q=s[a],k=pull||0;r.push([(j<=10?-1:1)*q[0]*(1-k),lerp(q[1]-(q[1]>yc?ins*.5:-ins*.3),yc,k),z])}r.unshift([0,r[0][1],z]);r.push([0,r[0][1],z]);rows.push(r)};
  row(-l-.012,rc*.75,.96);row(-l-.010,rc*.72,.5);for(const a of LO?[80,35]:[90,68,46,24])row(-l+rc-rc*sin(a*PI/180),rc*.72*(1-cos(a*PI/180)));
  for(const z of zs)row(z,0);for(const a of LO?[35,80]:[24,46,68,90])row(l-rc+rc*sin(a*PI/180),rc*.72*(1-cos(a*PI/180)));row(l+.014,rc*.72,.5);row(l+.018,rc*.75,.96);
  const P=[].concat(...rows),uvf=q=>{const d=abs(q[2]-p.wf)<abs(q[2]-p.wr)?q[2]-p.wf:q[2]-p.wr;return[abs(d),q[1]-wr0]};
  skin(g,P,rows.length,nj,(i,j)=>{const m=(rows[i][j][1]+rows[i][min(nj-1,j+1)][1])/2;return i>1&&i<rows.length-3&&m<y0+.085?[5,PLAS]:[1.25,BODY]},uvf);
  const cb=caster(g);
  // 窓と屋根
  const t0=H-.075,wb=hw*.90,wt=hw*(p.tumble||.74),f0=cw+.10,f1=cw-p.rake,r1=rb+p.rrake,r0=rb-.0,hR=z=>z>f1?spl([[f1-.3,1],[f1,.965],[lerp(f1,f0,.5),.60],[f0,.0]],z):z<r1?spl([[r0,0],[lerp(r0,r1,.42),.56],[r1,.95],[r1+.35,1]],z):1;
  const gz=[r0,lerp(r0,r1,.12),lerp(r0,r1,.3),lerp(r0,r1,.55),lerp(r0,r1,.8),r1,r1+.14];const mp=(f1+r1)/2+(p.bp||0),i0=gz.length-1;for(const q of[lerp(r1,mp,.5),mp-.045,mp+.045,lerp(mp,f1,.5),f1-.14,f1,lerp(f1,f0,.2),lerp(f1,f0,.45),lerp(f1,f0,.7),lerp(f1,f0,.88),f0])gz.push(q);
  const G=[],gn=17;for(const z of gz){const h=hR(z)*(t0-b),full=clamp(h/(t0-b),0,1),bw=wb*(1-.10*smooth01((z-f1)/(f0-f1))-.06*smooth01((r1-z)/(r1-r0))),tw=lerp(bw,min(bw,wt),full),yb=b-.02,yt=b+h,cr=.055*full+.0,xs=[[bw,yb],[lerp(bw,tw,.12),lerp(yb,yt,.12)],[lerp(bw,tw,.55),lerp(yb,yt,.55)],[lerp(bw,tw,.86)+.004,lerp(yb,yt,.87)],[tw-.012,yt-.012],[tw*.93,yt+cr*.38],[tw*.72,yt+cr*.68],[tw*.38,yt+cr*.94],[0,yt+cr]];
    // 前後のガラスは上から見て丸く張り出す
    for(let j=0;j<gn;j++){const a=j<=8?j:16-j,q=xs[a],s=j<=8?-1:1,u=1-(q[0]/bw)**2,bo=(z>f1?.16*smooth01((z-f1)/(f0-f1)*1.4):z<r1?-.09*smooth01((r1-z)/(r1-r0)*1.4):0)*u;G.push([s*q[0],q[1],z+bo])}}
  const zi=z=>gz.findIndex(q=>abs(q-z)<1e-6),iB=zi(mp-.045),iF=zi(f1),iR=zi(r1),RF=p.roof||BODY,rm=1;
  skin(g,G,gz.length,gn,(i,j)=>{const a=j<8?j:15-j;if(a>=4){if(i>=iF)return a===4?[1,RF]:[2,GLASS];if(i<iR)return a===4?[1,RF]:(i<1&&!p.wag?[1,BODY]:[2,GLASS]);return[rm,RF]}
    if(a===3)return[1,RF];if(a===0)return i>=iF+3?[1,BODY]:[5,PLAS];if(i===iB)return[5,PLAS];if(i<(p.cp||iR-0))return[1,RF];if(i>=iF+3)return[5,PLAS];return[2,GLASS]});
  const cg=caster(g),h=hw,N=p.nose,TL=p.tail,Pp=(d,q,nu,nv,o,k,m,e,bu)=>patch(g,cb,d,q,nu,nv,o,k,m,e,bu),two=(d,q,...r)=>{Pp(d,q,...r);Pp(d,[[-q[1][0],q[1][1]],[-q[0][0],q[0][1]],[-q[3][0],q[3][1]],[-q[2][0],q[2][1]]],...r)};
  // 前：ライト、格子、下の空気口、ナンバー
  if(p.round){for(const s of[-1,1]){g.geom(new T.SphereGeometry(.128,16,10),new T.Matrix4().makeScale(1,1,.5).setPosition(s*h*.60,N-.165,l-.045),LENS,1.6,6);const q=[];for(const[r,o]of[[.128,.0],[.152,.022],[.165,-.03]])for(let j=0;j<=18;j++){const a=-j/18*TAU;q.push([s*h*.60+sin(a)*r,N-.165+cos(a)*r,l-.03+o])}skin(g,q,3,19,()=>[4,CHR])}}
  else{two('f',[[h*.44,N-.235],[h*.86,N-.20],[h*.865,N-.075],[h*.40,N-.125]],6,2,.008,[.03,.03,.035],2);two('f',[[h*.50,N-.205],[h*.80,N-.18],[h*.80,N-.105],[h*.47,N-.14]],4,1,.013,LENS,6,1.7)}
  const gw=p.grille||.4;Pp('f',[[-h*gw,N-.27],[h*gw,N-.27],[h*(gw-.03),N-.14],[-h*(gw-.03),N-.14]],5,2,.006,PLAS,5);for(let i=0;i<3;i++)Pp('f',[[-h*gw,N-.245+i*.036],[h*gw,N-.245+i*.036],[h*gw,N-.237+i*.036],[-h*gw,N-.237+i*.036]],5,1,.012,CHR,4);
  Pp('f',[[-h*.62,y0+.14],[h*.62,y0+.14],[h*.56,y0+.225],[-h*.56,y0+.225]],6,1,.006,PLAS,5);two('f',[[h*.67,y0+.15],[h*.80,y0+.155],[h*.80,y0+.215],[h*.67,y0+.21]],2,1,.008,[.8,.8,.78],6,.25);
  Pp('f',[[-.165,.36],[.165,.36],[.165,.45],[-.165,.45]],1,1,.02,[.78,.79,.74],0);
  // 後ろ：灯火、ナンバー、下の樹脂
  const rl=p.rl||[.60,.90,-.25,-.09],lx=(q,y0_,y1_,x0_,x1_)=>[[h*lerp(rl[0],rl[1],x0_),TL+lerp(rl[2],rl[3],y0_)],[h*lerp(rl[0],rl[1],x1_),TL+lerp(rl[2],rl[3],y0_)],[h*lerp(rl[0],rl[1],x1_),TL+lerp(rl[2],rl[3],y1_)],[h*lerp(rl[0],rl[1],x0_),TL+lerp(rl[2],rl[3],y1_)]];
  two('r',lx(0,-.09,1.09,-.07,1.05),4,3,.004,PLAS,5);two('r',lx(0,0,1,0,1),4,3,.012,[.20,.004,.003],6,.18,.006);two('r',lx(0,.56,.72,.08,.92),4,1,.021,RED,6,1.9,.006);two('r',lx(0,.80,.94,.08,.92),4,1,.020,[.30,.006,.004],6,.35,.006);
  {const yc=lerp(y0,TL-.05,.52);Pp('r',[[-h*.80,yc-.030],[h*.80,yc-.030],[h*.80,yc+.026],[-h*.80,yc+.026]],10,1,.016,p.chrome?CHR:PLAS,p.chrome?4:5);if(!p.round){const yf=lerp(y0,N-.05,.52);Pp('f',[[-h*.74,yf-.016],[h*.74,yf-.016],[h*.74,yf+.014],[-h*.74,yf+.014]],10,1,.014,PLAS,5)}}two('r',lx(0,.10,.30,.10,.42),2,1,.02,[.42,.42,.42],6,.03);
  Pp('r',[[-.20,TL-.30],[.20,TL-.30],[.20,TL-.175],[-.20,TL-.175]],2,1,.004,PLAS,5);if(!p.noplate)Pp('r',[[-.165,TL-.285],[.165,TL-.285],[.165,TL-.195],[-.165,TL-.195]],1,1,.012,[.78,.79,.74],0,.25);Pp('r',[[-h*.80,y0+.135],[h*.80,y0+.135],[h*.76,y0+.25],[-h*.76,y0+.25]],8,1,.007,PLAS,5);two('r',[[h*.58,y0+.275],[h*.74,y0+.275],[h*.74,y0+.31],[h*.58,y0+.31]],2,1,.01,[.4,.01,.008],6,.2);
  if(rb<-l+.5)Pp('r',[[-h*.66,TL-.07],[h*.66,TL-.07],[h*.66,TL-.062],[-h*.66,TL-.062]],6,1,.004,PLAS,5);
  // 横：ドアの溝、取っ手、鏡、下の飾り
  for(const d of['s','o']){const s=d==='s'?1:-1,Z=z=>-s*z,ln=(z,y1,y2,w=.011,dz=0)=>{const a=Z(z),e2=Z(z+dz);patch(g,cb,d,[[a-w/2,y1],[a+w/2,y1],[e2+w/2,y2],[e2-w/2,y2]],1,6,.0035,[.006,.006,.006],3)};const zf=min(cw-.16,p.wf-Ra-.05),zr=max(r1+.02,p.wr+Ra*.55);ln(zf,y0+.10,b-.055);ln(mp,y0+.10,b-.055);ln(zr+.02,p.wr+Ra<zr?y0+.1:wr0+Ra*.75,b-.055,.011,.02);
    for(const z of[mp+.17,zr+.24]){const a=Z(z);patch(g,cb,d,[[a-.085,b-.165],[a+.085,b-.165],[a+.085,b-.138],[a-.085,b-.138]],2,1,.022,p.chrome?CHR:BODY,p.chrome?4:1)}
    const A=Z(zf),E2=Z(zr);patch(g,cb,d,[[min(A,E2),y0+.095],[max(A,E2),y0+.095],[max(A,E2),y0+.125],[min(A,E2),y0+.125]],6,1,.006,p.chrome?CHR:PLAS,p.chrome?4:5);
    // 窓の下の飾り線
    patch(g,cb,d,[[Z(s>0?f1+.42:r1),b-.052],[Z(s>0?r1:f1+.42),b-.052],[Z(s>0?r1:f1+.42),b-.040],[Z(s>0?f1+.42:r1),b-.040]],6,1,.006,p.chrome?CHR:PLAS,p.chrome?4:5);
    const mz=cw-.30;g.beam([s*hw*.90,b+.02,mz],[s*(hw+.07),b+.055,mz],.05,PLAS);const mg=new T.SphereGeometry(1,12,8);g.geom(mg,new T.Matrix4().makeScale(.105,.072,.062).setPosition(s*(hw+.105),b+.075,mz),p.roof?p.roof:BODY,0,1);g.box(s*(hw+.105),b+.022,mz-.058,.165,.105,.01,0,[.35,.38,.4],{m:4})}
  // 床と車輪の奥
  g.box(0,.2,0,hw*1.62,.42,L*.86,0,[.004,.004,.004],{b:1,m:3});
  g.box(0,.24,-l+.05,.12,.05,.12,0,CHR,{b:1,m:4});
  if(wheels)for(const s of[-1,1])for(const z of[p.wf,p.wr])wheelAt(g,s*(hw-.115),wr0,z,wr0,.215,s,p.rim);
  if(p.extra)p.extra(g,p);return g}
const roofLamp=(k)=>(g,p)=>{g.box(0,p.H-.03,-.15,.62,.05,.24,0,PLAS,{m:5});g.box(0,p.H+.02,-.15,.5,.15,.17,0,lin(k),{e:1.1,m:6})};
const CARS={
  hero:{L:3.86,W:1.70,H:1.43,b:.90,hood:1.02,trunk:.10,nose:.80,tail:.90,rake:.66,rrake:.34,wf:1.22,wr:-1.2,round:1,roof:lin('#f4efe2'),chrome:1,tumble:.76,rl:[.66,.92,-.30,-.10],noplate:1,wag:1},
  sedan:{L:4.6,W:1.80,H:1.43,b:.90,hood:1.26,trunk:.70,nose:.74,tail:.90,rake:.86,rrake:.74,wf:1.40,wr:-1.38,chrome:1,rl:[.50,.90,-.20,-.07]},
  kei:{L:3.4,W:1.48,H:1.74,b:1,hood:.50,trunk:.03,nose:.86,tail:.99,rake:.56,rrake:.16,wf:1.18,wr:-1.2,tumble:.84,wr0:.28,rc:.24,rl:[.78,.93,-.34,-.02],wag:1},
  taxi:{L:4.4,W:1.70,H:1.70,b:1.0,hood:.96,trunk:.05,nose:.84,tail:.98,rake:.76,rrake:.26,wf:1.36,wr:-1.34,extra:roofLamp('#fff2c0'),tumble:.80,rl:[.76,.93,-.42,-.06],wag:1,chrome:1},
  cab:{L:4.5,W:1.80,H:1.80,b:1.02,hood:1.16,trunk:.10,nose:.92,tail:.98,rake:.52,rrake:.46,wf:1.42,wr:-1.34,round:1,extra:roofLamp('#ffb52e'),tumble:.80,chrome:1,grille:.3,rl:[.76,.93,-.30,-.06],wag:1},
  suv:{L:4.8,W:1.95,H:1.80,b:1.08,hood:1.16,trunk:.06,nose:.96,tail:1.06,rake:.66,rrake:.34,wf:1.46,wr:-1.42,wr0:.38,tumble:.80,rl:[.62,.92,-.20,-.05],wag:1,y0:.24,grille:.45}};
/* 箱型の車体（トラック・バス） */
function boxShell(g,x0,z0,z1,w,y0,y1,rc,k,m){const zs=[],rows=[],nj=15;const S=ins=>{const W=w/2-ins,t=y1-ins*.8,q=[[W*.97,y0+ins*.3],[W,y0+.1],[W,lerp(y0,t,.5)],[W-.005,t-.16],[W-.05,t-.04],[W-.16,t-.002],[0,t+.03]];return q};
  const R=(z,ins,pull=0)=>{const s=S(ins),yc=(y0+y1)/2,r=[];for(let j=0;j<13;j++){const a=j<=6?j:12-j;r.push([x0+(j<=6?-1:1)*s[a][0]*(1-pull),lerp(s[a][1],yc,pull),z])}r.unshift([x0,r[0][1],z]);r.push([x0,r[0][1],z]);rows.push(r)};
  R(z0-.01,rc*.8,.97);R(z0-.01,rc*.8,.4);for(const a of[90,60,30,0])R(z0+rc-rc*sin(a*PI/180),rc*.8*(1-cos(a*PI/180)));const n=max(2,round((z1-z0)/.9));for(let i=1;i<n;i++)R(lerp(z0+rc,z1-rc,i/n),0);for(const a of[0,30,60,90])R(z1-rc+rc*sin(a*PI/180),rc*.8*(1-cos(a*PI/180)));R(z1+.01,rc*.8,.4);R(z1+.01,rc*.8,.97);
  const h=new Geo();skin(h,[].concat(...rows),rows.length,nj,()=>[m,k]);const b=g.n;for(let i=0;i<h.n;i++)g.v(h.P[i*3],h.P[i*3+1],h.P[i*3+2],h.N[i*3],h.N[i*3+1],h.N[i*3+2],h.U[i*2],h.U[i*2+1],[h.C[i*3],h.C[i*3+1],h.C[i*3+2]],h.E[i],h.M[i]);for(const i of h.I)g.I.push(b+i);return caster(h)}
const sq=(a,b,c,d)=>[[a,b],[c,b],[c,d],[a,d]];
function boxTruck(){const g=new Geo(),c=boxShell(g,0,1.18,2.72,1.78,.42,2.02,.13,BODY,1),P=(d,q,...r)=>patch(g,c,d,q,...r);
  P('f',[[-.80,1.12],[.80,1.12],[.74,1.86],[-.74,1.86]],6,3,.012,GLASS,2);P('f',sq(-.62,.72,.62,.92),4,1,.01,PLAS,5);P('f',sq(-.84,.44,.84,.60),4,1,.03,[.5,.5,.52],5);P('f',sq(-.165,.62,.165,.71),1,1,.03,[.78,.79,.74],0);for(const s of[-1,1])P('f',s>0?sq(.60,.70,.83,.86):sq(-.83,.70,-.60,.86),2,1,.018,LENS,6,1.6);
  for(const d of['s','o']){const s=d==='s'?1:-1,f=(a,b)=>[min(-s*a,-s*b),max(-s*a,-s*b)],[a,b]=f(1.42,2.44);P(d,[[a,1.14],[b,1.14],[s>0?b:b,1.80],[s>0?a+.12:a,1.80]],3,2,.01,GLASS,2);const[c1,c2]=f(1.30,1.312);P(d,sq(c1,.5,c2,1.9),1,5,.004,[.006,.006,.006],3);g.beam([s*.86,1.55,2.5],[s*1.05,1.60,2.52],.03,PLAS);g.box(s*1.08,1.36,2.52,.16,.34,.06,0,PLAS,{m:5,b:1});for(const z of[1.9,-1.7])wheelAt(g,s*.80,.37,z,.37,.24,s,[.5,.5,.52])}
  const k=[.74,.75,.76],q=boxShell(g,0,-2.72,1.10,1.90,.70,2.76,.05,k,1);for(const d of['s','o'])patch(g,q,d,sq(d==='s'?-1.0:-2.6,1.55,d==='s'?2.6:1.0,1.95),4,1,.006,BODY,1);patch(g,q,'r',sq(-.008,.8,.008,2.6),1,4,.006,[.05,.05,.05],5);for(const s of[-1,1]){patch(g,q,'r',sq(s*.7-.02,.8,s*.7+.02,2.6),1,4,.02,CHR,4);g.box(s*.72,.50,-2.70,.32,.12,.06,0,RED,{e:1.2,m:6,b:1})}
  g.box(0,.42,-.7,1.1,.26,4,0,PLAS,{b:1,m:5});g.box(0,.36,-2.62,1.7,.10,.08,0,[.5,.1,.08],{b:1,m:5});g.box(0,.58,-2.71,.33,.10,.02,0,[.78,.79,.74],{e:.2});g.box(.7,.40,.1,.4,.34,.9,0,PLAS,{b:1,m:5});return g}
function bigBus(dbl){const g=new Geo(),L=dbl?9.6:10.4,W=2.46,H=dbl?4.30:3.06,l=L/2,c=boxShell(g,0,-l,l,W,.30,H,.30,BODY,1),P=(d,q,...r)=>patch(g,c,d,q,...r),h=W/2;
  const band=(d,y0,y1,a,b,n)=>{const s=d==='s'?1:-1,A=min(-s*a,-s*b),Z=max(-s*a,-s*b);P(d,sq(A,y0,Z,y1),10,2,.006,PLAS,5);for(let i=0;i<n;i++){const u=lerp(A,Z,i/n)+.035,v=lerp(A,Z,(i+1)/n)-.035;P(d,sq(u,y0+.04,v,y1-.04),2,1,.012,GLASS,2)}};
  for(const d of['s','o']){band(d,1.24,2.12,l-.55,-l+.55,7);if(dbl)band(d,2.78,3.68,l-.40,-l+.40,8);const s=d==='s'?1:-1;P(d,sq(-l+.6,dbl?2.26:.98,l-.6,dbl?2.62:1.10),10,1,.008,dbl?[.80,.70,.50]:[.75,.74,.70],1);P(d,sq(-l+.4,.36,l-.4,.44),10,1,.01,PLAS,5);
    for(const z of[l-2.1,-l+2.3]){g.geom(new T.CylinderGeometry(.60,.60,.06,24,1,false).rotateZ(PI/2),new T.Matrix4().makeTranslation(s*(h-.022),.50,z),[.004,.004,.004],0,3);wheelAt(g,s*(h-.12),.48,z,.48,.30,s,[.55,.56,.58])}
    if(s<0){for(const z of[l-.95,dbl?-l+1:.4]){P(d,sq(z-.55,.42,z+.55,2.2),2,3,.016,PLAS,5);for(const o of[-.5,.03])P(d,sq(z+o,.52,z+o+.47,2.12),1,2,.022,GLASS,2)}}
    g.beam([s*(h-.05),2.3,l-.1],[s*(h+.14),2.25,l+.16],.035,PLAS);g.box(s*(h+.14),1.72,l+.18,.2,.44,.09,0,PLAS,{m:5,b:1})}
  P('f',[[-h*.90,1.05],[h*.90,1.05],[h*.88,2.22],[-h*.88,2.22]],8,3,.014,GLASS,2);P('f',sq(-h*.72,dbl?2.30:2.42,h*.72,dbl?2.66:2.78),6,1,.016,[.01,.01,.01],2);P('f',sq(-h*.52,dbl?2.37:2.49,h*.52,dbl?2.59:2.71),4,1,.024,[1,.62,.12],6,.9);if(dbl){P('f',sq(-h*.88,2.80,h*.88,3.68),8,2,.014,GLASS,2);P('r',sq(-h*.80,2.85,h*.80,3.62),6,2,.012,GLASS,2)}
  P('f',sq(-h*.55,.50,h*.55,.72),4,1,.012,PLAS,5);P('f',sq(-.26,.36,.26,.47),1,1,.02,dbl?[.8,.8,.78]:[.78,.79,.74],0);for(const s of[-1,1]){P('f',s>0?sq(h*.62,.62,h*.88,.80):sq(-h*.88,.62,-h*.62,.80),3,1,.016,LENS,6,1.7);P('r',s>0?sq(h*.72,.75,h*.88,1.20):sq(-h*.88,.75,-h*.72,1.20),2,3,.014,RED,6,1.2)}
  P('r',sq(-h*.70,1.35,h*.70,2.10),6,2,.012,GLASS,2);P('r',sq(-h*.60,.50,h*.60,1.02),4,2,.008,PLAS,5);P('r',sq(-.26,1.10,.26,1.21),1,1,.02,[.75,.62,.1],0,.2);g.box(0,.26,0,W*.86,.4,L*.92,0,[.004,.004,.004],{b:1,m:3});return g}
