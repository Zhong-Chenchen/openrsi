// Single-threaded periodic k-nearest multigraph for the Li ALIGNN preprocessing.
// See evidence/graph-check.md for the numerical conventions and independent oracle.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <new>
#include <vector>

namespace {
using Vec = std::array<double, 3>;
using Image = std::array<int, 3>;
using Key = std::array<int, 5>;  // two endpoint indices, then image of second endpoint
constexpr double two_pi = 6.283185307179586476925286766559;
constexpr double min_distance = 0.15;

Vec project(const Vec &f, const double *matrix) {
    Vec result;
    // This accumulation order matches the local NumPy + MKL row-vector product.
    for (int d = 0; d < 3; ++d) {
        const double xy = std::fma(f[1], matrix[3 + d], f[0] * matrix[d]);
        result[d] = std::fma(f[2], matrix[6 + d], xy);
    }
    return result;
}

double length(const Vec &v) {
    return std::sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
}

double rounded(double x, double scale) {
    return std::nearbyint(x * scale) / scale;
}

// Reciprocal row lengths determine the rectangular image range used by JARVIS.
Vec reciprocal_lengths(const double *cell, double &cell_volume) {
    Vec result;
    for (int axis = 0; axis < 3; ++axis) {
        const double *a = cell + 3 * axis;
        const double *b = cell + 3 * ((axis + 1) % 3);
        const double *c = cell + 3 * ((axis + 2) % 3);
        Vec normal = {b[1] * c[2] - b[2] * c[1],
                      b[2] * c[0] - b[0] * c[2],
                      b[0] * c[1] - b[1] * c[0]};
        const double volume = a[0] * normal[0] + a[1] * normal[1] + a[2] * normal[2];
        if (axis == 0) cell_volume = std::abs(volume);
        for (double &x : normal) x = rounded(two_pi * x / volume, 1e5);
        result[axis] = rounded(length(normal), 1e6);
    }
    return result;
}

struct Translation {
    Image image;
    Vec offset;
};

struct Candidate {
    double distance;
    int target;
    Image image;
};

bool select_shell(int source, const std::vector<Vec> &sites,
                  const std::vector<Translation> &translations, int k, double radius,
                  std::vector<Candidate> &candidates, std::vector<Key> &edges) {
    candidates.clear();
    for (int target = 0; target < static_cast<int>(sites.size()); ++target) {
        for (const auto &t : translations) {
            Vec delta;
            for (int d = 0; d < 3; ++d) {
                delta[d] = (t.offset[d] + sites[target][d]) - sites[source][d];
            }
            const double norm = length(delta);
            if (norm > min_distance && norm <= radius) {
                candidates.push_back({norm, target, t.image});
            }
        }
    }
    if (candidates.size() < static_cast<size_t>(k)) return false;
    auto kth = candidates.begin() + (k - 1);
    std::nth_element(candidates.begin(), kth, candidates.end(),
                     [](const Candidate &a, const Candidate &b) {
                         return a.distance < b.distance;
                     });
    const double shell = kth->distance;
    for (const auto &neighbor : candidates) {
        if (neighbor.distance > shell) continue;
        const auto &img = neighbor.image;
        const int target = neighbor.target;
        if (target < source) {
            edges.push_back({target, source, -img[0], -img[1], -img[2]});
        } else {
            // Equal endpoints retain both signs; each key also gets a reverse edge.
            edges.push_back({source, target, img[0], img[1], img[2]});
        }
    }
    return true;
}
}  // namespace

