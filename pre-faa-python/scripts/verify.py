#!/usr/bin/env python3
"""Static QA checks for the Faa Pre Python3 module (CPython 3.16.0a2)."""

from __future__ import annotations

import hashlib
import os
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "3.16.0a2"
VERSION_CODE = "31600"
MODULE_ID = "faaprpythn"
PYTHON_ABI = "3.16"
PREBUILT_SHA256 = "0fc42a613faf26d92de651dc8e963be10a65ff9c3ae81f64bab91a1069b90848"
SOURCE_SHA256 = "5fb6a0b8b7a70af2ee1386edcfb832e9636a5331b2bf0376a06cac33c43aa0d0"

failures: list[str] = []
checks = 0


def check(condition: bool, message: str) -> None:
    global checks
    checks += 1
    if condition:
        print(f"  OK   {message}")
    else:
        print(f"  FAIL {message}")
        failures.append(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_prop() -> dict[str, str]:
    props: dict[str, str] = {}
    for line in (ROOT / "module.prop").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            props[key] = value
    return props


def check_module_prop() -> None:
    print("\n[module.prop]")
    props = read_prop()
    expected = {
        "id": MODULE_ID,
        "name": "Faa Pre Python3",
        "version": VERSION,
        "versionCode": VERSION_CODE,
        "author": "Faa Ramadhan",
    }
    for key, value in expected.items():
        check(props.get(key) == value, f"{key}={value} (got {props.get(key)!r})")
    check(
        props.get("description", "").startswith("Pre-release distribusi Python 3"),
        "description pre-release terpasang",
    )


def check_required_files() -> None:
    print("\n[files]")
    required = [
        "LICENSE",
        "NOTICE",
        "README.md",
        "module.prop",
        "customize.sh",
        "zip.py",
        "scripts/build.py",
        "scripts/verify.py",
        "META-INF/com/google/android/update-binary",
        "META-INF/com/google/android/updater-script",
        "system/bin/python3.16",
        "system/bin/python3",
        "system/bin/python",
        "system/bin/py",
        "system/bin/py3",
        "system/bin/pip",
        "system/bin/pip3",
        "system/bin/pydoc3",
        "system/bin/pydoc3.16",
        "system/bin/python3-config",
        "system/bin/python3.16-config",
        "system/lib64/libpython3.16.so",
        "system/lib64/libpython3.so",
        "system/lib64/libcrypto_python.so",
        "system/lib64/libssl_python.so",
        "system/lib64/libsqlite3_python.so",
        "system/lib64/include/python3.16/Python.h",
        "system/lib64/lib/python3.16/os.py",
        "system/lib64/lib/python3.16/ssl.py",
        "system/lib64/lib/python3.16/sqlite3/__init__.py",
        "system/lib64/lib/python3.16/ctypes/__init__.py",
        "system/lib64/lib/python3.16/bz2.py",
        "system/lib64/lib/python3.16/lzma.py",
        "system/lib64/lib/python3.16/ensurepip/__init__.py",
        "system/lib64/lib/python3.16/config-3.16-aarch64-linux-android/Makefile",
    ]
    for rel in required:
        check((ROOT / rel).is_file(), f"ada: {rel}")

    dynload = ROOT / f"system/lib64/lib/python{PYTHON_ABI}/lib-dynload"
    for prefix in ("_ssl", "_sqlite3", "_ctypes", "_bz2", "_lzma", "zlib", "_hashlib", "_socket", "_zstd"):
        check(
            any(dynload.glob(prefix + ".cpython-316-aarch64-linux-android.so")),
            f"extension: {prefix}.cpython-316-aarch64-linux-android.so",
        )
    wheels = list((ROOT / f"system/lib64/lib/python{PYTHON_ABI}/ensurepip/_bundled").glob("pip-*.whl"))
    check(bool(wheels), "wheel pip bawaan ensurepip tersedia")


def check_wrappers() -> None:
    print("\n[wrapper]")
    python3 = (ROOT / "system/bin/python3").read_text(encoding="utf-8")
    check("PYTHONHOME=/system/lib64" in python3, "python3: PYTHONHOME")
    check("lib/python3.16/lib-dynload" in python3, "python3: LD_LIBRARY_PATH lib-dynload")
    check("/system/bin/python3.16" in python3, "python3: exec interpreter 3.16")
    check("/data/local/tmp/faaprpythn/user" in python3, "python3: user site pre-release")
    for name in ("python", "py", "py3"):
        text = (ROOT / f"system/bin/{name}").read_text(encoding="utf-8")
        check("/system/bin/python3" in text, f"{name}: alias ke python3")
    pip3 = (ROOT / "system/bin/pip3").read_text(encoding="utf-8")
    check("PIP_USER=1" in pip3, "pip3: default user install (tanpa root)")
    check("-m pip" in pip3, "pip3: python3 -m pip")
    cfg = (ROOT / "system/bin/python3.16-config").read_text(encoding="utf-8")
    check("prefix=/system/lib64" in cfg, "python3.16-config: prefix modul")
    check(".cpython-316-aarch64-linux-android.so" in cfg, "python3.16-config: extension suffix")
    check("-lpython3.16" in cfg, "python3.16-config: -lpython3.16")
    alias_cfg = (ROOT / "system/bin/python3-config").read_text(encoding="utf-8")
    check("python3.16-config" in alias_cfg, "python3-config: alias ke python3.16-config")


def check_conflict_detection() -> None:
    print("\n[detection]")
    customize = (ROOT / "customize.sh").read_text(encoding="utf-8")
    check("MODULE_ID=faaprpythn" in customize, "customize.sh: id pre-release")
    check("/data/adb/modules/*" in customize, "customize.sh: scan modul terpasang")
    check("CONFLICTS" in customize, "customize.sh: daftar konflik")
    check("abort" in customize, "customize.sh: abort saat konflik")
    check("faapythn" in customize, "customize.sh: menyebut modul stabil 3.15.3")
    check('sys.version_info[:3] == (3, 16, 0)' in customize, "customize.sh: cek versi 3.16.0")


def check_metadata_consistency() -> None:
    print("\n[version & checksum]")
    build = (ROOT / "scripts/build.py").read_text(encoding="utf-8")
    check(f'VERSION = "{VERSION}"' in build, "build.py: VERSION 3.16.0a2")
    check(f"VERSION_CODE = {VERSION_CODE}" in build, "build.py: VERSION_CODE 31600")
    check(f'MODULE_ID = "{MODULE_ID}"' in build, "build.py: MODULE_ID faaprpythn")
    check("python-3.16.0a2-aarch64-linux-android.tar.gz" in build, "build.py: URL paket Android 3.16.0a2")
    check("https://www.python.org/ftp/python/3.16.0/Python-3.16.0a2.tar.xz" in build, "build.py: URL source 3.16.0a2")
    check(PREBUILT_SHA256 in build, "build.py: SHA256 paket Android")
    check(SOURCE_SHA256 in build, "build.py: SHA256 source")
    check("3.15" not in build.replace("3.15.3", ""), "build.py: tidak ada staging 3.15")
    for name in ("README.md", "customize.sh", "zip.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        check("3.16.0a2" in text, f"{name}: menyebut 3.16.0a2")
    check(f"faaprpythn-{VERSION}-arm64-Magisk.zip" in (ROOT / "README.md").read_text(encoding="utf-8"),
          "README: nama ZIP pre-release")


def check_no_stale_references() -> None:
    print("\n[stale 3.15 / branding]")
    active = [
        ROOT / "module.prop",
        ROOT / "customize.sh",
        ROOT / "zip.py",
        ROOT / "META-INF/com/google/android/update-binary",
        ROOT / "META-INF/com/google/android/updater-script",
    ]
    active.extend((ROOT / "system/bin").iterdir())
    active.extend(p for p in (ROOT / "scripts").glob("*.py") if p.name != "verify.py")
    bad: list[str] = []
    for path in active:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(token in text for token in ("python3.15", "libpython3.15", "lib/python3.15", "cpython-315", "-lpython3.15")):
            bad.append(f"{path.relative_to(ROOT)} (staging 3.15)")
        if "faapythn" in text and path.name not in {"customize.sh"}:
            bad.append(f"{path.relative_to(ROOT)} (id stabil)")
        if "Faa Magisk Python" in text or "Faa-Magisk-Python" in text:
            bad.append(f"{path.relative_to(ROOT)} (branding lama)")
    check(not bad, "tidak ada referensi 3.15 / branding lama di file aktif" + (f": {bad}" if bad else ""))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("Faa-Pre-Python" in readme, "README: branch Faa-Pre-Python")
    check("pre-faa-python" in readme, "README: folder pre-faa-python")
    check("faaprpythn" in readme, "README: module id faaprpythn")
    check("Jangan" in readme or "jangan" in readme, "README: warning pemasangan")
    check("su -c" not in readme, "README: tidak memakai su -c")

    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    check("Magisk-Python" in notice, "NOTICE: atribusi proyek asal")
    check("GNU General Public License" in notice or "GPL-3.0" in notice, "NOTICE: GPL-3.0")
    check("3.16.0a2" in notice, "NOTICE: versi pre-release")


def check_shell_syntax() -> None:
    print("\n[shell syntax]")
    bash = shutil.which("bash")
    if not bash:
        check(False, "bash tidak ditemukan; syntax check dilewati")
        return
    names = (
        "python",
        "python3",
        "py",
        "py3",
        "pip",
        "pip3",
        "python3-config",
        "python3.16-config",
    )
    files = [ROOT / "customize.sh", ROOT / "META-INF/com/google/android/update-binary"]
    files.extend(ROOT / "system/bin" / name for name in names)
    for path in files:
        result = subprocess.run([bash, "-n", str(path)], capture_output=True, text=True)
        check(result.returncode == 0, f"bash -n {path.relative_to(ROOT)}" + (f" ({result.stderr.strip()})" if result.returncode else ""))


def check_python_syntax() -> None:
    print("\n[python syntax]")
    for rel in ("zip.py", "scripts/build.py", "scripts/verify.py"):
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(ROOT / rel)],
            capture_output=True,
            text=True,
        )
        check(result.returncode == 0, f"py_compile {rel}" + (f" ({result.stderr.strip()})" if result.returncode else ""))


