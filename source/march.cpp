// SPDX-License-Identifier: AGPL-3.0-or-later
// Sphere-traces a scene of smooth-blended primitives; writes group id + ray length per pixel.
#include <cstdio>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
using namespace std;
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(V a){return sqrtf(dot(a,a));}
struct P{float f[25];V v(int i)const{return{f[3+i],f[4+i],f[5+i]};}float s(int i)const{return f[3+i];}};
struct G{int id;vector<P>p;V c;float r;};
static float prim(const P&q,V p){
  int t=(int)q.f[1];float d=0;
  if(t==0){V a=q.v(0),b=q.v(3);float r1=q.s(6),r2=q.s(7);V ba=b-a;float l2=dot(ba,ba),rr=r1-r2,a2=l2-rr*rr,il2=1/l2;V pa=p-a;
    float y=dot(pa,ba),z=y-l2;V xx=pa*l2-ba*y;float x2=dot(xx,xx),y2=y*y*l2,z2=z*z*l2;
    float k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
    if((z>0?1:-1)*a2*z2>k)d=sqrtf(x2+z2)*il2-r2;
    else if((y>0?1:-1)*a2*y2<k)d=sqrtf(x2+y2)*il2-r1;
    else d=(sqrtf(x2*a2*il2)+y*rr)*il2-r1;
  }else if(t==1||t==2){V o=p-q.v(0);V l={dot(o,q.v(3)),dot(o,q.v(6)),dot(o,q.v(9))};V r=q.v(12);
    if(t==1){V a={l.x/r.x,l.y/r.y,l.z/r.z},b={a.x/r.x,a.y/r.y,a.z/r.z};float k0=len(a),k1=len(b);d=k1<1e-6?-min(r.x,min(r.y,r.z)):k0*(k0-1)/k1;}
    else{float e=q.s(15);V a={fabsf(l.x)-r.x+e,fabsf(l.y)-r.y+e,fabsf(l.z)-r.z+e};V m={max(a.x,0.f),max(a.y,0.f),max(a.z,0.f)};d=len(m)+min(max(a.x,max(a.y,a.z)),0.f)-e;}
  }else if(t==3){V a=q.v(0),b=q.v(3);float r=q.s(6),e=q.s(7);V ba=b-a;float L=len(ba);ba=ba*(1/L);V o=p-(a+b)*.5f;float h=dot(o,ba);V w=o-ba*h;
    float dx=len(w)-r+e,dy=fabsf(h)-L/2+e;d=min(max(dx,dy),0.f)+hypotf(max(dx,0.f),max(dy,0.f))-e;
  }else if(t==5){ // oriented tapered capsule slab: c, R, L, r1, r2, h; runs along local y, thickness along local z
    V o=p-q.v(0);V l={dot(o,q.v(3)),dot(o,q.v(6)),dot(o,q.v(9))};float L=q.s(12),r1=q.s(13),r2=q.s(14),h=q.s(15),e=.006f;
    float u=min(max(l.y/L,0.f),1.f),dx=hypotf(l.x,l.y-L*u)-(r1+(r2-r1)*u)+e,dy=fabsf(l.z-h/2)-h/2+e;
    d=min(max(dx,dy),0.f)+hypotf(max(dx,0.f),max(dy,0.f))-e;
  }else{ // slab: tapered capsule footprint extruded from z=a.z up by h
    V a=q.v(0),b=q.v(3);float r1=q.s(6),r2=q.s(7),h=q.s(8);float bx=b.x-a.x,by=b.y-a.y,L2=bx*bx+by*by;
    float u=((p.x-a.x)*bx+(p.y-a.y)*by)/L2;u=min(max(u,0.f),1.f);float e=.006f;
    float dx=hypotf(p.x-a.x-bx*u,p.y-a.y-by*u)-(r1+(r2-r1)*u)+e,dy=fabsf(p.z-a.z-h/2)-h/2+e;
    d=min(max(dx,dy),0.f)+hypotf(max(dx,0.f),max(dy,0.f))-e;}
  if(q.f[20]>0)d=max(d,dot({q.f[21],q.f[22],q.f[23]},p)-q.f[24]);
  return d;}
