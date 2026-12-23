// 光の粒レンダラー: 点を被写界深度・動きぶれ・遮蔽つきでHDRバッファに積む
#pragma once
#include "mathx.h"
#include <atomic>
#include <memory>

struct Img { int w=0,h=0; std::vector<float> d; Img(){} Img(int W,int H):w(W),h(H),d((size_t)W*H*3,0.f){}
  float* px(int x,int y){return &d[((size_t)y*w+x)*3];} const float* px(int x,int y)const{return &d[((size_t)y*w+x)*3];}
  void clear(){std::fill(d.begin(),d.end(),0.f);} };
struct Buf1 { int w=0,h=0; std::vector<float> d; Buf1(){} Buf1(int W,int H,float v=0):w(W),h(H),d((size_t)W*H,v){} float& at(int x,int y){return d[(size_t)y*w+x];} float at(int x,int y)const{return d[(size_t)y*w+x];} };

struct Cam { // 透視カメラ。f は画面高さ=1 としたときの焦点距離
  vec3 o{0,0,0},r{1,0,0},u{0,1,0},w{0,0,1}; float f=1.2f; float focus=1e9f; float aperture=0; // aperture: レンズ半径(ワールド)
  float shiftY=0; // 画面を縦にずらす(あおり)
  static Cam look(vec3 eye,vec3 at,float fovY,float roll=0,vec3 up={0,1,0}){Cam c;c.o=eye;c.w=normalize(at-eye);c.r=normalize(cross(c.w,up));c.u=cross(c.r,c.w);
    if(roll){float k=cosf(roll),s=sinf(roll);vec3 r=c.r*k+c.u*s,u=c.u*k-c.r*s;c.r=r;c.u=u;} c.f=.5f/tanf(fovY*.5f);return c;}
};
inline Cam lerpCam(const Cam&a,const Cam&b,float t){Cam c=a;c.o=mix(a.o,b.o,t);c.w=normalize(mix(a.w,b.w,t));c.u=mix(a.u,b.u,t);c.r=normalize(cross(c.w,c.u));c.u=cross(c.r,c.w);c.f=mix(a.f,b.f,t);c.focus=mix(a.focus,b.focus,t);c.aperture=mix(a.aperture,b.aperture,t);c.shiftY=mix(a.shiftY,b.shiftY,t);return c;}

constexpr int NSUB=8; // シャッター内の分割数

struct Point { vec3 p; float r=0; vec3 c; vec3 pm; bool mid=false; }; // 位置・半径(ワールド)・放射輝度

struct SplatOpt {
  float minPx=.62f;      // 最小半径(px)。これより小さい点は面積比で暗くする
  bool stochastic=true;  // 大きなボケを確率的に散らす(密な点群向け)。falseなら円盤を描く
  float maxDisc=90;      // 円盤の最大半径(px)
  bool occTest=false;    // 遮蔽テストをする
  float occSoft=.02f;    // 奥行き許容(相対)
  float occKeep=0.f;     // 隠れた点を残す割合
  bool streak=false;     // 動きぶれを全サブ時刻に描く(疎な明るい点向け)
  float gain=1;
  float ring=.25f;       // ボケの縁の強さ
  float twinkle=0;
};

struct Renderer {
  size_t drawn=0; // このコマで撒いた点の数
  int W,H; int nt; std::vector<Img> acc; Buf1 z; Cam cam[NSUB]; uint32_t frame=0; Img out;
  Renderer(int w,int h):W(w),H(h),z(w,h,1e30f),out(w,h){ nt=omp_get_max_threads(); for(int i=0;i<nt;i++)acc.emplace_back(w,h);}
  void begin(uint32_t fr){frame=fr;
    #pragma omp parallel for
    for(int i=0;i<nt;i++)acc[i].clear();
    clearZ(); }
  void clearZ(){std::fill(z.d.begin(),z.d.end(),1e30f);}
  bool moving=false; void setCam(const Cam&c){moving=false;for(auto&k:cam)k=c;}
  template<class F> void setCamF(F f,float t,float shutter){moving=true;for(int i=0;i<NSUB;i++)cam[i]=f(t+shutter*((i+.5f)/NSUB-.5f));camMid=f(t);} Cam camMid; const Cam&mid()const{return moving?camMid:cam[NSUB/2];}

