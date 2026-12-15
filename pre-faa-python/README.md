# Faa Pre Python3

**Pre-release** modul Magisk / KernelSU / APatch untuk **CPython 3.16.0a2**
di Android ARM64. Ini jalur uji coba, bukan rilis stabil.

> [!WARNING]
> Ini build **alpha** dari CPython 3.16.0a2. Perilaku, ABI extension, dan
> standard library masih dapat berubah sebelum 3.16.0 final.
>
> **Jangan pasang bersamaan dengan Faa Python3 stabil (3.15.3).** Keduanya
> menyediakan perintah `python`, `py`, `py3`, `python3`, dan `pip` di
> `/system/bin`. Installer akan mendeteksi modul Python lain yang aktif dan
> membatalkan pemasangan. Uninstall modul lama, reboot, lalu pasang modul ini.

## Tentang proyek ini

Faa Pre Python3 berada di branch **`Faa-Pre-Python`** dan folder
**`pre-faa-python/`**. Modul stabil 3.15.3 tetap berada di branch `main` pada
root repository dan tidak digabung dengan jalur pre-release.

| Item | Nilai |
| --- | --- |
| Module ID | `faaprpythn` |
| Nama modul | Faa Pre Python3 |
| CPython | 3.16.0a2 (pre-release) |
| versionCode | 31600 |
| Arsitektur | arm64-v8a |
| User site | `/data/local/tmp/faaprpythn/user` |
| ZIP | `faaprpythn-3.16.0a2-arm64-Magisk.zip` |

Biner berasal dari paket Android resmi python.org:

```text
https://www.python.org/ftp/python/3.16.0/python-3.16.0a2-aarch64-linux-android.tar.gz
```

Paket resmi tersebut berbentuk *embeddable prefix* dan tidak menyertakan
executable CLI. Launcher `python3.16` dibangun dari `Programs/python.c` milik
CPython 3.16.0a2 dengan Android NDK, lalu ditautkan ke `libpython3.16.so` resmi.

## Fitur

- **CPython 3.16.0a2** untuk Android AArch64 (arm64-v8a).
- Perintah langsung dari shell biasa: **`py`**, **`py3`**, **`python`**, **`python3`**.
- **`pip` / `pip3`** dipasang saat instalasi melalui `ensurepip` (pip 26.3).
- `pip install` bekerja **tanpa root** melalui user site terpisah di
  `/data/local/tmp/faaprpythn/user`.
- Standard library lengkap untuk kebutuhan umum: `ssl`, `sqlite3`, `ctypes`,
  `bz2`, `lzma`, `zlib`, `zstd`, `hashlib`, `asyncio`, `venv`, dan lainnya.
- Header Python + OpenSSL disertakan, sehingga `python3-config` berfungsi.
- Layout Magisk standar: isi `system/` di-mount ke `/system`.
- **Deteksi konflik**: installer memindai `/data/adb/modules/*` dan berhenti
  jika ada modul Python lain yang menyediakan `python`/`python3`.
- Launcher PIE dengan page alignment 16 KB untuk Android 15+.
- Checksum SHA256 artefak resmi diverifikasi otomatis oleh `scripts/build.py`.

## Persyaratan

| Komponen | Kebutuhan |
| --- | --- |
| Android | 8.0+ (disarankan), minimum API 24 |
| Arsitektur | **ARM64 / arm64-v8a** |
| Root manager | Magisk, KernelSU, atau APatch |
| Ruang penyimpanan | ± 60 MB untuk modul terpasang |
| PC (opsional, untuk build) | Python 3.10+, Android NDK r28c (atau NDK 27.3) |

> Modul ini hanya untuk arm64. Perangkat `x86_64` memerlukan build ulang dengan
> paket Android x86_64 dan launcher yang sesuai.

## Instalasi

