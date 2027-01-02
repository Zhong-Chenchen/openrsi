// Exact finite-memory upper bounds on the probabilities of canonical geodesics.
// Build with g++ -O3 -std=c++17 paths.cpp -o paths (keep assertions enabled).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

using Int = std::uint64_t;
using Wide = unsigned __int128;

constexpr int stride = 64;
constexpr int step[] = {1, stride, -1, -stride};
constexpr Int scale = Int(1) << 41;
constexpr int max_width = 18;

struct Path {
    int point[max_width + 1]{};
    int dir[max_width]{};

    // Normalize the first step to east. A stride of 64 prevents coordinate aliasing.
    Path(int length, int code) {
        point[1] = 1;
        for (int j = length - 1; j > 0; --j) {
            dir[j] = code % 3 - 1;
            code /= 3;
        }
        for (int j = 1; j < length; ++j) {
            dir[j] = (dir[j - 1] + dir[j] + 4) % 4;
            point[j + 1] = point[j] + step[dir[j]];
        }
    }

    bool simple(int length) const {
        for (int j = 4; j <= length; ++j)
            for (int i = j - 4; i >= 0; i -= 2)
                if (point[i] == point[j]) return false;
        return true;
    }

    int chords(int limit, bool corners) const {
        int total = 0;
        for (int j = 3; j <= limit; j += 2)
            total += corners ? std::abs(point[j]) == stride : point[j] == -1;
        return total;
    }

    // One unit for a horizontal-then-vertical turn, less any turns whose
    // alternative middle vertex lies on the path and is charged here locally.
    int exponent(int limit, int axis) const {
        int count = 0;
        if (axis == 0 && dir[1] % 2 == 1) {
            ++count;
            for (int j = 3; j <= limit; j += 2)
                if (point[j] == step[dir[1]]) --count;
        }
        for (int i = 1; i <= limit; i += 2) {
            if (dir[i] % 2 != axis || dir[i + 1] % 2 == axis) continue;
            if (point[i] + step[dir[i + 1]] != 0) continue;
            int endpoint = axis == 0 ? i : i + 2;
            assert(endpoint >= 3 && std::abs(point[endpoint]) == stride);
            if (endpoint <= limit) --count;
        }
        assert(count >= -2 && count <= 1);
        return count;
    }
};

struct Row {
    int next[3]{};
    int coefficient[3]{};
    int size = 0;
};

struct Matrix {
    int width;
    bool corners;
    std::vector<Row> rows;
    std::uint64_t transitions = 0;

    Matrix(int length, bool corner_rule) : width(length), corners(corner_rule) {
        assert(width >= 5 && width <= max_width);
        const int axes = corners ? 2 : 1;
        int words = 1;
        for (int i = 0; i < width - 2; ++i) words *= 3;
        std::vector<int> index(words, -1);
        int valid = 0;
        for (int code = 0; code < words; ++code)
            if (Path(width - 1, code).simple(width - 1)) index[code] = valid++;
        rows.resize(axes * valid);
        for (int code = 0; code < words; ++code) {
            if (index[code] < 0) continue;
            for (int turn = 0; turn < 3; ++turn) {
                int word = code * 3 + turn;
                Path path(width, word);
                if (!path.simple(width)) continue;
                int target = index[word % words];
                assert(target >= 0);
                int limit = corners ? width - 2 : width;
                int m = path.chords(limit, corners);
                for (int axis = 0; axis < axes; ++axis) {
                    int power = corners ? path.exponent(limit, axis) : 0;
                    int new_axis = (axis + path.dir[1]) % axes;
                    Row &row = rows[axes * index[code] + axis];
                    row.next[row.size] = axes * target + new_axis;
                    row.coefficient[row.size] = 4 * m + power + 2;
                    ++row.size;
                    ++transitions;
                }
            }
        }
    }

    bool certify(int numerator, int denominator, int iterations) const {
        assert(denominator > 0 && denominator <= 10000);
        assert(numerator > 0 && numerator < denominator);
        // q=(4d-e)/(4d)=Q/H, and the common denominator is H^2 Q^2.
        Int H = 4 * denominator, Q = H - numerator;
        Int divisor = H * H * Q * Q;
        Int coeff[12]{};
        for (int m = 0; m <= (corners ? 2 : 1); ++m) {
            int base = denominator + (1 - (corners ? 1 : 2) * m) * numerator;
            for (int power = -2; power <= 1; ++power) {
                Int value = base;
                for (int j = 0; j < 2 + power; ++j) value *= Q;
                for (int j = 0; j < 1 - power; ++j) value *= H;
                coeff[4 * m + power + 2] = value;
            }
        }
        std::vector<Int> v(rows.size(), scale), out(rows.size());
        std::cout << (corners ? "corner" : "stick") << " W=" << width
                  << " eps=" << numerator << "/" << denominator
                  << " states=" << rows.size() << " transitions=" << transitions;
        for (int n = 1; n <= iterations; ++n) {
            Int maximum = 0;
            int exceptions = 0;
            for (std::size_t i = 0; i < rows.size(); ++i) {
                const auto &row = rows[i];
                Wide sum = 0;
                for (int j = 0; j < row.size; ++j)
                    sum += Wide(coeff[row.coefficient[j]]) * v[row.next[j]];
                Wide next = (sum + divisor - 1) / divisor;
                assert(next < std::numeric_limits<Int>::max());
                out[i] = Int(next);
                maximum = std::max(maximum, out[i]);
                if (out[i] && out[i] >= v[i]) ++exceptions;
            }
            if (maximum < scale || exceptions == 0) {
                std::cout << " iteration=" << n << " max=" << maximum
                          << " nondecreasing_positive=" << exceptions << " PASS\n";
                return true;
            }
            if (n == iterations) {
                std::cout << " iteration=" << n << " max=" << maximum
                          << " nondecreasing_positive=" << exceptions << " INCONCLUSIVE\n";
            }
            v.swap(out);
        }
        return false;
    }
};

int main(int argc, char **argv) {
    if (argc < 6) {
        std::cerr << "Usage: paths corner|stick width denominator iterations numerator...\n";
        return 2;
    }
    std::string model = argv[1];
    assert(model == "corner" || model == "stick");
    Matrix matrix(std::stoi(argv[2]), model == "corner");
    bool pass = true;
    for (int i = 5; i < argc; ++i)
        if (!matrix.certify(std::stoi(argv[i]), std::stoi(argv[3]), std::stoi(argv[4]))) pass = false;
    return pass ? 0 : 1;
}
