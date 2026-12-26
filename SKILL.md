---
name: peta-3d-perumahan
description: Membangun tur atau peta 3D interaktif sebuah perumahan untuk web (three.js, ponsel dan desktop) dari siteplan, brosur, render dan foto - jalan kaki, orbit rumah, drone, isometrik, masuk rumah dengan rencana interior, bedah spek per lapisan, enam style, intro menembus awan, kendaraan yang bisa dinaiki, tokoh terbang, dan video promo bersuara dari adegan yang sama. Pakai skill ini setiap kali pengguna minta "peta 3D perumahan", "tur 3D perumahan", "tur kawasan", "siteplan jadi 3D", "simulasi perumahan di web", "seperti tur Perumahan Contoh", "video promo perumahan 3D", atau punya proyek perumahan, cluster, kavling atau kompleks baru yang ingin ditampilkan 3D, walau hanya menyebut nama proyek dan foldernya.
---

# Peta 3D interaktif perumahan

Semua mesin sudah jadi dan teruji di proyek Perumahan Contoh. Proyek baru = salin templat, ganti bahan. Jangan menulis ulang kamera, LOD, bayangan, peta cahaya, UI atau build.

Bahasa kerja: Indonesia. Pengguna melihat hasil di setiap tahap, bukan di akhir saja.

## Satu prompt untuk memulai

Pengguna cukup menulis kira-kira:

> Buat peta 3D interaktif perumahan [NAMA]. Bahan di [FOLDER]. Tipe rumah: [A, B]. Kontak: [NAMA, WA].

Dari situ: cari sendiri isi folder memakai daftar di [references/bahan.md](references/bahan.md), isi yang ketemu, lalu tanyakan SEKALI saja yang benar-benar tidak ada. Bagian lain tetap jalan sambil menunggu jawaban.

## Mulai

```bash
python <folder skill>/scripts/mulai.py "FOLDER_PROYEK/Nama-3D" "Nama Perumahan" --alamat "Kecamatan, Kabupaten" --kontak "Nama" --wa 628xxxxxxxxxx
```

Skrip menyalin templat (Blender, web, alat uji, build, server). Halaman langsung hidup memakai rumah dan gerbang Perumahan Contoh sebagai CONTOH, tanpa logo dan kontaknya. `contoh.json` mendaftar yang harus diganti dan `build.mjs` menolak selama masih ada, jadi model proyek lain tidak mungkin ikut terbit diam-diam. Baca `KONTRAK.md` di hasil salinan: koordinat, format aset dan nama material ada di sana.

## Urutan kerja

Tiap tahap ditutup dengan gambar yang benar-benar dilihat, disandingkan dengan acuan. Rincian perintah dan angka: [references/langkah.md](references/langkah.md).

1. **Kumpulkan dan kunci acuan.** Untuk tiap bagian (tata letak, tiap tipe rumah, GERBANG, tempat ibadah, lampu, pagar) catat satu berkas acuan beserta tanggalnya di `RENCANA.md`. Kirim lembar kontak ke pengguna dan minta dibenarkan sebelum memodelkan.
2. **Tata letak** (`blender/tata.py`): skala dari PDF vektor, susunan blok dari siteplan terbaru, lihat `bukti/tata.png`.
3. **Rumah** per tipe, L0 dan L1, lalu peta cahaya.
4. **Sarana**: gerbang, tempat ibadah, lampu, perabot.
5. **Alam, lingkungan sekitar, warga.** Hampir selalu bisa dipakai ulang apa adanya.
6. **Interior dan struktur** satu tipe rumah, untuk "masuk rumah" dan "bedah spek".
7. **Sambung di web**: `web/data/*.json` dulu, kode hanya bila datanya tidak cukup.
8. **Video promo**, bila diminta: satu cerita, cuplik, draf, baru render penuh. [references/video.md](references/video.md). Mau memamerkan permainannya? Trailer gameplay (`promo/trailer/`) ada di berkas yang sama.
9. **Uji**: `periksa.mjs`, `tabrak.mjs`, `uji-fungsi.mjs` laptop dan hp, lembar gambar tiap adegan dan tiap style.
10. **Build**: `dist/` dan ZIP, `uji-dist.mjs`. Menerbitkan hanya atas izin pengguna.

Pekerjaan yang aman dibagi ke agen lain: tiap tipe rumah, tumbuhan, warga, interior, lingkungan OSM. Mereka hanya butuh `KONTRAK.md` dan acuannya. Blender selalu lewat antrean `blender/gpu.sh`.

## Yang tidak boleh ditebak

- **Gerbang.** Di Perumahan Contoh gerbang dikira belum ada acuannya, lalu dibuat portal usulan, padahal rendernya ada di folder lama. Cari di SEMUA folder tahun, bukan hanya yang terbaru, dan tanyakan foldernya bila tetap tidak ketemu.
- Arah cermin rumah, versi desain terbaru tiap tipe, harga, status unit, bonus, angka struktur.
- Logo: pakai berkas resmi tanpa digambar ulang, dipotong atau diwarnai ulang.

## Sebelum bilang selesai

- Setiap adegan, setiap style, dan rumah terurai di posisi 0, tengah, penuh sudah dilihat gambarnya.
- `node alat/tabrak.mjs` kosong: tidak ada benda menembus benda, kendaraan tetap di jalan, roda di tanah. Lihat juga dari jalan.
- Tokoh pengunjung, tiga sudut kamera, minimap, peta dan menu dicoba di ukuran ponsel.
- Uji lulus di ukuran laptop dan ponsel, dan pada `dist/`.
- `RENCANA.md` membedakan mana dari acuan dan mana usulan. Laporkan apa yang belum diuji, misalnya HP sungguhan.

Jebakan yang sudah pernah terjadi beserta obatnya: [references/jebakan.md](references/jebakan.md). Baca sebelum tahap 3 dan sebelum mengoptimasi.
