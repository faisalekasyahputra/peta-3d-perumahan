"""Mengolah sumber/osm/ (tanpa jaringan) -> web/aset/sekitar.json dan bukti/sekitar.png. Jalankan: python alat/sekitar.py
Koordinat keluaran = bingkai kawasan (meter, nol di mulut jalan utama, +y ke dalam). Penjelasan: catatan/sekitar.md"""
import glob, json, math, os, re
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize
from scipy.spatial import cKDTree

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); j = lambda p: json.load(open(os.path.join(D, p), encoding='utf8'))
tata, osm, foto = j('web/aset/tata.json'), j('sumber/osm/overpass-kawasan.json')['elements'], j('sumber/osm/sikumbang-koordinat.json')
RADIUS, LAT0, LON0 = 900, *foto['fotoGerbang']
MLAT, MLON = 110574 + 0.0, 111320 * math.cos(math.radians(LAT0))     # meter per derajat di lintang ini
enu = lambda lon, lat: ((lon - LON0) * MLON, (lat - LAT0) * MLAT)       # timur, utara dari titik foto gerbang
rot = lambda P, a: np.asarray(P, float) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])   # putar melawan jarum jam
def rapat(P, l):                                                       # titik antara tiap l meter
    P = np.asarray(P, float); S = [P[:1]]
    for a, b in zip(P[:-1], P[1:]): n = max(1, math.ceil(math.dist(a, b) / l)); S.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.concatenate(S)
def dalam(p, P):
    c = False
    for (a, b), (x, y) in zip(P[-1:] + P[:-1], P):
        if (b > p[1]) != (y > p[1]) and p[0] < (x - a) * (p[1] - b) / (y - b) + a: c = not c
    return c

# 1. cocokkan jalan desa siteplan dengan jaringan jalan OSM
geom = lambda e: [enu(p['lon'], p['lat']) for p in e['geometry']]
jalanE = [(e, geom(e)) for e in osm if 'highway' in e.get('tags', {})]
n = len(tata['desa']) // 2; tengah = (np.array(tata['desa'][:n]) + np.array(tata['desa'][:n - 1:-1])) / 2     # sumbu jalan desa kita
pohon = cKDTree(np.concatenate([rapat(g, 3) for _, g in jalanE]))
M = rapat(tengah, 4); U = tata['utara']
def galat(v, bentuk=False):
    d = pohon.query(rot(M, -U + v[2]) + v[:2])[0]; return d if bentuk else float(np.sqrt((np.minimum(d, 60) ** 2).mean()))
calon = []
for dr in np.radians([-6, 0, 6]):
    for x in range(-700, 701, 20):
        for y in range(-700, 701, 20): calon.append((galat((x, y, dr)), x, y, dr))
calon.sort(); beda = []
for c in calon[:400]:
    if len(beda) == 5: break
    r = minimize(lambda v: galat((v[0], v[1], v[2] / 100)), (c[1], c[2], c[3] * 100), method='Nelder-Mead', options={'xatol': .05, 'fatol': 1e-3}); v = (r.x[0], r.x[1], r.x[2] / 100)
    if abs(v[2]) < .2 and all(math.dist(v[:2], b[1][:2]) > 40 for b in beda): beda.append((r.fun, v))
beda.sort()
print('calon cocok (rms m, timur, utara, selisih putaran derajat):'); [print('  %.1f' % f, np.round(v[:2], 1), round(math.degrees(v[2]), 1)) for f, v in beda]
r = minimize(lambda v: galat((*v, 0)), beda[0][1][:2], method='Nelder-Mead'); GX, GY = r.x        # rotasi dikunci ke tata.json (panah utara siteplan)
d = galat((GX, GY, 0), True); lat, lon = LAT0 + GY / MLAT, LON0 + GX / MLON; ke = lambda P: rot(np.asarray(P, float) - (GX, GY), U); fg = ke([(0, 0)])[0]
print(f'mulut jalan utama {lat:.6f},{lon:.6f}; rms {r.fun:.1f} m, terjauh {d.max():.1f} m; foto gerbang SIKUMBANG di kawasan {fg.round(1)}')

# 2. jalan: potong radius, buang yang bertumpuk dengan kawasan
LEBAR = dict(secondary=7, unclassified=5, residential=4, living_street=3.5, service=3)     # perkiraan, OSM di sini tidak mencatat lebar
rumah = [(h['x'], h['y'], math.cos(h['r']), math.sin(h['r']), 13 if h['t'] == 'amarilis' else 11) for h in tata['rumah']]
inti = np.concatenate([rapat(P + P[:1], 4) for P in tata['paving']]); pInti, pDesa = cKDTree(inti), cKDTree(rapat(tengah, 1))
def kena(p, m=3):
    if pDesa.query(p)[0] < 9 or pInti.query(p)[0] < m or any(dalam(p, P) for P in tata['paving']): return True
    for x, y, c, s, t in rumah:
        dx, dy = p[0] - x, p[1] - y
        if abs(dx * c + dy * s) < 3 + m and -m < -dx * s + dy * c < t + m: return True
    return False
