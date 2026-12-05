// Compara los intervalos alineados de dos trazas (mismo k; sigma opcional distinta).
// Uso: bin/compare_intervals <trazaA.bin> <trazaB.bin> <T_seg> <k> <sigmaA> <B> [sigmaB]
// Cada traza usa su propio t0, de modo que q es el mismo minuto desde el inicio.
// Emite solo los intervalos cerrados presentes en ambas: q = 1 .. min(QA,QB)-1.
// Imprime CSV: q,NA,NB,Lhat,rhat
#include "record.h"
#include "cauchy.h"
#include "cache.h"
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>

static void procesar(const char* path, long long T, int k, uint64_t sigma, int B,
                     std::vector<CauchySketch>& sketches, std::vector<long long>& Ns) {
    FILE* f = fopen(path, "rb");
    if (!f) {
        std::cerr << "Error: no se pudo abrir " << path << "\n";
        exit(1);
    }
    uint64_t period_us = (uint64_t)T * 1000000ULL;
    Record r;
    if (fread(&r, sizeof(Record), 1, f) != 1) {
        std::cerr << "Error: traza vacia: " << path << "\n";
        exit(1);
    }
    uint64_t t0 = r.ts_us;

    CauchySketch A(k, sigma);
    SimpleCache cache;
    cache.init(B);
    long long q = 1;
    long long NA = 0;

    do {
        long long qq = intervalo_de(r.ts_us, t0, period_us);
        while (qq > q) {
            cache.flush(A);
            sketches.push_back(A);
            Ns.push_back(NA);
            A.reset();
            cache.init(B);
            NA = 0;
            q++;
        }
        cache.register_packet(A, r.dst);
        NA++;
    } while (fread(&r, sizeof(Record), 1, f) == 1);
    fclose(f);

    // Cerrar el ultimo intervalo en curso (queda disponible para la traza completa).
    cache.flush(A);
    sketches.push_back(A);
    Ns.push_back(NA);
}

int main(int argc, char** argv) {
    if (argc < 7) {
        std::cerr << "uso: " << argv[0]
                  << " <trazaA.bin> <trazaB.bin> <T_seg> <k> <sigmaA> <B> [sigmaB]\n";
        return 1;
    }
    long long T = atoll(argv[3]);
    int k = atoi(argv[4]);
    uint64_t sigmaA = strtoull(argv[5], NULL, 10);
    int B = atoi(argv[6]);
    uint64_t sigmaB = (argc >= 8) ? strtoull(argv[7], NULL, 10) : sigmaA;

    std::vector<CauchySketch> skA, skB;
    std::vector<long long> NA, NB;
    procesar(argv[1], T, k, sigmaA, B, skA, NA);
    procesar(argv[2], T, k, sigmaB, B, skB, NB);

    long long comunes = (long long)skA.size();
    if ((long long)skB.size() < comunes) {
        comunes = (long long)skB.size();
    }
    // El ultimo intervalo de cada traza queda abierto: no se compara.
    comunes = comunes - 1;

    printf("q,NA,NB,Lhat,rhat\n");
    for (long long q = 1; q <= comunes; q++) {
        // Con semillas distintas se usa la variante sin verificacion: justamente
        // se quiere medir que pasa cuando no coinciden.
        double L = (sigmaA == sigmaB)
                       ? skA[q - 1].estimate_l1(skB[q - 1])
                       : skA[q - 1].estimate_l1_sin_verificar(skB[q - 1]);
        long long n = NA[q - 1] + NB[q - 1];
        double r = (n > 0) ? L / (double)n : 0.0;
        printf("%lld,%lld,%lld,%.6f,%.6f\n", q, NA[q - 1], NB[q - 1], L, r);
    }
    return 0;
}
