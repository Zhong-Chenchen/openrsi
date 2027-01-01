// Independent check of every binary case-weight assignment in the 28-source study.
// Enumerate two 14-bit halves. Eight weighted moments suffice for a sign test.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <limits>
#include <vector>

using Moments = std::array<double, 8>;
constexpr int half = 14;

std::vector<Moments> sums(const Moments* values, double extra) {
    std::vector<Moments> output(1 << half);
    for (int i = 0; i < half; ++i) {
        for (int j = 0; j < (1 << i); ++j) {
            auto& row = output[j + (1 << i)];
            for (int k = 0; k < 8; ++k)
                row[k] = output[j][k] + extra * values[i][k];
        }
    }
    return output;
}

int main() {
    double ratio;
    while (std::cin >> ratio) {
        Moments sample[2*half];
        Moments total{};
        for (auto& row : sample) {
            double c, x, y;
            if (!(std::cin >> c >> x >> y)) return 2;
            row = {1, c, x, y, c*c, c*x, c*y, x*y};
            for (int k = 0; k < 8; ++k) total[k] += row[k];
        }
        const auto left = sums(sample, ratio-1);
        const auto right = sums(sample + half, ratio-1);
        double maximum = -std::numeric_limits<double>::infinity();
        for (auto a : left) {
            for (int k = 0; k < 8; ++k) a[k] += total[k];
            for (const auto& b : right) {
                const double n = a[0] + b[0], c = a[1] + b[1];
                const double x = a[2] + b[2], y = a[3] + b[3];
                const double cc = n*(a[4]+b[4]) - c*c;
                const double cx = n*(a[5]+b[5]) - c*x;
                const double cy = n*(a[6]+b[6]) - c*y;
                const double xy = n*(a[7]+b[7]) - x*y;
                maximum = std::max(maximum, cc*xy - cx*cy);
            }
        }
        std::cout.precision(16);
        std::cout << maximum << std::endl;
        if (!std::isfinite(maximum) || maximum >= 0) return 1;
    }
}
