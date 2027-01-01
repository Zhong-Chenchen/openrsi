// Planar (two periodic directions) 1/r one-component plasma, uniform sheet.
// Energies in q^2/a, lengths in a = 1/sqrt(pi*n), kBT = 1/Gamma.
// Compile: g++ -O3 -std=c++17 -o mc mc.cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

constexpr double PI = 3.141592653589793238462643383279502884;
constexpr double CRYSTAL = -1.106102586715;
struct Vec { double x, y; };
struct K { double x,y,mag,weight,re=0.,im=0.; int ix,iy; };

struct MC {
    int nx,ny,n; double lx,ly,area,alpha,rcut2,gamma,step;
    std::vector<Vec> pos; std::vector<K> kval, measured;
    std::mt19937_64 rng; std::uniform_real_distribution<double> uni{0.,1.};
    std::vector<double> dre,dim;
    MC(int nx_, int ny_, double g, uint64_t seed) : nx(nx_),ny(ny_),n(nx_*ny_),gamma(g),rng(seed) {
        if(nx<2 || ny<2 || ny%2 || gamma<=0) throw std::invalid_argument("nx>=2, ny>=2 even, Gamma>0 required");
        const double b=std::sqrt(2*PI/std::sqrt(3.));
        lx=nx*b; ly=ny*b*std::sqrt(3.)/2.; area=lx*ly;
        alpha=4/std::min(lx,ly); double rc=4.5/alpha; rcut2=rc*rc;
        if(rc>=1.5*std::min(lx,ly)) throw std::invalid_argument("increase number of images");
        for(int j=0;j<ny;j++) for(int i=0;i<nx;i++)
            pos.push_back({(i+0.5*(j%2))*b,j*b*std::sqrt(3.)/2});
        // Half of reciprocal space, inversion supplies the other half.
        int kxmax=int(std::ceil(9*alpha*lx/(2*PI)));
        int kymax=int(std::ceil(9*alpha*ly/(2*PI)));
        for(int ix=0;ix<=kxmax;ix++) for(int iy=-kymax;iy<=kymax;iy++) {
            if(ix==0 && iy<=0) continue;
            double kx=2*PI*ix/lx,ky=2*PI*iy/ly,k=std::hypot(kx,ky);
            if(k>9*alpha) continue;
            kval.push_back({kx,ky,k,2*PI/area*std::erfc(k/(2*alpha))/k,0,0,ix,iy});
        }
        // Independent observable grid, beyond the reciprocal Ewald cutoff.
        int ixmax=int(std::ceil(7*lx/(2*PI))),iymax=int(std::ceil(7*ly/(2*PI)));
        for(int ix=0;ix<=ixmax;ix++) for(int iy=-iymax;iy<=iymax;iy++) {
            if(ix==0 && iy<=0) continue;
            double kx=2*PI*ix/lx,ky=2*PI*iy/ly,k=std::hypot(kx,ky);
            if(k<=7) measured.push_back({kx,ky,k,0,0,0,ix,iy});
        }
        for(auto &k:kval) for(const auto &p:pos) {
            double a=k.x*p.x+k.y*p.y; k.re+=std::cos(a); k.im+=std::sin(a);
        }
        dre.resize(kval.size()); dim.resize(kval.size()); step=1/std::sqrt(gamma);
        step=std::clamp(step,0.02,3.0);
    }
    double wrap(double d,double L) const { return d-L*std::nearbyint(d/L); }
    double short_pair(const Vec &a,const Vec &b) const {
        double dx=wrap(a.x-b.x,lx),dy=wrap(a.y-b.y,ly),sum=0.;
        for(int ix=-1;ix<=1;ix++) for(int iy=-1;iy<=1;iy++) {
            double x=dx+ix*lx,y=dy+iy*ly,rr=x*x+y*y;
            if(rr<rcut2) { double r=std::sqrt(rr); sum+=std::erfc(alpha*r)/r; }
        }
        return sum;
    }
    double energy() const {
        double result=-n*alpha/std::sqrt(PI)-n*n*std::sqrt(PI)/(area*alpha);
        for(int ix=-1;ix<=1;ix++) for(int iy=-1;iy<=1;iy++) {
            if(ix==0 && iy==0) continue;
            double rr=(ix*lx)*(ix*lx)+(iy*ly)*(iy*ly);
            if(rr<rcut2) { double r=std::sqrt(rr); result+=0.5*n*std::erfc(alpha*r)/r; }
        }
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) result+=short_pair(pos[i],pos[j]);
        for(const auto &k:kval) result+=k.weight*(k.re*k.re+k.im*k.im);
        return result;
    }
    double delta(int i,Vec p) {
        double de=0;
        for(int j=0;j<n;j++) if(j!=i) de+=short_pair(p,pos[j])-short_pair(pos[i],pos[j]);
        for(size_t l=0;l<kval.size();l++) {
            auto &k=kval[l]; double old=k.x*pos[i].x+k.y*pos[i].y, now=k.x*p.x+k.y*p.y;
            dre[l]=std::cos(now)-std::cos(old); dim[l]=std::sin(now)-std::sin(old);
            de+=k.weight*(2*(k.re*dre[l]+k.im*dim[l])+dre[l]*dre[l]+dim[l]*dim[l]);
        }
        return de;
    }
    bool move(int i,double &e) {
        Vec p{pos[i].x+step*(2*uni(rng)-1), pos[i].y+step*(2*uni(rng)-1)};
        p.x-=lx*std::floor(p.x/lx); p.y-=ly*std::floor(p.y/ly);
        double de=delta(i,p);
        if(de<=0 || uni(rng)<std::exp(-gamma*de)) {
            for(size_t j=0;j<kval.size();j++) { kval[j].re+=dre[j]; kval[j].im+=dim[j]; }
            pos[i]=p; e+=de; return true;
        }
        return false;
    }
    void sample(std::vector<double>& hist,std::vector<double>& sk,
                const std::vector<size_t>& chosen,std::vector<double>& paircheck,
                std::vector<double>& diskcheck,double dr) const {
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) {
            double dx=wrap(pos[i].x-pos[j].x,lx),dy=wrap(pos[i].y-pos[j].y,ly);
            double r=std::hypot(dx,dy); int bin=int(r/dr);
            if(bin<int(hist.size())) hist[bin]++;
            for(size_t l=0;l<chosen.size();l++) {
                const auto &k=measured[chosen[l]];
                paircheck[l]+=2*std::cos(k.x*dx+k.y*dy)/n;
                if(bin<int(hist.size())) diskcheck[l]+=2*std::cyl_bessel_j(0,k.mag*r)/n;
            }
        }
        for(size_t l=0;l<measured.size();l++) {
            double re=0,im=0; const auto &k=measured[l];
            for(const auto &p:pos) { double a=k.x*p.x+k.y*p.y; re+=std::cos(a);im+=std::sin(a); }
            sk[l]+=(re*re+im*im)/n;
        }
    }
};

