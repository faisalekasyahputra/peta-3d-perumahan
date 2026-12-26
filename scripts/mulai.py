"""Proyek peta 3D perumahan baru dari templat.
  python mulai.py FOLDER_BARU "Nama Perumahan" --alamat "Kecamatan, Kabupaten" --kontak "Nama" --wa 6281234567890 [--port 5290]
  python mulai.py --ambil FOLDER_PROYEK      perbarui templat skill dari proyek yang sudah lebih maju
Rumah, gerbang, tata letak dan isi Perumahan Contoh ikut sebagai CONTOH supaya halaman langsung hidup.
Daftarnya di contoh.json; build.mjs menolak selama masih ada contoh yang belum diganti."""
import argparse, hashlib, json, os, re, shutil, sys
from pathlib import Path
TEMPLAT = Path(__file__).resolve().parent.parent / 'assets' / 'templat'
LEWATI = {'sumber', 'bukti', 'dist', 'hasil', '__pycache__', 'catatan', '.gpu-kunci', 'node_modules', '.git', '.cloudflare', '.wrangler', 'merek'}
LEWATI_BERKAS = {'RENCANA.md', '.gitignore', '.gitattributes', 'Referensi-Utama.jpg', 'logo.webp', 'papan-nama.webp', 'papan-huruf.json', 'contoh.json'}  # logo dan nama resmi tidak pernah ikut
CONTOH = ['azalea', 'amarilis', 'gerbang', 'mushola', 'tembok', 'struktur-', 'interior-azalea', 'tata.json', 'sekitar.json', 'tur.json', 'spek.json', 'logo.webp', 'papan-nama.webp']
TEKS = {'.py', '.sh', '.js', '.mjs', '.json', '.html', '.css', '.md'}

def salin(dari, ke):
    def abaikan(d, isi): return [n for n in isi if n in LEWATI or n in LEWATI_BERKAS or n.endswith(('.zip', '.wav')) or n.startswith('dist')]
    shutil.copytree(dari, ke, ignore=abaikan, dirs_exist_ok=True)

def ambil(proyek):
    p = Path(proyek).resolve()
    if not (p / 'web' / 'app.js').exists() or not (p / 'blender' / 'dasar.py').exists(): sys.exit(f'{p} bukan proyek peta 3D')
    baru = TEMPLAT.with_name('templat-baru'); shutil.rmtree(baru, ignore_errors=True); salin(p, baru)
    if TEMPLAT.exists(): shutil.rmtree(TEMPLAT)
    baru.rename(TEMPLAT); print('templat', sum(f.stat().st_size for f in TEMPLAT.rglob('*') if f.is_file()) // 1024, 'KB')

def mulai(a):
    T = Path(a.tujuan).resolve()
    if T.exists() and any(T.iterdir()): sys.exit(f'{T} sudah berisi. Pilih folder kosong.')
    if not re.fullmatch(r'62\d{8,13}', a.wa): sys.exit('--wa ditulis 62 lalu nomornya, angka saja, contoh 6281234567890')
    salin(TEMPLAT, T); slug = re.sub(r'[^a-z0-9]+', '-', a.nama.lower()).strip('-')
    lokal = '0' + a.wa[2:]; tampil = ' '.join([lokal[:4], lokal[4:8], lokal[8:]]).strip()
    ganti = [('Perumahan Contoh Kecamatan Kabupaten, PT Contoh', a.nama), ('Perumahan Contoh, Kecamatan, Kabupaten', f'{a.nama}, {a.alamat}'), ('Perumahan Contoh', a.nama),
             ('Perumahan-Contoh-3D', T.name), ('Perumahan Contoh', a.nama), ('perumahan-contoh', slug), ('620000000000', a.wa), ('0000 0000 0000', tampil), ('5270', str(a.port))]
    for f in T.rglob('*'):
        if f.suffix not in TEKS or not f.is_file() or 'vendor' in f.parts or 'aset' in f.parts: continue
        with open(f, encoding='utf8', newline='') as h: s = lama = h.read()
        for x, y in ganti: s = s.replace(x, y)
        s = re.sub(r'\bNamaKontak\b', lambda m: a.kontak, s)
        if s != lama:
            with open(f, 'w', encoding='utf8', newline='') as h: h.write(s)
    for d in ('sumber/osm', 'bukti', 'catatan', 'blender/hasil'): (T / d).mkdir(parents=True, exist_ok=True)
    from PIL import Image, ImageDraw, ImageFont   # pengganti sementara, bukan logo
    g = Image.new('RGBA', (640, 177), (0, 0, 0, 0)); d = ImageDraw.Draw(g); u = 84
    while u > 20 and d.textlength(a.nama, font=ImageFont.truetype('arialbd.ttf', u)) > 610: u -= 4
    d.text((12, 88), a.nama, font=ImageFont.truetype('arialbd.ttf', u), fill=(36, 60, 50, 255), anchor='lm'); g.save(T / 'web/aset/logo.webp')
    Image.new('RGBA', (2048, 1536), (255, 255, 255, 0)).save(T / 'web/aset/tekstur/papan-nama.webp')
    (T / 'RENCANA.md').write_text(RENCANA.format(nama=a.nama, alamat=a.alamat, kontak=a.kontak, nomor=tampil), encoding='utf8')
    contoh = {f.relative_to(T).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted([*(T / 'web/aset').rglob('*'), *(T / 'web/data').glob('*')]) if f.is_file() and f.name.startswith(tuple(CONTOH))}
    (T / 'contoh.json').write_text(json.dumps(contoh, indent=1), encoding='utf8')
    print(f'{T}\n{len(contoh)} berkas contoh harus diganti (contoh.json).\nLihat: cd "{T}" lalu python server.py, buka http://localhost:{a.port}')

RENCANA = '''# {nama}: tur 3D

Alamat: {alamat}. Kontak: {kontak}, {nomor}.

## Acuan terkunci
Satu berkas per bagian, dibenarkan pengguna SEBELUM dimodelkan.

| Bagian | Berkas acuan | Tanggal berkas | Dibenarkan pengguna |
|---|---|---|---|
| Tata letak dan nomor kavling | | | |
| Tipe rumah 1: foto jadi atau render, denah | | | |
| Tipe rumah 2 | | | |
| Gerbang dan kantor pemasaran | | | |
| Tempat ibadah, taman, lampu, pagar | | | |
| Logo resmi | | | |
| Brosur spek (bedah lapisan) | | | |

## Aturan isi
Harga, status unit dan bonus tidak ditampilkan kecuali diminta pengguna.

## Usulan (bukan dari acuan)

## Arahan pengguna (tanggal, kutipan, status)

## Belum diuji
'''
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--ambil': ambil(sys.argv[2]); sys.exit()
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('tujuan'); P.add_argument('nama')
    P.add_argument('--alamat', default='ALAMAT'); P.add_argument('--kontak', default='KONTAK'); P.add_argument('--wa', default='620000000000'); P.add_argument('--port', type=int, default=5290); mulai(P.parse_args())
