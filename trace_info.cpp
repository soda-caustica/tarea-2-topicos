// Resume una traza binaria: duracion, paquetes y numero de intervalos por T.
// Uso: ./trace_info <traza.bin> [T1 T2 ...]
// Imprime la duracion D, el total de paquetes y, para cada T, Q y Q-2
// comparaciones (el primero no tiene anterior y el ultimo queda abierto).
#include "record.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <iostream>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "uso: " << argv[0] << " <traza.bin> [T1 T2 ...]\n";
        return 1;
    }
    FILE* f = fopen(argv[1], "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }

    std::vector<long long> Ts;
    for (int i = 2; i < argc; i++) {
        Ts.push_back(atoll(argv[i]));
    }
    if (Ts.empty()) {
        Ts.push_back(10);
        Ts.push_back(30);
        Ts.push_back(60);
        Ts.push_back(120);
    }

    Record r;
    if (fread(&r, sizeof(Record), 1, f) != 1) {
        std::cerr << "Error: traza vacia\n";
        return 1;
    }
    uint64_t t0 = r.ts_us;
    uint64_t tlast = r.ts_us;
    long long total = 0;
    std::vector<std::vector<long long>> counts(Ts.size());

    do {
        for (size_t t = 0; t < Ts.size(); t++) {
            uint64_t period_us = (uint64_t)Ts[t] * 1000000ULL;
            long long q = 1;
            if (r.ts_us >= t0) {
                q = (long long)((r.ts_us - t0) / period_us) + 1;
            }
            if ((long long)counts[t].size() < q) {
                counts[t].resize(q, 0);
            }
            counts[t][q - 1] = counts[t][q - 1] + 1;
        }
        if (r.ts_us < t0) t0 = r.ts_us;
        if (r.ts_us > tlast) tlast = r.ts_us;
        total++;
    } while (fread(&r, sizeof(Record), 1, f) == 1);
    fclose(f);

    double D = (double)(tlast - t0) / 1e6;
    std::cout << "paquetes=" << total << "\n";
    std::cout << "duracion_s=" << D << "\n";
    std::cout << "T,Q,comparaciones,N1,min_paquetes_intervalo,max_paquetes_intervalo\n";
    for (size_t t = 0; t < Ts.size(); t++) {
        long long Q = 0;
        long long mn = 0, mx = 0;
        for (size_t q = 0; q < counts[t].size(); q++) {
            if (counts[t][q] > 0) Q = (long long)q + 1;
            if (q == 0 || counts[t][q] < mn) mn = counts[t][q];
            if (q == 0 || counts[t][q] > mx) mx = counts[t][q];
        }
        long long comps = (Q >= 2) ? Q - 2 : 0;
        long long n1 = counts[t].empty() ? 0 : counts[t][0];
        std::cout << Ts[t] << "," << Q << "," << comps << "," << n1 << ","
                  << mn << "," << mx << "\n";
    }
    return 0;
}
