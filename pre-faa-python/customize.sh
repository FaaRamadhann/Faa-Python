# shellcheck shell=busybox
# Faa Pre Python3 - customize.sh
# Instalasi standar: Magisk meng-unzip semua file langsung ke dalam modul.
# Seluruh isi folder system/ di-mount ke /system (bisa diakses non-root):
#   - system/bin/python3.16      -> /system/bin/python3.16 (interpreter asli)
#   - system/bin/python*         -> /system/bin (wrapper python/py/py3/pip)
#   - system/lib64/              -> /system/lib64 (libpython3.16.so + stdlib)

ui_print " "
ui_print "   =========================================="
ui_print "      Faa Pre Python3"
ui_print "      CPython 3.16.0a2 (pre-release) untuk Android"
ui_print "      oleh Faa Ramadhan"
ui_print "   =========================================="
ui_print " "

MODULE_ID=faaprpythn
PYTHON="$MODPATH/system/bin/python3.16"
PYHOME="$MODPATH/system/lib64"
PYDYN="$PYHOME/lib/python3.16/lib-dynload"
USERBASE=/data/local/tmp/faaprpythn/user

if [ ! -f "$PYTHON" ]; then
    abort "! Biner python3.16 tidak ditemukan di dalam paket modul."
fi

# Deteksi modul Python lain yang juga menaruh python/pip di /system/bin.
# Modul stabil faapythn (3.15.3) dan pre-release faaprpythn (3.16.0a2) tidak
# boleh aktif bersamaan karena menyediakan nama perintah yang sama.
CONFLICTS=""
for dir in /data/adb/modules/*; do
    [ -d "$dir" ] || continue
    mid=${dir##*/}
    [ "$mid" = "$MODULE_ID" ] && continue
    [ -e "$dir/remove" ] && continue
    [ -e "$dir/disable" ] && continue
    if [ -e "$dir/system/bin/python3" ] || [ -e "$dir/system/bin/python" ]; then
        CONFLICTS="$CONFLICTS $mid"
    fi
done
if [ -n "$CONFLICTS" ]; then
    ui_print "! Modul Python lain terdeteksi:$CONFLICTS"
    ui_print "! Modul stabil dan pre-release tidak boleh aktif bersamaan."
    ui_print "! Uninstall modul tersebut, reboot, lalu install ulang modul ini."
    abort "! Konflik perintah python/pip di /system/bin."
fi

# Izin dasar: direktori 0755 agar bisa ditelusuri, file 0644.
ui_print "- Mengatur izin (permission)..."
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm_recursive "$MODPATH/system/bin" 0 0 0755 0755
set_perm_recursive "$MODPATH/system/lib64" 0 0 0755 0644

# Binary interpreter & tooling agar executable.
set_perm "$PYTHON" 0 0 0755
set_perm "$MODPATH/system/bin/python3.16-config" 0 0 0755
set_perm "$MODPATH/system/bin/python3-config"    0 0 0755
set_perm "$MODPATH/system/bin/pydoc3.16"         0 0 0755
set_perm "$MODPATH/system/bin/pydoc3"            0 0 0755

# Label SELinux 'shell_exec' agar interpreter & wrapper bisa di-exec (dan
# ditransisi) dari shell non-root. Label ini dipertahankan oleh Magisk saat
# bind-mount ke /system (file system /system/bin asli juga berlabel shell_exec).
chcon -R u:object_r:shell_exec:s0 "$MODPATH/system/bin" 2>/dev/null || true

# Pastikan PIP tidak memprotes karena berjalan sebagai root.
export PIP_ROOT_USER_ACTION=ignore

ui_print "- Memeriksa interpreter Python 3.16.0a2..."
if ! PYTHONHOME="$PYHOME" \
     LD_LIBRARY_PATH="$PYDYN:$PYHOME" \
     "$PYTHON" -c 'import sys; assert sys.version_info[:3] == (3, 16, 0), sys.version; print(sys.version)' ; then
    abort "! Interpreter Python 3.16.0a2 gagal dijalankan."
fi

# Pasang pip lewat ensurepip (binary resmi dibangun dengan --without-ensurepip).
ui_print "- Memasang pip (ensurepip)..."
if ! PYTHONHOME="$PYHOME" \
     LD_LIBRARY_PATH="$PYDYN:$PYHOME" \
     "$PYTHON" -m ensurepip --default-pip ; then
    ui_print "- Peringatan: pemasangan pip gagal."
    ui_print "  Coba ulang setelah reboot: python3 -m ensurepip --default-pip"
fi

# Siapkan user site yang bisa ditulis shell non-root, sehingga
# `pip install <paket>` bekerja tanpa `su`.
ui_print "- Menyiapkan user site: $USERBASE"
mkdir -p "$USERBASE/lib/python3.16/site-packages" 2>/dev/null || true
chown -R 2000:2000 /data/local/tmp/faaprpythn 2>/dev/null || true
chmod -R 0777 /data/local/tmp/faaprpythn 2>/dev/null || true

# ensurepip membuat file baru; pastikan izin akhir tetap benar.
set_perm_recursive "$MODPATH/system/lib64" 0 0 0755 0644

ui_print " "
ui_print "   Instalasi selesai."
ui_print "   Reboot, lalu ketik: py, py3, python, atau python3"
ui_print "   pip / pip3 juga tersedia tanpa su."
ui_print "   Ini build pre-release: jangan dipasang bersama Faa Python3 stabil."
ui_print " "
