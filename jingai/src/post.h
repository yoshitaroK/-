// 仕上げ: ブルーム、光条、トーンマップ、周辺減光、粒状感
#pragma once
#include "render.h"
struct Grade { float exposure=1,bloom=.10f,bloomWide=.05f,streak=0.f,vignette=.28f,grain=.012f,sat=1.05f,contrast=1.f,fade=1,ca=0.f; vec3 lift{0,0,0},gain{1,1,1}; };
inline Img downs(const Img&a){ Img b(std::max(1,a.w/2),std::max(1,a.h/2));
  #pragma omp parallel for
  for(int y=0;y<b.h;y++){float*o=b.px(0,y);int y0=std::min(a.h-1,y*2),y1=std::min(a.h-1,y*2+1);int ym=std::max(0,y0-1),yp=std::min(a.h-1,y1+1);
    for(int x=0;x<b.w;x++){int x0=std::min(a.w-1,x*2),x1=std::min(a.w-1,x*2+1),xm=std::max(0,x0-1),xp=std::min(a.w-1,x1+1);
      const int xs[4]={xm,x0,x1,xp},ys[4]={ym,y0,y1,yp};const float k[4]={.125f,.375f,.375f,.125f};float r=0,g=0,bb=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++){const float*q=a.px(xs[i],ys[j]);float w=k[i]*k[j];r+=q[0]*w;g+=q[1]*w;bb+=q[2]*w;}o[x*3]=r;o[x*3+1]=g;o[x*3+2]=bb;}} return b; }
inline void blur5(Img&a){ Img t(a.w,a.h); const float k[3]={.375f,.25f,.0625f};
  #pragma omp parallel for
  for(int y=0;y<a.h;y++){float*o=t.px(0,y);for(int x=0;x<a.w;x++)for(int c=0;c<3;c++){float s=a.px(x,y)[c]*k[0];for(int i=1;i<3;i++)s+=k[i]*(a.px(std::max(0,x-i),y)[c]+a.px(std::min(a.w-1,x+i),y)[c]);o[x*3+c]=s;}}
  #pragma omp parallel for
  for(int y=0;y<a.h;y++){float*o=a.px(0,y);for(int x=0;x<a.w;x++)for(int c=0;c<3;c++){float s=t.px(x,y)[c]*k[0];for(int i=1;i<3;i++)s+=k[i]*(t.px(x,std::max(0,y-i))[c]+t.px(x,std::min(a.h-1,y+i))[c]);o[x*3+c]=s;}} }
inline void upadd(Img&dst,const Img&s,float kd,float ks){ // dst=dst*kd+up(s)*ks (双一次)
  #pragma omp parallel for
  for(int y=0;y<dst.h;y++){float fy=(y+.5f)*s.h/dst.h-.5f;int y0=(int)floorf(fy);float ty=fy-y0;int y1=std::min(s.h-1,y0+1);y0=std::max(0,y0);float*o=dst.px(0,y);
    for(int x=0;x<dst.w;x++){float fx=(x+.5f)*s.w/dst.w-.5f;int x0=(int)floorf(fx);float tx=fx-x0;int x1=std::min(s.w-1,x0+1);x0=std::max(0,x0);const float*a=s.px(x0,y0),*b=s.px(x1,y0),*c=s.px(x0,y1),*d=s.px(x1,y1);
      for(int k=0;k<3;k++)o[x*3+k]=o[x*3+k]*kd+ks*((a[k]*(1-tx)+b[k]*tx)*(1-ty)+(c[k]*(1-tx)+d[k]*tx)*ty);}} }
inline Img makeBloom(const Img&a,int lv,float spread){ std::vector<Img> m; m.push_back(downs(a)); for(int i=1;i<lv&&m.back().h>6;i++){m.push_back(downs(m.back()));} for(auto&q:m)blur5(q);
  for(int i=(int)m.size()-2;i>=0;i--)upadd(m[i],m[i+1],1.f,spread); return m[0]; }
inline float filmic(float x){ // 暗部は素直、明部はゆるやかに巻く
  x=std::max(0.f,x); return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f); }
