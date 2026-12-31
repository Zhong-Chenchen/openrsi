// Single-particle random-scan Metropolis dynamics in units of ell = n^(-1/2).
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>
#include <random>
#include <vector>

struct Point { double x, y; };
struct Entry { int particle; double sx, sy; };

static inline double uniform01(std::mt19937_64& rng) {
    return static_cast<double>(rng() >> 11) * 0x1.0p-53;
}

static inline double pair_energy(double distance2, double cutoff2, double shift) {
    if (distance2 >= cutoff2) return 0.0;
    return 1.0 / (distance2 * std::sqrt(distance2)) - shift;
}

// With skin=0 use the direct minimum-image algorithm (slow control).
extern "C" int advance(int n, int pins, double box, double gamma, double half_width,
                       double cutoff, double skin, uint64_t seed, int frames, int stride,
                       double* position, double* saved, double* counters) {
    if (pins < 0 || pins >= n || frames < 1 || stride < 1 || gamma < 0 ||
        cutoff <= 0 || skin < 0 || half_width <= 0 || box <= 2*cutoff ||
        (skin > 0 && (skin <= std::sqrt(2.0)*half_width || box <= 2*(cutoff+skin)))) return 1;
    const double pi = std::acos(-1.0);
    const double beta_scale = gamma/(pi*std::sqrt(pi));
    const double shift = 1.0/(cutoff*cutoff*cutoff);
    const double cutoff2 = cutoff*cutoff;
    const double list2 = (cutoff+skin)*(cutoff+skin);
    // The extra term reserves room for any pending trial jump. Rebuild before
    // the next proposal if the last accepted move exceeded this bound.
    const double max_delta = (skin - std::sqrt(2.0)*half_width)*0.5;
    const double max_delta2 = max_delta*max_delta;
    std::vector<Point> current(n), reference(n);
    for (int i=0; i<n; ++i) current[i] = {position[2*i],position[2*i+1]};
    std::vector<std::vector<Entry>> lists(n);
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> mobile(pins, n-1);
    uint64_t accepted = 0, rebuilds = 0;
    double sum_jump2 = 0.0, energy_change = 0.0;
    bool rebuild = skin > 0;
    for (int frame=0; frame<frames; ++frame) {
        for (int step=0; step<stride; ++step) {
            for (int attempt=pins; attempt<n; ++attempt) {
                if (rebuild) {
                    reference = current;
                    for (int i=pins; i<n; ++i) {
                        auto& neighbors = lists[i];
                        neighbors.clear();
                        for (int j=0; j<n; ++j) {
                            if (i==j) continue;
                            const double dx = current[i].x-current[j].x;
                            const double dy = current[i].y-current[j].y;
                            const double sx = box*std::nearbyint(dx/box);
                            const double sy = box*std::nearbyint(dy/box);
                            if ((dx-sx)*(dx-sx)+(dy-sy)*(dy-sy) <= list2)
                                neighbors.push_back({j,sx,sy});
                        }
                    }
                    ++rebuilds;
                    rebuild=false;
                }
                const int i = mobile(rng);
                const Point old = current[i];
                const double ux = (2*uniform01(rng)-1)*half_width;
                const double uy = (2*uniform01(rng)-1)*half_width;
                const Point trial{old.x+ux,old.y+uy};
                double de = 0;
                auto add_pair = [&](int j,double sx,double sy) {
                    const double x = old.x-current[j].x-sx;
                    const double y = old.y-current[j].y-sy;
                    const double tx = trial.x-current[j].x-sx;
                    const double ty = trial.y-current[j].y-sy;
                    de += pair_energy(tx*tx+ty*ty,cutoff2,shift)-pair_energy(x*x+y*y,cutoff2,shift);
                };
                if (skin>0) {
                    for (const auto& e:lists[i]) add_pair(e.particle,e.sx,e.sy);
                } else {
                    // Independent image reduction for both trial and current coordinates.
                    auto distance2 = [&](const Point& p,int j) {
                        const double dx = p.x-current[j].x;
                        const double dy = p.y-current[j].y;
                        const double x = dx-box*std::nearbyint(dx/box);
                        const double y = dy-box*std::nearbyint(dy/box);
                        return x*x+y*y;
                    };
                    for (int j=0; j<n; ++j) {
                        if (i!=j) de+=pair_energy(distance2(trial,j),cutoff2,shift)
                                        -pair_energy(distance2(old,j),cutoff2,shift);
                    }
                }
                de *= beta_scale;
                const double u = uniform01(rng);  // common random numbers across interventions
                if (de<=0 || u<std::exp(-de)) {
                    current[i] = trial;
                    ++accepted;
                    sum_jump2 += ux*ux+uy*uy;
                    energy_change += de;
                    if (skin>0) {
                        const double dx = trial.x-reference[i].x;
                        const double dy = trial.y-reference[i].y;
                        rebuild = dx*dx+dy*dy > max_delta2;
                    }
                }
            }
        }
        for (int i=0; i<n; ++i) {
            const size_t index = (static_cast<size_t>(frame)*n+i)*2;
            saved[index] = current[i].x;
            saved[index+1] = current[i].y;
        }
    }
    for (int i=0; i<n; ++i) {
        position[2*i] = current[i].x;
        position[2*i+1] = current[i].y;
    }
    counters[0] = static_cast<double>(accepted);
    counters[1] = sum_jump2;
    counters[2] = energy_change;
    counters[3] = static_cast<double>(rebuilds);
    return 0;
}
