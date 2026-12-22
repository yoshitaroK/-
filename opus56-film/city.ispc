#include "common.isph"
// ---------------------------------------------------------------- city
static noinline void traceCity(const uniform float * uniform cell,vec3 o,vec3 d,Hit &h,uniform int maxn){
  float ix=1.f/(abs(d.x)<1e-6f?1e-6f:d.x), iy=1.f/(abs(d.y)<1e-6f?1e-6f:d.y), iz=1.f/(abs(d.z)<1e-6f?1e-6f:d.z);
  float t0=0,t1=h.t,ty=(HMAX-o.y)*iy;
  if(o.y>HMAX){ if(d.y>=0) t1=-1; else t0=ty; } else if(d.y>0) t1=min(t1,ty);
  int cx=(int)floor((o.x+d.x*(t0+1e-3f))*INVCP), cz=(int)floor((o.z+d.z*(t0+1e-3f))*INVCP);
  int sx=ix>0?1:-1, sz=iz>0?1:-1; float dx=abs(CP*ix), dz=abs(CP*iz);
  float mx=((cx+(ix>0?1:0))*CP-o.x)*ix, mz=((cz+(iz>0?1:0))*CP-o.z)*iz; float t=t0;
  uniform int n=0;
  cwhile(t<t1){
    int c=((cz&(CNZ-1))*CNX+(cx&(CNX-1)))*CST;
    #pragma ignore warning(perf)
    float hm=cell[c+8]; float te=min(mx,mz);
    cif(min(o.y+d.y*t,o.y+d.y*te)<hm){
      #pragma ignore warning(perf)
      float ccx=cx*CP+cell[c],ccz=cz*CP+cell[c+1]; float ox=o.x-ccx,oz=o.z-ccz; float ax=-ox*ix,az=-oz*iz;
      for(uniform int k=0;k<3;k++){
        #pragma ignore warning(perf)
        float hh=cell[c+2+k*3],hx=cell[c+3+k*3],hz=cell[c+4+k*3];
        float bx=abs(hx*ix),bz=abs(hz*iz),yt=(hh-o.y)*iy; float yn=d.y<0?yt:-1e9f,yf=d.y<0?1e9f:yt;
        float ux=ax-bx,uz=az-bz; float tn=max(max(ux,uz),yn),tf=min(min(ax+bx,az+bz),yf);
        if(hx>0 && tn<tf && tn>0 && tn<h.t){ h.t=tn;h.kind=K_BLD;h.id=c;h.cx=ccx;h.cz=ccz;h.tier=k;
          h.n= yn>=max(ux,uz)?V3(0,1,0):(ux>uz?V3(ix>0?-1:1,0,0):V3(0,0,iz>0?-1:1)); t1=-1; }
      }
    }
    t=te; bool xs=mx<mz; if(xs){ cx+=sx; mx+=dx; } else { cz+=sz; mz+=dz; }
    if(++n>maxn) break;
  }
}
static noinline void traceScene(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,Hit &h,uniform int maxn){
  h.t=1600;h.kind=K_SKY;h.n=V3(0,1,0);h.id=0;h.cx=0;h.cz=0;h.tier=0;
  if(d.y<-1e-5f){
    float t=(QH-o.y)/d.y; float x=o.x+d.x*t;
    if(o.y>QH && abs(x)>=CANAL){ if(t<h.t){h.t=t;h.kind=K_GROUND;} }
    else { float t2=-o.y/d.y; float x2=o.x+d.x*t2; if(abs(x2)<CANAL){ if(t2<h.t){h.t=t2;h.kind=K_WATER;} }
      else { float t3=((d.x>0?CANAL:-CANAL)-o.x)/d.x; if(t3>0&&t3<h.t){h.t=t3;h.kind=K_QUAY;h.n=V3(d.x>0?-1:1,0,0);} } }
  }
  for(uniform int i=0;i<F->nBox;i++){
    const uniform BoxObj * uniform B=&F->box[i];
    float ix=1.f/(abs(d.x)<1e-6f?1e-6f:d.x), iy=1.f/(abs(d.y)<1e-6f?1e-6f:d.y), iz=1.f/(abs(d.z)<1e-6f?1e-6f:d.z);
    float a=(B->cx-B->hx-o.x)*ix,b=(B->cx+B->hx-o.x)*ix,c=(B->y0-o.y)*iy,e=(B->y1-o.y)*iy,f=(B->cz-B->hz-o.z)*iz,g=(B->cz+B->hz-o.z)*iz;
    float ux=min(a,b),uy=min(c,e),uz=min(f,g); float tn=max(max(ux,uy),uz),tf=min(min(max(a,b),max(c,e)),max(f,g));
    if(tn<tf&&tn>0&&tn<h.t){h.t=tn;h.kind=K_BOX;h.id=i;h.n=uy>=max(ux,uz)?V3(0,iy>0?-1:1,0):(ux>uz?V3(ix>0?-1:1,0,0):V3(0,0,iz>0?-1:1));}
  }
  traceText(F,S,o,d,h);
  traceCity(S->cell,o,d,h,maxn);
}
// ---------------------------------------------------------------- materials
static inline float aabox(float x,float m,float a){ float s=sat((m-abs(x-0.5f))/max(a,0.03f)+0.5f); return mix(s,2*m,sstep(0.6f,1.7f,a)); }
static noinline vec3 lightsAt(const uniform Frame * uniform F,vec3 p,vec3 n,vec3 r,float spec){
  vec3 e={0,0,0};
  for(uniform int i=0;i<F->nLight;i++){ const uniform LightObj * uniform L=&F->light[i];
    vec3 l=V3(L->x-p.x,L->y-p.y,L->z-p.z); float d2=dot(l,l); float id=rsqrt(d2+0.01f); float ndl=max(0.f,dot(l,n)*id)*0.9f+0.1f;
    float a=ndl/(d2+L->rad2); if(spec>0){ float rl=max(0.f,dot(l,r)*id); rl*=rl;rl*=rl;rl*=rl;rl*=rl; a+=spec*rl/(d2*0.12f+L->rad2); }
    e=e+V3(L->r,L->g,L->b)*a; }
  return e;
}
static noinline float ringAt(const uniform Frame * uniform F,float x,float z){
  float e=0; for(uniform int i=0;i<F->nPulse;i++){ const uniform PulseO * uniform P=&F->pulse[i]; float dx=x-P->x,dz=z-P->z; float q=sqrt(dx*dx+dz*dz)-P->R;
    e+=P->amp*(xp(-q*q/(P->w*P->w))+(q<0?0.35f*xp(q/(P->w*5)):0.f)); } return e; }
