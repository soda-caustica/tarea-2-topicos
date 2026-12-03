#ifndef CACHE_H
#define CACHE_H

#include "cauchy.h"
#include <unordered_map>
#include <cstdint>

struct SimpleCache {
    int B;
    std::unordered_map<uint32_t, long long> mp;
    long long packets_seen;
    long long updates_done; // number of update calls made to sketch via flush

    SimpleCache();
    void init(int B_);
    void register_packet(CauchySketch& sk, uint32_t ip);
    void flush(CauchySketch& sk);
};

#endif