struct Out8 { int w,h; std::vector<uint8_t> d; };
inline void finish(const Img&hdr,const Grade&g,uint32_t frame,std::vector<uint16_t>&o16){ // 10bit RGB (0..1023)
  int W=hdr.w,H=hdr.h; Img b=makeBloom(hdr,7,.95f); // 広がりを均等気味に
  Img wide=downs(downs(downs(b))); for(int i=0;i<3;i++)blur5(wide);
  Img st; if(g.streak>0){ st=downs(b); int w=st.w,h=st.h; Img t(w,h);
    #pragma omp parallel for
    for(int y=0;y<h;y++){ for(int c=0;c<3;c++){ float s=0; for(int x=0;x<w;x++){float v=std::max(0.f,st.px(x,y)[c]-.55f);s=s*.965f+v*.035f;t.px(x,y)[c]=s;} s=0; for(int x=w-1;x>=0;x--){float v=std::max(0.f,st.px(x,y)[c]-.55f);s=s*.965f+v*.035f;t.px(x,y)[c]+=s;} } } st=t; }
  o16.resize((size_t)W*H*3); Img c(W,H);
  #pragma omp parallel for
  for(int y=0;y<H;y++){float*q=c.px(0,y);const float*a=hdr.px(0,y);for(int i=0;i<W*3;i++)q[i]=a[i];}
  upadd(c,b,1.f,g.bloom*.16f); upadd(c,wide,1.f,g.bloomWide*.16f); if(g.streak>0){Img s2=st; for(size_t i=0;i<s2.d.size();i+=3){s2.d[i]*=.55f;s2.d[i+1]*=.8f;s2.d[i+2]*=1.25f;} upadd(c,s2,1.f,g.streak);} 
  float asp=(float)W/H;
  #pragma omp parallel for
  for(int y=0;y<H;y++){ Rng rg(((uint64_t)frame<<20)^y*7919u^0x5bd1); for(int x=0;x<W;x++){ float u=((x+.5f)/W-.5f)*asp,v=(y+.5f)/H-.5f; float r2=u*u+v*v; const float*q=c.px(x,y); vec3 k{q[0],q[1],q[2]};
      if(g.ca>0){float s=g.ca*r2; int xr=std::clamp((int)(x+u*s*W+.5f),0,W-1),yr=std::clamp((int)(y+v*s*H+.5f),0,H-1),xb=std::clamp((int)(x-u*s*W+.5f),0,W-1),yb=std::clamp((int)(y-v*s*H+.5f),0,H-1);k.x=c.px(xr,yr)[0];k.z=c.px(xb,yb)[2];}
      k=k*g.exposure*g.gain*(1-g.vignette*smooth(.12f,1.05f,r2*1.25f)); k+=g.lift; float l=dot(k,vec3(.2126f,.7152f,.0722f)); k=mix(vec3(l),k,g.sat);
      vec3 m{filmic(k.x),filmic(k.y),filmic(k.z)}; if(g.contrast!=1){m={powf(clampf(m.x),g.contrast),powf(clampf(m.y),g.contrast),powf(clampf(m.z),g.contrast)};}
      m=m*g.fade; float n=(rg.f()+rg.f()-1.f)*g.grain; float lum=clampf(dot(m,vec3(.3f,.6f,.1f))); n*=(.35f+1.3f*sqrtf(lum))*(.25f+.75f*g.fade);
      for(int i=0;i<3;i++){ float e=clampf(m[i]); e=e<=.0031308f?12.92f*e:1.055f*powf(e,1/2.4f)-.055f; e+=n; o16[((size_t)y*W+x)*3+i]=(uint16_t)(clampf(e)*1023.f+rg.f()); } } }
}
inline void writePPM(const char*fn,const std::vector<uint16_t>&o,int W,int H){ FILE*f=fopen(fn,"wb"); fprintf(f,"P6\n%d %d\n255\n",W,H); std::vector<uint8_t> r((size_t)W*3); for(int y=0;y<H;y++){for(int i=0;i<W*3;i++)r[i]=(uint8_t)std::min(255,(int)(o[(size_t)y*W*3+i]*255.f/1023.f+.5f));fwrite(r.data(),1,r.size(),f);} fclose(f); }
