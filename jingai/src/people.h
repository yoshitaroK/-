// 人物の型。年齢 a(歳)から体つきと姿勢を連続的に決める
#pragma once
#include "mathx.h"
#ifndef FIG_ISPH
#define FIG_ISPH
#include "figure_ispc.h"
using ispc::Fig; using ispc::FView; using ispc::FLight;
#endif
inline void set3(float*d,vec3 v){d[0]=v.x;d[1]=v.y;d[2]=v.z;}
inline float curve(float x,std::initializer_list<vec2> k){const vec2*p=k.begin();int n=k.size();if(x<=p[0].x)return p[0].y;for(int i=1;i<n;i++)if(x<=p[i].x)return mix(p[i-1].y,p[i].y,smooth(p[i-1].x,p[i].x,x));return p[n-1].y;}
// kind 0: 主人公(短い髪・赤いマフラー) 1: 連れあい(長い髪)
inline Fig person(float a,int kind){ Fig F; memset(&F,0,sizeof F);
  F.H=curve(a,{{5,1.06f},{8,1.24f},{13,1.52f},{18,1.72f},{60,1.72f},{85,1.62f}}); if(kind==1)F.H=curve(a,{{5,1.04f},{8,1.22f},{13,1.50f},{18,1.61f},{60,1.61f},{85,1.50f}});
  F.hh=curve(a,{{5,.222f},{8,.205f},{13,.172f},{18,.150f},{60,.148f},{85,.156f}});
  F.hipY=curve(a,{{5,.43f},{8,.45f},{13,.49f},{18,.51f},{85,.50f}}); F.shY=1-F.hh-.030f+.012f; F.shW=curve(a,{{5,.098f},{13,.098f},{20,kind?.092f:.108f},{85,kind?.090f:.102f}});
  F.chest=curve(a,{{5,.112f},{13,.094f},{20,kind?.086f:.100f},{85,.104f}}); F.waist=curve(a,{{5,.116f},{13,.090f},{20,kind?.074f:.090f},{85,.106f}}); F.flat=1.32f;
  F.hem=curve(a,{{5,.285f},{8,.29f},{13,.32f},{18,kind?.20f:.30f},{85,kind?.17f:.27f}}); F.hemR=curve(a,{{5,.178f},{8,.168f},{13,.140f},{18,kind?.165f:.128f},{85,kind?.160f:.140f}});
  F.stoop=curve(a,{{55,0},{70,.07f},{85,.20f}}); F.lean=curve(a,{{60,0},{85,.10f}}); F.legR=curve(a,{{5,.036f},{13,.033f},{20,kind?.028f:.036f},{85,kind?.028f:.034f}}); F.armR=curve(a,{{5,.034f},{13,.028f},{20,kind?.025f:.029f},{85,.028f}});
  F.hair=kind?(a>62?2:1):(a>66?3:0); F.hairLen=kind?curve(a,{{5,.75f},{18,1.35f},{60,1.0f}}):.4f; F.hairBack=.15f; F.scarf=kind?0:1; F.fold=.020f; F.phase=.7f; F.smile=.55f;
  set3(F.handL,{.135f,F.hipY-.045f,.045f}); set3(F.handR,{-.135f,F.hipY-.045f,.045f}); set3(F.footL,{.050f,0,.0f}); set3(F.footR,{-.050f,0,.012f});
  float gray=smooth(48,74,a); set3(F.cSkin,{.62f,.42f,.31f}); set3(F.cHair,mix(kind?vec3(.050f,.030f,.022f):vec3(.035f,.026f,.024f),vec3(.62f,.62f,.66f),gray)); set3(F.cCoat,kind?vec3(.52f,.50f,.46f):vec3(.075f,.095f,.150f)); set3(F.cScarf,{.80f,.055f,.035f}); set3(F.cLeg,kind?vec3(.12f,.09f,.08f):vec3(.045f,.045f,.055f)); return F; }
