# Bahan yang diperlukan

Cari dulu di folder pengguna, termasuk folder tahun-tahun lama, Google Drive lokal, PSD dan PDF. Tandai: ketemu, ada tapi lama, tidak ada.

| Bahan | Wajib | Dipakai untuk | Bila tidak ada |
|---|---|---|---|
| Siteplan PDF **vektor** | sangat membantu | skala meter, bentuk lahan, lebar jalan | ukur dari satu kavling yang luasnya diketahui, catat sebagai perkiraan |
| Siteplan terbaru bernomor blok | ya | susunan deret, nomor kavling, taman | tanya |
| Render atau foto tampak depan tiap tipe, versi terbaru | ya | bentuk dan bahan rumah | tanya |
| Denah tiap tipe berukuran | ya | tapak, interior | perkirakan dari luas, catat |
| Render atau foto **gerbang** dan pos/kantor pemasaran | ya | pintu masuk, adegan pertama | tanya, jangan mengarang |
| Render kawasan dari atas | membantu | letak kantor, taman, tempat ibadah | pakai siteplan |
| Tempat ibadah, taman, lampu, pagar | membantu | sarana | buat usulan sederhana, catat sebagai usulan |
| Brosur spesifikasi terbaru | ya untuk bedah spek | isi `spek.json` | matikan bedah spek |
| Logo resmi PNG/SVG, warna brand | ya | UI, papan nama | tanya |
| Kontak WhatsApp | ya | tombol hubungi | tanya |
| Koordinat atau tautan peta | membantu | jalan dan bangunan sekitar dari OpenStreetMap | lewati `sekitar.json` |
| Aturan isi (harga, status unit, label) | ya | teks layar | bawaan: tanpa harga dan tanpa status unit |

Alat di komputer: Blender 4.5 + GPU NVIDIA, Node + Playwright global + Chrome, gltf-transform global, esbuild di cache npm, ffmpeg, Python dengan Pillow, numpy, opencv. Tidak perlu layanan berbayar.

Data OpenStreetMap diunduh sekali atas izin pengguna, disimpan lokal, diberi teks "© OpenStreetMap contributors".
