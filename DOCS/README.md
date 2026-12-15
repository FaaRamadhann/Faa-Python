# Dokumentasi Faa Python3

Situs dokumentasi statis untuk modul **Faa Python3 3.15.3** (stabil) dan
**Faa Pre Python3 3.16.0a2** (pre-release). Tidak ada proses build: HTML, CSS,
dan JavaScript dikirim apa adanya ke Vercel.

**Produksi:** https://faapython.vercel.app

## Struktur

```text
DOCS/
├── index.html          # Dokumentasi stabil (ID)
├── en/
│   └── index.html      # Stable documentation (EN)
├── pre/
│   ├── index.html      # Dokumentasi pre-release (ID)
│   └── en/
│       └── index.html  # Pre-release documentation (EN)
├── 404.html            # Halaman error
├── favicon.svg
├── robots.txt
├── sitemap.xml
├── vercel.json         # cleanUrls, cache, header keamanan
├── README.md
└── assets/
    ├── styles.css
    └── app.js
```

Dokumentasi tersedia dalam dua bahasa dan dua jalur rilis:

- **Stabil ID** — `https://faapython.vercel.app/`
- **Stabil EN** — `https://faapython.vercel.app/en`
- **Pre-release ID** — `https://faapython.vercel.app/pre`
- **Pre-release EN** — `https://faapython.vercel.app/pre/en`

Language switcher ada di header setiap halaman. Setiap halaman memakai aset dan
struktur yang sama; satu halaman penuh per bahasa agar SEO dan `hreflang` bekerja
dengan benar. Saat mengubah konten stabil, perbarui `index.html` dan
`en/index.html`; saat mengubah konten pre-release, perbarui `pre/index.html` dan
`pre/en/index.html`.

Karena `/assets/*` di-cache `immutable`, tautan CSS/JS memakai query
`?v=YYYYMMDD`. Naikkan nilai tersebut setiap kali `styles.css` atau `app.js`
berubah agar browser mengambil versi baru.

## Deploy ke Vercel

### Lewat dashboard

1. Buka [vercel.com/new](https://vercel.com/new) lalu import repo
   `FaaRamadhann/Faa-Python`.
2. Pada **Root Directory**, pilih **`DOCS`**.
3. **Framework Preset:** `Other`.
4. **Build Command:** kosongkan.
5. **Output Directory:** `.` (default).
6. Deploy.

Domain `faapython.vercel.app` mengikuti **nama project**. Agar URL tepat seperti
yang diinginkan, beri nama project `faapython` saat import. Jika nama project
berbeda, buka **Settings → Domains** lalu tambahkan `faapython.vercel.app`
(domain ini hanya bisa dipakai satu project).

### Lewat Vercel CLI

```sh
cd DOCS
npx vercel          # preview
npx vercel --prod   # produksi
```

Saat diminta nama project, isi `faapython`.

## Mengedit konten

- Konten utama ada di `DOCS/index.html`. Setiap bagian memakai
  `<section id="...">` dan judul `<h2>`; sidebar serta tautan anchor mengikuti id
  tersebut.
- Untuk menambah bagian baru: tambahkan `<section id="nama-bagian">` di dalam
  `<main class="prose">`, lalu tambahkan `<li><a href="#nama-bagian">` pada grup
  navigasi di sidebar.
- Gaya visual ada di `assets/styles.css`; perilaku pencarian, copy code,
  scrollspy, dan navigasi mobile ada di `assets/app.js`.
- Setelah mengubah dokumentasi, cukup commit dan push. Vercel akan melakukan
  deploy otomatis jika integrasi Git aktif.

## Catatan

- Situs ini hanya dokumentasi. ZIP modul diunduh dari
  [GitHub Releases](https://github.com/FaaRamadhann/Faa-Python/releases).
- Halaman `/pre` merujuk aset `faaprpythn-3.16.0a2-arm64-Magisk.zip` dari
  release `v3.16.0a2`. Perbarui tautan dan SHA256 di kedua halaman pre-release
  jika artefak berubah.
- Jangan menambahkan dependency CDN. Seluruh aset disajikan dari domain sendiri
  agar dokumentasi tetap cepat dan tidak bergantung pada layanan pihak ketiga.
