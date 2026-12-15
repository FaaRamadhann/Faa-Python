#!/usr/bin/env python3
"""Faa Pre Python3 - pack helper for the Magisk module.

Packs the module tree (module.prop, customize.sh, META-INF, system/) into a
Magisk / KernelSU / APatch flashable ZIP.

Why Python instead of a shell ``zip``:
  - guarantees forward-slash ``/`` archive names (no ``\\`` Windows bugs);
  - stores Unix permissions explicitly so binaries/scripts are executable;
  - deterministic and idempotent.

Usage:
    python zip.py                 # -> faaprpythn-<version>-arm64-Magisk.zip
    python zip.py out.zip         # custom output name
"""

from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULE = HERE

# Top-level module entries to pack, in this order.
TREE = ["module.prop", "customize.sh", "META-INF", "system"]

# Files that must be executable (0755) inside the ZIP.
EXEC = {
    "customize.sh",
    "META-INF/com/google/android/update-binary",
    "system/bin/python",
    "system/bin/py",
    "system/bin/py3",
    "system/bin/pip",
    "system/bin/pip3",
    "system/bin/python3",
    "system/bin/python3.16",
    "system/bin/python3.16-config",
    "system/bin/python3-config",
    "system/bin/pydoc3",
    "system/bin/pydoc3.16",
}

SKIP_DIRS = {"__pycache__", ".git", ".github", ".build"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".tmp", ".log"}
SKIP_NAMES = {".DS_Store", "Thumbs.db"}


def prop_value(key: str) -> str | None:
    path = MODULE / "module.prop"
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip()
    return None


def iter_files(entry: Path):
    if entry.is_file():
        yield entry
        return
    for root, dirs, files in os.walk(entry):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name in SKIP_NAMES:
                continue
            if Path(name).suffix in SKIP_SUFFIXES:
                continue
            yield Path(root) / name


def mode_for(rel: str) -> int:
    return 0o755 if rel in EXEC else 0o644


def main() -> int:
    module_id = prop_value("id") or "faaprpythn"
    version = prop_value("version") or "3.16.0a2"
    if len(sys.argv) > 1:
        out_path = Path(sys.argv[1]).resolve()
    else:
        out_path = HERE / f"{module_id}-{version.lstrip('v')}-arm64-Magisk.zip"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    total = 0

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        for name in TREE:
            entry = MODULE / name
            if not entry.exists():
                print(f"ERROR: missing required entry: {name}", file=sys.stderr)
                return 1
            for full in iter_files(entry):
                rel = full.relative_to(MODULE).as_posix()
                zi = zipfile.ZipInfo(rel, date_time=(1980, 1, 1, 0, 0, 0))
                zi.external_attr = mode_for(rel) << 16
                zi.compress_type = zipfile.ZIP_DEFLATED
                with full.open("rb") as src, zout.open(zi, "w") as dst:
                    while chunk := src.read(1024 * 1024):
                        dst.write(chunk)
                count += 1
                total += full.stat().st_size

    print(f"module : {MODULE}")
    print(f"output : {out_path}")
    print(f"files  : {count}")
    print(f"raw    : {total / 1048576:.1f} MB")
    print(f"zip    : {out_path.stat().st_size / 1048576:.1f} MB")

    if not (MODULE / "system" / "bin" / "python3.16").is_file():
        print("WARNING: system/bin/python3.16 is missing; run scripts/build.py first.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
