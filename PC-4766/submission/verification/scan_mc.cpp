#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>
struct V { double x,y,z; };
static inline double dot(const V&a,const V&b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(const V&a,const V&b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline double nrm(const V&a){return std::sqrt(dot(a,a));}
static inline V add(const V&a,const V&b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V mul(double q,const V&a){return {q*a.x,q*a.y,q*a.z};}
static inline V unit(const V&a){double q=nrm(a);return {a.x/q,a.y/q,a.z/q};}
static int exact_scan(const std::vector<V>& a){
 const double H=.8, TOL=2e-12; const int n=(int)a.size();
 std::vector<V> cand; cand.reserve(2+4*n*n); for(auto q:a)cand.push_back(q);
 for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){
  const V &u=a[i],&v=a[j]; double c=dot(u,v),q=1-c*c; if(q<1e-15)continue; V cr=cross(u,v);
  for(int sign: {-1,1}){
   // base solves w.u=H, w.v=sign*H; offset is along cr.
   V base=mul(H/q, add(mul(1-sign*c,u),mul(sign-c,v))); double rem=1-dot(base,base); if(rem < -TOL) continue;
   double off=std::sqrt(std::max(0.0,rem)/q); for(int ds:{-1,1}) cand.push_back(add(base,mul(ds*off,cr)));
  }
 }
 int best=0;
 for(const V&w0:cand){ V w=unit(w0); int k=0; for(const V&a0:a) if(std::abs(dot(w,a0))>=H-TOL)k++; if(k>best)best=k; }
 return best;
}
static std::vector<V> random_axes(int n,std::mt19937_64 &gen){
 std::normal_distribution<double> gauss(0.0,1.0); std::vector<V>a; a.reserve(n);
 for(int i=0;i<n;i++){V q{gauss(gen),gauss(gen),gauss(gen)};a.push_back(unit(q));} return a;
}
static void run(int n,int reps,uint64_t seed){
 std::mt19937_64 gen(seed); std::vector<int> hist(n+1,0); int ge25=0,ge46=0; int bestmin=n,bestmax=0; long long sum=0;
 for(int r=0;r<reps;r++){int m=exact_scan(random_axes(n,gen));hist[m]++;sum+=m;bestmin=std::min(bestmin,m);bestmax=std::max(bestmax,m);if(m>=25)ge25++;if(m>=46)ge46++;}
 std::cout<<"{\"n\":"<<n<<",\"reps\":"<<reps<<",\"seed\":"<<seed<<",\"min\":"<<bestmin<<",\"max\":"<<bestmax<<",\"mean\":"<<std::setprecision(12)<<(double)sum/reps<<",\"ge25\":"<<ge25<<",\"ge46\":"<<ge46<<",\"histogram\":{";
 bool first=true;for(int k=0;k<=n;k++)if(hist[k]){if(!first)std::cout<<",";first=false;std::cout<<"\""<<k<<"\":"<<hist[k];}std::cout<<"}}"<<std::endl;
}
int main(int argc,char**argv){int reps=argc>1?std::atoi(argv[1]):2000;run(64,reps,4766601);run(141,reps,4766602);}