int main(int argc,char**argv) try {
    if(argc!=10) {
        std::cerr << "usage: mc GAMMA NX NY SEED BURN_SWEEPS PROD_SWEEPS SAMPLE_STRIDE BLOCK_SWEEPS PREFIX\n";
        return 2;
    }
    double gamma=std::stod(argv[1]); int nx=std::stoi(argv[2]),ny=std::stoi(argv[3]);
    uint64_t seed=std::stoull(argv[4]); int burn=std::stoi(argv[5]),prod=std::stoi(argv[6]);
    int stride=std::stoi(argv[7]),block=std::stoi(argv[8]); std::string prefix=argv[9];
    if(burn<0 || prod<=0 || stride<=0 || block<=0 || prod%block || block%stride)
        throw std::invalid_argument("production must be multiple of block, block multiple of stride");
    MC m(nx,ny,gamma,seed); double e=m.energy(), e0=e;
    std::ofstream ef(prefix+"_energy.csv"),gf(prefix+"_g.csv"),sf(prefix+"_sk.csv"),jf(prefix+"_joint.csv");
    if(!ef || !gf || !sf || !jf) throw std::runtime_error("cannot open output");
    ef<<std::setprecision(15);gf<<std::setprecision(15);sf<<std::setprecision(15);jf<<std::setprecision(15);
    ef << "block,samples,e_per_particle,thermal_corrected,acceptance,step,energy_drift\n";
    gf << "block,samples,bin,r_low,r_high,g\n";
    sf << "block,samples,ix,iy,kx,ky,k,S\n";
    jf << "block,samples,ix,iy,k,S_density,S_pairs,disk_J0_pairs\n";
    const double dr=0.05; int bins=int(0.5*std::min(m.lx,m.ly)/dr);
    std::vector<double> hist(bins),sk(m.measured.size());
    std::vector<size_t> chosen;
    for(double target : {0.5,1.5,3.0,5.0}) {
        auto it=std::min_element(m.measured.begin(),m.measured.end(),[&](const K&a,const K&b) {
            return std::abs(a.mag-target)<std::abs(b.mag-target);
        });
        chosen.push_back(it-m.measured.begin());
    }
    std::vector<double> paircheck(chosen.size()),diskcheck(chosen.size());
    double acc_window=0,acc_block=0,esum=0; int nsamp=0;
    for(int sweep=0;sweep<burn+prod;sweep++) {
        int accepted=0; for(int i=0;i<m.n;i++) accepted+=m.move(i,e);
        if(sweep<burn) {
            acc_window+=double(accepted)/m.n;
            if((sweep+1)%100==0) { m.step*=std::exp(0.7*(acc_window/100-0.5));m.step=std::clamp(m.step,0.005,5.0);acc_window=0; }
            continue;
        }
        int ps=sweep-burn+1; acc_block+=double(accepted)/m.n;
        if(ps%stride==0) { m.sample(hist,sk,chosen,paircheck,diskcheck,dr); esum+=e/m.n; nsamp++; }
        if(ps%block==0) {
            int b=ps/block-1; double drift=e-m.energy();
            double ep=esum/nsamp, uth=gamma*(ep-CRYSTAL)*double(m.n)/(m.n-1);
            ef<<b<<','<<nsamp<<','<<ep<<','<<uth<<','<<acc_block/block<<','<<m.step<<','<<drift<<'\n';
            for(int j=0;j<bins;j++) {
                double r0=j*dr,r1=(j+1)*dr;
                double shell=PI*(r1*r1-r0*r0);
                double g=2*hist[j]/(nsamp*m.n*(double(m.n)/m.area)*shell);
                gf<<b<<','<<nsamp<<','<<j<<','<<r0<<','<<r1<<','<<g<<'\n';
            }
            for(size_t j=0;j<m.measured.size();j++) { const auto &k=m.measured[j];
                sf<<b<<','<<nsamp<<','<<k.ix<<','<<k.iy<<','<<k.x<<','<<k.y<<','<<k.mag<<','<<sk[j]/nsamp<<'\n';
            }
            for(size_t j=0;j<chosen.size();j++) { const auto &k=m.measured[chosen[j]];
                jf<<b<<','<<nsamp<<','<<k.ix<<','<<k.iy<<','<<k.mag<<','<<sk[chosen[j]]/nsamp<<','
                  <<1+paircheck[j]/nsamp<<','<<diskcheck[j]/nsamp<<'\n';
            }
            std::fill(hist.begin(),hist.end(),0.);std::fill(sk.begin(),sk.end(),0.);
            std::fill(paircheck.begin(),paircheck.end(),0.);std::fill(diskcheck.begin(),diskcheck.end(),0.);
            acc_block=esum=0;nsamp=0;
        }
    }
    std::ofstream conf(prefix+"_config.csv"),meta(prefix+"_meta.csv");
    if(!conf || !meta) throw std::runtime_error("cannot open final configuration or metadata output");
    conf<<std::setprecision(17)<<"x,y\n";
    for(const auto &p:m.pos) conf<<p.x<<','<<p.y<<'\n';
    meta<<std::setprecision(17)<<"gamma,N,seed,burn,production,stride,block,lx,ly,alpha,step,initial_energy,final_energy\n";
    meta<<gamma<<','<<m.n<<','<<seed<<','<<burn<<','<<prod<<','<<stride<<','<<block<<','
        <<m.lx<<','<<m.ly<<','<<m.alpha<<','<<m.step<<','<<e0<<','<<e<<'\n';
    std::cout<<std::setprecision(15)<<"N="<<m.n<<" gamma="<<gamma<<" seed="<<seed
             <<" lx="<<m.lx<<" ly="<<m.ly<<" alpha="<<m.alpha<<" E_initial/N="<<e0/m.n
             <<" E_final="<<e<<" final_energy_drift="<<e-m.energy()<<" step="<<m.step<<"\n";
    return 0;
} catch(const std::exception &e) { std::cerr<<"error: "<<e.what()<<'\n';return 2; }
