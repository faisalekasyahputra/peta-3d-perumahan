# Peta 3D Perumahan

Skill untuk agen AI: siteplan, foto, dan render sebuah perumahan menjadi **tur 3D di web yang bisa dimainkan**, plus **video promo bersuara** dari dunia yang sama. Jalan di ponsel dan desktop.

![Rumah-rumah terangkat dan melayang saat Hempas](gambar/hempas.jpg)

## Yang bisa dilakukan pengunjung

- jalan, lari, melompat, atau menaiki mobil, motor, dan sepeda;
- kelilingi rumah, lihat dari drone, atau masuk ke dalam dengan tiga pilihan perabot;
- buka rumah lapis demi lapis, dari pondasi sampai atap;
- pindah tempat dengan terjun dari langit;
- berubah jadi Ki Bayu, terbang, mengangkat seisi kampung, lalu memulihkannya persis seperti semula.

| Berubah jadi Ki Bayu | Rumah terurai |
|---|---|
| ![Tokoh berjubah hijau di jalan paving](gambar/berubah.jpg) | ![Lapisan rumah terurai dari pondasi sampai atap](gambar/bedah.jpg) |

## Di ponsel seperti game

Tongkat di kiri, satu tombol utama dikelilingi tombol aksi di kanan, peta mini di atas. Beberapa jari bisa dipakai bersamaan, kamera mengikuti arah jalan, ada layar penuh, dan tombol tanda tanya membuka cara main.

![Tampilan ponsel mendatar: tongkat, tombol aksi melingkar, dan peta mini](gambar/ponsel.jpg)

## Video dari dunia yang sama

Direkam bingkai demi bingkai dari halaman web, dengan blur gerak sungguhan. Musik dan efek suaranya disintesis dari kode. Caranya ada di [references/video.md](references/video.md).

![Cuplikan video: mendarat di hutan, lahan diratakan, rumah dibangun, taman tumbuh, anak berlari pulang](gambar/video.jpg)

## Trailer gameplay

Program memainkan turnya di laptop dan ponsel dengan tombol dan sentuhan sungguhan, lalu merekamnya bingkai demi bingkai. Penutupnya: yang bermain ternyata warga di dalam rumah 3D itu sendiri. Kamera mundur, atapnya berubah jadi garis, lalu naik sampai menembus awan.

![Penutup trailer: orang bekerja di kamar, atap menjadi garis, atap menutup, perumahan dari atas](gambar/trailer.jpg)

Hasilnya tiga: feed 4:5, story 9:16, dan gameplay saja 16:9, ditambah cover untuk Reel. Minta ke agen:

```text
Buat trailer gameplay dari tur ini untuk feed dan story.
```

Urutan perintah dan jebakannya ada di [references/video.md](references/video.md), bagian Trailer gameplay.

## Pasang

Dibuat dan dicoba di Windows 11 dengan GPU NVIDIA. Di Mac atau Linux belum dicoba; jalur Blender di `blender/gpu.sh` dan huruf di `scripts/mulai.py` perlu disesuaikan.

| Alat | Untuk | Unduh |
|---|---|---|
| Node.js 22 ke atas | uji, build, rekam video | [nodejs.org](https://nodejs.org/en/download) |
| Python 3.10 ke atas | semuanya | [python.org](https://www.python.org/downloads/), lalu `python -m pip install numpy pillow opencv-python scipy` |
| Chrome dan Playwright | uji dan rekam video | [google.com/chrome](https://www.google.com/chrome/), lalu `npm i -g playwright` |
| Git (dengan Git Bash) | mengunduh skill, menjalankan antrean Blender | [git-scm.com](https://git-scm.com/downloads) |
| Blender 4.5 LTS | membuat rumah dan gerbangmu sendiri | [blender.org](https://www.blender.org/releases/4-5/) |
| esbuild | build | `npx esbuild --version` sekali saja |
| gltf-transform | mengecilkan model | `npm i -g @gltf-transform/cli` |
| ffmpeg | video | [ffmpeg.org](https://ffmpeg.org/download.html) |

Untuk Claude Code (Codex: ganti `.claude` dengan `.codex`):

```bash
git clone https://github.com/faisalekasyahputra/peta-3d-perumahan "$HOME/.claude/skills/peta-3d-perumahan"
```

## Pakai

Buka sesi baru, lalu tulis:

```text
Buat peta 3D interaktif perumahan [NAMA]. Bahan di [FOLDER]. Tipe rumah: [A, B]. Kontak: [NAMA, WA].
```

Agen mencari sendiri siteplan, denah, dan fotonya di folder itu, menanyakan sekali saja yang benar-benar tidak ada, lalu menunjukkan gambar di setiap tahap.

Mau melihat contohnya dulu, tanpa agen?

```bash
python "$HOME/.claude/skills/peta-3d-perumahan/scripts/mulai.py" Coba-3D "Perumahan Coba"
cd Coba-3D
python server.py
```

Buka alamat yang dicetaknya. Untuk mencoba di ponsel pada Wi-Fi yang sama, jalankan `python server.py --lan`.

## Isinya

| Berkas | Isi |
|---|---|
| [SKILL.md](SKILL.md) | urutan kerja |
| [references/bahan.md](references/bahan.md) | bahan yang perlu disiapkan |
| [references/langkah.md](references/langkah.md) | perintah dan angka tiap tahap |
| [references/video.md](references/video.md) | video promo, trailer gameplay, musik, narator |
| [references/jebakan.md](references/jebakan.md) | kesalahan yang sudah pernah terjadi dan obatnya |
| `assets/templat/` | mesin lengkap: web, Blender, alat uji, perekam video |

## Tentang contohnya

Rumah, gerbang, dan siteplan di templat hanya contoh supaya halamannya langsung hidup. **Ganti dengan milikmu sebelum menerbitkan**; `build.mjs` menolak membangun selama contohnya masih ada (daftarnya di `contoh.json`).

## Lisensi

[MIT](LICENSE): bebas dipakai, diubah, dan dijual, asal pemberitahuan hak ciptanya tetap disertakan. Yang mengikuti lisensinya sendiri:

Data sekitar (`sekitar.json`): © OpenStreetMap contributors, lisensi ODbL. Ketinggian: SRTM, courtesy of the U.S. Geological Survey. three.js dan meshoptimizer berlisensi MIT.
