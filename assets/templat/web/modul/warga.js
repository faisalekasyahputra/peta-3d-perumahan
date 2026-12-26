// Warga dan kendaraan: berjalan mengikuti jalur, langkah dan putaran roda dihitung dari jarak tempuh sehingga tidak meluncur.
// buatWarga(THREE, muat, tata, {bahan, ringan}) -> {grup, perbarui(dt, kamera), jumlah}. Koordinat tata: x, y kawasan (web: x, z=-y); arah dalam radian, 0 = menghadap -y.
import { clone as klonTulang } from '../vendor/jsm/utils/SkeletonUtils.js';

const PEJALAN = ['orang-ibu', 'orang-bapak', 'orang-anak-perempuan', 'orang-remaja', 'orang-anak-laki'];
const MOBIL = ['mobil-a', 'mobil-b'];
const JENIS = { // laju m/dtk, jarak sumbu, jari belokan, roda, panjang x lebar bayangan
  orang: { laju: 1.1, sumbu: .3, belok: .8, bayang: [.62, .54] },
  mobil: { laju: 4.0, sumbu: 2.6, belok: 4.5, roda: .305, bayang: [2.25, 4.75] },
  motor: { laju: 4.4, sumbu: 1.24, belok: 3, roda: .245, bayang: [.74, 2.1] },
  sepeda: { laju: 2.8, sumbu: 1.05, belok: 2.2, roda: .335, bayang: [.55, 2.0] },
};
const CAT = [0xe9eaea, 0xb9bcbf, 0x2b2e33, 0x5b1518, 0x1f3350, 0xdfe0dd, 0x6a7076, 0x24453c];
const CAT_MOTOR = [0xb3121b, 0xeef0f0, 0x4f9e1c, 0x1c4fa3, 0x17181b, 0xd8611a]; // digilir supaya yang berdekatan tidak sewarna
const LANGKAH_KAYUH = 3.7;
const acak = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const jepit = (x, a, b) => Math.min(b, Math.max(a, x)), halus = (a, b, x) => { const t = jepit((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const beda = (a, b) => { const d = (a - b) % (2 * Math.PI); return d > Math.PI ? d - 2 * Math.PI : d < -Math.PI ? d + 2 * Math.PI : d; };

/** Garis patah menjadi lintasan mulus: sudut dibulatkan, dicuplik rata, laju dibatasi menurut tikungan. */
export function buatLintasan(titik, putar, belok, laju, D = .2) {
  const P = titik.filter((p, i) => !i || Math.hypot(p[0] - titik[i - 1][0], p[1] - titik[i - 1][1]) > .01);
  if (putar && P.length > 2 && Math.hypot(P[0][0] - P.at(-1)[0], P[0][1] - P.at(-1)[1]) < .01) P.pop();
  const n = P.length, tutup = putar && n > 2, G = [];
  for (let i = 0; i < n; i++) {
    const p = P[i]; if (!tutup && (i === 0 || i === n - 1)) { G.push(p); continue; }
    const a = P[(i + n - 1) % n], b = P[(i + 1) % n], la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]);
    const cos = jepit(((a[0] - p[0]) * (b[0] - p[0]) + (a[1] - p[1]) * (b[1] - p[1])) / (la * lb), -1, 1), q = Math.min(belok / Math.max(.15, Math.tan(Math.acos(cos) / 2)), la * .49, lb * .49);
    const A = [p[0] + (a[0] - p[0]) / la * q, p[1] + (a[1] - p[1]) / la * q], B = [p[0] + (b[0] - p[0]) / lb * q, p[1] + (b[1] - p[1]) / lb * q];
    for (let k = 0; k <= 12; k++) { const t = k / 12, u = 1 - t; G.push([u * u * A[0] + 2 * u * t * p[0] + t * t * B[0], u * u * A[1] + 2 * u * t * p[1] + t * t * B[1]]); }
  }
  if (tutup) G.push(G[0]);
  const J = [0]; for (let i = 1; i < G.length; i++) J.push(J[i - 1] + Math.hypot(G[i][0] - G[i - 1][0], G[i][1] - G[i - 1][1]));
  const pj = J.at(-1), N = Math.max(1, Math.round(pj / D)), d = pj / N, X = new Float32Array(N + 1), Y = new Float32Array(N + 1), L = new Float32Array(N + 1);
  for (let i = 0, k = 0; i <= N; i++) { const s = i * d; while (k < J.length - 2 && J[k + 1] < s) k++; const t = J[k + 1] > J[k] ? jepit((s - J[k]) / (J[k + 1] - J[k]), 0, 1) : 0; X[i] = G[k][0] + (G[k + 1]?.[0] - G[k][0] || 0) * t; Y[i] = G[k][1] + (G[k + 1]?.[1] - G[k][1] || 0) * t; }
  const m = Math.max(1, Math.round(.8 / d)), ix = i => tutup ? ((i % N) + N) % N : jepit(i, 0, N);
  for (let i = 0; i <= N; i++) { const a = ix(i - m), b = ix(i + m), h1 = Math.atan2(Y[ix(i)] - Y[a], X[ix(i)] - X[a]), h2 = Math.atan2(Y[b] - Y[ix(i)], X[b] - X[ix(i)]), k = Math.abs(beda(h2, h1)) / (m * d); L[i] = Math.min(laju, Math.sqrt(1.5 / Math.max(k, 1e-4))); }
  for (let r = 0; r < (tutup ? 2 : 1); r++) { // percepatan dan rem yang wajar
    for (let i = 1; i <= N; i++) L[i] = Math.min(L[i], Math.sqrt(L[i - 1] ** 2 + 2 * 1.1 * d)); for (let i = N - 1; i >= 0; i--) L[i] = Math.min(L[i], Math.sqrt(L[i + 1] ** 2 + 2 * 1.3 * d));
    if (tutup) L[0] = L[N] = Math.min(L[0], L[N]);
  }
  const ambil = (A, s) => { let f = s / d; f = tutup ? ((f % N) + N) % N : jepit(f, 0, N); const i = Math.min(N - 1, Math.floor(f)); return A[i] + (A[i + 1] - A[i]) * (f - i); };
  return { pj, tutup, x: s => ambil(X, s), y: s => ambil(Y, s), laju: s => ambil(L, s) };
}

export async function buatWarga(THREE, muat, tata, { bahan = null, ringan = false } = {}) {
  const grup = new THREE.Group(); grup.name = 'warga';
  const jalur = tata.jalur || [], parkir = tata.parkir || [];
  let iO = 0, iM = 0;
  const rencana = jalur.map((j, i) => ({ j, i, model: j.model || (j.jenis === 'orang' ? PEJALAN[iO++ % 5] : j.jenis === 'mobil' ? MOBIL[iM++ % 2] : j.jenis) }));
  let iP = 1;
  const rParkir = parkir.map((p, i) => ({ p, model: p.model || (p.jenis === 'mobil' ? MOBIL[acak(i * 3.1 + 5) < .5 ? 0 : 1] : p.jenis), warna: p.warna ?? (p.jenis === 'motor' ? CAT_MOTOR[iP++ % CAT_MOTOR.length] : CAT[Math.floor(acak(i + 2.3) * CAT.length)]) }));
  const perlu = new Set([...rencana, ...rParkir].map(r => r.model)); for (const { j } of rencana) if (j.jenis === 'motor' || j.jenis === 'sepeda') perlu.add('orang-pengendara-' + j.jenis);
  if (iO) perlu.add('orang-remaja');
  const aset = Object.fromEntries(await Promise.all([...perlu].map(async n => [n, await muat(n)])));

  // ---- bahan: pakai pabrik induk bila ada, kalau tidak material dari GLB ----
  const kas = new Map();
  function bahanOrang(m, corak) {
    const k = 'o' + m.name + corak; if (kas.has(k)) return kas.get(k);
    if (m.name === 'kaca' || m.name === 'karet') { const b = bahan ? bahan(m.name) : m; kas.set(k, b); return b; }
    const b = bahan ? bahan('cat_mobil', null, 'warga' + k) : m.clone(); // variasi warna dunia dimatikan: tokoh bergerak
    b.name = m.name; b.vertexColors = true; b.metalness = 0; b.envMapIntensity = .35; b.roughness = m.name === 'kulit' ? .58 : .88; b.color.set(m.name === 'kain' && corak ? [0xffffff, 0xd9c7b4, 0xb9c4d8, 0xc8d6c0][corak % 4] : 0xffffff); kas.set(k, b); return b;
  }
  function bahanMobil(m, warna) {
    if (m.name !== 'cat_mobil') return bahan ? bahan(m.name) : m;
    const k = 'c' + warna; if (kas.has(k)) return kas.get(k); const b = bahan ? bahan('cat_mobil', null, 'w' + k) : m.clone(); b.name = 'cat_mobil'; b.color.set(warna); kas.set(k, b); return b;
  }

  // ---- bayangan bulat lembut ----
  const nB = 64, px = new Uint8Array(nB * nB * 4); for (let i = 0; i < nB * nB; i++) { const u = (i % nB + .5) / nB * 2 - 1, v = (Math.floor(i / nB) + .5) / nB * 2 - 1, r = (Math.abs(u) ** 2.6 + Math.abs(v) ** 2.6) ** (1 / 2.6); px[i * 4 + 3] = 255 * (1 - halus(.42, 1, r)); }
  const tB = new THREE.DataTexture(px, nB, nB); tB.magFilter = THREE.LinearFilter; tB.minFilter = THREE.LinearMipmapLinearFilter; tB.generateMipmaps = true; tB.needsUpdate = true;
  const gB = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), bayang = new THREE.InstancedMesh(gB, new THREE.MeshBasicMaterial({ map: tB, color: 0x000000, transparent: true, opacity: .5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), Math.max(1, jalur.length + parkir.length + 2));
  bayang.name = 'bayang'; bayang.frustumCulled = false; bayang.renderOrder = 1; bayang.count = jalur.length + parkir.length + 2; grup.add(bayang);
  const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q = new THREE.Quaternion(), QX = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), SY = new THREE.Vector3(0, 1, 0), SX = new THREE.Vector3(1, 0, 0);
  const aturBayang = (i, x, z, r, [l, p], y = .012) => bayang.setMatrixAt(i, M.compose(P.set(x, y, z), Q.setFromAxisAngle(SY, r), S.set(l, 1, p)));

  const slot = [0, 1].map(i => jalur.length + parkir.length + i), diambil = new Set(); for (const i of slot) aturBayang(i, 0, 0, 0, [0, 0]); // bayangan pemilik yang turun; kendaraan parkir yang sedang dipakai

  // ---- kendaraan parkir: InstancedMesh per model, yang dekat rinci ----
  const kumpulan = [];
  for (const nama of new Set(rParkir.map(r => r.model))) {
    const isi = rParkir.map((r, i) => ({ ...r, i })).filter(r => r.model === nama), akar = aset[nama].scene; akar.updateMatrixWorld(true);
    const mat = isi.map(({ p, i }) => { const x = p.x, z = -p.y, r = p.arah || 0; aturBayang(jalur.length + i, x, z, r, JENIS[p.jenis].bayang, (p.z || 0) + .012); return new THREE.Matrix4().compose(new THREE.Vector3(x, p.z || 0, z), new THREE.Quaternion().setFromAxisAngle(SY, r), new THREE.Vector3(1, 1, 1)); });
    const tingkat = lod => { const O = []; akar.getObjectByName(lod).traverse(o => { if (!o.isMesh) return; const m = new THREE.InstancedMesh(o.geometry, bahanMobil(o.material, 0xffffff), isi.length); m.frustumCulled = false; m.receiveShadow = true; m.userData.lokal = o.matrixWorld.clone(); m.userData.cat = o.material.name === 'cat_mobil'; m.count = 0; if (m.userData.cat) m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(isi.length * 3).fill(1), 3); O.push(m); grup.add(m); }); return O; };
    kumpulan.push({ isi, mat, dekat: tingkat('L0'), jauh: tingkat('L1'), warna: isi.map(r => new THREE.Color(r.warna)) });
  }
  let angin = null; const mA = new THREE.Matrix4(); const posL = new THREE.Vector3(1e9, 0, 0), JARAK = ringan ? 13 : 24, MAKS = ringan ? 2 : 6;
  function aturParkir(k) {
    if (!angin && posL.distanceToSquared(k) < 1) return; posL.copy(k); if (angin) posL.x = 1e9;
    for (const c of kumpulan) { const A = c.mat.map(m => angin?.(m.elements[12], m.elements[14], mA) ? mA.clone().multiply(m) : m); c.isi.forEach(({ p, i }, n) => { if (!diambil.has(i)) aturBayang(jalur.length + i, p.x, -p.y, p.arah || 0, A[n] === c.mat[n] ? JENIS[p.jenis].bayang : [0, 0], (p.z || 0) + .012); });
      const u = c.mat.map((m, i) => [i, Math.hypot(m.elements[12] - k.x, k.y, m.elements[14] - k.z)]).filter(([i]) => !diambil.has(c.isi[i].i)).sort((a, b) => a[1] - b[1]); let nd = 0; while (nd < Math.min(MAKS, u.length) && u[nd][1] < JARAK) nd++;
      for (const [O, D] of [[c.dekat, u.slice(0, nd)], [c.jauh, u.slice(nd)]]) for (const o of O) { D.forEach(([i], n) => { o.setMatrixAt(n, M.multiplyMatrices(A[i], o.userData.lokal)); if (o.userData.cat) o.instanceColor.setXYZ(n, c.warna[i].r, c.warna[i].g, c.warna[i].b); }); o.count = D.length; o.visible = D.length > 0; o.instanceMatrix.needsUpdate = true; if (o.userData.cat) o.instanceColor.needsUpdate = true; }
    }
  }

  // ---- tokoh bergerak ----
  function buatOrang(nama, corak) {
    const g = aset[nama], akar = klonTulang(g.scene), mix = new THREE.AnimationMixer(akar), aksi = {}, info = {}; let sapu = null;
    akar.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.receiveShadow = true; o.material = bahanOrang(o.material, corak); } if (o.name === 'alat_sapu') sapu = o; if (o.userData.langkah) info.langkah = o.userData.langkah; if (o.userData.langkah_lari) info.lari = o.userData.langkah_lari; });
    for (const k of g.animations) { const a = aksi[k.name] = mix.clipAction(k); a.play(); a.setEffectiveWeight(0); }
    if (!aksi.lambai && PEJALAN.includes(nama)) { const a = aksi.lambai = mix.clipAction(aset['orang-remaja'].animations.find(k => k.name === 'lambai')); a.play(); a.setEffectiveWeight(0); } // Bapak tidak punya lambaian sendiri
    if (sapu) sapu.visible = false;
    return { akar, mix, aksi, sapu, langkah: info.langkah || 1.2, lari: info.lari, L0: akar.getObjectByName('L0'), L1: akar.getObjectByName('L1') };
  }
  function buatKendaraan(nama, warna) {
    const akar = aset[nama].scene.clone(true), putar = []; let engkol = null; const pedal = [];
    akar.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.material = bahanMobil(o.material, warna); } if (/^roda_/.test(o.name)) putar.push([o, o.quaternion.clone()]); if (o.name === 'engkol') engkol = [o, o.quaternion.clone()]; if (/^pedal_/.test(o.name)) pedal.push([o, o.quaternion.clone()]); });
    return { akar, putar, engkol, pedal, L0: akar.getObjectByName('L0'), L1: akar.getObjectByName('L1') };
  }
  const tokoh = rencana.map(({ j, i, model }) => {
    const J = JENIS[j.jenis], a = { jenis: j.jenis, J, i, model, pose: s => pose(a, s), badan: new THREE.Group(), v: 0, fase: acak(i + .7), maju: 1, sapa: 0, tahan: false, t: acak(i) * 9 };
    if (j.jenis === 'orang') { a.orang = buatOrang(model, Math.floor(i / 5) % 4); const k = a.orang.aksi.jalan.getClip().duration; a.laju = a.orang.langkah / k * (.92 + acak(i * 1.7) * .16); a.klip = j.klip; }
    else {
      a.laju = J.laju * (.92 + acak(i) * .16); a.kend = buatKendaraan(model, j.warna ?? (j.jenis === 'motor' ? CAT_MOTOR[(i + 5) % CAT_MOTOR.length] : CAT[(i * 3 + 1) % CAT.length])); a.badan.add(a.kend.akar);
      if (j.jenis !== 'mobil') { a.orang = buatOrang('orang-pengendara-' + j.jenis, Math.floor(i / 5) % 4); const n = j.jenis === 'motor' ? 'duduk_motor' : 'kayuh'; a.aksiDuduk = a.orang.aksi[n]; a.aksiDuduk.setEffectiveWeight(1); }
    }
    if (a.orang) a.badan.add(a.orang.akar);
    if (j.titik.length > 1) { a.jl = buatLintasan(j.titik, !!j.putar, J.belok, a.laju); a.s = acak(i * 5.3 + 1) * a.jl.pj; } else { a.x = j.titik[0][0]; a.y = j.titik[0][1]; a.r = j.arah || 0; }
    a.r0 = a.r; grup.add(a.badan); return a;
  });

  const frustum = new THREE.Frustum(), VP = new THREE.Matrix4(), bola = new THREE.Sphere(), kP = new THREE.Vector3(), kO = new THREE.Vector3(); let disapa = false; // kP: kamera, kO: pengunjung
  const muka = r => [Math.sin(r), -Math.cos(r)]; // arah hadap di koordinat kawasan
  function pose(a, s) { // tempat dan arah di jarak tempuh s
    const l = a.jl, h = a.J.sumbu / 2, m = a.maju, x1 = l.x(s + h * m), y1 = l.y(s + h * m), x0 = l.x(s - h * m), y0 = l.y(s - h * m), dx = x1 - x0, dy = y1 - y0, orang = a.jenis === 'orang';
    return { x: orang ? l.x(s) : (x0 + x1) / 2, y: orang ? l.y(s) : (y0 + y1) / 2, r: dx * dx + dy * dy > 1e-8 ? Math.atan2(dx, -dy) : a.r ?? 0 };
  }
  const letak = a => { const p = pose(a, a.s); a.x = p.x; a.y = p.y; return p.r; }; // posisi dan arah sasaran dari lintasan
  for (const a of tokoh) if (a.jl) a.r = letak(a);
  // ponytail: tidak ada logika mengalah di simpang; tata.py memberi jalur yang tidak saling memotong
  function terhalang(a) { // jarak bebas di depan kendaraan (m)
    const [fx, fy] = muka(a.r); let bebas = 99; const cek = (x, y, setengah, lebar) => { const dx = x - a.x, dy = y - a.y, d = dx * fx + dy * fy, s = Math.abs(dx * fy - dy * fx); if (d > 0 && s < lebar) bebas = Math.min(bebas, d - setengah - a.J.sumbu * .85); };
    if (kO.y < 5) cek(kO.x, -kO.z, .8, a.jenis === 'mobil' ? 1.6 : 1.0);
    for (const b of tokoh) if (b !== a) { if (b.jenis === 'orang') cek(b.x, b.y, .5, a.jenis === 'mobil' ? 1.25 : .7); else if (b.bebas || Math.cos(beda(b.r, a.r)) > .3) cek(b.x, b.y, b.J.sumbu * .85, a.jenis === 'mobil' ? 1.4 : .9);
    }
    return bebas;
  }
  // Dua warga yang berpapasan, juga di seberang jalan, berhenti, saling menoleh, lalu melambai. Sesudah itu pasangan yang sama tidak mengulang selama 40 detik.
  const pejalan = tokoh.filter(a => a.jenis === 'orang' && a.jl), kenal = new Map(), SALAM = 3.4; let jam = 0;
  function salam(dt) {
    jam += dt;
    for (const a of pejalan) if (a.temu && ((a.lama += dt) > SALAM || a.tahan)) a.temu = null;
    for (let i = 0; i < pejalan.length; i++) for (let k = i + 1; k < pejalan.length; k++) {
      const a = pejalan[i], b = pejalan[k], n = i * 99 + k; if (a.temu || b.temu || a.tahan || b.tahan || Math.hypot(a.x - b.x, a.y - b.y) > 7 || jam < (kenal.get(n) || 0)) continue;
      a.temu = b; b.temu = a; a.lama = 0; b.lama = -.45; kenal.set(n, jam + 40); // yang kedua membalas sedikit belakangan
    }
  }
  function gerak(a, dt) {
    a.t += dt; if (a.bebas) { a.jarak = (a.jarak || 0) + a.v * dt; return; } if (a.kejar != null) { a.fase += a.v * dt / (a.orang.lari || a.orang.langkah); return; } if (!a.jl) return; // bebas dan kejar: diatur kemudi.js
    const dk = Math.hypot(a.x - kO.x, a.y + kO.z); let r = letak(a), tuju = a.jl.laju(a.s);
    if (a.jenis === 'orang') {
      if (kO.y < 4) a.tahan = dk < (disapa ? 9 : a.tahan ? 2.4 : 1.7); else a.tahan = false;
      if (a.tahan) { tuju = 0; r = Math.atan2(kO.x - a.x, a.y + kO.z); } // menoleh ke pengunjung
      else if (a.temu) { tuju = 0; r = Math.atan2(a.temu.x - a.x, a.y - a.temu.y); }
      a.r += beda(r, a.r) * (1 - Math.exp(-dt * 5)); tuju *= jepit((Math.cos(beda(r, a.r)) - .5) * 2, 0, 1); a.v += jepit(tuju - a.v, -2.6 * dt, 1.4 * dt);
    } else { const b = terhalang(a); tuju = Math.min(tuju, Math.sqrt(2 * 1.6 * Math.max(0, b - 1.2))); a.v += jepit(tuju - a.v, -5 * dt, 1.1 * dt); a.r = r; }
    const l = a.jl, ds = Math.max(0, a.v) * dt; a.s += ds * a.maju;
    if (l.tutup) a.s = ((a.s % l.pj) + l.pj) % l.pj;
    else if (a.jenis === 'orang') { if (a.s > l.pj - .05 && a.maju > 0) a.maju = -1; else if (a.s < .05 && a.maju < 0) a.maju = 1; }
    else if (a.s >= l.pj) a.s = 0; // kendaraan di jalur terbuka mulai lagi dari pangkal
    if (a.jenis === 'orang') a.fase += ds / a.orang.langkah; else a.jarak = (a.jarak || 0) + ds; // letak() berikutnya memakai a.s baru
    letak(a);
    if (a.kend) { const p = pose(a, a.s - .4).r, q = pose(a, a.s + .4).r, k = beda(q, p) / .8, h = 1 - Math.exp(-dt * 6); a.lengkung = (a.lengkung || 0) + (k - (a.lengkung || 0)) * h; } // tikungan: roda depan membelok, roda dua miring ke dalam
  }
  function animasi(a, dt) {
    const o = a.orang;
    if (a.kend) {
      const th = (a.jarak || 0) / a.J.roda; const belok = jepit(Math.atan(a.J.sumbu * (a.lengkung || 0)), -1, 1) * (a.jenis === 'mobil' ? 1 : .45);
      for (const [w, q0] of a.kend.putar) { w.quaternion.setFromAxisAngle(SX, th % (2 * Math.PI)).multiply(q0); if (/^roda_d/.test(w.name)) w.quaternion.premultiply(QX.setFromAxisAngle(SY, belok)); }
      if (a.kend.engkol) { const p = (a.jarak || 0) / LANGKAH_KAYUH + 1e4; QX.setFromAxisAngle(SX, p * 2 * Math.PI % (2 * Math.PI)); a.kend.engkol[0].quaternion.copy(QX).multiply(a.kend.engkol[1]); QX.invert(); for (const [w, q0] of a.kend.pedal) w.quaternion.copy(QX).multiply(q0); if (o) { a.aksiDuduk.time = (p % 1) * a.aksiDuduk.getClip().duration; o.mix.update(0); } }
      else if (o) o.mix.update(dt); return;
    }
    const A = o.aksi, kj = a.kejar != null && A.lari ? 'lari' : 'jalan', jalan = a.jl || a.kejar != null ? halus(0, .55, a.v / a.laju) : 0, khusus = a.klip && A[a.klip] ? a.klip : A.lambai ? 'lambai' : null, mau = a.jl ? ((a.tahan || a.temu && a.lama > .35 && a.lama < SALAM - .6) && khusus === 'lambai' ? 1 : 0) : (a.klip === 'lambai' ? (Math.sin(a.t * .5) > .2 ? 1 : 0) : a.klip ? 1 : 0);
    a.sapa += (mau - a.sapa) * (1 - Math.exp(-dt * 5)); const g = (1 - jalan) * (khusus ? a.sapa : 0);
    for (const n in A) A[n].setEffectiveWeight(n === kj ? jalan : n === khusus ? g : n === 'diam' ? 1 - jalan - g : 0);
    if (o.sapu) o.sapu.visible = g > .5; A[kj].time = (a.fase % 1) * A[kj].getClip().duration; A[kj].timeScale = 0; o.mix.update(dt);
  }
  const TINGGI = tata.tinggi || (() => 0);
  function perbarui(dt, kamera, orang, lambai = false) { // orang: [x, y] pengunjung bila kamera tidak di matanya
    dt = Math.min(dt, .1); kamera.getWorldPosition(kP); kO.copy(kP); if (orang) kO.set(orang[0], 1.5, -orang[1]); disapa = lambai; VP.multiplyMatrices(kamera.projectionMatrix, kamera.matrixWorldInverse); frustum.setFromProjectionMatrix(VP); aturParkir(kP);
    salam(dt);
    for (const a of tokoh) {
      gerak(a, dt); const b = a.badan, y = TINGGI(a.x, a.y); b.position.set(a.x, y, -a.y); b.rotation.set(0, a.r, a.kend && a.jenis !== 'mobil' ? -Math.atan(a.v * a.v * (a.lengkung || 0) / 9.81) * (a.bebas ? 1.1 : 1.6) : 0, 'YXZ'); const melayang = a.kend && angin?.(a.x, -a.y, mA); if (melayang) { b.updateMatrix(); b.matrix.premultiply(mA).decompose(b.position, b.quaternion, b.scale); } aturBayang(a.i, a.x, -a.y, a.r, melayang ? [0, 0] : a.J.bayang, y + .012);
      const d = b.position.distanceTo(kP); bola.center.copy(b.position); bola.radius = a.jenis === 'mobil' ? 2.7 : 1.4; b.visible = d < (a.jenis === 'orang' ? 170 : 420) && frustum.intersectsSphere(bola); if (!b.visible) { a.utang = 0; continue; }
      const dekat = d < (a.jenis === 'orang' ? 16 : 26) * (ringan ? .6 : 1); for (const o of [a.kend, a.orang]) if (o) { o.L0.visible = dekat; if (o.L1) o.L1.visible = !dekat; }
      a.utang = (a.utang || 0) + dt; a.bingkai = (a.bingkai || 0) + 1; if (d > 45 && a.bingkai % 3 && a.pernah) continue; animasi(a, a.utang); a.utang = 0; a.pernah = true; // jauh: tiga bingkai sekali
    }
    bayang.instanceMatrix.needsUpdate = true;
  }
  // ---- untuk kemudi.js
  function ambilParkir(n) { const { p, model, warna } = rParkir[n], a = { jenis: p.jenis, J: JENIS[p.jenis], i: jalur.length + n, model, badan: new THREE.Group(), v: 0, fase: 0, maju: 1, sapa: 0, t: 0, kend: buatKendaraan(model, warna), x: p.x, y: p.y, r: p.arah || 0, bebas: true, asal: n }; a.badan.add(a.kend.akar); grup.add(a.badan); tokoh.push(a); diambil.add(n); posL.x = 1e9; return a; }
  function tambahOrang(x, y, r, kecuali) { const i = slot.pop(), model = ['orang-remaja', 'orang-ibu', 'orang-bapak'].find(n => aset[n] && n !== kecuali); if (i == null) return null; const a = { jenis: 'orang', J: JENIS.orang, i, model, badan: new THREE.Group(), v: 0, laju: 3, fase: 0, maju: 1, sapa: 0, t: 1, klip: 'lambai', kejar: 0, orang: buatOrang(model, 2), x, y, r }; a.badan.add(a.orang.akar); grup.add(a.badan); tokoh.push(a); return a; }
  const buang = a => { tokoh.splice(tokoh.indexOf(a), 1); grup.remove(a.badan); }, hapusOrang = a => { buang(a); aturBayang(a.i, 0, 0, 0, [0, 0]); slot.push(a.i); };
  const asal = a => a.jl ? pose(a, a.s) : { x: rParkir[a.asal].p.x, y: rParkir[a.asal].p.y };
  function pulang(a) { a.bebas = false; a.v = a.lengkung = 0; if (a.jl) { if (a.orang) a.orang.akar.visible = true; a.r = letak(a); return null; } buang(a); diambil.delete(a.asal); const { p } = rParkir[a.asal]; aturBayang(a.i, p.x, -p.y, p.arah || 0, a.J.bayang, (p.z || 0) + .012); posL.x = 1e9; return a.asal; }
  return { angin: f => { angin = f; posL.x = 1e9; }, ambilParkir, tambahOrang, hapusOrang, asal, pulang, diambil, grup, perbarui, jumlah: tokoh.length + parkir.length, tokoh, orang: async n => { aset[n] ||= await muat(n); aset['orang-remaja'] ||= await muat('orang-remaja'); const o = buatOrang(n, 0); for (const j of ['motor', 'sepeda']) { const k = aset['orang-pengendara-' + j]?.animations[0]; if (k) { const a = o.aksi[k.name] = o.mix.clipAction(k); a.play(); a.setEffectiveWeight(0); } } return o; }, buatBayang: () => { const o = new THREE.Mesh(gB, bayang.material); o.renderOrder = 1; return o; }, parkir: rParkir.map(r => ({ ...r.p, model: r.model })) };
}
