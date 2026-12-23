// 撮影の土台: 画面の重ね合わせ、時間、文字
#pragma once
#include "world_draw.h"
#include "hero.h"
#include "post.h"
#include <functional>
constexpr float BARF=80; inline float FB(float bar,float beat=0){return (bar-1)*BARF+beat*20;} // 72BPM・24fps: 1拍=20コマ
inline vec3 v3f(const float*p){return {p[0],p[1],p[2]};}
inline float seg(float f,float a,float b){return clampf((f-a)/(b-a));} inline float ease(float f,float a,float b){return smooth(0,1,seg(f,a,b));} inline float easer(float f,float a,float b){return smoother(0,1,seg(f,a,b));}
inline float bump(float f,float a,float b,float c,float d){return ease(f,a,b)*(1-ease(f,c,d));}
inline float keys(float x,std::initializer_list<vec2> k){ // なめらかな折れ線(単調3次)
  const vec2*p=k.begin();int n=k.size(); if(x<=p[0].x)return p[0].y; if(x>=p[n-1].x)return p[n-1].y; int i=1; while(x>p[i].x)i++; auto sl=[&](int j){return (p[j].y-p[j-1].y)/(p[j].x-p[j-1].x);}; auto tg=[&](int j){ if(j==0)return sl(1); if(j==n-1)return sl(n-1); float a=sl(j),b=sl(j+1); return a*b<=0?0.f:2*a*b/(a+b); }; float h=p[i].x-p[i-1].x,t=(x-p[i-1].x)/h,m0=tg(i-1)*h,m1=tg(i)*h; float t2=t*t,t3=t2*t; return (2*t3-3*t2+1)*p[i-1].y+(t3-2*t2+t)*m0+(-2*t3+3*t2)*p[i].y+(t3-t2)*m1; }
struct Glyphs { int w=0,h=0; std::vector<uint8_t> d; bool load(const std::string&fn){FILE*f=fopen(fn.c_str(),"rb");if(!f)return false;int q[2];bool ok=fread(q,4,2,f)==2;w=q[0];h=q[1];d.resize((size_t)w*h);ok&=fread(d.data(),1,d.size(),f)==d.size();fclose(f);return ok;} float at(float u,float v)const{ // u,v: 0..1
    float x=u*w-.5f,y=v*h-.5f;int X=(int)floorf(x),Y=(int)floorf(y);if(X<0||Y<0||X>=w-1||Y>=h-1)return 0;float fx=x-X,fy=y-Y;const uint8_t*p=&d[(size_t)Y*w+X];return ((p[0]*(1-fx)+p[1]*fx)*(1-fy)+(p[w]*(1-fx)+p[w+1]*fx)*fy)/255.f;} };
struct Ctx { std::string bd; int W,H; World wd; Being B; Hero H1; Renderer R,Rm; RLayer L,Lm; Img fg,fmh,fm; Buf1 al,amh,am,zb; Glyphs t1,t2,jin,gai; std::vector<PosedHand> ph; double tim[8]={};
  Ctx(const std::string&d,int w,int h):bd(d),W(w),H(h),R(w,h),Rm(w/2,h/2),L(w,h,2),Lm(w/2,h/2,2),fg(w,h),fmh(w/2,h/2),fm(w,h),al(w,h),amh(w/2,h/2),am(w,h),zb(w,h){}
  bool load(){ wd.load(bd); if(!B.load(bd))return false; H1.build(B); return t1.load(bd+"/t1.raw")&&t2.load(bd+"/t2.raw")&&jin.load(bd+"/jin.raw")&&gai.load(bd+"/gai.raw"); } };
struct WShot { Cam C; std::function<Cam(float)> cf; float shutter=.5f; WState S; Season K; SkyOpt so; bool being=true,stars=true,fgOn=true; BeingState bs; float bdens=1; std::function<void(Renderer&)> front; std::function<void(Renderer&,float)> near_; bool nearMirror=true,nearFull=false; float nearOcc=1.f; Grade g; float fov=0; };
inline void addImg(Img&a,const Img&b,float k=1){
  #pragma omp parallel for
  for(int y=0;y<a.h;y++){float*p=a.px(0,y);const float*q=b.px(0,y);for(int i=0;i<a.w*3;i++)p[i]+=q[i]*k;} }
