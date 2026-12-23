#include "world_draw.h"
#include "post.h"
int main(int c,char**v){ std::string bd=v[1]; int W=atoi(v[2]),H=atoi(v[3]); double t0=omp_get_wtime(); World wd; wd.load(bd); Being B; if(!B.load(bd))return 1; printf("load %.1f\n",omp_get_wtime()-t0); Renderer R(W,H); RLayer L(W,H,2),Lm(W/2,H/2,2); Img fg(W,H),fm(W/2,H/2); Buf1 al(W,H),am(W/2,H/2),zb(W,H);
  for(int k=4;k<c;k++){ int id=atoi(v[k]); t0=omp_get_wtime(); WState S; S.t=12; Cam C; BeingState bs; bs.t=12; bool being=true; SkyOpt so;
    if(id<4){ S.season=id+.35f; S.skyGain=.42f; S.growth=.30f+.23f*id; C=Cam::look({.6f,1.55f,17.5f},{.6f,1.55f,0},.40f); C.shiftY=.235f; float ages[]={8,24,42,76}; Fig a=person(ages[id],0); float gx=1.1f,gz=1.2f; set3(a.pos,{gx,World::ground(gx,gz),gz}); a.yaw=PI-.5f; a.hp=-.25f; set3(a.handR,{-.09f,.56f,.17f}); S.figs.push_back(a); S.orbs.push_back({figPoint(a,vec3(-.06f,.60f,.24f)),{1.f,.58f,.24f},.55f}); if(id>0){Fig b=person(ages[id]-2,1);set3(b.pos,{gx+.75f,World::ground(gx+.75f,gz),gz});b.yaw=PI+.45f;b.hp=-.2f;set3(b.handL,{.09f,.56f,.17f});S.figs.push_back(b);S.orbs.push_back({figPoint(b,vec3(.06f,.60f,.24f)),{1.f,.62f,.30f},.5f});}
      bs.X.s=62; bs.X.t={0,560,-2600}; bs.palm=.5f; bs.look.gain=.30f; S.starStreak=0; so.beam={.05f,.08f,.16f}; }
    if(id==4){ S.season=3; S.skyGain=.38f; S.growth=.12f; S.mist=1.1f; C=Cam::look({.9f,1.3f,46},{.9f,1.3f,0},.62f); C.shiftY=.30f; Fig a=person(7,0); float gx=1.1f,gz=1.2f; set3(a.pos,{gx,World::ground(gx,gz),gz}); a.yaw=PI; a.hp=-.35f; S.figs.push_back(a); S.orbs.push_back({figPoint(a,vec3(-.13f,.42f,.05f)),{1.f,.55f,.22f},.7f}); bs.X.s=62; bs.X.t={0,1010,-2700}; bs.palm=1; bs.look.gain=.95f; so.beam={.10f,.17f,.36f}; so.beamR=.45f; so.beamY=.30f; }
    Season K=seasonAt(S.season); R.begin(1); R.setCam(C); drawBeing(R,B,bs); drawStars(R,wd,S); Img im=R.resolve(); double t1=omp_get_wtime();
    L.begin(C); drawWorldFG(L,wd,S,K); L.resolve(fg,al,&zb); Lm.begin(C,-1); drawWorldFG(Lm,wd,S,K); Lm.resolve(fm,am); for(auto&o:S.orbs)addGlow(fm,C,o.p,o.c,o.I*1.3f,o.r,-1); double t2=omp_get_wtime();
    Img fmU(W,H); Buf1 amU(W,H); 
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){const float*q=fm.px(std::min(W/2-1,x/2),std::min(H/2-1,y/2));for(int k=0;k<3;k++)fmU.px(x,y)[k]=q[k];amU.at(x,y)=am.at(std::min(W/2-1,x/2),std::min(H/2-1,y/2));}
    composeWorld(im,C,S,K,&fmU,&amU,so); over(im,fg,al); for(auto&o:S.orbs)addGlow(im,C,o.p,o.c,o.I*1.6f,o.r,1,&zb); double t3=omp_get_wtime();
    std::vector<uint16_t> o16; Grade g; finish(im,g,1,o16); char fn[256]; snprintf(fn,256,"%s/world%d.ppm",bd.c_str(),id); writePPM(fn,o16,W,H); printf("w%d pts %.2f fg %.2f comp %.2f post %.2f\n",id,t1-t0,t2-t1,t3-t2,omp_get_wtime()-t3); } }
