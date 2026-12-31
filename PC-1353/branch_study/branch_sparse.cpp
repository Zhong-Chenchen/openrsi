// Paired continuations from observed states. Reuse the production RNG and energy law.
#include "../src/mc.cpp"
#include "../src/mesh.hpp"
#include <cstdio>

namespace {

using topology::Mesh;
using topology::Census;
enum class Filter { Open, Frozen, Charge, Isolated };

// Distances are held relative to a Verlet reference. The largest permissible
// move before rebuilding leaves one maximum diagonal proposal as reserve.
class Neighbors {
    const std::vector<Point>& xy;
    const int pins;
    const double box, radius2, margin2;
    std::vector<Point> reference;
    std::vector<std::vector<Entry>> lists;
    bool ready = false;

    void rebuild() {
        reference = xy;
        for (int i = pins; i < int(xy.size()); ++i) {
            auto& row = lists[i];
            row.clear();
            for (int j = 0; j < int(xy.size()); ++j) {
                if (j == i) continue;
                const double dx = xy[i].x - xy[j].x, dy = xy[i].y - xy[j].y;
                const double sx = box*std::nearbyint(dx/box), sy = box*std::nearbyint(dy/box);
                if ((dx-sx)*(dx-sx)+(dy-sy)*(dy-sy) <= radius2) row.push_back({j,sx,sy});
            }
        }
        ready = true;
    }

public:
    Neighbors(const std::vector<Point>& points, int fixed, double length, double cutoff,
              double width) : xy(points), pins(fixed), box(length),
              radius2((cutoff+1)*(cutoff+1)), margin2(std::pow((1-std::sqrt(2.)*width)/2,2)),
              lists(points.size()) {}

    const std::vector<Entry>& get(int i) {
        if (!ready) rebuild();
        return lists[i];
    }
    void moved(int i) {
        const double dx = xy[i].x - reference[i].x;
        const double dy = xy[i].y - reference[i].y;
        if (dx*dx+dy*dy > margin2) ready = false;
    }
};

bool forbidden(Filter filter, Census old, Census proposed) {
    switch (filter) {
        case Filter::Open: return false;
        case Filter::Frozen: return true;
        case Filter::Charge: return old.charge != proposed.charge;
        case Filter::Isolated: return old.isolated != proposed.isolated;
    }
    throw std::runtime_error("Invalid filter");
}

} // namespace

// The event buffer records each local diagonal swap, including swaps in a
// thermally accepted proposal vetoed by a filter. A multi-flip proposal is atomic.
extern "C" int branch(int n, int pins, double box, double gamma, double width,
                      double cutoff, uint64_t seed, int blocks, int frames, int stride,
                      int mode, const int* skipped_frames, const double* starts, const int* initial, double* saved,
                      int* events, int capacity, double* statistics, char* error) {
    if (!error) return -1;
    const double pi = std::acos(-1.0);
    const Filter filter = static_cast<Filter>(mode);
    int attempts = 0, rows = 0;
    try {
        if (n <= 0 || pins < 0 || pins >= n || !std::isfinite(box) || box <= 0 ||
            gamma < 0 || !std::isfinite(gamma) || cutoff <= 0 || !std::isfinite(cutoff) ||
            width <= 0 || !std::isfinite(width) || std::sqrt(2.)*width >= 1 ||
            box <= 2*(cutoff+1) || blocks < 1 || frames < 1 || stride < 1 ||
            mode < 0 || mode > 3 || capacity < 0 || !starts || !initial || !saved ||
            !events || !statistics || !skipped_frames) {
            throw std::runtime_error("Unsupported branch parameters");
        }
        const double scale = gamma/(pi*std::sqrt(pi));
        const double rc2 = cutoff*cutoff;
        const double shift = 1/(cutoff*cutoff*cutoff);
        std::mt19937_64 rng(seed);
        std::uniform_int_distribution<int> choose(pins, n-1);
        std::vector<Point> xy(n);
        for (int block = 0; block < blocks; ++block) {
            if (skipped_frames[block] < 0) throw std::runtime_error("Negative RNG skip");
            // The production kernel always draws one particle and three uniforms
            // per attempt. Consume those draws for omitted source frames so each
            // retained block receives the same random numbers as the full trace.
            const int64_t skipped_attempts = int64_t(skipped_frames[block])*stride*(n-pins);
            for (int64_t k = 0; k < skipped_attempts; ++k) {
                (void)choose(rng);
                (void)uniform01(rng);
                (void)uniform01(rng);
                (void)uniform01(rng);
            }
            for (int i = 0; i < n; ++i) {
                const int idx = 2*(block*n+i);
                xy[i] = {starts[idx], starts[idx+1]};
            }
            Mesh mesh(xy, box, initial + block*7*n);
            Neighbors neighbors(xy, pins, box, cutoff, width);
            Census current = mesh.census();
            double* stats = statistics + block*10;
            std::fill(stats, stats+10, 0.);
            stats[0] = current.charge;
            stats[1] = current.isolated;
            for (int frame = 0; frame < frames; ++frame) {
                for (int k = 0; k < stride*(n-pins); ++k) {
                    ++attempts;
                    const int i = choose(rng);
                    const Point old = xy[i];
                    const double ux = (2*uniform01(rng)-1)*width;
                    const double uy = (2*uniform01(rng)-1)*width;
                    const double uniform = uniform01(rng);
                    double change = 0;
                    for (const auto& e: neighbors.get(i)) {
                        const Point other = xy[e.particle];
                        const double x = old.x-other.x-e.sx, y = old.y-other.y-e.sy;
                        const double tx = x+ux, ty = y+uy;
                        change += pair_energy(tx*tx+ty*ty, rc2, shift)
                                  - pair_energy(x*x+y*y, rc2, shift);
                    }
                    change *= scale;
                    if (change > 0 && uniform >= std::exp(-change)) continue;
                    xy[i] = {old.x+ux, old.y+uy};
                    if (mesh.needs_update(i)) {
                        mesh.update(i);
                        const Census proposal = mesh.census();
                        const bool reject = forbidden(filter, current, proposal);
                        ++stats[2];
                        stats[3] += mesh.flips.size();
                        for (const auto& flip: mesh.flips) {
                            if (rows >= capacity) throw std::runtime_error("Event buffer full");
                            int* entry = events + rows*10;
                            entry[0] = attempts;
                            entry[1] = i;
                            entry[2] = reject;
                            entry[3] = int(mesh.flips.size());
                            entry[4] = proposal.charge-current.charge;
                            entry[5] = proposal.isolated-current.isolated;
                            entry[6] = flip.a;
                            entry[7] = flip.b;
                            entry[8] = flip.c;
                            entry[9] = flip.d;
                            ++rows;
                        }
                        if (reject) {
                            mesh.undo();
                            xy[i] = old;
                            ++stats[4];
                            continue;
                        }
                        current = proposal;
                    }
                    neighbors.moved(i);
                    ++stats[5];
                    stats[6] += change;
                    stats[7] += ux*ux+uy*uy;
                }
                const size_t offset = size_t(block*frames+frame)*n;
                for (int i = 0; i < n; ++i) {
                    saved[2*(offset+i)] = xy[i].x;
                    saved[2*(offset+i)+1] = xy[i].y;
                }
            }
            stats[8] = current.charge;
            stats[9] = current.isolated;
        }
    } catch (const std::exception& ex) {
        std::snprintf(error, 256, "after %d attempts: %s", attempts, ex.what());
        return -1;
    }
    return rows;
}
