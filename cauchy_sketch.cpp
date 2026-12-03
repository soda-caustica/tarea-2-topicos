#include <bits/stdc++.h>
using namespace std;

// splitmix64 mixer
static inline uint64_t splitmix64(uint64_t x) {
    x += 0x9E3779B97F4A7C15ULL;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
    return x ^ (x >> 31);
}

// Generate Cauchy(0,1) entry C_{j,i} from (sigma, j, i)
// Simple deterministic method: mix sigma,j,i then map to (0,1) then tan(pi*(u-0.5))
static inline double cauchy_entry(uint64_t sigma, int j, uint32_t ip) {
    uint64_t z = sigma;
    z ^= (uint64_t)(j + 1) * 0x9E3779B97F4A7C15ULL;
    z = splitmix64(z);
    z ^= (uint64_t)ip;
    z = splitmix64(z);
    // convert to uniform in (0,1)
    // use top 53 bits for double mantissa
    const double inv2_64 = 5.421010862427522e-20; // 1/2^64
    double u = ((double)z + 0.5) * inv2_64; // in (0,1)
    if (u <= 0.0) u = 1e-18;
    if (u >= 1.0) u = 1.0 - 1e-18;
    return tan(M_PI * (u - 0.5));
}

struct CauchySketch {
    int k;
    uint64_t sigma;
    vector<double> y;

    CauchySketch(int k_, uint64_t sigma_) : k(k_), sigma(sigma_), y(k_, 0.0) {}

    void reset() {
        fill(y.begin(), y.end(), 0.0);
    }

    // add count c for IP (as 32-bit)
    void update(uint32_t ip, long long c = 1) {
        if (c == 0) return;
        double cd = (double)c;
        for (int j = 0; j < k; j++) {
            double cj = cauchy_entry(sigma, j, ip);
            y[j] += cd * cj;
        }
    }

    // estimate L1 distance between this sketch and other
    double estimate_l1(const CauchySketch& other) const {
        vector<double> vals;
        vals.reserve(k);
        for (int j = 0; j < k; j++) {
            vals.push_back(fabs(y[j] - other.y[j]));
        }
        nth_element(vals.begin(), vals.begin() + vals.size()/2, vals.end());
        return vals[vals.size()/2];
    }
};

int main() {
    // Example usage (simple)
    ios::sync_with_stdio(false);
    cin.tie(NULL);

    int k = 128;
    uint64_t sigma = 42;

    CauchySketch skA(k, sigma);
    CauchySketch skB(k, sigma);

    // Example: stream updates (ip as uint32)
    // skA.update(ip, count)
    // skB.update(ip, count)
    // double est = skA.estimate_l1(skB);

    cout << "Cauchy sketch (simple) ready. k=" << k << " sigma=" << sigma << "\n";
    return 0;
}
