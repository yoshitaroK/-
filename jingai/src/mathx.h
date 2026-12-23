// 基本の数学・乱数・ノイズ
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <vector>
#include <string>
#include <functional>
#include <omp.h>

constexpr float PI = 3.14159265358979f, TAU = 6.28318530717959f;

struct vec2 { float x=0,y=0; };
struct vec3 { float x=0,y=0,z=0;
  vec3()=default; constexpr vec3(float a,float b,float c):x(a),y(b),z(c){} explicit constexpr vec3(float a):x(a),y(a),z(a){}
  float& operator[](int i){return (&x)[i];} float operator[](int i)const{return (&x)[i];}
};
inline vec2 operator+(vec2 a,vec2 b){return {a.x+b.x,a.y+b.y};}
inline vec2 operator-(vec2 a,vec2 b){return {a.x-b.x,a.y-b.y};}
inline vec2 operator*(vec2 a,float s){return {a.x*s,a.y*s};}
inline float dot(vec2 a,vec2 b){return a.x*b.x+a.y*b.y;}
inline float length(vec2 a){return sqrtf(dot(a,a));}
inline vec3 operator+(vec3 a,vec3 b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
inline vec3 operator-(vec3 a,vec3 b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
inline vec3 operator-(vec3 a){return {-a.x,-a.y,-a.z};}
inline vec3 operator*(vec3 a,vec3 b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
inline vec3 operator*(vec3 a,float s){return {a.x*s,a.y*s,a.z*s};}
inline vec3 operator*(float s,vec3 a){return a*s;}
inline vec3 operator/(vec3 a,float s){return a*(1.f/s);}
inline vec3& operator+=(vec3&a,vec3 b){a=a+b;return a;}
inline vec3& operator-=(vec3&a,vec3 b){a=a-b;return a;}
inline vec3& operator*=(vec3&a,float s){a=a*s;return a;}
inline float dot(vec3 a,vec3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline vec3 cross(vec3 a,vec3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float length(vec3 a){return sqrtf(dot(a,a));}
inline vec3 normalize(vec3 a){float l=length(a);return l>1e-20f?a*(1.f/l):vec3(0,1,0);}
inline float clampf(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);}
inline float mix(float a,float b,float t){return a+(b-a)*t;}
inline vec3 mix(vec3 a,vec3 b,float t){return a+(b-a)*t;}
inline float smooth(float a,float b,float x){float t=clampf((x-a)/(b-a));return t*t*(3-2*t);}
inline float smoother(float a,float b,float x){float t=clampf((x-a)/(b-a));return t*t*t*(t*(t*6-15)+10);}
inline float linstep(float a,float b,float x){return clampf((x-a)/(b-a));}
inline float fractf(float x){return x-floorf(x);}
inline float sqr(float x){return x*x;}
inline float expImpulse(float x,float k){float h=k*x;return h*expf(1-h);}

// --- 行列(回転3x3+平行移動) ---
struct mat3 { vec3 c0{1,0,0},c1{0,1,0},c2{0,0,1}; };
inline vec3 operator*(const mat3&m,vec3 v){return m.c0*v.x+m.c1*v.y+m.c2*v.z;}
inline mat3 operator*(const mat3&a,const mat3&b){return {a*b.c0,a*b.c1,a*b.c2};}
inline mat3 transpose(const mat3&m){return {{m.c0.x,m.c1.x,m.c2.x},{m.c0.y,m.c1.y,m.c2.y},{m.c0.z,m.c1.z,m.c2.z}};}
inline mat3 rotAxis(vec3 a,float t){a=normalize(a);float c=cosf(t),s=sinf(t),k=1-c;
  return {{c+a.x*a.x*k,a.x*a.y*k+a.z*s,a.x*a.z*k-a.y*s},{a.x*a.y*k-a.z*s,c+a.y*a.y*k,a.y*a.z*k+a.x*s},{a.x*a.z*k+a.y*s,a.y*a.z*k-a.x*s,c+a.z*a.z*k}};}
inline mat3 rotX(float t){return rotAxis({1,0,0},t);} inline mat3 rotY(float t){return rotAxis({0,1,0},t);} inline mat3 rotZ(float t){return rotAxis({0,0,1},t);}
inline mat3 basisFrom(vec3 y,vec3 hint){ // y軸を与えて直交基底
  y=normalize(y); vec3 x=normalize(cross(y,hint)); vec3 z=cross(x,y); return {x,y,z};}
struct xform { mat3 R; vec3 t; float s=1; vec3 operator()(vec3 p)const{return R*(p*s)+t;} vec3 dir(vec3 v)const{return R*v;} };
inline xform operator*(const xform&a,const xform&b){return {a.R*b.R,a.R*(b.t*a.s)+a.t,a.s*b.s};}

// --- 乱数 ---
inline uint32_t hashu(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
inline float hashf(uint32_t x){return (hashu(x)>>8)*(1.f/16777216.f);}
inline float hash2(uint32_t a,uint32_t b){return hashf(a*0x9E3779B1u ^ hashu(b+0x51ab1u));}
struct Rng { uint64_t s; explicit Rng(uint64_t seed=1){s=seed*0x9E3779B97F4A7C15ull+0x1234567ull; next(); next();}
  uint32_t next(){ s=s*6364136223846793005ull+1442695040888963407ull; uint32_t x=((s>>18u)^s)>>27u; uint32_t r=s>>59u; return (x>>r)|(x<<((-r)&31)); }
  float f(){return (next()>>8)*(1.f/16777216.f);} float f(float a,float b){return a+(b-a)*f();}
  float gauss(){float u=f()+1e-7f,v=f();return sqrtf(-2*logf(u))*cosf(TAU*v);}
  vec3 dir(){float z=f(-1,1),a=f(0,TAU),r=sqrtf(std::max(0.f,1-z*z));return {r*cosf(a),r*sinf(a),z};}
  vec3 gauss3(){return {gauss(),gauss(),gauss()};}
};

// --- 勾配ノイズ ---
inline float grad3(uint32_t h,float x,float y,float z){ h&=15; float u=h<8?x:y, v=h<4?y:(h==12||h==14?x:z); return ((h&1)?-u:u)+((h&2)?-v:v);}
inline float noise3(vec3 p){
  float fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z); int X=(int)fx,Y=(int)fy,Z=(int)fz; float x=p.x-fx,y=p.y-fy,z=p.z-fz;
  auto H=[&](int i,int j,int k){return hashu((uint32_t)(X+i)*73856093u ^ (uint32_t)(Y+j)*19349663u ^ (uint32_t)(Z+k)*83492791u);};
  auto F=[](float t){return t*t*t*(t*(t*6-15)+10);}; float u=F(x),v=F(y),w=F(z);
  float a=mix(mix(grad3(H(0,0,0),x,y,z),grad3(H(1,0,0),x-1,y,z),u),mix(grad3(H(0,1,0),x,y-1,z),grad3(H(1,1,0),x-1,y-1,z),u),v);
  float b=mix(mix(grad3(H(0,0,1),x,y,z-1),grad3(H(1,0,1),x-1,y,z-1),u),mix(grad3(H(0,1,1),x,y-1,z-1),grad3(H(1,1,1),x-1,y-1,z-1),u),v);
  return mix(a,b,w);
}
inline float fbm3(vec3 p,int oct,float gain=.5f,float lac=2.03f){float a=1,s=0;for(int i=0;i<oct;i++){s+=a*noise3(p);p=p*lac+vec3(17.1f,3.7f,9.2f);a*=gain;}return s;}
inline vec3 noiseV(vec3 p){return {noise3(p),noise3(p+vec3(31.4f,17.7f,5.1f)),noise3(p+vec3(-11.3f,43.9f,27.3f))};}
inline vec3 curl(vec3 p,float e=.05f){ // 発散しない流れ
  vec3 dx0=noiseV(p-vec3(e,0,0)),dx1=noiseV(p+vec3(e,0,0)),dy0=noiseV(p-vec3(0,e,0)),dy1=noiseV(p+vec3(0,e,0)),dz0=noiseV(p-vec3(0,0,e)),dz1=noiseV(p+vec3(0,0,e));
  float k=1.f/(2*e); return {((dy1.z-dy0.z)-(dz1.y-dz0.y))*k,((dz1.x-dz0.x)-(dx1.z-dx0.z))*k,((dx1.y-dx0.y)-(dy1.x-dy0.x))*k};}

// --- SDF部品 ---
inline float smin(float a,float b,float k){float h=std::max(k-fabsf(a-b),0.f)/k;return std::min(a,b)-h*h*k*.25f;}
inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
inline float sdEll(vec3 p,vec3 r){float k0=length(vec3(p.x/r.x,p.y/r.y,p.z/r.z)),k1=length(vec3(p.x/(r.x*r.x),p.y/(r.y*r.y),p.z/(r.z*r.z)));return k0*(k0-1)/std::max(k1,1e-6f);}
inline float sdCap(vec3 p,vec3 a,vec3 b,float ra,float rb){vec3 pa=p-a,ba=b-a;float h=clampf(dot(pa,ba)/dot(ba,ba));return length(pa-ba*h)-mix(ra,rb,h);}
inline float sdBez(vec3 p,vec3 a,vec3 b,vec3 c,float ra,float rb,float rc,int n=8){float d=1e9;vec3 q=a;float r0=ra;for(int i=1;i<=n;i++){float t=(float)i/n;vec3 s=mix(mix(a,b,t),mix(b,c,t),t);float r1=t<.5f?mix(ra,rb,t*2):mix(rb,rc,t*2-1);d=std::min(d,sdCap(p,q,s,r0,r1));q=s;r0=r1;}return d;}
