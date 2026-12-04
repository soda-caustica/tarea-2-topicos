// Cuenta IPs destino distintas en una traza y el maximo por intervalo.
// Uso: ./distinct_dst <traza.bin> <T_seg>
// Sirve para estimar la memoria de la tabla hash exacta (una entrada por IP).
#include "record.h"
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <unordered_set>

int main(int argc, char** argv) {
    if (argc < 3) {
        std::cerr << "uso: " << argv[0] << " <traza.bin> <T_seg>\n";
        return 1;
    }
    FILE* f = fopen(argv[1], "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    long long T = atoll(argv[2]);
    uint64_t period_us = (uint64_t)T * 1000000ULL;

    Record r;
    if (fread(&r, sizeof(Record), 1, f) != 1) {
        std::cerr << "Error: traza vacia\n";
        return 1;
    }
    uint64_t t0 = r.ts_us;
    long long q = 1;
    long long max_distintas = 0;
    long long intervalos = 0;
    std::unordered_set<uint32_t> actual;

    do {
        long long qq = 1;
        if (r.ts_us >= t0) {
            qq = (long long)((r.ts_us - t0) / period_us) + 1;
        }
        while (qq > q) {
            if ((long long)actual.size() > max_distintas) {
                max_distintas = (long long)actual.size();
            }
            intervalos++;
            actual.clear();
            q++;
        }
        actual.insert(r.dst);
    } while (fread(&r, sizeof(Record), 1, f) == 1);
    if ((long long)actual.size() > max_distintas) {
        max_distintas = (long long)actual.size();
    }
    intervalos++;
    fclose(f);

    std::cout << "T=" << T << " intervalos=" << intervalos
              << " max_ips_distintas=" << max_distintas
              << " memoria_estimada_MiB=" << (max_distintas * 48.0) / (1024.0 * 1024.0)
              << "\n";
    return 0;
}
