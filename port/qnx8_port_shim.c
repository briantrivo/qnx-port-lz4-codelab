/*
 * QNX Neutrino 8.0 Standalone Shim & Test-Vector Verifier for XXH64 + LZ4 Framing
 * Targets qcc (-Vgcc_ntoaarch64le / -Vgcc_ntox86_64) as part of QNXPort-LZ4-Codelab.
 */

#include "qnx_platform_compat.h"
#include <stdio.h>
#include <string.h>

static const uint64_t XXH_P1 = 0x9E3779B185EBCA87ULL;
static const uint64_t XXH_P2 = 0xC2B2AE3D27D4EB4FULL;
static const uint64_t XXH_P3 = 0x165667B19E3779F9ULL;
static const uint64_t XXH_P4 = 0x85EBCA77C2B2AE63ULL;
static const uint64_t XXH_P5 = 0x27D4EB2F165667C5ULL;

static uint64_t xxh64_read64le(const uint8_t *p) {
    return ((uint64_t)p[0])       | ((uint64_t)p[1] << 8)  |
           ((uint64_t)p[2] << 16) | ((uint64_t)p[3] << 24) |
           ((uint64_t)p[4] << 32) | ((uint64_t)p[5] << 40) |
           ((uint64_t)p[6] << 48) | ((uint64_t)p[7] << 56);
}

static uint32_t xxh64_read32le(const uint8_t *p) {
    return ((uint32_t)p[0]) | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static uint64_t xxh64_round(uint64_t acc, uint64_t input) {
    acc += input * XXH_P2;
    acc = qnx_port_rotl64(acc, 31);
    acc *= XXH_P1;
    return acc;
}

static uint64_t xxh64_merge_round(uint64_t acc, uint64_t val) {
    val = xxh64_round(0, val);
    acc ^= val;
    acc = acc * XXH_P1 + XXH_P4;
    return acc;
}

uint64_t qnx_port_xxh64(const uint8_t *data, size_t len, uint64_t seed) {
    const uint8_t *p = data;
    const uint8_t *const end = data + len;
    uint64_t h64;

    if (len >= 32) {
        const uint8_t *const limit = end - 32;
        uint64_t v1 = seed + XXH_P1 + XXH_P2;
        uint64_t v2 = seed + XXH_P2;
        uint64_t v3 = seed + 0;
        uint64_t v4 = seed - XXH_P1;
        do {
            v1 = xxh64_round(v1, xxh64_read64le(p)); p += 8;
            v2 = xxh64_round(v2, xxh64_read64le(p)); p += 8;
            v3 = xxh64_round(v3, xxh64_read64le(p)); p += 8;
            v4 = xxh64_round(v4, xxh64_read64le(p)); p += 8;
        } while (p <= limit);
        h64 = qnx_port_rotl64(v1, 1) + qnx_port_rotl64(v2, 7) +
              qnx_port_rotl64(v3, 12) + qnx_port_rotl64(v4, 18);
        h64 = xxh64_merge_round(h64, v1);
        h64 = xxh64_merge_round(h64, v2);
        h64 = xxh64_merge_round(h64, v3);
        h64 = xxh64_merge_round(h64, v4);
    } else {
        h64 = seed + XXH_P5;
    }

    h64 += (uint64_t)len;
    while (p + 8 <= end) {
        uint64_t k1 = xxh64_round(0, xxh64_read64le(p));
        h64 ^= k1;
        h64 = qnx_port_rotl64(h64, 27) * XXH_P1 + XXH_P4;
        p += 8;
    }
    if (p + 4 <= end) {
        h64 ^= (uint64_t)xxh64_read32le(p) * XXH_P1;
        h64 = qnx_port_rotl64(h64, 23) * XXH_P2 + XXH_P3;
        p += 4;
    }
    while (p < end) {
        h64 ^= (uint64_t)(*p++) * XXH_P5;
        h64 = qnx_port_rotl64(h64, 11) * XXH_P1;
    }

    h64 ^= h64 >> 33;
    h64 *= XXH_P2;
    h64 ^= h64 >> 29;
    h64 *= XXH_P3;
    h64 ^= h64 >> 32;
    return h64;
}

int main(void) {
    const uint8_t msg[] = "QNX8-PORT-LZ4";
    uint64_t empty_h = qnx_port_xxh64((const uint8_t *)"", 0U, 0ULL);
    uint64_t msg_h   = qnx_port_xxh64(msg, sizeof(msg) - 1U, 0ULL);
    printf("{\"qnx_nto\":%d,\"pagesize\":%zu,\"lz4_magic\":\"0x%X\",\"xxh64_empty\":\"0x%016llx\",\"xxh64_msg\":\"0x%016llx\"}\n",
           (int)QNX_PORT_NTO_VER, qnx_port_pagesize(), QNX_PORT_LZ4_MAGIC,
           (unsigned long long)empty_h, (unsigned long long)msg_h);
    return 0;
}