1. Uninstall modul Python lain (termasuk Faa Python3 stabil), lalu reboot.
2. Unduh `faaprpythn-3.16.0a2-arm64-Magisk.zip` dari halaman
   [Releases](https://github.com/FaaRamadhann/Faa-Python/releases).
3. Buka **Magisk** / **KernelSU** / **APatch** → **Modules** →
   **Install from storage**.
4. Pilih ZIP, tunggu sampai selesai, lalu **reboot**.
5. Cek instalasi:

```sh
py --version
py3 --version
python --version
python3 --version
pip --version
```

Semua perintah harus menampilkan **Python 3.16.0a2**.

## Deteksi konflik

Saat instalasi, `customize.sh` memeriksa:

```text
/data/adb/modules/<id>/system/bin/python3
/data/adb/modules/<id>/system/bin/python
```

Modul dengan flag `disable` atau `remove` dilewati. Jika ada modul Python lain
yang aktif, instalasi dibatalkan dengan pesan yang menyebut ID modul tersebut.
Ini mencegah wrapper `python`/`pip` saling menimpa dan memastikan versi yang
aktif sesuai dengan modul yang dipasang.

Modul stabil juga memiliki pemeriksaan pasangan: memasang 3.15.3 saat
`faaprpythn` aktif akan ditolak sampai pre-release di-uninstall dan perangkat
di-reboot.

## Penggunaan

```sh
py --version
py -c "print('Halo dari Faa Pre Python3')"
py script.py
python3
```

Alias yang tersedia:

| Perintah | Fungsi |
| --- | --- |
| `py`, `py3`, `python` | Alias ke `python3` |
| `python3` | Wrapper environment, mengeksekusi `python3.16` |
| `python3.16` | Binary interpreter asli |
| `pip`, `pip3` | pip dengan default user site |
| `pydoc3`, `pydoc3.16` | Dokumentasi Python |
| `python3-config`, `python3.16-config` | Informasi compile/link |

Wrapper `python3` menjalankan:

```sh
PYTHONHOME=/system/lib64
LD_LIBRARY_PATH=/system/lib64/lib/python3.16/lib-dynload:/system/lib64
PYTHONUSERBASE=/data/local/tmp/faaprpythn/user
exec /system/bin/python3.16 "$@"
```

## pip

```sh
pip --version
pip install requests
pip list
pip uninstall requests
```

Default `PIP_USER=1` dan `PYTHONUSERBASE=/data/local/tmp/faaprpythn/user`.
Folder `/system` di-mount read-only, sehingga pemasangan global ke
`site-packages` modul tidak didukung. Console script masuk ke
`/data/local/tmp/faaprpythn/user/bin`:

```sh
export PATH="/data/local/tmp/faaprpythn/user/bin:$PATH"
```

Jalankan pip dari shell non-root. Jika terlanjur memakai shell root, perbaiki
kepemilikan file dengan:

```sh
chown -R 2000:2000 /data/local/tmp/faaprpythn
```

## Lokasi file penting

| Path | Keterangan |
| --- | --- |
| `/system/bin/python3.16` | Binary interpreter CPython 3.16.0a2 (AArch64, PIE) |
| `/system/bin/python3` | Wrapper environment |
| `/system/bin/{python,py,py3}` | Alias ke `python3` |
| `/system/bin/{pip,pip3}` | pip dengan user site pre-release |
| `/system/bin/pydoc3.16` | Dokumentasi Python |
| `/system/bin/python3.16-config` | Info compile/link |
| `/system/lib64/libpython3.16.so` | Shared library CPython |
| `/system/lib64/lib/python3.16/` | Standard library |
| `/system/lib64/lib/python3.16/lib-dynload/` | Extension module |
| `/system/lib64/include/python3.16/` | Header Python |
| `/data/local/tmp/faaprpythn/user/` | User site pip |

## Build dari source

Prasyarat: Python 3.10+ dan Android NDK r28c (atau NDK 27.3.13750724).

```sh
git clone -b Faa-Pre-Python https://github.com/FaaRamadhann/Faa-Python.git
cd Faa-Python/pre-faa-python

python scripts/build.py --ndk D:\path\to\android-ndk-r28c --pack --verify
```

Di Linux/macOS:

```sh
python3 scripts/build.py --ndk /path/to/android-ndk-r28c --pack --verify
```

Build ulang dari awal, atau packing ulang tanpa build:

```sh
python scripts/build.py --force --ndk /path/to/android-ndk --pack --verify
python zip.py
```

### Artefak resmi

| Artefak | URL | SHA256 |
| --- | --- | --- |
| Android AArch64 | `https://www.python.org/ftp/python/3.16.0/python-3.16.0a2-aarch64-linux-android.tar.gz` | `0fc42a613faf26d92de651dc8e963be10a65ff9c3ae81f64bab91a1069b90848` |
| CPython source | `https://www.python.org/ftp/python/3.16.0/Python-3.16.0a2.tar.xz` | `5fb6a0b8b7a70af2ee1386edcfb832e9636a5331b2bf0376a06cac33c43aa0d0` |

`scripts/build.py` menolak melanjutkan jika checksum tidak cocok.

## Verifikasi

```sh
python scripts/verify.py
```

Pemeriksaan statis mencakup metadata, kelengkapan file, checksum artefak,
sintaks shell/Python, header ELF AArch64, isi ZIP, dan deteksi konflik.

Pemeriksaan runtime setelah reboot:

```sh
py --version
py -c "import sys; print(sys.version)"
py -c "import sysconfig; print(sysconfig.get_platform())"
py -c "import ssl, sqlite3, ctypes, bz2, lzma, zlib, compression.zstd; print('Core modules OK')"
pip --version
```

> Pengujian runtime memerlukan perangkat/emulator Android AArch64. Tanpa
> perangkat, hasil build hanya dapat diverifikasi secara statis.

## Troubleshooting

| Masalah | Solusi |
| --- | --- |
| Instalasi berhenti karena konflik | Uninstall modul Python yang disebut installer, reboot, lalu install ulang. |
| `python3: inaccessible or not found` | Pastikan ZIP pre-release yang dipasang dan modul sudah di-reboot. |
| `pip: command not found` | Jalankan `python3 -m ensurepip --default-pip`. |
| `pip install` gagal permission | Gunakan shell non-root dan pastikan `/data/local/tmp/faaprpythn` dapat ditulis. |
| Peringatan script tidak ada di `PATH` | Tambahkan `/data/local/tmp/faaprpythn/user/bin` ke `PATH`. |
| `ImportError: libssl_python.so` | Pastikan `libssl_python.so` dan `libcrypto_python.so` ada di `/system/lib64`; install ulang modul. |
| Extension pihak ketiga gagal dimuat | 3.16 masih alpha; paket wheel yang menyertakan binary untuk 3.16 belum tentu tersedia. Gunakan pure-Python atau build ulang extension. |

## Lisensi

GPL-3.0. Teks lengkap di [LICENSE](LICENSE). Atribusi proyek asal dan komponen
pihak ketiga ada di [NOTICE](NOTICE) dan folder `LICENSES/`.

## Tautan

- Dokumentasi stabil: <https://faapython.vercel.app/>
- Dokumentasi pre-release: <https://faapython.vercel.app/pre>
- Repository: <https://github.com/FaaRamadhann/Faa-Python>
- Branch pre-release: <https://github.com/FaaRamadhann/Faa-Python/tree/Faa-Pre-Python>
- Releases: <https://github.com/FaaRamadhann/Faa-Python/releases>

**Build pre-release. Gunakan dengan risiko sendiri.**