def elf_info(path: Path) -> dict:
    data = path.read_bytes()
    if data[:4] != b"\x7fELF":
        raise ValueError("not ELF")
    elf_class = data[4]
    endian = "<" if data[5] == 1 else ">"
    e_type = struct.unpack_from(endian + "H", data, 16)[0]
    e_machine = struct.unpack_from(endian + "H", data, 18)[0]
    e_shoff = struct.unpack_from(endian + "Q", data, 0x28)[0]
    e_shentsize = struct.unpack_from(endian + "H", data, 0x3A)[0]
    e_shnum = struct.unpack_from(endian + "H", data, 0x3C)[0]
    e_shstrndx = struct.unpack_from(endian + "H", data, 0x3E)[0]
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sections.append(struct.unpack_from(endian + "IIQQQQIIQQ", data, off))
    shstr = sections[e_shstrndx]
    shstrtab = data[shstr[4]:shstr[4] + shstr[5]]

    def sname(offset: int) -> str:
        end = shstrtab.find(b"\0", offset)
        return shstrtab[offset:end].decode("utf-8", "replace")

    interp = ""
    needed: list[str] = []
    for section in sections:
        name = sname(section[0])
        if name == ".interp":
            interp = data[section[4]:section[4] + section[5]].rstrip(b"\0").decode("utf-8", "replace")
        if name == ".dynamic":
            link = sections[section[6]]
            strtab = data[link[4]:link[4] + link[5]]
            off = section[4]
            end = off + section[5]
            entsize = section[9] or 16
            while off < end:
                tag, val = struct.unpack_from(endian + "qQ", data, off)
                if tag == 0:
                    break
                if tag == 1:
                    e = strtab.find(b"\0", val)
                    needed.append(strtab[val:e].decode("utf-8", "replace"))
                off += entsize
    return {
        "class": elf_class,
        "type": e_type,
        "machine": e_machine,
        "interp": interp,
        "needed": needed,
    }


