// Referencia exacta de ||x_A,q - x_B,q||_1 para dos trazas alineadas por intervalo.
// Uso: ./exact_compare <trazaA.bin> <trazaB.bin> <T_seg>
// Cada traza usa su propio t0 y se comparan solo los intervalos cerrados comunes.
// Imprime CSV: q,NA,NB,Lq,rq
#include "record.h"
#include "exact.h"
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <unordered_map>

struct Lector {
    FILE* f;
    Record r;
    bool has;
    uint64_t t0;
    long long T;

    bool abrir(const char* path, long long T_) {
        f = fopen(path, "rb");
        T = T_;
        has = false;
        if (!f) return false;
        has = (fread(&r, sizeof(Record), 1, f) == 1);
        if (has) t0 = r.ts_us;
        return true;
    }

    long long intervalo() const {
        if (!has) return -1;
        if (r.ts_us < t0) return 1;
        return (long long)((r.ts_us - t0) / ((uint64_t)T * 1000000ULL)) + 1;
    }

    void avanzar() {
        has = (fread(&r, sizeof(Record), 1, f) == 1);
    }

    // Consume los paquetes del intervalo q y deja el siguiente en r.
    long long llenar(long long q, std::unordered_map<uint32_t, long long>& m) {
        long long n = 0;
        while (has && intervalo() == q) {
            m[r.dst] = m[r.dst] + 1;
            n++;
            avanzar();
        }
        return n;
    }

    void cerrar() {
        if (f) fclose(f);
        f = NULL;
        has = false;
    }
};

int main(int argc, char** argv) {
    if (argc < 4) {
        std::cerr << "uso: " << argv[0] << " <trazaA.bin> <trazaB.bin> <T_seg>\n";
        return 1;
    }
    long long T = atoll(argv[3]);
    Lector a, b;
    if (!a.abrir(argv[1], T)) {
        std::cerr << "Error: no se pudo abrir " << argv[1] << "\n";
        return 1;
    }
    if (!b.abrir(argv[2], T)) {
        std::cerr << "Error: no se pudo abrir " << argv[2] << "\n";
        return 1;
    }

    printf("q,NA,NB,Lq,rq\n");
    long long q = 1;
    while (a.has && b.has) {
        long long qa = a.intervalo();
        long long qb = b.intervalo();
        if (qa > q && qb > q) {
            q++;
            continue;
        }

        std::unordered_map<uint32_t, long long> ma, mb;
        ma.reserve(1000000);
        mb.reserve(1000000);
        long long NA = 0, NB = 0;
        if (qa == q) NA = a.llenar(q, ma);
        if (qb == q) NB = b.llenar(q, mb);

        // Un intervalo esta cerrado si su traza ya avanzo mas alla de q.
        // Si la traza no tenia paquetes en q (qa > q), tambien esta cerrado.
        bool cerradoA = (qa > q) || (a.has && a.intervalo() > q);
        bool cerradoB = (qb > q) || (b.has && b.intervalo() > q);
        if (cerradoA && cerradoB) {
            long long L = exact_l1(ma, mb);
            double r = (NA + NB > 0) ? (double)L / (double)(NA + NB) : 0.0;
            printf("%lld,%lld,%lld,%lld,%.6f\n", q, NA, NB, L, r);
        }
        if (!a.has || !b.has) {
            break;
        }
        q++;
    }

    a.cerrar();
    b.cerrar();
    return 0;
}
