# Langkah, perintah, angka

Jalankan dari folder proyek. Node, Python (numpy, Pillow, opencv), ffmpeg, Playwright global, Chrome dan Blender 4.5 harus ada. Alat uji memakai Chrome yang terpasang.

## 0. Salin templat (1 menit)
```bash
python <skill>/scripts/mulai.py "FOLDER/Nama-3D" "Nama Perumahan" --alamat "Kecamatan, Kabupaten" --kontak "Nama" --wa 628xxxxxxxxxx --port 5290
python server.py            # preview; --lan untuk ponsel di Wi-Fi yang sama
```
Halaman langsung hidup dengan rumah dan gerbang CONTOH. Daftarnya di `contoh.json`; `build.mjs` menolak selama isinya belum diganti. Berkas contoh yang memang sengaja dipakai: hapus barisnya.

## 1. Acuan
Isi tabel di `RENCANA.md` memakai [bahan.md](bahan.md). Salin acuan ke `sumber/`. Kirim lembar kontak, minta dibenarkan, terutama gerbang.

## 2. Tata letak: `blender/tata.py` (2 detik, tanpa Blender)
- PDF vektor: baca garisnya, cocokkan skala dengan satu ukuran kavling yang tertulis. Gambar saja: dua titik yang jaraknya diketahui.
- `deret(tipe, blok, nomor, A, B, geser)`: garis depan kavling dari A ke B, jalan di sisi kanan. Deret yang beradu dirapikan sendiri.
- Titik nol di tengah mulut jalan utama, +y masuk, meter. `UK` = ukuran kavling per tipe; samakan dengan `TAPAK` di `alat/periksa.mjs` dan `UKURAN` di `web/modul/kawasan.js`.
- Parkir per tipe (u, v, z, model), lampu, perabot, jalur kendaraan ada di berkas yang sama. Jalur kendaraan tidak boleh saling memotong: utama satu putaran bersama, blok lain punya putaran sendiri. Lajur kiri.
- `python blender/tata.py`, lihat `bukti/tata.png`, lalu `node alat/periksa.mjs`.

## 3. Rumah: tiru `blender/azalea.py` atau `amarilis.py`
```bash
bash blender/gpu.sh -b -P blender/azalea.py -- cepat     # bentuk dan foto saja
bash blender/gpu.sh -b -P blender/azalea.py              # panggang + ekspor, sekitar 2 menit
```
- Ukur fasad dari foto: cari jarak kamera dan fokus dari dua benda yang ukurannya tertulis di denah, baru hitung bagian lain.
- Titik nol di tengah garis depan kavling, rumah ke arah +y, lantai +0,12 m. Tidak ada yang keluar kavling.
- L0 sekitar 10 sampai 20 ribu segitiga, L1 sekitar 1 sampai 2 ribu. Peta cahaya L0 1024, L1 512 atau kurang.
- Nama material harus dari `WARNA` di `dasar.py`; tekstur dipasang web.
- Ganti nama tipe: `grep -rn "azalea\|amarilis" web blender alat` lalu ubah semuanya sekaligus.

## 4. Gerbang dan sarana: `blender/sarana.py`
```bash
python blender/sarana.py papan                                # atlas logo resmi dan jejak huruf nama (ubah PAPAN dan nama berkasnya)
bash blender/gpu.sh -b -P blender/sarana.py -- gerbang cek    # hanya render bukti
bash blender/gpu.sh -b -P blender/sarana.py -- gerbang        # panggang + ekspor
```
Kotak padat gerbang untuk pejalan ada di `web/modul/kawasan.js`: sesuaikan setelah gerbang berubah.

## 5. Yang biasanya dipakai apa adanya
Tekstur (`tekstur.py`), tumbuhan (`tumbuhan.py`), awan (`awan.py` + `awan_atlas.py`), orang, mobil, motor, tokoh pengunjung, HUD, enam gaya, intro, langit.
Lingkungan sekitar: simpan data OSM dan petak ketinggian di `sumber/osm/` atas izin pengguna, sesuaikan nama berkas dan koordinat di `alat/sekitar.py`, jalankan `python alat/sekitar.py` (1 menit). Atribusi OpenStreetMap wajib tampil.

## 6. Interior dan struktur
```bash
bash blender/gpu.sh -b -P blender/interior_azalea.py -- cangkang keluarga minimalis kerja
bash blender/gpu.sh -b -P blender/struktur_rumah.py -- azalea amarilis foto
```
Isi lapisan dari brosur ditulis di `web/data/spek.json` lengkap dengan sumbernya. Angka struktur yang tidak tertulis tidak dikarang.

