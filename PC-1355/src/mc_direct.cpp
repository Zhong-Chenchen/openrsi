// Independent all-pairs Metropolis kernel used to audit the linked-cell sampler.
#include <cmath>
#include <cstdint>
#include <random>
#include <vector>

struct Point { double x, y; };
static double uniform(std::mt19937_64 &rng) { return double(rng() >> 11) * 0x1.0p-53; }
static double wrap(double x, double length) { return x-length*std::floor(x/length); }
static double minimum(double x, double length) { return x-length*std::nearbyint(x/length); }

extern "C" int advance_direct(int n, int pins, double lx, double ly, double temperature,
                              double width, double cutoff, uint64_t seed, int frames,
                              int stride, double *positions, double *saved, double *stats) {
    std::vector<Point> p(n);
    for (int i=0;i<n;++i) p[i]={wrap(positions[2*i],lx),wrap(positions[2*i+1],ly)};
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> mobile(pins,n-1);
    const double rcut2=cutoff*cutoff, shift=std::exp(-rcut2);
    uint64_t attempts=0,accepted=0;
    double de_total=0,jump2=0;
    for (int frame=0;frame<frames;++frame) {
        for (int sweep=0;sweep<stride;++sweep) {
            for (int step=pins;step<n;++step) {
                int i=mobile(rng);
                Point old=p[i];
                double dx=width*(2*uniform(rng)-1),dy=width*(2*uniform(rng)-1);
                Point trial={wrap(old.x+dx,lx),wrap(old.y+dy,ly)};
                double de=0;
                for (int j=0;j<n;++j) {
                    if (i==j) continue;
                    double x0=minimum(old.x-p[j].x,lx), y0=minimum(old.y-p[j].y,ly);
                    double x1=minimum(trial.x-p[j].x,lx), y1=minimum(trial.y-p[j].y,ly);
                    double r0=x0*x0+y0*y0,r1=x1*x1+y1*y1;
                    if (r0<rcut2) de-=std::exp(-r0)-shift;
                    if (r1<rcut2) de+=std::exp(-r1)-shift;
                }
                ++attempts;
                if (de<=0 || uniform(rng)<std::exp(-de/temperature)) {
                    ++accepted;de_total+=de;jump2+=dx*dx+dy*dy;p[i]=trial;
                }
            }
        }
        for (int i=0;i<n;++i) {
            size_t k=(size_t(frame)*n+i)*2;
            saved[k]=p[i].x;saved[k+1]=p[i].y;
        }
    }
    for (int i=0;i<n;++i) { positions[2*i]=p[i].x;positions[2*i+1]=p[i].y; }
    stats[0]=double(attempts);stats[1]=double(accepted);stats[2]=de_total;stats[3]=jump2;
    return 0;
}
