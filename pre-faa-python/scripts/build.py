#!/usr/bin/env python3
"""Build Faa Pre Python3 from the official python.org Android artifacts.

This is the pre-release track (CPython 3.16.0a2).  It is intentionally kept in
``pre-faa-python/`` so the stable 3.15.3 module at the repository root is not
modified or combined with it.

The upstream python.org Android release is an embeddable ``prefix`` (shared
``libpython3.16.so`` + stdlib + headers) and does not ship a ``python3`` CLI
executable.  This script therefore:

  1. downloads and SHA256-verifies the official Android aarch64 package and the
     official CPython source tarball;
  2. stages the official shared library, stdlib, headers and OpenSSL/SQLite
     helper libraries into the Magisk ``system/`` layout;
  3. compiles CPython's own ``Programs/python.c`` launcher against the official
     ``libpython3.16.so`` using the Android NDK (aarch64, API 24);
  4. optionally packs the flashable ZIP with ``zip.py``.

Nothing is downloaded from a third-party mirror.  Checksums are hard-coded and
verified on every run.

Usage:
    python pre-faa-python/scripts/build.py --ndk D:/path/to/android-ndk-r28c --pack
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

VERSION = "3.16.0a2"
PYTHON_ABI = "3.16"
VERSION_CODE = 31600
MODULE_ID = "faaprpythn"
PYTHON_BIN = f"python{PYTHON_ABI}"
ANDROID_API = 24
HOST_TRIPLET = "aarch64-linux-android"

PREBUILT_URL = (
    "https://www.python.org/ftp/python/3.16.0/"
    "python-3.16.0a2-aarch64-linux-android.tar.gz"
)
PREBUILT_SHA256 = "0fc42a613faf26d92de651dc8e963be10a65ff9c3ae81f64bab91a1069b90848"

SOURCE_URL = "https://www.python.org/ftp/python/3.16.0/Python-3.16.0a2.tar.xz"
SOURCE_SHA256 = "5fb6a0b8b7a70af2ee1386edcfb832e9636a5331b2bf0376a06cac33c43aa0d0"

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT
BUILD = ROOT / ".build"
DEFAULT_CACHE = BUILD / "downloads"
EXTRACT = BUILD / "extract"
SYSTEM = MODULE / "system"
BIN = SYSTEM / "bin"
LIB64 = SYSTEM / "lib64"

PREBUILT_ARCHIVE = f"python-{VERSION}-aarch64-linux-android.tar.gz"
SOURCE_ARCHIVE = f"Python-{VERSION}.tar.xz"
SOURCE_PYTHON_C = EXTRACT / f"Python-{VERSION}" / "Programs" / "python.c"

# The 3.16 preview package already ships the *_python.so names for OpenSSL and
# SQLite.  Never install the plain libssl.so / libcrypto.so / libsqlite3.so
# names because they would shadow Android's own libraries.
LIB_MAP = {
    f"prefix/lib/libpython{PYTHON_ABI}.so": f"system/lib64/libpython{PYTHON_ABI}.so",
    "prefix/lib/libpython3.so": "system/lib64/libpython3.so",
    "prefix/lib/libssl_python.so": "system/lib64/libssl_python.so",
    "prefix/lib/libcrypto_python.so": "system/lib64/libcrypto_python.so",
    "prefix/lib/libsqlite3_python.so": "system/lib64/libsqlite3_python.so",
}

STDLIB_SKIP_DIRS = {"test", "idlelib", "tkinter", "turtledemo"}
STDLIB_EXTRA_DIRS = {"engines-3", "ossl-modules", "cmake"}
TEST_EXT_PREFIXES = ("_test", "_xxtestfuzz", "_ctypes_test", "xxlimited", "xxsubtype")


class BuildError(SystemExit):
    pass


def log(message: str) -> None:
    print(f"[build] {message}", flush=True)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, dest: Path, expected_sha256: str) -> None:
    if dest.is_file():
        actual = sha256_file(dest)
        if actual == expected_sha256:
            log(f"cached  {dest.name}  sha256 OK")
            return
        log(f"checksum mismatch for cached {dest.name}; downloading again")
        dest.unlink()

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    log(f"download {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "Faa-Pre-Python3-build/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response, tmp.open("wb") as out:
        shutil.copyfileobj(response, out, length=1024 * 1024)

    actual = sha256_file(tmp)
    if actual != expected_sha256:
        tmp.unlink(missing_ok=True)
        raise BuildError(
            f"FATAL: SHA256 mismatch for {url}\n"
            f"  expected: {expected_sha256}\n"
            f"  actual  : {actual}"
        )
    tmp.replace(dest)
    log(f"verified {dest.name}  sha256 {actual}")


def safe_member_name(name: str) -> str | None:
    """Normalise a tar member name and reject path traversal."""
    name = name.replace("\\", "/")
    while name.startswith("./"):
        name = name[2:]
    if name.startswith("/") or name == ".." or name.startswith("../") or "/../" in name:
        return None
    return name


def reset_stage(force: bool) -> None:
    for generated in (LIB64, BIN / PYTHON_BIN):
        if generated.is_dir():
            if not force:
                raise BuildError(
                    f"{generated} already exists; re-run with --force to rebuild it"
                )
            shutil.rmtree(generated)
        elif generated.exists():
            if not force:
                raise BuildError(
                    f"{generated} already exists; re-run with --force to rebuild it"
                )
            generated.unlink()
    BIN.mkdir(parents=True, exist_ok=True)
    LIB64.mkdir(parents=True, exist_ok=True)


def stage_prefix(prebuilt: Path) -> int:
    """Copy the selected parts of the official prefix into system/."""
    count = 0
    stdlib_prefix = f"prefix/lib/python{PYTHON_ABI}/"
    dynload_prefix = f"system/lib64/lib/python{PYTHON_ABI}/lib-dynload/"
    with tarfile.open(prebuilt, "r:gz") as tar:
        for member in tar:
            if not member.isfile():
                continue
            name = safe_member_name(member.name)
            if name is None:
                continue

            dest_rel: str | None = None
            if name in LIB_MAP:
                dest_rel = LIB_MAP[name]
            elif name.startswith(stdlib_prefix):
                rest = name[len(stdlib_prefix):]
                if rest.split("/", 1)[0] not in STDLIB_SKIP_DIRS:
                    dest_rel = f"system/lib64/lib/python{PYTHON_ABI}/{rest}"
            elif name.startswith("prefix/lib/") and "/" in name[len("prefix/lib/"):]:
                rest = name[len("prefix/lib/"):]
                if rest.split("/", 1)[0] in STDLIB_EXTRA_DIRS:
                    dest_rel = f"system/lib64/{rest}"
            elif name.startswith("prefix/include/"):
                dest_rel = "system/lib64/include/" + name[len("prefix/include/"):]

            if dest_rel is None:
                continue
            if "__pycache__" in dest_rel or dest_rel.endswith((".pyc", ".pyo")):
                continue
            if dest_rel.startswith(dynload_prefix):
                if Path(dest_rel).name.startswith(TEST_EXT_PREFIXES):
                    continue

            dest = MODULE / dest_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            source = tar.extractfile(member)
            if source is None:
                continue
            with source, dest.open("wb") as out:
                shutil.copyfileobj(source, out, length=1024 * 1024)
            count += 1
    log(f"staged {count} files from {prebuilt.name}")
    return count


def extract_source_launcher(source_archive: Path) -> Path:
    wanted = f"Python-{VERSION}/Programs/python.c"
    SOURCE_PYTHON_C.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(source_archive, "r:xz") as tar:
        for member in tar:
            if member.isfile() and member.name == wanted:
                source = tar.extractfile(member)
                if source is None:
                    break
                with source, SOURCE_PYTHON_C.open("wb") as out:
                    shutil.copyfileobj(source, out)
                log(f"extracted {wanted}")
                return SOURCE_PYTHON_C
    raise BuildError(f"FATAL: {wanted} not found in {source_archive.name}")


def find_ndk(explicit: str | None) -> Path:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    for env_name in ("ANDROID_NDK_HOME", "ANDROID_NDK_ROOT"):
        value = os.environ.get(env_name)
        if value:
            candidates.append(Path(value))
    candidates.extend(
        [
            BUILD / "android-ndk-r28c",
            MODULE.parent / ".build" / "android-ndk-r28c",
            MODULE.parent / "android-ndk-r28c",
        ]
    )
    for parent in (MODULE.parent, MODULE.parent / ".build", BUILD):
        if parent.is_dir():
            candidates.extend(sorted(parent.glob("android-ndk-*"), reverse=True))

    for candidate in candidates:
        if (candidate / "toolchains" / "llvm").is_dir():
            return candidate.resolve()
    raise BuildError(
        "FATAL: Android NDK not found.\n"
        "Set ANDROID_NDK_HOME or pass --ndk /path/to/android-ndk-r28c.\n"
        "The official python.org Android build uses NDK 27.3.13750724; "
        "NDK r28c is also supported for the launcher."
    )


def find_tool(ndk: Path, tool: str) -> Path:
    base = ndk / "toolchains" / "llvm" / "prebuilt"
    exe = tool + (".exe" if os.name == "nt" else "")
    for prebuilt in base.glob("*"):
        candidate = prebuilt / "bin" / exe
        if candidate.is_file():
            return candidate
    raise BuildError(f"FATAL: {tool} not found under {base}")


def find_clang(ndk: Path) -> Path:
    base = ndk / "toolchains" / "llvm" / "prebuilt"
    wrapper = f"{HOST_TRIPLET}{ANDROID_API}-clang"
    for prebuilt in base.glob("*"):
        bin_dir = prebuilt / "bin"
        if os.name == "nt":
            candidate = bin_dir / (wrapper + ".cmd")
            if candidate.is_file():
                return candidate
        candidate = bin_dir / wrapper
        if candidate.is_file():
            return candidate
    raise BuildError(f"FATAL: {wrapper} not found under {base}")


def build_launcher(ndk: Path) -> Path:
    clang = find_clang(ndk)
    strip = find_tool(ndk, "llvm-strip")
    out = BIN / PYTHON_BIN
    include = LIB64 / "include" / f"python{PYTHON_ABI}"
    libpython = LIB64 / f"libpython{PYTHON_ABI}.so"
    if not (include / "Python.h").is_file():
        raise BuildError(f"FATAL: Python headers missing: {include / 'Python.h'}")
    if not libpython.is_file():
        raise BuildError(f"FATAL: {libpython.name} missing")

    args = [
        str(clang),
        "-O2",
        "-fPIE",
        "-pie",
        "-D__BIONIC_NO_PAGE_SIZE_MACRO",
        "-I",
        str(include),
        str(SOURCE_PYTHON_C),
        "-L",
        str(LIB64),
        "-Wl,-z,max-page-size=16384",
        "-Wl,--build-id=sha1",
        f"-lpython{PYTHON_ABI}",
        "-lm",
        "-ldl",
        "-llog",
        "-o",
        str(out),
    ]
    log(f"compile {out.name} with {clang.name}")
    subprocess.run(args, check=True)
    subprocess.run([str(strip), str(out)], check=True)
    out.chmod(0o755)
    log(f"launcher ready: {out} ({out.stat().st_size} bytes)")
    return out


def check_wrappers() -> None:
    required = [
        PYTHON_BIN,
        "python",
        "python3",
        "py",
        "py3",
        "pip",
        "pip3",
        "pydoc3",
        f"pydoc{PYTHON_ABI}",
        "python3-config",
        f"python{PYTHON_ABI}-config",
    ]
    missing = [name for name in required if not (BIN / name).is_file()]
    if missing:
        raise BuildError("FATAL: wrapper scripts missing: " + ", ".join(missing))


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Faa Pre Python3 Magisk module.")
    parser.add_argument("--force", action="store_true", help="replace generated system libraries")
    parser.add_argument("--ndk", help="path to the Android NDK root")
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE), help="download cache directory")
    parser.add_argument("--no-download", action="store_true", help="require cached archives")
    parser.add_argument("--pack", action="store_true", help="run zip.py after building")
    parser.add_argument("--verify", action="store_true", help="run scripts/verify.py after building")
    args = parser.parse_args()

    cache = Path(args.cache_dir).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    prebuilt = cache / PREBUILT_ARCHIVE
    source = cache / SOURCE_ARCHIVE

    if args.no_download:
        for path, expected in ((prebuilt, PREBUILT_SHA256), (source, SOURCE_SHA256)):
            if not path.is_file():
                raise BuildError(f"FATAL: {path} not found (--no-download)")
            actual = sha256_file(path)
            if actual != expected:
                raise BuildError(f"FATAL: SHA256 mismatch for {path}")
            log(f"cached  {path.name}  sha256 OK")
    else:
        download(PREBUILT_URL, prebuilt, PREBUILT_SHA256)
        download(SOURCE_URL, source, SOURCE_SHA256)

    reset_stage(args.force)
    stage_prefix(prebuilt)
    extract_source_launcher(source)
    build_launcher(find_ndk(args.ndk))
    check_wrappers()

    log("build complete")
    log(f"module : {MODULE}")
    log(f"python : {BIN / PYTHON_BIN}")
    log(f"stdlib : {LIB64 / 'lib' / f'python{PYTHON_ABI}'}")

    if args.pack:
        subprocess.run([sys.executable, str(MODULE / "zip.py")], check=True)
    if args.verify:
        subprocess.run([sys.executable, str(MODULE / "scripts" / "verify.py")], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
