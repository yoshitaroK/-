// 人の世界: 水鏡の海、小さな島、草、育つ木、人、四季
#pragma once
#include "raster.h"
#include "people.h"
#include "sculpt.h"
struct Orb { vec3 p; vec3 c; float I; float r=.045f; }; // 人が持つ小さな灯
struct Season { vec3 leaf,leaf2,skyLow,skyHigh,rim,amb; float leafDen,petal,snow,fire,grassGreen; int kind; };
inline Season seasonAt(float s){ // 0春 1夏 2秋 3冬
  static const Season K[4]={
    {{.95f,.52f,.62f},{1.f,.80f,.84f},{.200f,.080f,.150f},{.020f,.020f,.060f},{.80f,.62f,1.10f},{.040f,.040f,.085f},1.f,1.f,0,0,.55f,0},
    {{.10f,.34f,.12f},{.30f,.55f,.16f},{.030f,.130f,.150f},{.008f,.024f,.055f},{.45f,.95f,1.05f},{.025f,.050f,.075f},1.f,0,0,1.f,1.f,1},
    {{.85f,.16f,.04f},{1.f,.50f,.08f},{.300f,.115f,.045f},{.028f,.020f,.050f},{1.20f,.72f,.55f},{.055f,.040f,.060f},.92f,.75f,0,0,.25f,2},
    {{.45f,.50f,.60f},{.8f,.85f,.95f},{.075f,.110f,.190f},{.012f,.020f,.050f},{.70f,.88f,1.25f},{.045f,.060f,.100f},.0f,0,1.f,0,.10f,3}};
  s=fmodf(s+400.f,4.f); int i=(int)s; float f=smooth(.70f,1.f,s-i); const Season&a=K[i],&b=K[(i+1)%4]; Season r=a; r.leaf=mix(a.leaf,b.leaf,f);r.leaf2=mix(a.leaf2,b.leaf2,f);r.skyLow=mix(a.skyLow,b.skyLow,f);r.skyHigh=mix(a.skyHigh,b.skyHigh,f);r.rim=mix(a.rim,b.rim,f);r.amb=mix(a.amb,b.amb,f);r.leafDen=mix(a.leafDen,b.leafDen,f);r.petal=mix(a.petal,b.petal,f);r.snow=mix(a.snow,b.snow,f);r.fire=mix(a.fire,b.fire,f);r.grassGreen=mix(a.grassGreen,b.grassGreen,f);return r; }

struct TreeAsset { struct N{vec3 p;int par;float d,w;int kids;vec3 dir;}; std::vector<N> n; std::vector<int> tips; float Dm=0; std::vector<vec3> leafOff; std::vector<int> leafNode; std::vector<float> leafRnd;
  void build(){ Rng r(2024); std::vector<vec3> at; while(at.size()<5200){vec3 q{r.f(-1,1),r.f(-1,1),r.f(-1,1)};float l=length(q);if(l>1||l<.18f)continue;vec3 p=vec3(q.x*3.9f+.25f,4.75f+q.y*2.35f,q.z*3.3f); if(p.y<2.7f+.22f*length(vec3(p.x,0,p.z)))continue; if(noise3(p*.75f)<-.16f)continue; at.push_back(p);} 
    n.push_back({{0,-.15f,0},-1,0,0,0,{0,1,0}}); vec3 p{0,-.15f,0}; while(p.y<2.15f){vec3 d=normalize(vec3(.16f*sinf(p.y*1.7f+.4f)+.05f,1,.13f*cosf(p.y*1.5f)));p+=d*.11f;n.push_back({p,(int)n.size()-1,0,0,0,d});}
    std::vector<uint8_t> dead(at.size(),0); const float step=.11f,kill=.27f,inf=2.1f; for(int it=0;it<200;it++){std::vector<vec3> acc(n.size(),vec3(0));std::vector<int> c(n.size(),0);
        std::vector<int> best(at.size(),-1);
        #pragma omp parallel for schedule(dynamic,64)
        for(size_t a=0;a<at.size();a++){if(dead[a])continue;float bd=inf*inf*(it<12?6:1);int b=-1;for(size_t i=10;i<n.size();i++){vec3 q=at[a]-n[i].p;float d=dot(q,q);if(d<bd){bd=d;b=i;}}best[a]=b;if(b>=0&&bd<kill*kill)dead[a]=1;}
        int g=0;for(size_t a=0;a<at.size();a++)if(best[a]>=0&&!dead[a]){acc[best[a]]+=normalize(at[a]-n[best[a]].p);c[best[a]]++;}
        size_t n0=n.size();for(size_t i=0;i<n0;i++)if(c[i]&&n[i].kids<3){vec3 d=normalize(acc[i]*(1.f/c[i])+n[i].dir*.45f+noiseV(n[i].p*1.4f)*.55f+vec3(0,.10f,0));n[i].kids++;n.push_back({n[i].p+d*step,(int)i,0,0,0,d});g++;} if(!g||n.size()>14000)break;}
    for(size_t i=1;i<n.size();i++)n[i].d=n[n[i].par].d+length(n[i].p-n[n[i].par].p); for(auto&q:n){Dm=std::max(Dm,q.d);} for(int i=(int)n.size()-1;i>0;i--){n[i].w+=1;n[n[i].par].w+=n[i].w;} for(size_t i=0;i<n.size();i++)if(i>24&&(n[i].kids==0||n[i].w<9)&&n[i].p.y>2.5f)tips.push_back(i);
    for(size_t i=0;i<230000;i++){int t=tips[r.next()%tips.size()];leafNode.push_back(t);leafOff.push_back(r.dir()*(.34f*cbrtf(r.f())));leafRnd.push_back(r.f());} printf("tree nodes %zu tips %zu D %.1f\n",n.size(),tips.size(),Dm); } };

