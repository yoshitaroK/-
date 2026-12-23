// 数式の彫刻(SDF)から、表面の点群を作る
#pragma once
#include "mathx.h"
struct Cloud { std::vector<vec3> p,n; std::vector<float> a,b; // a: 線からの位相(0=線の上) b: 線に沿う座標
  size_t size()const{return p.size();} };
template<class S> vec3 gradS(const S&s,vec3 p,float e=1e-3f){ return normalize(vec3(s(p+vec3(e,0,0))-s(p-vec3(e,0,0)),s(p+vec3(0,e,0))-s(p-vec3(0,e,0)),s(p+vec3(0,0,e))-s(p-vec3(0,0,e)))); }
// 表面に一様な点を撒く
template<class S,class K> Cloud sampleSurface(const S&sdf,vec3 lo,vec3 hi,size_t N,K keep,uint64_t seed=1,float shell=.02f){
  Cloud c; int nt=omp_get_max_threads(); std::vector<Cloud> part(nt); size_t per=N/nt+1;
  #pragma omp parallel num_threads(nt)
  { int id=omp_get_thread_num(); Rng r(seed*977+id); Cloud&q=part[id]; q.p.reserve(per);q.n.reserve(per); size_t tries=0;
    while(q.p.size()<per && tries<per*4000){ // まず粗い区画で当たりをつける
      vec3 cc{r.f(lo.x,hi.x),r.f(lo.y,hi.y),r.f(lo.z,hi.z)}; tries++; float d=sdf(cc); float R=.10f; if(fabsf(d)>R*1.8f)continue;
      for(int k=0;k<24&&q.p.size()<per;k++){ vec3 p=cc+vec3(r.f(-R,R),r.f(-R,R),r.f(-R,R)); float e=sdf(p); if(fabsf(e)>shell)continue; vec3 g=gradS(sdf,p); p-=g*e; e=sdf(p); if(fabsf(e)>1e-4f){g=gradS(sdf,p);p-=g*e;} if(!keep(p))continue; q.p.push_back(p); q.n.push_back(gradS(sdf,p)); } } }
  for(auto&q:part){c.p.insert(c.p.end(),q.p.begin(),q.p.end());c.n.insert(c.n.end(),q.n.begin(),q.n.end());} return c; }
// 点を、場 phi の等高線へ寄せる(指紋のような線)。frac の割合だけ線に乗せる
template<class S,class F,class M> void snapLines(Cloud&c,const S&sdf,F phi,float frac,float jitter,uint64_t seed,M mask){
  size_t N=c.size(); c.a.assign(N,.5f); c.b.assign(N,0);
  #pragma omp parallel for schedule(dynamic,4096)
  for(size_t i=0;i<N;i++){ Rng r(seed*131071+i); if(r.f()>frac*mask(c.p[i]))continue; vec3 p=c.p[i],n=c.n[i]; float f=phi(p); float target=floorf(f)+.5f+jitter*r.gauss()*.5f; bool ok=true;
    for(int k=0;k<4;k++){ f=phi(p); float e=2e-3f; vec3 g((phi(p+vec3(e,0,0))-f)/e,(phi(p+vec3(0,e,0))-f)/e,(phi(p+vec3(0,0,e))-f)/e); g=g-n*dot(g,n); float g2=dot(g,g); if(g2<1e-4f){ok=false;break;} vec3 st=g*((target-f)/g2); float L=length(st); if(L>.06f)st*=.06f/L; p+=st; float d=sdf(p); n=gradS(sdf,p); p-=n*d; }
    if(ok&&fabsf(phi(p)-target)<.08f){ c.p[i]=p;c.n[i]=n;c.a[i]=0; } } }
inline bool saveCloud(const std::string&fn,const Cloud&c){FILE*f=fopen(fn.c_str(),"wb");if(!f)return false;uint64_t n=c.size();fwrite(&n,8,1,f);fwrite(c.p.data(),12,n,f);fwrite(c.n.data(),12,n,f);uint64_t m=c.a.size();fwrite(&m,8,1,f);fwrite(c.a.data(),4,m,f);fwrite(c.b.data(),4,m,f);fclose(f);return true;}
inline bool loadCloud(const std::string&fn,Cloud&c){FILE*f=fopen(fn.c_str(),"rb");if(!f)return false;uint64_t n=0,m=0;bool ok=fread(&n,8,1,f)==1;c.p.resize(n);c.n.resize(n);ok&=fread(c.p.data(),12,n,f)==n;ok&=fread(c.n.data(),12,n,f)==n;ok&=fread(&m,8,1,f)==1;c.a.resize(m);c.b.resize(m);ok&=fread(c.a.data(),4,m,f)==m;ok&=fread(c.b.data(),4,m,f)==m;fclose(f);return ok;}

// 造形データの保存と読み込み
struct Arc { FILE*f; bool rd,ok=true; Arc(const std::string&fn,bool read):rd(read){f=fopen(fn.c_str(),read?"rb":"wb");ok=f!=nullptr;} ~Arc(){if(f)fclose(f);}
  template<class T> Arc& operator&(std::vector<T>&v){ if(!ok)return *this; uint64_t n=v.size(); if(rd){ok=fread(&n,8,1,f)==1;if(!ok||n>4000000000ull/sizeof(T)){ok=false;return *this;}v.resize(n);ok=n==0||fread(v.data(),sizeof(T),n,f)==n;}else{fwrite(&n,8,1,f);if(n)fwrite(v.data(),sizeof(T),n,f);} return *this; }
  template<class T> Arc& pod(T&x){ if(ok){ if(rd)ok=fread(&x,sizeof(T),1,f)==1; else fwrite(&x,sizeof(T),1,f);} return *this; } };
