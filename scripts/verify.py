#!/usr/bin/env python3
"""Static QA checks for the Faa Python3 module."""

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
VERSION = "3.15.3"
VERSION_CODE = "31503"
MODULE_ID = "faapythn"
PREBUILT_SHA256 = "d15c5fd798d5e159754a75ac7a20af3915a6204f2afa49fbc82b49eb367dbdeb"
SOURCE_SHA256 = "56662f9aa410e0477977b21dcda5f81884e5e0083c915e7259d2f4ccde4fb1a8"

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
        "name": "Faa Python3",
        "version": VERSION,
        "versionCode": VERSION_CODE,
        "author": "Faa Ramadhan",
    }
    for key, value in expected.items():
        check(props.get(key) == value, f"{key}={value} (got {props.get(key)!r})")
    check(
        props.get("description", "").startswith(
            "Distribusi Python 3 untuk Android berbasis Magisk"
        ),
        "description resmi terpasang",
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
        "system/bin/python3.15",
        "system/bin/python3",
        "system/bin/python",
        "system/bin/py",
        "system/bin/py3",
        "system/bin/pip",
        "system/bin/pip3",
        "system/bin/pydoc3",
        "system/bin/pydoc3.15",
        "system/bin/python3-config",
        "system/bin/python3.15-config",
        "system/lib64/libpython3.15.so",
        "system/lib64/libpython3.so",
        "system/lib64/libcrypto_python.so",
        "system/lib64/libssl_python.so",
        "system/lib64/libsqlite3_python.so",
        "system/lib64/include/python3.15/Python.h",
        "system/lib64/lib/python3.15/os.py",
        "system/lib64/lib/python3.15/ssl.py",
        "system/lib64/lib/python3.15/sqlite3/__init__.py",
        "system/lib64/lib/python3.15/ctypes/__init__.py",
        "system/lib64/lib/python3.15/bz2.py",
        "system/lib64/lib/python3.15/lzma.py",
        "system/lib64/lib/python3.15/ensurepip/__init__.py",
        "system/lib64/lib/python3.15/config-3.15-aarch64-linux-android/Makefile",
    ]
    for rel in required:
        check((ROOT / rel).is_file(), f"ada: {rel}")

    dynload = ROOT / "system/lib64/lib/python3.15/lib-dynload"
    for prefix in ("_ssl", "_sqlite3", "_ctypes", "_bz2", "_lzma", "zlib", "_hashlib", "_socket"):
        check(
            any(dynload.glob(prefix + ".cpython-315-aarch64-linux-android.so")),
            f"extension: {prefix}.cpython-315-aarch64-linux-android.so",
        )
    wheels = list((ROOT / "system/lib64/lib/python3.15/ensurepip/_bundled").glob("pip-*.whl"))
    check(bool(wheels), "wheel pip bawaan ensurepip tersedia")


def check_wrappers() -> None:
    print("\n[wrapper]")
    python3 = (ROOT / "system/bin/python3").read_text(encoding="utf-8")
    check("PYTHONHOME=/system/lib64" in python3, "python3: PYTHONHOME")
    check("lib/python3.15/lib-dynload" in python3, "python3: LD_LIBRARY_PATH lib-dynload")
    check("/system/bin/python3.15" in python3, "python3: exec interpreter 3.15")
    for name in ("python", "py", "py3"):
        text = (ROOT / f"system/bin/{name}").read_text(encoding="utf-8")
        check("/system/bin/python3" in text, f"{name}: alias ke python3")
    pip3 = (ROOT / "system/bin/pip3").read_text(encoding="utf-8")
    check("PIP_USER=1" in pip3, "pip3: default user install (tanpa root)")
    check("-m pip" in pip3, "pip3: python3 -m pip")
    cfg = (ROOT / "system/bin/python3.15-config").read_text(encoding="utf-8")
    check("prefix=/system/lib64" in cfg, "python3.15-config: prefix modul")
    check(".cpython-315-aarch64-linux-android.so" in cfg, "python3.15-config: extension suffix")
    check("-lpython3.15" in cfg, "python3.15-config: -lpython3.15")