def check_elf() -> None:
    print("\n[ELF aarch64]")
    launcher = ROOT / "system/bin/python3.16"
    info = elf_info(launcher)
    check(info["class"] == 2, "launcher: ELF64")
    check(info["machine"] == 183, "launcher: AArch64 (EM_AARCH64)")
    check(info["type"] == 3, "launcher: PIE (ET_DYN)")
    check(info["interp"] == "/system/bin/linker64", f"launcher: interpreter {info['interp']}")
    check("libpython3.16.so" in info["needed"], "launcher: NEEDED libpython3.16.so")
    for lib in ("libpython3.16.so", "libssl_python.so", "libcrypto_python.so", "libsqlite3_python.so"):
        info = elf_info(ROOT / "system/lib64" / lib)
        check(info["machine"] == 183, f"{lib}: AArch64")


def check_archives() -> None:
    print("\n[official archives]")
    cache = ROOT / ".build" / "downloads"
    for name, expected in (
        ("python-3.16.0a2-aarch64-linux-android.tar.gz", PREBUILT_SHA256),
        ("Python-3.16.0a2.tar.xz", SOURCE_SHA256),
    ):
        path = cache / name
        if path.is_file():
            actual = sha256(path)
            check(actual == expected, f"SHA256 {name}")
        else:
            print(f"  SKIP {name} tidak ada di cache (unduh dengan scripts/build.py)")