  bool project(const Cam&c,vec3 p,float&x,float&y,float&zv)const{ vec3 d=p-c.o; zv=dot(d,c.w); if(zv<1e-4f)return false; float k=c.f*H/zv; x=W*.5f+dot(d,c.r)*k; y=H*.5f-(dot(d,c.u)*k)+c.shiftY*H; return true; }

  // --- 遮蔽用の奥行き ---
  inline void zmin(int x,int y,float v){ std::atomic_ref<float> a(z.at(x,y)); float o=a.load(std::memory_order_relaxed); while(v<o && !a.compare_exchange_weak(o,v,std::memory_order_relaxed)); }
  template<class G> void depth(size_t N,G gen,int pad=1){ // gen(i,sub)->vec3
    #pragma omp parallel for schedule(dynamic,16384)
    for(size_t i=0;i<N;i++){ int s=NSUB/2; Point q; if(!gen(i,s,q))continue; float x,y,zv; if(!project(mid(),q.p,x,y,zv))continue; int X=(int)floorf(x),Y=(int)floorf(y);
      for(int j=-pad;j<=pad;j++)for(int k=-pad;k<=pad;k++){int a=X+k,b=Y+j; if(a>=0&&b>=0&&a<W&&b<H)zmin(a,b,zv);} } }

