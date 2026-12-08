# Upstream Reference & Clean-Room Porting Declaration

`QNXPort-LZ4-Codelab` is an independent **QNX Neutrino 8.0 porting overlay, patch series, CMake toolchain, and step-by-step Codelab tutorial** — **not** a verbatim repository fork.

## Upstream Libraries Ported
| Library | Official Upstream URL | Reference Release | License |
| :--- | :--- | :--- | :--- |
| **LZ4** (Extremely Fast Compression algorithm) | https://github.com/lz4/lz4 | `v1.10.0` | BSD-2-Clause |
| **xxHash** (Extremely Fast Non-Cryptographic Hash) | https://github.com/Cyan4973/xxHash | `v0.8.2` | BSD-2-Clause |

## Why This Port Layer Exists for QNX Neutrino 8.0
1. **Anonymous Shared Memory Framing:** Linux streaming compression tests and zero-copy utilities often call `memfd_create()` (`<sys/memfd.h>`), which does not exist on QNX Neutrino 8.0. Patch `0001` cleanly replaces it under `#ifdef __QNXNTO__` with POSIX `shm_open(SHM_ANON, O_RDWR | O_CREAT, 0600)`.
2. **Endianness & Page-Size Headers:** Replaces non-portable Linux `<endian.h>` / `getpagesize()` calls with QNX `<sys/endian.h>` (`htole64`, `le32toh`) and POSIX `sysconf(_SC_PAGESIZE)`.
3. **Strict `qcc` C11 Cross-Compilation:** Provides dedicated QNX SDP 8.0 CMake toolchains for both `aarch64le` (`-Vgcc_ntoaarch64le`, Raspberry Pi 4 / QEMU) and `x86_64` (`-Vgcc_ntox86_64`, QEMU), enabling `_QNX_SOURCE` cleanly without GNU-only compiler flags.
