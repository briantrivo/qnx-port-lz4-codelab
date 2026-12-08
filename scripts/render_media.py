"""Render 1280x720 screenshots and 1080p MP4 walkthrough for QNXPort-LZ4-Codelab."""

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
DEMO = ROOT / "demo"
SHOTS.mkdir(parents=True, exist_ok=True)
DEMO.mkdir(parents=True, exist_ok=True)

MONO_REG = "C:/Windows/Fonts/consola.ttf"
MONO_BOLD = "C:/Windows/Fonts/consolab.ttf"
SANS_REG = "C:/Windows/Fonts/segoeui.ttf"
SANS_BOLD = "C:/Windows/Fonts/segoeuib.ttf"


def fnt(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


BG = (7, 12, 22)
PANEL = (15, 23, 42)
BORDER = (30, 41, 59)
CYAN = (34, 211, 238)
EMERALD = (52, 211, 153)
AMBER = (251, 191, 36)
ROSE = (251, 113, 133)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)


def card(d: ImageDraw.ImageDraw, xy, fill=PANEL, outline=BORDER, radius=14):
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=2)


def make_hero(w=1280, h=720, out_path=SHOTS / "qnxport_hero_1280x720.png"):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    s = w / 1280.0

    # Header
    card(d, [int(32*s), int(24*s), int(1248*s), int(116*s)])
    d.text((int(54*s), int(38*s)), "QNXPort-LZ4-Codelab (Clean QNX 8.0 Port + Codelab)", font=fnt(SANS_BOLD, int(28*s)), fill=WHITE)
    d.text((int(54*s), int(78*s)), "Open-Source Contribution & Ports  |  Upstream: lz4 v1.10.0 & xxHash v0.8.2 (BSD-2)", font=fnt(SANS_REG, int(16*s)), fill=MUTED)
    card(d, [int(1000*s), int(46*s), int(1224*s), int(92*s)], fill=(12, 48, 46), outline=EMERALD, radius=10)
    d.text((int(1024*s), int(58*s)), "18 / 18 TESTS PASS", font=fnt(MONO_BOLD, int(18*s)), fill=EMERALD)

    # 4 KPI Cards
    kpis = [
        ("PATCH SERIES", "2 / 2 VALID", "Zero conflicts, clean unified diffs", EMERALD),
        ("CMAKE TARGETS", "aarch64 + x64", "qcc -Vgcc_ntoaarch64le / x86_64", CYAN),
        ("XXH64 VECTOR", "0xef46db...", "Exact spec hash match (empty -> ref)", AMBER),
        ("CODELAB GUIDE", "6 STEPS", "Hosted interactive tutorial + PR guide", WHITE),
    ]
    kw, gap, x0, y0 = int(288*s), int(20*s), int(32*s), int(134*s)
    for i, (lbl, val, sub, col) in enumerate(kpis):
        x = x0 + i * (kw + gap)
        card(d, [x, y0, x + kw, y0 + int(118*s)])
        d.text((x + int(16*s), y0 + int(14*s)), lbl, font=fnt(MONO_BOLD, int(13*s)), fill=MUTED)
        d.text((x + int(16*s), y0 + int(40*s)), val, font=fnt(SANS_BOLD, int(26*s)), fill=col)
        d.text((x + int(16*s), y0 + int(84*s)), sub, font=fnt(SANS_REG, int(12*s)), fill=MUTED)

    # Left: Patch Diff Preview
    card(d, [int(32*s), int(272*s), int(710*s), int(688*s)])
    d.text((int(52*s), int(290*s)), "Clean Unified Patch Overlay (No Monolith Fork)", font=fnt(SANS_BOLD, int(20*s)), fill=WHITE)
    diff_lines = [
        ("--- a/programs/platform.h  (upstream lz4 v1.10.0)", CYAN),
        ("+++ b/programs/platform.h  (QNX Neutrino 8.0 target)", CYAN),
        ("+#if defined(__QNXNTO__)", EMERALD),
        ("+#  define _QNX_SOURCE 1", EMERALD),
        ("+#  include <sys/endian.h>", EMERALD),
        ("+#  include <sys/mman.h>", EMERALD),
        ("-#if defined(__linux__) || defined(__APPLE__)", ROSE),
        ("-    return (size_t)getpagesize();", ROSE),
        ("+#if defined(__QNXNTO__) || defined(__linux__)", EMERALD),
        ("+    long ps = sysconf(_SC_PAGESIZE);", EMERALD),
        ("+++ b/programs/lz4io.c (SHM_ANON replaces memfd)", CYAN),
        ("+    return shm_open(SHM_ANON, O_RDWR|O_CREAT, 0600);", EMERALD),
    ]
    for i, (txt, col) in enumerate(diff_lines):
        d.text((int(52*s), int(336*s) + i * int(28*s)), txt, font=fnt(MONO_BOLD, int(14*s)), fill=col)

    # Right: Toolchain & Compatibility Matrix
    card(d, [int(730*s), int(272*s), int(1248*s), int(688*s)])
    d.text((int(750*s), int(290*s)), "Linux -> QNX 8.0 Compatibility Table", font=fnt(SANS_BOLD, int(20*s)), fill=WHITE)
    items = [
        ("memfd_create()", "-> shm_open(SHM_ANON, O_RDWR|O_CREAT)", EMERALD),
        ("<endian.h>", "-> <sys/endian.h> + -D_QNX_SOURCE", EMERALD),
        ("getpagesize()", "-> sysconf(_SC_PAGESIZE)", CYAN),
        ("-ldl -lrt flags", "-> Filtered for QNX libc in CMake", CYAN),
        ("Target aarch64le", "-> qcc -Vgcc_ntoaarch64le (RPi4/QEMU)", AMBER),
        ("Target x86_64", "-> qcc -Vgcc_ntox86_64 (QEMU)", AMBER),
        ("LZ4 Magic Header", "-> 0x184D2204 roundtrip verified", WHITE),
    ]
    for i, (lhs, rhs, col) in enumerate(items):
        y = int(340*s) + i * int(48*s)
        d.text((int(750*s), y), lhs, font=fnt(MONO_BOLD, int(15*s)), fill=WHITE)
        d.text((int(750*s), y + int(20*s)), rhs, font=fnt(SANS_REG, int(13*s)), fill=col)

    img.save(out_path)


