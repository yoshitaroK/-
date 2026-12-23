// 近くまで降りてくる巨大な手: 掌・前腕・細かい指紋
#pragma once
#include "being.h"
struct HeroLook { float warm=0,gain=1; float waveR=-1,waveW=.10f; vec3 wc{0,0,0}; vec3 L=normalize(vec3(-.55f,.72f,.45f)),L2=normalize(vec3(.85f,.05f,-.45f)); vec3 pl{0,0,0},plc{1.f,.60f,.26f}; float pli=0,plr=.02f; float dust=.24f,key=.62f,rim=.26f,back=.45f; };
struct Hero { ArmParam arm; HandPts tip; 
  void build(const Being&B){ arm.make(1500000,340,.70f); // 人差し指の先だけ、線の細かい指紋を密に撒く
    const HandMesh&m=B.hm; const vec3 c=B.hh.pad[1]; std::vector<int> tr; for(int i=0;i<m.nf;i++){vec3 q=(m.v[m.f[i*3]]+m.v[m.f[i*3+1]]+m.v[m.f[i*3+2]])*(1.f/3);if(length(q-c)<.30f)tr.push_back(i);} std::vector<float> cdf(tr.size()); float s=0; auto wt=[&](vec3 p){float r=length(p-c);return 1.f/(1+sqr(r/.030f));}; for(size_t k=0;k<tr.size();k++){int i=tr[k];vec3 a=m.v[m.f[i*3]],b=m.v[m.f[i*3+1]],d=m.v[m.f[i*3+2]];s+=length(cross(b-a,d-a))*wt((a+b+d)*(1.f/3));cdf[k]=s;}
    const size_t N=3600000; tip.tri.resize(N);tip.uv.resize(N);tip.phi.resize(N);tip.line.resize(N); for(int i=0;i<5;i++)tip.pad[i]=B.hh.pad[i];
    #pragma omp parallel for schedule(dynamic,2048)
    for(size_t i=0;i<N;i++){ Rng r(i*7919+13); bool want=r.f()<.80f; for(int t=0;t<200;t++){ int k=std::min((int)tr.size()-1,(int)(std::lower_bound(cdf.begin(),cdf.end(),r.f()*s)-cdf.begin())); int f=tr[k]; float u=r.f(),v=r.f(); if(u+v>1){u=1-u;v=1-v;} vec3 p=m.v[m.f[f*3]]*(1-u-v)+m.v[m.f[f*3+1]]*u+m.v[m.f[f*3+2]]*v; float ph=handPhi(tip.pad,p,248); if(want){float e=fabsf(fractf(ph)-.5f);if(e>.13f*powf(r.f(),.5f)&&t<199)continue;} tip.tri[i]=f;tip.uv[i]={u,v};tip.phi[i]=ph;tip.line[i]=want;break; } } }
};
struct HeroPose { xform X; vec3 e1{0,-3,0},e2{0,-8,0}; float r1=.24f; }; // e1,e2: 前腕の通り道(手の座標系)
inline vec3 heroLit(const HeroLook&K,vec3 p,vec3 n){ if(K.pli<=0)return vec3(0); vec3 d=K.pl-p; float l2=dot(d,d); return K.plc*(K.pli*clampf((dot(n,d)/sqrtf(l2+1e-9f)+.3f)/1.3f)/(l2+K.plr*K.plr)); }
inline void drawHero(Renderer&R,const Being&B,const Hero&H,const PosedHand&ph,const HeroPose&S,const HeroLook&K,float fine=0,float minPx=.62f,float rp=.0019f,bool withArm=true){
  const xform X=S.X; vec3 eye=(transpose(X.R)*(R.cam[NSUB/2].o-X.t))/X.s; const HandPts&hh=B.hh; BeingLook bl; bl.L=K.L;bl.L2=K.L2;bl.key=K.key;bl.rim=K.rim;bl.back=K.back;bl.gain=K.gain;
  auto armP=[&](size_t i,vec3&p,vec3&n,float&v){ v=H.arm.u[i]*H.arm.u[i]*.55f+H.arm.u[i]*.45f; float a=H.arm.a[i]; vec3 A{0,.02f,.0f},M=S.e1,E=S.e2; vec3 c=mix(mix(A,M,v),mix(M,E,v),v),T=normalize(mix(M-A,E-M,v)); vec3 x=normalize(cross(T,vec3(0,0,1))),z=cross(x,T); if(dot(z,vec3(0,0,1))<0)z=-z; if(dot(x,vec3(1,0,0))<0)x=-x; float r=mix(.148f,S.r1,smooth(0,.5f,v)); p=c+x*(cosf(a)*r)+z*(sinf(a)*r*mix(.72f,.9f,v)); n=normalize(x*cosf(a)*.72f+z*sinf(a)); };
  R.depth(hh.size()/2,[&](size_t i,int,Point&P){vec3 p,n;ph.at(hh,i*2,p,n);P.p=X(p);return true;},1);
  if(withArm)R.depth(H.arm.u.size()/2,[&](size_t i,int,Point&P){vec3 p,n;float v;armP(i*2,p,n,v);P.p=X(p);return true;},1);
  { // すき間をふさぐ: メッシュの三角形を細かく打つ
    const HandMesh&m=B.hm; const auto&C=R.cam[NSUB/2]; R.depth((size_t)m.nf*36,[&](size_t i,int,Point&P){int f=i/36,k=i%36;Rng r(i*3+1);float u=r.f(),v=r.f();if(u+v>1){u=1-u;v=1-v;}(void)k;P.p=X(ph.p[m.f[f*3]]*(1-u-v)+ph.p[m.f[f*3+1]]*u+ph.p[m.f[f*3+2]]*v);return true;},2);(void)C; }
  SplatOpt o;o.occTest=true;o.occSoft=.006f;o.occKeep=0;o.minPx=minPx; auto wave=[&](float d,uint32_t id,float&w,float&b){ w=K.warm;b=1; if(K.waveR>=0){ float j=.10f*K.waveW*(hashf(id)-.5f); float q=(K.waveR-d+j)/K.waveW; w=std::max(w,smooth(0,.55f,q)); b=1+3.4f*expf(-sqr((q-.30f)/.30f))+.75f*smooth(0,.6f,q); } };
  const vec3 pc=ph.p.empty()?vec3(0):vec3(0); (void)pc;
  R.draw(hh.size(),[&](size_t i,int,Point&P){vec3 p,n;ph.at(hh,i,p,n);vec3 V=normalize(eye-p);if(dot(n,V)<-.02f)return false;float f=1;if(fine>0){vec3 q=B.hm.v[B.hm.f[hh.tri[i]*3]]-hh.pad[1];f=1-fine*smooth(.19f,.13f,length(q));if(f<=0)return false;}bool l=hh.line[i];float h=hashf((uint32_t)i*7+3);float w,b;wave(length(p-K.wc),i,w,b);vec3 c=beingShade(bl,n,V,l,h,K.dust,w)*b+heroLit(K,p,n)*((l?1.f:.35f)*(.4f+1.6f*h*h*h*h)*K.gain);P.p=X(p);P.r=rp*X.s;P.c=c*(f*1.15f);return true;},o);
  if(fine>0)R.draw(H.tip.size(),[&](size_t i,int,Point&P){vec3 p,n;ph.at(H.tip,i,p,n);vec3 V=normalize(eye-p);if(dot(n,V)<-.02f)return false;vec3 q0=B.hm.v[B.hm.f[H.tip.tri[i]*3]]-H.tip.pad[1];float r0=length(q0);float f=fine*smooth(.19f,.13f,r0);if(f<=0)return false;bool l=H.tip.line[i];float h=hashf((uint32_t)i*11+5);float w,b;wave(length(p-K.wc),i,w,b);vec3 c=beingShade(bl,n,V,l,h,K.dust,w)*b+heroLit(K,p,n)*((l?1.f:.30f)*(.35f+1.8f*h*h*h*h)*K.gain);float dn=1.f/(1+sqr(r0/.030f));P.p=X(p);P.r=.00052f*X.s*(1+.6f*(1-dn));P.c=c*(f*(1.0f+2.2f*(1-dn)));return true;},o);
  if(withArm)R.draw(H.arm.u.size(),[&](size_t i,int,Point&P){vec3 p,n;float v;armP(i,p,n,v);vec3 V=normalize(eye-p);if(dot(n,V)<-.02f)return false;bool l=H.arm.line[i];float h=hashf((uint32_t)i*13+3);if(v<.02f&&h>v/.02f)return false;float w,b;wave(length(p-K.wc),i,w,b);P.p=X(p);P.r=rp*1.5f*X.s*(1+5*v);P.c=beingShade(bl,n,V,l,h,K.dust,w)*(b*(1-.45f*v)*.9f);return true;},o);
}
