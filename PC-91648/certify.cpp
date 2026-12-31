// Integer upper and lower enclosures for all path probabilities at once.
// g++ -O3 -std=c++17 -march=native certify.cpp -o certify
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <vector>

using Weight = std::uint64_t;
using Mask = std::uint32_t;
constexpr Weight unit = Weight(1) << 55;
std::uint32_t choose[32][32]{};

struct Value {
    Weight all_hi = 0;
    Weight corner_lo = 0;
    Weight other_hi = 0;
};

struct Shape {
    Mask mask;
    unsigned rank;
};

static unsigned bits(Mask mask) { return __builtin_popcount(mask); }
static Mask low(Mask mask) { return mask & -mask; }
static unsigned index_of(Mask single) { return __builtin_ctz(single); }

// One bit per row, traversed from top to bottom. A 1 followed by a 0 may move.
static Mask choices(Mask shape, int width) {
    const Mask movable = (Mask(1) << (2*width - 1)) - 1;
    return shape & ~(shape >> 1) & movable;
}

static unsigned position(Mask active, Mask mark) {
    assert(active & mark);
    return bits(active & (mark - 1));
}

void solve(unsigned n) {
    const unsigned m = n+1;
    assert(n >= 1 && m <= 15);
    const unsigned count = choose[2*m][m];
    std::vector<std::vector<Shape>> layers(m*m + 1);
    std::vector<unsigned> offsets(count);
    Mask mask = (Mask(1) << m) - 1;
    for (unsigned rank = 0; rank < count; ++rank) {
        unsigned area = 0, row = 0;
        for (Mask s = mask; s; s -= low(s)) {
            area += index_of(low(s)) - row++;
        }
        layers[area].push_back({mask, rank});
        Mask bit = low(mask), raised = mask + bit;
        mask = raised | (((raised ^ mask) >> 2) / bit);
    }
    std::vector<Value> later, current;
    std::uint64_t marked_count = 0;
    for (int area = int(m*m)-1; area >= 0; --area) {
        std::size_t size = 0;
        for (const auto& shape : layers[area]) {
            offsets[shape.rank] = unsigned(size);
            size += bits(choices(shape.mask, m));
        }
        assert(size < UINT32_MAX);
        marked_count += size;
        current.assign(size, {});
        if (area == int(m*m)-1) {
            assert(size == 1);
            current[0] = {unit, unit, 0};
            current.swap(later);
            continue;
        }
        #pragma omp parallel for schedule(static) if(size > 10000)
        for (std::size_t a = 0; a < layers[area].size(); ++a) {
            auto shape = layers[area][a];
            Mask active = choices(shape.mask, m);
            Value *sums = current.data() + offsets[shape.rank];
            unsigned degree = bits(active);
            for (Mask rest = active; rest; rest -= low(rest)) {
                Mask moving = low(rest);
                unsigned j = index_of(moving);
                unsigned r = bits(shape.mask & (moving-1));
                unsigned child = shape.rank + choose[j][r];
                Mask after = choices(shape.mask + moving, m);
                const Value *src = later.data() + offsets[child];
                unsigned parent_index = 0;
                for (Mask left = active; left; left -= low(left)) {
                    Mask tag = low(left);
                    auto &v = sums[parent_index++];
                    if (tag != moving) {
                        const auto &u = src[position(after, tag)];
                        v.all_hi += u.all_hi;
                        v.corner_lo += u.corner_lo;
                        v.other_hi += u.other_hi;
                    } else {
                        Mask e = moving << 1, h = moving >> 1;
                        Value east = (after & e) ? src[position(after,e)] : Value{};
                        Value north = (after & h) ? src[position(after,h)] : Value{};
                        v.all_hi += std::max(east.all_hi, north.all_hi);
                        if (j-r < n) {
                            v.corner_lo += east.corner_lo;
                            v.other_hi += (area == 0) ? east.other_hi :
                                std::max(east.other_hi, north.all_hi);
                        } else {
                            v.corner_lo += north.corner_lo;
                        }
                    }
                }
            }
            for (unsigned l=0; l<degree; ++l) {
                auto &v = sums[l];
                v.all_hi = (v.all_hi + degree-1) / degree;
                v.other_hi = (v.other_hi + degree-1) / degree;
                v.corner_lo /= degree;
                assert(v.all_hi <= unit && v.other_hi <= unit && v.corner_lo <= unit);
            }
        }
        current.swap(later);
    }
    assert(later.size()==1 && marked_count == std::uint64_t(m)*choose[2*m-1][m-1]);
    const Value v = later[0];
    std::cout << n << " " << count << " " << marked_count << " " << unit
              << " " << v.corner_lo << " " << v.other_hi << " " << v.all_hi
              << " " << (v.other_hi < v.corner_lo ? "PASS" : "INCONCLUSIVE") << std::endl;
}

int main(int argc, char** argv) {
    for (int row=0;row<32;++row) {
        choose[row][0]=1;
        for (int j=1;j<=row;++j) choose[row][j]=choose[row-1][j-1]+choose[row-1][j];
    }
    std::cout << "n shapes marked scale corner_lower noncorner_upper adaptive_upper verdict\n";
    for (int i=1; i<argc; ++i) solve(std::stoul(argv[i]));
}
