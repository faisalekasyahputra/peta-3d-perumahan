// Menyusun kawasan dari tata.json: tanah, jalan, dan salinan (instance) rumah, pohon, perabot dengan tiga tingkat detail.
import * as THREE from 'three';
import { mergeGeometries } from '../vendor/jsm/utils/BufferGeometryUtils.js';
import { pasang, U } from './bahan.js';

export const UKURAN = { azalea: [6, 11, 3.9], amarilis: [5.8, 13, 4.0] };   // lebar, panjang, awal badan rumah
const Y = new THREE.Vector3(0, 1, 0), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _w = new THREE.Vector3();
export const letak = (x, y, r = 0, s = 1, z = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(Y, r), Array.isArray(s) ? new THREE.Vector3(...s) : new THREE.Vector3(s, s, s));

// Sekumpulan salinan satu aset. tingkat: [{ benda:[Mesh], sampai:meter }]
class Kumpulan {
  constructor(grup, tingkat, matriks, { bayang = true, radius = 7, tinggi = 3, garis = null } = {}) {
    this.pos = matriks.map(m => new THREE.Vector3(m.elements[12], m.elements[13] + tinggi, m.elements[14])); this.tetap = false; this.radius = radius; this.matriks = matriks; this.lewat = new Set(); // lewat: salinan yang diganti model dekat
    this.tingkat = tingkat.map(t => {
      const n = matriks.length, isi = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16); isi.setUsage(THREE.DynamicDrawUsage);
      const lokal = t.lokal || new THREE.Matrix4(), siap = matriks.map(m => new THREE.Matrix4().multiplyMatrices(m, lokal));
      const benda = t.benda.map(({ geo, mat, tanpaBayang, node }) => {
        const b = new THREE.InstancedMesh(geo, mat, n); b.instanceMatrix = isi; b.count = 0; b.frustumCulled = false; b.castShadow = bayang && !tanpaBayang; b.receiveShadow = true; b.matrixAutoUpdate = false; b.userData.node = node; grup.add(b); return b;
      });
      return { ...t, isi, benda, siap, lokal };
    });
  }
  menghalangi(i, c) { // orbit: rumah di antara kamera dan rumah yang dikitari
    const o = this.sasaran, e = this.matriks[i].elements, x = e[12] - e[8] * 5, z = e[14] - e[10] * 5, X = o.x - c.x, Z = -o.y - c.z, t = Math.max(0, ((x - c.x) * X + (z - c.z) * Z) / (X * X + Z * Z));
    return t < .72 && Math.hypot(x - c.x - X * t, z - c.z - Z * t) < 8.5;
  }
  perbarui(kamera, frustum, faktor, semua, faktorJauh = faktor) {
    const batas = this.tingkat.map((t, i) => t.sampai * (i ? faktorJauh : faktor));
    const n = this.tingkat.map(() => 0), c = kamera.position;
    for (let i = 0; i < (this.mati ? 0 : this.pos.length); i++) {
      if (this.lewat.has(i)) continue;
      const p = this.pos[i], d = p.distanceTo(c);
      if (kosong && Math.hypot(p.x - kosong[0], p.z + kosong[1]) < 21) continue;
      if (this.sasaran && !semua && this.menghalangi(i, c)) continue;
      const E = angin && !this.tetap && this.matriks[i].elements, u = this.nama in UKURAN ? 5.5 : 0, ikut = E && angin(p.x, p.z, _a, p.x - E[8] * u, p.z - E[10] * u); // bayu.js: diangkat utuh
      let k = 0; while (k < this.tingkat.length - 1 && d > batas[k]) k++;
      if (d > batas[k]) continue;
      if (semua) { if (Math.hypot(p.x - semua.c.x, p.z - semua.c.z) > semua.r + this.radius + 8) continue; }
      else { bola.center.copy(p); if (ikut) bola.center.applyMatrix4(_a); bola.radius = this.radius; if (!frustum.intersectsSphere(bola)) continue; }
      const t = this.tingkat[k]; (ikut ? _b.multiplyMatrices(_a, t.siap[i]) : t.siap[i]).toArray(t.isi.array, n[k]++ * 16);
    }
    this.tingkat.forEach((t, k) => { for (const b of t.benda) { b.count = n[k]; b.visible = n[k] > 0 && !b.userData.mati; } if (n[k]) { t.isi.clearUpdateRanges(); t.isi.addUpdateRange(0, n[k] * 16); t.isi.needsUpdate = true; } });
  }
}
const bola = new THREE.Sphere(), _a = new THREE.Matrix4(), _b = new THREE.Matrix4(); let angin = null, kosong = null; // [x, y]: sekitar rumah yang dibedah dikosongkan
export const matGaris = new THREE.LineBasicMaterial({ color: 0x9fc4ff, transparent: true, opacity: .85, toneMapped: false });
const semuaGaris = [];
function buatGaris(geo, isi) { // garis tepi untuk blueprint, ikut salinan yang sama
  const g = new THREE.LineSegments(geo, matGaris); g.isInstancedMesh = true; g.instanceMatrix = isi; g.instanceColor = null; g.morphTexture = null; g.count = 0; g.frustumCulled = false; g.userData.garis = true; g.layers.set(1); g.userData.garis = true; semuaGaris.push(g); return g;
}

