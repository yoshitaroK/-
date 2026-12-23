// 「それ」の顔と胴。能面のように静かで、光の当たり方で表情が変わる顔
#pragma once
#include "sculpt.h"
inline float bez2(float x,float y,vec2 a,vec2 b,vec2 c,int n=12){float d=1e9;vec2 q=a;for(int i=1;i<=n;i++){float t=(float)i/n;vec2 u{mix(mix(a.x,b.x,t),mix(b.x,c.x,t),t),mix(mix(a.y,b.y,t),mix(b.y,c.y,t),t)};vec2 pa{x-q.x,y-q.y},ba=u-q;float h=clampf(dot(pa,ba)/dot(ba,ba));d=std::min(d,length(pa-ba*h));q=u;}return d;}
struct FaceSDF { float open=0; // まぶたの開き
  float operator()(vec3 q)const{ vec3 p=q; p.x=fabsf(p.x);
    float d=sdEll(p-vec3(0,.36f,-.14f),{.78f,.95f,.92f});                 // 頭蓋
    d=smin(d,sdEll(p-vec3(0,-.26f,.20f),{.585f,.90f,.60f}),.36f);         // 顔
    d=smin(d,sdEll(p-vec3(0,-.97f,.545f),{.175f,.155f,.19f}),.30f);       // 顎
    d=smin(d,sdEll(p-vec3(.335f,-.27f,.46f),{.23f,.27f,.24f}),.28f);      // 頬
    d=smin(d,sdBez(p,{.05f,.24f,.775f},{.28f,.375f,.755f},{.58f,.23f,.50f},.020f,.040f,.02f,8),.20f); // 眉の稜線
    d=smax(d,-sdEll(p-vec3(.315f,.10f,.90f),{.255f,.125f,.165f}),.19f);   // 眼窩
    d=smin(d,sdEll(p-vec3(.315f,.030f,.585f),{.235f,.140f,.175f}),.045f); // まぶた
    float nose=sdBez(p,{0,.27f,.765f},{0,.0f,.800f},{0,-.255f,.945f},.036f,.040f,.062f,10);
    nose=smin(nose,sdEll(p-vec3(0,-.272f,.935f),{.072f,.062f,.070f}),.05f);
    nose=smin(nose,sdEll(p-vec3(.076f,-.298f,.868f),{.047f,.043f,.066f}),.045f);
    d=smin(d,nose,.115f);
    d=smax(d,-sdEll(p-vec3(.040f,-.342f,.892f),{.020f,.014f,.034f}),.022f); // 鼻孔
    d=smin(d,sdEll(p-vec3(0,-.55f,.68f),{.25f,.19f,.14f}),.18f);           // 口まわり
    d=smax(d,-sdCap(p,{0,-.375f,.868f},{0,-.475f,.862f},.008f,.014f),.045f);  // 人中
    float up=sdBez(p,{0,-.535f,.828f},{.095f,-.490f,.838f},{.240f,-.540f,.695f},.027f,.027f,.006f,12);
    float lo=sdBez(p,{0,-.622f,.808f},{.105f,-.632f,.802f},{.220f,-.555f,.695f},.037f,.034f,.006f,12);
    d=smin(d,up,.030f); d=smin(d,lo,.030f);
    d=smax(d,-sdEll(p-vec3(0,-.745f,.80f),{.13f,.028f,.045f}),.09f);        // 唇の下のくぼみ
    if(p.z>.3f&&p.y>-.9f&&p.y<.4f){ float w=smooth(.3f,.45f,p.z);
      d+=w*.020f*expf(-sqr(bez2(p.x,p.y,{.118f,-.012f},{.31f,-.160f},{.560f,.040f})/.0115f));   // 閉じた目の線
      d+=w*.010f*expf(-sqr(bez2(p.x,p.y,{.125f,.088f},{.315f,.215f},{.575f,.085f})/.0120f));   // 二重の線
      d+=w*.020f*expf(-sqr(bez2(p.x,p.y,{-.02f,-.578f},{.125f,-.600f},{.262f,-.535f})/.0115f)); } // 唇の合わせ目(口角をわずかに上げる)
    d=smin(d,sdCap(p,{0,-.60f,-.13f},{0,-2.9f,-.40f},.290f,.300f),.26f);   // 首(長い)
    d=smin(d,sdCap(p,{.40f,-.62f,-.16f},{.07f,-2.92f,-.10f},.045f,.055f),.20f); // 首の筋
    d=smin(d,sdBez(p,{0,-3.05f,-.42f},{.9f,-2.98f,-.45f},{1.75f,-3.60f,-.48f},.40f,.34f,.33f,8),.45f); // 肩
    d=smin(d,sdEll(p-vec3(0,-4.0f,-.30f),{1.12f,1.55f,.62f}),.5f);         // 胸
    { float cl=sdBez(p,{.10f,-2.98f,.02f},{.7f,-2.92f,.13f},{1.5f,-3.10f,-.18f},.030f,.045f,.03f,8); d=smin(d,cl,.16f);} // 鎖骨
    return d; } };
