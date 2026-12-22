// Timeline, cameras, city generation, particles, post. Usage: film stills W H spp t...   |   film frames W H spp n0 n1 > raw rgb24
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <thread>
#include <atomic>
#include <functional>
#include <algorithm>
#include "city_ispc.h"
#include "sky_ispc.h"
using namespace ispc; using std::vector; using std::string; using std::min; using std::max;
typedef unsigned int u32;
static const float B=0.46875f,T0=8*B,THIT=7*B,TC=20*B,TS=24*B,TI=28*B; static const int FPS=60; static const float QH_=0.6f,SC=45.f;
struct v3{float x,y,z;}; static v3 operator+(v3 a,v3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static v3 operator-(v3 a,v3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static v3 operator*(v3 a,float s){return{a.x*s,a.y*s,a.z*s};}
static float dt3(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static v3 crs(v3 a,v3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static v3 nrm(v3 a){return a*(1/sqrtf(dt3(a,a)));}
static u32 hu(u32 x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;} static float hf(u32 x){return(hu(x)>>8)*(1.f/16777216.f);}
static float sat(float x){return min(1.f,max(0.f,x));} static float sst(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);} static float mixf(float a,float b,float t){return a+(b-a)*t;}
static float eout(float x){x=1-sat(x);return 1-x*x*x*x;}
static void par(int n,const std::function<void(int)>&f){std::atomic<int>k{0};vector<std::thread>T;for(int i=0;i<4;i++)T.emplace_back([&]{int j;while((j=k++)<n)f(j);});for(auto&t:T)t.join();}

// ---------- assets
static vector<float> tex; static vector<TexD> texd; static std::map<string,int> tid;
static void loadAssets(){FILE*f=fopen("assets.bin","rb");if(!f){perror("assets.bin");exit(1);}int n,t;if(fread(&n,4,1,f)!=1||fread(&t,4,1,f)!=1)exit(1);for(int i=0;i<n;i++){char nm[17]={0};struct{int o,w,h;float c,p,a;}r;if(fread(nm,16,1,f)!=1||fread(&r,24,1,f)!=1)exit(1);TexD d;d.off=r.o;d.w=r.w;d.h=r.h;d.cap=r.c;d.pad=r.p;d.adv=r.a;texd.push_back(d);tid[nm]=i;}tex.resize(t);if(fread(tex.data(),4,t,f)!=(size_t)t)exit(1);fclose(f);}
// ---------- tiling noise
static vector<float> n2,wvx,wvz,vol;
static void genNoise(){const int N=512;n2.assign(N*N,0);wvx.assign(N*N,0);wvz.assign(N*N,0);
  par(N,[&](int y){for(int x=0;x<N;x++){float s=0,a=1;for(int o=0;o<7;o++){int p=4<<o;float u=x*(float)p/N,v=y*(float)p/N;int iu=u,iv=v;float fu=u-iu,fv=v-iv;auto G=[&](int i,int j){float h=hf(((i%p)+(j%p)*1031+o*77777))*6.2831853f;return cosf(h)*(u-i)+sinf(h)*(v-j);};
    float su=fu*fu*fu*(fu*(fu*6-15)+10),sv=fv*fv*fv*(fv*(fv*6-15)+10);s+=a*mixf(mixf(G(iu,iv),G(iu+1,iv),su),mixf(G(iu,iv+1),G(iu+1,iv+1),su),sv);a*=0.56f;}n2[y*N+x]=s;}});
  vector<float> q=n2;std::sort(q.begin(),q.end());float lo=q[q.size()/200],hi=q[q.size()-q.size()/200];for(auto&v:n2)v=sat((v-lo)/(hi-lo));
  struct Wv{int a,b;float ph,am;};vector<Wv>w;for(int i=0;i<72;i++){float k=5+60*powf(hf(i*7+1),1.6f),an=(hf(i*7+2)-0.5f)*2.6f+1.5708f;int a=lrintf(k*cosf(an)),b=lrintf(k*sinf(an));if(!a&&!b)continue;w.push_back({a,b,hf(i*7+3)*6.2831853f,powf(k,-0.35f)});}
  par(N,[&](int y){for(int x=0;x<N;x++){float gx=0,gz=0;for(auto&v:w){float p=6.2831853f*(v.a*x+v.b*y)/N+v.ph,c=cosf(p)*v.am,k=1/sqrtf((float)(v.a*v.a+v.b*v.b));gx+=c*v.a*k;gz+=c*v.b*k;}wvx[y*N+x]=gx*0.55f;wvz[y*N+x]=gz*0.55f;}});
}
static void genVol(){vol.resize(128*128*128*2);FILE*f=fopen("build/vol.bin","rb");if(f){size_t r=fread(vol.data(),4,vol.size(),f);fclose(f);if(r==vol.size())return;}par(64,[&](int i){gen_vol(vol.data(),i*2,i*2+2);});if((f=fopen("build/vol.bin","wb"))){fwrite(vol.data(),4,vol.size(),f);fclose(f);}}
// ---------- city
static vector<float> cell; static const float GZ[3]={130,262,394};
static float n2at(float u,float v){u-=floorf(u);v-=floorf(v);return n2[(int)(v*511)*512+(int)(u*511)];}
static void genCity(){cell.assign(256*512*12,0.f);int lot=1;
  std::function<void(int,int,int,int,int,int)> sp=[&](int x0,int z0,int w,int d,int bx,int bz){u32 s=hu(lot*3+x0*131+z0*7717);if((w>1||d>1)&&(w*d>6||hf(s)<(w*d>2?0.72f:0.42f))){if(w>=d&&w>1){int k=1+hu(s+1)%(w-1);sp(x0,z0,k,d,bx,bz);sp(x0+k,z0,w-k,d,bx,bz);}else{int k=1+hu(s+1)%(d-1);sp(x0,z0,w,k,bx,bz);sp(x0,z0+k,w,d-k,bx,bz);}return;}
    int id=lot++;auto R=[&](int k){return hf(id*64+k);};auto EX=[](int c){return((c%16)+16)%16==0?1.5f:0.f;};float a=x0*3.5f+(x0==bx?1.45f+EX(x0):0.2f+0.2f*R(1)),b=(x0+w)*3.5f-(x0+w==bx+4?1.45f+EX(x0+w):0.2f+0.2f*R(2)),c=z0*3.5f+(z0==bz?1.45f+EX(z0):0.2f+0.2f*R(3)),e=(z0+d)*3.5f-(z0+d==bz+4?1.45f+EX(z0+d):0.2f+0.2f*R(4));
    float cx=(a+b)/2,cz=(c+e)/2,hx=(b-a)/2,hz=(e-c)/2,ax=fabsf(cx)-28,cl=n2at(cx*0.0033f+0.37f,cz*0.0033f);float H=2.2f+3.5f*R(5);if(ax>14)H=3+13*powf(R(5),1.7f)*(0.35f+1.9f*cl*cl*2);if(ax>40)H*=1.25f;if(ax>26&&R(6)<0.055f*(0.4f+2*cl))H=20+22*R(7);if(cz>560&&ax>10&&R(6)<0.3f)H=max(H,14+28*R(7));
    bool gate=false;for(float g:GZ)if(fabsf(cz-g)<7.1f&&ax<14)gate=true;else if(fabsf(cz-g)<40&&ax<16)H=min(H,3.6f);if(gate)return;if(fabsf(cz-7)<30&&ax<15)H=min(H,5.f);H=min(H,41.f)+QH_;
    float hh[3]={H,H,H},x[3]={hx,0,0},z[3]={hz,0,0};float t=R(8);if(H>5&&t>0.42f){hh[0]=H*(0.45f+0.3f*R(9));x[1]=hx*(0.62f+0.24f*R(10));z[1]=hz*(0.62f+0.24f*R(11));if(t>0.74f){hh[1]=mixf(hh[0],H,0.45f+0.3f*R(12));x[2]=x[1]*(0.5f+0.35f*R(13));z[2]=z[1]*(0.5f+0.35f*R(14));}}
    if(H>19&&x[2]==0){hh[1]=H;if(x[1]==0){hh[0]=H;}hh[2]=H+3+3*R(15);x[2]=z[2]=0.10f;}
    for(int i=x0;i<x0+w;i++)for(int j=z0;j<z0+d;j++){float*q=&cell[((j&511)*256+(i&255))*12];q[0]=cx-i*3.5f;q[1]=cz-j*3.5f;for(int k=0;k<3;k++){q[2+k*3]=hh[k];q[3+k*3]=x[k];q[4+k*3]=z[k];}q[8]=max(hh[2],max(hh[0],hh[1]));q[11]=(float)(id&0x3fffff);}};
  for(int bz=-256;bz<256;bz+=4)for(int bx=-128;bx<128;bx+=4){if(bx>=-8&&bx<8)continue;sp(bx,bz,4,4,bx,bz);}
}
// ---------- keyed curves (cubic Hermite; slope optional)
struct K{float t,v,m;}; static const float A=1e9f;
static float crv(const vector<K>&k,float t){int n=k.size();if(t<=k[0].t)return k[0].v;if(t>=k[n-1].t)return k[n-1].v;int i=0;while(t>k[i+1].t)i++;auto sl=[&](int j){if(k[j].m<A/2)return k[j].m;if(j==0||j==n-1)return 0.f;float a=(k[j].v-k[j-1].v)/(k[j].t-k[j-1].t),b=(k[j+1].v-k[j].v)/(k[j+1].t-k[j].t);if(a*b<=0)return 0.f;return 2*a*b/(a+b);};
  float h=k[i+1].t-k[i].t,u=(t-k[i].t)/h,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*k[i].v+(u3-2*u2+u)*h*sl(i)+(-2*u3+3*u2)*k[i+1].v+(u3-u2)*h*sl(i+1);}
struct Cam{v3 p,r,u,f;float th;};
static Cam mkCam(v3 p,float yaw,float pit,float rol,float fov){float y=yaw*0.0174533f,a=pit*0.0174533f,r=rol*0.0174533f;v3 f={sinf(y)*cosf(a),sinf(a),cosf(y)*cosf(a)},rt=nrm(crs({0,1,0},f)),up=crs(f,rt);v3 R=rt*cosf(r)+up*sinf(r),U=up*cosf(r)-rt*sinf(r);return{p,R,U,f,tanf(fov*0.5f*0.0174533f)};}
static float shake(float t){float s=0;struct{float t,a;}h[]={{THIT,.45f},{T0,1.f},{12*B,.55f},{16*B,.55f},{TC,.9f}};for(auto&q:h)if(t>=q.t)s+=q.a*expf(-(t-q.t)*6.5f);return s;}
static float zn(int i){return GZ[i]-6;}
static Cam cityCam(float t){
  static const float G[4]={T0,12*B,16*B,TC};
  static vector<K> z={{0,-96,7},{3.30f,-60,17},{T0,8,360},{T0+.28f,zn(0)-79,15},{G[1]-.43f,zn(0)-66,14},{G[1],zn(0),400},{G[1]+.28f,zn(1)-79,14},{G[2]-.43f,zn(1)-67,13},{G[2],zn(1),400},{G[2]+.28f,zn(2)-70,14},{G[3]-.43f,zn(2)-56,14},{G[3],zn(2),380},{9.95f,zn(2)+98,85},{10.7f,zn(2)+143,45},{11.4f,zn(2)+168,30}};
  static vector<K> y={{0,2.2f,1.0f},{3.30f,5.4f,1},{T0,4.6f,A},{T0+.28f,3.8f,A},{G[1]-.43f,4.7f,A},{G[1],1.0f,A},{G[1]+.32f,17,A},{G[2]-.43f,15,A},{G[2],1.0f,A},{G[2]+.28f,2.6f,A},{G[3]-.43f,3.0f,A},{G[3],1.1f,A},{9.95f,48,150},{10.7f,195,235},{11.4f,372,250}};
  static vector<K> x={{0,-15,3},{3.30f,-4,2},{T0,-6,A},{T0+.28f,-7,2},{G[1]-.43f,-3,2},{G[1],2,A},{G[1]+.30f,10,-2},{G[2]-.43f,6,-2},{G[2],-2,A},{G[2]+.28f,-5,2},{G[3]-.43f,-1.5f,2},{G[3],0,A},{9.95f,-6,A},{11.4f,-22,A}};
  static vector<K> yw={{0,8.0f,A},{3.30f,3.2f,A},{T0,0,A},{T0+.28f,5.4f,A},{G[1]-.43f,2.4f,A},{G[1],0,A},{G[1]+.30f,-7.4f,A},{G[2]-.43f,-4.8f,A},{G[2],0,A},{G[2]+.28f,4.2f,A},{G[3]-.43f,1.4f,A},{G[3],0,A},{9.95f,3,A},{11.4f,16,A}};
  static vector<K> pt={{0,7.6f,A},{3.30f,9.2f,A},{T0,5,A},{T0+.28f,10.4f,A},{G[1]-.43f,12.6f,A},{G[1],4,A},{G[1]+.30f,1.0f,A},{G[2]-.43f,3.0f,A},{G[2],4,A},{G[2]+.28f,8.6f,A},{G[3]-.43f,9.6f,A},{G[3],8,A},{9.70f,10,A},{10.10f,-10,A},{10.70f,-33,A},{11.4f,-52,A}};
  static vector<K> rl={{0,-1.5f,A},{3.30f,0.5f,A},{3.62f,-7,A},{T0+.28f,1.2f,A},{G[1]-.43f,0,A},{G[1]-.08f,9,A},{G[1]+.32f,-1.5f,A},{G[2]-.43f,0,A},{G[2]-.08f,-9,A},{G[2]+.28f,1,A},{G[3]-.43f,0,A},{9.7f,-13,A},{10.4f,7,A},{11.4f,12,A}};
  static vector<K> fv={{0,43,A},{3.30f,44,A},{T0,68,A},{T0+.28f,47,A},{G[1]-.43f,46,A},{G[1],68,A},{G[1]+.30f,47,A},{G[2]-.43f,46,A},{G[2],68,A},{G[2]+.28f,49,A},{G[3]-.43f,48,A},{G[3],70,A},{10.3f,62,A},{11.4f,64,A}};
  float s=shake(t);return mkCam({crv(x,t)+s*0.35f*sinf(t*71),crv(y,t)+s*0.30f*sinf(t*83+1),crv(z,t)},crv(yw,t)+s*0.55f*sinf(t*67+2),crv(pt,t)+s*0.7f*sinf(t*77),crv(rl,t)+s*0.8f*sinf(t*59),crv(fv,t));}
static Cam skyCam(float t){
  static vector<K> z={{TS-.1f,-150,30},{12.1f,-128,16},{TI,-112,-2},{15.1f,-122,-5}},y={{TS-.1f,-24,70},{11.95f,9.5f,15},{TI,16.5f,3},{15.1f,20,1.2f}},x={{TS-.1f,-34,8},{TI,-16,7},{15.1f,-3,5}},yw={{TS-.1f,15,A},{TI,7.2f,A},{15.1f,1.2f,A}},pt={{TS-.1f,24,A},{11.95f,8.5f,A},{TI,.2f,A},{15.1f,-.9f,A}},rl={{TS-.1f,-7,A},{12.2f,-1.5f,A},{TI,0,A},{15.1f,0,A}},fv={{TS-.1f,58,A},{12.2f,43,A},{TI,40,A},{15.1f,40,A}};
  float s=.5f*expf(-max(0.f,t-TS)*4)+(t>TI?.6f*expf(-(t-TI)*6):0);return mkCam({crv(x,t)+s*.5f*sinf(t*71),crv(y,t)+s*.5f*sinf(t*83),crv(z,t)},crv(yw,t),crv(pt,t)+s*.5f*sinf(t*77),crv(rl,t),crv(fv,t));}
static Cam camAt(float t,bool sky){return sky?skyCam(t):cityCam(t);}
static void putCam(float*c,const Cam&k){float q[12]={k.p.x,k.p.y,k.p.z,k.r.x,k.r.y,k.r.z,k.u.x,k.u.y,k.u.z,k.f.x,k.f.y,k.f.z};memcpy(c,q,48);}

// ---------- text in the world
static vector<string> utf(const string&s){vector<string>o;for(size_t i=0;i<s.size();){int n=(s[i]&0x80)==0?1:(s[i]&0xE0)==0xC0?2:(s[i]&0xF0)==0xE0?3:4;o.push_back(s.substr(i,n));i+=n;}return o;}
struct Item{int tx;float x,s;}; 
static float layout(const string&str,const string&pre,float s,vector<Item>&it,float track=-0.035f){float x=0;for(auto&c:utf(str)){int t=tid.at(pre+c);float k=c=="倍"?0.52f*s:s;if(c=="倍")x+=0.10f*s;it.push_back({t,x,k});x+=texd[t].adv*k+track*s;}return x-track*s;}
static TextObj&addText(Frame&F,const vector<Item>&it,float x,float y,float z,float dep){TextObj&T=F.text[F.nText++];memset(&T,0,sizeof T);T.first=F.nGlyph;T.count=it.size();T.z=z;T.dep=dep;T.rev=2;T.x0=T.y0=1e9;T.x1=T.y1=-1e9;for(auto&i:it){GlyphI&g=F.glyph[F.nGlyph++];g.tex=i.tx;g.x=x+i.x;g.y=y;g.s=i.s;auto&d=texd[i.tx];float k=i.s/d.cap,p=d.pad*k;T.x0=min(T.x0,g.x-p*.9f);T.x1=max(T.x1,g.x+(d.w-d.pad)*k-p*.1f);T.y0=min(T.y0,y-p*.9f);T.y1=max(T.y1,y+(d.h-d.pad)*k-p*.1f);}return T;}
static void col(TextObj&T,v3 e,v3 s){T.er=e.x;T.eg=e.y;T.eb=e.z;T.sr=s.x;T.sg=s.y;T.sb=s.z;}
static TextObj&label(Frame&F,const string&nm,float x,float y,float z,float cap,v3 e,bool center=false){int t=tid.at(nm);vector<Item>it={{t,0,cap}};auto&T=addText(F,it,center?x-texd[t].adv*cap/2:x,y,z,0);col(T,e,e);return T;}
static void light(Frame&F,v3 p,v3 c,float r2,float fog){if(F.nLight<12){LightObj&L=F.light[F.nLight++];L={p.x,p.y,p.z,c.x,c.y,c.z,r2,fog};}}

struct Gate{float t,te,a,b;const char*ja,*en,*src;}; static const Gate GT[3]={{T0,12*B,65.3f,91.4f,"L0","E0","SRC0"},{12*B,16*B,39.4f,82.2f,"L1","E1","SRC1"},{16*B,TC,27.0f,63.0f,"L2","E2","SRC0"}};
struct Part{v3 a,b;v3 c;float r;}; 
static v3 cometAt(float t){float u=sat((t-2.05f)/(THIT-2.05f));u=u*u*(0.55f+0.45f*u);return{mixf(-40,-1,u)+9*sinf(u*3.1416f),mixf(58,11,u)-6*sinf(u*3.1416f),mixf(-104,6,u)};}
static Frame*curF;
static void cityFrame(Frame&F,float t,float sh,vector<Part>&P){
  putCam(F.c0,cityCam(t));putCam(F.c1,cityCam(t+sh));F.tanH=cityCam(t+sh*.5f).th;
  auto set=[](float*a,v3 v){a[0]=v.x;a[1]=v.y;a[2]=v.z;};
  F.waveX=0;F.waveZ=7;F.waveR=t<T0?-1000:(t-T0)*430;F.occ=0.10f;F.occ2=0.44f;F.gain=0.30f;F.gain2=1.05f;F.fogD=0.0066f;F.fogH=30;F.cityGlow=.62f;
  set(F.fogLo,{.010f,.017f,.032f});set(F.fogHi,{.005f,.009f,.021f});set(F.fogLo2,{.025f,.016f,.019f});set(F.fogHi2,{.005f,.010f,.029f});
  if(t>=T0&&t<T0+3)F.pulse[F.nPulse++]={0,7,(t-T0)*430,11,1.25f*expf(-(t-T0)*.7f),0};
  for(int i=0;i<3;i++)if(i>0&&t>=GT[i].t&&t<GT[i].t+1.3f)F.pulse[F.nPulse++]={0,zn(i-1),(t-GT[i].t)*400,9,.95f*expf(-(t-GT[i].t)*1.3f),0};
  if(t>=TC){F.pulse[F.nPulse++]={0,GZ[2],70+(t-TC)*430,17,1.35f,.30f};if(t>TC+.40f)F.pulse[F.nPulse++]={0,GZ[2],(t-TC-.40f)*430,10,.55f,0};F.gain2=1.05f-.20f*sat((t-TC)*1.2f);F.occ2=.44f;F.fogD=mixf(.0066f,.0026f,sat((t-TC)*2));}
  // --- 5.5 monolith
  if(t<T0+.02f){vector<Item>it;float w=layout("5.5","B",22,it);auto&T=addText(F,it,-w/2,-.3f,7,7);T.kind=1;T.dis=t<THIT?0:sst(0,1,(t-THIT)/.62f)*.98f+.02f;F.backText=F.nText-1;set(F.backP,{4+3*sinf(t*.5f),9,62});set(F.backC,{.62f,.80f,1.f});F.backI=t<THIT?mixf(7.5f,11.5f,sst(0,2.2f,t)):11.5f*(1-sst(THIT,T0,t));
    if(t>=THIT){float q=sst(THIT,T0,t);light(F,{-1,11,4},{900*q+260,360*q+100,90*q+26},60,.0011f*(0.4f+q));}}
  if(t>2.05f&&t<THIT){v3 p=cometAt(t);float g=sst(2.05f,2.5f,t);F.glow[F.nGlow++]={p.x,p.y,p.z,14*g,7.2f*g,2.8f*g,.95f};light(F,p,{620*g,280*g,100*g},14,.0007f);}
  if(t>=THIT&&t<THIT+.4f){float q=expf(-(t-THIT)*9);F.glow[F.nGlow++]={-1,11,5,30*q,16*q,7*q,5+22*(t-THIT)};}
  // --- data gates
  for(int i=0;i<3;i++){const Gate&g=GT[i];float a=t-g.t;if(a<-.02f||t>g.te+.03f)continue;
    float d0=i==0?.15f:0.f;if(a<.06f+d0)continue;float base=eout((a-.04f-d0)/.26f),gr=eout((a-.42f-d0*.5f)/.80f),on=sat((a-.08f-d0)/.10f);if(a<.30f+d0)on*=(hf((int)(a*60)*13+i)>.35f?1.f:.45f);
    float va=g.a*base,vb=(g.a+(g.b-g.a)*gr)*base,z=GZ[i],ya=QH_+va/100*SC,yb=QH_+vb/100*SC;
    v3 cg={.62f,.72f,.86f},co={1.f,.42f,.13f};F.box[F.nBox++]={-34,z,5.2f,5.2f,QH_,max(ya,QH_+.05f),cg.x,cg.y,cg.z,.55f,2};F.box[F.nBox++]={34,z,5.2f,5.2f,QH_,max(yb,QH_+.05f),co.x,co.y,co.z,1.0f,1};
    float R=g.b/g.a,cur=1+(R-1)*gr;char s[32];snprintf(s,32,"%.1f倍",cur);vector<Item>it;float Hn=19.6f,w=layout(s,"B",Hn,it);float x0=-w/2;v3 iv={1.f,.90f,.76f};
    {auto&T=addText(F,it,x0,1.3f,zn(i),3.4f);col(T,iv*(1.18f*on),v3{1.f,.33f,.08f}*(1.5f*on));}
    float lx=x0+.6f;{auto&T=label(F,g.ja,lx,24.9f,zn(i),3.7f,iv*(1.15f*on));T.rev=eout((a-.12f-d0)/.45f)*1.05f;}{auto&T=label(F,g.en,lx,22.2f,zn(i),1.4f,v3{.95f,.72f,.52f}*(1.15f*on));T.rev=eout((a-.2f-d0)/.5f)*1.05f;}
    char q[16];if(a>.12f+d0){vector<Item>i1;snprintf(q,16,"%.1f%%",g.a);float w1=layout(q,"B",3.5f,i1);auto&T=addText(F,i1,-35.8f-w1/2,ya+1.5f,z-5.3f,0);col(T,v3{.86f,.92f,1.f}*(1.25f*on),{});label(F,"S55",-34,ya-3.05f,z-5.45f,1.62f,v3{.9f,.95f,1.f}*1.5f*on,true);}
    if(a>.30f+d0){vector<Item>i2;snprintf(q,16,"%.1f%%",vb);float w2=layout(q,"B",3.9f,i2);auto&T=addText(F,i2,34.6f-w2/2,yb+1.5f,z-5.3f,0);col(T,iv*(1.6f*on),{});label(F,"S56",34,yb-3.05f,z-5.45f,1.62f,v3{1.f,.97f,.9f}*2.6f*on,true);}
    float L=on;for(int k=-1;k<=1;k++)light(F,{k*17.f,10,zn(i)-3},{260*L,125*L,55*L},50,.00025f);light(F,{34,mixf(QH_,yb,.75f),z-6},{520*gr+90,205*gr+36,62*gr+10},40,.00055f);light(F,{-34,ya*.7f,z-6},{60,72,90},40,.0004f);
    float burst=a>.42f?expf(-(a-.42f)*3.2f):0;F.glow[F.nGlow++]={34,yb,z-5.3f,5*burst,2.3f*burst,.8f*burst,2.6f+3*(1-burst)};
    if(a>.42f)for(int k=0;k<900;k++){u32 h=k*17+i*99991;float te=.42f+.75f*hf(h),ag=a-te,lf=.35f+.8f*hf(h+1);if(ag<0||ag>lf)continue;float gg=eout((te-.42f)/.85f),y0=QH_+(g.a+(g.b-g.a)*gg)/100*SC;float an=hf(h+2)*6.283f,sp=5+16*hf(h+3);v3 v={cosf(an)*sp,4+20*hf(h+4),sinf(an)*sp};auto pos=[&](float q){float e=(1-expf(-q*2.6f))/2.6f;return v3{34+v.x*e+cosf(an)*4.9f,y0+v.y*e-3.5f*q*q,z+v.z*e+sinf(an)*4.9f};};float I=5.5f*(1-ag/lf);P.push_back({pos(ag),pos(ag+sh),{I,I*.44f,I*.13f},.045f});}
  }
  Cam c0=cityCam(t);
  auto beam=[&](v3 p,v3 d,v3 c,float r0,float k,float len){if(F.nBeam>=12)return;d=nrm(d);F.beam[F.nBeam++]={p.x,p.y,p.z,d.x,d.y,d.z,c.x,c.y,c.z,r0,k,len};};
  for(int i=0;i<3;i++){const Gate&g=GT[i];float a=t-g.t;if(a<.5f||t>g.te+.03f)continue;float q=sst(.5f,1.05f,a),yb=QH_+g.b/100*SC;beam({34,yb,GZ[i]},{0,1,0},v3{1.f,.50f,.19f}*(.62f*q),3.4f,.004f,190);}
  if(t>T0+.05f)for(int k=0;k<8;k++){float s=k&1?1:-1,an=hf(k*7+5)*6.28f+t*(.35f+.3f*hf(k*7+6))*s,q=sst(T0+.05f,T0+.7f,t)*(t<TC?1:1-.5f*sst(TC,TC+1,t));float bz=GZ[(k/3)%3]+60+hf(k*7+1)*300;beam({s*(52+hf(k*7+2)*120),8,bz},{.34f*sinf(an)-s*.10f,1,.30f*cosf(an)},(k%3?v3{.50f,.66f,1.f}:v3{1.f,.62f,.32f})*(.17f*q),1.1f,.020f,230);}
  // air traffic
  for(int k=0;k<420;k++){float s=hf(k*5+1)<.5f?-1:1,dir=hf(k*5+2)<.5f?-1:1,ln=floorf(hf(k*5+3)*4),x=s*(43+ln*9+hf(k*5+4)*1.5f),y=13+ln*5.5f+hf(k*7+9)*1.6f,sp=(26+18*hf(k*5+6))*dir;auto zz=[&](float q){float L=900,z=hf(k*11+3)*L+sp*q;z-=floorf(z/L)*L;return z-150;};float z0=zz(t);if(fabsf(zz(t+sh)-z0)>50)continue;float g=t<T0?.35f:1.f;v3 c=dir>0?v3{1.f,.16f,.06f}*(2.4f*g):v3{1.f,.88f,.68f}*(3.2f*g);P.push_back({{x,y,z0},{x,y,z0+sp*sh},c,.075f});}
  // embers drifting around the camera
  if(t>THIT)for(int k=0;k<1500;k++){float X=78,Y=36,Z=120;auto pos=[&](float q){float x=hf(k*9+1)*X+sinf(q*.8f+k)*1.5f,y=hf(k*9+2)*Y+q*(1.f+2*hf(k*9+4)),z=hf(k*9+3)*Z+cosf(q*.6f+k*2)*1.5f;x-=c0.p.x-X/2;z-=c0.p.z-8;y-=floorf(y/Y)*Y;x-=floorf(x/X)*X;z-=floorf(z/Z)*Z;return v3{x+c0.p.x-X/2,y+max(0.f,c0.p.y-14),z+c0.p.z-8};};v3 a=pos(t),b=pos(t+sh);if(fabsf(a.x-b.x)+fabsf(a.y-b.y)+fabsf(a.z-b.z)>6)continue;float I=(.5f+1.6f*hf(k*9+5))*sat((t-THIT)*2)*(t>9.9f?.45f:1.f)*(.6f+.4f*sinf(t*5+k));P.push_back({a,b,{I,I*.42f,I*.13f},.03f});}
  // comet trail (smooth burning core + loose sparks) + explosion
  if(t>2.05f&&t<THIT+.10f)for(int k=0;k<150;k++){float a0=max(0.f,t-THIT)+k*.0026f,a1=a0+.0026f;if(t-a1<2.05f)break;float q=(1-k/150.f)*(1-sat((t-THIT)/.10f)),I=7.5f*q*q;P.push_back({cometAt(t-a0),cometAt(t-a1),{I,I*.52f,I*.20f},.10f+.42f*q*q});}
  if(t>2.05f&&t<THIT+.6f)for(int k=0;k<3600;k++){float te=2.05f+(THIT-2.05f)*hf(k*13+1),ag=t-te,lf=.15f+.75f*hf(k*13+2)*hf(k*13+7);if(ag<0||ag>lf)continue;v3 p=cometAt(te),v={(hf(k*13+3)-.5f)*7,(hf(k*13+4)-.5f)*7,(hf(k*13+5)-.5f)*7};float I=7*(1-ag/lf)*(1-ag/lf);P.push_back({p+v*ag,p+v*(ag+sh),{I,I*.5f,I*.18f},.05f+.07f*hf(k*13+8)});}
  if(t>THIT&&t<THIT+2)for(int k=0;k<9000;k++){u32 h=k*23+5;float te=THIT+.42f*powf(hf(h),1.5f),ag=t-te,lf=.35f+1.1f*hf(h+1);if(ag<0||ag>lf)continue;v3 p={(hf(h+2)-.5f)*46,hf(h+3)*22,7+hf(h+4)*6};v3 d=nrm(p-v3{-1,10,14});float sp=18+110*hf(h+5)*hf(h+6);v3 v=d*sp+v3{(hf(h+7)-.5f)*18,(hf(h+8)-.3f)*20,-(hf(h+9))*46};auto pos=[&](float q){float e=(1-expf(-q*1.9f))/1.9f;return v3{p.x+v.x*e,max(.05f,p.y+v.y*e-9*q*q),p.z+v.z*e};};float I=7.5f*(1-ag/lf);P.push_back({pos(ag),pos(ag+sh),{I,I*(.38f+.25f*hf(h+10)),I*.12f},.035f+.05f*hf(h+11)});}
  if(t>10.3f){F.wisp=.10f+.90f*sst(10.42f,11.17f,t);float w=sst(10.72f,11.25f,t);set(F.wispC,{mixf(.15f,1.5f,w),mixf(.085f,.98f,w),mixf(.085f,.72f,w)});}
}
static void skyFrame(Frame&F,float t,float sh,vector<Part>&P){
  putCam(F.c0,skyCam(t));putCam(F.c1,skyCam(t+sh));F.tanH=skyCam(t+sh*.5f).th;vector<Item>it;float w=layout("5.6","B",40,it);auto&T=addText(F,it,-w/2,-8,0,11);T.kind=2;
  v3 s=nrm({.135f,.082f,1.f});F.sunD[0]=s.x;F.sunD[1]=s.y;F.sunD[2]=s.z;float dm=1-.38f*sst(TI-.22f,TI+.12f,t)-.12f*sst(TI,TI+1.f,t);F.rise=dm;F.sunC[0]=4.6f*dm;F.sunC[1]=2.3f*dm;F.sunC[2]=1.0f*dm;F.ign=eout((t-TI)/.85f)*(t>=TI);F.cloudT=t*3.5f;
  if(t>TI)for(int k=0;k<2600;k++){u32 h=k*29+11;float te=TI+.25f*hf(h),ag=t-te,lf=.6f+1.5f*hf(h+1);if(ag<0||ag>lf)continue;v3 p={(hf(h+2)-.5f)*88,-6+hf(h+3)*38,-1};v3 v={(p.x*.35f)+(hf(h+4)-.5f)*26,(hf(h+5)-.2f)*30,-20-60*hf(h+6)};auto pos=[&](float q){float e=(1-expf(-q*1.6f))/1.6f;return p+v*e;};float I=3.2f*(1-ag/lf);P.push_back({pos(ag),pos(ag+sh),{I,I*.55f,I*.22f},.10f});}
}
// ---------- image buffers
struct Img{int w,h;vector<float>d;Img(int w=0,int h=0):w(w),h(h),d(w*h*3,0.f){}};
static void splat(Img&I,const vector<float>&Z,const Cam&a,const Cam&b,const vector<Part>&P){int W=I.w,H=I.h;float S=H*.5f;
  auto pj=[&](const Cam&c,v3 p,float&x,float&y,float&z){v3 q=p-c.p;z=dt3(q,c.f);if(z<.6f)return false;x=W*.5f+dt3(q,c.r)/z/c.th*S;y=H*.5f-dt3(q,c.u)/z/c.th*S;return true;};
  for(auto&p:P){float x0,y0,z0,x1,y1,z1;if(!pj(a,p.a,x0,y0,z0)||!pj(b,p.b,x1,y1,z1))continue;float dx=x1-x0,dy=y1-y0,L=sqrtf(dx*dx+dy*dy);if(L>W*.6f)continue;float r=p.r/z0/a.th*S,e=1;float rm=.75f*H/1080.f;if(r<rm){e=(r/rm)*(r/rm);r=rm;}r=min(r,9.f*H/1080);e*=1/(1+L/(2.2f*r));if(e*p.c.x<.002f)continue;float m=r*2.4f+1;int X0=max(0,(int)(min(x0,x1)-m)),X1=min(W-1,(int)(max(x0,x1)+m)),Y0=max(0,(int)(min(y0,y1)-m)),Y1=min(H-1,(int)(max(y0,y1)+m));float il=L>1e-3f?1/(L*L):0,ir=1/(r*r);
    for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float px=x+.5f-x0,py=y+.5f-y0,u=sat((px*dx+py*dy)*il),ex=px-u*dx,ey=py-u*dy,g=(ex*ex+ey*ey)*ir;if(g>5.5f)continue;if(fabsf(Z[y*W+x])<z0*.99f)continue;g=expf(-g)*e;float*o=&I.d[(y*W+x)*3];o[0]+=p.c.x*g;o[1]+=p.c.y*g;o[2]+=p.c.z*g;}}}
static Img down(const Img&a){Img b(a.w/2,a.h/2);par(b.h,[&](int y){for(int x=0;x<b.w;x++)for(int c=0;c<3;c++){float s=0;for(int j=-1;j<3;j++)for(int i=-1;i<3;i++){int X=min(a.w-1,max(0,x*2+i)),Y=min(a.h-1,max(0,y*2+j));float w=((i==0||i==1)?3:1)*((j==0||j==1)?3:1);s+=a.d[(Y*a.w+X)*3+c]*w;}b.d[(y*b.w+x)*3+c]=s/64;}});return b;}
static void blur(Img&a){static const float k[4]={.30f,.225f,.095f,.03f};Img t(a.w,a.h);par(a.h,[&](int y){for(int x=0;x<a.w;x++)for(int c=0;c<3;c++){float s=0;for(int i=-3;i<=3;i++)s+=a.d[(y*a.w+min(a.w-1,max(0,x+i)))*3+c]*k[abs(i)];t.d[(y*a.w+x)*3+c]=s;}});par(a.h,[&](int y){for(int x=0;x<a.w;x++)for(int c=0;c<3;c++){float s=0;for(int i=-3;i<=3;i++)s+=t.d[(min(a.h-1,max(0,y+i))*a.w+x)*3+c]*k[abs(i)];a.d[(y*a.w+x)*3+c]=s;}});}
static void smp(const Img&a,float u,float v,float*o){float x=u*a.w-.5f,y=v*a.h-.5f;x=min(a.w-1.001f,max(0.f,x));y=min(a.h-1.001f,max(0.f,y));int i=x,j=y;float f=x-i,g=y-j;const float*p=&a.d[(j*a.w+i)*3],*q=p+(j+1<a.h?a.w*3:0);int n=i+1<a.w?3:0;for(int c=0;c<3;c++)o[c]=(p[c]*(1-f)+p[c+n]*f)*(1-g)+(q[c]*(1-f)+q[c+n]*f)*g;}
struct Ov{int tx;float x,y,cap,a;v3 c;};
static void ovText(vector<Ov>&O,const string&s,const string&pre,float cx,float y,float cap,float tr,float a,v3 c){float w=0;vector<std::pair<int,float>>g;for(char ch:s){if(ch==' '){w+=.42f*cap;continue;}int t=tid.at(pre+ch);g.push_back({t,w});w+=texd[t].adv*cap+tr*cap;}w-=tr*cap;for(auto&q:g)O.push_back({q.first,cx-w/2+q.second,y,cap,a,c});}
static void post(Img&I,float t,int n,bool sky,vector<unsigned char>&out){int W=I.w,H=I.h;float R=H/1080.f;
  vector<Img>L;L.push_back(down(I));for(int i=1;i<7&&L.back().h>8;i++)L.push_back(down(L.back()));for(auto&l:L)blur(l);
  static const float w[7]={.20f,.19f,.17f,.15f,.13f,.11f,.09f};Img acc=L.back();for(auto&v:acc.d)v*=w[L.size()-1];for(int i=(int)L.size()-2;i>=0;i--){Img u(L[i].w,L[i].h);par(u.h,[&](int y){for(int x=0;x<u.w;x++){float o[3];smp(acc,(x+.5f)/u.w,(y+.5f)/u.h,o);for(int c=0;c<3;c++)u.d[(y*u.w+x)*3+c]=o[c]+L[i].d[(y*u.w+x)*3+c]*w[i];}});acc=std::move(u);}
  Img st=L[1];float dc=powf(.972f,1.f/R);par(st.h,[&](int y){float*p=&st.d[y*st.w*3];for(int x=0;x<st.w*3;x++)p[x]=max(0.f,p[x]-(sky?3.0f:1.6f));for(int c=0;c<3;c++){float v=0;vector<float>f(st.w);for(int x=0;x<st.w;x++){v=v*dc+p[x*3+c]*(1-dc);f[x]=v;}v=0;for(int x=st.w-1;x>=0;x--){v=v*dc+p[x*3+c]*(1-dc);p[x*3+c]=f[x]+v;}}});
  vector<Ov>O;float ut=0;v3 iv={.96f,.93f,.88f};
  for(int i=0;i<3;i++){float a=t-GT[i].t;if(a>.35f&&t<GT[i].te-.12f){float al=sst(.35f,.6f,a)*(1-sst(GT[i].te-.35f,GT[i].te-.15f,t));int tx=tid.at(GT[i].src);O.push_back({tx,64*R,H-46*R,18*R,al*.70f,iv});}}
  if(t>TI-.02f){float a=t-TI;ovText(O,"Claude Opus","T",W*.5f,164*R,66*R,mixf(.26f,.045f,eout((a-.16f)/1.2f)),sst(.16f,.52f,a),{1.f,.97f,.92f});int tx=tid.at("CRED");float cap=18*R;O.push_back({tx,W*.5f-texd[tx].adv*cap/2,H-58*R,cap,sst(.75f,1.25f,a)*.85f,iv});}
  float fl=0;struct{float t,a,d;}h[]={{THIT,1.0f,9},{T0,1.7f,13},{12*B,1.15f,15},{16*B,1.15f,15},{TC,1.45f,12},{TI,.42f,9}};for(auto&q:h)if(t>=q.t-1e-4f)fl+=q.a*expf(-(t-q.t)*q.d);
  float wh=sky?expf(-max(0.f,t-TS)*11.f)*1.25f:sst(11.04f,TS,t)*1.25f;float ex=sky?.95f:1.25f;float fin=.22f+.78f*sst(0,.45f,t);float dash=0;for(float q:{T0,12*B,16*B,TC})dash+=expf(-(t-q)*(t-q)/.018f);float ca=(.0011f+.0040f*dash+.002f*fl);
  out.resize(W*H*3);par(H,[&](int y){for(int x=0;x<W;x++){float u=(x+.5f)/W,v=(y+.5f)/H,cx=u-.5f,cy=v-.5f,r2=cx*cx*1.5f+cy*cy;float q[3],a[3],b[3],bl[3],sk[3];smp(I,u,v,q);float k=ca*(.3f+4*r2);smp(I,u+cx*k*2,v+cy*k*2,a);smp(I,u-cx*k*2,v-cy*k*2,b);smp(acc,u,v,bl);smp(st,u,v,sk);float c[3]={a[0],q[1],b[2]};
      for(int i=0;i<3;i++)c[i]=c[i]*.86f+bl[i]*(sky?.13f:.21f);float sm=(sk[0]+sk[1]+sk[2])*.333f;c[0]+=sm*.13f;c[1]+=sm*.075f;c[2]+=sm*.055f;float vg=1-.62f*sst(.10f,.62f,r2);for(int i=0;i<3;i++)c[i]=(c[i]*ex*vg*(1+3.2f*fl*fl)+fl*bl[i]*1.1f+fl*fl*fl*(i==0?.42f:i==1?.29f:.19f))*fin;c[0]+=wh*1.5f;c[1]+=wh*1.12f;c[2]+=wh*.86f;
      // ACES (Hill fit)
      float A0=.59719f*c[0]+.35458f*c[1]+.04823f*c[2],A1=.07600f*c[0]+.90834f*c[1]+.01566f*c[2],A2=.02840f*c[0]+.13383f*c[1]+.83777f*c[2];auto f=[](float v){v*=1.35f;return(v*(v+.0245786f)-.000090537f)/(v*(.983729f*v+.4329510f)+.238081f);};A0=f(A0);A1=f(A1);A2=f(A2);
      float g[3]={1.60475f*A0-.53108f*A1-.07367f*A2,-.10208f*A0+1.10813f*A1-.00605f*A2,-.00327f*A0-.07276f*A1+1.07602f*A2};u32 hh=hu(x+y*8191+n*131071);
      for(int i=0;i<3;i++){float s=powf(sat(g[i]),1/2.2f);s=s+(i==2?.012f:i==1?.004f:0)*(1-s);out[(y*W+x)*3+i]=0;g[i]=s;}
      for(auto&o:O){auto&d=texd[o.tx];float kk=d.cap/o.cap,tu=(x+.5f-o.x)*kk+d.pad-.5f,tv=(o.y-(y+.5f))*kk+d.pad-.5f;if(tu<0||tv<0||tu>=d.w-1||tv>=d.h-1)continue;int iu=tu,iv_=tv;float fu=tu-iu,fv=tv-iv_;const float*p=&tex[d.off+iv_*d.w+iu];float s=(p[0]*(1-fu)+p[1]*fu)*(1-fv)+(p[d.w]*(1-fu)+p[d.w+1]*fu)*fv;s/=kk;float al=sat(.5f-s)*o.a,shd=sat(1-s/(7*R))*.28f*o.a*(1-al);float cc[3]={o.c.x,o.c.y,o.c.z};for(int i=0;i<3;i++)g[i]=g[i]*(1-shd)*(1-al)+cc[i]*al;}
      float gn=(hf(hh)+hf(hh+7)-1)*.016f;for(int i=0;i<3;i++)out[(y*W+x)*3+i]=(unsigned char)(sat(g[i]+gn)*255+.5f);}});
}
static void frame(float t,int n,int W,int H,int spp,vector<unsigned char>&out){
  static Frame F;memset(&F,0,sizeof F);bool sky=t>=TS;float sh=.5f/FPS;vector<Part>P;F.W=W;F.H=H;F.time=t;F.seed=n;float dash=0;for(float q:{T0,12*B,16*B,TC})dash=max(dash,expf(-(t-q)*(t-q)/.05f));F.spp=max(1,(int)lrintf(sky?spp*.55f:spp*(1+.35f*dash)));
  if(sky)skyFrame(F,t,sh,P);else cityFrame(F,t,sh,P);Scene S;S.tex=tex.data();S.texd=texd.data();S.cell=cell.data();S.n2=n2.data();S.wvx=wvx.data();S.wvz=wvz.data();S.vol=vol.data();
  Img I(W,H);vector<float>Z(W*H);int tw=64,th=24,nx=(W+tw-1)/tw,ny=(H+th-1)/th;par(nx*ny,[&](int k){int x=(k%nx)*tw,y=(k/nx)*th;(sky?render_sky:render_city)(&F,&S,x,y,min(W,x+tw),min(H,y+th),I.d.data(),Z.data());});
  splat(I,Z,camAt(t,sky),camAt(t+sh,sky),P);post(I,t,n,sky,out);
}
#include <chrono>
int main(int c,char**v){if(c<6)return 1;if(system("mkdir -p build out"))return 1;loadAssets();genNoise();genCity();genVol();int W=atoi(v[2]),H=atoi(v[3]),spp=atoi(v[4]);vector<unsigned char>o;
  if(string(v[1])=="stills"){for(int i=5;i<c;i++){float t=atof(v[i]);int n=lrintf(t*FPS);auto a=std::chrono::steady_clock::now();frame(n/(float)FPS,n,W,H,spp,o);double s=std::chrono::duration<double>(std::chrono::steady_clock::now()-a).count();char p[64];snprintf(p,64,"out/s%04d.ppm",n);FILE*f=fopen(p,"wb");fprintf(f,"P6 %d %d 255\n",W,H);fwrite(o.data(),1,o.size(),f);fclose(f);fprintf(stderr,"t=%.2f %.2fs\n",t,s);}}
  else{int a=atoi(v[5]),b=atoi(v[6]);for(int n=a;n<b;n++){frame(n/(float)FPS,n,W,H,spp,o);fwrite(o.data(),1,o.size(),stdout);if(n%20==0)fprintf(stderr,"%d\n",n);}}
}
