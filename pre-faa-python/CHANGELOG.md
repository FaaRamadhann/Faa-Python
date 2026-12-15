# Changelog — Faa Pre Python3

## 3.16.0a2 — 2026-12-15

- Menambahkan jalur **pre-release** CPython **3.16.0a2** di branch
  `Faa-Pre-Python`, terpisah dari modul stabil 3.15.3 di branch `main`.
- Module ID baru: **`faaprpythn`** (stabil: `faapythn`).
- Launcher **`python3.16`** dibangun dari `Programs/python.c` CPython 3.16.0a2
  dengan Android NDK, ditautkan ke `libpython3.16.so` resmi.
- Staging standard library, header, OpenSSL, dan SQLite ke layout Magisk
  `/system`; library pihak ketiga memakai nama `*_python.so`.
- Perintah `py`, `py3`, `python`, `python3`, `pip`, dan `pip3` tersedia.
- User site terpisah di **`/data/local/tmp/faaprpythn/user`** agar tidak
  bercampur dengan paket modul stabil.
- **Deteksi konflik** di `customize.sh`: pemindaian `/data/adb/modules/*`
  membatalkan instalasi jika ada modul Python lain yang aktif, termasuk
  Faa Python3 3.15.3.
- Dokumentasi pre-release di `/pre` (ID) dan `/pre/en` (EN).
- Checksum SHA256 paket Android dan source CPython 3.16.0a2 diverifikasi
  otomatis saat build.
- Catatan: ini build alpha. ABI dan standard library dapat berubah sebelum
  3.16.0 final.
