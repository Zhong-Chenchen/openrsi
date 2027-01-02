// Bidegree (3,3) Macaulay matrix, decomposed into translation and weight sectors.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <vector>

constexpr int p = 11;
int mod(int a) { return (a % p + p) % p; }

struct Monomial {
    std::vector<int> x, y;
    bool operator<(const Monomial& other) const {
        return x == other.x ? y < other.y : x < other.x;
    }
    Monomial shift(int amount) const {
        Monomial out = *this;
        for (auto part : {&out.x, &out.y}) {
            for (int& j : *part) j = mod(j + amount);
            std::sort(part->begin(), part->end());
        }
        return out;
    }
    int weight() const {
        int w = 0;
        for (int i : x) w += i;
        for (int i : y) w -= i;
        return mod(w);
    }
    Monomial multiply(int a, int b) const {
        Monomial out = *this;
        out.x.insert(std::upper_bound(out.x.begin(), out.x.end(), a), a);
        out.y.insert(std::upper_bound(out.y.begin(), out.y.end(), b), b);
        return out;
    }
};

using List = std::vector<std::vector<int>>;
void tuples(List& result, std::vector<int>& chosen, int degree) {
    if ((int)chosen.size() == degree) {
        result.push_back(chosen);
        return;
    }
    for (int i = chosen.empty() ? 0 : chosen.back(); i < p; ++i) {
        chosen.push_back(i);
        tuples(result, chosen, degree);
        chosen.pop_back();
    }
}

struct OrbitBasis {
    std::array<std::vector<Monomial>, p> reps;
    std::map<Monomial, std::pair<int, int>> lookup;
    explicit OrbitBasis(int degree) {
        List indices;
        std::vector<int> tmp;
        tuples(indices, tmp, degree);
        for (const auto& x : indices) for (const auto& y : indices) {
            Monomial m{x, y};
            if (lookup.count(m)) continue;
            auto& block = reps[m.weight()];
            int number = block.size();
            block.push_back(m);
            for (int j = 0; j < p; ++j) {
                bool added = lookup.emplace(m.shift(j), std::make_pair(number, j)).second;
                assert(added);
            }
        }
        assert(lookup.size() == indices.size() * indices.size());
        for (const auto& block : reps) assert(block.size() == reps[0].size());
    }
};

using Matrix = std::vector<std::vector<int>>;
int rank(Matrix& rows, int prime) {
    std::vector<int> inverse(prime);
    for (int i = 1; i < prime; ++i) {
        for (int j = 1; j < prime; ++j)
            if (i*j % prime == 1) inverse[i] = j;
        assert(inverse[i]);
    }
    int height = rows.size(), width = rows.front().size(), r = 0;
    // Store nonnegative unreduced entries. Each new pivot contributes at most
    // (prime-1)^2 per entry, so one final modular reduction per pivot suffices.
    assert(std::int64_t(width+1)*prime*prime < INT32_MAX);
    for (int k = 0; k < width && r < height; ++k) {
        int pivot = r;
        while (pivot < height && rows[pivot][k] % prime == 0) ++pivot;
        if (pivot == height) continue;
        std::swap(rows[pivot], rows[r]);
        auto& v = rows[r];
        int t = inverse[v[k] % prime];
        for (int j = k; j < width; ++j) v[j] = v[j] % prime * t % prime;
        for (int i = r+1; i < height; ++i) {
            auto& u = rows[i];
            int scale = u[k] % prime;
            if (scale == 0) continue;
            scale = prime - scale;
            for (int j = k; j < width; ++j) u[j] += scale * v[j];
        }
        ++r;
    }
    return r;
}

int main(int argc, char** argv) {
    // Default: computational basis plus B_0 and B_1.
    int prime = argc > 1 ? std::stoi(argv[1]) : 23;
    int bases = argc > 2 ? std::stoi(argv[2]) : 3;
    int blocks = argc > 3 ? std::stoi(argv[3]) : p*p;
    assert(2 <= bases && bases <= 11 && 1 <= blocks && blocks <= p*p);
    assert(prime >= 23 && prime <= 1000);
    int root = 2;
    for (; root < prime; ++root) {
        int x = 1;
        for (int i = 0; i < p; ++i) x = x * root % prime;
        if (x == 1) break;
    }
    assert(root < prime);
    std::array<int,p> power{1};
    for (int i = 1; i < p; ++i) power[i] = power[i-1] * root % prime;
    OrbitBasis small(2), large(3);
    assert(small.reps[0].size() == 36 && large.reps[0].size() == 676);
    std::vector<std::pair<int,int>> generators;
    for (int j = 1; j < p; ++j) {
        generators.emplace_back(0, j);
        for (int a = 0; a < bases-1; ++a) generators.emplace_back(j, mod(-2*a*j));
    }
    int total = 0, good = 0;
    std::cout << "prime=" << prime << " root=" << root << " bases=" << bases
              << " generators=" << generators.size() << " blocks=" << blocks << std::endl;
    for (int idx = 0; idx < blocks; ++idx) {
        int k = idx / p, l = idx % p;
        int width = large.reps[k].size();
        Matrix rows;
        for (auto [d, f] : generators) {
            for (const auto& m : small.reps[mod(k-d)]) {
                rows.emplace_back(width, 0);
                auto& row = rows.back();
                for (int j = 0; j < p; ++j) {
                    auto h = m.multiply(mod(j+d), j);
                    assert(h.weight() == k);
                    auto [column, shift] = large.lookup.at(h);
                    row[column] = (row[column] + power[mod(f*j + l*shift)]) % prime;
                }
            }
        }
        int r = rank(rows, prime);
        total += width - r;
        if (bases == 3 && k != 0) {
            for (int a : {3, 4, 5, 7, 8, 9}) {
                if (mod(2*a*k) != l) continue;
                assert(width == 676 && rows.size() == 1080);
                if (r != 675) return 1;
                ++good;
            }
        }
        std::cout << "k=" << k << " l=" << l << " rank=" << r << " codim=" << width-r << std::endl;
    }
    std::cout << "total_quotient_bound=" << total << std::endl;
    if (blocks == p*p) {
        if (bases == 3) {
            if (good != 60) return 1;
            std::cout << "PASS all 60 target blocks have codimension one" << std::endl;
            return 0;
        }
        int expected = (p+1-bases)*p;
        assert(total >= expected);
        if (total != expected) return 1;
        std::cout << "PASS dimensions match all remaining standard projectors" << std::endl;
    }
}
