import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.port_auditor import (
    LZ4_FRAME_MAGIC,
    audit_repository,
    decode_lz4_uncompressed_frame,
    encode_lz4_uncompressed_frame,
    validate_unified_patch,
    xxh64,
)


class TestUnifiedPatchSeries(unittest.TestCase):
    def test_patch_0001_valid_hunks(self):
        audit = validate_unified_patch(ROOT / "patches" / "0001-qnx8-posix-shm-endian.patch")
        self.assertTrue(audit.valid, audit.error)
        self.assertEqual(audit.hunks, 2)
        self.assertIn("b/programs/platform.h", audit.files_touched)
        self.assertIn("b/programs/lz4io.c", audit.files_touched)

    def test_patch_0002_valid_hunks(self):
        audit = validate_unified_patch(ROOT / "patches" / "0002-qnx8-qcc-cmake-toolchain.patch")
        self.assertTrue(audit.valid, audit.error)
        self.assertEqual(audit.hunks, 2)
        self.assertIn("b/build/cmake/CMakeLists.txt", audit.files_touched)

    def test_no_conflict_markers_in_patches(self):
        for p in (ROOT / "patches").glob("*.patch"):
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("<<<<<<<", txt)
            self.assertNotIn(">>>>>>>", txt)


class TestQnxToolchainsAndCompat(unittest.TestCase):
    def test_aarch64_cmake_toolchain_directives(self):
        txt = (ROOT / "toolchain" / "qnx8-aarch64le.cmake").read_text(encoding="utf-8")
        self.assertIn("set(CMAKE_SYSTEM_NAME QNX)", txt)
        self.assertIn("gcc_ntoaarch64le", txt)
        self.assertIn("QNX_HOST", txt)
        self.assertIn("QNX_TARGET", txt)

    def test_x86_64_cmake_toolchain_directives(self):
        txt = (ROOT / "toolchain" / "qnx8-x86_64.cmake").read_text(encoding="utf-8")
        self.assertIn("set(CMAKE_SYSTEM_NAME QNX)", txt)
        self.assertIn("gcc_ntox86_64", txt)
        self.assertIn("-D_QNX_SOURCE", txt)

    def test_qnx_platform_compat_primitives(self):
        txt = (ROOT / "port" / "qnx_platform_compat.h").read_text(encoding="utf-8")
        for sym in ("__QNXNTO__", "<sys/endian.h>", "SHM_ANON", "_SC_PAGESIZE", "QNX_PORT_LZ4_MAGIC"):
            self.assertIn(sym, txt)

    def test_c11_shim_contains_xxh64_and_json_report(self):
        txt = (ROOT / "port" / "qnx8_port_shim.c").read_text(encoding="utf-8")
        self.assertIn("qnx_port_xxh64", txt)
        self.assertIn("qnx_port_pagesize", txt)
        self.assertIn("QNX8-PORT-LZ4", txt)

    def test_upstream_attribution_not_forked(self):
        txt = (ROOT / "UPSTREAM.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/lz4/lz4", txt)
        self.assertIn("https://github.com/Cyan4973/xxHash", txt)
        self.assertIn("BSD-2-Clause", txt)


class TestXXH64AndLZ4Framing(unittest.TestCase):
    def test_xxh64_empty_canonical_vector(self):
        self.assertEqual(xxh64(b"", 0), 0xEF46DB3751D8E999)

    def test_xxh64_empty_seeded_vector(self):
        self.assertEqual(xxh64(b"", 0x9E3779B1), 0xAC75FDA2929B17EF)

    def test_xxh64_single_byte_vector(self):
        self.assertEqual(xxh64(b"a", 0), 0xD24EC4F1A98C6E5B)
        self.assertEqual(xxh64(b"abc", 0), 0x44BC2CF5AD770999)

    def test_xxh64_multiblock_40byte_vector(self):
        payload = bytes(range(40))
        h1 = xxh64(payload, 0)
        h2 = xxh64(payload, 0)
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, xxh64(payload[:-1] + b"\xff", 0))

    def test_lz4_frame_roundtrip_telemetry(self):
        msg = b"QNX8-RT-TELEMETRY-FRAME-SEQ-0042"
        frame = encode_lz4_uncompressed_frame(msg)
        self.assertEqual(int.from_bytes(frame[:4], "little"), LZ4_FRAME_MAGIC)
        self.assertEqual(decode_lz4_uncompressed_frame(frame), msg)

    def test_lz4_frame_rejects_bad_magic_or_checksum(self):
        frame = bytearray(encode_lz4_uncompressed_frame(b"QNX8"))
        frame[6] ^= 0xFF
        with self.assertRaises(ValueError):
            decode_lz4_uncompressed_frame(bytes(frame))

    def test_lz4_frame_rejects_truncated(self):
        with self.assertRaises(ValueError):
            decode_lz4_uncompressed_frame(b"\x04\x22\x4d\x18")


class TestCodelabAndRepositoryAudit(unittest.TestCase):
    def test_codelab_has_six_guided_steps(self):
        res = audit_repository(ROOT)
        self.assertEqual(res["codelab_steps"], 6)
        self.assertTrue(res["all_patches_valid"])
        self.assertTrue(res["toolchain_ok"])
        self.assertTrue(res["compat_ok"])

    def test_docs_codelab_web_parity(self):
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        for step_num in range(1, 7):
            self.assertIn(f"Step {step_num}", html)
        self.assertIn("0001-qnx8-posix-shm-endian.patch", html)
        self.assertIn("qnx8-aarch64le.cmake", html)

    def test_cli_auditor_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "audit.json"
            subprocess.run(
                [sys.executable, str(ROOT / "src" / "port_auditor.py"), "--out", str(out_file)],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(out_file.read_text(encoding="utf-8"))
            self.assertTrue(data["all_patches_valid"])
            self.assertEqual(data["xxh64_empty"], "0xef46db3751d8e999")


if __name__ == "__main__":
    unittest.main()
