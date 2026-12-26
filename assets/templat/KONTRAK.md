# Kontrak kerja bersama: tur 3D Perumahan Contoh

Semua agen dan sesi mengikuti berkas ini supaya hasilnya langsung pas saat digabung. Tulis hanya di `Perumahan-Contoh-3D/`, dan hanya berkas milikmu sendiri. Jangan ubah `dasar.py`, `gpu.sh`, atau berkas agen lain; kalau ada bug di sana, laporkan.

## Aturan isi
- Azalea ikut `sumber/GP1113-Azalea-foto.jpg` (foto rumah jadi) dan `sumber/GP1108-Azalea-render.jpg`. Carport kiri, roster merah kanan dilihat dari jalan. Jangan dicerminkan. Render kawasan lama menampilkannya tercermin: abaikan arahnya.
- Amarilis ikut `sumber/Amarilis-new-2025-12-05.png` (desain terbaru, keputusan pengguna 25 Desember 2026) dan ukuran `sumber/Amarilis-denah-V02.png` (5,8 x 13 m). Teras lengkung kiri, carport berkanopi kanan.
- Cahaya netral, tidak kuning. Jangan tampak lilin atau plastik: tepi dibevel kecil, ada kotor halus, celah gelap.
- Tanpa harga, status jual, label simulasi/ilustrasi. Tanpa karakter em dash di mana pun. Komentar dan teks berbahasa Indonesia.
- Tidak mengunduh aset, tidak memakai layanan berbayar (Meshy, Runpod, generator gambar), tidak menerbitkan apa pun.

## Koordinat
- Satuan meter. Blender: x kanan, y maju, z atas. Web (three.js): (x, z, -y).
- **Rumah**: titik nol di tengah garis depan kavling, tepat di tepi jalan, z=0 = muka paving. Rumah memanjang ke +y, pengamat di jalan berdiri di -y melihat ke +y. Azalea x -3..3, y 0..11. Amarilis x -2,9..2,9, y 0..13. Tidak ada yang keluar batas kavling.
- **Kawasan**: titik nol di tengah mulut jalan utama pada tepi utara jalan desa. +y menyusuri jalan utama ke dalam. Jalan utama x -4..4.
- Benda lepas (pohon, mobil, lampu): titik nol di tapak, menghadap -y.

## Pustaka
`blender/dasar.py` (baca dulu): `mulai, kotak, prisma, tabung, jala, satukan, panggang, ekspor, foto`. Contoh: `blender/uji_dasar.py`.
Jalankan Blender **hanya** lewat antrean: `bash blender/gpu.sh -b -P blender/namamu.py -- [arg]`. Antrean dipakai bersama; satu kali jalan sebaiknya di bawah 2 menit, dan jalankan di latar bila lebih. Jangan mematikan proses Blender atau python yang bukan milikmu.

## Format aset
- `web/aset/<nama>.glb` lewat `ekspor()`. Satu node per tingkat detail: `L0` (dekat), `L1` (sedang), `L2` (jauh, bila diminta). Isi tiap node satu mesh dengan banyak material.
- Material hanya **nama** dari `WARNA` di `dasar.py`; tekstur dan shader dipasang web. Jadi bentuk harus bagus tanpa mengandalkan tekstur di GLB.
- UV0 `UVMap` = meter (1 satuan = 1 m), dibuat otomatis `satukan()`. UV1 `cahaya` = peta cahaya, dibuat `panggang()`, disimpan `web/aset/<nama>-L0.webp`, `<nama>-L1.webp`.
- Peta cahaya = langit putih + pantulan, tanpa matahari, dikodekan gamma 2,2 (nilai 1 = bidang datar terbuka). Matahari dan bayangannya dihitung langsung di web.
- Benda lapisan khusus (pondasi, rangka) = GLB terpisah.

## Bukti
Setiap aset: render `foto()` ke `bukti/<nama>-*.png` lalu **dilihat** dan dibandingkan dengan acuan sebelum lapor. Laporan akhir maksimal 12 baris: berkas, segitiga per LOD, ukuran KB, apa yang belum cocok dengan acuan.

## Material tambahan yang dipasang web
`daun`, `batang`, `pohon_jauh` (tanaman; `daun` dan `pohon_jauh` bertekstur transparan), `papan_nama` (atlas logo resmi beralfa, `web/aset/tekstur/papan-nama.webp`, dibuat `python blender/sarana.py papan`), `papan_blok` (nama blok). Namanya harus persis.


## Benda bergerak dan parkir
- `tata.json` parkir: `u, v, z` (letak di dalam kavling), `model`, `rumah`. Titik kosong dicari dengan `node alat/tabrak.mjs --cari`, bukan dikira-kira.
- Jalur kendaraan tidak boleh saling memotong dan memakai lajur kiri. Kendaraan yang searah berbagi satu jalur dengan jarak tetap.
- Setiap perubahan tata letak, model atau jalur ditutup dengan `node alat/tabrak.mjs`; hasilnya harus kosong.

## Pengunjung
`web/modul/tokoh.js` = daftar tokoh dan tinggi matanya. `hud.js` = minimap, peta besar, menu, tombol aksi. `kendali.js` = gerak dan tiga sudut kamera; kamera mundur dari dinding dan kembali ke mata di ruang sempit.
