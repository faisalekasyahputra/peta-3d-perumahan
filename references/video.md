# Video promo dari dunia 3D yang sama

Videonya direkam dari halaman tur itu sendiri, bingkai demi bingkai. Tidak ada aplikasi edit, tidak ada render Blender, tidak ada layanan berbayar. Contoh jadinya 51 detik, 30 fps, 1080x1920 dan 1080x1350, dengan musik, efek suara, dan (opsional) narator.

## Mana yang dipakai

| Kebutuhan | Alat |
|---|---|
| Rekaman jalan-jalan kamera, tanpa cerita | `video.mjs`, jalurnya di `web/data/tur.json` bagian `jalur` |
| Promo bercerita dengan tokoh, teks, suara | `promo/` |

## Isi `promo/`

| Berkas | Tugas |
|---|---|
| `adegan.js` | daftar bidikan, kamera, pemeran, teks |
| `lahan.js` | hutan, buldoser, tanah, paving, taman tumbuh |
| `efek.js` | blur gerak, blur lensa, cahaya, kilat |
| `bunyi.py` | bunyi benda: angin, payung, mesin, batu, langkah, burung |
| `suara.py` | musik dan campuran akhir, menghasilkan `suara.wav` |
| `narasi.py` | naskah narator dan pembuat suaranya (opsional) |
| `rekam.mjs` | membuka Chrome, menggambar tiap bingkai, menyambung video |
| `merek/` | kepala dan kaki brand: PNG bening seukuran video. Bila tidak ada, dilewati |

## Urutan kerja

1. **Satu kalimat cerita.** Pembuka yang mengejutkan, tokoh, perubahan, pulang, ajakan. Contoh: "Seseorang terjun dari awan ke hutan, hutan itu jadi kampung, anaknya berlari pulang." Daftar fitur bukan cerita; versi itu pernah dibuat dan ditolak.
2. **Tabel bidikan.** `BIDIKAN = { t: [-5, 1.5], a: [1.5, 4.5], ... }`: huruf bidikan dan waktu lokalnya. Tabel ini dibaca juga oleh `suara.py`, jadi gambar dan bunyi tidak bisa bergeser.
3. **Satu kamera menyambung.** Titik awal tiap bidikan memakai rumus titik akhir bidikan sebelumnya. Kamera yang meloncat membuat cerita terasa berantakan.
4. **Cuplik dulu.** Potret detik penting, lihat gambarnya, perbaiki, ulangi.
5. **Draf ringan** untuk disetujui pengguna.
6. **Render penuh** hanya sesudah disetujui, di latar belakang.

```bash
python server.py                                    # biarkan hidup di terminal lain
python promo/suara.py --tanpa-narasi                # musik dan efek saja
node promo/rekam.mjs cerita --cuplik=9.6,13.8,24    # potret detik video tertentu
node promo/rekam.mjs cerita --ringan                # draf utuh, sekitar 1,5 menit
node promo/rekam.mjs cerita                         # 9:16 penuh
node promo/rekam.mjs feed                           # 4:5 penuh
node promo/rekam.mjs cerita b k                     # ulang bidikan b dan k saja, lalu disambung lagi
```

Hasil akhir di `bukti/video/final/`, draf dan potongan di `bukti/video/kerja/`.

**Yang diganti per proyek**, semuanya di `adegan.js`: titik mendarat `PENONTON`, jalur `JATUH`, rute lari anak, dan `TEKS`.

## Kenapa hasilnya mulus

- **Waktu ditentukan, bukan direkam langsung.** Halaman dibuka dengan `?uji&tetap`: putaran gambarnya mati dan semua yang acak memakai benih tetap. Perekam meminta "gambar detik ke-T", memotret, lalu lanjut. Komputer lambat hanya membuat render lama, tidak pernah patah-patah.
- **Blur sungguhan.** Tiap bingkai digambar 12 kali pada waktu dan titik lensa yang sedikit berbeda, lalu dirata-ratakan di ruang cahaya linear. Satu gambar yang diburamkan sesudahnya terlihat palsu. Draf memakai 3 kali.
- **Hentakan tepat waktu.** Pondasi, dinding, dan atap jatuh di ketukan musik (120 per menit, `HANTAM`), bersama guncangan kamera dan debunya.

