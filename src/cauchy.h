#ifndef CAUCHY_H
#define CAUCHY_H

#include <vector>
#include <cstdint>

uint64_t splitmix64(uint64_t x);

double cauchy_entry(uint64_t sigma, int j, uint32_t ip);

struct CauchySketch {
    int k;
    uint64_t sigma;
    std::vector<double> y;

    CauchySketch();
    CauchySketch(int k_, uint64_t sigma_);
    void reset();
    void update(uint32_t ip, long long c);
    double estimate_l1(const CauchySketch& other) const;
    double estimate_l1_sin_verificar(const CauchySketch& other) const;
};

#endif