// what the climb's wave leaves behind: the city stays switched on
static noinline float litAt(const uniform Frame * uniform F,float x,float z){
  float e=0; for(uniform int i=0;i<F->nPulse;i++){ const uniform PulseO * uniform P=&F->pulse[i]; if(P->hold>0){ float dx=x-P->x,dz=z-P->z; e+=P->hold*sstep(4.f,-22.f,sqrt(dx*dx+dz*dz)-P->R); } } return e; }
// light beams standing in the haze
static noinline vec3 beams(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,float t){
  vec3 c={0,0,0};
  for(uniform int i=0;i<F->nBeam;i++){ const uniform BeamO * uniform B=&F->beam[i]; vec3 u=V3(B->dx,B->dy,B->dz),q=V3(o.x-B->x,o.y-B->y,o.z-B->z); float b=dot(d,u),e=dot(d,q),f=dot(u,q); float den=max(1-b*b,1e-3f);
    float tc=clamp((b*f-e)/den,0.f,t); vec3 p=q+d*tc; float s=dot(p,u); cif(s>0&&s<B->len){ vec3 v=p-u*s; float r=B->r0+B->k*s; float g=xp(-dot(v,v)/(r*r)); float n=0.6f+0.8f*tex2(S->n2,s*0.010f-F->time*0.05f,i*0.37f+dot(v,V3(1,0,1))*0.01f); float a=1-s/B->len; c=c+V3(B->r,B->g,B->b)*(g*n*a*a*(B->r0/r)*min(rsqrt(den),4.f)); } }
  return c;
}
// darken the background right around small floating labels so they stay readable
static noinline float halo(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,float t){
  float k=1;
  for(uniform int i=0;i<F->nText;i++){ const uniform TextObj * uniform T=&F->text[i]; if(T->dep<=0){ uniform float m=0.22f*(T->y1-T->y0); float za=(T->z-o.z)/d.z; float x=o.x+d.x*za,y=o.y+d.y*za;
    cif(za>0&&za<t*0.9995f&&x>T->x0-m*1.6f&&x<T->x0+T->rev*(T->x1-T->x0)+m*0.5f&&x<T->x1+m*1.6f&&y>T->y0-m*1.6f&&y<T->y1+m*1.6f){ float s=max(sdfT(F,S,T,x,y,0),0.f)/m; k*=1-0.72f*xp(-s*s); } } }
  return k;
}
static inline float waveAt(const uniform Frame * uniform F,float x,float z){ float dx=x-F->waveX,dz=z-F->waveZ; return sstep(F->waveR,F->waveR-26,sqrt(dx*dx+dz*dz)); }

