// Algoritmo 2: cambio de trafico entre intervalos consecutivos con Cauchy sketch.
// Uso: ./sketch_intervals <traza.bin> <T_seg> <k> <sigma> <B> [max_paquetes] [cerrar_ultimo]
//   B <= 0 significa sin cache (Actualizar por cada paquete).
//   cerrar_ultimo = 1 hace Vaciar y emite tambien el ultimo intervalo (util para
//   comparar trazas completas; el Algoritmo 2 original deja el ultimo abierto).
// Imprime CSV: q,NA,NP,Lhat
#include "record.h"
#include "cauchy.h"
#include "cache.h"
#include <cstdio>
#include <cstdlib>
#include <iostream>

int main(int argc, char** argv) {
    if (argc < 6) {
        std::cerr << "uso: " << argv[0] << " <traza.bin> <T_seg> <k> <sigma> <B> [max_paquetes] [cerrar_ultimo]\n";
        return 1;
    }
    FILE* f = fopen(argv[1], "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    long long T = atoll(argv[2]);
    uint64_t period_us = (uint64_t)T * 1000000ULL;
    int k = atoi(argv[3]);
    uint64_t sigma = strtoull(argv[4], NULL, 10);
    int B = atoi(argv[5]);
    long long maxp = (argc >= 7 ? atoll(argv[6]) : 0);
    int cerrar = (argc >= 8 ? atoi(argv[7]) : 0);

    Record r;
    if (fread(&r, sizeof(Record), 1, f) != 1) {
        std::cerr << "Error: traza vacia\n";
        return 1;
    }
    uint64_t t0 = r.ts_us;

    CauchySketch A(k, sigma), P(k, sigma);
    SimpleCache cache;
    cache.init(B);

    long long q = 1;
    long long NA = 0, NP = 0;
    long long packets_total = 0, updates_total = 0;
    long long seen = 0;

    printf("q,NA,NP,Lhat\n");
    do {
        uint64_t ts = r.ts_us;
        long long qq = 1;
        if (ts >= t0) {
            qq = (long long)((ts - t0) / period_us) + 1;
        }
        while (qq > q) {
            cache.flush(A);
            packets_total += cache.packets_seen;
            updates_total += cache.updates_done;
            if (q >= 2) {
                double L = A.estimate_l1(P);
                printf("%lld,%lld,%lld,%.6f\n", q, NA, NP, L);
            }
            P = A;
            NP = NA;
            A.reset();
            cache.init(B);
            NA = 0;
            q++;
        }
        cache.register_packet(A, r.dst);
        NA++;
        seen++;
    } while ((maxp <= 0 || seen < maxp) && fread(&r, sizeof(Record), 1, f) == 1);

    if (cerrar) {
        cache.flush(A);
        packets_total += cache.packets_seen;
        updates_total += cache.updates_done;
        if (q >= 2) {
            double L = A.estimate_l1(P);
            printf("%lld,%lld,%lld,%.6f\n", q, NA, NP, L);
        }
    }

    fclose(f);
    if (packets_total > 0) {
        std::cerr << "paquetes=" << packets_total
                  << " actualizaciones=" << updates_total
                  << " phiB=" << (double)updates_total / (double)packets_total << "\n";
    }
    return 0;
}
