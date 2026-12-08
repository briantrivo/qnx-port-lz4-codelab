# Codelab: Porting Open-Source C Libraries (LZ4 & xxHash) to QNX Neutrino RTOS 8.0

**Interactive Web Codelab:** https://briantrivo.github.io/qnx-port-lz4-codelab/  
**Upstream References:** https://github.com/lz4/lz4 (`v1.10.0`) & https://github.com/Cyan4973/xxHash (`v0.8.2`)

This 6-step Codelab walks QNX 8.0 developers through porting portable high-speed C compression and hashing libraries (`LZ4` + `xxHash`) to QNX Neutrino RTOS 8.0 without forking upstream source history.

---

## Step 1: Audit Linux-vs-QNX 8.0 POSIX & ABI Differences
When porting C/C++ packages from Linux to QNX SDP 8.0 (`qcc`), three system headers cause most initial compile errors:
1. `<endian.h>` (Linux glibc extension) → QNX uses `<sys/endian.h>` with `-D_QNX_SOURCE`.
2. `memfd_create()` (Linux kernel syscall) → QNX provides POSIX `shm_open(SHM_ANON, O_RDWR | O_CREAT, 0600)`.
3. `getpagesize()` (deprecated BSD/GNU symbol) → QNX recommends POSIX `sysconf(_SC_PAGESIZE)`.

## Step 2: Configure QNX SDP 8.0 CMake Toolchains (`qcc`)
Rather than hardcoding compiler flags inside upstream `Makefile`s, define clean out-of-tree CMake toolchains in `toolchain/qnx8-aarch64le.cmake` (`-Vgcc_ntoaarch64le` for Raspberry Pi 4 / QEMU `aarch64`) and `toolchain/qnx8-x86_64.cmake` (`-Vgcc_ntox86_64`). Remember to source `qnxsdp-env.sh` so `QNX_HOST` and `QNX_TARGET` are populated.

## Step 3: Implement a Minimal `#ifdef __QNXNTO__` Compatibility Layer
Isolate OS conditionals inside `port/qnx_platform_compat.h` so core compression/hash logic stays 100% untouched. Use `shm_open(SHM_ANON, ...)` for anonymous staging buffers and avoid `-lrt` / `-ldl` linker flags that Linux Makefiles force unnecessarily (already built into QNX `libc`).

## Step 4: Author Minimal Upstream-Ready `.patch` Files Instead of Forking
Following QNX Open-Source Contribution best practices, never commit a verbatim copy of an upstream repo. Maintain small, auditable unified diffs (`patches/0001-qnx8-posix-shm-endian.patch` and `patches/0002-qnx8-qcc-cmake-toolchain.patch`) applied at build time via `git apply --check`.

## Step 5: Automate Clean-Room Cross-Compilation & Deterministic Test Vectors
Run `./scripts/build_qnx8_port.sh aarch64le` (or `make qnx-aarch64`) after sourcing `qnxsdp-env.sh`, then verify exact specification compliance with canonical XXH64 test vectors (`XXH64("", 0) == 0xef46db3751d8e999`) and standard LZ4 frame framing (`0x184D2204`) using `python -m unittest discover -s tests -v`.

## Step 6: Package & Upstreaming Checklist for `qnx-ports`
Confirm MIT/BSD-2 licensing compatibility, document target hardware (`aarch64le` / `x86_64`), include both `.patch` files and build instructions, and open clean targeted PRs upstream rather than shipping custom monoliths.
