#include "exact.h"

long long exact_l1(const std::unordered_map<uint32_t,long long>& a, const std::unordered_map<uint32_t,long long>& b) {
    long long sum = 0;
    for (std::unordered_map<uint32_t,long long>::const_iterator it = a.begin(); it != a.end(); it++) {
        long long ca = it->second;
        long long cb = 0;
        std::unordered_map<uint32_t,long long>::const_iterator itb = b.find(it->first);
        if (itb != b.end()) cb = itb->second;
        long long diff = ca - cb;
        if (diff < 0) diff = -diff;
        sum = sum + diff;
    }
    for (std::unordered_map<uint32_t,long long>::const_iterator it = b.begin(); it != b.end(); it++) {
        if (a.find(it->first) != a.end()) continue;
        sum = sum + it->second;
    }
    return sum;
}
