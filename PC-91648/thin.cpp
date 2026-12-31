// Three-row rectangle. Compare all interior paths via a scalar corner sequence.
// No shape masks, marked states, or adaptive policies are used here.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using Unit = std::uint64_t;
using Wide = __uint128_t;
constexpr Unit scale = Unit(1) << 58;

struct Enclosure {
    Unit lo;
    Unit hi;
};

Enclosure mean(Enclosure sum, unsigned clocks) {
    return {sum.lo / clocks, (sum.hi + clocks - 1) / clocks};
}

Enclosure plus(Enclosure x, Enclosure y) {
    return {x.lo + y.lo, x.hi + y.hi};
}

Unit up(Wide numerator, Unit denominator) {
    return Unit((numerator + denominator - 1) / denominator);
}

int main(int argc, char **argv) {
    if (argc != 2) throw std::invalid_argument("supply maximum horizontal size");
    const unsigned limit = std::stoul(argv[1]);
    if (limit == 0 || limit > 4096) throw std::invalid_argument("supported sizes 1..4096");
    const unsigned stride = limit + 1;
    // c increases through the outer loop. Only the preceding value of c is
    // still needed at a given (a,b); the other two predecessors are current.
    std::vector<Enclosure> table(std::size_t(stride) * stride);
    std::vector<Enclosure> corner(stride);
    std::vector<Unit> q(stride);
    corner[0] = table[0] = {scale, scale};
    q[0] = scale;
    std::cout << "length corner_lower corner_upper competitor_upper maximizing_cut verdict\n";
    for (unsigned c = 1; c <= limit; ++c) {
        q[c] = up(Wide(q[c-1]) * (2*c-1), 2*c);
        for (unsigned b = 0; b <= c; ++b) {
            Enclosure *row = table.data() + b * stride;
            for (unsigned a = 0; a <= b; ++a) {
                Enclosure sum = c>b ? row[a] : Enclosure{0,0};
                if (a>0) sum = plus(sum, row[a-1]);
                if (b>a) sum = plus(sum, table[(b-1)*stride+a]);
                row[a] = mean(sum, 1 + (a>0) + (b>a));
                assert(row[a].lo <= row[a].hi && row[a].hi <= scale);
            }
        }
        const Enclosure *diagonal = table.data() + c*stride;
        Enclosure p = diagonal[0];
        for (unsigned a = 1; a <= c; ++a) p = mean(plus(p,diagonal[a]),2);
        corner[c] = p;
        Unit competitor = 0;
        unsigned maximizing_cut = 0;
        for (unsigned cut = 1; cut <= c/2; ++cut) {
            Unit bound = up(Wide(q[cut]) * corner[c-cut].hi, scale);
            if (bound > competitor) {
                competitor = bound;
                maximizing_cut = cut;
            }
        }
        std::cout << c << " " << p.lo << " " << p.hi << " " << competitor
                  << " " << maximizing_cut << " " << (p.lo > competitor ? "PASS" : "INCONCLUSIVE") << "\n";
    }
}
