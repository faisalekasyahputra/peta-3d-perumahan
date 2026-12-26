# Jebakan yang sudah terjadi

| Gejala | Sebab | Obat |
|---|---|---|
| Gerbang salah total | acuan dikira tidak ada, dibuat usulan | cari semua folder tahun, kirim lembar kontak acuan ke pengguna sebelum memodelkan |
| Kantor pemasaran tidak muat di mulut jalan | siteplan menandai kavling di tempat kantor berdiri | bandingkan siteplan dengan render dari atas; kantor biasanya menempati 1 sampai 2 kavling pertama |
| Pendopo atau perabot menembus rumah | letak dihitung dari kotak pembatas taman yang miring | uji setiap perabot terhadap kavling (periksa.mjs), jangan memakai kotak pembatas |
| Rumah terurai tidak ikut style | rumah dekat dan rumah terurai digambar di luar `kawasan.kum` | garis tepi dan saringan lapisan lewat satu fungsi `rumah.gaya()` |
| Mobil dan orang muncul lagi saat bedah | visibilitas diatur di dua tempat | hanya `aturTampil()` yang boleh memutuskan |
| Intro tersendat 90 sampai 300 ms | shader dan tekstur baru dipakai pertama kali saat kamera bergerak | render semua pose intro sekali di balik layar muat, LOD jauh di atas 210 m |
| Pohon seperti kartu bersilang dari atas | LOD kartu dipakai saat kamera tinggi | tingkat menengah saat ketinggian 14 sampai 210 m |
| Interior kekuningan | pantulan lantai di peta cahaya | netralkan 60% saturasi peta cahaya di dalam (`DALAM`) |
| Papan logo gelap | dinding di balik papan ikut terpanggang | papan memakai material sendiri tanpa peta cahaya |
| Rumah tercermin | render lama memang tercermin | foto rumah jadi menang atas render |
| Uji cepat di laptop menipu | Chrome uji memakai GPU terintegrasi, mesin sedang ramai | ukur saat sepi, sebut GPU-nya, HP sungguhan tetap diuji terpisah |
| Dua Blender kehabisan memori | proses bersamaan | selalu `blender/gpu.sh` |
| Berkas Windows gagal diganti skrip | akhir baris CRLF | cocokkan akhir baris sebelum mengganti |
| Mobil parkir menancap di tembok carport, mobil jalan menembus rumah | letak parkir dan jalur dikira dari kotak kavling | `node alat/tabrak.mjs` terhadap segitiga asli; titik parkir dari `--cari` |
| Kendaraan bertabrakan atau macet total | jalur saling memotong, lalu ditambal logika mengalah yang saling menunggu | jalur tidak memotong: satu putaran bersama, blok lain punya putaran sendiri |
| Motor berbelok patah | jalur bersudut tajam | putar balik lebar, badan miring, roda depan ikut membelok |
| Sebagian model terpental 1 m ke bawah tanah | titik dicerminkan dua kali saat skala negatif | periksa kotak pembatas setiap GLB; roda harus di z 0 |
| Peta kecil menutupi layar | CSS `canvas{position:fixed}` mengenai semua kanvas | pakai `#kanvas` |
| Kamera orang ketiga masuk dinding | kamera hanya digeser ke belakang | tarik maju sampai bebas, pindah ke mata di ruang sempit |
| Video berisi layar gagal, atau rekaman berhenti | konteks WebGL hilang karena beberapa halaman 3D berbagi GPU | `video.mjs` mengulang shot; jangan menguji hal lain saat merekam; lihat lembar bingkainya |
| Potret uji kosong | `&uji` mematikan putaran gambar | potret biasa tanpa `&uji` |
| Lari tampak seperti jalan yang dipercepat | hanya ada satu klip gerak | rekaman gerak di `blender/gerak/jalan.glb` dan `lari.glb`, dipindahkan `blender/retarget.py`; panjang langkah dan fase dihitung sendiri. Tanpa berkas itu dipakai klip rumus `p_jalan` dan `p_lari` |
| Kaki meluncur atau melayang sesudah retarget | perbandingan panjang kaki berbeda dari rangka asal | telapak yang menapak dikunci lewat lutut; kaki yang sedang mengayun rendah jangan ikut dikunci (koreksinya sempat 17 cm). Baca baris `koreksi kaki maks` dan `slip` di keluaran |
| Kaki rapat atau menyilang di satu garis saat jalan | rentang kaki rekaman ditimpa pose diam tokoh | rentang asli rekaman dipertahankan, `buka` derajat ditambahkan di `blender/retarget.py`; baca baris `jarak telapak cm` (jalan harus mendekati lebar pinggul) dan SELALU lihat potret dari depan, bukan hanya samping |
| Tangan menyilang di depan perut saat jalan atau lari | rangka asal berbahu lebih sempit | ayunan lengan dirumuskan sendiri (`ayun_jalan`, `ayun_lari` di `orang.py`), dipasang lewat argumen `lengan` |
| Warga saling melewati tanpa peduli | tiap warga hanya mengikuti jalurnya | `salam()` di `warga.js`: jarak kurang dari 7 m, berhenti, menoleh, melambai, jeda 40 detik per pasangan; jalur dibuat berseberangan supaya bertemu |
| Celana robek hitam di belakang lutut saat lari | pembauran bobot paha dan betis terlalu sempit | lebar baur celana .036, bukan .022 |
| Paha terpuntir saat lutut naik | acuan puntir sejajar dengan paha yang mendatar | acuan dari sumbu lutut (`engsel=True`) |
| Build gagal EBUSY | server preview memegang folder `dist/` | kosongkan isinya, jangan hapus foldernya |
| Video promo dinilai berantakan | berisi daftar fitur, kamera meloncat antar adegan | satu cerita, satu kamera menyambung, hentakan musik dan benda di detik yang sama (`HANTAM`) |
| Blur gerak palsu, tepi bergerigi | satu gambar per bingkai lalu diburamkan | tiap bingkai 12 gambar pada waktu dan titik lensa berbeda, dirata-ratakan di ruang cahaya linear (`promo/efek.js`) |
| Awan menutupi tokoh di depannya | awan digambar terakhir tanpa uji kedalaman | awan memakai kedalaman tetap 14 m: benda lebih dekat tampil di depan (`dekat`) |
| Pose tokoh rusak bertahap saat tulang diputar lewat kode | AnimationMixer tidak menulis ulang tulang yang nilainya tetap | simpan putaran sesudah mixer, kembalikan sebelum mixer berikutnya (`simpan` di `penerjun`) |
| Pemeran pendamping tidak tampak padahal ada | berdiri di sisi kamera | letakkan di seberang kamera dari jalur tokoh utama, dan lambatkan waktu di detik berpapasan |
| Taman tembus ke lantai rumah | bidang hijau di denah tidak dipotong tapak rumah | `rapikan` di `blender/tata.py`, lalu `alat/cek-tumpuk.py` harus LULUS |
| Taman dan paving sudah ada sebelum rumah dibangun | video memakai kawasan jadi sebagai latar | topeng bahan per daerah (`topeng` di `promo/lahan.js`), tanaman ikut `tanam()` |
| Pohon roboh menutupi buldoser | pohon tumbang tepat di badan alat | pohon jatuh sebelum pisau sampai, didorong ke depan, hilang di bawah 1 detik; kosongkan pohon di jalur kamera (`LOWONG`) |
| Efek suara terdengar buatan | nada sinus, bunyi berulang persis sama | model getaran benda dengan acak tiap panggilan (`promo/bunyi.py`), senar Karplus-Strong |
| Permintaan panjang ke 9router putus di 5 menit | menunggu jawaban utuh | pakai `stream: true` |
