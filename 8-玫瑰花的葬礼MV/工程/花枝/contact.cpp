// Local projections of curved petal hulls. All distances are metres.
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <array>
using namespace std;
struct P {
 float x,y,z;
 P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 P operator*(float b)const{return {x*b,y*b,z*b};}
 float dot(P b)const{return x*b.x+y*b.y+z*b.z;}
 float sq()const{return dot(*this);}
};
struct Leaf{ P p;float r,az,el,spin,col,seed,light,cup,metal; };
struct Ball{P c;float r;};
struct Hull{
 P n;float R;
 float span(P d)const{
    // Upper bound on the distance along d. All radial rings inside the rim
    // are included. The difference between the two sides is the cupped lip.
    float v=n.dot(d);
    float radial=sqrtf(max(0.f,1-v*v))*1.125f;
    return min(1.245f,radial+max(.71f*v,-.32f*v))*R;
 }
};
static inline int H(int i,int j,int k){
 return (uint32_t(i)*73856093u^uint32_t(j)*19349663u^uint32_t(k)*83492791u)&32767;
}
extern "C" void keepapart(Leaf *p,int n,Ball *lock,int nlock,float floorY,int deck,int loops, float*record){
 if(!n)return;
 vector<int> next(n);
 vector<Hull> h(n);
 vector<float> ratio(n,1.f);
 float big=0.f;
 for(int i=0;i<n;i++){
    float c=cosf(p[i].el);h[i]={{sinf(p[i].az)*c,sinf(p[i].el),cosf(p[i].az)*c},p[i].r};
    big=max(big,p[i].r);
 }
 const float cell=max(.036f,2.50f*big+.0006f);
 const float freq=1/cell;
 // The band has thousands of petals anchored to moving instruments. Reject
 // groups whose expanded bounds cannot touch this leaf. Preserve the original
 // processing order inside every block, including any displacement in a block.
 constexpr int stride=32;
 struct Bounds { P a,b; };
 std::vector<Bounds> boxes;
 if(nlock>=stride*6){
   boxes.resize((nlock+stride-1)/stride);
   for(int k=0;k<nlock;k++){
     auto b=lock[k]; P e={b.r+.0001f,b.r+.0001f,b.r+.0001f};
     P lo=b.c-e, hi=b.c+e;auto &g=boxes[k/stride];
     if(k%stride==0){g={lo,hi};}
     else{
       g.a={min(g.a.x,lo.x),min(g.a.y,lo.y),min(g.a.z,lo.z)};
       g.b={max(g.b.x,hi.x),max(g.b.y,hi.y),max(g.b.z,hi.z)};
     }
   }
 }
 int occupied=0,residual=0;
 int grid[32768];
 for(int pass=0;pass<=loops;pass++){
    bool last=(pass==loops);
    fill(grid,grid+32768,-1);
    for(int i=0;i<n;i++){
       auto &a=p[i];auto &x=a.p;
       if(a.r<.0001f)continue;
       for(int k=0;k<nlock;k++){
         if(!boxes.empty() && k%stride==0){
           const auto &box=boxes[k/stride]; const float r=a.r*1.248f;
           if(x.x+r<box.a.x||x.x-r>box.b.x||x.y+r<box.a.y||x.y-r>box.b.y||x.z+r<box.a.z||x.z-r>box.b.z){
             k+=stride-1; continue;
           }
         }
         auto b=lock[k];
         P u=x-b.c;
         float minimum=b.r+a.r*1.248f;
         if(u.sq()<minimum*minimum){
           float l=sqrtf(u.sq());
           if(l<.0001f){u={.001f,0,0};l=.001f;}
           x=b.c+u*(minimum/l);
         }
       }
       if(deck){
         x.x=clamp(x.x,-1.18f,1.18f);
         float ht=(x.z+1.25f*a.r<1.5f)?0.f:-clamp(ceilf((x.z-1.25f*a.r-1.5f)/.33f),0.f,18.f)*.155f;
         x.y=max(x.y,ht+.008f+h[i].span({0,-1,0}));
       }else if(x.y<floorY+2.f*big)x.y=max(x.y,floorY+h[i].span({0,-1,0})+.001f);
       const int v=int(floor(x.x*freq)),w=int(floor(x.y*freq)),z=int(floor(x.z*freq));
       for(int dv=-1;dv<=1;dv++)for(int dw=-1;dw<=1;dw++)for(int dz=-1;dz<=1;dz++){
        for(int j=grid[H(v+dv,w+dw,z+dz)];j!=-1;j=next[j]){
          auto &b=p[j];P u=x-b.p;
          float mx=(b.r+a.r)*1.246f;
          if(u.sq()>=mx*mx)continue;
          float l=sqrtf(u.sq());
          if(l<.00001f){u={.00001f,0,0};l=.00001f;}
          P d=u*(1/l);
          float m=h[i].span(d*(-1))+h[j].span(d);
          if(l>=m || m<.00001f)continue;
          if(last){
             float k=max(.0f,.999f*l/m);
             ratio[i]=min(k,ratio[i]);ratio[j]=min(k,ratio[j]);
             residual++;
          }else{
             if(pass==0)occupied++;
             P push=d*((m-l)*.459f);
             x=x+push;b.p=b.p-push;
          }
        }
       }
       int hh=H(v,w,z);
       next[i]=grid[hh];grid[hh]=i;
    }
 }
 float after=0.f,total=0.f;
 for(int i=0;i<n;i++){
   total+=p[i].r; p[i].r*=ratio[i];after+=p[i].r;
 }
 record[0]+=occupied;record[1]+=residual;record[2]+=total;record[3]+=after;
}
