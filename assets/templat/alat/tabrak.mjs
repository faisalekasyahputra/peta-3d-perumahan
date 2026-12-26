// Pemeriksa tabrakan: tidak ada benda yang menembus benda lain. Dijalankan DI DALAM halaman tur (p.evaluate(tabrak, opsi)), memakai segitiga model asli.
// Sendiri: node alat/tabrak.mjs [alamat]   Dipanggil juga oleh uji-fungsi.mjs.
export async function tabrak({ cari = false } = {}) {
  const T = tur.THREE, tata = await (await fetch('aset/tata.json')).json(), SELA = .03, hasil = [], Y = new T.Vector3(0, 1, 0);
  const mat = (x, y, r = 0, z = 0) => new T.Matrix4().makeRotationY(r).setPosition(x, z, -y);
  const kum = n => tur.kawasan.kum.find(k => k.nama === n);
  // ---- segitiga tiap aset diam, dalam ruang lokalnya, dikelompokkan per petak 1 m supaya cepat ----
  const kas = {}, bentuk = n => kas[n] ||= (() => { const k = kum(n), P = [], K = new Map(), v = new T.Vector3(), semua = new T.Box3(); if (!k) return null;
    for (const b of k.tingkat[0].benda) { if (b.isLineSegments || b.userData.garis) continue; const g = b.geometry, p = g.attributes.position, ix = g.index, L = k.tingkat[0].lokal; for (let i = 0; i < (ix ? ix.count : p.count); i++) { v.fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(L); P.push(v.x, v.y, v.z); semua.expandByPoint(v); } }
    for (let i = 0; i < P.length; i += 9) for (let a = Math.floor(Math.min(P[i], P[i + 3], P[i + 6])); a <= Math.max(P[i], P[i + 3], P[i + 6]); a++) for (let c = Math.floor(Math.min(P[i + 2], P[i + 5], P[i + 8])); c <= Math.max(P[i + 2], P[i + 5], P[i + 8]); c++) { const q = a + ',' + c; K.has(q) ? K.get(q).push(i) : K.set(q, [i]); }
    return { P, K, semua, matriks: k.matriks, balik: k.matriks.map(m => m.clone().invert()) }; })();
  // ---- kotak berarah {n: nama, m: matriks, b: Box3 lokal} lawan segitiga: SAT di ruang kotak ----
  const A = new T.Vector3(), B = new T.Vector3(), C = new T.Vector3(), tri = new T.Triangle(A, B, C), pj = b => Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) / 2 + Math.hypot(b.max.x + b.min.x, b.max.z + b.min.z) / 2;
  const kena = (o, n, bukan = -1) => { const D = bentuk(n); if (!D) return null; const R = pj(o.b) + pj(D.semua), e = o.m.elements, bal = o.m.clone().invert(), t = new T.Box3();
    for (let i = 0; i < D.matriks.length; i++) { if (i === bukan) continue; const f = D.matriks[i].elements; if ((e[12] - f[12]) ** 2 + (e[14] - f[14]) ** 2 > R * R) continue;
      t.copy(o.b).applyMatrix4(D.balik[i].clone().multiply(o.m)); const x = bal.clone().multiply(D.matriks[i]), sudah = new Set();
      for (let a = Math.floor(t.min.x); a <= t.max.x; a++) for (let c = Math.floor(t.min.z); c <= t.max.z; c++) for (const j of D.K.get(a + ',' + c) || []) { if (sudah.has(j)) continue; sudah.add(j); const P = D.P;
        A.set(P[j], P[j + 1], P[j + 2]).applyMatrix4(x); B.set(P[j + 3], P[j + 4], P[j + 5]).applyMatrix4(x); C.set(P[j + 6], P[j + 7], P[j + 8]).applyMatrix4(x);
        if (o.b.intersectsTriangle(tri)) { const w = A.clone().add(B).add(C).divideScalar(3); return { i, di: [w.x, w.y, w.z].map(q => +q.toFixed(2)) }; } } } return null; };
  const sudut = o => [[0, 0], [1, 0], [1, 1], [0, 1]].map(([a, c]) => { const v = new T.Vector3(a ? o.b.max.x : o.b.min.x, 0, c ? o.b.max.z : o.b.min.z).applyMatrix4(o.m); return [v.x, v.z]; });
  const tindih = (p, q) => { const a = sudut(p), b = sudut(q); for (const S of [a, b]) for (const [i, j] of [[0, 1], [1, 2]]) { const x = S[j][0] - S[i][0], z = S[j][1] - S[i][1], f = Q => Q.map(c => c[0] * x + c[1] * z), u = f(a), v = f(b); if (Math.max(...u) <= Math.min(...v) || Math.max(...v) <= Math.min(...u)) return false; } return true; };
  // ---- ukuran asli kendaraan dan perabot; alasnya diangkat 14 cm supaya lantai dan kanstin rendah tidak dihitung ----
  const { GLTFLoader } = await import('/vendor/jsm/loaders/GLTFLoader.js'), { MeshoptDecoder } = await import('/vendor/jsm/libs/meshopt_decoder.module.js'), muat = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), uk = {};
  const kecil = b => { b.min.x += SELA; b.min.z += SELA; b.max.x -= SELA; b.max.z -= SELA; b.min.y += .14; return b; };
  for (const n of ['mobil-a', 'mobil-b', 'motor', 'sepeda']) { const g = (await muat.loadAsync('aset/' + n + '.glb')).scene; g.updateMatrixWorld(true); uk[n] = new T.Box3().setFromObject(g.getObjectByName('L0'), true); g.traverse(o => { if (o.isMesh && /^roda/.test(o.parent?.name + o.name)) uk[n].expandByObject(o, true); }); }
  const asli = Object.fromEntries(Object.entries(uk).map(([n, b]) => [n, [b.min.x, b.max.x, b.min.z, b.max.z, b.max.y].map(q => +q.toFixed(2))])); for (const n in uk) kecil(uk[n]);
  if (uk.motor) { uk['motor+orang'] = uk.motor.clone(); uk['motor+orang'].max.y = 1.6; uk['sepeda+orang'] = uk.sepeda.clone(); uk['sepeda+orang'].max.y = 1.7; }
  uk.orang = new T.Box3(new T.Vector3(-.25, .14, -.2), new T.Vector3(.25, 1.6, .2));
  const DIAM = ['azalea', 'amarilis', 'gerbang', 'mushola', 'tembok', 'gardu-taman'], KECIL = ['bangku', 'tempat-sampah', 'papan-blok', 'lampu-jalan', 'tiang-listrik'], BATANG = ['pohon-a', 'pohon-b', 'kelapa', 'cemara'];
  if (cari) { // tempat parkir yang bebas di kavling: hanya untuk menyetel tata.py
    const o = {}; for (const t of ['azalea', 'amarilis']) for (const n of ['mobil-a', 'mobil-b', 'motor']) { const h = tata.rumah.find(h => h.t === t), b = []; for (let u = -2.9; u <= 2.9; u += .1) { let v = -1; const c = Math.cos(h.r), s = Math.sin(h.r), ok = v => !DIAM.some(d => kena({ m: mat(h.x + u * c - v * s, h.y + u * s + v * c, h.r, .035), b: uk[n] }, d)); if (!ok(v)) continue; while (v < 6 && ok(v + .1)) v += .1; if (v > 0) b.push([+u.toFixed(1), +v.toFixed(1)]); } o[t + ' ' + n] = b; } return { asli, bebas: o }; }
  const lapor = (o, k, x) => hasil.push(o.n + ' x ' + k + ' di ' + [o.m.elements[12], -o.m.elements[14]].map(v => v.toFixed(1)) + (x?.di ? ' titik ' + x.di : '')), benda = [];
  // 1. kendaraan parkir
  (tur.warga.parkir || []).forEach((p, i) => benda.push({ n: 'parkir ' + p.model + ' #' + i, m: mat(p.x, p.y, p.arah, p.z), b: uk[p.model] })); const nParkir = benda.length;
  // 2. perabot, lampu, tiang (kotak dari modelnya) dan batang pohon
  for (const n of KECIL) { const D = bentuk(n); if (!D) continue; const b = D.semua.clone(); if (/lampu|tiang/.test(n)) b.set(new T.Vector3(-.12, 0, -.12), new T.Vector3(.12, 3, .12)); kecil(b); for (const k of tur.kawasan.kum.filter(k => k.nama === n)) k.matriks.forEach((m, i) => benda.push({ n: n + ' #' + i, m, b })); }
  for (const n of BATANG) kum(n)?.matriks.forEach((m, i) => benda.push({ n: n + ' #' + i, m, b: new T.Box3(new T.Vector3(-.16, .3, -.16), new T.Vector3(.16, 2, .16)) }));
  for (const o of benda) for (const d of DIAM) { const x = kena(o, d); if (x && !(o.n === 'lampu-jalan #0' && d === 'gerbang')) // lampu ini memang tertanam di bak tanaman gerbang
      lapor(o, d + ' #' + x.i, x); }
  const dekat = (p, q, r) => (p.m.elements[12] - q.m.elements[12]) ** 2 + (p.m.elements[14] - q.m.elements[14]) ** 2 < r * r;
  for (let i = 0; i < benda.length; i++) for (let j = i + 1; j < benda.length; j++) if (dekat(benda[i], benda[j], 6) && tindih(benda[i], benda[j])) lapor(benda[i], benda[j].n);
  // 3. rumah lawan rumah: kavling boleh bersinggungan, tidak boleh bertumpuk lebih dari 12 cm
  const kav = tata.rumah.map(h => { const w = h.t === 'azalea' ? 3 : 2.9, d = h.t === 'azalea' ? 11 : 13; return { n: h.blok + ' ' + h.no, m: mat(h.x, h.y, h.r), b: new T.Box3(new T.Vector3(-w + .06, 0, -d + .06), new T.Vector3(w - .06, 3, -.06)) }; });
  for (let i = 0; i < kav.length; i++) for (let j = i + 1; j < kav.length; j++) if (dekat(kav[i], kav[j], 20) && tindih(kav[i], kav[j])) lapor(kav[i], kav[j].n);
  // 4. yang bergerak: satu putaran penuh tiap jalur, dicuplik 0,4 m, lawan bangunan, perabot, batang pohon dan kendaraan parkir
  for (const a of tur.warga.tokoh) { const lihat = new Set(), b = a.jenis === 'orang' ? uk.orang : uk[a.model] && a.jenis !== 'mobil' ? uk[a.model + '+orang'] : uk[a.model]; if (!a.jl) continue;
    for (let s = 0; s < a.jl.pj; s += .4) { const p = a.pose(s), o = { n: 'jalur ' + a.model + ' #' + a.i, m: mat(p.x, p.y, p.r), b }; for (const d of DIAM) if (!lihat.has(d)) { const x = kena(o, d); if (x) lihat.add(d), lapor(o, d + ' #' + x.i, x); } for (const q of benda) if (!lihat.has(q.n) && dekat(o, q, 6) && tindih(o, q)) lihat.add(q.n), lapor(o, q.n); } }
  // kendaraan tetap di perkerasan, pohon tidak tumbuh di jalan
  const { dalam } = await import('/modul/kawasan.js'), jalan = q => [...tata.paving, tata.desa, ...(tata.kerikil ? [tata.kerikil] : [])].some(P => dalam(q, P)) && !tata.hijau.some(P => dalam(q, P));
  for (const a of tur.warga.tokoh) if (a.jl) for (let s = 0; s < a.jl.pj; s += .5) { const p = a.pose(s), m = mat(p.x, p.y, p.r), b = a.jenis === 'orang' ? uk.orang : uk[a.model]; if (!sudut({ m, b }).every(([x, z]) => jalan([x, -z]))) { hasil.push(`jalur ${a.model} #${a.i} keluar jalan di ${p.x.toFixed(1)},${p.y.toFixed(1)}`); break; } }
  for (const o of benda) if (BATANG.some(n => o.n.startsWith(n))) { const q = [o.m.elements[12], -o.m.elements[14]]; if (jalan(q)) hasil.push(o.n + ' tumbuh di jalan ' + q.map(v => v.toFixed(1))); }
  // 5. mengambang atau tenggelam: roda kendaraan parkir tepat di lantai modelnya
  const sinar = new T.Raycaster(), L = new T.Vector3(); for (const p of tur.warga.parkir || []) { const D = p.rumah && bentuk(p.rumah); if (!D) continue; L.set(p.x, 3, -p.y); let lantai = 0; for (let i = 0; i < D.matriks.length; i++) { const f = D.matriks[i].elements; if (Math.hypot(f[12] - L.x, f[14] - L.z) > 9) continue; const c = new T.Vector3(p.x, .5, -p.y).applyMatrix4(D.balik[i]); for (const j of D.K.get(Math.floor(c.x) + ',' + Math.floor(c.z)) || []) { const r = new T.Ray(c.clone(), new T.Vector3(0, -1, 0)).intersectTriangle(A.fromArray(D.P, j), B.fromArray(D.P, j + 3), C.fromArray(D.P, j + 6), false, new T.Vector3()); if (r) lantai = Math.max(lantai, r.y); } } if (Math.abs(lantai - (p.z || 0)) > .03) hasil.push(`parkir ${p.model} di ${p.x},${p.y}: roda ${p.z || 0} m, lantai ${lantai.toFixed(3)} m`); }
  // 6. yang bergerak lawan yang bergerak: lalu lintas dijalankan 15 menit
  { const k = tur.kamera, y = k.position.y, W = tur.warga, L = W.tokoh.filter(t => t.jl), sudah = new Set(), kotak = t => ({ n: t.model + ' #' + t.i, m: mat(t.x, t.y, t.r), b: t.jenis === 'orang' ? uk.orang : uk[t.model] }); k.position.y = 500; k.updateMatrixWorld();
    for (let i = 0; i < 6000; i++) { W.perbarui(.1, k); W.perbarui(.05, k); for (let a = 0; a < L.length; a++) for (let b = a + 1; b < L.length; b++) { const q = a * 99 + b; if (sudah.has(q) || Math.hypot(L[a].x - L[b].x, L[a].y - L[b].y) > 4) continue; const A = kotak(L[a]); if (tindih(A, kotak(L[b]))) { sudah.add(q); lapor(A, L[b].model + ' #' + L[b].i + ' (bergerak)'); } } }
    k.position.y = y; k.updateMatrixWorld(); }
  return { hasil, jumlah: { parkir: nParkir, benda: benda.length, rumah: kav.length, jalur: tur.warga.tokoh.length }, asli };
}

if (process.argv?.[1]?.endsWith('tabrak.mjs')) {
  const { createRequire } = await import('module'), { execSync } = await import('child_process'), { join } = await import('path');
  const pw = createRequire(join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright'), b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage();
  await p.goto((process.argv.find(a => /^http/.test(a)) || 'http://localhost:5270/') + '?ui=tamu&uji'); await p.waitForFunction(() => document.body.dataset.siap, null, { timeout: 90000 });
  const h = await p.evaluate(tabrak, { cari: process.argv.includes('--cari') }); console.log(JSON.stringify(h, null, 1).replace(/\n\s+(?=[-\d\]])/g, ' ')); await b.close(); process.exit(h.hasil?.length ? 1 : 0);
}
