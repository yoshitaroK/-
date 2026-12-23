// 手: 骨格つきメッシュをポーズさせ、点群として扱う。正準座標は 手首=原点, 中指先=(0,1,0), 手のひら=+Z, 親指=+X
#pragma once
#include "sculpt.h"
struct HandPose { float flex[5][3]={}; float spread[5]={}; float twist=0; // [親,人,中,薬,小][付け根,中,先]
  static HandPose make(std::initializer_list<float> v){HandPose h;auto it=v.begin();for(int f=0;f<5;f++){for(int k=0;k<3;k++)h.flex[f][k]=*it++;h.spread[f]=*it++;}return h;} };
inline HandPose mixPose(const HandPose&a,const HandPose&b,float t){HandPose r;for(int f=0;f<5;f++){for(int k=0;k<3;k++)r.flex[f][k]=mix(a.flex[f][k],b.flex[f][k],t);r.spread[f]=mix(a.spread[f],b.spread[f],t);}return r;}
struct HandMesh { int nv=0,nf=0; std::vector<vec3> v; std::vector<int> ji; std::vector<float> jw; std::vector<int> f; vec3 T[25]; vec3 A[25][3];
  bool load(const std::string&fn){FILE*g=fopen(fn.c_str(),"rb");if(!g)return false;int h[3];bool ok=fread(h,4,3,g)==3;nv=h[0];nf=h[1];v.resize(nv);ji.resize(nv*4);jw.resize(nv*4);f.resize(nf*3);ok&=fread(v.data(),12,nv,g)==(size_t)nv;ok&=fread(ji.data(),4,nv*4,g)==(size_t)nv*4;ok&=fread(jw.data(),4,nv*4,g)==(size_t)nv*4;ok&=fread(f.data(),4,nf*3,g)==(size_t)nf*3;ok&=fread(T,12,25,g)==25;ok&=fread(A,12,75,g)==75;fclose(g);return ok;}
  void pose(const HandPose&h,std::vector<vec3>&out,vec3*jout=nullptr)const{ // 骨ごとの変換を作り、線形ブレンドで変形
    xform M[25]; for(int fi=0;fi<5;fi++){ int b=fi==0?1:5*fi; int n=fi==0?4:5; xform P; for(int k=0;k<n;k++){ int j=b+k; mat3 R; int seg=fi==0?k:k-1; if(seg>=0&&seg<3){ R=rotAxis(A[j][0],-h.flex[fi][seg]); if((fi==0&&k==0)||(fi>0&&k==1)) R=rotAxis(A[j][1],h.spread[fi])*R; }
          xform L; L.R=R; L.t=T[j]-R*T[j]; P=P*L; M[j]=P; if(jout)jout[j]=P(T[j]); } } if(jout)jout[0]=T[0];
    out.resize(nv); 
    for(int i=0;i<nv;i++){vec3 q(0);for(int k=0;k<4;k++){float w=jw[i*4+k];if(w>0)q+=M[ji[i*4+k]](v[i])*w;}out[i]=q;} }
  void normals(const std::vector<vec3>&p,std::vector<vec3>&n)const{ n.assign(nv,vec3(0)); for(int i=0;i<nf;i++){int a=f[i*3],b=f[i*3+1],c=f[i*3+2];vec3 g=cross(p[b]-p[a],p[c]-p[a]);n[a]+=g;n[b]+=g;n[c]+=g;} for(auto&q:n)q=normalize(q);} };
struct HandPts { std::vector<int> tri; std::vector<vec2> uv; std::vector<float> phi; std::vector<uint8_t> line; size_t size()const{return tri.size();} vec3 pad[5]; };
// 指紋の場: 五本の指先の腹から広がる輪。人差し指は渦(らせん)
inline float handPhi(const vec3 pad[5],vec3 p,float freq){ float d=1e9; for(int i=0;i<5;i++){ vec3 q=p-pad[i]; float e=sqrtf(q.x*q.x*1.25f+q.y*q.y*.92f+q.z*q.z); d=i?smin(d,e,.10f):e; }
  d+=.012f*noise3(p*7.f)+.004f*noise3(p*19.f); vec3 q=p-pad[1]; return d*freq+atan2f(q.x*1.1f,q.y)/TAU; }
