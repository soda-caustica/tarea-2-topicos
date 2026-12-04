#include "cauchy.h"
#include <cmath>
#include <algorithm>

uint64_t splitmix64(uint64_t x) {
    x = x + 0x9E3779B97F4A7C15ULL;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
    x = x ^ (x >> 31);
    return x;
}

// Entrada(sigma, j, ip) del Algoritmo 1, con j = 1..k.
double cauchy_entry(uint64_t sigma, int j, uint32_t ip) {
    uint64_t s = splitmix64(sigma);
    uint64_t g = splitmix64(s ^ (uint64_t)j);
    uint64_t h = splitmix64(g ^ (uint64_t)ip);
    const double inv2_52 = 2.220446049250313e-16;
    double u = ((double)(h >> 12) + 0.5) * inv2_52;
    return tan(3.14159265358979323846 * (u - 0.5));
}

CauchySketch::CauchySketch() {
    k = 0;
    sigma = 0;
}

CauchySketch::CauchySketch(int k_, uint64_t sigma_) {
    k = k_;
    sigma = sigma_;
    y.assign(k, 0.0);
}

void CauchySketch::reset() {
    for (int i = 0; i < k; i++) {
        y[i] = 0.0;
    }
}

void CauchySketch::update(uint32_t ip, long long c) {
    if (c == 0) {
        return;
    }
    double cd = (double)c;
    for (int j = 1; j <= k; j++) {
        double cj = cauchy_entry(sigma, j, ip);
        y[j - 1] = y[j - 1] + cd * cj;
    }
}

double CauchySketch::estimate_l1(const CauchySketch& other) const {
    std::vector<double> vals;
    vals.resize(k);
    for (int j = 0; j < k; j++) {
        double d = y[j] - other.y[j];
        if (d < 0) d = -d;
        vals[j] = d;
    }
    int mid = k / 2;
    std::nth_element(vals.begin(), vals.begin() + mid, vals.end());
    return vals[mid];
}