static inline float smin(float a,float b,float k){if(k<=0)return min(a,b);float h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*h*k/6;}
// f[19]>0 marks a primitive that continues the previous strand: strands are closed first, then blended with k.
static float group(const G&g,V p){float d=1e9,s=1e9,ks=0;bool any=false;
  for(auto&q:g.p){float e=prim(q,p);if(q.f[19]>0){s=min(s,e);continue;}
    if(s<1e8){d=any?smin(d,s,ks):s;any=true;}s=e;ks=q.f[2];}
  return any?smin(d,s,ks):s;}
int main(int c,char**v){ // in out
  FILE*f=fopen(v[1],"rb");int n,W,ns;float cam[12];float foc;
  if(fread(&n,4,1,f)+fread(&W,4,1,f)+fread(&ns,4,1,f)+fread(cam,4,12,f)+fread(&foc,4,1,f)!=16)return 1;
  vector<G>gs;for(int i=0;i<n;i++){P q;if(fread(q.f,4,25,f)!=25)return 1;int id=(int)q.f[0];G*g=0;for(auto&x:gs)if(x.id==id)g=&x;if(!g){gs.push_back({id,{},{0,0,0},0});g=&gs.back();}g->p.push_back(q);}
  vector<float>st(ns*7);if(ns&&fread(st.data(),4,ns*7,f)!=(size_t)ns*7)return 1;fclose(f);
  for(auto&g:gs){vector<pair<V,float>>b;for(auto&q:g.p){int t=(int)q.f[1];if(t==5)b.push_back({q.v(0),q.s(12)+q.s(14)+q.s(15)});else if(t==1||t==2)b.push_back({q.v(0),t==1?max(q.s(12),max(q.s(13),q.s(14))):len(q.v(12))});
      else{V a=q.v(0),e=q.v(3);float r=t==3?q.s(6):max(q.s(6),q.s(7))+(t==4?.05f:0);b.push_back({(a+e)*.5f,len(e-a)/2+r});}}
    V m={0,0,0};for(auto&x:b)m=m+x.first;m=m*(1.f/b.size());g.c=m;for(auto&x:b)g.r=max(g.r,len(x.first-m)+x.second);g.r+=.012f;}
  V o={cam[0],cam[1],cam[2]},R={cam[3],cam[4],cam[5]},U={cam[6],cam[7],cam[8]},F={cam[9],cam[10],cam[11]};
  vector<float>D(W*W,1e3);vector<int>I(W*W,0);atomic<int>row(0);vector<thread>T;
  for(int t=0;t<(int)thread::hardware_concurrency();t++)T.emplace_back([&]{int y;while((y=row++)<W)for(int x=0;x<W;x++){
    V d=F*foc+R*((x+.5f)/W*2-1)+U*(1-(y+.5f)/W*2);d=d*(1/len(d));
    float best=1e3;int id=0;
    for(auto&g:gs){V oc=o-g.c;float b=dot(oc,d),q=dot(oc,oc)-g.r*g.r,h=b*b-q;if(h<0)continue;h=sqrtf(h);float s=max(-b-h,0.f),e=min(-b+h,best);
      for(int i=0;i<220&&s<e;i++){float z=group(g,o+d*s);if(z<.0003f){best=s;id=g.id;break;}s+=z*.85f;}}
    D[y*W+x]=best;I[y*W+x]=id;}});
  for(auto&t:T)t.join();
  vector<float>H(ns*3);for(int i=0;i<ns;i++){float*s=&st[i*7];V p={s[1],s[2],s[3]},d={s[4],s[5],s[6]};for(auto&g:gs)if(g.id==(int)s[0]){float a=0;for(int j=0;j<200&&a<.6f;j++){float z=group(g,p+d*a);if(z<.0003f)break;a+=z*.85f;}p=p+d*a;}H[i*3]=p.x;H[i*3+1]=p.y;H[i*3+2]=p.z;}
  f=fopen(v[2],"wb");fwrite(I.data(),4,W*W,f);fwrite(D.data(),4,W*W,f);fwrite(H.data(),4,ns*3,f);fclose(f);}
