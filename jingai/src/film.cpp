// 使い方: film 素材フォルダ 幅 高さ 出力の型(%05d.ppm か - ) 開始 終了 間隔
#include "shots_world.h"
int main(int c,char**v){ std::string bd=v[1]; int W=atoi(v[2]),H=atoi(v[3]); const char*out=v[4]; int f0=atoi(v[5]),f1=atoi(v[6]),st=c>7?atoi(v[7]):1; double t0=omp_get_wtime(); Ctx X(bd,W,H); if(!X.load()){fprintf(stderr,"素材がありません\n");return 1;} Stage S(X); fprintf(stderr,"load %.1fs\n",omp_get_wtime()-t0); std::vector<uint16_t> o;
  for(int f=f0;f<f1;f+=st){ t0=omp_get_wtime(); Grade g; Img im;
    if(f<FB(10))im=S.s04(f,g); else if(f<FB(14))im=S.s05(f,g); else if(f<FB(16,2.8f))im=S.s06(f,g); else if(f<FB(17)+56)im=S.s07b(f,g); else im=S.s07c(f,g);
    finish(im,g,f,o); if(!strcmp(out,"-"))fwrite(o.data(),2,o.size(),stdout); else {char fn[512];snprintf(fn,512,out,f);writePPM(fn,o,W,H);} fprintf(stderr,"f%d %.2fs\n",f,omp_get_wtime()-t0); } }
