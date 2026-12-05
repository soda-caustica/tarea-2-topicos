#include "cauchy.h"
#include "cache.h"
#include <iostream>
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>

int main() {
    // 1) Valores de referencia del enunciado para Entrada(42,j,192.168.0.1).
    uint32_t ip_ref = 0xC0A80001u;
    printf("Entrada(42,1,192.168.0.1) = %.9f\n", cauchy_entry(42, 1, ip_ref));
    printf("Entrada(42,2,192.168.0.1) = %.9f\n", cauchy_entry(42, 2, ip_ref));
    printf("Entrada(42,3,192.168.0.1) = %.9f\n", cauchy_entry(42, 3, ip_ref));

    // 2) misma (sigma,j,ip) entrega siempre el mismo valor
    uint64_t sigma = 42;
    uint32_t ip = 3232235521u;
    double v1 = cauchy_entry(sigma, 5, ip);
    double v2 = cauchy_entry(sigma, 5, ip);
    std::cout << (v1 == v2 ? "OK: misma entrada entrega el mismo valor\n"
                          : "FAIL: la misma entrada difiere\n");

    // 2b) valor de referencia de Mezclar(0)
    printf("Mezclar(0) = 0x%016llX\n", (unsigned long long)splitmix64(0));

    // 3) mediana(|Cji|) ~ 1 sobre 1.000.000 de entradas
    int samples = 1000000;
    std::vector<double> absvals;
    absvals.reserve(samples);
    for (int i = 0; i < samples; i++) {
        uint32_t ipi = (uint32_t)(i * 1234567u + 7u);
        double e = cauchy_entry(123, (i % 512) + 1, ipi);
        double ae = e < 0 ? -e : e;
        absvals.push_back(ae);
    }
    int mid = absvals.size() / 2;
    std::nth_element(absvals.begin(), absvals.begin() + mid, absvals.end());
    double med = absvals[mid];
    if (samples % 2 == 0) {
        double lo = *std::max_element(absvals.begin(), absvals.begin() + mid);
        med = 0.5 * (lo + med);
    }
    std::cout << "median(|Cji|) sobre " << samples << " entradas = " << med << "\n";

    // 3) single IP count c => estimate ~= c (against empty)
    int k = 256;
    uint64_t sig = 99;
    CauchySketch sk1(k, sig);
    CauchySketch sk0(k, sig); // empty
    long long ccount = 1000;
    uint32_t ipx = 0xC0A80001u;
    sk1.update(ipx, ccount);
    double est = sk1.estimate_l1(sk0);
    std::cout << "single IP count=" << ccount << " estimate=" << est << " rel_err=" << (fabs(est-ccount)/ccount) << "\n";

    // 4) cache vs no cache (simple test)
    CauchySketch skA(k, sig), skB(k, sig);
    SimpleCache cache;
    cache.init(16);
    // simulate some packets
    std::vector<uint32_t> packets;
    for (int i = 0; i < 1000; i++) {
        packets.push_back((uint32_t)(i % 50));
    }
    // no cache: update directly into skA
    for (int i = 0; i < (int)packets.size(); i++) {
        skA.update(packets[i], 1);
    }
    // with cache into skB
    for (int i = 0; i < (int)packets.size(); i++) {
        cache.register_packet(skB, packets[i]);
    }
    cache.flush(skB);
    double estA = skA.estimate_l1(sk0);
    double estB = skB.estimate_l1(sk0);
    std::cout << "cache test: est_no_cache=" << estA << " est_cache=" << estB << " diff_rel=" << (fabs(estA-estB)/(estA+1e-12)) << "\n";

    return 0;
}