def check_metadata_consistency() -> None:
    print("\n[version & checksum]")
    build = (ROOT / "scripts/build.py").read_text(encoding="utf-8")
    check(f'VERSION = "{VERSION}"' in build, "build.py: VERSION 3.15.3")
    check(f"VERSION_CODE = {VERSION_CODE}" in build, "build.py: VERSION_CODE 31503")
    check("python-3.15.3-aarch64-linux-android.tar.gz" in build, "build.py: URL paket Android 3.15.3")
    check("https://www.python.org/ftp/python/3.15.3/Python-3.15.3.tar.xz" in build, "build.py: URL source 3.15.3")
    check(PREBUILT_SHA256 in build, "build.py: SHA256 paket Android")
    check(SOURCE_SHA256 in build, "build.py: SHA256 source")
    check("3.14.7" not in build, "build.py: tidak ada 3.14.7")
    for name in ("README.md", "customize.sh", "zip.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        check("3.15.3" in text, f"{name}: menyebut 3.15.3")
    check(f"faapython-{VERSION}-arm64-Magisk.zip" in (ROOT / "README.md").read_text(encoding="utf-8"),
          "README: nama ZIP 3.15.3")


def check_no_stale_references() -> None:
    print("\n[stale 3.14.7 / branding]")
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
        if "3.14.7" in text or "3.14" in text:
            bad.append(f"{path.relative_to(ROOT)} (3.14)")
        if "Faa Magisk Python" in text or "Faa-Magisk-Python" in text:
            bad.append(f"{path.relative_to(ROOT)} (branding lama)")
    check(not bad, "tidak ada referensi 3.14 / branding lama di file aktif" + (f": {bad}" if bad else ""))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("https://github.com/FaaRamadhann/Magisk-Python" in readme, "README: link pilihan 3.14.7")
    check("https://github.com/FaaRamadhann/Faa-Python" in readme, "README: link proyek 3.15.3")
    check("Pilih salah satu" in readme or "pilih salah satu" in readme, "README: warning pilih salah satu")
    check("su -c" not in readme, "README: tidak memakai su -c")

    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    check("Magisk-Python" in notice, "NOTICE: atribusi proyek asal")
    check("GNU General Public License" in notice or "GPL-3.0" in notice, "NOTICE: GPL-3.0")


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
        "python3.15-config",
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
    launcher = ROOT / "system/bin/python3.15"
    info = elf_info(launcher)
    check(info["class"] == 2, "launcher: ELF64")
    check(info["machine"] == 183, "launcher: AArch64 (EM_AARCH64)")
    check(info["type"] == 3, "launcher: PIE (ET_DYN)")
    check(info["interp"] == "/system/bin/linker64", f"launcher: interpreter {info['interp']}")
    check("libpython3.15.so" in info["needed"], "launcher: NEEDED libpython3.15.so")
    for lib in ("libpython3.15.so", "libssl_python.so", "libcrypto_python.so", "libsqlite3_python.so"):
        info = elf_info(ROOT / "system/lib64" / lib)
        check(info["machine"] == 183, f"{lib}: AArch64")


def check_archives() -> None:
    print("\n[official archives]")
    cache = ROOT / ".build/downloads"
    for name, expected in (
        ("python-3.15.3-aarch64-linux-android.tar.gz", PREBUILT_SHA256),
        ("Python-3.15.3.tar.xz", SOURCE_SHA256),
    ):
        path = cache / name
        if path.is_file():
            actual = sha256(path)
            check(actual == expected, f"SHA256 {name}")
        else:
            print(f"  SKIP {name} tidak ada di cache (unduh dengan scripts/build.py)")


def check_zip() -> None:
    print("\n[release zip]")
    zips = sorted(ROOT.glob("faapython-*-arm64-Magisk.zip"))
    if not zips:
        print("  SKIP belum ada ZIP rilis")
        return
    path = zips[-1]
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        check("module.prop" in names, "ZIP: module.prop")
        check("system/bin/python3.15" in names, "ZIP: system/bin/python3.15")
        for name in ("python", "python3", "py", "py3", "pip", "pip3"):
            check(f"system/bin/{name}" in names, f"ZIP: system/bin/{name}")
        check(not any("\\" in name for name in names), "ZIP: tidak ada backslash")
        check(
            not any(name.startswith("system/lib64/lib/python3.15/test/") for name in names),
            "ZIP: direktori test tidak ikut",
        )
        prop = zf.read("module.prop").decode("utf-8")
        check(f"version={VERSION}" in prop, "ZIP: module.prop versi 3.15.3")
        info = zf.getinfo("system/bin/python3.15")
        mode = (info.external_attr >> 16) & 0o777
        check(mode == 0o755, f"ZIP: mode python3.15 0755 (got {oct(mode)})")
        info = zf.getinfo("system/bin/python3")
        mode = (info.external_attr >> 16) & 0o777
        check(mode == 0o755, f"ZIP: mode python3 0755 (got {oct(mode)})")


def main() -> int:
    print(f"Faa Python3 {VERSION} - static verification")
    check_module_prop()
    check_required_files()
    check_wrappers()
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