export async function buatKawasan({ tata, muat, muatTekstur, bahan, siap, ringan, matTanaman, lapor }) {
  const grup = new THREE.Group(), kum = [], rusak = [];
  const bentuk = P => { const s = new THREE.Shape(); P.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); return s; };
  const datar = (daftar, z) => { const g = mergeGeometries(daftar.map(P => new THREE.ShapeGeometry(bentuk(P)))); g.rotateX(-Math.PI / 2); g.translate(0, z, 0); return g; };
  const taruh = (g, m, terima = true) => { const o = new THREE.Mesh(g, m); o.receiveShadow = terima; o.matrixAutoUpdate = false; grup.add(o); return o; };

  // tanah kebun: rumput dan tanah bercampur menurut noise
  const mt = new THREE.MeshStandardMaterial({ roughness: .97, name: 'kebun' }); mt.map = siap.rumput.w.clone(); mt.map.repeat.set(1 / 3, 1 / 3); mt.map.needsUpdate = true;
  pasang(mt, { teksturN: siap.rumput.k, kuatN: 1, depan: (f, s) => { s.uniforms.petaTanah = { value: siap.tanah.w }; return f.replace('#ifndef POLOS', `{ vec3 tn_ = texture2D(petaTanah, vDunia.xz/3.1).rgb*vec3(1.12,1.10,.98); float c_ = texture2D(uNoise, vDunia.xz/47.).r*.6+texture2D(uNoise, vDunia.xz/11.).g*.4; diffuseColor.rgb = mix(diffuseColor.rgb*vec3(1.42,1.22,1.0), tn_*vec3(1.05,1.12,.9), smoothstep(.55,.85,c_)*.6); }\n#ifndef POLOS`).replace('uniform float uMode;', 'uniform float uMode; uniform sampler2D petaTanah;'); } });
  const alas = new THREE.PlaneGeometry(1100, 1100); alas.rotateX(-Math.PI / 2); alas.translate(20, -.10, -60);
  { const u = alas.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, alas.attributes.position.getX(i), -alas.attributes.position.getZ(i)); }
  taruh(alas, mt); taruh(datar([tata.desa], -.05), bahan('aspal')); taruh(datar(tata.paving, -.015), bahan('paving'));
  taruh(datar(tata.hijau, .06), bahan('rumput')); if (tata.kerikil) taruh(datar([tata.kerikil], .02), bahan('kerikil'));
  { // kanstin mengelilingi bidang hijau
    const L = []; for (const P of tata.hijau) P.forEach((a, i) => { const b = P[(i + 1) % P.length], d = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d < .3) return; const g = new THREE.BoxGeometry(d + .12, .16, .12); { const u = g.attributes.uv; for (let k = 0; k < u.count; k++) u.setXY(k, u.getX(k) * d, u.getY(k) * .15); } g.rotateY(Math.atan2(b[1] - a[1], b[0] - a[0])); g.translate((a[0] + b[0]) / 2, .03, -(a[1] + b[1]) / 2); L.push(g); });
    const o = taruh(mergeGeometries(L), bahan('kanstin')); o.castShadow = true;
  }

  { // garis jalan dan taman untuk blueprint
    const a = []; for (const P of [tata.desa, ...tata.paving, ...tata.hijau]) P.forEach((p, i) => { const b = P[(i + 1) % P.length]; a.push(p[0], .25, -p[1], b[0], .25, -b[1]); });
    const g = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(a, 3)), matGaris); g.layers.set(1); grup.add(g); }

  const simpul = o => { for (let n = o; n; n = n.parent) if (n.name && !/^(L\d|Scene|mesh|Mesh)/.test(n.name)) return n.name.replace(/[._]\d+$/, ''); return ''; };
  const samakan = (g, m, lokal) => { // satu tingkat memakai satu matriks; simpul lain (daun pintu) disesuaikan ke matriks itu
    if (m.equals(lokal)) return g; const x = g.clone(), P = g.attributes.position, N = g.attributes.normal, r = lokal.clone().invert().multiply(m), v = new THREE.Vector3(), a = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) v.fromBufferAttribute(P, i).applyMatrix4(r).toArray(a, i * 3);
    x.setAttribute('position', new THREE.BufferAttribute(a, 3)); return x; };
  const uraikan = (gltf, peta, ganti) => { // node L0/L1/L2 -> geometri per material
    gltf.scene.updateMatrixWorld(true); const hasil = {};
    gltf.scene.traverse(o => { if (!o.isMesh) return; let n = o; while (n.parent && !/^L\d/.test(n.name)) n = n.parent; const k = (/^L(\d)/.exec(n.name) || [0, '0'])[1]; const e = hasil[k] ||= { lokal: o.matrixWorld.clone(), benda: [] };
      let g = o.geometry; if (g.attributes.uv1) { g.setAttribute('uvCahaya', g.attributes.uv1); g.deleteAttribute('uv1'); } if (g.attributes.color) { g.setAttribute('warnaDaun', g.attributes.color); g.deleteAttribute('color'); }
      e.benda.push({ node: simpul(o), geo: samakan(g, o.matrixWorld, e.lokal), mat: ganti?.(o.material.name) || bahan(o.material.name, g.attributes.uvCahaya ? peta[k] : null), tanpaBayang: ['kaca', 'papan_nama', 'papan_blok'].includes(o.material.name) }); });
    return hasil; };
  const tepi = (e) => { const g = mergeGeometries(e.benda.map(b => { const x = new THREE.BufferGeometry(); const P = b.geo.attributes.position, a = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { a[i * 3] = P.getX(i); a[i * 3 + 1] = P.getY(i); a[i * 3 + 2] = P.getZ(i); } x.setAttribute('position', new THREE.BufferAttribute(a, 3)); x.setIndex(b.geo.index ? [...b.geo.index.array] : null); return x; })); return new THREE.EdgesGeometry(g, 28); };

  async function aset(nama, matriks, jarak, opsi = {}, ganti) {
    try {
      const gltf = await muat(nama); const peta = {};
      if (opsi.cahaya) for (const k of opsi.cahaya) { const t = await muatTekstur(`${nama}-L${k}.webp`); t.flipY = false; peta[k] = t; }
      const h = uraikan(gltf, peta, ganti), K = Object.keys(h).sort();
      if (opsi.tutup) h[0].benda.push({ node: 'gelap', geo: opsi.tutup.applyMatrix4(h[0].lokal.clone().invert()), mat: new THREE.MeshBasicMaterial({ color: 0x0c0e10 }), tanpaBayang: true });
      const tingkat = K.map((k, i) => ({ ...h[k], sampai: jarak[Math.min(i, jarak.length - 1)], garis: opsi.garis !== false && k < 2 ? h[k] : null }));
      tingkat[tingkat.length - 1].sampai = opsi.akhir ?? 1e4;
      const o = new Kumpulan(grup, tingkat, matriks, opsi); o.nama = nama; o.tetap = /^(mushola|gerbang|rumput)$/.test(nama); o.tanaman = opsi.garis === false && !opsi.struktur; kum.push(o); lapor?.(nama); return o;
    } catch (e) { rusak.push(nama + ': ' + e.message); console.warn('aset belum ada:', nama, e.message); }
  }
  const papan = (t, opsi) => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return pasang(new THREE.MeshStandardMaterial({ map: t, roughness: .6, ...opsi }), { polos: true }); };
  const papanNama = papan(await muatTekstur('tekstur/papan-nama.webp'), { name: 'papan_nama', alphaTest: .5 }); // logo resmi apa adanya, tembus di luar bentuknya
  const papanBlok = teks => { const c = document.createElement('canvas'); c.width = 768; c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#245941'; g.fillRect(0, 0, 768, 256); g.fillStyle = '#fff'; g.font = '600 118px "Segoe UI",system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Blok ' + teks, 384, 134, 700); return papan(new THREE.CanvasTexture(c), { name: 'papan_blok' }); };
  const R = tata.rumah, per = t => R.filter(h => h.t === t).map(h => letak(h.x, h.y, h.r)), J = ringan ? .62 : 1;
  const tnm = j => tata.tanaman.filter(t => t[0] === j).map(t => letak(t[1], t[2], t[4], t[3], -.06)), q = a => a.map(v => letak(v.x, v.y, v.r || 0, v.s ? [v.s, 1, 1] : 1));
  await Promise.all([
    aset('azalea', per('azalea'), [34 * J, 110 * J], { cahaya: [0, 1], radius: 8, tutup: new THREE.PlaneGeometry(5.7, 2.5).translate(0, 1.4, -4.14) }), aset('amarilis', per('amarilis'), [34 * J, 110 * J], { cahaya: [0, 1], radius: 9 }),
    aset('gerbang', [letak(0, 0)], [60 * J], { cahaya: [0], radius: 14 }, n => n === 'papan_nama' ? papanNama : null), aset('mushola', [letak(tata.mushola.x, tata.mushola.y, tata.mushola.r, [.78, 1, 1])], [70 * J], { cahaya: [0], radius: 14 }),
    aset('tembok', q(tata.tembok), [22 * J], { cahaya: [0], radius: 3 }),
    ...[['bangku', 1.2], ['tempat-sampah', .8], ['gardu-taman', 4], ['bunga', .6], ['pagar-hidup', 1.4]].map(([n, r]) => aset(n, tata.perabot.filter(p => p[0] === n).map(p => letak(p[1], p[2], p[3], 1, .06)), [14 * J, 60 * J], { radius: r, tinggi: .5, akhir: n === 'gardu-taman' ? 400 : 90, garis: !/bunga|pagar/.test(n) }, matTanaman)),
    ...tata.perabot.filter(p => p[0] === 'papan-blok').map(p => aset('papan-blok', [letak(p[1], p[2], p[3], 1, -.02)], [30 * J], { radius: 1.5, akhir: 160 }, n => n === 'papan_blok' ? papanBlok(p[4]) : null)),
    aset('lampu-jalan', q(tata.lampu), [28 * J], { radius: 5 }), aset('tiang-listrik', q(tata.tiang), [40 * J], { radius: 8 }),
    ...[['pohon-a', 24, 85, 9], ['pohon-b', 22, 80, 7], ['kelapa', 24, 85, 8], ['cemara', 20, 85, 3], ['semak', 12, 60, 1.2]].map(([n, a, b, r]) => aset(n, tnm(n), [a * J, b * J], { radius: r, tinggi: r * .6, garis: false, akhir: n === 'semak' ? 120 : 1e4 }, matTanaman)),
  ]);
  // rumput helai di taman rumah dan jalur hijau dekat kamera
  { const M = []; let s = 7; const acak = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (const h of R.filter(h => h.t === 'azalea')) { const c = Math.cos(h.r), d = Math.sin(h.r), n = h.t === 'azalea' ? 34 : 14; for (let i = 0; i < n; i++) { const u = h.t === 'azalea' ? .15 + acak() * 2.55 : -2.6 + acak() * 1.2, v = h.t === 'azalea' ? .15 + acak() * 2.6 : .4 + acak() * 2; M.push(letak(h.x + u * c - v * d, h.y + u * d + v * c, acak() * 6, .28 + acak() * .22, -.01)); } }
    for (const P of tata.hijau) { const X = P.map(p => p[0]), Yy = P.map(p => p[1]), a = [Math.min(...X), Math.max(...X), Math.min(...Yy), Math.max(...Yy)], n = Math.min(260, (a[1] - a[0]) * (a[3] - a[2]) * 4); for (let i = 0; i < n; i++) { const x = a[0] + acak() * (a[1] - a[0]), y = a[2] + acak() * (a[3] - a[2]); if (dalam([x, y], P)) M.push(letak(x, y, acak() * 6, .45 + acak() * .35, .05)); } }
    if (!ringan) for (let i = 0; i < 5200; i++) { const x = -70 + acak() * 110, y = -26 + acak() * 24 + (x < 0 ? 0 : 0); if (!dalam([x, y], tata.desa) && y < tepiSelatan(tata, x) - .4) M.push(letak(x, y, acak() * 6, .9 + acak() * .9, -.1)); }
    await aset('rumput', M, [ringan ? 9 : 20], { radius: .6, tinggi: .2, garis: false, bayang: false, akhir: ringan ? 14 : 30 }, matTanaman); }

  const matTapak = bahan('tanah'), tapak = per2 => new THREE.PlaneGeometry(UKURAN[per2][0], UKURAN[per2][1]).rotateX(-Math.PI / 2).translate(0, .012, -UKURAN[per2][1] / 2);
  for (const t of ['azalea', 'amarilis']) { const g = tapak(t), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 6, u.getY(i) * 11); const k = new Kumpulan(grup, [{ benda: [{ node: 'pondasi', geo: g, mat: matTapak, tanpaBayang: true }], sampai: 1e4 }], per(t), { radius: 9, tinggi: 0 }); k.nama = 'tapak'; k.tetap = true; k.untuk = t; k.mati = true; kum.push(k); } // tanah kavling, tampak di gaya kerangka dan pondasi
  const frustum = new THREE.Frustum(), vp = new THREE.Matrix4(); let terakhir = new THREE.Vector3(1e9), arah = new THREE.Quaternion(9), f = 1;
  // dari atas, kartu pohon jauh terlihat bersilang: pakai tingkat menengah
  const jauh = (k, kamera) => k.tanaman && kamera.position.y > 14 && kamera.position.y < 210 ? f * Math.min(12, kamera.position.y / 8) : f;
  const siapkanGaris = () => { for (const k of kum) for (const t of k.tingkat) if (t.garis) { const g = buatGaris(tepi(t.garis), t.isi); grup.add(g); t.benda.push(g); t.garis = null; } }; // dibuat saat gaya garis pertama dipakai
  return { grup, kum, rusak, siapkanGaris, kosongkan(o) { kosong = o; terakhir.set(1e9, 0, 0); }, bukaPandangan(o) { for (const k of kum) if (k.nama in UKURAN) k.sasaran = o; }, segarkan() { terakhir.set(1e9, 0, 0); }, angin(f) { angin = f; }, aset, uraikan, garis: semuaGaris, matGaris,
    aturDetail(x) { f = x; terakhir.set(1e9, 0, 0); },
    perbarui(kamera, paksa) { // hanya bila kamera cukup bergeser
      if (!paksa && terakhir.distanceTo(kamera.position) < .6 && Math.abs(arah.dot(kamera.quaternion)) > .9996) return false;
      terakhir.copy(kamera.position); arah.copy(kamera.quaternion); vp.multiplyMatrices(kamera.projectionMatrix, kamera.matrixWorldInverse); frustum.setFromProjectionMatrix(vp); for (const k of kum) k.perbarui(kamera, frustum, f, false, jauh(k, kamera)); return true; },
    untukBayang(kamera, c, r) { for (const k of kum) k.perbarui(kamera, frustum, f, { c, r }); terakhir.set(1e9, 0, 0); } };
}
export function dalam([px, py], P) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [a, b] = P[i], [x, y] = P[j]; if ((b > py) !== (y > py) && px < (x - a) * (py - b) / (y - b) + a) c = !c; } return c; }
const tepiSelatan = (tata, x) => { const S = tata.desa.slice(tata.desa.length / 2).reverse(); for (let i = 1; i < S.length; i++) if (x < S[i][0]) { const [a, b] = [S[i - 1], S[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); } return -30; };

// Penghalang jalan kaki: badan rumah, tembok, batas kawasan
export function buatHalang(tata) {
  const K = tata.rumah.map(h => { const [w, d, a] = UKURAN[h.t]; return { x: h.x, y: h.y, c: Math.cos(h.r), s: Math.sin(h.r), w: w / 2, a, d }; });
  const T = tata.tembok.map(t => { const c = Math.cos(t.r), s = Math.sin(t.r), l = 3 * (t.s || 1); return { x: t.x, y: t.y, c, s, l }; }), m = tata.mushola;
  K.push({ x: m.x, y: m.y, c: Math.cos(m.r), s: Math.sin(m.r), w: 4.3, a: 2.7, d: 13 });
  for (const [x, w, a, d] of [[-6.9, .15, 6.35, 13.6], [12.55, 3.75, 9.2, 14.8], [14.3, 2, 7, 9.2], [5.36, .1, 9.2, 14.8], [7, 1.8, 14.7, 14.8], [7.2, .9, 11.2, 13.6], [15.95, .65, .5, 3.5], [5, .7, .6, 1.3], [17.16, .1, -1, 15.5]]) K.push({ x, y: 0, c: 1, s: 0, w, a, d }); // dinding nama, kantor pemasaran, menara APRI, bak lampu, tembok timur
  const boleh = (x, y) => (Math.abs(x) < 9 && y > -20 && y < 1) || [...tata.paving, tata.desa, ...tata.hijau].some(P => dalam([x, y], P)) || K.some(k => { const dx = x - k.x, dy = y - k.y, u = dx * k.c + dy * k.s, v = -dx * k.s + dy * k.c; return Math.abs(u) < k.w && v > -.1 && v < k.a; });
  const H = (x, y, r = .35) => { const A = H.aktif; if (A) { const k = A.k, dx = x - k.x, dy = y - k.y, u = dx * k.c + dy * k.s, v = -dx * k.s + dy * k.c; if (Math.abs(u) < k.w && v > k.a - .6 && v < k.d) { const q = Math.min(r, .24); return A.kotak.some(([a, b, c, d]) => u > a - q && u < c + q && v > b - q && v < d + q); } }
    if (!boleh(x, y) || kecil(x, y, Math.min(r, .25))) return true;
    for (const k of K) { if (A && k === A.k) continue; const dx = x - k.x, dy = y - k.y, u = dx * k.c + dy * k.s, v = -dx * k.s + dy * k.c; if (Math.abs(u) < k.w + r * .6 && v > k.a - r && v < k.d + r) return true; }
    for (const t of T) { const dx = x - t.x, dy = y - t.y, u = dx * t.c + dy * t.s, v = -dx * t.s + dy * t.c; if (u > -r && u < t.l + r && Math.abs(v) < r) return true; } return false; };
  // benda kecil yang juga padat: kendaraan parkir, bangku, tiang, batang pohon
  const B = [...tata.parkir.map(p => [p.x, p.y, p.arah, p.jenis === 'mobil' ? .95 : .3, p.jenis === 'mobil' ? (p.model === 'mobil-b' ? 2.15 : 1.92) : .85]), ...tata.perabot.flatMap(p => p[0] === 'bangku' ? [[p[1], p[2], p[3], .75, .3]] : p[0] === 'tempat-sampah' ? [[p[1], p[2], p[3], .3, .25]] : p[0] === 'papan-blok' ? [[p[1], p[2], p[3], .55, .08]] : []),
    ...[...tata.lampu, ...tata.tiang].map(l => [l.x, l.y, 0, .1, .1]), ...tata.tanaman.filter(t => t[0] !== 'semak').map(t => [t[1], t[2], 0, .16, .16])].map(([x, y, r, w, l]) => ({ x, y, c: Math.cos(r), s: Math.sin(r), w, l })), petak = new Map();
  for (const b of B) { const k = Math.round(b.x / 4) + ',' + Math.round(b.y / 4); petak.has(k) ? petak.get(k).push(b) : petak.set(k, [b]); }
  const kecil = (x, y, r) => { const a = Math.round(x / 4), b = Math.round(y / 4); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const o of petak.get((a + i) + ',' + (b + j)) || []) { const dx = x - o.x, dy = y - o.y, u = dx * o.c + dy * o.s, v = -dx * o.s + dy * o.c; if (Math.abs(u) < o.w + r && Math.abs(v) < o.l + r) return true; } return false; };
  H.pejal = (x, y, r = .2) => { // hanya benda padat, untuk kamera di belakang tokoh: rumput dan batas kawasan tidak dihitung
    const A = H.aktif; for (const k of K) { const dx = x - k.x, dy = y - k.y, u = dx * k.c + dy * k.s, v = -dx * k.s + dy * k.c; if (Math.abs(u) > k.w + r || v < k.a - r || v > k.d + r) continue; if (!A || k !== A.k) return true; if (A.kotak.some(([a, b, c, d]) => u > a - r && u < c + r && v > b - r && v < d + r)) return true; }
    return T.some(t => { const dx = x - t.x, dy = y - t.y, u = dx * t.c + dy * t.s, v = -dx * t.s + dy * t.c; return u > -r && u < t.l + r && Math.abs(v) < r; }); };
  const lebar = B.slice(0, tata.parkir.length).map(b => b.w); H.parkir = (i, ada) => { B[i].w = ada ? lebar[i] : -9; }; // kendaraan parkir yang sedang dipakai tidak lagi menghalangi
  H.beratap = (x, y) => K.some(k => { const dx = x - k.x, dy = y - k.y, u = dx * k.c + dy * k.s, v = -dx * k.s + dy * k.c; return Math.abs(u) < k.w + .3 && v > -.6 && v < k.d; });
  H.aktifkan = (i, kotak) => { H.aktif = i == null ? null : { k: K[i], kotak }; };   // i: urutan di tata.rumah
  return H;
}
