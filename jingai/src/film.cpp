// 使い方: [GRAIN=粒状感の倍率] film 素材フォルダ 幅 高さ 出力の型(%05d.ppm か - =16bit RGBを標準出力へ) 開始 終了 [間隔]   または  ... list コマ,コマ,...
#include "shots_pad.h"
#include "shots_eye.h"
#include "shots_title.h"
struct Shot { float a,x; std::function<Img(int,Grade&)> fn; }; // a: 始まり, x: 前の場面との溶け込みの長さ
inline Grade mixG(const Grade&a,const Grade&b,float t){ Grade g; g.exposure=1; auto m=[&](float Grade::*q){g.*q=mix(a.*q,b.*q,t);}; for(auto q:{&Grade::bloom,&Grade::bloomWide,&Grade::streak,&Grade::vignette,&Grade::grain,&Grade::sat,&Grade::contrast,&Grade::fade,&Grade::ca})m(q); return g; }
int main(int c,char**v){ std::string bd=v[1]; int W=atoi(v[2]),H=atoi(v[3]); const char*out=v[4]; std::vector<int> fr; if(!strcmp(v[5],"list")){ for(char*p=strtok(v[6],",");p;p=strtok(nullptr,","))fr.push_back(atoi(p)); } else for(int f=atoi(v[5]);f<atoi(v[6]);f+=(c>7?atoi(v[7]):1))fr.push_back(f);
  double t0=omp_get_wtime(); const float GR=getenv("GRAIN")?atof(getenv("GRAIN")):1.f; Ctx X(bd,W,H); if(!X.load()){fprintf(stderr,"素材がありません\n");return 1;} Stage S(X); PadStage Q(X); EyeStage E(X); TitleStage T(X); fprintf(stderr,"load %.1fs\n",omp_get_wtime()-t0); std::vector<uint16_t> o;
  #define SH(obj,name) [&](int f,Grade&g){return obj.name(f,g);}
  std::vector<Shot> sh={ {0,0,SH(E,s01)},{FB(4)+4,44,SH(E,s02)},{FB(5,3),0,SH(E,s03)},{FB(8)-2,20,SH(S,s04)},{FB(10),0,SH(S,s05)},{FB(14),0,SH(S,s06)},{FB(16,2.8f),0,SH(S,s07b)},{FB(17)+56,0,SH(S,s07c)},{FB(19),34,SH(S,s08)},{FB(28),30,SH(S,s09)},{FB(32),26,SH(Q,s10)},{FB(34),0,SH(Q,s11)},{FB(37),0,SH(Q,s12)},{FB(42,2.2f),40,SH(S,s13)},{FB(44),40,SH(T,s14)} };
  for(int f:fr){ t0=omp_get_wtime(); int i=0; while(i+1<(int)sh.size()&&f>=sh[i+1].a-sh[i+1].x*.5f)i++; Grade g; Img im=sh[i].fn(f,g); if(sh[i].x>0&&f<sh[i].a+sh[i].x*.5f){ Grade g0; Img a=sh[i-1].fn(f,g0); float u=smooth(0,1,(f+.5f-(sh[i].a-sh[i].x*.5f))/sh[i].x); const float ka=g0.exposure*(1-u),kb=g.exposure*u; 
      #pragma omp parallel for
      for(int y=0;y<H;y++){ float*q=im.px(0,y); const float*p=a.px(0,y); for(int k=0;k<W*3;k++)q[k]=q[k]*kb+p[k]*ka; } g=mixG(g0,g,u); }
    // 二つめの文字: 金色の全身が静まるところから、夜の島へまたがって
    { float A=FB(41,2.4f),D=FB(43)+2; float a=bump(f,A+16,A+40,D-26,D); if(f>A&&f<D){ 
        #pragma omp parallel for
        for(int y=0;y<H;y++){ float vv=((y+.5f)/H-.5f); float*q=im.px(0,y); for(int x=0;x<W;x++){ float uu=((x+.5f)/W-.5f)*W/H; float k=1-.50f*a*expf(-(uu*uu*2.2f+vv*vv*40.f)); q[x*3]*=k;q[x*3+1]*=k;q[x*3+2]*=k; } } text(im,X.t2,vec3(1.02f,.95f,.84f)*(1.f/g.exposure),a); } }
    g.grain*=GR; finish(im,g,f,o); if(!strcmp(out,"-")){ for(auto&q:o)q=(uint16_t)(q<<6); fwrite(o.data(),2,o.size(),stdout); } else {char fn[512];snprintf(fn,512,out,f);writePPM(fn,o,W,H);} fprintf(stderr,"f%d %.2fs %.1fM点\n",f,omp_get_wtime()-t0,X.R.drawn*1e-6); X.R.drawn=0; } }
