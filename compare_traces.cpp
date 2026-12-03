// Compara dos trazas completas con Cauchy sketch (linealidad: se suma todo).
// Uso: ./compare_traces <trazaA.bin> <trazaB.bin> <k> <sigma> <B>
// Imprime: NA,NB,Lhat,|NA-NB|,rhat
#include "record.h"
#include "cauchy.h"
#include "cache.h"
#include <cstdio>
#include <cstdlib>
#include <cmath>

static void procesar(const char* path, CauchySketch& sk, int B, long long& N, long long& packs, long long& ups) {
    FILE* f = fopen(path, "rb");
    if (!f) {
        perror(path);
        exit(1);
    }
    SimpleCache cache;
    cache.init(B);
    Record r;
    while (fread(&r, sizeof(Record), 1, f) == 1) {
        cache.register_packet(sk, r.dst);
        N++;
    }
    cache.flush(sk);
    packs += cache.packets_seen;
    ups += cache.updates_done;
    fclose(f);
}

int main(int argc, char** argv) {
    if (argc < 6) {
        fprintf(stderr, "uso: %s <trazaA.bin> <trazaB.bin> <k> <sigma> <B>\n", argv[0]);
        return 1;
    }
    int k = atoi(argv[3]);
    uint64_t sigma = strtoull(argv[4], NULL, 10);
    int B = atoi(argv[5]);

    CauchySketch A(k, sigma), Bsk(k, sigma);
    long long NA = 0, NB = 0, packs = 0, ups = 0;
    procesar(argv[1], A, B, NA, packs, ups);
    procesar(argv[2], Bsk, B, NB, packs, ups);

    double L = A.estimate_l1(Bsk);
    double Nsum = (double)NA + (double)NB;
    double r = (Nsum > 0) ? L / Nsum : 0.0;
    long long diff = NA - NB;
    if (diff < 0) diff = -diff;

    printf("NA,NB,Lhat,abs_diff_N,rhat\n");
    printf("%lld,%lld,%.6f,%lld,%.6f\n", NA, NB, L, diff, r);
    if (packs > 0) {
        fprintf(stderr, "phiB=%.6f\n", (double)ups / (double)packs);
    }
    return 0;
}