def ringkas(P, tol=.6):                                                 # Douglas-Peucker
    if len(P) < 3: return list(P)
    a, b = P[0], P[-1]; u = b - a; q = np.abs(u[0] * (P[:, 1] - a[1]) - u[1] * (P[:, 0] - a[0])) / (np.hypot(*u) or 1); i = int(q.argmax())
    return [a, b] if q[i] < tol else ringkas(P[:i + 1], tol)[:-1] + ringkas(P[i:], tol)
bulat = lambda P: [[round(float(x), 1), round(float(y), 1)] for x, y in P]
jalan, dipotong = [], 0
for e, g in jalanE:
    P = rapat(ke(g), 2); ok = np.hypot(*(P.T)) < RADIUS; k = np.array([o and not kena(p) for o, p in zip(ok, P)]); dipotong += bool((ok & ~k).any())
    i = 0
    while i < len(P):
        if not k[i]: i += 1; continue
        a = i
        while i < len(P) and k[i]: i += 1
        S = P[a:i]
        if len(S) < 5: continue
        for sisi in (0, -1):                                           # ujung yang terpotong oleh jalan desa disambung ke sumbunya
            if (sisi == 0 and a > 0) or (sisi == -1 and i < len(P)):
                q, w = pDesa.query(S[sisi])
                if q < 14: S = np.concatenate([[pDesa.data[w]], S]) if sisi == 0 else np.concatenate([S, [pDesa.data[w]]])
        jalan.append(dict(id=e['id'], kelas=e['tags']['highway'], lebar=LEBAR.get(e['tags']['highway'], 3), titik=bulat(ringkas(S)), **({'nama': e['tags']['name']} if 'name' in e['tags'] else {})))

