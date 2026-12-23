#include "render.h"
#include "post.h"
#include "hand.h"
int main(int c,char**v){ std::string bd=v[1]; int W=640,H=640; HandMesh m; if(!m.load(bd+"/hand.bin")){puts("no hand");return 1;} HandPts hp=sampleHand(m,900000,62,.72f); Renderer R(W,H); HandPose ps[]={poses::open(),poses::grace(),poses::bud(),poses::point(),poses::cup()}; int k=0;
  struct V{int pose;vec3 e,a;float fv;} vs[]={{0,{0,.45f,3.4f},{.03f,.45f,0},.38f},{1,{0,.45f,3.4f},{.03f,.42f,0},.38f},{2,{0,.45f,3.4f},{.03f,.35f,0},.38f},{3,{1.8f,.7f,2.6f},{.05f,.5f,.05f},.38f},{4,{1.6f,2.2f,2.2f},{.03f,.42f,.05f},.38f},{3,{.10f,1.25f,.95f},{.09f,.90f,.05f},.42f}};
  for(auto&q:vs){ PosedHand h; h.set(m,ps[q.pose]); R.begin(1); R.setCam(Cam::look(q.e,q.a,q.fv)); vec3 eye=q.e,L=normalize(vec3(-.65f,.6f,.5f)),L2=normalize(vec3(.8f,.1f,-.5f)); 
    R.depth(hp.size(),[&](size_t i,int,Point&P){vec3 n;h.at(hp,i,P.p,n);return true;},k==5?3:2); SplatOpt o;o.occTest=true;o.occSoft=.012f;
    R.draw(hp.size(),[&](size_t i,int,Point&P){vec3 n;h.at(hp,i,P.p,n);vec3 V=normalize(eye-P.p);float nv=dot(n,V);if(nv<0)return false;float k1=clampf(dot(n,L)),k2=clampf(dot(n,L2));float sh=.012f+.8f*powf(k1,1.7f);vec3 col=mix(vec3(.16f,.30f,.85f),vec3(.62f,.78f,1.f),clampf(sh*1.1f))*sh+vec3(.45f,.68f,1.f)*(powf(1-nv,4.f)*.3f)+vec3(.10f,.20f,.80f)*powf(k2,1.6f)*.5f;float hh=hashf(i);P.r=.00125f;P.c=col*((hp.line[i]?1.f:.18f)*(.45f+2*hh*hh*hh*hh)*2.2f);return true;},o);
    Img&im=R.resolve(); std::vector<uint16_t> o16; Grade g; finish(im,g,1,o16); char fn[256]; snprintf(fn,256,"%s/hand%d.ppm",bd.c_str(),k++); writePPM(fn,o16,W,H);} }
