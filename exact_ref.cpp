// Referencia exacta: cuenta IPs de destino por intervalo y calcula Nq y Lq.
// Uso: ./exact_ref <traza.bin> <T_segundos> [max_paquetes]
// Imprime CSV: q,Nq,Nprev,Lq,rq
#include "record.h"
#include "exact.h"
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <unordered_map>

int main(int argc, char** argv) {
    if (argc < 3) {
        std::cerr << "uso: " << argv[0] << " <traza.bin> <T_segundos> [max_paquetes]\n";
        return 1;
    }
    FILE* f = fopen(argv[1], "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    long long T = atoll(argv[2]);
    uint64_t period_us = (uint64_t)T * 1000000ULL;
    long long maxp = (argc >= 4 ? atoll(argv[3]) : 0);

    Record r;
    if (fread(&r, sizeof(Record), 1, f) != 1) {
        std::cerr << "Error: traza vacia\n";
        return 1;
    }
    uint64_t t0 = r.ts_us;
    long long q = 1;
    long long Ncur = 0, Nprev = 0;

    std::unordered_map<uint32_t, long long> cur, prev;
    cur.reserve(1000000);

    long long seen = 0;
    printf("q,Nq,Nprev,Lq,rq\n");
    do {
        uint64_t ts = r.ts_us;
        long long qq = 1;
        if (ts >= t0) {
            qq = (long long)((ts - t0) / period_us) + 1;
        }
        while (qq > q) {
            if (q >= 2) {
                long long L = exact_l1(prev, cur);
                double r = (Ncur + Nprev > 0) ? (double)L / (double)(Ncur + Nprev) : 0.0;
                printf("%lld,%lld,%lld,%lld,%.6f\n", q, Ncur, Nprev, L, r);
            }
            prev.swap(cur);
            Nprev = Ncur;
            cur.clear();
            Ncur = 0;
            q++;
        }
        cur[r.dst] = cur[r.dst] + 1;
        Ncur++;
        seen++;
    } while ((maxp <= 0 || seen < maxp) && fread(&r, sizeof(Record), 1, f) == 1);

    fclose(f);
    return 0;
}
