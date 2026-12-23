// 顔の造形確認。mode 0=粘土 1=光の線
#include "render.h"
#include "post.h"
#include "face.h"
#include <chrono>
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
int main(int c,char**v){ int W=c>4?atoi(v[4]):640,H=c>5?atoi(v[5]):640; int only=c>6?atoi(v[6]):-1; std::string bd=v[1]; size_t N=atoll(v[2]); int mode=atoi(v[3]); double t0=now();
  Cloud f=buildFace(N); printf("build %.1fs n=%zu\n",now()-t0,f.size());
  Renderer R(W,H); struct V{vec3 e,a;float fv;} vs[]={{{0,-.05f,7},{0,-.05f,0},.42f},{{3.8f,.3f,5.4f},{0,-.05f,.1f},.42f},{{7.f,-.1f,.6f},{0,-.05f,.1f},.42f},{{-2.6f,-3.2f,5.6f},{0,-.1f,.2f},.42f},{{0,2.6f,6.2f},{0,-.1f,.1f},.42f},{{0,-2.6f,12.f},{0,-2.0f,0},.55f}};
  int k=0; for(auto&q:vs){ if(only>=0&&k!=only){k++;continue;} R.begin(1); R.setCam(Cam::look(q.e,q.a,q.fv)); vec3 eye=q.e; vec3 L=normalize(vec3(-.65f,.70f,.45f)),L2=normalize(vec3(.8f,.1f,-.6f));
    R.depth(f.size(),[&](size_t i,int,Point&P){P.p=f.p[i];return true;},2);
    SplatOpt o; o.occTest=true;o.occSoft=.012f; 
    R.draw(f.size(),[&](size_t i,int,Point&P){ vec3 p=f.p[i],n=f.n[i]; vec3 V=normalize(eye-p); float nv=dot(n,V); if(nv<0)return false; float rim=powf(1-clampf(nv),4.f); float k1=clampf(dot(n,L)),k2=clampf(dot(n,L2)); P.p=p;
      if(mode==0){ P.r=.0035f*sqrtf(1.5e6f/N); P.c=vec3(.9f,.88f,.85f)*(.06f+.75f*k1+.25f*k2)*2.6f; return f.a[i]!=0; }
      bool line=f.a[i]==0; float h=hashf(i); float sh=.006f+1.25f*powf(k1,2.0f)+.02f*clampf(n.y*.5f+.5f); vec3 col=mix(vec3(.16f,.30f,.85f),vec3(.62f,.78f,1.f),clampf(sh*1.1f))*sh+vec3(.45f,.68f,1.f)*(powf(1-clampf(nv),5.f)*.28f)+vec3(.10f,.20f,.80f)*powf(k2,1.6f)*.50f; float e=f.b[i]; col+=vec3(.75f,.88f,1.f)*(expf(-sqr(e/.016f))*1.1f+expf(-e/.05f)*.10f); float tw=.45f+2.0f*h*h*h*h*h; P.r=.0030f; P.c=col*((line?1.f:.20f)*tw*2.1f); return true; },o);
    Img&im=R.resolve(); std::vector<uint16_t> o16; Grade g; if(mode==0){g.bloom=0;g.bloomWide=0;g.vignette=0;} finish(im,g,1,o16); char fn[256]; snprintf(fn,256,"%s/face%d.ppm",bd.c_str(),k++); writePPM(fn,o16,W,H);} }
