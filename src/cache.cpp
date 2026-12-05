#include "cache.h"

SimpleCache::SimpleCache() {
    B = 0;
    packets_seen = 0;
    updates_done = 0;
}

void SimpleCache::init(int B_) {
    B = B_;
    mp.clear();
    packets_seen = 0;
    updates_done = 0;
}

void SimpleCache::register_packet(CauchySketch& sk, uint32_t ip) {
    packets_seen = packets_seen + 1;
    if (B <= 0) {
        sk.update(ip, 1);
        updates_done = updates_done + 1;
        return;
    }
    if (mp.find(ip) != mp.end()) {
        mp[ip] = mp[ip] + 1;
    } else {
        if ((int)mp.size() >= B) {
            // flush
            flush(sk);
        }
        mp[ip] = 1;
    }
}

void SimpleCache::flush(CauchySketch& sk) {
    for (std::unordered_map<uint32_t,long long>::iterator it = mp.begin(); it != mp.end(); it++) {
        sk.update(it->first, it->second);
        updates_done = updates_done + 1;
    }
    mp.clear();
}
