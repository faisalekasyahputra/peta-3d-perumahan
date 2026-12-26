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
