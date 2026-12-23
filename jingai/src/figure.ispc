#include "figure.isph"
typedef float<3> v3;
inline float dot3(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float len3(v3 a){return sqrt(dot3(a,a)+1e-12);}
inline v3 nrm(v3 a){return a*(1.0/len3(a));}
inline v3 V3(float a,float b,float c){v3 r={a,b,c};return r;}
inline uniform v3 U3(uniform float a,uniform float b,uniform float c){uniform v3 r={a,b,c};return r;}
inline float cl(float x){return clamp(x,0.0,1.0);}
inline float sm(float a,float b,float x){float t=cl((x-a)/(b-a));return t*t*(3-2*t);}
inline float mx(float a,float b,float t){return a+(b-a)*t;}
inline v3 sel(bool c,v3 a,v3 b){v3 r={select(c,a.x,b.x),select(c,a.y,b.y),select(c,a.z,b.z)};return r;}
inline float smn(float a,float b,uniform float k){float h=max(k-abs(a-b),0.0)/k;return min(a,b)-h*h*k*.25;}
inline float smx(float a,float b,uniform float k){return -smn(-a,-b,k);}
inline float ell(v3 p,uniform v3 r){v3 a=p/r;v3 b=a/r;float k0=len3(a),k1=len3(b);return k0*(k0-1)/k1;}
inline float cap(v3 p,uniform v3 a,uniform v3 b,uniform float ra,uniform float rb){v3 pa=p-a;uniform v3 ba=b-a;float h=cl(dot3(pa,ba)/(ba.x*ba.x+ba.y*ba.y+ba.z*ba.z+1e-9));return len3(pa-ba*h)-(ra+(rb-ra)*h);}
inline float hsh(int n){n=(n<<13)^n;return 1.0-((float)((n*(n*n*15731+789221)+1376312589)&0x7fffffff))/1073741824.0;}
float vnoise(v3 p){ v3 i={floor(p.x),floor(p.y),floor(p.z)};v3 f=p-i;f=f*f*(3.0-2.0*f);int n=(int)i.x+(int)i.y*57+(int)i.z*113;
  float a=mx(mx(hsh(n),hsh(n+1),f.x),mx(hsh(n+57),hsh(n+58),f.x),f.y),b=mx(mx(hsh(n+113),hsh(n+114),f.x),mx(hsh(n+170),hsh(n+171),f.x),f.y);return mx(a,b,f.z);}
struct Rig { uniform v3 shL,shR,elL,elR,haL,haR,hipL,hipR,knL,knR,ftL,ftR,neck,head; uniform float cp,sp,cy,sy,cr,sr; uniform float zs; };
uniform float zoff(uniform const Fig&F,uniform float y){uniform float t=clamp((y-F.hipY)/(F.shY-F.hipY),0.0f,1.5f);return F.stoop*(t<1?t*t:2*t-1)*.5f+F.lean*max(0.0f,y-F.hipY);}
uniform v3 ik(uniform v3 a,uniform v3 b,uniform float l1,uniform float l2,uniform v3 pole){uniform v3 d=b-a;uniform float L=sqrt(d.x*d.x+d.y*d.y+d.z*d.z)+1e-6;uniform v3 u=d*(1/L);uniform float Lc=min(L,(l1+l2)*.999f);uniform float x=(l1*l1-l2*l2+Lc*Lc)/(2*Lc);uniform float h=sqrt(max(0.0f,l1*l1-x*x));uniform float pd=pole.x*u.x+pole.y*u.y+pole.z*u.z;uniform v3 q=pole-u*pd;uniform float ql=sqrt(q.x*q.x+q.y*q.y+q.z*q.z)+1e-6;return a+u*(x*L/Lc)+q*(h/ql);}
void rig(uniform const Fig&F,uniform Rig&R){
  uniform float d=F.drop; uniform float zs=zoff(F,F.shY); uniform float sy=F.shY-F.stoop*.22f; R.zs=zs;
  R.shL=U3(F.shW,sy-.028f-d,zs);R.shR=U3(-F.shW,sy-.028f-d,zs); R.haL=U3(F.handL[0],F.handL[1],F.handL[2]);R.haR=U3(F.handR[0],F.handR[1],F.handR[2]);
  uniform float al=(F.shY-F.hipY)*.50f+.020f; R.elL=ik(R.shL,R.haL,al,al,U3(.5f,-.5f,-.8f));R.elR=ik(R.shR,R.haR,al,al,U3(-.5f,-.5f,-.8f));
  R.hipL=U3(.042f,F.hipY-d,0);R.hipR=U3(-.042f,F.hipY-d,0);R.ftL=U3(F.footL[0],F.footL[1]+.025f,F.footL[2]);R.ftR=U3(F.footR[0],F.footR[1]+.025f,F.footR[2]);
  uniform float ll=(F.hipY-.025f)*.503f; R.knL=ik(R.hipL,R.ftL,ll,ll,U3(.15f,.25f,1));R.knR=ik(R.hipR,R.ftR,ll,ll,U3(-.15f,.25f,1));
  R.neck=U3(0,sy+.005f-d,zs+.004f); uniform float ny=F.hh*.52f+.018f; R.head=U3(0,sy+ny-d-F.stoop*.05f,zs+.012f+F.stoop*.20f+sin(F.hp)*.02f);
  sincos(F.hp,&R.sp,&R.cp);sincos(F.hy,&R.sy,&R.cy);sincos(F.hr,&R.sr,&R.cr); }
inline v3 toHead(uniform const Fig&F,uniform const Rig&R,v3 p){ v3 q=(p-R.head); v3 a={q.x*R.cy-q.z*R.sy,q.y,q.x*R.sy+q.z*R.cy}; v3 b={a.x,a.y*R.cp-a.z*R.sp*-1.0,-a.y*R.sp+a.z*R.cp}; v3 c={b.x*R.cr+b.y*R.sr,-b.x*R.sr+b.y*R.cr,b.z}; return c*(1.0/F.hh); }
// 距離と材質(0衣 1肌 2髪 3マフラー 4脚・靴 5帽子)
float sdFig(uniform const Fig&F,uniform const Rig&R,v3 p,int&mat){
  mat=0; float y0=p.y+F.drop; float t=clamp((y0-F.hipY)/(F.shY-F.hipY),0.0,1.5); v3 q=p; q.z-=F.stoop*select(t<1,t*t,2*t-1)*.5+F.lean*max(0.0,y0-F.hipY); q.y=y0+F.stoop*.22*cl(t);
  // 上着
  float hk=cl((F.hipY+.06-q.y)/(F.hipY+.06-F.hem)); q.x-=F.windx*hk*hk; q.z-=F.windz*hk*hk; float ang=atan2(q.z*F.flat,q.x); float yc=cl((q.y-F.hipY-.03)/(F.shY-F.hipY-.03));
  float r=mx(F.waist,F.chest,sm(0,.75,yc))*sqrt(max(0.0,1-pow(cl((yc-.62)/.46),2.2)*.72)); r=select(q.y<F.hipY+.06,mx(F.waist,F.hemR,pow(hk,1.15)),r); r+=F.fold*hk*(sin(ang*7+F.phase)+.6*sin(ang*12-F.phase*1.7+1))*.5; r+=.0035*sin(q.y*70+3*sin(ang*2))*cl(1-abs(q.y-F.hipY-.07)*14);
  float body=(sqrt(q.x*q.x+q.z*q.z*F.flat*F.flat)-r)*.72; body=smx(body,q.y-F.shY-.012,.05); float hemd=F.hem-q.y; body=smx(body,hemd,.012); 
  body=smn(body,cap(p,R.shL,R.shR,F.armR*1.05,F.armR*1.05),.05);
  float arm=min(cap(p,R.shL,R.elL,F.armR*1.08,F.armR*.92),cap(p,R.elL,R.haL,F.armR*.92,F.armR*.80)); arm=min(arm,min(cap(p,R.shR,R.elR,F.armR*1.08,F.armR*.92),cap(p,R.elR,R.haR,F.armR*.92,F.armR*.80)));
  arm+=.0030*vnoise(p*V3(16,30,16)); float d=smn(body,arm,.030);
  // 手
  uniform v3 dl=R.haL-R.elL,dr=R.haR-R.elR; dl=dl*(1/sqrt(dl.x*dl.x+dl.y*dl.y+dl.z*dl.z+1e-9));dr=dr*(1/sqrt(dr.x*dr.x+dr.y*dr.y+dr.z*dr.z+1e-9)); uniform float hs=(.8f+.2f*(1-F.hh*3))*.034f+F.hh*.03f;
  float hand=min(cap(p,R.haL,R.haL+dl*hs,.0135,.0125),cap(p,R.haR,R.haR+dr*hs,.0135,.0125));
  if(F.fingers>0){ uniform v3 s=U3(1,0,0); uniform float sd=s.x*dr.x; s=s-dr*sd; s=s*(1/sqrt(s.x*s.x+s.y*s.y+s.z*s.z+1e-9)); uniform v3 n=U3(dr.y*s.z-dr.z*s.y,dr.z*s.x-dr.x*s.z,dr.x*s.y-dr.y*s.x); uniform v3 pb=R.haR+dr*(hs*1.05f); 
    for(uniform int i=0;i<4;i++){ uniform float o=(i-1.5f)*.0085f; uniform float L=hs*(i==0?.74f:(i==1?.86f:(i==2?.80f:.62f))); uniform float c=F.curl*(i==0?.45f:(i==1?.75f:(i==2?1.1f:1.5f))); uniform v3 a=pb+s*o; uniform v3 m=a+(dr*cos(c*.5f)+n*sin(c*.5f))*(L*.55f)+s*(o*.10f); uniform v3 e=m+(dr*cos(c)+n*sin(c))*(L*.45f); hand=smn(hand,min(cap(p,a,m,.0052,.0046),cap(p,m,e,.0046,.0036)),.004); }
    uniform v3 ta=R.haR+dr*(hs*.35f)+s*.012f*-1.0f; hand=smn(hand,cap(p,ta,ta+dr*(hs*.62f)-s*.013f+n*.008f,.0058,.0042),.006); }
  if(hand<d){d=hand;mat=1;}
  // 脚と靴
  float leg=min(cap(p,R.hipL,R.knL,F.legR*1.15,F.legR*.95),cap(p,R.knL,R.ftL,F.legR*.95,F.legR*.72)); leg=min(leg,min(cap(p,R.hipR,R.knR,F.legR*1.15,F.legR*.95),cap(p,R.knR,R.ftR,F.legR*.95,F.legR*.72)));
  uniform float sh=.030f; float shoe=min(cap(p,R.ftL+U3(0,-.006f,-.010f),R.ftL+U3(.006f,-.011f,.046f),sh*.80,sh*.62),cap(p,R.ftR+U3(0,-.006f,-.010f),R.ftR+U3(-.006f,-.011f,.046f),sh*.80,sh*.62)); d=smn(d,smx(leg-.008,hemd,.012),.040); leg=smn(leg,shoe,.012); leg=max(leg,q.y-F.hem-.006); if(leg<d){d=leg;mat=4;} // 裾より上の脚は、布を内側から押す
  // 首と頭
  float nk=cap(p,R.neck+U3(0,-.02f,-.004f),R.head+U3(0,-F.hh*.22f,-F.hh*.03f),.026,.024); if(nk<d){d=smn(nk,d,.010);mat=1;}
  v3 h=toHead(F,R,p); float ax=abs(h.x); v3 hs3={ax,h.y,h.z}; float hd=ell(h-V3(0,.105,-.045),U3(.345f,.385f,.405f)); hd=smn(hd,ell(h-V3(0,-.17,.075),U3(.245f,.31f,.275f)),.16); hd=smn(hd,ell(h-V3(0,-.405,.205),U3(.085f,.075f,.085f)),.12); 
  hd=smn(hd,cap(h,U3(0,.03f,.325f),U3(0,-.085f,.395f),.028,.040),.06); hd=smn(hd,ell(h-V3(0,-.235,.305),U3(.10f,.075f,.055f)),.07); hd=smx(hd,-ell(hs3-V3(.135,.035,.395),U3(.085f,.05f,.07f)),.06); hd=smn(hd,ell(hs3-V3(.345,-.055,-.03),U3(.035f,.085f,.055f)),.03);
  hd*=F.hh; if(hd<d){d=hd;mat=1;}
  // 髪
  float cap0=ell(h-V3(0,.150,-.085),U3(.405f,.415f,.430f)); float face=smx(smx(.175-h.z,h.y-.255-.10*cos(h.x*6),.05),-(.02+h.z),.02); // 顔の前は髪を切り欠く
  float st=vnoise(V3(atan2(h.x,h.z+.05)*7+h.y*1.5,h.y*2.2,3.1+F.phase*.1)); float hr;
  if(F.hair<.5){ hr=cap0-.045*st-.030*vnoise(h*8.5)-.02; float front=smx(.12-h.z,h.y-.23-.07*st,.05); hr=smx(hr,-front*1.0-.0,.04)*.75; hr=smx(hr,-.30-h.y-.28*cl(h.z*2.2)*-1.0-.0,.05); 
    float low=(-.16-h.y)+cl(h.z+.05)*.9; hr=smx(hr,low,.05); hr=smn(hr,cap(h,U3(.03f,.50f,-.06f),U3(-.09f,.66f,-.16f),.055,.008)*.8,.07); hr=smn(hr,cap(h,U3(-.10f,.46f,.10f),U3(-.02f,.60f,.12f),.05,.008)*.8,.06); hr=smn(hr,cap(h,U3(.16f,.44f,-.18f),U3(.27f,.56f,-.33f),.05,.008)*.8,.06); hr=smn(hr,cap(h,U3(0,.05f,-.47f),U3(.03f,-.06f,-.60f),.06,.01)*.8,.07); }
  else if(F.hair<1.5){ hr=cap0-.02-.018*st; float front=smx(.10-h.z,h.y-.27-.05*st,.17); hr=smx(hr,-front,.04); float L=F.hairLen; v3 b=h; float k=cl((.15-h.y)/L); b.z+=.20+.30*k+F.hairBack*k*k; b.x-=F.windx*6*k*k; float bk=(sqrt(b.x*b.x*.50+b.z*b.z*1.7)-(.285+.09*sin(k*3.1)-.10*k*k*k)-.030*vnoise(V3(atan2(b.x,b.z)*9,h.y*1.3,1.7))); bk=smx(bk,smx(h.y-.25,(.15-L)-h.y-.05*st,.06),.08); hr=smn(hr,bk,.10)*.75; }
  else if(F.hair<2.5){ hr=cap0+.012-.010*st; float front=smx(.08-h.z,h.y-.27,.05); hr=smx(hr,-front,.04); hr=smx(hr,(-.12-h.y)+cl(h.z+.08)*.8,.05); hr=smn(hr,len3(h-V3(0,.20,-.555))-.155-.012*st,.05)*.8; }
  else { hr=cap0+.030-.012*st; float front=smx(.02-h.z,h.y-.36,.24); hr=smx(hr,-front,.05); hr=smx(hr,(-.14-h.y)+cl(h.z+.05)*1.0,.05)*.8; }
  hr*=F.hh; if(hr<d){d=hr;mat=2;}
  // かぶりもの
  if(F.hat>.5){ float ht; if(F.hat<1.5){ float br=sqrt(h.x*h.x+h.z*h.z); ht=max(abs(h.y-.33+.10*br*br)-.018,br-.78)*.7; ht=smn(ht,ell(h-V3(0,.42,-.06),U3(.37f,.25f,.38f)),.06);} else if(F.hat<2.5){ float br=sqrt(h.x*h.x+h.z*h.z); ht=max(abs(h.y-.62+br*.52)-.020,br-.80)*.7; } else { ht=cap0-.055; float fr=smx(.12-h.z,abs(h.x)-.27,.08); ht=smx(ht,-smx(fr,h.y-.36,.05),.05); ht=smn(ht,ell(h-V3(0,-.38,-.10),U3(.36f,.22f,.36f)),.12);} ht*=F.hh; if(ht<d){d=ht;mat=5;} }
  // マフラー
  if(F.scarf>.01){ v3 s=p-R.neck-V3(0,.010,.004); s.y-=.25*s.z; float a=sqrt(s.x*s.x+s.z*s.z*1.15); float bulge=.0035*sin(atan2(s.x,s.z)*5+1)+.002*sin(s.y*260); float tq=sqrt((a-.043)*(a-.043)+s.y*s.y*.42)-.0195*F.scarf-bulge; tq*=.85; if(tq<d){d=tq;mat=3;} }
  // 赤子
  if(F.baby>.5){ v3 b=p-(R.neck+U3(0,-.115f,.085f)); float bb=smn(ell(b,U3(.070f,.045f,.045f)),len3(b-V3(-.062,.022,.004))-.036,.02); if(bb<d){d=bb;mat=0;} }
  return d; }
inline v3 toLocal(uniform const Fig&F,v3 p,uniform float c,uniform float s){ v3 q={p.x-F.pos[0],p.y-F.pos[1],p.z-F.pos[2]}; v3 r={q.x*c-q.z*s,q.y,q.x*s+q.z*c}; return r*(1.0/F.H); }
// 点群づくり用: まとめて評価
export void fig_eval(uniform const Fig&F,uniform int n,uniform const float px[],uniform const float py[],uniform const float pz[],uniform float d[],uniform int m[]){ uniform Rig R; rig(F,R); foreach(i=0...n){ v3 p={px[i],py[i],pz[i]}; int mt; d[i]=sdFig(F,R,p,mt); m[i]=mt; } }
export void fig_hands(uniform const Fig&F,uniform float o[]){ uniform Rig R; rig(F,R); uniform v3 a=R.haL,b=R.haR,h=R.head,n=R.neck; o[0]=a.x;o[1]=a.y;o[2]=a.z;o[3]=b.x;o[4]=b.y;o[5]=b.z;o[6]=h.x;o[7]=h.y;o[8]=h.z;o[9]=n.x;o[10]=n.y;o[11]=n.z; }
// 画面の1行を描く。z は手前優先、rgb は線形色、a は覆い
export void fig_row(uniform const Fig&F,uniform const FView&C,uniform int y,uniform int x0,uniform int x1,uniform float mirror,uniform float zb[],uniform float rgb[],uniform float al[],uniform const FLight L[],uniform int nl,uniform const float amb[],uniform const float rimc[],uniform const float rimd[],uniform float gain){
  uniform Rig R; rig(F,R); uniform float c,s; sincos(F.yaw,&s,&c); uniform float t0; { uniform float dx=F.pos[0]-C.o[0],dy=F.pos[1]*mirror-C.o[1],dz=F.pos[2]-C.o[2]; t0=dx*C.w[0]+dy*C.w[1]+dz*C.w[2]; }
  foreach(x=x0...x1){ float sx=(x+.5-C.W*.5)/C.H, syy=-((y+.5)/C.H-.5-C.shiftY); v3 rd={C.w[0]*C.f+C.r[0]*sx+C.u[0]*syy,C.w[1]*C.f+C.r[1]*sx+C.u[1]*syy,C.w[2]*C.f+C.r[2]*sx+C.u[2]*syy}; float rl=len3(rd); rd=rd*(1/rl); float cz=C.f/rl; v3 ro={C.o[0],C.o[1],C.o[2]}; 
    if(mirror<0){ro.y=-ro.y;rd.y=-rd.y;} 
    float t=max(.05,(t0-F.H*.85)/cz),tm=(t0+F.H*.85)/cz; int mt=0; bool hit=false; float px=1.0/(C.f*C.H); for(uniform int i=0;i<72;i++){ if(t>tm)break; v3 p=toLocal(F,ro+rd*t,c,s); float d=sdFig(F,R,p,mt)*F.H; if(d<px*t*.35){hit=true;break;} t+=d*.88; }
    float glow=0; if(F.dis>0&&hit){ v3 q=toLocal(F,ro+rd*t,c,s); float nn=.5+.34*vnoise(q*34.0)+.22*vnoise(q*71.0)+.55*(1.0-q.y)-.28; float th=F.dis*1.5; if(nn<th)hit=false; else glow=sm(.16,0.0,nn-th)*cl(F.dis*8); }
    if(hit){ float zv=t*cz; if(zv<zb[x]){ v3 wp=ro+rd*t; v3 p=toLocal(F,wp,c,s); uniform float e=.0016; int m2; float dx=sdFig(F,R,p+V3(e,0,0),m2)-sdFig(F,R,p-V3(e,0,0),m2),dy=sdFig(F,R,p+V3(0,e,0),m2)-sdFig(F,R,p-V3(0,e,0),m2),dz=sdFig(F,R,p+V3(0,0,e),m2)-sdFig(F,R,p-V3(0,0,e),m2); v3 n=nrm(V3(dx,dy,dz)); v3 nw={n.x*c+n.z*s,n.y,-n.x*s+n.z*c};
        float ao=cl(.35+.65*cl(sdFig(F,R,p+n*.035,m2)/.035)); { v3 hq=toHead(F,R,p); float onh=sm(.80,.55,len3(hq))*select(mt==1,1.0f,0.0f); if(onh>0){ v3 sn=nrm(p-R.head-V3(0,-F.hh*.04,0)); n=nrm(n*(1-.80*onh)+sn*(.80*onh)); ao=mx(ao,1.0,.7*onh); nw.x=n.x*c+n.z*s; nw.y=n.y; nw.z=-n.x*s+n.z*c; } } v3 a=V3(F.cCoat[0]*.8,F.cCoat[1]*.7,F.cCoat[2]*.6); a=sel(mt==4,V3(F.cLeg[0],F.cLeg[1],F.cLeg[2]),a); a=sel(mt==3,V3(F.cScarf[0],F.cScarf[1],F.cScarf[2]),a); a=sel(mt==2,V3(F.cHair[0],F.cHair[1],F.cHair[2]),a); a=sel(mt==1,V3(F.cSkin[0],F.cSkin[1],F.cSkin[2]),a); a=sel(mt==0,V3(F.cCoat[0],F.cCoat[1],F.cCoat[2]),a);
        if(mt==1){ v3 h=toHead(F,R,p); if(h.z>.05){ float hl=0; float ax=abs(h.x); float ex=(ax-.140)/.075; float ey=h.y-(.012+.030*ex*ex*(1-2*F.smile)-.010*ex); float w=.0105+.35*px*t/(F.H*F.hh); float eye=exp(-(ey*ey)/(w*w))*sm(1.15,.75,abs(ex))*min(1.0,.0105/w); float by=h.y-(.112-.020*ex*ex+.006*ex); float bw=.012+.35*px*t/(F.H*F.hh); { float ox=(ax-.140)/.030; float oy=(h.y-.016)/.046; float od=ox*ox+oy*oy; float opn=sm(1.35,.75,od); eye=mx(eye,opn,F.eye); hl=F.eye*sm(1.2,.3,((ax-.130)*(ax-.130)+(h.y-.036)*(h.y-.036))/.00012); } float brow=exp(-(by*by)/(bw*bw))*sm(1.25,.7,abs(ex))*.55; float mx_=h.x/.085; float my=h.y-(-.232+.018*mx_*mx_*F.smile*2); float mw=.0085+.35*px*t/(F.H*F.hh); float mou=exp(-(my*my)/(mw*mw))*sm(1.1,.7,abs(mx_))*.6; float ck=exp(-((ax-.17)*(ax-.17)+(h.y+.10)*(h.y+.10))/.0075); a=a*(1-.88*min(1.0,eye+brow+mou)); a.x=a.x*(1+.10*ck); a.y=a.y*(1-.16*ck); a.z=a.z*(1-.14*ck); a=a+V3(1.4,1.25,1.05)*hl; } }
        v3 li={amb[0],amb[1],amb[2]}; li=li*(ao*(.55+.45*nw.y)); for(uniform int k=0;k<nl;k++){ v3 ld; float at; if(L[k].dir>0){ld=V3(L[k].p[0],L[k].p[1],L[k].p[2]);at=1;} else {ld=V3(L[k].p[0]-wp.x,L[k].p[1]-wp.y,L[k].p[2]-wp.z);float l2=dot3(ld,ld);ld=ld*(1/sqrt(l2+1e-6));at=1/(l2+L[k].r*L[k].r);} float dn=dot3(nw,ld); float nl_=cl((dn+.18)/1.18); v3 wl=V3(nl_,nl_,nl_); if(mt==1){ float a1=cl((dn+.84)/1.84),a2=cl((dn+.64)/1.64),a3=cl((dn+.52)/1.52); wl=V3(a1*sqrt(a1)+.055,a2*sqrt(a2)+.043,a3*sqrt(a3)+.034); } else if(mt==2){ float a1=cl((dn+.5)/1.5); a1=a1*sqrt(a1); wl=V3(a1,a1,a1); } li=li+V3(L[k].c[0]*wl.x,L[k].c[1]*wl.y,L[k].c[2]*wl.z)*(at*mx(.5,1,ao)); } // 肌は光がしみて、影の境がやわらかい
        float fr=1-cl(-dot3(nw,rd)); float rm=fr*fr*fr*(.25+.75*cl(.5+.5*(nw.x*rimd[0]+nw.y*rimd[1]+nw.z*rimd[2])))*mx(.6,1,ao); v3 col=a*li+V3(rimc[0],rimc[1],rimc[2])*(rm*mx(.55,1,cl(a.x*3)));
        col=col+V3(2.6,1.35,.50)*glow; zb[x]=zv; al[x]=1; col=col*gain; rgb[3*x]=col.x; 
        #pragma ignore warning(perf)
        rgb[3*x+1]=col.y; 
        #pragma ignore warning(perf)
        rgb[3*x+2]=col.z; } } } }
