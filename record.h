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

#endif