def check_zip() -> None:
    print("\n[release zip]")
    zips = sorted(ROOT.glob("faaprpythn-*-arm64-Magisk.zip"))
    if not zips:
        print("  SKIP belum ada ZIP rilis")
        return
    path = zips[-1]
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        check("module.prop" in names, "ZIP: module.prop")
        check("system/bin/python3.16" in names, "ZIP: system/bin/python3.16")
        for name in ("python", "python3", "py", "py3", "pip", "pip3"):
            check(f"system/bin/{name}" in names, f"ZIP: system/bin/{name}")
        check(not any("\\" in name for name in names), "ZIP: tidak ada backslash")
        check(
            not any(name.startswith("system/lib64/lib/python3.16/test/") for name in names),
            "ZIP: direktori test tidak ikut",
        )
        prop = zf.read("module.prop").decode("utf-8")
        check(f"version={VERSION}" in prop, "ZIP: module.prop versi 3.16.0a2")
        info = zf.getinfo("system/bin/python3.16")
        mode = (info.external_attr >> 16) & 0o777
        check(mode == 0o755, f"ZIP: mode python3.16 0755 (got {oct(mode)})")
        info = zf.getinfo("system/bin/python3")
        mode = (info.external_attr >> 16) & 0o777
        check(mode == 0o755, f"ZIP: mode python3 0755 (got {oct(mode)})")


def main() -> int:
    print(f"Faa Pre Python3 {VERSION} - static verification")
    check_module_prop()
    check_required_files()
    check_wrappers()
    check_conflict_detection()
    check_metadata_consistency()
    check_no_stale_references()
    check_shell_syntax()
    check_python_syntax()
    check_elf()
    check_archives()
    check_zip()

    print(f"\n{checks - len(failures)}/{checks} checks passed")
    if failures:
        print("\nFAILED:")
        for failure in failures:
            print(f" - {failure}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
