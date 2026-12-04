// Encuentra IPs destino que mas contribuyen a ||a-b||_1 entre dos trazas completas.
#include "record.h"
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <iostream>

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
    for (std::unordered_map<uint32_t,long long>::iterator it = a.begin(); it != a.end(); it++) {
        long long ca = it->second;
        long long cb = 0;
        std::unordered_map<uint32_t,long long>::iterator itb = b.find(it->first);
        if (itb != b.end()) cb = itb->second;
        long long d = ca - cb;
        if (d < 0) d = -d;
        items.push_back({it->first, ca, cb, d});
    }
    for (std::unordered_map<uint32_t,long long>::iterator it = b.begin(); it != b.end(); it++) {
        if (a.find(it->first) != a.end()) continue;
        items.push_back({it->first, 0, it->second, it->second});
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