# 3. bangunan dan lahan apa adanya dari OSM
bangunan, lahan, bentrok = [], [], 0
for e in osm:
    t = e.get('tags', {})
    if e['type'] != 'way' or 'highway' in t: continue
    P = ke(geom(e)); dekat = np.hypot(*P.T).min()
    if 'building' in t:
        if dekat > RADIUS: continue
        if any(kena(p, 1) for p in P): bentrok += 1; continue
        m = re.match(r'[\d.]+', t.get('height', '')); tinggi = float(m[0]) if m else 3.2 * float(t.get('building:levels', 1) or 1)
        bangunan.append(dict(id=e['id'], tinggi=round(tinggi, 1), tapak=bulat(P[:-1])))
    elif dekat < RADIUS: lahan.append(dict(id=e['id'], jenis=t.get('landuse') or t.get('natural') or t.get('waterway') or t.get('leisure') or t.get('amenity'), titik=bulat(ringkas(P, 1.5) if (P[0] != P[-1]).any() else ringkas(P[:len(P) // 2 + 1], 1.5)[:-1] + ringkas(P[len(P) // 2:], 1.5))))

# 4. ketinggian SRTM (petak terrarium z13) relatif terhadap mulut jalan utama
F = [(int(a), int(b), f) for f in glob.glob(os.path.join(D, 'sumber/osm/terrarium-13-*.png')) for a, b in [re.search(r'13-(\d+)-(\d+)', f).groups()]]
x0, y0 = min(f[0] for f in F), min(f[1] for f in F); H = np.zeros(((max(f[1] for f in F) - y0 + 1) * 256, (max(f[0] for f in F) - x0 + 1) * 256))
for x, y, f in F: a = np.asarray(Image.open(f).convert('RGB'), float); H[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
H = gaussian_filter(H, 2.2)                                             # sekitar 42 m: meredam pohon dan derau SRTM 30 m
def ketinggian(P):                                                      # P kawasan -> meter di atas laut
    q = rot(P, -U) + (GX, GY); lo, la = LON0 + q[:, 0] / MLON, np.radians(LAT0 + q[:, 1] / MLAT); N = 2 ** 13 * 256
    return map_coordinates(H, [(1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * N - y0 * 256 - .5, (lo + 180) / 360 * N - x0 * 256 - .5], order=1, mode='nearest')
LANGKAH, SETENGAH = 80, 1760; s = np.arange(-SETENGAH, SETENGAH + 1, LANGKAH); gx, gy = np.meshgrid(s, s + 80); nol = float(ketinggian(np.zeros((1, 2)))[0])
Z = (ketinggian(np.stack([gx.ravel(), gy.ravel()], 1)) - nol).round().astype(int)
hasil = dict(atribusi='© OpenStreetMap contributors', atribusi_ketinggian='SRTM courtesy of the U.S. Geological Survey', lisensi='ODbL 1.0', data_per='2026-12-25', asal=dict(lat=round(lat, 6), lon=round(lon, 6), utara=U, mdpl=round(nol), rms_m=round(r.fun, 1)),
             jalan=jalan, bangunan=bangunan, lahan=lahan, ketinggian=dict(x0=int(s[0]), y0=int(s[0] + 80), langkah=LANGKAH, nx=len(s), ny=len(s), z=Z.tolist()))
keluar = os.path.join(D, 'web/aset/sekitar.json'); json.dump(hasil, open(keluar, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print('jalan', len(jalan), dict(Counter(e['kelas'] for e in jalan)), 'terpotong kawasan', dipotong, '| bangunan', len(bangunan), 'dibuang', bentrok, '| lahan', dict(Counter(e['jenis'] for e in lahan)), '| tinggi relatif', Z.min(), Z.max(), '| KB', round(os.path.getsize(keluar) / 1024, 1))
assert os.path.getsize(keluar) < 150e3 and not any(kena(p, 1) and pDesa.query(p)[0] > 9 for q in jalan for p in rapat(q['titik'], 2)), 'jalan OSM menumpuk kawasan'

# 5. bukti: kiri radius penuh, kanan dekat dengan garis OSM asli (merah) di atas tata.json
from PIL import ImageFont
W = Image.new('RGB', (2000, 1060), (236, 236, 228)); fon = ImageFont.truetype('arial.ttf', 20)
def peta(ox, k, cx, cy, asli):
    I = Image.new('RGB', (990, 990), (222, 228, 208)); g = ImageDraw.Draw(I); f = lambda p: (495 + (p[0] - cx) * k, 495 - (p[1] - cy) * k)
    if not asli:
        for iy in range(len(s)):
            for ix in range(len(s)): h = max(-40, min(160, int(Z[iy * len(s) + ix]))); a, b = f((s[ix] - 40, s[iy] + 120)); g.rectangle((a, b, a + 80 * k, b + 80 * k), fill=(200 + h // 4, 215 - h // 2, 180 - h // 2))
    for l in lahan: P = [f(p) for p in l['titik']]; g.line(P + ([] if l['jenis'] == 'stream' else P[:1]), fill=dict(stream=(40, 110, 220), residential=(190, 120, 40)).get(l['jenis'], (60, 140, 50)), width=3)
    for q in jalan: g.line([f(p) for p in q['titik']], fill=(90, 90, 95), width=max(2, int(q['lebar'] * k)))
    for P in tata['paving']: g.polygon([f(p) for p in P], fill=(190, 170, 150))
    g.polygon([f(p) for p in tata['desa']], fill=(40, 90, 200))
    for x, y, c, q, t in rumah: g.polygon([f((x + u * c - v * q, y + u * q + v * c)) for u, v in ((-3, 0), (3, 0), (3, t), (-3, t))], fill=(225, 130, 110))
    for b in bangunan: g.polygon([f(p) for p in b['tapak']], fill=(170, 20, 20), outline=(90, 0, 0))
    if asli:
        for _, G in jalanE: g.line([f(p) for p in ke(G)], fill=(220, 30, 30), width=2)
        for nm in ('fotoGerbang', 'fotoTengah', 'fotoContoh'): x, y = f(ke([enu(foto[nm][1], foto[nm][0])])[0]); g.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(250, 210, 0), outline=(0, 0, 0))
    else:
        for R_ in (RADIUS,): a, b = f((-R_, R_)), f((R_, -R_)); g.ellipse((*a, *b), outline=(0, 0, 0))
    x, y = f((0, 0)); g.line((x - 9, y, x + 9, y), fill=(0, 0, 0), width=2); g.line((x, y - 9, x, y + 9), fill=(0, 0, 0), width=2)
    u = np.array([-math.sin(U), math.cos(U)]); g.line((60, 90, 60 + u[0] * 60, 90 - u[1] * 60), fill=(0, 0, 0), width=4); g.text((60 + u[0] * 80 - 7, 90 - u[1] * 80 - 11), 'U', fill=(0, 0, 0), font=fon)
    m = 200 if k < 1 else 50; g.line((40, 960, 40 + m * k, 960), fill=(0, 0, 0), width=4); g.text((40, 930), f'{m} m', fill=(0, 0, 0), font=fon); W.paste(I, (ox, 60))
peta(5, .52, 0, 0, False); peta(1005, 2.6, 60, 90, True); g = ImageDraw.Draw(W)
g.text((10, 8), 'Radius 900 m: jalan OSM (abu), bangunan OSM (merah), batas lahan OSM, ketinggian SRTM', fill=(0, 0, 0), font=fon); g.text((1010, 8), 'Dekat: jalan desa siteplan (biru), garis OSM asli (merah), foto SIKUMBANG (kuning)', fill=(0, 0, 0), font=fon)
g.text((10, 32), '© OpenStreetMap contributors. SRTM: U.S. Geological Survey', fill=(70, 70, 70), font=fon); W.save(os.path.join(D, 'bukti/sekitar.png'))
