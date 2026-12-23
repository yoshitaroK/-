#include "render.h"
#include "post.h"
#include "people.h"
int main(int c,char**v){ std::string bd=v[1]; int W=1920,H=1080,ss=2; int SW=W*ss,SH=H*ss; std::vector<float> z((size_t)SW*SH,1e30f),rgb((size_t)SW*SH*3,0),al((size_t)SW*SH,0); std::vector<Fig> fs; int set=atoi(v[2]);
  if(set==0){ float ag[]={6,9,14,21,38,60,80}; for(int i=0;i<7;i++){Fig f=person(ag[i],0);f.pos[0]=-3.3f+i*1.05f;f.yaw=.9f;f.windx=-.02f;fs.push_back(f);} }
  if(set==1){ float ag[]={6,9,14,21,38,60,80}; for(int i=0;i<7;i++){Fig f=person(ag[i],1);f.pos[0]=-3.3f+i*1.05f;f.yaw=-.9f;fs.push_back(f);} }
  if(set==2){ Fig f=person(7,0); f.pos[0]=-.9f; f.yaw=-1.5f; set3(f.handR,{-.12f,1.02f,.16f}); f.fingers=1;f.curl=.25f; f.hp=-.45f; fs.push_back(f); f=person(7,0); f.pos[0]=.35f; f.yaw=2.6f; f.hp=-.3f; set3(f.handL,{.10f,.52f,.17f}); set3(f.handR,{-.02f,.50f,.18f}); fs.push_back(f); f=person(80,0); f.pos[0]=1.5f; f.yaw=-.7f; f.drop=.36f; set3(f.footL,{.07f,0,.30f});set3(f.footR,{-.05f,0,.26f}); set3(f.handL,{.04f,.26f,.20f}); set3(f.handR,{-.04f,.26f,.20f}); f.hp=.35f; fs.push_back(f); }
  if(set==3){ struct Q{float a;int k;float y,hp;}; Q q[]={{8,0,-1.0f,-.35f},{8,1,-.6f,-.1f},{26,0,-1.5f,.0f},{24,1,1.5f,.0f},{78,0,-1.5f,.1f},{76,1,1.5f,.1f},{78,0,-.7f,.25f}}; for(int i=0;i<7;i++){Fig f=person(q[i].a,q[i].k);float hy=f.shY+f.hh*.5f;f.pos[0]=-1.35f+i*.45f;f.pos[1]=.85f-hy*f.H;f.yaw=q[i].y;f.hp=q[i].hp;fs.push_back(f);} }
  Cam C=set==3?Cam::look({0,.85f,3.f},{0,.85f,0},.36f):Cam::look({0,1.0f,set==2?5.2f:9.f},{0,set==2?.78f:.85f,0},.36f); FView fv; set3(fv.o,C.o);set3(fv.r,C.r);set3(fv.u,C.u);set3(fv.w,C.w);fv.f=C.f;fv.shiftY=0;fv.W=SW;fv.H=SH; float amb[3]={.10f,.14f,.24f},rim[3]={.55f,.80f,1.5f},rd[3]={0,.6f,-.8f}; FLight L[2]; set3(L[0].p,{.5f,.6f,.7f});set3(L[0].c,{1.3f,1.1f,.9f});L[0].dir=1;L[0].r=1; 
  double t0=omp_get_wtime(); for(auto&f:fs){
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<SH;y++)ispc::fig_row(f,fv,y,0,SW,1,&z[(size_t)y*SW],&rgb[(size_t)y*SW*3],&al[(size_t)y*SW],L,1,amb,rim,rd,1.f); } printf("%.2fs\n",omp_get_wtime()-t0);
  Img im(W,H); for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s[3]={},a=0;for(int j=0;j<ss;j++)for(int i=0;i<ss;i++){size_t k=(size_t)(y*ss+j)*SW+x*ss+i;for(int q=0;q<3;q++)s[q]+=rgb[k*3+q];a+=al[k];}float n=1.f/(ss*ss);for(int q=0;q<3;q++)im.px(x,y)[q]=s[q]*n+(1-a*n)*(q==2?.09f:.04f);}
  std::vector<uint16_t> o; Grade g; g.bloom=.03f;g.bloomWide=.0f;g.vignette=0; finish(im,g,1,o); writePPM((bd+"/fig"+v[2]+".ppm").c_str(),o,W,H); }
