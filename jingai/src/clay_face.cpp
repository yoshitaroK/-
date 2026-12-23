#include "clay.h"
#include "face.h"
int main(int c,char**v){ std::string bd=v[1]; FaceSDF s; int W=640,H=640; struct V{vec3 e,a;float fv;} vs[]={{{0,-.05f,7},{0,-.05f,0},.40f},{{3.8f,.3f,5.4f},{0,-.05f,.1f},.40f},{{7.f,-.1f,.6f},{0,-.05f,.1f},.40f},{{-2.6f,-3.2f,5.6f},{0,-.1f,.2f},.40f},{{0,2.6f,6.2f},{0,-.1f,.1f},.40f},{{0,-2.6f,12.f},{0,-2.0f,0},.55f}};
  int k=0; for(auto&q:vs){ Img im=clay(s,Cam::look(q.e,q.a,q.fv),W,H,normalize(vec3(-.6f,.75f,.55f)),normalize(vec3(.8f,.05f,.2f)),3,20); char fn[256]; snprintf(fn,256,"%s/clay%d.ppm",bd.c_str(),k++); saveClay(fn,im);} }
