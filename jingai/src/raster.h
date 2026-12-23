// 前景(島・草・木・人)用の小さなラスタライザ。SS倍で描いて縮小し、覆い率つきの層にする
#pragma once
#include "render.h"
struct Cap { float x0,y0,z0,r0,x1,y1,z1,r1; vec3 c0,c1,e; float side; }; // 先細りの丸棒。e: 縁の光, side: 光の来る側(-1..1)
struct Tri { float x[3],y[3],z[3]; vec3 c[3]; };
struct RLayer { int W,H,S,SW,SH; std::vector<float> z,rgb,a; std::vector<Cap> caps; std::vector<Tri> tris; Cam C; float mir=1; 
  RLayer(int w,int h,int s):W(w),H(h),S(s),SW(w*s),SH(h*s),z((size_t)SW*SH),rgb((size_t)SW*SH*3),a((size_t)SW*SH){}
  void begin(const Cam&c,float mirror=1){C=c;mir=mirror;caps.clear();tris.clear();
    #pragma omp parallel for
    for(int y=0;y<SH;y++){std::fill_n(&z[(size_t)y*SW],SW,1e30f);std::fill_n(&rgb[(size_t)y*SW*3],SW*3,0.f);std::fill_n(&a[(size_t)y*SW],SW,0.f);} }
  bool proj(vec3 p,float&x,float&y,float&zv,float&k)const{p.y*=mir;vec3 d=p-C.o;zv=dot(d,C.w);if(zv<.05f)return false;k=C.f*SH/zv;x=SW*.5f+dot(d,C.r)*k;y=SH*.5f-dot(d,C.u)*k+C.shiftY*SH;return true;}
  bool mkCap(vec3 p0,float r0,vec3 p1,float r1,vec3 c0,vec3 c1,vec3 e,float side,Cap&q)const{float k0,k1;if(!proj(p0,q.x0,q.y0,q.z0,k0)||!proj(p1,q.x1,q.y1,q.z1,k1))return false;q.r0=r0*k0;q.r1=r1*k1;float R=std::max(q.r0,q.r1)+1;if(std::max(q.x0,q.x1)<-R||std::min(q.x0,q.x1)>SW+R||std::max(q.y0,q.y1)<-R||std::min(q.y0,q.y1)>SH+R)return false;q.c0=c0;q.c1=c1;q.e=e;q.side=side;
    float m=.45f; if(q.r0<m){float f=q.r0/m; (void)f; q.r0=m;} if(q.r1<m)q.r1=m; return true;}
  bool mkTri(const vec3 p[3],const vec3 c[3],Tri&t)const{float k;for(int i=0;i<3;i++){if(!proj(p[i],t.x[i],t.y[i],t.z[i],k))return false;t.c[i]=c[i];}float a=std::max({t.x[0],t.x[1],t.x[2]}),b=std::min({t.x[0],t.x[1],t.x[2]}),d=std::max({t.y[0],t.y[1],t.y[2]}),e=std::min({t.y[0],t.y[1],t.y[2]});return a>=0&&b<=SW&&d>=0&&e<=SH;}
  template<class F> void genCaps(size_t n,F f){ int nt=omp_get_max_threads(); std::vector<std::vector<Cap>> v(nt);
    #pragma omp parallel for schedule(dynamic,1024)
    for(size_t i=0;i<n;i++)f(i,v[omp_get_thread_num()]);
    for(auto&q:v)caps.insert(caps.end(),q.begin(),q.end()); }
  void flush(){ const int TH=32; int nb=(SH+TH-1)/TH; std::vector<std::vector<int>> bc(nb),bt(nb);
    for(size_t i=0;i<caps.size();i++){const Cap&q=caps[i];float R=std::max(q.r0,q.r1)+1;int a0=std::clamp((int)((std::min(q.y0,q.y1)-R)/TH),0,nb-1),a1=std::clamp((int)((std::max(q.y0,q.y1)+R)/TH),0,nb-1);for(int b=a0;b<=a1;b++)bc[b].push_back(i);}
    for(size_t i=0;i<tris.size();i++){const Tri&t=tris[i];int a0=std::clamp((int)(std::min({t.y[0],t.y[1],t.y[2]})/TH),0,nb-1),a1=std::clamp((int)(std::max({t.y[0],t.y[1],t.y[2]})/TH),0,nb-1);for(int b=a0;b<=a1;b++)bt[b].push_back(i);}
    #pragma omp parallel for schedule(dynamic,1)
    for(int b=0;b<nb;b++){ int Y0=b*TH,Y1=std::min(SH,Y0+TH);
      for(int i:bt[b]){const Tri&t=tris[i];float A=(t.x[1]-t.x[0])*(t.y[2]-t.y[0])-(t.x[2]-t.x[0])*(t.y[1]-t.y[0]);if(fabsf(A)<1e-6f)continue;float iA=1/A;int y0=std::max(Y0,(int)floorf(std::min({t.y[0],t.y[1],t.y[2]}))),y1=std::min(Y1-1,(int)ceilf(std::max({t.y[0],t.y[1],t.y[2]})));int x0=std::max(0,(int)floorf(std::min({t.x[0],t.x[1],t.x[2]}))),x1=std::min(SW-1,(int)ceilf(std::max({t.x[0],t.x[1],t.x[2]})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float w1=((px-t.x[0])*(t.y[2]-t.y[0])-(t.x[2]-t.x[0])*(py-t.y[0]))*iA,w2=((t.x[1]-t.x[0])*(py-t.y[0])-(px-t.x[0])*(t.y[1]-t.y[0]))*iA,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;float zz=w0*t.z[0]+w1*t.z[1]+w2*t.z[2];size_t k=(size_t)y*SW+x;if(zz<z[k]){z[k]=zz;a[k]=1;vec3 c=t.c[0]*w0+t.c[1]*w1+t.c[2]*w2;rgb[k*3]=c.x;rgb[k*3+1]=c.y;rgb[k*3+2]=c.z;}}}
      for(int i:bc[b]){const Cap&q=caps[i];float R=std::max(q.r0,q.r1)+.5f;int y0=std::max(Y0,(int)floorf(std::min(q.y0,q.y1)-R)),y1=std::min(Y1-1,(int)ceilf(std::max(q.y0,q.y1)+R)),x0=std::max(0,(int)floorf(std::min(q.x0,q.x1)-R)),x1=std::min(SW-1,(int)ceilf(std::max(q.x0,q.x1)+R));float bx=q.x1-q.x0,by=q.y1-q.y0,bb=bx*bx+by*by+1e-6f,il=1/sqrtf(bb);
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f-q.x0,py=y+.5f-q.y0;float h=clampf((px*bx+py*by)/bb);float dx=px-bx*h,dy=py-by*h;float r=mix(q.r0,q.r1,h);float d2=dx*dx+dy*dy;if(d2>r*r)continue;float zz=mix(q.z0,q.z1,h);size_t k=(size_t)y*SW+x;if(zz>=z[k])continue;z[k]=zz;a[k]=1;float s=sqrtf(d2)/r;float sg=(dx*by-dy*bx)*il*-1/r;float ed=s*s*s*clampf(.35f+.65f*sg*q.side*(bx*0+1));vec3 c=mix(q.c0,q.c1,h)*(1-.35f*s*s)+q.e*ed;rgb[k*3]=c.x;rgb[k*3+1]=c.y;rgb[k*3+2]=c.z;}} } }
  void resolve(Img&o,Buf1&al,Buf1*zo=nullptr){ float n=1.f/(S*S);
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float r=0,g=0,b=0,A=0,zm=1e30f;for(int j=0;j<S;j++)for(int i=0;i<S;i++){size_t k=(size_t)(y*S+j)*SW+x*S+i;r+=rgb[k*3];g+=rgb[k*3+1];b+=rgb[k*3+2];A+=a[k];zm=std::min(zm,z[k]);}float*q=o.px(x,y);q[0]=r*n;q[1]=g*n;q[2]=b*n;al.at(x,y)=A*n;if(zo)zo->at(x,y)=A*n>.5f?zm:1e30f;} }
};
