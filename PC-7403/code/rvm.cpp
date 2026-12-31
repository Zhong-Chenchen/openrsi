// Continuous-time rotating Vicsek model, Euler--Maruyama discretization.
// Compile: g++ -O3 -DNDEBUG -std=c++17 code/rvm.cpp -o rvm
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

constexpr double PI = 3.141592653589793238462643383279502884;
struct DisjointSet {
    std::vector<int> parent, size;
    explicit DisjointSet(int n) : parent(n), size(n, 1) { std::iota(parent.begin(), parent.end(), 0); }
    int root(int x) { while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; }
    void unite(int a, int b) {
        a = root(a); b = root(b); if (a == b) return;
        if (size[a] < size[b]) std::swap(a, b);
        parent[b] = a; size[a] += size[b];
    }
    int largest() { int m = 0; for (int i = 0; i < (int)parent.size(); ++i) if (parent[i] == i) m = std::max(m, size[i]); return m; }
};

struct Options {
    int n = 2000, steps = 1000, sample = 100, seed = 1, verify = 0;
    double density = 20., g = .14, omega = 3., speed = .2, dt = .05, noise_base_dt = 0.;
    std::string initial = "random", output = "", load = "", save = "", noise_dump = "";
};

int main(int argc, char** argv) {
 try {
    Options o;
    for (int k = 1; k < argc; ++k) {
        std::string arg = argv[k];
        if (arg == "--help") {
            std::cout << "--n --steps --sample --seed --density --g --omega --speed --dt --initial random|dense --output --load --save --noise-base-dt --noise-dump\n";
            return 0;
        }
        if (k + 1 >= argc) throw std::runtime_error("missing value for " + arg);
        std::string s = argv[++k];
        if (arg == "--n") o.n = std::stoi(s);
        else if (arg == "--steps") o.steps = std::stoi(s);
        else if (arg == "--sample") o.sample = std::stoi(s);
        else if (arg == "--seed") o.seed = std::stoi(s);
        else if (arg == "--verify") o.verify = std::stoi(s);
        else if (arg == "--density") o.density = std::stod(s);
        else if (arg == "--g") o.g = std::stod(s);
        else if (arg == "--omega") o.omega = std::stod(s);
        else if (arg == "--speed") o.speed = std::stod(s);
        else if (arg == "--dt") o.dt = std::stod(s);
        else if (arg == "--noise-base-dt") o.noise_base_dt = std::stod(s);
        else if (arg == "--noise-dump") o.noise_dump = s;
        else if (arg == "--initial") o.initial = s;
        else if (arg == "--output") o.output = s;
        else if (arg == "--load") o.load = s;
        else if (arg == "--save") o.save = s;
        else throw std::runtime_error("unknown option " + arg);
    }
    if (o.n < 1 || o.steps < 0 || o.sample < 1 || o.density <= 0 || o.dt <= 0 || o.speed < 0 || o.output.empty()) throw std::runtime_error("invalid parameters or missing --output");
    if (o.initial != "random" && o.initial != "dense") throw std::runtime_error("unknown initial condition");
    int noise_substeps = 1;
    if (o.noise_base_dt != 0.) {
        if (!std::isfinite(o.noise_base_dt) || o.noise_base_dt <= 0.) throw std::runtime_error("invalid noise base timestep");
        double ratio = o.dt / o.noise_base_dt;
        if (!std::isfinite(ratio) || ratio < 1. || ratio > 1000000. || std::abs(ratio - std::round(ratio)) > 1e-10) throw std::runtime_error("dt must be an integer multiple of noise base timestep");
        noise_substeps = int(std::llround(ratio));
    }
    double L = std::sqrt(o.n / o.density);
    int cells = std::max(1, int(std::floor(L)));
    double width = L / cells;
    std::vector<double> x(o.n), y(o.n), theta(o.n), sine(o.n), cosine(o.n), torque(o.n), next_theta(o.n), noise(o.n);
    std::vector<int> head(cells * cells), next(o.n);
    std::mt19937_64 gen(o.seed);
    std::uniform_real_distribution<double> uniform(0., 1.);
    std::normal_distribution<double> normal(0., 1.);
    auto wrap = [L](double z) { z -= L * std::floor(z / L); return z; };
    if (!o.load.empty()) {
        std::ifstream input(o.load);
        int count = 0; double box = 0;
        if (!(input >> count >> box) || count != o.n || std::abs(box - L) > 1e-9) throw std::runtime_error("checkpoint dimensions differ");
        for (int i = 0; i < o.n; ++i) if (!(input >> x[i] >> y[i] >> theta[i])) throw std::runtime_error("bad checkpoint");
    } else {
        for (int i = 0; i < o.n; ++i) {
            if (o.initial == "dense" && i < 3 * o.n / 4) {
                double r = .28 * L * std::sqrt(uniform(gen)), phi = 2 * PI * uniform(gen);
                x[i] = wrap(.5 * L + r * std::cos(phi)); y[i] = wrap(.5 * L + r * std::sin(phi));
                theta[i] = .1 * normal(gen);
            } else {
                x[i] = L * uniform(gen); y[i] = L * uniform(gen); theta[i] = 2 * PI * uniform(gen);
            }
        }
    }
    std::ofstream out(o.output);
    if (!out) throw std::runtime_error("cannot open output");
    std::ofstream noise_file;
    if (!o.noise_dump.empty()) {
        noise_file.open(o.noise_dump);
        if (!noise_file) throw std::runtime_error("cannot open noise dump");
        noise_file << std::setprecision(17);
    }
    out << "step,time,polarization,largest_025,largest_0333,largest_050,largest_100,S10,S01,S11,S1m1,S20,S02,S30,S03\n";
    out << std::setprecision(12);
    auto build = [&]() {
        std::fill(head.begin(), head.end(), -1);
        for (int i = 0; i < o.n; ++i) {
            int cx = std::min(cells - 1, int(x[i] / width));
            int cy = std::min(cells - 1, int(y[i] / width));
            int c = cx + cells * cy; next[i] = head[c]; head[c] = i;
            sine[i] = std::sin(theta[i]); cosine[i] = std::cos(theta[i]);
        }
    };
    auto pair_iter = [&](int i, auto action) {
        if (cells < 3) {
            for (int j = 0; j < o.n; ++j) {
                if (i == j) continue;
                double dx = x[j] - x[i], dy = y[j] - y[i];
                if (dx > .5 * L) dx -= L; else if (dx < -.5 * L) dx += L;
                if (dy > .5 * L) dy -= L; else if (dy < -.5 * L) dy += L;
                double d2 = dx * dx + dy * dy;
                if (d2 < 1.) action(j, d2);
            }
            return;
        }
        int cx = std::min(cells - 1, int(x[i] / width)), cy = std::min(cells - 1, int(y[i] / width));
        for (int oy = -1; oy <= 1; ++oy) for (int ox = -1; ox <= 1; ++ox) {
            int c = ((cx + ox + cells) % cells) + cells * ((cy + oy + cells) % cells);
            for (int j = head[c]; j != -1; j = next[j]) {
                if (i == j) continue;
                double dx = x[j] - x[i], dy = y[j] - y[i];
                if (dx > .5 * L) dx -= L; else if (dx < -.5 * L) dx += L;
                if (dy > .5 * L) dy -= L; else if (dy < -.5 * L) dy += L;
                double d2 = dx * dx + dy * dy;
                if (d2 < 1.) action(j, d2);
            }
        }
    };
    auto sample = [&](int step) {
        DisjointSet a(o.n), a3(o.n), b(o.n), c(o.n);
        double px = 0, py = 0, re[8] = {}, im[8] = {};
        constexpr int kx[] = {1, 0, 1, 1, 2, 0, 3, 0};
        constexpr int ky[] = {0, 1, 1,-1, 0, 2, 0, 3};
        for (int i = 0; i < o.n; ++i) {
            px += cosine[i]; py += sine[i];
            for (int k = 0; k < 8; ++k) { double phase = 2 * PI * (kx[k] * x[i] + ky[k] * y[i]) / L; re[k] += std::cos(phase); im[k] += std::sin(phase); }
            pair_iter(i, [&](int j, double d2) { if (j > i) { c.unite(i, j); if (d2 < .25) b.unite(i, j); if (d2 < 1. / 9.) a3.unite(i, j); if (d2 < .0625) a.unite(i, j); } });
        }
        out << step << ',' << step * o.dt << ',' << std::hypot(px, py) / o.n << ',' << double(a.largest()) / o.n << ',' << double(a3.largest()) / o.n << ',' << double(b.largest()) / o.n << ',' << double(c.largest()) / o.n;
        for (int k = 0; k < 8; ++k) out << ',' << (re[k] * re[k] + im[k] * im[k]) / o.n;
        out << '\n';
    };
    for (int step = 0; step <= o.steps; ++step) {
        build();
        if (step % o.sample == 0 || step == o.steps) sample(step);
        if (step == o.steps) break;
        std::fill(torque.begin(), torque.end(), 0.);
        auto interact = [&](int i, int j) {
            double dx = x[j] - x[i], dy = y[j] - y[i];
            if (dx > .5 * L) dx -= L; else if (dx < -.5 * L) dx += L;
            if (dy > .5 * L) dy -= L; else if (dy < -.5 * L) dy += L;
            if (dx * dx + dy * dy < 1.) {
                double value = sine[j] * cosine[i] - cosine[j] * sine[i];
                torque[i] += value; torque[j] -= value;
            }
        };
        if (cells < 3) {
            for (int i = 0; i < o.n; ++i) for (int j = i + 1; j < o.n; ++j) interact(i, j);
        } else {
            constexpr int ox[] = {1, -1, 0, 1};
            constexpr int oy[] = {0, 1, 1, 1};
            for (int cy = 0; cy < cells; ++cy) for (int cx = 0; cx < cells; ++cx) {
                int c = cx + cells * cy;
                for (int i = head[c]; i != -1; i = next[i]) {
                    for (int j = next[i]; j != -1; j = next[j]) interact(i, j);
                    for (int k = 0; k < 4; ++k) {
                        int d = (cx + ox[k] + cells) % cells + cells * ((cy + oy[k]) % cells);
                        for (int j = head[d]; j != -1; j = next[j]) interact(i, j);
                    }
                }
            }
        }
        if (o.verify && step == 0) {
            std::vector<double> direct(o.n, 0.);
            for (int i = 0; i < o.n; ++i) for (int j = i + 1; j < o.n; ++j) {
                double dx = x[j] - x[i], dy = y[j] - y[i];
                if (dx > .5 * L) dx -= L; else if (dx < -.5 * L) dx += L;
                if (dy > .5 * L) dy -= L; else if (dy < -.5 * L) dy += L;
                if (dx * dx + dy * dy < 1.) {
                    double value = sine[j] * cosine[i] - cosine[j] * sine[i];
                    direct[i] += value; direct[j] -= value;
                }
            }
            double error = 0., total = 0.;
            for (int i = 0; i < o.n; ++i) { error = std::max(error, std::abs(direct[i] - torque[i])); total += torque[i]; }
            std::cerr << std::setprecision(17) << "direct_cell_max_error=" << error << " sum_torque=" << total << '\n';
            if (error > 1e-9 || std::abs(total) > 1e-9) throw std::runtime_error("cell list validation failed");
        }
        // Fine increments are generated in time-major, then particle-major order.
        // With the same seed and initialization, coarser paths therefore sum the
        // very same Brownian increments as the finest path.
        std::fill(noise.begin(), noise.end(), 0.);
        const double noise_scale = std::sqrt(2. * (o.noise_base_dt == 0. ? o.dt : o.noise_base_dt));
        for (int sub = 0; sub < noise_substeps; ++sub)
            for (int i = 0; i < o.n; ++i) noise[i] += noise_scale * normal(gen);
        if (noise_file.is_open()) {
            noise_file << step;
            for (double increment : noise) noise_file << ',' << increment;
            noise_file << '\n';
        }
        for (int i = 0; i < o.n; ++i) {
            next_theta[i] = theta[i] + o.dt * (o.omega + o.g * torque[i]) + noise[i];
        }
        for (int i = 0; i < o.n; ++i) {
            x[i] = wrap(x[i] + o.speed * o.dt * cosine[i]);
            y[i] = wrap(y[i] + o.speed * o.dt * sine[i]);
            theta[i] = std::remainder(next_theta[i], 2 * PI);
        }
    }
    if (!o.save.empty()) {
        std::ofstream checkpoint(o.save); checkpoint << std::setprecision(17) << o.n << ' ' << L << '\n';
        for (int i = 0; i < o.n; ++i) checkpoint << x[i] << ' ' << y[i] << ' ' << theta[i] << '\n';
        if (!checkpoint) throw std::runtime_error("checkpoint write failed");
    }
    std::cerr << "N=" << o.n << " L=" << L << " steps=" << o.steps << " dt=" << o.dt << " omega=" << o.omega << " seed=" << o.seed << '\n';
    return 0;
 } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