static noinline vec3 facade(const uniform Frame * uniform F,unsigned int seed,vec3 p,float u,float hw,float y,float H,float pu,float pv,float w,float ring,float ndv,float &glass){
  float r0=h1(seed+1),r1=h1(seed+2),r2=h1(seed+3),r3=h1(seed+4),r4=h1(seed+5); int st=(int)(r0*7);
  float fh=0.34f+0.10f*r1, ww=st==3?1.7f:(st==4?0.26f:0.30f+0.32f*r2);
  float mu=st==3?0.485f:(st==4?0.27f:0.34f), mv=st==4?0.47f:(st==3?0.27f:0.32f);
  float fu=u/ww+200.5f,fv=y/fh; float iu=floor(fu),iv=floor(fv); float au=pu/ww,av=pv/fh;
  float m=aabox(fu-iu,mu,au)*aabox(fv-iv,mv,av); int si=(int)(seed&0xffffff);
  float hc=h3((int)iu,(int)iv,si),hf=h3((int)iv,7,si),hb=h3((int)iu+91,(int)iv,si);
  float occ=mix(F->occ,F->occ2,w)*(0.25f+1.5f*r3*r3+(st==6?0.45f:0.f)); occ=hf<0.10f?max(occ,0.8f*w+0.2f):occ; occ=st==5?occ*0.35f:occ; occ=min(occ+ring*0.8f,0.96f);
  float br=0.18f+hb*hb*hb*2.4f, ab=0.62f; float far=sstep(0.5f,1.5f,max(au*0.7f,av));
  float lit=mix(hc<occ?br:0.f,occ*ab*(0.55f+0.9f*h3((int)(iv*0.25f),(int)(iu*0.25f),si+3)),far);
  // inside a near window: ceiling light falloff, blinds
  float dv=fv-iv; lit*=mix(0.45f+1.1f*sat((dv-0.18f)*1.5f)-(hb>0.6f&&dv<0.4f+0.3f*hc?0.35f:0.f),1.f,sstep(0.03f,0.2f,av));
  float tw=mix(h3((int)iu,(int)iv,si+9),0.5f,far); bool cool=r4<mix(0.75f,0.16f,w);
  vec3 cw=mix3(V3(1.f,.80f,.55f),V3(1.f,.52f,.22f),tw), cc=mix3(V3(.62f,.80f,1.f),V3(.90f,.95f,1.f),tw); vec3 col=cool?cc:cw;
  col=mix3(col,V3(1.f,.42f,.13f),sat(ring)*0.8f);
  vec3 e=col*(m*lit*mix(F->gain,F->gain2,w)*(1+ring*1.1f)*mix(1.f,0.25f+1.1f*r1*r1,far));
  // edge light tubes + crowns
  float ed=hw-abs(u); if(r2>0.80f){ float q=sat((0.07f-ed)/max(pu,0.03f)+0.5f)*min(1.f,0.10f/max(pu,0.02f)); e=e+(r4<0.55f?V3(1.f,.46f,.16f):V3(.75f,.88f,1.f))*(q*2.2f*(0.12f+w)); }
  if(r3>0.62f){ float q=sat((y-(H-0.42f))/max(pv,0.05f)); e=e+col*(q*1.1f*(0.10f+w)); }
  e=e+V3(1.f,.42f,.12f)*(ring*0.22f);
  glass=mix(st==5?0.85f:m*0.7f,0.25f,far);
  // street light creeping up the walls
  e=e+V3(1.f,.55f,.25f)*(0.050f*xp(-(y-QH)*0.55f)*mix(0.35f,1.f,w));
  return e;
}
static noinline vec3 strip(const uniform Frame * uniform F,float s,float off,int k,float pw,float w,float ring,float view){
  vec3 c={0,0,0}; bool big=(k&3)==0; float gw=big?2.6f:0.75f; if(big) off*=0.55f; float ao=abs(off);
  cif(ao<2.2f){
    float ls=s*INVCP; float fs=(ls-floor(ls)-0.5f)*CP,lo=ao-1.0f; float r2=fs*fs+lo*lo;
    c=V3(1.f,.60f,.28f)*((0.30f*xp(-r2*1.1f)+1.6f*xp(-r2*50.f)*sat(0.25f/max(pw,0.05f)))*mix(0.25f,1.f,w));
    int ln=(int)floor(off*2.5f); if(ln>=-2&&ln<=1){ float dir=ln<0?-1.f:1.f; float sp=(2.2f+h3(k,ln,5)*1.8f)*dir; float q=s-sp*F->time+h3(k,ln,1)*570.f; float ce=floor(q*0.45f); float f=(q*0.45f-ce-0.5f)/0.45f;
      float on=h3(k,ln+7,(int)ce)<0.6f?1.f:0.f; float rad=max(0.07f,pw*0.7f),la=off-(ln+0.5f)*0.4f; float g=xp(-la*la/(rad*rad)-f*f/((rad+0.16f)*(rad+0.16f)))*min(1.f,0.07f/rad*1.4f);
      c=c+(dir*view>0?V3(1.f,.10f,.04f)*2.6f:V3(1.f,.86f,.62f)*4.2f)*(g*on*mix(0.35f,1.f,w)); }
    float ce=xp(-off*off/(0.05f+pw*pw))*min(1.f,0.25f/max(pw,0.1f));
    c=c+V3(1.f,.38f,.10f)*(ce*(0.30f*w+ring*6.f)*gw+ring*0.5f*xp(-off*off))+(big?V3(1.f,.55f,.20f)*(0.55f*w*xp(-off*off*0.7f)):V3(1.f,.55f,.22f)*(0.10f*w*xp(-off*off*1.2f)));
  }
  return c;
}
static noinline vec3 nightSky(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,float w){
  float e=max(d.y,0.f); vec3 hor=mix3(L3(F->fogHi)*1.3f,V3(.034f,.021f,.028f),w); vec3 c=mix3(hor,V3(.005f,.010f,.026f),sat(sqrt(e)*1.35f));
  cif(d.y>0.015f){ float t=(max(130.f,o.y+45.f)-o.y)/d.y; float wx=o.x+d.x*t,wz=o.z+d.z*t; float x=wx*0.0011f,z=wz*0.0011f+F->time*0.002f;
    float n=tex2(S->n2,x,z)*0.6f+tex2(S->n2,x*2.7f+.3f,z*2.7f)*0.28f+tex2(S->n2,x*7.1f,z*7.1f+.7f)*0.12f; float n2=tex2(S->n2,x+0.012f,z-0.02f)*0.6f+tex2(S->n2,x*2.7f+.33f,z*2.7f-0.05f)*0.28f;
    float cv=sstep(0.36f,0.68f,n),f=xp(-t*0.0011f); vec3 lit=mix3(V3(.030f,.042f,.070f),mix3(V3(.17f,.075f,.034f),V3(.030f,.036f,.066f),sat(d.y*2.6f))*F->cityGlow,w); 
    float sx=d.x/(d.y+0.3f)*420,sz=d.z/(d.y+0.3f)*420; float st=h3((int)floor(sx),(int)floor(sz),17); if(st>0.9975f) c=c+V3(.75f,.85f,1.f)*(0.55f*frc(st*7001.f)*sat(d.y*3)*(1-cv));
    c=mix3(c,lit*(0.12f+3.6f*n*n)+V3(.10f,.13f,.19f)*(sat((n-n2-0.18f)*4.f)*0.5f)+V3(1.f,.40f,.12f)*(ringAt(F,wx,wz)*0.45f*n),cv*f); }
  return c;
}