// 線の場: 斜めの平面で切った断面線(銅版画の彫り線)。形に沿ってしなる
inline float eyeDist(vec3 q){ vec3 p=q; p.x=fabsf(p.x); return sdBez(p,{.118f,-.012f,.70f},{.31f,-.160f,.80f},{.560f,.040f,.56f},0,0,0,10); }
inline float facePhi(vec3 p){ float w=.030f*noise3(p*1.5f)+.006f*noise3(p*4.5f); float f=dot(p,vec3(0,.50f,.866f))+w; float ring=(p.y*.9f+.25f*p.z-.10f*fabsf(p.x)+w); float k=smooth(-1.05f,-2.1f,p.y-.35f*p.z); return mix(f,ring,k)*50.f; }
inline Cloud buildFace(size_t N){
  FaceSDF sdf; auto keep=[](vec3 p){return p.y>-5.4f;};
  Cloud c=sampleSurface(sdf,{-2.2f,-5.5f,-1.2f},{2.2f,1.45f,1.25f},N,keep,11);
  auto phi=facePhi;
  snapLines(c,sdf,phi,.76f,.10f,7,[](vec3 q){ vec3 p=q;p.x=fabsf(p.x); if(p.z<.4f)return 1.f; float l=length(vec3((p.x-.325f)/.24f,(p.y-.02f)/.115f,0)); float m=length(vec3(p.x/.25f,(p.y+.575f)/.085f,0)); return mix(.55f,1.f,smooth(.75f,1.15f,l))*smooth(.7f,1.2f,m); });
  #pragma omp parallel for
  for(size_t i=0;i<c.size();i++){ vec3 p=c.p[i]; c.b[i]=eyeDist(p); }
  // まつ毛: 閉じた目の線と、そこから下へしなる細い線
  { Rng r(99); FaceSDF f; auto surf=[&](float x,float y){ float z=1.1f; for(int i=0;i<60;i++){float d=f(vec3(x,y,z)); z-=d*.7f; if(d<2e-4f)break;} return z; };
    for(int sd=-1;sd<=1;sd+=2){ auto cv=[&](float t){ vec2 a{.118f,-.012f},b{.31f,-.160f},c2{.560f,.040f}; vec2 q{mix(mix(a.x,b.x,t),mix(b.x,c2.x,t),t),mix(mix(a.y,b.y,t),mix(b.y,c2.y,t),t)}; return q; };
      std::vector<vec3> base(65); for(int i=0;i<=64;i++){vec2 q=cv(i/64.f);base[i]=vec3(q.x,q.y,surf(q.x,q.y)+.012f);} auto B=[&](float t){float g=clampf(t)*64;int i=std::min(63,(int)g);return mix(base[i],base[i+1],g-i);};
      for(int i=0;i<26000;i++){ float t=r.f(); vec3 q=B(t)+r.dir()*(.0065f*sqrtf(r.f())*(.4f+1.2f*sinf(PI*t))); q.x*=sd; c.p.push_back(q);c.n.push_back({0,-.2f,.98f});c.a.push_back(2);c.b.push_back(0); }
      const int NL=34; for(int k=0;k<NL;k++){ float t=mix(.06f,1.f,(k+.5f)/NL); vec3 b=B(t); float L=mix(.045f,.115f,smooth(.1f,.95f,t))*r.f(.85f,1.1f); vec3 out=normalize(vec3(mix(-.18f,.85f,t),-1.f,.55f)); vec3 cu{mix(-.05f,.25f,t),.45f,.55f}; for(int i=0;i<900;i++){float u=r.f();vec3 q=b+out*(L*u)+cu*(L*u*u*.75f)+r.dir()*(.0026f*(1-.7f*u)*sqrtf(r.f()));q.x*=sd;c.p.push_back(q);c.n.push_back({0,-.2f,.98f});c.a.push_back(3);c.b.push_back(u);} } } }
  return c; }
