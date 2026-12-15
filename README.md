<div align="center">

# Faa Python3

Modul **Magisk / KernelSU / APatch** yang menghadirkan **CPython 3.15.3 + pip**
di Android tanpa Termux dan tanpa `su` untuk menjalankan Python.

[![Python](https://img.shields.io/badge/Python-3.15.3-306a98)](https://www.python.org/)
[![Android](https://img.shields.io/badge/Android-arm64--v8a-3ddc84)](https://developer.android.com/)
[![Magisk](https://img.shields.io/badge/Magisk-Module-01af9c)](https://github.com/topjohnwu/Magisk)
[![KernelSU](https://img.shields.io/badge/KernelSU-Module-231816)](https://github.com/tiann/KernelSU)
[![APatch](https://img.shields.io/badge/APatch-Module-32de84)](https://github.com/apatch/apatch)
[![License](https://img.shields.io/badge/License-GPL--3.0-blue)](LICENSE)
[![Docs](https://img.shields.io/badge/Docs-faapython.vercel.app-63a8ff)](https://faapython.vercel.app)

</div>

---

> [!WARNING]
> **Pilih salah satu versi — jangan pasang keduanya.**
>
> - **Python 3.14.7** → [Magisk-Python](https://github.com/FaaRamadhann/Magisk-Python)
> - **Python 3.15.3 stabil** → [Faa-Python](https://github.com/FaaRamadhann/Faa-Python) — repo ini
> - **Python 3.16.0a2 pre-release** → branch
>   [`Faa-Pre-Python`](https://github.com/FaaRamadhann/Faa-Python/tree/Faa-Pre-Python),
>   module ID `faaprpythn`, dokumentasi di
>   [faapython.vercel.app/pre](https://faapython.vercel.app/pre)
>
> Semua modul menyediakan perintah `python`, `py`, `python3`, dan `pip` di
> `/system/bin`. Jika dipasang bersamaan, salah satu modul akan menimpa
> perintah modul lainnya dan versi yang aktif bisa tidak sesuai harapan.
> Installer Faa Python3 dan Faa Pre Python3 memindai modul Python lain dan
> membatalkan pemasangan jika terjadi konflik. Uninstall modul lama terlebih
> dahulu, reboot, lalu pasang modul yang dipilih.

---

## Apa itu Faa Python3?

**Faa Python3** adalah modul Magisk yang membawa **CPython 3.15.3** resmi untuk
**Android AArch64 (arm64-v8a)**. Interpreter, standard library, shared library,
dan pip dipasang ke `/system` melalui mekanisme mount modul Magisk, sehingga
Python bisa dijalankan dari shell biasa tanpa root.

Biner inti berasal dari paket Android resmi **python.org**:

```text
https://www.python.org/ftp/python/3.15.3/python-3.15.3-aarch64-linux-android.tar.gz
```

Paket resmi tersebut berbentuk *embeddable prefix* (berisi `libpython3.15.so`,
standard library, dan header) dan **tidak menyertakan executable CLI**. Karena
itu modul ini membangun launcher `python3.15` dari `Programs/python.c` milik
CPython 3.15.3 menggunakan **Android NDK**, lalu menautkannya ke
`libpython3.15.so` resmi. Detailnya ada di [Bagian Build](#build-dari-source).

## Fitur

- **CPython 3.15.3** untuk Android AArch64 (arm64-v8a).
- Perintah langsung dari shell biasa: **`py`**, **`py3`**, **`python`**, **`python3`**.
- **`pip` / `pip3`** terpasang otomatis saat instalasi (via `ensurepip`).
- `pip install` bekerja **tanpa root** melalui user site di
  `/data/local/tmp/faapythn/user`.
- Standard library lengkap untuk kebutuhan umum: `ssl`, `sqlite3`, `ctypes`,
  `bz2`, `lzma`, `zlib`, `hashlib`, `asyncio`, `venv`, dan lain-lain.
- Header Python + OpenSSL disertakan, sehingga `python3-config` berfungsi.
- Layout Magisk standar: file di `system/` di-mount ke `/system`.
- **Deteksi konflik**: installer memindai `/data/adb/modules/*` dan berhenti jika
  ada modul Python lain yang menyediakan `python`/`python3`, termasuk modul
  pre-release `faaprpythn`.
- Tidak ada ekstraksi tarball saat instalasi dan tidak ada `SKIPUNZIP`.
- Skrip packing `zip.py` yang menghasilkan ZIP dengan permission Unix yang benar.
- Build ulang terdokumentasi dan checksum SHA256 diverifikasi otomatis.

## Persyaratan

| Komponen | Kebutuhan |
| --- | --- |
| Android | 8.0+ (disarankan), minimum API 24 sesuai build resmi CPython |
| Arsitektur | **ARM64 / arm64-v8a** |
| Root manager | Magisk, KernelSU, atau APatch |
| Ruang penyimpanan | ± 60 MB untuk modul terpasang |
| PC (opsional, untuk build) | Python 3.10+, Android NDK r28c (atau NDK 27.3) |

> Modul ini **hanya untuk arm64**. Perangkat `x86_64` memerlukan build ulang
> dengan paket Android x86_64 dan launcher yang sesuai.

---

## Instalasi

### 1. Unduh ZIP

Unduh `faapython-3.15.3-arm64-Magisk.zip` dari halaman
[Releases](https://github.com/FaaRamadhann/Faa-Python/releases), atau buat
sendiri dari source (lihat [Build dari Source](#build-dari-source)).

### 2. Pasang lewat aplikasi Magisk / KernelSU / APatch

1. Buka aplikasi **Magisk** (atau KernelSU/APatch).
2. Masuk ke tab **Modules**.
3. Pilih **Install from storage**.
4. Pilih file `faapython-3.15.3-arm64-Magisk.zip`.
5. Tunggu proses instalasi selesai.
6. **Reboot** perangkat.

Setelah reboot, folder `system/` dari modul akan di-mount ke `/system`, dan
perintah Python langsung tersedia di shell biasa.

### 3. Cek instalasi

```sh
py --version
py3 --version
python --version
python3 --version
pip --version
```

Semua perintah di atas harus menampilkan **Python 3.15.3**.

---

## Cara Pakai

Tidak perlu root. Jalankan langsung dari shell Android, Termux, ADB shell,
atau script:

```sh
# Cek versi
py --version

# One-liner
py -c "print('Halo dari Faa Python3')"

# Jalankan script
py script.py

# Mode interaktif (REPL)
python3
```

Keempat perintah berikut setara dan menjalankan interpreter yang sama:

```text
py
py3
python
python3
```

### Contoh script

```python
# halo.py
import sys
import ssl
import sqlite3
import ctypes
import bz2
import lzma
import zlib

print("Python:", sys.version)
print("Platform:", sys.platform)
print("Core modules OK")
```

```sh
py halo.py
```

## Lokasi File Penting

| Path | Keterangan |
| --- | --- |
| `/system/bin/python3.15` | Binary interpreter CPython 3.15.3 (AArch64, PIE) |
| `/system/bin/python3` | Wrapper yang menyetel `PYTHONHOME` + `LD_LIBRARY_PATH` |
| `/system/bin/{python,py,py3}` | Alias ke `python3` |
| `/system/bin/{pip,pip3}` | pip; default memasang ke user site tanpa root |
| `/system/bin/pydoc3`, `pydoc3.15` | Dokumentasi Python |
| `/system/bin/python3-config`, `python3.15-config` | Info compile/link |
| `/system/lib64/libpython3.15.so` | Shared library CPython |
| `/system/lib64/lib/python3.15/` | Standard library |
| `/system/lib64/lib/python3.15/lib-dynload/` | Extension module (`.so`) |
| `/system/lib64/include/python3.15/` | Header Python |
| `/data/local/tmp/faapythn/user/` | User site untuk paket pip non-root |

Wrapper `python3` menjalankan:

```sh
PYTHONHOME=/system/lib64
LD_LIBRARY_PATH=/system/lib64/lib/python3.15/lib-dynload:/system/lib64
PYTHONUSERBASE=/data/local/tmp/faapythn/user
exec /system/bin/python3.15 "$@"
```

---

## Manajemen Paket (pip)

```sh
# Versi pip
pip --version

# Pasang paket (tanpa root, otomatis ke user site)
pip install requests

# Lihat paket
pip list

# Hapus paket
pip uninstall requests
```

Secara default `pip` memakai `PIP_USER=1` dan `PYTHONUSERBASE` di
`/data/local/tmp/faapythn/user`, sehingga shell non-root bisa memasang paket
tanpa mengubah `/system`.

Folder `/system` di-mount read-only, sehingga `PIP_USER=0` — bahkan dari shell
root — tidak dapat menulis ke `site-packages` modul. Gunakan user site default
atau opsi `--target`.

Console script dari paket (misalnya `pygmentize`) masuk ke
`/data/local/tmp/faapythn/user/bin`. Tambahkan ke `PATH` agar bisa dipanggil
langsung:

```sh
export PATH="/data/local/tmp/faapythn/user/bin:$PATH"
```

Jalankan `pip` dari shell non-root. Jika memakai shell root, paket tetap masuk ke
user site tetapi dimiliki root, sehingga shell biasa bisa gagal menghapus atau
memperbaruinya. Perbaiki dengan:

```sh
chown -R 2000:2000 /data/local/tmp/faapythn
```

Opsi lain yang tidak membutuhkan root:

```sh
pip install --target /sdcard/python-lib requests
PYTHONPATH=/sdcard/python-lib py -c "import requests; print(requests.__version__)"
```

---

## Struktur Modul

```text
Faa-Python3/
├── module.prop                 # Metadata modul (id=faapythn, versi 3.15.3)
├── customize.sh                # Izin, cek interpreter, ensurepip, user site
├── META-INF/                   # Installer Magisk
├── system/
│   ├── bin/
│   │   ├── python3.15          # Interpreter CPython 3.15.3 (ELF AArch64)
│   │   ├── python3             # Wrapper environment
│   │   ├── python / py / py3   # Alias
│   │   ├── pip / pip3          # pip
│   │   ├── pydoc3 / pydoc3.15
│   │   └── python3-config / python3.15-config
│   └── lib64/
│       ├── libpython3.15.so
│       ├── libpython3.so
│       ├── libssl_python.so
│       ├── libcrypto_python.so
│       ├── libsqlite3_python.so
│       ├── include/            # Header Python + OpenSSL + SQLite
│       └── lib/python3.15/     # Standard library + lib-dynload
├── scripts/
│   ├── build.py                # Unduh, verifikasi SHA256, staging, build launcher
│   └── verify.py               # Audit statis
├── zip.py                      # Packing ZIP modul
├── LICENSE                     # GPL-3.0 lengkap
├── NOTICE                      # Atribusi & lisensi pihak ketiga
└── LICENSES/                   # MIT, PSF, Apache-2.0
```

---

## Build dari Source

### Prasyarat

- Python 3.10+ di PC (Windows/Linux/macOS).
- **Android NDK r28c** (atau NDK 27.3.13750724 yang dipakai build resmi CPython).
- Koneksi internet untuk mengunduh artefak resmi python.org.
- Ruang disk ± 5 GB untuk NDK + ekstraksi (gunakan drive dengan ruang cukup).

Build tidak memerlukan WSL. Launcher dikompilasi silang langsung dengan NDK.

### Artefak resmi dan checksum

| Artefak | URL | SHA256 |
| --- | --- | --- |
| Android AArch64 | `https://www.python.org/ftp/python/3.15.3/python-3.15.3-aarch64-linux-android.tar.gz` | `d15c5fd798d5e159754a75ac7a20af3915a6204f2afa49fbc82b49eb367dbdeb` |
| CPython source | `https://www.python.org/ftp/python/3.15.3/Python-3.15.3.tar.xz` | `56662f9aa410e0477977b21dcda5f81884e5e0083c915e7259d2f4ccde4fb1a8` |

`scripts/build.py` menolak melanjutkan jika checksum tidak cocok.

### Langkah build

```sh
git clone https://github.com/FaaRamadhann/Faa-Python.git
cd Faa-Python

# Windows (PowerShell)
python scripts/build.py --ndk D:\path\to\android-ndk-r28c --pack --verify

# Linux / macOS
python3 scripts/build.py --ndk /path/to/android-ndk-r28c --pack --verify
```

Hasil build:

```text
system/bin/python3.15
system/lib64/...
faapython-3.15.3-arm64-Magisk.zip
```

Build ulang dari awal (menghapus hasil staging lama):

```sh
python scripts/build.py --force --ndk /path/to/android-ndk --pack --verify
```

Packing ulang tanpa build:

```sh
python zip.py
```

### Kenapa ada launcher terpisah?

Paket Android resmi python.org menyediakan `libpython3.15.so` + stdlib, tetapi
tidak menyediakan executable `python3`. Launcher dibuat dari file resmi
`Programs/python.c` di dalam tarball CPython 3.15.3:

```c
#include "Python.h"

int
main(int argc, char **argv)
{
    return Py_BytesMain(argc, argv);
}
```

Kompilasi memakai NDK API 24, PIE, dan `-Wl,-z,max-page-size=16384` agar
kompatibel dengan perangkat Android 15+ yang memakai page size 16 KB.

### Build CPython penuh dari source

Jika ingin mengompilasi seluruh CPython sendiri (bukan memakai paket resmi),
ikuti dokumentasi resmi:
[CPython Android README](https://github.com/python/cpython/blob/3.15/Android/README.md).
Proses ini memerlukan Linux/macOS (atau WSL) dan Android SDK/NDK. Workflow
tersebut tidak diotomatiskan di repo ini karena modul memakai paket Android
resmi python.org.

---

## Verifikasi

Pemeriksaan statis (tanpa perangkat Android):

```sh
python scripts/verify.py
```

Pemeriksaan runtime di perangkat Android setelah reboot:

```sh
py --version
py -c "import sys; print(sys.version)"
py -c "import sysconfig; print(sysconfig.get_platform())"
py -c "import ssl, sqlite3, ctypes, bz2, lzma, zlib; print('Core modules OK')"
pip --version
```

Selain itu, pastikan:

- `py`, `py3`, `python`, `python3` dapat dijalankan dari shell non-root.
- `pip install requests` berhasil tanpa root.
- `pip uninstall requests` berhasil.
- Modul dapat di-uninstall dan setelah reboot perintah kembali ke kondisi semula.

> Pengujian runtime memerlukan perangkat/emulator Android AArch64 yang
> terhubung. Jika perangkat tidak tersedia, hasil build hanya dapat diverifikasi
> secara statis (struktur file, ELF, checksum, dan sintaks).

---

## Troubleshooting

| Masalah | Solusi |
| --- | --- |
| `python3: inaccessible or not found` | Pastikan ZIP yang dipasang adalah `faapython-3.15.3-arm64-Magisk.zip` dan modul sudah di-reboot. |
| Perintah `py`/`python` tidak ada | Cek modul aktif di aplikasi Magisk; reboot ulang. |
| `pip: command not found` | Jalankan `python3 -m ensurepip --default-pip`, lalu cek `pip --version`. |
| `pip install` gagal permission | Pastikan memakai `pip` (bukan `pip` versi Termux) dan user site `/data/local/tmp/faapythn/user` dapat ditulis. Jalankan dari shell non-root. |
| `NameResolutionError` / gagal resolve `pypi.org` | DNS atau koneksi perangkat bermasalah. pip mencoba ulang otomatis; ganti jaringan atau set DNS lalu ulangi. Bukan masalah modul. |
| Peringatan `script … is not on PATH` | Tambahkan `export PATH="/data/local/tmp/faapythn/user/bin:$PATH"`. |
| `ImportError: libssl_python.so` | Pastikan `/system/lib64/libssl_python.so` dan `libcrypto_python.so` ada; install ulang modul. |
| Arsitektur tidak didukung | Modul hanya untuk arm64-v8a. Perangkat x86_64 perlu build ulang. |
| Konflik dengan modul Python lain | Uninstall modul Python lain, reboot, lalu install ulang Faa Python3. |

---

## Lisensi

Proyek ini dilisensikan di bawah **GNU General Public License v3.0 (GPL-3.0)**.
Teks lengkap ada di [LICENSE](LICENSE).

Proyek ini merupakan fork independen dari
[Magisk-Python](https://github.com/FaaRamadhann/Magisk-Python) (MIT,
© 2026 Faa Ramadhan). Notice MIT asli dipertahankan di
`LICENSES/MIT-Magisk-Python.txt`. Komponen pihak ketiga dan atribusinya
dijelaskan di [NOTICE](NOTICE).

## Kredit

- [CPython](https://github.com/python/cpython) — Python Software Foundation.
- [python.org Android builds](https://www.python.org/downloads/android/) — paket resmi AArch64.
- [Py2Droid](https://github.com/Mrakorez/py2droid) — proyek awal build Python Android (MIT).
- [Magisk](https://github.com/topjohnwu/Magisk), [KernelSU](https://github.com/tiann/KernelSU), [APatch](https://github.com/apatch/apatch).
- [OpenSSL](https://www.openssl.org/) dan [SQLite](https://www.sqlite.org/).

---

**Repository:** https://github.com/FaaRamadhann/Faa-Python
**Dokumentasi stabil:** https://faapython.vercel.app (ID) · https://faapython.vercel.app/en (EN)
**Dokumentasi pre-release:** https://faapython.vercel.app/pre (ID) · https://faapython.vercel.app/pre/en (EN)