  // 三角形を奥行きに焼く(遠近を正しく補間)。wy: 各頂点の水面からの高さ。水面より下は捨てる
  void depthTri(const vec3 p[3],const float wy[3]){ float x[3],y[3],z[3]; for(int i=0;i<3;i++)if(!project(mid(),p[i],x[i],y[i],z[i])||z[i]<.02f)return; float A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(A)<1e-7f)return; float iA=1/A; int x0=std::max(0,(int)floorf(std::min({x[0],x[1],x[2]})-.5f)),x1=std::min(W-1,(int)ceilf(std::max({x[0],x[1],x[2]}))),y0=std::max(0,(int)floorf(std::min({y[0],y[1],y[2]})-.5f)),y1=std::min(H-1,(int)ceilf(std::max({y[0],y[1],y[2]})));
    for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){ float px=i+.5f,py=j+.5f; float w1=((px-x[0])*(y[2]-y[0])-(x[2]-x[0])*(py-y[0]))*iA,w2=((x[1]-x[0])*(py-y[0])-(px-x[0])*(y[1]-y[0]))*iA,w0=1-w1-w2; if(w0<-1e-3f||w1<-1e-3f||w2<-1e-3f)continue; float iz=w0/z[0]+w1/z[1]+w2/z[2],zz=1/iz; if((w0*wy[0]/z[0]+w1*wy[1]/z[1]+w2*wy[2]/z[2])*zz<0)continue; zmin(i,j,zz); } }
  static inline void add(float*q,vec3 c,float w){q[0]+=c.x*w;q[1]+=c.y*w;q[2]+=c.z*w;}
  inline void small(Img&A,float x,float y,vec3 c,float R){ // 小さなガウス
    x-=.5f;y-=.5f; int X=(int)floorf(x),Y=(int)floorf(y); float fx=x-X,fy=y-Y;
    if(R<.75f){ float wx[2]={1-fx,fx},wy[2]={1-fy,fy}; for(int j=0;j<2;j++){int b=Y+j;if(b<0||b>=H)continue;for(int i=0;i<2;i++){int a=X+i;if(a<0||a>=W)continue;add(A.px(a,b),c,wx[i]*wy[j]);}} return; }
    int n=(int)ceilf(R*1.8f); if(n>6)n=6; float k=-1.f/(R*R*.72f); float wx[16],wy[16],sx=0,sy=0; int m=2*n+2;
    for(int i=0;i<m;i++){float dx=i-n-fx,dy=i-n-fy;wx[i]=expf(dx*dx*k);wy[i]=expf(dy*dy*k);sx+=wx[i];sy+=wy[i];}
    int i0=std::max(0,n-X),i1=std::min(m,W-X+n),j0=std::max(0,n-Y),j1=std::min(m,H-Y+n); if(i0>=i1||j0>=j1)return;
    float inv=1.f/(sx*sy); for(int j=j0;j<j1;j++){float*q=A.px(X-n+i0,Y-n+j);float wj=wy[j]*inv;for(int i=i0;i<i1;i++,q+=3)add(q,c,wx[i]*wj);} }
  inline void disc(Img&A,float x,float y,vec3 c,float R,float ring){ // ボケの円盤
    int x0=std::max(0,(int)floorf(x-R-1)),x1=std::min(W-1,(int)ceilf(x+R+1)),y0=std::max(0,(int)floorf(y-R-1)),y1=std::min(H-1,(int)ceilf(y+R+1)); if(x0>x1||y0>y1)return;
    float inv=1.f/(PI*R*R*(1+ring*.5f)),iR=1/R; for(int j=y0;j<=y1;j++){float*q=A.px(x0,j);float dy=j+.5f-y;for(int i=x0;i<=x1;i++,q+=3){float dx=i+.5f-x;float d=sqrtf(dx*dx+dy*dy);float e=clampf(R-d+.5f);if(e>0){float t=d*iR;add(q,c,inv*e*(1+ring*t*t*t*t*1.5f));}}} }

  template<class G> void draw(size_t N,G gen,const SplatOpt&o){ drawn+=N;
    const float fH=H, minPx=o.minPx;
    #pragma omp parallel
    { Img&A=acc[omp_get_thread_num()];
      #pragma omp for schedule(dynamic,8192)
      for(size_t i=0;i<N;i++){
        uint32_t h=hashu((uint32_t)i*2654435761u+frame*7919u);
        int s0=o.streak?0:(h&(NSUB-1)), s1=o.streak?NSUB-1:s0; float gs=o.streak?1.f/NSUB:1.f;
        for(int s=s0;s<=s1;s++){
          Point q; if(!gen(i,s,q))continue; const Cam&C=cam[s]; float x,y,zv; if(!project(C,q.p,x,y,zv))continue;
          float k=C.f*fH/zv; float rho=q.r*k; float coc=C.aperture>0?C.aperture*fabsf(zv-C.focus)/C.focus*k:0.f;
          float ext=coc+rho*2+8; if(x<-ext||y<-ext||x>W+ext||y>H+ext)continue;
          float g=o.gain*gs*PI*rho*rho; // 面積(px²)×輝度
          if(o.occTest){ float tx=x,ty=y,tz=zv; if((moving||q.mid)&&!project(mid(),q.mid?q.pm:q.p,tx,ty,tz))continue; int X=(int)tx,Y=(int)ty; if(X>=0&&Y>=0&&X<W&&Y<H){float zz=z.at(X,Y); if(tz>zz*(1+o.occSoft)){ float v=o.occKeep; if(v<=0)continue; g*=v; }} }
          vec3 c=q.c*g; if(c.x+c.y+c.z<1e-9f)continue;
          if(coc>1.0f){ if(o.stochastic){ float a=TAU*hashf(h+1+s*31),r=coc*sqrtf(hashf(h+2+s*57)); x+=cosf(a)*r;y+=sinf(a)*r; small(A,x,y,c,std::max(minPx,rho)); }
            else { float R=std::min(o.maxDisc*fH/1080.f,sqrtf(coc*coc+rho*rho)); if(R<2.2f)small(A,x,y,c,R*.8f); else disc(A,x,y,c,R,o.ring);} }
          else { float R=std::max(minPx,sqrtf(rho*rho+coc*coc*.5f)); if(R<3.4f)small(A,x,y,c,R); else disc(A,x,y,c,std::min(R*1.15f,o.maxDisc*4),0); }
        } } } }
  Img& resolve(){ size_t n=out.d.size(); 
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++){float*o=out.px(0,y);std::memset(o,0,sizeof(float)*W*3);for(int t=0;t<nt;t++){const float*a=acc[t].px(0,y);for(int i=0;i<W*3;i++)o[i]+=a[i];}} (void)n; return out; }
};