## 7. Isi web: `web/data/tur.json`
Kontak, tempat berhenti, jalur video, tag. Kode baru disentuh kalau data tidak cukup. Modul: `kawasan` (salinan, LOD, tabrakan pejalan), `rumah` (rumah dekat, bedah), `kendali` (kamera), `tokoh` dan `hud` (karakter, minimap, menu), `warga` (lalu lintas), `bahan` (shader, gaya), `intro`, `ui`.

## 8. Uji, bisa paralel dua sekaligus
```bash
node alat/periksa.mjs            # data, 1 detik
node alat/tabrak.mjs             # benda menembus benda, jalur, roda, 15 menit lalu lintas; 8 detik
node alat/tabrak.mjs --cari      # titik parkir yang muat
node uji-fungsi.mjs laptop       # semua tombol dan mode
node uji-fungsi.mjs hp
node uji.mjs laptop "ui=tamu&tempat=gerbang|nama|1500"    # potret ke bukti/nama.jpg + fps. Jangan pakai &uji di sini: mode itu mematikan putaran gambar, kanvas kosong
```
Lihat gambar: tiap tempat, enam gaya kali tiga posisi urai (0, tengah, penuh), tiga sudut kamera, ukuran ponsel.

## 9. Video dan build
```bash
node video.mjs lanskap a-intro b-jalan-utama    # sekitar 2 sampai 5 menit per shot, latar belakang
python promo/suara.py                           # musik dan efek suara buatan sendiri, waktunya sama dengan adegan
python alat/cek-tumpuk.py                        # taman, perabot, tanaman tidak boleh masuk tapak rumah
node promo/rekam.mjs cerita --cuplik=9.6,13.8,24  # potret pada detik video tertentu; lihat dulu sebelum merekam
node promo/rekam.mjs cerita --ringan             # draf utuh sekitar 1,5 menit; tunjukkan ke pengguna sebelum render penuh
node promo/rekam.mjs cerita ; node promo/rekam.mjs feed   # video promo 51 detik, render penuh, latar belakang
node build.mjs                                  # dist/ dan ZIP
node alat/uji-dist.mjs                          # akar, subfolder, ponsel
```
Cara membuat video promo dari awal sampai suara: [video.md](video.md).

Menerbitkan hanya atas izin pengguna.

## Patokan yang tercapai di Perumahan Contoh (105 rumah)
Unduhan awal 8 MB, dist 11,7 MB, ZIP 8,2 MB. Laptop GPU bawaan 100 sampai 230 fps. HP sungguhan belum diukur.

## HUD dan perpindahan tempat (26 Desember 2026)
Susunan HP terbaru bergaya game MOBA: peta mini kotak kiri atas, tempat di atas, tongkat kiri bawah, satu tombol utama 76 px di kanan bawah dikelilingi busur kemampuan 52 px, tautan sosial 2x2 di bawah peta mini, semua panel kaca gelap tembus pandang. Tombol ikon saja, namanya di `aria-label` dan modal Cara main. Kamera ikut arah jalan menyala sejak awal di HP. Desktop tetap memakai susunan di bawah ini.

Susunan yang diminta pengguna: peta mini kiri bawah (di atas tongkat pada layar sentuh), navigasi tempat berikon di tengah bawah, media sosial tepat di bawahnya, tombol aksi kanan bawah, semua setinggi dan sesudut sama lewat token CSS. Yang diganti per proyek: `kontak.sosial` dan `ikon` tiap adegan di `web/data/tur.json`.

Pindah tempat memakai `web/modul/jatuh.js` (jatuh dari langit, terkapar, bangkit). Jebakan yang sudah dibayar:
- Kamera orang ketiga mendekat perlahan. Saat teleport, isi `S.jauh` besar dulu supaya jarak penuh didapat seketika; diisi 0 kamera masuk ke dalam kepala.
- Sesudah memakai `quaternion`, kembalikan dengan `rotation.set(0, arah, 0)`, bukan hanya `rotation.y`.
- Tunda pemuatan interior sampai tokoh berdiri, kalau tidak jatuhnya tersendat 0,2 detik. Gambar satu jatuhan saat memuat supaya shadernya siap.
- Masuk rumah: beri kamera titik antara di ambang pintu. Lengkung untuk jarak jauh akan melewati atap.
- Uji juga pada waktu nyata (tanpa `&uji`): kesalahan lengkung kamera dan sendatan tidak tampak di uji langkah manual.