// 手前の光の層の覆い(縁はぼかす)
inline void coverOf(const Buf1&z,Buf1&o,float k){ const int W=z.w,H=z.h; static Buf1 t; if(t.w!=W||t.h!=H)t=Buf1(W,H); if(o.w!=W||o.h!=H)o=Buf1(W,H);
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s=0;for(int i=-2;i<=2;i++)s+=z.at(std::clamp(x+i,0,W-1),y)<1e20f;t.at(x,y)=s*.2f;}
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s=0;for(int i=-2;i<=2;i++)s+=t.at(x,std::clamp(y+i,0,H-1));o.at(x,y)=k*smooth(.25f,.9f,s*.2f);} }
inline void text(Img&im,const Glyphs&g,vec3 c,float a,float dy=0,float glow=.0f){ if(a<=0)return; (void)glow; const int W=im.w,H=im.h; const int ss=2;
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s=0;for(int j=0;j<ss;j++)for(int i=0;i<ss;i++)s+=g.at((x+(i+.5f)/ss)/W,(y+(j+.5f)/ss)/H-dy);s/=ss*ss;if(s<=0)continue;float*q=im.px(x,y);for(int k=0;k<3;k++)q[k]=q[k]*(1-s*a)+c[k]*s*a;} }
// 雪・蛍・舞う光
inline void motes(Renderer&R,const WState&S,const Season&K,const Cam&C,vec3 ctr){ float t=S.t; const float wx=.9f*S.wind; auto wrap=[](float v,float a,float b){float l=b-a;v=fmodf(v-a,l);if(v<0)v+=l;return v+a;};
  if(K.snow>.01f){ SplatOpt o;o.minPx=.8f;o.occTest=true;o.occSoft=.01f;o.stochastic=false; R.draw(15000,[&](size_t i,int s,Point&P){ float h=hashf(i*7+1);if(h>K.snow)return false;Rng r(i*31+7);float x0=r.f(-13,13),y0=r.f(0,9),z0=r.f(-9,C.o.z-1.2f),v=r.f(.55f,1.05f),q=r.f(0,TAU);float tt=t+(s+.5f)/NSUB*.02f;vec3 p{wrap(x0+wx*tt*1.1f+.35f*sinf(tt*1.1f+q),-13,13),wrap(y0-v*tt,-.3f,9),z0+.3f*cosf(tt*.9f+q*2)};if(p.y<World::ground(p.x,p.z)-.02f)return false;P.p=p;P.r=r.f(.0055f,.012f);vec3 c=vec3(.55f,.66f,.90f)*.55f+K.rim*.25f;for(auto&ob:S.orbs){vec3 d=ob.p-p;c+=ob.c*(ob.I*.35f/(dot(d,d)+.08f));}P.c=c;return true;},o); }
  if(K.fire>.01f){ SplatOpt o;o.minPx=1.0f;o.occTest=true;o.occSoft=.01f;o.stochastic=false; const int N=150,TR=5; R.draw((size_t)N*TR,[&](size_t j,int s,Point&P){ size_t i=j/TR;int k=j%TR;Rng r(i*91+3);float x0=r.f(-7,7.5f),z0=r.f(-4.5f,5.f),h0=.15f+1.7f*powf(r.f(),1.7f),q=r.f(0,TAU),w=r.f(.25f,.6f);float tt=t-(k+(s+.5f)/NSUB)*.022f;float bl=powf(clampf(.5f+.62f*sinf(tt*w*2.4f+q)),2.2f);if(bl<.02f||hashf(i*5)>K.fire)return false;vec3 p{x0+.9f*sinf(tt*w+q)+.3f*sinf(tt*1.3f+q*3),0,z0+.7f*cosf(tt*w*.8f+q*2)};p.y=std::max(0.f,World::ground(p.x,p.z))+h0+.22f*sinf(tt*w*1.7f+q*5);P.p=p;P.r=.012f;P.c=vec3(.75f,1.f,.28f)*(9.f*bl/(1+k*.9f));return true;},o); } (void)ctr; }