// Returns the directed edge count. A short output buffer receives no partial data.
extern "C" int crystal_edges(int n, int k, const double *frac, const double *raw,
                             int capacity, int64_t *src, int64_t *dst, float *r) try {
    double cell[9];
    for (int j = 0; j < 9; ++j) cell[j] = rounded(raw[j], 1e5);
    double volume = 0;
    const Vec reciprocal = reciprocal_lengths(cell, volume);
    double longest = 0;
    for (int j = 0; j < 9; j += 3) {
        longest = std::max(longest, rounded(length({cell[j], cell[j + 1], cell[j + 2]}), 1e6));
    }
    Vec lower = {frac[0], frac[1], frac[2]}, upper = lower;
    std::vector<Vec> sites(n);
    for (int i = 0; i < n; ++i) {
        const double *f = frac + i * 3;
        for (int d = 0; d < 3; ++d) {
            if (!std::isfinite(f[d]) || std::abs(f[d]) > 1e6) return -1;
            lower[d] = std::min(lower[d], std::floor(f[d]));
            upper[d] = std::max(upper[d], std::ceil(f[d]));
        }
        sites[i] = project({f[0], f[1], f[2]}, cell);
    }
    Vec min_site = sites[0], max_site = sites[0];
    for (const auto &site : sites) {
        for (int d = 0; d < 3; ++d) {
            min_site[d] = std::min(min_site[d], site[d]);
            max_site[d] = std::max(max_site[d], site[d]);
        }
    }
    // Probe a sphere with k+14 sites at the mean density. If it finds fewer than k
    // neighbors, repeat the site search at the full reference radius.
    const double estimate = std::cbrt((k + 14) * volume * 3 / (2 * two_pi * n));
    std::vector<Key> edges;
    std::vector<Candidate> candidates;
    std::vector<Translation> translations, nearby;
    double radius = 8;
    while (true) {
        Image lo, hi;
        double image_count = 1;
        for (int d = 0; d < 3; ++d) {
            const double extent = std::ceil((radius + min_distance) * reciprocal[d] / two_pi);
            if (!(extent >= 1 && extent <= 1e6)) return -1;
            lo[d] = static_cast<int>(lower[d] - extent);
            hi[d] = static_cast<int>(upper[d] + extent);
            image_count *= hi[d] - lo[d];
        }
        // Bound working storage on malformed or nearly singular inputs.
        if (image_count * n > 4000000) return -2;
        translations.clear();
        nearby.clear();
        const double probe = std::min(estimate, radius);
        translations.reserve(static_cast<size_t>(image_count));
        for (int x = lo[0]; x < hi[0]; ++x) {
            for (int y = lo[1]; y < hi[1]; ++y) {
                for (int z = lo[2]; z < hi[2]; ++z) {
                    const Vec shift = {double(x), double(y), double(z)};
                    const Translation t = {{x, y, z}, project(shift, raw)};
                    // Interval endpoints use the same arithmetic as a candidate.
                    // Monotonicity gives a lower bound for every pair in this image.
                    Vec separation;
                    for (int d = 0; d < 3; ++d) {
                        const double left = (t.offset[d] + min_site[d]) - max_site[d];
                        const double right = (t.offset[d] + max_site[d]) - min_site[d];
                        separation[d] = std::max({0.0, left, -right});
                    }
                    const double bound = length(separation);
                    if (probe < radius && bound <= probe) nearby.push_back(t);
                    if (bound <= radius) translations.push_back(t);
                }
            }
        }
        edges.clear();
        int i = 0;
        for (; i < n; ++i) {
            if (probe < radius && select_shell(i, sites, nearby, k, probe, candidates, edges)) continue;
            if (!select_shell(i, sites, translations, k, radius, candidates, edges)) break;
        }
        if (i == n) break;
        radius = radius < longest ? longest : radius * 2;
    }
    std::sort(edges.begin(), edges.end());
    edges.erase(std::unique(edges.begin(), edges.end()), edges.end());
    const int count = 2 * static_cast<int>(edges.size());
    if (capacity < count) return count;
    int p = 0;
    for (const auto &key : edges) {
        const int a = key[0], b = key[1];
        src[p] = dst[p + 1] = a;
        dst[p] = src[p + 1] = b;
        Vec f;
        for (int d = 0; d < 3; ++d) {
            f[d] = (frac[3 * b + d] + key[d + 2]) - frac[3 * a + d];
        }
        const Vec displacement = project(f, cell);
        for (int d = 0; d < 3; ++d) {
            r[3 * p + d] = static_cast<float>(displacement[d]);
            r[3 * (p + 1) + d] = -r[3 * p + d];
        }
        p += 2;
    }
    return count;
} catch (const std::bad_alloc &) {
    return -2;
}
