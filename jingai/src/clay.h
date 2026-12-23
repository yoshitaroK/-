// 彫刻の確認用: SDFを直接レイマーチして粘土のように表示する
#pragma once
#include "render.h"
template<class S> Img clay(const S&sdf,const Cam&C,int W,int H,vec3 L,vec3 L2,float tmin,float tmax){ Img im(W,H);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ vec3 d=normalize(C.w*C.f+C.r*((x+.5f-W*.5f)/H)+C.u*(-(y+.5f-H*.5f)/H)); float t=tmin; bool hit=false; for(int i=0;i<120&&t<tmax;i++){float e=sdf(C.o+d*t);if(e<8e-4f*t*.2f+2e-4f){hit=true;break;}t+=e*.85f;}
    vec3 c(.02f); if(hit){vec3 p=C.o+d*t,n=gradS(sdf,p,1.5e-3f);float ao=0,w=1;for(int k=1;k<=4;k++){float h=.045f*k;ao+=w*(h-sdf(p+n*h));w*=.6f;}ao=clampf(1-3.2f*ao);float sh=1;{float s=.03f;for(int k=0;k<28&&s<3;k++){float e=sdf(p+n*.01f+L*s);sh=std::min(sh,10*e/s);if(sh<.01f)break;s+=clampf(e,.02f,.2f);}sh=clampf(sh);}
      float rim=powf(1-clampf(dot(n,-d)),3.f); c=vec3(.8f,.76f,.72f)*(clampf(dot(n,L))*sh*1.0f+.22f*ao*(.6f+.4f*n.y)+.35f*clampf(dot(n,L2))*ao)+vec3(.25f)*rim*ao;} float*q=im.px(x,y);q[0]=c.x;q[1]=c.y;q[2]=c.z; }
  return im; }
inline void saveClay(const char*fn,const Img&im){FILE*f=fopen(fn,"wb");fprintf(f,"P6\n%d %d\n255\n",im.w,im.h);std::vector<uint8_t>o(im.d.size());for(size_t i=0;i<o.size();i++)o[i]=(uint8_t)(255*powf(clampf(im.d[i]),1/2.2f));fwrite(o.data(),1,o.size(),f);fclose(f);}
