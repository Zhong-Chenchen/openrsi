// A weight-restricted Macaulay certificate for two missing coordinates.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <vector>

using Word = std::vector<int>;
using Monomial = std::pair<Word, Word>;
constexpr int p = 11;
int mod(int a) { return (a % p + p) % p; }

std::vector<Word> words(int degree, int first) {
    if (degree == 0) return {Word{}};
    std::vector<Word> result;
    for (int j = first; j < p; ++j)
        for (auto tail : words(degree-1, j)) {
            tail.insert(tail.begin(), j);
            result.push_back(std::move(tail));
        }
    return result;
}

int weight(const Word& x) {
    int s = 0;
    for (int j : x) s += j;
    return mod(s);
}

Word add(Word x, int i) {
    x.insert(std::upper_bound(x.begin(), x.end(), i), i);
    return x;
}

struct Eliminate {
    int prime, n, rank = 0;
    std::vector<int> inv;
    std::vector<std::vector<std::uint16_t>> pivots;
    explicit Eliminate(int q, int width) : prime(q), n(width), inv(q), pivots(n) {
        assert(std::int64_t(width+1)*prime*prime < INT32_MAX);
        for (int i = 1; i < prime; ++i) {
            for (int j = 1; j < prime; ++j)
                if (i*j % prime == 1) inv[i] = j;
            assert(inv[i]);
        }
    }
    void insert(std::vector<int>& row) {
        // All unreduced additions are nonnegative, at most one per pivot.
        for (int j = 0; j < n; ++j) {
            int a = row[j] % prime;
            if (!a) continue;
            auto& basis = pivots[j];
            if (basis.empty()) {
                int multiplier = inv[a];
                basis.resize(n-j);
                for (int i = j; i < n; ++i)
                    basis[i-j] = (row[i] % prime) * multiplier % prime;
                ++rank;
                return;
            }
            int factor = prime - a;
            for (int i = j+1; i < n; ++i) row[i] += factor * basis[i-j];
        }
    }

    std::vector<int> kernel() const {
        assert(rank == n-1);
        std::vector<int> v(n);
        for (int i = n-1; i >= 0; --i) {
            if (pivots[i].empty()) {
                v[i] = 1;
                continue;
            }
            int sum = 0;
            for (int j = i+1; j < n; ++j) sum += pivots[i][j-i] * v[j];
            v[i] = (prime - sum % prime) % prime;
        }
        return v;
    }
};

int main(int argc, char** argv) {
    int prime = argc > 1 ? std::stoi(argv[1]) : 23;
    int m = argc > 2 ? std::stoi(argv[2]) : 4;
    int n = argc > 3 ? std::stoi(argv[3]) : 3;
    int holes = argc > 4 ? std::stoi(argv[4]) : 2;
    assert(23 <= prime && prime <= 199 && m >= 2 && n >= 2 && m <= 5 && n <= 5);
    assert(1 <= holes && holes <= 5);
    std::array<int,p> powers{1};
    int root = 2;
    for (; root < prime; ++root) {
        for (int i = 1; i < p; ++i) powers[i] = powers[i-1]*root % prime;
        if (powers[p-1]*root % prime == 1) break;
    }
    assert(root < prime);
    std::map<Monomial,int> column;
    auto xs = words(m, holes), ys = words(n, holes);
    for (const auto& x : xs) for (const auto& y : ys)
        if (weight(x) == weight(y)) {
            int index = column.size();
            column.emplace(Monomial{x,y}, index);
        }
    std::cout << "prime=" << prime << " root=" << root << " bidegree=" << m
              << "," << n << " zero_indices=0.." << holes-1 << " weight=0"
              << " columns=" << column.size() << std::endl;
    Eliminate elimination(prime, column.size());
    xs = words(m-1, holes);
    ys = words(n-1, holes);
    int rows = 0;
    // For each monomial multiplier, only one nonzero shift can land at weight 0.
    std::vector<int> row(column.size());
    for (const auto& x : xs) for (const auto& y : ys) {
        int d = mod(weight(y) - weight(x));
        if (!d) continue;
        for (int a : {0, 1}) {
            std::fill(row.begin(), row.end(), 0);
            for (int j = holes; j < p; ++j) {
                int i = mod(j + d);
                if (i < holes) continue;
                int c = column.at({add(x, i), add(y, j)});
                row[c] = powers[mod(-2*a*d*j)];
            }
            elimination.insert(row);
            ++rows;
        }
    }
    int codim = column.size() - elimination.rank;
    std::cout << "rows=" << rows << " rank=" << elimination.rank << " codim=" << codim << std::endl;
    if (n == m-1 && codim == 0) {
        std::cout << "PASS every weight-zero monomial vanishes" << std::endl;
        return 0;
    }
    if (n == m-1 && codim == 1) {
        const auto v = elimination.kernel();
        for (const auto& [left, i] : column) {
            if (!v[i]) continue;
            for (const auto& [right, j] : column) {
                if (weight(left.first) != weight(right.first)) continue;
                int k = column.at({left.first, right.second});
                int l = column.at({right.first, left.second});
                int det = v[i]*v[j]-v[k]*v[l];
                if (det % prime == 0) continue;
                std::cout << "flattening minor columns=" << i << ',' << j << ',' << k << ',' << l
                          << " values=" << v[i] << ',' << v[j] << ',' << v[k] << ',' << v[l]
                          << " determinant=" << det << std::endl;
                std::cout << "PASS no nonzero monomial evaluation in the kernel" << std::endl;
                return 0;
            }
        }
    }
    std::cout << "INCONCLUSIVE by the full-row-space criterion" << std::endl;
    return 1;
}
