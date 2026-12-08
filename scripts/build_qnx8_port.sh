#!/usr/bin/env bash
set -euo pipefail

# Clean-room reproducible QNX Neutrino 8.0 build script (does not fork upstream).
# Usage: source ~/qnx800/qnxsdp-env.sh && ./scripts/build_qnx8_port.sh aarch64le

ARCH="${1:-aarch64le}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
WORK_DIR="${ROOT_DIR}/build/upstream-lz4"
LZ4_TAG="${LZ4_TAG:-v1.10.0}"

if [[ -z "${QNX_HOST:-}" || -z "${QNX_TARGET:-}" ]]; then
  echo "ERROR: QNX_HOST / QNX_TARGET unset. Run: source qnxsdp-env.sh" >&2
  exit 1
fi

rm -rf "${WORK_DIR}"
mkdir -p "${WORK_DIR}"
git clone --depth 1 --branch "${LZ4_TAG}" https://github.com/lz4/lz4.git "${WORK_DIR}"

pushd "${WORK_DIR}" >/dev/null
git apply --check "${ROOT_DIR}/patches/0001-qnx8-posix-shm-endian.patch"
git apply "${ROOT_DIR}/patches/0001-qnx8-posix-shm-endian.patch"
git apply --check "${ROOT_DIR}/patches/0002-qnx8-qcc-cmake-toolchain.patch"
git apply "${ROOT_DIR}/patches/0002-qnx8-qcc-cmake-toolchain.patch"
popd >/dev/null

TOOLCHAIN="${ROOT_DIR}/toolchain/qnx8-${ARCH}.cmake"
cmake -S "${WORK_DIR}/build/cmake" -B "${ROOT_DIR}/build/out-${ARCH}" \
  -DCMAKE_TOOLCHAIN_FILE="${TOOLCHAIN}" \
  -DBUILD_SHARED_LIBS=ON \
  -DBUILD_STATIC_LIBS=ON
cmake --build "${ROOT_DIR}/build/out-${ARCH}" -j"$(nproc || echo 4)"

echo "[OK] Built LZ4 + xxHash for QNX Neutrino 8.0 (${ARCH}) in build/out-${ARCH}"