## Urutan pembangunan yang masuk akal

Hutan, diratakan alat berat, garis kavling, pondasi, rumah sambil paving dipasang, benih ditabur, rumput lalu perdu lalu pohon tumbuh, kawasan jadi, gerbang. Taman yang sudah ada sebelum rumah dibangun langsung ketahuan janggal. Semuanya diatur satu fungsi: `Lahan().atur({ tanah, paving, hijau, lepas, rumah })`.

## Teks

- Satu label kecil di bawah: pil putih, kata kunci tebal, nama bahan di sebelahnya. Judul besar menutupi adegan.
- Kepala dan kaki brand hanya di 10 detik terakhir.
- Cek jarak label ke kaki brand di kedua rasio.

## Suara

- **Musik** disintesis: senar dipetik (Karplus-Strong), bantalan akor, bas, gendang. Tanpa sampel, jadi tidak ada urusan lisensi.
- **Bunyi benda** memakai model getaran, dan diacak sedikit di setiap panggilan. Nada sinus polos atau bunyi yang berulang persis terdengar seperti buatan mesin.
- **Musik tetap terdengar saat narator bicara.** Buka celah hanya di 300 sampai 4000 Hz, sisanya turun sekitar 2 dB, dan biarkan efek yang mengalah (`CELAH`, `TURUN`). Memotong 17 dB terasa seperti musiknya mati.
- Hasil akhir diratakan ke -14 LUFS dengan puncak -1,2 dB.

## Narator (opsional)

`narasi.py` memakai [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) lokal dan Whisper untuk memeriksa ucapannya. Butuh GPU NVIDIA dan lingkungan Python sendiri. Bisa juga merekam suara sendiri: simpan sebagai `promo/narasi/01.wav`, `02.wav`, dan seterusnya sesuai urutan `NASKAH`, lalu jalankan `python promo/suara.py`.

**Kloning suara hanya dengan izin pemiliknya** (atau keluarganya bila sudah tiada), dan hanya untuk keperluan yang diizinkan. Jangan mengunggah rekaman acuannya ke repo.

- Nada narator mengikuti rekaman acuan. Ingin santai seperti bercerita? Pilih acuan yang rendah dan tidak tegang; mengecilkan volume tidak mengubah apa pun.
- Buat beberapa take per kalimat, pilih lewat transkrip, dengarkan sendiri nama brandnya, dan sisakan jeda napas.

## Bila bermasalah

| Gejala | Obat |
|---|---|
| Rekaman berhenti, pesan "konteks WebGL hilang" | GPU sedang dipakai yang lain. Perekam mengulang sendiri; tutup halaman 3D lain |
| Tokoh rusak bertahap saat tulangnya diputar lewat kode | simpan putaran sesudah mixer, kembalikan sebelum mixer berikutnya |
| Pemeran pendamping tidak tampak | letakkan di seberang kamera, lambatkan waktu saat berpapasan |
| `assert` di `suara.py` | kalimat narator lebih panjang dari jatahnya; perpendek atau geser waktunya di `NASKAH` |

## Trailer gameplay (promo/trailer/)

Permainan sungguhan yang direkam dari dua perangkat, lalu terungkap sedang dimainkan warga di dalam rumah 3D-nya sendiri. Hasil: feed 4:5, story 9:16, dan gameplay saja 16:9.

```bash
python server.py 5270                                     # latar belakang
node promo/trailer/main.mjs laptop --lembar               # 2 potret per detik: nilai jalannya dulu (juga: hp)
node promo/trailer/main.mjs laptop && node promo/trailer/main.mjs hp      # rekaman penuh 60 bingkai per detik, bergantian
python promo/trailer/suara.py                             # musik dan efek, waktunya dari <alat>.json
node promo/trailer/outro.mjs feed --cuplik=0,1.4,3,6,9,12,14              # potret outro; --ringan untuk draf; --ulang sesudah merekam ulang gameplay
node promo/trailer/gabung.mjs feed|cerita|lanskap [--ringan]
bash promo/trailer/kait.sh feed                           # pembuka dari kejadian terkuat; juga cerita, gameplay-lanskap
node promo/trailer/kover.mjs                              # cover Reel 1080x1920 tanpa tombol: puncak hempasan
```

