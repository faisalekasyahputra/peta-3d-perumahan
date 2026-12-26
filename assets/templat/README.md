# Tur 3D Perumahan Contoh

Halaman statis three.js r187, tanpa server aplikasi dan tanpa CDN. Aturan isi, koordinat dan format aset ada di `KONTRAK.md`; permintaan dan temuan ada di `RENCANA.md`.

## Peta folder
| Folder | Isi |
|---|---|
| `web/` | Sumber halaman. `app.js` menyambung modul, `modul/` satu berkas per urusan, `data/` isi yang sering berubah, `aset/` model dan tekstur, `vendor/` three.js |
| `blender/` | Pembuat model, peta cahaya, tekstur dan tata letak |
| `alat/` | `periksa.mjs` (data) dan `uji-dist.mjs` (hasil build di Chrome) |
| `sumber/`, `catatan/`, `bukti/` | Acuan, catatan teknis, potret uji |
| `dist/`, `dist-perumahan-contoh-tur.zip` | Hasil build, jangan diedit |

## Perintah
```
python server.py                 # lihat web/ di http://localhost:5270
python server.py 5280 --dist     # lihat hasil build
python server.py 5280 --lan      # cetak juga alamat Wi-Fi untuk ponsel
node alat/periksa.mjs            # periksa data (tambah --uji untuk menguji pemeriksanya)
node alat/tabrak.mjs             # benda yang saling menembus dan lalu lintas (--cari: titik parkir yang muat)
node uji-fungsi.mjs laptop|hp    # semua mode, style, tokoh dan tombol
node build.mjs                   # periksa, lalu dist/ dan ZIP
node alat/uji-dist.mjs           # dist/ di akar, subfolder dan ukuran ponsel
bash blender/gpu.sh -b -P blender/azalea.py -- [arg]   # ekspor Blender, selalu lewat antrean ini
```
- `--lan` membuka halaman bagi semua perangkat di jaringan itu. Pakai di Wi-Fi yang dipercaya, tutup dengan Ctrl+C. Bila Windows Firewall bertanya, izinkan jaringan pribadi saja.
- Build memakai esbuild dari cache npm lokal dan tidak mengunduh apa pun.
- `node build.mjs --paksa` membangun walau periksa gagal. ZIP-nya bernama `DRAF` dan tidak untuk diunggah.
- Kode memanggil berkas lewat `alamat('azalea.glb')` atau `alamat('data/spek.json')` dari `web/modul/alamat.js`. Selama masih ada alamat langsung seperti `'./aset/...'`, build memakai nama asli tanpa cache panjang dan menyebut barisnya.

## Kendali pengunjung
W A S D atau panah berjalan, Shift berlari, V ganti sudut kamera, G kamera ikut arah jalan, F melambai, Spasi melompat, E naik atau turun kendaraan, M peta besar, 1 sampai 4 cara melihat. Di ponsel: tongkat kiri, tombol kanan, ketuk jalan atau peta untuk ke sana. Tokoh diatur di `web/modul/tokoh.js`; potretnya dibuat `node alat/potret-tokoh.mjs`.

Kendaraan: dekati mobil, motor, atau sepeda, lalu tombol hijau (Naik atau Rebut) atau E. W gas, S rem dan mundur, A dan D belok. Yang parkir maupun yang sedang lewat bisa dipakai; pemilik yang motornya direbut turun, mengejar sebentar, lalu melambai. Yang ditinggal kembali sendiri ke asalnya begitu pengunjung lebih dari 40 m. Tokoh anak hanya bisa naik sepeda. Laju, setir, dan jarak kamera per jenis ada di `SPEK`, baris awal `web/modul/kemudi.js`.

Ki Bayu: B berubah atau kembali, T terbang atau mendarat, W A S D arah, Spasi (atau E) naik, Q turun, R Hempas lalu R lagi Pulihkan. Di ponsel semua lewat tombol. Hempas mengangkat rumah, pohon, dan kendaraan dalam jarak 95 m secara utuh; Pulihkan mengembalikan semuanya persis ke tempat semula. Mushola, gerbang berlogo, dan warga sengaja tidak ikut. Kostum dan angin ada di `web/modul/bayu.js`; jarak, laju, dan lamanya di baris awalnya.

Pindah tempat (panah, daftar, menu, peta) memakai adegan jatuh dari langit di `web/modul/jatuh.js`; lamanya diatur empat angka di baris awalnya, ketukan atau tombol apa saja melewatinya. Tautan media sosial: `kontak.sosial` di `web/data/tur.json`.
Tombol pengunjung hanya ikon; nama ada di `aria-label` dan modal Cara main (tombol tanda tanya atau I, isinya `petunjuk` di `web/modul/hud.js`). Layar penuh lewat tombol bingkai; iPhone tidak mendukungnya, jadi modal menjelaskan Tambah ke Layar Utama. Susunan HP ada di satu blok akhir `web/gaya.css`: tiap tombol punya slot (`--x`, `--y`, `--u`) di sekitar tombol utama. Tombol aksi bekerja per jari, jadi tongkat, usapan, dan tombol bisa bersamaan. Di HP kamera ikut arah jalan secara bawaan.
Uji: `node uji-fungsi.mjs laptop`, `kecil` (375x812), `datar` (812x375) atau `hp` (390x844), termasuk pemeriksaan tombol bertumpuk di semua mode.

