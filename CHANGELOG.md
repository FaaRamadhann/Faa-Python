# Changelog

## 2026-12-15 — deteksi konflik & jalur pre-release

- Menambahkan deteksi modul Python lain di `customize.sh`: installer memindai
  `/data/adb/modules/*` dan membatalkan pemasangan jika ada modul aktif yang
  menyediakan `python`/`python3`. ZIP stabil 3.15.3 dibangun ulang.
- Menambahkan jalur pre-release **Faa Pre Python3 3.16.0a2** di branch
  `Faa-Pre-Python` dan folder `pre-faa-python/`, dengan module ID
  **`faaprpythn`**.
- Menambahkan dokumentasi `/pre` (ID) dan `/pre/en` (EN), plus navigasi versi di
  dokumentasi stabil.

## 3.15.3 — 2026-12-11

- Migrasi CPython dari 3.14.7 ke **3.15.3** (paket Android AArch64 resmi python.org).
- Menambahkan launcher `python3.15` yang dibangun dari `Programs/python.c` CPython
  3.15.3 dengan Android NDK, karena paket Android resmi tidak menyertakan CLI.
- Standard library, header, `libpython3.15.so`, OpenSSL, dan SQLite dipetakan ke
  layout Magisk `/system`.
- Menambahkan perintah **`py3`**; `py`, `python`, dan `python3` tetap tersedia.
- `pip`/`pip3` kini memakai user site `/data/local/tmp/faapythn/user` secara
  default, sehingga `pip install` berjalan tanpa root.
- `pip` dipasang saat instalasi melalui `ensurepip` (pip 26.3, wheel resmi CPython).
- Memperbaiki permission direktori `system/lib64` menjadi `0755` (sebelumnya
  `0644`).
- Menambahkan `scripts/build.py` (unduh + verifikasi SHA256 + staging + build
  launcher) dan `scripts/verify.py` (audit statis).
- Menambahkan dokumentasi Indonesia, GPL-3.0, dan notice atribusi pihak ketiga.

## 3.14.7 — 2026-08-30

- Rilis awal turunan Magisk-Python: CPython 3.14.7 arm64, pip via ensurepip,
  layout `/system` agar bisa dijalankan tanpa root.
