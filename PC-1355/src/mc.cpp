// Canonical random-scan Metropolis sampler for the 2D Gaussian-core model.
// Coordinates and energy use sigma=epsilon=1. Periodic rectangular box.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <random>
#include <vector>

struct Point { double x, y; };

static inline double uniform(std::mt19937_64 &rng) {
    return static_cast<double>(rng() >> 11) * 0x1.0p-53;
}
static inline double wrap(double x, double length) {
    return x - length * std::floor(x / length);
}
static inline double delta(double x, double length) {
    return x - length * std::nearbyint(x / length);
}

extern "C" int advance(int n, int pinned, double lx, double ly, double temperature,
                       double width, double cutoff, uint64_t seed, int frames,
                       int stride, double *positions, double *saved, double *stats) {
    if (n < 1 || pinned < 0 || pinned >= n || temperature <= 0 || width <= 0 ||
        cutoff <= 0 || frames < 1 || stride < 1 || lx <= 2*cutoff || ly <= 2*cutoff)
        return 1;
    // Width is the componentwise maximum jump. A cell width of at least
    // cutoff+width makes the 3x3 cells around the old position complete for
    // both the old and proposed particle, including after a cell crossing.
    const int nx = static_cast<int>(std::floor(lx / (cutoff + width)));
    const int ny = static_cast<int>(std::floor(ly / (cutoff + width)));
    if (nx < 3 || ny < 3) return 2;
    const double sx = lx / nx, sy = ly / ny;
    const double cutoff2 = cutoff * cutoff, shift = std::exp(-cutoff2);
    std::vector<Point> p(n);
    std::vector<int> head(nx*ny, -1), next(n,-1), previous(n,-1), cell(n);
    auto which = [&](const Point &q) {
        return std::min(static_cast<int>(q.x/sx), nx-1) +
               nx * std::min(static_cast<int>(q.y/sy), ny-1);
    };
    auto insert = [&](int i, int c) {
        previous[i] = -1;
        next[i] = head[c];
        if (head[c] != -1) previous[head[c]] = i;
        head[c] = i;
        cell[i] = c;
    };
    for (int i=0; i<n; ++i) {
        p[i] = {wrap(positions[2*i],lx), wrap(positions[2*i+1],ly)};
        insert(i,which(p[i]));
    }
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> mobile(pinned,n-1);
    uint64_t attempts=0, accepted=0;
    double energy_change=0, jump2=0;
    for (int frame=0; frame<frames; ++frame) {
        for (int sweep=0; sweep<stride; ++sweep) {
            for (int step=pinned; step<n; ++step) {
                const int i = mobile(rng);
                const Point old=p[i];
                const double dx=width*(2*uniform(rng)-1), dy=width*(2*uniform(rng)-1);
                const Point trial={wrap(old.x+dx,lx), wrap(old.y+dy,ly)};
                const int cx=cell[i]%nx, cy=cell[i]/nx;
                double de=0;
                for (int oy=-1; oy<=1; ++oy) for (int ox=-1; ox<=1; ++ox) {
                    const int cc=((cx+ox+nx)%nx)+nx*((cy+oy+ny)%ny);
                    for (int j=head[cc]; j!=-1; j=next[j]) {
                        if (i==j) continue;
                        const double x0=delta(old.x-p[j].x,lx), y0=delta(old.y-p[j].y,ly);
                        const double x1=delta(trial.x-p[j].x,lx), y1=delta(trial.y-p[j].y,ly);
                        const double r0=x0*x0+y0*y0, r1=x1*x1+y1*y1;
                        if (r0<cutoff2) de-=std::exp(-r0)-shift;
                        if (r1<cutoff2) de+=std::exp(-r1)-shift;
                    }
                }
                ++attempts;
                if (de <= 0 || uniform(rng)<std::exp(-de/temperature)) {
                    ++accepted;
                    energy_change+=de;
                    jump2+=dx*dx+dy*dy;
                    const int before=cell[i], after=which(trial);
                    if (before!=after) {
                        if (previous[i] == -1) head[before]=next[i];
                        else next[previous[i]]=next[i];
                        if (next[i] != -1) previous[next[i]]=previous[i];
                        insert(i,after);
                    }
                    p[i]=trial;
                }
            }
        }
        for (int i=0; i<n; ++i) {
            size_t k=(static_cast<size_t>(frame)*n+i)*2;
            saved[k]=p[i].x; saved[k+1]=p[i].y;
        }
    }
    for (int i=0; i<n; ++i) {
        positions[2*i]=p[i].x; positions[2*i+1]=p[i].y;
    }
    stats[0]=static_cast<double>(attempts);
    stats[1]=static_cast<double>(accepted);
    stats[2]=energy_change;
    stats[3]=jump2;
    return 0;
}