struct World { TreeAsset tree; std::vector<vec3> blade; std::vector<vec3> bdir; std::vector<float> bh; std::vector<vec3> stars; std::vector<float> smag; std::vector<vec3> scol; std::vector<vec3> milky; std::vector<vec3> mcol; vec3 treePos{-3.3f,0,-.6f};
  static float ground(float x,float z){ float r=sqrtf(x*x*.62f+z*z*1.5f); float h=1.15f*(1-smooth(0,6.3f,r))-.16f*smooth(4.6f,7.5f,r); return h+.05f*noise3(vec3(x*.7f,0,z*.7f))*smooth(7,3,r); }
  static vec3 gnorm(float x,float z){float e=.05f;return normalize(vec3(ground(x-e,z)-ground(x+e,z),2*e,ground(x,z-e)-ground(x,z+e)));}
  void io(Arc&a){ a&tree.n&tree.tips&tree.leafOff&tree.leafNode&tree.leafRnd&blade&bdir&bh&stars&smag&scol&milky&mcol; a.pod(tree.Dm); }
  void load(const std::string&bd){ { Arc a(bd+"/world.cache",true); if(a.ok){io(a);if(a.ok)return;} } *this=World(); build(); Arc a(bd+"/world.cache",false); io(a); }
  void build(){ tree.build(); Rng r(5); while(blade.size()<90000){float x=r.f(-7.6f,7.6f),z=r.f(-5.2f,5.2f);float g=ground(x,z);if(g<-.03f)continue;float dn=.55f+.45f*noise3(vec3(x*.8f,3,z*.8f));if(r.f()>dn+.25f)continue;blade.push_back({x,g,z});float a=r.f(0,TAU);bdir.push_back({cosf(a),0,sinf(a)});float tall=.55f+.9f*clampf(.5f+noise3(vec3(x*.6f,9,z*.6f)));bh.push_back((.10f+.24f*r.f()*r.f())*tall*(r.f()<.025f?1.9f:1.f));}
    Rng q(11); for(int i=0;i<46000;i++){vec3 d=q.dir();stars.push_back(d);float u=q.f();smag.push_back(powf(1-u*.9995f,-.62f)*.06f);float t=q.f();scol.push_back(t<.62f?vec3(.72f,.84f,1.f):(t<.86f?vec3(1.f,.96f,.90f):vec3(1.f,.78f,.55f)));}
    // 天の川: 傾いた帯に沿って濃淡をつけて粒を撒く
    vec3 ax=normalize(vec3(.62f,.55f,-.55f)); vec3 b0=normalize(cross(ax,vec3(0,1,0))),b1=cross(ax,b0); while(milky.size()<900000){float a=q.f(0,TAU);float g=q.gauss();float w=.15f+.09f*powf(clampf(.5f+.5f*cosf(a-1.1f)),2.f);vec3 d=normalize(b0*cosf(a)+b1*sinf(a)+ax*(g*w));float den=.30f+.85f*clampf(.5f+1.1f*fbm3(d*3.1f,4));float dust=smooth(-.12f,.26f,fbm3(d*4.6f+vec3(7,1,3),5)+fabsf(g)*.22f);if(q.f()>den*dust)continue;milky.push_back(d);float k=clampf(.5f+.5f*cosf(a-1.1f));mcol.push_back(mix(vec3(.45f,.62f,1.f),vec3(1.f,.80f,.66f),k*k*.7f*q.f()));} }
};
struct Fall { float petal=0,snow=0,fire=0; };
struct WState { float t=0; float season=0; float growth=1; float wind=1; std::vector<Fig> figs; std::vector<vec3> scarfAt; std::vector<float> scarfScale; std::vector<Orb> orbs; float skyRot=0,starGain=1,milky=1,starStreak=0; float leafScale=1; float rimGain=1,ambGain=1; vec3 rimTint{1,1,1}; float skyGain=1; vec3 giant{0,0,0}; float giantI=0; vec3 giantC{0,0,0}; bool tree=true; float water=1; float ripT=-1; vec3 ripP{0,0,0}; float mist=1; float distScale=1; int fallN=2600; float islandGain=1; float scarfLie=0; vec3 scarfP{0,0,0}; };
