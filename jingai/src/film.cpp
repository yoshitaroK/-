// 使い方: film 素材フォルダ 幅 高さ 出力の型(%05d.ppm か - ) 開始 終了 [間隔]   または  ... list コマ,コマ,...
#include "shots_world.h"
int main(int c,char**v){ std::string bd=v[1]; int W=atoi(v[2]),H=atoi(v[3]); const char*out=v[4]; std::vector<int> fr; if(!strcmp(v[5],"list")){ for(char*p=strtok(v[6],",");p;p=strtok(nullptr,","))fr.push_back(atoi(p)); } else for(int f=atoi(v[5]);f<atoi(v[6]);f+=(c>7?atoi(v[7]):1))fr.push_back(f);
  double t0=omp_get_wtime(); Ctx X(bd,W,H); if(!X.load()){fprintf(stderr,"素材がありません\n");return 1;} Stage S(X); fprintf(stderr,"load %.1fs\n",omp_get_wtime()-t0); std::vector<uint16_t> o;
  for(int f:fr){ t0=omp_get_wtime(); Grade g; Img im;
    if(f<FB(10))im=S.s04(f,g); else if(f<FB(14))im=S.s05(f,g); else if(f<FB(16,2.8f))im=S.s06(f,g); else if(f<FB(17)+56)im=S.s07b(f,g); else if(f<FB(19))im=S.s07c(f,g); else if(f<FB(28))im=S.s08(f,g); else if(f<FB(42))im=S.s09(f,g); else im=S.s13(f,g);
    finish(im,g,f,o); if(!strcmp(out,"-"))fwrite(o.data(),2,o.size(),stdout); else {char fn[512];snprintf(fn,512,out,f);writePPM(fn,o,W,H);} fprintf(stderr,"f%d %.2fs\n",f,omp_get_wtime()-t0); } }