inline Img renderWorld(Ctx&X,WShot&w,uint32_t frame){ Renderer&R=X.R; const int W=X.W,H=X.H; static Buf1 nc,nm; auto camera=[&](Renderer&Q){ if(w.cf)Q.setCamF(w.cf,(float)frame,w.shutter); else Q.setCam(w.C); }; R.begin(frame); camera(R); if(w.being)drawBeing(R,X.B,w.bs,.62f,w.bdens); if(w.stars)drawStars(R,X.wd,w.S); Img im=R.resolve(); composeSky(im,w.C,w.S,w.K,w.so);
  const bool sea=w.S.water>0&&w.C.shiftY<.5f; const bool nmir=w.near_&&w.nearMirror&&sea;
  const Buf1*zMir=nullptr; if(sea){ if(w.fgOn){ X.Lm.begin(w.C,-1); drawWorldFG(X.Lm,X.wd,w.S,w.K); { static Buf1 zmh; if(zmh.w!=W/2||zmh.h!=H/2)zmh=Buf1(W/2,H/2); X.Lm.resolve(X.fmh,X.amh,&zmh); zMir=&zmh; } for(auto&o:w.S.orbs)addGlow(X.fmh,w.C,o.p,o.c,o.I*1.3f,o.r,-1); } else { X.fmh.clear(); std::fill(X.amh.d.begin(),X.amh.d.end(),0.f); }
    if(nmir){ X.Rm.begin(frame+3333); camera(X.Rm); w.near_(X.Rm,-1); Img&n=X.Rm.resolve(); coverOf(X.Rm.z,nm,w.nearOcc);
      #pragma omp parallel for
      for(int y=0;y<H/2;y++)for(int x=0;x<W/2;x++){float a=X.amh.at(x,y),c=nm.at(x,y);float*q=X.fmh.px(x,y);const float*p=n.px(x,y);for(int k=0;k<3;k++)q[k]+=p[k]*(1-a);X.amh.at(x,y)=1-(1-a)*(1-c);} }
      #pragma omp parallel for
      for(int y=0;y<H;y++)for(int x=0;x<W;x++){int a=std::min(W/2-1,x/2),b=std::min(H/2-1,y/2);const float*q=X.fmh.px(a,b);float*p=X.fm.px(x,y);p[0]=q[0];p[1]=q[1];p[2]=q[2];X.am.at(x,y)=X.amh.at(a,b);}
    composeWater(im,w.C,w.S,w.K,&X.fm,&X.am,w.so,nmir?nullptr:zMir); }
  if(w.near_){ R.begin(frame+77777); camera(R); w.near_(R,1); Img&n=R.resolve(); coverOf(R.z,nc,w.nearOcc); if(w.nearFull)std::fill(nc.d.begin(),nc.d.end(),1.f);
    #pragma omp parallel for
    for(int y=0;y<H;y++){float*q=im.px(0,y);const float*p=n.px(0,y);for(int x=0;x<W;x++){float a=1-nc.at(x,y);for(int k=0;k<3;k++)q[x*3+k]=q[x*3+k]*a+p[x*3+k];}} }
  if(w.fgOn){ X.L.begin(w.C); drawWorldFG(X.L,X.wd,w.S,w.K); X.L.resolve(X.fg,X.al,&X.zb); over(im,X.fg,X.al); }
  { R.begin(frame+155555); camera(R); if(w.fgOn)
      #pragma omp parallel for
      for(int y=0;y<H;y++)for(int x=0;x<W;x++)R.z.at(x,y)=X.zb.at(x,y);
    if(w.fgOn)motes(R,w.S,w.K,w.C,{0,0,0}); if(w.front)w.front(R); addImg(im,R.resolve()); }
  for(auto&o:w.S.orbs)addGlow(im,w.C,o.p,o.c,o.I*1.6f,o.r,1,w.fgOn?&X.zb:nullptr); return im; }
