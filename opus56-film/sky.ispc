#include "common.isph"
// ================================================================= above the clouds
static noinline vec3 daySky(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 d,bool disc){
  vec3 s=L3(F->sunD); float c=dot(d,s),e=d.y; float az=sat(0.5f+0.5f*(d.x*s.x+d.z*s.z)*rsqrt((d.x*d.x+d.z*d.z+1e-4f)*(s.x*s.x+s.z*s.z)));
  vec3 zen=V3(.010f,.036f,.125f),mid=mix3(V3(.06f,.10f,.27f),V3(.30f,.19f,.27f),az),hor=mix3(V3(.26f,.20f,.34f),V3(1.15f,.44f,.14f),az*az);
  float q=sat(e*1.0f+0.02f); vec3 k=mix3(hor,mid,sstep(0.f,0.13f,q)); k=mix3(k,zen,sstep(0.05f,0.36f,q));
  cif(e>0.03f){ float x=d.x/e*0.055f,z=d.z/e*0.055f; float n=tex2(S->n2,x*0.7f+0.2f,z*2.4f+F->cloudT*0.002f)*0.6f+tex2(S->n2,x*2.6f,z*8.f)*0.4f; float a=sstep(0.44f,0.82f,n)*sstep(0.03f,0.12f,e)*0.55f; k=mix3(k,mix3(V3(.20f,.17f,.30f),V3(1.2f,.58f,.32f),az*az),a); 
    float st=h3((int)floor(x*4200),(int)floor(z*4200),9); if(st>0.9985f) k=k+V3(.7f,.8f,1.f)*(0.5f*sstep(0.25f,0.6f,e)*(1-a)); }
  float g=max(c,0.f); k=k+L3(F->sunC)*(0.016f*pw_(g,14.f)+0.070f*pw_(g,160.f)+0.40f*pw_(g,1600.f)); if(disc) k=k+L3(F->sunC)*(sstep(0.99988f,0.99996f,c)*14.f);
  return k*V3(F->rise,F->rise,F->rise);
}
static noinline float sunVis(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 p){
  const uniform TextObj * uniform T=&F->text[0]; float zt=T->z+T->dep*0.5f; if(p.z>zt) return 1; float k=(zt-p.z)/F->sunD[2]; float s=sdfT(F,S,T,p.x+F->sunD[0]*k,p.y+F->sunD[1]*k,zt); return sstep(-0.4f-k*0.004f,0.6f+k*0.012f,s);
}
static noinline float cloudD(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 p,uniform bool fine){
  float big=tex2(S->n2,p.x*0.00115f+F->cloudT*0.0006f,p.z*0.00115f); float top=-9+30*(big-0.42f);
  vec3 q=p*(1/88.f); q.x+=F->cloudT*0.004f; float a=vol1(S->vol,q,0); float hgt=top+(a-0.45f)*26; float dn=(hgt-p.y)*0.16f; if(fine){ float b=vol1(S->vol,q*3.7f+V3(0,-F->cloudT*0.006f,0),1); dn-=(1-b)*1.05f; } return sat(dn);
}
export void render_sky(const uniform Frame * uniform F,const uniform Scene * uniform S,uniform int x0,uniform int y0,uniform int x1,uniform int y1,uniform float out[],uniform float dep[]){
  uniform float inv=1.f/F->spp; const uniform TextObj * uniform T=&F->text[0]; uniform float pxa=2*F->tanH/F->H;
  foreach(y=y0...y1,x=x0...x1){
    unsigned int hs=hashu((unsigned int)(x+y*5000)+(unsigned int)F->seed*2654435u); float b0=h1(hs+1),b1=h1(hs+2),b2=h1(hs+3),b3=h1(hs+4); vec3 acc={0,0,0}; float z=0; vec3 sd=L3(F->sunD),sc=L3(F->sunC);
    
#pragma nounroll
    for(uniform int s=0;s<F->spp;s++){
      vec3 o,d; float tj=(s+frc(b2+s*0.618034f))*inv; camera(F,x+frc(b0+s*0.7548777f),y+frc(b1+s*0.5698403f),tj,o,d); float xi=frc(b3+s*0.618034f);
      Hit h; h.t=1e5f;h.kind=K_SKY;h.n=V3(0,1,0);h.id=0; traceText(F,S,o,d,h); vec3 c; float mu=dot(d,sd);
      cif(h.kind==K_SKY){ c=daySky(F,S,d,true); }
      else { vec3 p=o+d*h.t; vec3 g=textGrad(F,S,T,p); float sdv=sdfT(F,S,T,p.x,p.y,p.z); vec3 n=V3(g.x,g.y,0); if(h.kind==K_FRONT){ float b=sat(1+sdv/0.9f); b=b*b; n=norm(V3(g.x*b*1.2f,g.y*b*1.2f,-1)); }
        vec3 r=d-n*(2*dot(d,n)); float fr=0.45f+0.55f*pw_(1-abs(dot(d,n)),5.f); vec3 env=r.y>-0.02f?daySky(F,S,r,false):mix3(V3(.30f,.20f,.30f),V3(1.1f,.55f,.28f),sat(dot(r,sd)*0.5f+0.5f)*0.7f);
        float pu=pxa*h.t; uniform float gs=2.2f; float a=h.kind==K_SIDE?p.z:p.x; float gr=max(gline(a/gs,0.012f,pu/gs),gline(p.y/gs,0.012f,pu/gs)); float pn=h3((int)floor(a/gs),(int)floor(p.y/gs),3);
        c=env*V3(.34f,.31f,.33f)*(fr*(0.80f+0.25f*pn)*(1-0.55f*gr)); float dl=max(0.f,dot(n,sd)); c=c+sc*(dl*0.055f+0.5f*pw_(max(0.f,dot(r,sd)),60.f)*0.10f); c=c+V3(.05f,.045f,.075f)*(0.5f-0.4f*n.y);
        // ignition: light fills the face from the edges inward, then everything glows
        float wv=sat(F->ign*1.35f-0.35f*sat(-sdv/5.f)); float fl=wv*wv*(3-2*wv); float yy=sat((p.y-T->y0)/(T->y1-T->y0)*1.15f-0.12f); vec3 E=mix3(V3(1.f,.40f,.12f)*2.2f,mix3(V3(1.f,.44f,.15f)*1.05f,V3(1.f,.93f,.80f)*1.45f,sstep(0.f,0.75f,yy)),sat(F->ign*1.6f-0.5f)); 
        if(h.kind==K_FRONT) c=mix3(c,E*((0.92f+0.10f*pn)*(1-0.45f*gr))+V3(1.f,.36f,.08f)*(1.5f*xp(sdv*1.5f)),fl); else c=c+V3(1.f,.34f,.09f)*(fl*1.5f*(1-0.7f*sat((p.z-T->z)/T->dep))); }
      // clouds
      float tc0=0,tc1=min(h.t,1500.f); uniform float YT=15,YB=-34; if(o.y>YT){ if(d.y>=0) tc1=-1; else tc0=(YT-o.y)/d.y; } else if(d.y>0) tc1=min(tc1,(YT-o.y)/d.y); if(d.y<0) tc1=min(tc1,(YB-o.y)/d.y);
      float Tr=1; vec3 L={0,0,0}; float t=tc0+xi*max(0.7f,tc0*0.012f); float ph=hg(mu,0.62f)*0.62f+0.42f; uniform int n=0; vec3 ec=V3(1.f,.55f,.26f)*F->ign;
      cwhile(t<tc1&&Tr>0.02f){
        vec3 p=o+d*t; float st=max(0.8f,t*0.016f); float dn=cloudD(F,S,p,true);
        cif(dn>0.004f){ float a1=cloudD(F,S,p+sd*3.f+V3(0,1.2f,0),false),a2=cloudD(F,S,p+sd*10.f+V3(0,2.5f,0),false); float sh=xp(-(a1*3.f+a2*5.f)*0.55f)*0.85f+0.15f*xp(-(a1+a2)*0.5f); float vis=sunVis(F,S,p);
          float hh=sat((p.y+16)/26); vec3 amb=mix3(V3(.026f,.034f,.095f),V3(.15f,.135f,.30f),hh)*V3(F->rise,F->rise,F->rise); vec3 li=amb+sc*(sh*vis*ph*0.115f*(1-xp(-dn*9.f)*0.6f));
          if(F->ign>0){ float ex=max(max(T->x0-p.x,p.x-T->x1),0.f),ey=max(p.y-T->y1,0.f),ez=max(T->z-p.z,0.f)+max(p.z-T->z-T->dep,0.f); li=li+ec*(150.f/(ex*ex+ey*ey+ez*ez+130.f)*(p.z<T->z?1.f:0.35f)*xp(-a1)); }
          float al=1-xp(-dn*st*0.42f); float fa=1-xp(-t*0.00135f); li=mix3(li,daySky(F,S,norm(V3(d.x,max(d.y,0.012f),d.z)),false),fa); L=L+li*(Tr*al); Tr*=1-al; }
        t+=st*(dn>0.004f?1.f:1.7f); if(++n>150) break;
      }
      if(Tr<=0.02f) Tr=0; c=c*Tr+L;
      // god rays: sun light in thin haze, blocked by the numerals
      { uniform int N=16; float tm=min(tc1>0&&Tr<0.5f?t:h.t,340.f); float dt=tm/N; float ac=0; 
#pragma nounroll
for(uniform int i=0;i<N;i++){ vec3 p=o+d*((i+xi)*dt); ac+=sunVis(F,S,p)*xp(-max(p.y+6,0.f)*0.020f)*dt; } c=c+sc*(ac*0.00016f*(hg(mu,0.80f)+0.045f)); }
      if(F->seed<0&&(bad(c.x)||bad(c.y)||bad(c.z))) c=V3(100+h.kind,0,0); acc=acc+clean(c,F->seed<0?1000.f:16.f); if(s==0) z=Tr<0.3f?min(t,h.t):h.t;
    }
    uniform int W=F->W; int i=y*W+x;
    #pragma ignore warning(perf)
    out[i*3]=acc.x*inv;
    #pragma ignore warning(perf)
    out[i*3+1]=acc.y*inv;
    #pragma ignore warning(perf)
    out[i*3+2]=acc.z*inv; dep[i]=z;
  }
}
// ================================================================= noise volume (tiling billows)
static noinline float worley(vec3 p,uniform int per){
  float fx=floor(p.x),fy=floor(p.y),fz=floor(p.z); float m=9; 
  for(uniform int k=-1;k<=1;k++) for(uniform int j=-1;j<=1;j++) for(uniform int i=-1;i<=1;i++){ int cx=(int)fx+i,cy=(int)fy+j,cz=(int)fz+k; int wx=(cx+per)%per,wy=(cy+per)%per,wz=(cz+per)%per; unsigned int h=hashu((unsigned int)(wx+wy*131+wz*17161+per*97));
    float dx=cx+h1(h+1)-p.x,dy=cy+h1(h+2)-p.y,dz=cz+h1(h+3)-p.z; m=min(m,dx*dx+dy*dy+dz*dz); }
  return 1-min(sqrt(m),1.f);
}
export void gen_vol(uniform float out[],uniform int z0,uniform int z1){
  for(uniform int z=z0;z<z1;z++) foreach(y=0...128,x=0...128){ vec3 p=V3(x,y,z)*(1/128.f);
    float a=worley(p*4.f,4)*0.55f+worley(p*8.f,8)*0.28f+worley(p*16.f,16)*0.17f, b=worley(p*8.f,8)*0.5f+worley(p*16.f,16)*0.3f+worley(p*32.f,32)*0.2f; int i=2*((z*128+y)*128+x);
    #pragma ignore warning(perf)
    out[i]=a;
    #pragma ignore warning(perf)
    out[i+1]=b; }
}
