#ifndef QNX_PORT_PLATFORM_COMPAT_H
#define QNX_PORT_PLATFORM_COMPAT_H

/*
 * Clean QNX Neutrino 8.0 Compatibility Header for Portable C11 Libraries
 * Targets upstream LZ4 v1.10.0 + xxHash v0.8.2 without modifying core algorithms.
 */

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef __QNXNTO__
#  ifndef _QNX_SOURCE
#    define _QNX_SOURCE 1
#  endif
#  include <sys/neutrino.h>
#  include <sys/endian.h>
#  include <sys/mman.h>
#  include <fcntl.h>
#  include <unistd.h>
#  include <time.h>
#  if !defined(_NTO_VERSION)
#    define QNX_PORT_NTO_VER 800
#  else
#    define QNX_PORT_NTO_VER _NTO_VERSION
#  endif
#else
#  define QNX_PORT_NTO_VER 0
#endif

#define QNX_PORT_SHM_ANON_OK 1
#define QNX_PORT_LZ4_MAGIC   0x184D2204U

static inline int qnx_port_open_anon_shm(void) {
#ifdef __QNXNTO__
    return shm_open(SHM_ANON, O_RDWR | O_CREAT, 0600);
#else
    return -1;
#endif
}

static inline size_t qnx_port_pagesize(void) {
#ifdef __QNXNTO__
    long ps = sysconf(_SC_PAGESIZE);
    return (ps > 0) ? (size_t)ps : (size_t)4096U;
#else
    return (size_t)4096U;
#endif
}

static inline uint64_t qnx_port_rotl64(uint64_t x, int r) {
    return (x << r) | (x >> (64 - r));
}

#endif /* QNX_PORT_PLATFORM_COMPAT_H */
