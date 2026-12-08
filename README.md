# QNXPort-LZ4-Codelab

Clean-room **QNX Neutrino RTOS 8.0** porting overlay, `.patch` series, CMake `qcc` cross-compile toolchains, and **6-Step Interactive Codelab Tutorial** for **LZ4 (`v1.10.0`)** + **xxHash (`v0.8.2`)**.

Built for the **QNX Global Hackathon** — targeting:
- **Category 5:** **Open-Source Contribution & Ports** (`$4,000` 1st / `$2,000` 2nd)
- **Bonus Prize:** **Best Codelab or Tutorial** (`$3,500`)

## Live Codelab & Verification
- **Interactive 6-Step Web Codelab (Best Codelab URL):** https://briantrivo.github.io/qnx-port-lz4-codelab/
- **Public 1080p Demo Video (YouTube):** https://youtu.be/v5UOISwUQqU
- **Markdown Codelab Tutorial:** `CODELAB.md`
- **Upstream Attribution (clean overlay, NOT a repository fork):** `UPSTREAM.md` (`https://github.com/lz4/lz4`, `https://github.com/Cyan4973/xxHash`)
- **Automated Test Suite:** `python -m unittest discover -s tests -v` (`18/18 PASS`)

## Repository Structure
- `patches/0001-qnx8-posix-shm-endian.patch` — Maps Linux `<endian.h>` -> `<sys/endian.h>`, `memfd_create()` -> `shm_open(SHM_ANON, ...)`, `getpagesize()` -> `sysconf(_SC_PAGESIZE)` under `#ifdef __QNXNTO__`
- `patches/0002-qnx8-qcc-cmake-toolchain.patch` — Enables `_QNX_SOURCE` and filters Linux-only `-ldl`/`-lrt` linker flags under `CMAKE_SYSTEM_NAME STREQUAL "QNX"`
- `toolchain/qnx8-aarch64le.cmake` & `toolchain/qnx8-x86_64.cmake` — QNX SDP 8.0 CMake toolchains for `qcc` (`aarch64le` RPi4/QEMU & `x86_64`)
- `port/qnx_platform_compat.h` & `port/qnx8_port_shim.c` — C11 QNX compatibility shim + XXH64 test vector harness
- `scripts/build_qnx8_port.sh` — Reproducible fetch -> `git apply --check` -> CMake QNX 8.0 cross-compile build script
- `src/port_auditor.py` — Unified diff hunk validator, XXH64 canonical test vectors, & LZ4 frame verifier
- `web/index.html` & `docs/index.html` — Live interactive 6-step QNX Codelab & Patch Inspector