static noinline vec3 shade(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,Hit h,float pxd,float xi,vec3 &refO,vec3 &refD,float &refW){
  vec3 p=o+d*h.t; refW=0; refO=p; refD=d; vec3 c={0,0,0};
  float w=waveAt(F,p.x,p.z);
  cif(h.kind==K_SKY){ c=nightSky(F,S,o,d,waveAt(F,o.x,o.z)); }
  else cif(h.kind==K_WATER){
    float pw=pxd/max(-d.y,0.02f); float fa=1.f/(1.f+pw*0.35f); float u=p.x*0.031f,v=p.z*0.031f;
    float gx=tex2(S->wvx,u+F->time*0.012f,v-F->time*0.02f)+0.8f*tex2(S->wvx,u*2.7f-F->time*0.03f,v*2.3f-F->time*0.035f), gz=tex2(S->wvz,u+F->time*0.012f,v-F->time*0.02f)+0.8f*tex2(S->wvz,u*2.7f-F->time*0.03f,v*2.3f-F->time*0.035f);
    float a=0.016f+0.020f*fa; vec3 n=norm(V3(-gx*a,1,-gz*a)); float nd=dot(d,n); refD=norm(d-n*(2*nd)); if(refD.y<0.004f) refD=norm(V3(refD.x,0.004f,refD.z));
    float f=1-sat(-nd); float f2=f*f; refW=0.03f+0.97f*f2*f2*f; refW=min(refW*1.25f,0.93f); refO=p+V3(0,0.01f,0); c=V3(.0015f,.0028f,.0045f)+lightsAt(F,p,V3(0,1,0),refD,0)*0.010f;
    float q=ringAt(F,p.x,p.z); c=c+V3(1.f,.42f,.13f)*(q*0.10f); }
  else cif(h.kind==K_GROUND){
    float pw=pxd/max(-d.y,0.03f); float kx=round(p.x/14),kz=round(p.z/14); float ring=ringAt(F,p.x,p.z)+0.16f*litAt(F,p.x,p.z);
    c=V3(.006f,.007f,.009f)+strip(F,p.z,p.x-kx*14,(int)kx,pw,w,ring,d.z)*(abs(p.x)>29.5f?1.f:0.f)+strip(F,p.x,p.z-kz*14,(int)kz+500,pw,w,ring,d.x);
    float q=abs(p.x)-CANAL; c=c+V3(1.f,.62f,.30f)*(sat((0.22f-q)/max(pw,0.03f)+0.5f)*min(1.f,0.22f/max(pw,0.05f))*2.6f*mix(0.30f,1.f,w)*(0.4f+0.6f*(frc(p.z*0.2857f)<0.72f?1.f:0.f)));
    c=c+lightsAt(F,p,V3(0,1,0),d,0)*0.035f; }
  else cif(h.kind==K_QUAY){ c=V3(.012f,.012f,.013f)+V3(1.f,.62f,.30f)*(sat((p.y-0.36f)*9)*1.2f*mix(0.30f,1.f,w)); }
  else cif(h.kind==K_BLD){
    #pragma ignore warning(perf)
    float sd=S->cell[h.id+11]; 
    #pragma ignore warning(perf)
    float H=S->cell[h.id+2+h.tier*3],hx=S->cell[h.id+3+h.tier*3],hz=S->cell[h.id+4+h.tier*3]; unsigned int seed=(unsigned int)(int)sd*7919u;
    float ring=ringAt(F,h.cx,h.cz)+0.85f*litAt(F,h.cx,h.cz); 
    cif(h.n.y>0.5f){ float pw=pxd/max(-d.y,0.03f); float ux=p.x-h.cx,uz=p.z-h.cz; float e=min(hx-abs(ux),hz-abs(uz)); float a=h1(seed+21);
      float bx=h3((int)floor(ux*1.6f),(int)floor(uz*1.6f),(int)seed); c=V3(.010f,.011f,.014f)*(0.6f+bx); 
      if(a>0.45f) c=c+(a>0.75f?V3(1.f,.52f,.2f):V3(.8f,.9f,1.f))*(sat((0.10f-e)/max(pw,0.03f)+0.5f)*min(1.f,0.10f/max(pw,0.03f))*1.6f*(0.15f+w));
      if(bx>0.93f) c=c+V3(1.f,.7f,.4f)*(0.35f*w); c=c+lightsAt(F,p,h.n,d,0)*0.03f+V3(1.f,.4f,.12f)*(ring*0.15f); }
    else { bool fx=abs(h.n.x)>0.5f; float u=fx?p.z-h.cz:p.x-h.cx; float hw=fx?hz:hx; float nv=max(abs(dot(d,h.n)),0.03f); float gl;
      vec3 r=d-h.n*(2*dot(d,h.n)); c=V3(.0035f,.0045f,.007f)+facade(F,seed+(fx?0:131),p,u,hw,p.y,H,pxd/nv,pxd*1.05f,w,ring,nv,gl);
      float fr=0.05f+0.6f*pw_(1-nv,4.f); c=c+nightSky(F,S,p,V3(r.x,abs(r.y)+0.05f,r.z),w)*(fr*gl*1.2f)+lightsAt(F,p,h.n,r,0.9f*gl)*0.030f; } }
  else cif(h.kind==K_BOX){
    foreach_unique(i in h.id){ const uniform BoxObj * uniform B=&F->box[i]; vec3 bc=V3(B->r,B->g,B->b); bool fx=abs(h.n.x)>0.5f; float nv=max(abs(dot(d,h.n)),0.05f);
      float u=fx?p.z-B->cz:p.x-B->cx,hw=fx?B->hz:B->hx,y=p.y-B->y0; float pu=pxd/nv,pv=pxd; float top=B->y1-p.y;
      if(h.n.y>0.5f){ c=bc*(B->gain*1.6f); }
      else { float fl=aabox(frc(y/0.42f),0.30f,pv/0.42f),fi=aabox(frc(u/0.75f+100),0.36f,pu/0.75f); float hc=h3((int)floor(u/0.75f+100),(int)floor(y/0.42f),i*77+5);
        float ed=sat((0.16f-(hw-abs(u)))/max(pu,0.03f)+0.5f);
        if(B->kind==1){ float run=xp(-6.f*frc(F->time*1.1f-y*0.045f)); float hgt=sat(y/(B->y1-B->y0)); bool sign=!fx&&top>0.84f&&top<3.7f; vec3 hot=mix3(bc,V3(1.f,.62f,.30f),hgt*hgt*0.8f); c=hot*(B->gain*((sign?0.03f:fl*fi*(0.22f+0.55f*hc+1.1f*run)*(0.35f+0.95f*hgt))+ed*1.9f+0.05f)); c=c+V3(1.f,.80f,.55f)*(B->gain*2.6f*xp(-top*2.6f)); }
        else { bool sign=!fx&&top>0.84f&&top<3.7f; c=bc*(B->gain*((sign?0.02f:fl*fi*(hc<0.55f?0.25f+0.6f*hc:0.05f))+ed*0.8f+0.04f)); c=c+bc*(B->gain*1.5f*xp(-top*3.0f)); }
        c=c+lightsAt(F,p,h.n,d,0)*0.02f; } } }
  else { foreach_unique(i in h.id){ const uniform TextObj * uniform T=&F->text[i];
      if(T->kind==1){ // unlit monolith: dark steel panels, tiny service lights, lit only by the back light + fog
        vec3 g=textGrad(F,S,T,p); vec3 n=h.kind==K_SIDE?V3(g.x,g.y,0):h.n; float sd=sdfT(F,S,T,p.x,p.y,p.z); 
        if(h.kind==K_FRONT){ float b=sat(1+sd/0.55f); n=norm(V3(g.x*b*1.4f,g.y*b*1.4f,-1)); }
        float pu=pxd; float px=p.x/1.3f,py=p.y/1.3f,pz=p.z/1.3f; float a=h.kind==K_SIDE?pz:px; float gr=max(gline(a,0.02f,pu/1.3f),gline(py,0.02f,pu/1.3f)); float pn=h3((int)floor(a),(int)floor(py),11);
        vec3 L=norm(L3(F->backP)-p); vec3 r=d-n*(2*dot(d,n)); float dl=max(0.f,dot(n,L)); float sp=pw_(max(0.f,dot(r,L)),18.f);
        float up=0.5f+0.5f*n.y; c=V3(.020f,.027f,.042f)*(0.35f+0.9f*up)*(0.75f+0.5f*pn)*(1-0.6f*gr); c=c+L3(F->backC)*((dl*0.07f+sp*0.5f)*F->backI*0.012f);
        c=c+nightSky(F,S,p,V3(r.x,abs(r.y),r.z),0)*(0.10f+0.35f*pw_(1-abs(dot(d,n)),3.f));
        float sx=p.x/0.65f,sy=p.y/0.65f; float hs=h3((int)floor(sx),(int)floor(sy),3); float dq=(frc(sx)-0.5f)*(frc(sx)-0.5f)+(frc(sy)-0.5f)*(frc(sy)-0.5f);
        if(h.kind==K_FRONT&&hs>0.996f) c=c+V3(1.f,.10f,.05f)*(xp(-dq*50)*3.0f*(0.35f+0.65f*sat(sin(F->time*3.4f+hs*900)+0.4f)));
        c=c+lightsAt(F,p,n,r,0.5f)*0.05f;
        if(T->dis>0){ float q=xp(sd*1.6f); c=c+V3(1.f,.36f,.08f)*(q*7.f*sat(T->dis*4)); } }
      else if(h.kind==K_FLAT){ c=V3(T->er,T->eg,T->eb); }
      else { float sd=sdfT(F,S,T,p.x,p.y,p.z); vec3 E=V3(T->er,T->eg,T->eb),D=V3(T->sr,T->sg,T->sb);
        if(h.kind==K_FRONT){ uniform float g=0.42f; float gr=max(gline(p.x/g,0.07f,pxd/g),gline(p.y/g,0.07f,pxd/g)); float pn=h3((int)floor(p.x/g),(int)floor(p.y/g),7); float yy=sat((p.y-T->y0)/(T->y1-T->y0));
          vec3 G=mix3(V3(1.f,.50f,.22f),V3(1,1,1),sat(yy*1.5f)); c=V3(E.x*G.x,E.y*G.y,E.z*G.z)*((0.80f+0.34f*yy)*(1-0.34f*gr)*(0.86f+0.22f*pn)); c=c+D*(1.0f*xp(sd*2.6f)); }
        else { float zz=(p.z-T->z)/T->dep; float gr=gline(p.z/0.6f,0.10f,pxd/0.6f); c=D*((1.15f-0.85f*zz)*(1-0.5f*gr)); } } } }
  return c;
}
static noinline vec3 fogApply(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 c,vec3 o,vec3 d,float t){
  uniform float k=1/F->fogH; float a=F->fogD*xp(-max(o.y,0.f)*k),x=d.y*k; float tt=min(t,1200.f); float od=a*(abs(x*tt)<1e-3f?tt:(1-xp(-x*tt))/x);
  float tm=min(tt,90.f); float m=0; for(uniform int i=1;i<=3;i++){ float q=tm*(0.27f*i); float y=o.y+d.y*q; m+=tex2(S->n2,(o.x+d.x*q)*0.009f+F->time*0.006f,(o.z+d.z*q)*0.009f+y*0.013f); }
  od*=0.45f+1.1f*m*0.3333f*1.0f; float T=xp(-od); float w=waveAt(F,o.x+d.x*min(tt,60.f),o.z+d.z*min(tt,60.f));
  float up=sat(d.y*2.2f+0.25f); vec3 fc=mix3(mix3(L3(F->fogLo),L3(F->fogLo2),w),mix3(L3(F->fogHi),L3(F->fogHi2),w),up);
  c=c*T+fc*(1-T);
  // the shock wave is a travelling wall of light: ray vs. thin vertical cylinder shell
  for(uniform int i=0;i<F->nPulse;i++){ const uniform PulseO * uniform P=&F->pulse[i]; float ox=o.x-P->x,oz=o.z-P->z; float A=d.x*d.x+d.z*d.z+1e-6f,Bq=ox*d.x+oz*d.z,C=ox*ox+oz*oz-P->R*P->R; float D=Bq*Bq-A*C;
    if(D>0){ float q=sqrt(D),ia=1.f/A; for(uniform int s=0;s<2;s++){ float r=(-Bq+(s==0?-q:q))*ia; float y=o.y+d.y*r; if(r>0.3f&&r<t&&y>-0.5f){ float gr=min(P->R/(q*ia*A+0.02f*P->R),5.f); float n=0.55f+0.9f*tex2(S->n2,(o.x+d.x*r)*0.013f,(o.z+d.z*r)*0.013f+y*0.02f); c=c+V3(1.f,.40f,.11f)*(P->amp*0.26f*sat((r-18)*0.022f)*gr*n*(xp(-y*0.16f)+0.35f*xp(-y*0.035f))*xp(-r*F->fogD*0.5f)); } } } }
  for(uniform int i=0;i<F->nLight;i++){ const uniform LightObj * uniform L=&F->light[i]; if(L->fog>0){ vec3 l=V3(L->x-o.x,L->y-o.y,L->z-o.z); float b=dot(l,d); float q=sqrt(max(dot(l,l)-b*b,0.f)+L->rad2*0.5f); float I=(atan((tt-b)/q)+atan(b/q))/q; c=c+V3(L->r,L->g,L->b)*(I*L->fog*xp(-0.35f*F->fogD*max(b,0.f))); } }
  for(uniform int i=0;i<F->nGlow;i++){ const uniform GlowP * uniform G=&F->glow[i]; vec3 l=V3(G->x-o.x,G->y-o.y,G->z-o.z); float b=dot(l,d); if(b>0&&b<t){ float q=max(dot(l,l)-b*b,0.f)/(G->rad*G->rad); c=c+V3(G->r,G->g,G->b)*(xp(-q)+0.05f/(1+q)); } }
  return c;
}
static noinline vec3 shafts(const uniform Frame * uniform F,const uniform Scene * uniform S,vec3 o,vec3 d,float t,float xi,uniform int N){
  vec3 L=L3(F->backP); const uniform TextObj * uniform T=&F->text[F->backText]; float tm=min(t,150.f); float dt=tm/N; float acc=0; uniform float zt=T->z+T->dep*0.5f;
  
#pragma nounroll
for(uniform int i=0;i<N;i++){ float q=(i+xi)*dt; vec3 p=o+d*q; vec3 l=L-p; float d2=dot(l,l); float vis=1;
    if(p.z<zt){ float k=(zt-p.z)/l.z; float s=sdfT(F,S,T,p.x+l.x*k,p.y+l.y*k,zt); vis=sstep(-0.3f,0.9f,s)*(0.20f+0.80f*sstep(T->z-30,T->z-1,p.z)*sstep(-0.5f,3.f,s)); }
    float m=0.35f+1.3f*tex2(S->n2,p.x*0.012f+F->time*0.01f,p.y*0.02f+p.z*0.008f); acc+=vis*m*hg(dot(d,l)*rsqrt(d2),0.55f)/(d2+160)*xp(-p.y*0.018f)*dt; }
  return L3(F->backC)*(acc*F->backI);
}
export void render_city(const uniform Frame * uniform F,const uniform Scene * uniform S,uniform int x0,uniform int y0,uniform int x1,uniform int y1,uniform float out[],uniform float dep[]){
  uniform float pxa=2*F->tanH/F->H; uniform float inv=1.f/F->spp;
  foreach(y=y0...y1,x=x0...x1){
    unsigned int hs=hashu((unsigned int)(x+y*5000)+(unsigned int)F->seed*2654435u); float b0=h1(hs+1),b1=h1(hs+2),b2=h1(hs+3),b3=h1(hs+4); vec3 acc={0,0,0}; float z=0;
    
#pragma nounroll
    for(uniform int s=0;s<F->spp;s++){
      vec3 o,d; float tj=(s+frc(b2+s*0.618034f))*inv; camera(F,x+frc(b0+s*0.7548777f),y+frc(b1+s*0.5698403f),tj,o,d);
      Hit h; traceScene(F,S,o,d,h,190); vec3 ro,rd; float rw; float xi=frc(b3+s*0.754877f);
      vec3 c=shade(F,S,o,d,h,h.t*pxa,xi,ro,rd,rw);
      cif(rw>0){ Hit g; traceScene(F,S,ro,rd,g,90); vec3 a,b; float e; vec3 r=shade(F,S,ro,rd,g,(h.t+g.t)*pxa*1.5f,xi,a,b,e); r=fogApply(F,S,r,ro,rd,g.t)+beams(F,S,ro,rd,g.t); if(F->backI>0) r=r+shafts(F,S,ro,rd,g.t,xi,7); c=c+r*rw; }
      c=fogApply(F,S,c,o,d,h.t)*halo(F,S,o,d,h.t)+beams(F,S,o,d,h.t); if(F->backI>0) c=c+shafts(F,S,o,d,h.t,xi,14);
      if(F->wisp>0){ for(uniform int i=2;i>=0;i--){ uniform float D=i==0?15.f:(i==1?48.f:130.f),fs=i==0?0.0085f:(i==1?0.0052f:0.0030f); vec3 q=(o+d*D)*fs; float u=q.x+q.y*0.30f+i*0.37f,v=q.z+q.y*1.15f+i*0.61f;
        float n=tex2(S->n2,u,v)*0.62f+tex2(S->n2,u*3.1f,v*3.1f)*0.26f+tex2(S->n2,u*8.3f,v*8.3f)*0.12f; float m=tex2(S->n2,u+0.022f,v+0.035f)*0.62f+tex2(S->n2,u*3.1f+0.05f,v*3.1f+0.08f)*0.26f+0.06f;
        float a=sstep(1.00f-1.15f*F->wisp,1.34f-1.15f*F->wisp,n+0.08f+0.05f*i); c=mix3(c,L3(F->wispC)*clamp(0.62f+2.6f*(n-m),0.18f,1.7f),a); } }
      if(F->seed<0&&(bad(c.x)||bad(c.y)||bad(c.z))) c=V3(100+h.kind,0,0); acc=acc+clean(c,F->seed<0?1000.f:14.f); if(s==0) z=h.kind==K_WATER?-h.t:h.t;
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
