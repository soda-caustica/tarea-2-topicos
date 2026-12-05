#ifndef RECORD_H
#define RECORD_H

#include <cstdint>

// Registro binario de pcap2bin (Tarea 1), 24 bytes, little-endian.
#pragma pack(push, 1)
struct Record {
    uint64_t ts_us;
    uint32_t src;
    uint32_t dst;
    uint16_t sport;
    uint16_t dport;
    uint16_t len;
    uint8_t proto;
    uint8_t flags;
};
#pragma pack(pop)

// Intervalo q >= 1 al que pertenece ts_us, segun la pauta:
//   intervalo 1: (t0, t0+T]  (el primer paquete, en t0, tambien va al 1)
//   intervalo q: (t0+(q-1)T, t0+qT]
// Es decir q = ceil((ts-t0)/T), con q = 1 para ts <= t0.
inline long long intervalo_de(uint64_t ts_us, uint64_t t0, uint64_t period_us) {
    if (ts_us <= t0) {
        return 1;
    }
    return (long long)((ts_us - t0 + period_us - 1) / period_us);
}

#endif