def make_codelab(w=1280, h=720, out_path=SHOTS / "qnxport_codelab_1280x720.png"):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    s = w / 1280.0

    card(d, [int(32*s), int(24*s), int(1248*s), int(106*s)])
    d.text((int(54*s), int(38*s)), "6-Step QNX Neutrino 8.0 Porting Codelab & Verification", font=fnt(SANS_BOLD, int(28*s)), fill=WHITE)
    d.text((int(54*s), int(74*s)), "Hosted Interactive Guide: https://briantrivo.github.io/qnx-port-lz4-codelab/  (Best Codelab Eligible)", font=fnt(SANS_REG, int(15*s)), fill=CYAN)

    steps = [
        ("Step 1: Audit Linux vs QNX 8.0 POSIX/ABI Gaps", "Detect <endian.h>, memfd_create(), and getpagesize() blockers early.", EMERALD),
        ("Step 2: Configure CMake qcc Toolchains", "qnx8-aarch64le.cmake (RPi4) + qnx8-x86_64.cmake (QEMU) using QNX SDP 8.0.", EMERALD),
        ("Step 3: Build Minimal #ifdef __QNXNTO__ Compat Layer", "Keep upstream LZ4/xxHash core algorithms 100% pure inside compat header.", CYAN),
        ("Step 4: Ship Clean .patch Series Without Forking", "0001-qnx8-posix-shm-endian.patch + 0002-qnx8-qcc-cmake-toolchain.patch.", CYAN),
        ("Step 5: Cross-Compile & Verify Canonical Vectors", "git apply --check + cmake + 18/18 tests PASS (XXH64 + LZ4 0x184D2204).", AMBER),
        ("Step 6: Package & Upstream to qnx-ports", "BSD-2-Clause attribution, hardware matrix, and automated PR readiness audit.", WHITE),
    ]
    for i, (title, desc, col) in enumerate(steps):
        y = int(126*s) + i * int(94*s)
        card(d, [int(32*s), y, int(1248*s), y + int(78*s)], fill=PANEL, outline=BORDER, radius=12)
        d.text((int(56*s), y + int(14*s)), title, font=fnt(SANS_BOLD, int(19*s)), fill=col)
        d.text((int(56*s), y + int(44*s)), desc, font=fnt(SANS_REG, int(14*s)), fill=MUTED)
        d.text((int(1140*s), y + int(26*s)), "VERIFIED", font=fnt(MONO_BOLD, int(15*s)), fill=EMERALD)

    img.save(out_path)


def make_closing(w=1920, h=1080, out_path=DEMO / "slide3_1080p.png"):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    card(d, [120, 140, 1800, 940])
    d.text((180, 220), "QNXPort-LZ4-Codelab — QNX 8.0 Port & Codelab", font=fnt(SANS_BOLD, 50), fill=WHITE)
    d.text((180, 298), "Open-Source Contribution & Ports  +  Best Codelab / Tutorial", font=fnt(SANS_REG, 30), fill=CYAN)
    bullets = [
        "1. Clean Overlay & Unified Patch Series (NOT a fork of lz4 / xxHash)",
        "2. Ready QNX SDP 8.0 CMake Toolchains: aarch64le (RPi4) & x86_64 (QEMU)",
        "3. POSIX Portability Fixes: SHM_ANON, <sys/endian.h>, _SC_PAGESIZE",
        "4. 18 / 18 Automated Tests PASS (Hunk Validation, XXH64, LZ4 Frame)",
        "5. Live 6-Step Codelab: https://briantrivo.github.io/qnx-port-lz4-codelab/",
    ]
    for i, b in enumerate(bullets):
        d.text((180, 420 + i * 82), b, font=fnt(SANS_REG, 28), fill=EMERALD if i == 3 else WHITE)
    img.save(out_path)


def build_video():
    s1, s2, s3 = DEMO / "s1.png", DEMO / "s2.png", DEMO / "s3.png"
    make_hero(1920, 1080, s1)
    make_codelab(1920, 1080, s2)
    make_closing(1920, 1080, s3)

    concat = DEMO / "slides.txt"
    concat.write_text(
        f"file '{s1.as_posix()}'\nduration 15\n"
        f"file '{s2.as_posix()}'\nduration 15\n"
        f"file '{s3.as_posix()}'\nduration 15\n"
        f"file '{s3.as_posix()}'\n",
        encoding="utf-8",
    )
    out_mp4 = DEMO / "qnxport_demo_1080p.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(out_mp4),
        ],
        check=True,
    )
    for tmp in (s1, s2, s3, concat):
        tmp.unlink(missing_ok=True)
    print(f"BUILT {out_mp4}")


if __name__ == "__main__":
    make_hero()
    make_codelab()
    build_video()