struct SurfPt { int tri=0; vec2 uv{0,0}; };
inline SurfPt closest(const HandMesh&m,vec3 c){ SurfPt b; float bd=1e9; for(int i=0;i<m.nf;i++){vec3 A=m.v[m.f[i*3]],B=m.v[m.f[i*3+1]],C=m.v[m.f[i*3+2]];if(length((A+B+C)*(1.f/3)-c)>.14f)continue;for(int a=0;a<=24;a++)for(int e=0;a+e<=24;e++){float u=a/24.f,v=e/24.f;vec3 q=A*(1-u-v)+B*u+C*v;float d=length(q-c);if(d<bd){bd=d;b={i,{u,v}};}}} return b; }
inline vec3 onMesh(const HandMesh&m,const std::vector<vec3>&p,SurfPt s){const int*t=&m.f[s.tri*3];return p[t[0]]*(1-s.uv.x-s.uv.y)+p[t[1]]*s.uv.x+p[t[2]]*s.uv.y;}
inline HandPts sampleHand(const HandMesh&m,size_t N,float freq,float frac,uint64_t seed=3){
  HandPts h; std::vector<float> cdf(m.nf); float s=0; for(int i=0;i<m.nf;i++){vec3 a=m.v[m.f[i*3]],b=m.v[m.f[i*3+1]],c=m.v[m.f[i*3+2]];s+=length(cross(b-a,c-a))*.5f;cdf[i]=s;}
  const int tip[5]={4,9,14,19,24},dis[5]={3,8,13,18,23}; for(int i=0;i<5;i++){ vec3 t=m.T[tip[i]],d=m.T[dis[i]]; vec3 ax=normalize(t-d),palm=normalize(-m.A[dis[i]][1]); h.pad[i]=mix(d,t,.62f)+palm*(i==4?.040f:.048f); (void)ax; h.pad[i]=onMesh(m,m.v,closest(m,h.pad[i])); }
  h.tri.resize(N);h.uv.resize(N);h.phi.resize(N);h.line.resize(N);
  #pragma omp parallel for schedule(dynamic,2048)
  for(size_t i=0;i<N;i++){ Rng r(seed*7919+i); bool want=r.f()<frac; for(int tr=0;tr<200;tr++){ int k=(int)(std::lower_bound(cdf.begin(),cdf.end(),r.f()*s)-cdf.begin()); k=std::min(k,m.nf-1); float u=r.f(),v=r.f(); if(u+v>1){u=1-u;v=1-v;} vec3 p=m.v[m.f[k*3]]*(1-u-v)+m.v[m.f[k*3+1]]*u+m.v[m.f[k*3+2]]*v; float ph=handPhi(h.pad,p,freq);
      if(want){ float e=fabsf(fractf(ph)-.5f); if(e>.085f&&tr<199)continue; } h.tri[i]=k;h.uv[i]={u,v};h.phi[i]=ph;h.line[i]=want; break; } }
  return h; }
// ポーズ済みの頂点から点の位置と法線を得る
struct PosedHand { const HandMesh*m=nullptr; std::vector<vec3> p,n; void set(const HandMesh&M,const HandPose&h){m=&M;M.pose(h,p);M.normals(p,n);} 
  inline void at(const HandPts&h,size_t i,vec3&P,vec3&N)const{const int*t=&m->f[h.tri[i]*3];vec2 u=h.uv[i];float w=1-u.x-u.y;P=p[t[0]]*w+p[t[1]]*u.x+p[t[2]]*u.y;N=normalize(n[t[0]]*w+n[t[1]]*u.x+n[t[2]]*u.y);} };
namespace poses {
  // 親指, 人差し指, 中指, 薬指, 小指  {付け根, 中, 先, 開き}
  inline HandPose open(){return HandPose::make({-.10f,.10f,.10f,.10f, .02f,.06f,.04f,.10f, .06f,.08f,.05f,.0f, .12f,.12f,.08f,-.07f, .16f,.16f,.10f,-.16f});}
  inline HandPose grace(){return HandPose::make({.25f,.20f,.15f,.0f, .10f,.20f,.12f,.05f, .36f,.38f,.22f,.0f, .50f,.46f,.28f,-.02f, .28f,.34f,.20f,-.10f});}
  inline HandPose bud(){return HandPose::make({.55f,.55f,.45f,-.15f, 1.05f,1.25f,.75f,.0f, 1.12f,1.30f,.8f,.0f, 1.16f,1.30f,.8f,.0f, 1.18f,1.25f,.8f,.02f});}
  inline HandPose point(){return HandPose::make({.30f,.35f,.30f,.0f, .06f,.10f,.05f,.0f, .55f,.62f,.36f,.0f, .74f,.80f,.45f,.0f, .82f,.86f,.45f,-.02f});}
  inline HandPose cup(){return HandPose::make({.35f,.25f,.25f,.25f, .32f,.36f,.22f,.04f, .34f,.38f,.24f,.0f, .36f,.40f,.26f,-.03f, .40f,.42f,.28f,-.08f});}
}