- Masukannya asli: Playwright menekan tombol dan menyeret tetikus, CDP mengirim sentuhan jari. Jam halaman (`performance.now`, `setTimeout`, animasi CSS) dipalsukan per bingkai, jadi rekaman lambat tetap mulus.
- Pemainnya program yang melihat keadaan tiap bingkai (`MAIN`: tempat mulai, tujuan, rute). Kendaraan yang akan direbut dimundurkan dari titik temu memakai lajunya sendiri; `awal` lebih besar = datang lebih lambat.
- Kursor, tombol papan ketik, dan lingkaran jari hanya digambar saat merekam.
- Transisi ke kamar: panel 2D ditekuk ke bidang layar 3D dengan homografi (matrix3d), layar 3D gelap sampai panelnya tiba, sesudah itu tekstur layarnya melanjutkan rekaman yang sama.
- Atap berlubang: `discard` di dalam lingkaran pada bahan yang digandakan, garisnya dari model struktur. `Material.clone()` tidak membawa `defines`: salin sendiri, kalau tidak shader gagal.
- Perabot yang tergabung satu mesh dipisah per bagian utuh (titik yang tersambung), bukan per segitiga; per segitiga meninggalkan serpihan.
- Lihat setiap seperempat detik hasilnya (`fps=4,tile`), bukan hanya potret pilihan: tubuh yang meledak hanya muncul di sebagian bingkai.
- Menekan tombol layar dijadwalkan dengan `klik(detik, pemilih)`, `geser` (penggeser), `gulir`, dan `seret` (menengok). Tempat tombol dibaca lagi tepat saat menekan, karena tombol bisa pindah atau belum muncul. Tetikus yang masih menahan dilepas dulu; kalau tidak, klik berikutnya tidak pernah sampai.
- Kendaraan mengerem dulu sebelum orangnya turun (1,5 sampai 2 detik), dan selama itu tombol Masuk rumah tersembunyi. Beri jeda.
- Muat interior dan model struktur sebelum merekam, dan jangan membuang elemen `#muat` (sembunyikan saja): pemuat GLB menulis ke sana.
- `--lembar` hanya mengosongkan `renderer.render` di bingkai yang tidak dipotret. Jangan melewati `gambar()`: lalu lintas dihitung di situ dan ikut melambat.
- Bagian yang kecil di layar (rumah terurai) didekatkan sesudah rekaman dengan filter `perspective` ber-`eval=frame`; geraknya halus sampai pecahan piksel, tidak seperti `zoompan`.
- Bila panjang permainan berubah, sesuaikan bersama: `J` (main.mjs), `SELESAI` (tata.mjs), `S` dan daftar ketukan (suara.py), `LABEL` dan `POTONG` (gabung.mjs), lalu `outro.mjs --ulang`.
- Pembuka (hook) dipotong dari video jadi dengan `kait.sh feed|cerita|gameplay-lanskap`: mulai tepat saat kejadiannya terlihat, suaranya sedikit lebih awal supaya dentumannya ikut. Buka tiap potongan sebagai masukan `-ss` sendiri; satu masukan dengan beberapa `trim` menahan puluhan detik gambar di memori.
- Memori sempit: rekam satu per satu. Keluaran 0 dari pipa shell bukan bukti berhasil; cek jam berkas mp4.

### Mengunggah trailernya

- Story Facebook paling panjang 30 detik per video: potong di dekat 29,9 detik dan cek bingkai sambungannya.
- Cover hanya bisa dipasang lewat **Buat reel** di Meta Business Suite (Gambar mini, Unggah gambar). Penyunting postingan biasa tidak punya pilihannya, juga untuk postingan yang sudah terjadwal.
- Di Buat reel, "Bagikan ke Cerita" menyala sendiri. Matikan bila Story-nya dijadwalkan terpisah, supaya tidak dobel.
- Mengganti yang sudah terjadwal: jadwalkan yang baru dulu, lalu pindahkan yang lama ke Draf. Periksa daftarnya: satu baris per akun.