## Video
`node video.mjs [lanskap|potret] [shot ...]`. Jalur kamera ada di `web/data/tur.json` bagian `jalur`. Jalankan saat laptop tidak dipakai adegan 3D lain.

Video promo bercerita (51 detik, 1080x1920 dan 1080x1350, bersuara): `python promo/suara.py`, lalu draf cepat `node promo/rekam.mjs cerita --ringan` (sekitar 1,5 menit, hasil `bukti/video/kerja/promo-cerita-draf.mp4`), sesudah disetujui `node promo/rekam.mjs cerita` dan `node promo/rekam.mjs feed`. Potret saja: `--cuplik=9.6,13.8,24` (detik video). Urutan: terjun, mendarat di hutan, alat berat meratakan tanah, garis, pondasi dan rumah sambil paving dipasang, benih ditabur dan taman tumbuh, kawasan, gerbang, anak pulang, isi rumah, keluarga, ajakan. Header dan kaki resmi hanya di 10 detik terakhir. Berkas: `promo/adegan.js` (bidikan, teks, kamera), `promo/lahan.js` (hutan, tanah, buldoser, ekskavator, paving, taman), `promo/efek.js`, `promo/bunyi.py` (bunyi benda, ditulis dengan bantuan model codex lewat 9router), `promo/suara.py` (musik dan campuran).
Trailer gameplay (dua perangkat, lalu terungkap dimainkan warga di kamarnya): `promo/trailer/`, urutan perintahnya di `references/video.md` milik skill.
Teks video: isi di `TEKS` (`promo/adegan.js`, `*kata tebal*`), gaya di `CSS` (`promo/rekam.mjs`). Satu label kecil Montserrat di bawah; tidak ada judul besar atau huruf hias.
Narator: naskah dan waktu mulai di `promo/narasi.py`, take terpilih di `promo/narasi/NN.wav`, dicampur `promo/suara.py` (musik menunduk selama bicara; `--tanpa-narasi` untuk versi musik saja). Ganti kalimat: buat take baru, lewatkan Seed-VC, cek transkrip nama "Perumahan Contoh", lalu jalankan `suara.py`.

## Mengunggah
Jalankan `node build.mjs` sampai lolos, lalu `node alat/uji-dist.mjs`.

**Cloudflare Pages**: Workers & Pages, buat proyek Pages dengan unggah langsung, lalu seret folder `dist/`. `_headers` mengatur cache dan berlaku bila tur berada di akar situs. Batas satu berkas 25 MiB.

**Hostinger**: hPanel, File Manager, buka `public_html` (atau subfolder, misalnya `public_html/tur`), unggah ZIP, lalu Extract di folder itu. Cadangkan `.htaccess` lama lebih dulu bila folder sudah berisi situs. Tampilkan berkas tersembunyi dan pastikan `.htaccess` ikut. Saat memperbarui, unggah `index.html` paling akhir.

## Menambah atau mengganti
Setiap langkah ditutup dengan `node alat/periksa.mjs` dan melihat hasilnya di peramban.

**Template interior**
1. Buat perabot di Blender memakai `blender/interior_alat.py`, dengan titik nol rumah yang sama. Ekspor ke `web/aset/<aset>.glb`, tanpa dinding (dinding ada di `cangkang`).
2. Tambahkan ke `template` di `web/data/interior.json`: `{ "id": "keluarga", "nama": "Keluarga muda", "aset": "<aset>", "halang": [[x0, y0, x1, y1]] }`. `halang` adalah kotak perabot yang tidak bisa dilewati, dalam meter.
3. Material baru didaftarkan di `web/aset/material.json`, atau `interior-material.json` untuk berkas `interior-*.glb`.

**Tipe rumah**
1. Buat `blender/<tipe>.py` meniru `azalea.py`, hasilkan `<tipe>.glb` serta `<tipe>-L0.webp` dan `<tipe>-L1.webp`.
2. Daftarkan ukuran tapak di tiga tempat: `UK` di `blender/tata.py`, `UKURAN` di `web/modul/kawasan.js`, `TAPAK` di `alat/periksa.mjs`.
3. Tambahkan pemanggilan `aset('<tipe>', per('<tipe>'), ...)` di `web/modul/kawasan.js`, lalu pakai tipenya di `blender/tata.py`.
4. Untuk bedah spek, buat `struktur-<tipe>.glb` dan isi `web/data/spek.json`: `{ "rumah": "<tipe>", "lapisan": [{ "id", "nama", "isi", "sumber" }] }`. `id` sama dengan nama node di GLB.

**Gerbang**: ubah fungsi gerbang di `blender/sarana.py`, lalu `bash blender/gpu.sh -b -P blender/sarana.py -- gerbang`. Model lain bisa dipakai selama bernama `web/aset/gerbang.glb` (dan `gerbang-L0.webp`), titik nol di tengah mulut jalan utama, node `L0` dan `L1`.

**Siteplan**: ubah deret, jalan atau taman di `blender/tata.py`, lalu `python blender/tata.py`. Jangan mengedit `web/aset/tata.json` langsung karena akan tertimpa. Lihat `bukti/tata.png`; pemeriksa menolak nomor ganda dan kavling yang bertumpuk lebih dari 5 cm.
