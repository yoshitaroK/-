#include "being.h"
#include "post.h"
#include <chrono>
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
int main(int c,char**v){ std::string bd=v[1]; int W=atoi(v[2]),H=atoi(v[3]); double t0=now(); Being B; if(!B.load(bd)){puts("load fail");return 1;} printf("load %.1fs\n",now()-t0); Renderer R(W,H);
  for(int k=4;k<c;k++){ t0=now(); int id=atoi(v[k]); BeingState S; S.t=20; Cam C; 
    if(id==0){ C=Cam::look({0,-2.5f,40},{0,.6f,0},.78f); S.palm=1; }
    if(id==1){ C=Cam::look({0,-2.5f,34},{0,-1.0f,0},.72f); S.unfold=.45f; S.crown=.35f; S.open=.6f; }
    if(id==2){ C=Cam::look({3.5f,-1.2f,11},{0,-.2f,0},.60f); S.palm=.6f; S.headNod=.12f; C.focus=11; C.aperture=.05f;}
    if(id==4){ C=Cam::look({-1.9f,-1.5f,5.0f},{0,-.12f,.1f},.52f); S.headNod=.05f; }
    if(id==3){ C=Cam::look({0,-2.5f,34},{0,-1.0f,0},.72f); S.palm=1; S.look.warm=1; }
    R.begin(1); R.setCam(C); drawBeing(R,B,S); Img&im=R.resolve(); std::vector<uint16_t> o16; Grade g; finish(im,g,1,o16); char fn[256]; snprintf(fn,256,"%s/being%d.ppm",bd.c_str(),id); writePPM(fn,o16,W,H); printf("view%d %.2fs\n",id,now()-t0); } }
