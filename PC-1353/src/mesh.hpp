// Periodic triangulation with counterclockwise neighbour rings. Point comes from mc.cpp.
#pragma once
#include <array>
#include <stdexcept>
#include <utility>

namespace topology {

constexpr int capacity = 24;

struct Ring {
    int degree = 0;
    std::array<int, capacity> sites{};

    int index(int j) const {
        for (int k = 0; k < degree; ++k) {
            if (sites[k] == j) return k;
        }
        return -1;
    }
    int prev(int k) const { return sites[k == 0 ? degree-1 : k-1]; }
    int next(int k) const { return sites[k+1 == degree ? 0 : k+1]; }
    int across(int j) const {
        const int k = index(j);
        if (k < 0) throw std::runtime_error("Missing triangle side");
        return prev(k);
    }
    void remove(int j) {
        const int k = index(j);
        if (k < 0 || degree <= 3) throw std::runtime_error("Invalid edge deletion");
        std::move(sites.begin()+k+1, sites.begin()+degree, sites.begin()+k);
        --degree;
    }
    void insert(int left, int j, int right) {
        const int k = index(left);
        if (k < 0 || next(k) != right || index(j) != -1 || degree >= capacity) {
            throw std::runtime_error("Invalid diagonal insertion");
        }
        std::move_backward(sites.begin()+k+1, sites.begin()+degree, sites.begin()+degree+1);
        sites[k+1] = j;
        ++degree;
    }
};

struct Census { int charge, isolated; };
struct Flip { int a, b, c, d; };

static inline Point relative(Point p, Point origin, double box) {
    const double x = p.x-origin.x, y = p.y-origin.y;
    return {x-box*std::nearbyint(x/box), y-box*std::nearbyint(y/box)};
}
static inline double cross(Point a, Point b) { return a.x*b.y - b.x*a.y; }
static inline double norm2(Point a) { return a.x*a.x + a.y*a.y; }

// With (0,a,b) counterclockwise, d lies inside its circumdisk iff det < 0.
static inline bool inside(Point a, Point b, Point d) {
    const double det = norm2(a)*cross(b,d) + norm2(b)*cross(d,a) + norm2(d)*cross(a,b);
    if (std::abs(det) < 1e-12) throw std::runtime_error("Near-cocircular predicate");
    return det < 0;
}

class Mesh {
    const std::vector<Point>& xy;
    const double box;
    std::vector<Ring> rings;
    std::vector<std::pair<int, Ring>> backup;
    std::vector<std::pair<int, int>> work;

    int sole_defect(int i) const {
        int result = -1;
        const auto& r = rings[i];
        for (int k = 0; k < r.degree; ++k) {
            const int j = r.sites[k];
            if (rings[j].degree == 6) continue;
            if (result >= 0) return -1;
            result = j;
        }
        return result;
    }

    void flip(int a, int b, int c, int d) {
        for (int i : {a, b, c, d}) backup.emplace_back(i, rings[i]);
        // The old CCW triangles are (a,b,c) and (b,a,d).
        rings[a].remove(b);
        rings[b].remove(a);
        rings[c].insert(a, d, b);
        rings[d].insert(b, c, a);
        flips.push_back({a, b, c, d});
        work.emplace_back(a, c);
        work.emplace_back(c, b);
        work.emplace_back(b, d);
        work.emplace_back(d, a);
    }

public:
    std::vector<Flip> flips;

    Mesh(const std::vector<Point>& points, double length, const int* initial)
            : xy(points), box(length), rings(points.size()) {
        for (auto& r: rings) {
            r.degree = *initial++;
            if (r.degree < 3 || r.degree > capacity) throw std::runtime_error("Bad degree");
            for (int k = 0; k < r.degree; ++k) {
                int j = *initial++;
                if (j < 0 || j >= int(points.size())) throw std::runtime_error("Bad id");
                r.sites[k] = j;
            }
        }
    }

    Census census() const {
        Census result{0,0};
        for (int i = 0; i < int(rings.size()); ++i) {
            const int degree = rings[i].degree;
            result.charge += std::abs(6-degree);
            if (degree != 5) continue;
            const int j = sole_defect(i);
            if (j >= 0 && rings[j].degree == 7 && sole_defect(j) == i) ++result.isolated;
        }
        return result;
    }

    // A single-site proposal changes only circumdisks incident to that site.
    // Both radial edges and opposite ring edges have to be checked.
    bool needs_update(int i) const {
        const auto& r = rings[i];
        const Point origin = xy[i];
        Point prev = relative(xy[r.prev(0)], origin, box);
        Point a = relative(xy[r.sites[0]], origin, box);
        bool changed = false;
        for (int k = 0; k < r.degree; ++k) {
            const int j = r.sites[k];
            const int next = r.next(k);
            const Point b = relative(xy[next], origin, box);
            if (cross(a,b) <= 0) throw std::runtime_error("Inverted trial triangle");
            const int opposite = rings[j].across(next);
            const Point external = relative(xy[opposite], origin, box);
            changed |= inside(a,b,prev) || inside(a,b,external);
            prev = a;
            a = b;
        }
        return changed;
    }

    void update(int i) {
        backup.clear();
        flips.clear();
        work.clear();
        const auto& r = rings[i];
        for (int k = 0; k < r.degree; ++k) {
            work.emplace_back(i, r.sites[k]);
            work.emplace_back(r.sites[k], r.next(k));
        }
        while (!work.empty()) {
            const auto [a,b] = work.back();
            work.pop_back();
            const int k = rings[a].index(b);
            if (k < 0) continue;
            const int c = rings[a].next(k);
            const int d = rings[a].prev(k);
            const Point pb = relative(xy[b], xy[a], box);
            const Point pc = relative(xy[c], xy[a], box);
            const Point pd = relative(xy[d], xy[a], box);
            if (cross(pb,pc) <= 0 || cross(pd,pb) <= 0) {
                throw std::runtime_error("Inconsistent winding");
            }
            if (inside(pb, pc, pd)) flip(a, b, c, d);
            if (flips.size() > 100) throw std::runtime_error("Nonconvergent local update");
        }
        if (flips.empty()) throw std::runtime_error("Inconsistent circumcircle tests");
    }

    void undo() {
        for (auto it = backup.rbegin(); it != backup.rend(); ++it) rings[it->first] = it->second;
    }
};

} // namespace topology
