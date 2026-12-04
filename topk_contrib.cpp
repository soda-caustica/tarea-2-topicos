// Encuentra IPs destino que mas contribuyen a ||a-b||_1 entre dos trazas completas.
#include "record.h"
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <iostream>

struct Stats {
    long long countA;
    long long countB;
};

int main(int argc, char** argv) {
    if (argc < 4) {
        std::cerr << "uso: " << argv[0] << " <trazaA.bin> <trazaB.bin> <topN>\n";
        return 1;
    }
    FILE* fA = fopen(argv[1], "rb");
    FILE* fB = fopen(argv[2], "rb");
    if (!fA) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    if (!fB) {
        std::cerr << "Error: no se pudo abrir " << argv[2] << "\n";
        return 1;
    }
    int topN = atoi(argv[3]);

    std::unordered_map<uint32_t, long long> a, b;
    Record r;
    while (fread(&r, sizeof(Record), 1, fA) == 1) {
        a[r.dst] = a[r.dst] + 1;
    }
    while (fread(&r, sizeof(Record), 1, fB) == 1) {
        b[r.dst] = b[r.dst] + 1;
    }
    fclose(fA);
    fclose(fB);

    struct Item {
        uint32_t ip;
        long long ca;
        long long cb;
        long long contrib;
    };
    std::vector<Item> items;
    // union
    for (std::unordered_map<uint32_t,long long>::iterator it = a.begin(); it != a.end(); it++) {
        uint32_t ip = it->first;
        long long ca = it->second;
        long long cb = 0;
        std::unordered_map<uint32_t,long long>::iterator itb = b.find(ip);
        if (itb != b.end()) cb = itb->second;
        long long d = ca - cb;
        if (d < 0) d = -d;
        Item it2;
        it2.ip = ip;
        it2.ca = ca;
        it2.cb = cb;
        it2.contrib = d;
        items.push_back(it2);
    }
    for (std::unordered_map<uint32_t,long long>::iterator it = b.begin(); it != b.end(); it++) {
        uint32_t ip = it->first;
        if (a.find(ip) != a.end()) continue;
        Item it2;
        it2.ip = ip;
        it2.ca = 0;
        it2.cb = it->second;
        it2.contrib = it2.cb;
        items.push_back(it2);
    }

    std::sort(items.begin(), items.end(), [](const Item& x, const Item& y) {
        return x.contrib > y.contrib;
    });

    printf("ip,ca,cb,contrib\n");
    int n = (topN < (int)items.size()) ? topN : (int)items.size();
    for (int i = 0; i < n; i++) {
        printf("%u,%lld,%lld,%lld\n", items[i].ip, items[i].ca, items[i].cb, items[i].contrib);
    }
    return 0;
}
