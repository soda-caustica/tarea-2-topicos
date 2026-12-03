#include "exact.h"
#include <unordered_set>

long long exact_l1(const std::unordered_map<uint32_t,long long>& a, const std::unordered_map<uint32_t,long long>& b) {
    long long sum = 0;
    std::unordered_set<uint32_t> seen;
    for (std::unordered_map<uint32_t,long long>::const_iterator it = a.begin(); it != a.end(); it++) {
        uint32_t ip = it->first;
        long long ca = it->second;
        long long cb = 0;
        std::unordered_map<uint32_t,long long>::const_iterator itb = b.find(ip);
        if (itb != b.end()) cb = itb->second;
        long long diff = ca - cb;
        if (diff < 0) diff = -diff;
        sum = sum + diff;
        seen.insert(ip);
    }
    for (std::unordered_map<uint32_t,long long>::const_iterator it = b.begin(); it != b.end(); it++) {
        uint32_t ip = it->first;
        if (seen.find(ip) != seen.end()) continue;
        long long cb = it->second;
        long long diff = cb; // a[ip]=0
        sum = sum + diff;
    }
    return sum;
}