## Lompat dan kendaraan (26 Desember 2026)

`web/modul/kemudi.js` (naik, kemudi, rebut, pulang sendiri) memakai data yang sudah ada di `tata.parkir` dan `tata.jalur`; proyek baru tidak perlu bahan tambahan. Jebakan yang sudah dibayar:

- Mobil parkir sering mepet tembok belakang, jadi tidak bisa bergerak sejak awal. Saat dinaiki ia beringsut sampai 0,6 m ke tempat lega. Uji dengan mencoba mengeluarkan SEMUA kendaraan parkir, jangan satu contoh.
- Pemilik yang turun harus berdiri lebih dari 1 m di samping, kalau tidak ia menahan kendaraannya sendiri.
- Titik turun diperiksa sampai ke badan kendaraan, kalau tidak orangnya menembus pagar rendah.
- `langkah(dt)` tidak menggerakkan warga; `gambar(dt)` yang menggerakkannya. Uji yang melibatkan lalu lintas memanggil keduanya tiap langkah.

## Setelah proyek selesai
Perbaikan yang berguna untuk proyek lain dibawa pulang ke templat: `python <skill>/scripts/mulai.py --ambil FOLDER_PROYEK` (logo, sumber dan bukti tidak ikut), dan jebakan baru ditulis di [jebakan.md](jebakan.md). Hanya ambil dari proyek yang modelnya boleh menjadi contoh.

## Gerak tokoh dari rangka lain (retarget)

Taruh rekaman di `blender/gerak/<klip>.glb` (rangka dan gerak saja, menghadap -y, berjalan di tempat), lalu `bash blender/gpu.sh -b -P blender/orang.py -- bapak`. Nama tulang asal dipetakan di `PETA` dan `UJUNG` dalam `blender/retarget.py`; Mixamo cukup menghapus awalan `mixamorig:`.

Sumber gratis yang terbukti: setiap rigging Meshy yang sudah dibayar menyertakan jalan dan lari (`walking_armature_glb_url`, `running_armature_glb_url`, sekitar 85 KB) dan bisa diambil lagi beberapa hari sebelum kedaluwarsa. Cek `meshy_list_tasks` jenis `rigging` dulu. Mixamo gratis tetapi pengguna harus masuk akun Adobe sendiri. Sebutkan nama, sumber dan ukuran, lalu tunggu izin sebelum mengunduh.

## Tokoh terbang dan Hempas (26 Desember 2026)

`web/modul/bayu.js` memakai data yang sudah ada; ganti nama, warna kostum, dan `tetap` (benda yang tidak boleh terangkat: rumah ibadah, gerbang berlogo) untuk proyek baru. Pengguna minta tokoh terkenal milik orang lain? Tawarkan tokoh asli dengan kemampuan serupa; ini web penjualan.

- Gerak benda dihitung sebagai fungsi waktu dari letak asalnya, bukan simulasi yang menumpuk. Karena itu Pulihkan selalu persis, tanpa menyimpan keadaan.
- Bayangan harus ikut diperbarui selama benda bergerak, cukup tiap 3 gambar (6 di versi ringan).
- Rumah yang terangkat membuka lubang; siapkan petak tanah di bawahnya.
- Tinggi terbang dibatasi dari atap di bawahnya, supaya tokoh dan kamera tidak masuk rumah.
- Warna `:hover` dari `:is(...)` yang memuat #id mengalahkan `#tombol:hover`. Di ponsel sorot menempel sesudah disentuh, jadi tulisan putih bisa hilang di atas dasar pucat. Tulis `body #tombol:hover`.
- Peramban HP hanya mengirim `click` untuk jari pertama: tombol diam selama tongkat ditahan. Pakai `pointerdown` untuk sentuhan dan `preventDefault` di `touchend` supaya click susulan tidak jatuh ke tombol yang baru muncul. Isi tombol diberi `pointer-events:none`, sebab ikon yang diganti saat disentuh memutus rangkaian sentuhnya. Uji lewat CDP `Input.dispatchTouchEvent`; `touchEnd` diisi jari yang diangkat, bukan yang tersisa.
- Jangan menyimpan nilai bawaan ke localStorage saat halaman dibuka: bawaan yang diubah kemudian tidak akan pernah sampai ke pengunjung lama. Simpan hanya sesudah pengunjung memilih.
