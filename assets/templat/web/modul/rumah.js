// Rumah dari dekat: (1) rumah contoh yang bisa dimasuki dengan rencana interior, (2) bedah spek per lapisan.
import * as THREE from 'three';
import { letak, matGaris } from './kawasan.js';
const lunak = (a, b, dt, k = 6) => a + (b - a) * (1 - Math.exp(-dt * k));

export function buatRumah({ adegan, kawasan, halang, tata, muat, muatTekstur, bahan, interior, spek, saatBerubah, siapkan }) {
  const R = tata.rumah, tipe = interior?.rumah || spek?.rumah, kum = kawasan.kum.find(k => k.nama === tipe), daftar = R.map((h, i) => ({ h, i })).filter(o => o.h.t === tipe); // urutan sama dengan salinan di kum
  const pose = h => letak(h.x, h.y, h.r), lokal = (h, x, y) => { const c = Math.cos(h.r), s = Math.sin(h.r), dx = x - h.x, dy = y - h.y; return [dx * c + dy * s, -dx * s + dy * c]; }, dunia = (h, u, v) => [h.x + u * Math.cos(h.r) - v * Math.sin(h.r), h.y + u * Math.sin(h.r) + v * Math.cos(h.r)];

  // ---- gaya: rumah dekat dan rumah yang diurai digambar di luar kawasan.kum, jadi garis tepi dan saringan lapisannya diatur di sini
  let saring = null, tepi = false;
  const garisi = (o, mat) => { const M = []; o.traverse(m => { if (m.isMesh && !m.userData.bergaris && m.material !== teduh) M.push(m); }); for (const m of M) { m.userData.bergaris = true; const g = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 28), mat); g.layers.set(1); m.add(g); } };
  function terapkan() { for (const o of G.children) o.visible = !saring; if (tepi) { garisi(G, matGaris); garisi(B.grup, garisBedah); garisBedah.opacity = matGaris.opacity; } for (const [id, w] of Object.entries(B.lapis)) w.visible = saring ? saring.includes(id) && !B.mati.has(id) : id !== 'rangka-beton' && !B.mati.has(id); }

  // ---- interior
  const G = new THREE.Group(); G.visible = false; G.matrixAutoUpdate = false; adegan.add(G); let aktif = null, pintu = null, bukaan = 0, siap = null, template = interior?.template?.find(t => t.aset) || interior?.template?.[0], perabot = null;
  const kotak = () => [...(interior.dinding || []), ...(template?.halang || [])];
  const teduh = new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, transparent: true, depthWrite: false, toneMapped: false }); teduh.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb = vColor.rgb;').replace('#include <colorspace_fragment>', ''); }; // bayangan kontak perabot
  const pasangGltf = async (nama, cahaya) => { const g = await muat(nama), p = cahaya ? await muatTekstur(`${nama}-L0.webp`).catch(() => null) : null; if (p) p.flipY = false; const o = g.scene.clone(true);
    o.traverse(m => { if (!m.isMesh) return; const a = m.geometry; if (a.attributes.uv1 && !a.attributes.uvCahaya) { a.setAttribute('uvCahaya', a.attributes.uv1); } if (m.material.name === 'teduh') { m.material = teduh; m.renderOrder = 1; return; } const titik = !p && a.attributes.color; if (titik) a.setAttribute('cahayaTitik', titik); m.material = bahan(m.material.name, p && a.attributes.uvCahaya ? p : null, titik ? 'titik' : 'dalam'); m.castShadow = false; m.receiveShadow = true; }); return o; };
  // fasad punya muka dalam sendiri yang gelap; buang karena cangkang interior sudah menggantikannya
  const tanpaDalam = (g, M) => { const P = g.attributes.position, I = g.index, n = I ? I.count : P.count, v = new THREE.Vector3(), p = new THREE.Vector3(), baru = []; for (let i = 0; i < n; i += 3) { p.set(0, 0, 0); const t = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k); for (const k of t) p.add(v.fromBufferAttribute(P, k).applyMatrix4(M)); p.divideScalar(3); if (!(Math.abs(p.x) < 2.97 && -p.z > 4.13 && -p.z < 10.97 && p.y < 3.2)) baru.push(...t); } const x = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) x.setAttribute(k, a); x.setIndex(baru); return x; };
  const muatInterior = () => siap ||= (async () => { // sekali saja, saat pengunjung mendekati rumah pertama
    const luar = kum.tingkat[0]; for (const b of luar.benda) { if (b.userData.garis || ['belakang', 'gelap'].includes(b.userData.node)) continue; const m = new THREE.Mesh(b.userData.node?.startsWith('pintu') ? b.geometry : tanpaDalam(b.geometry, luar.lokal), b.material); m.matrix.copy(luar.lokal); m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = true;
      if (b.userData.node ?.startsWith('pintu')) { pintu ||= []; pintu.push(m); m.userData.dasar = m.matrix.clone(); } G.add(m); }
    const C = await pasangGltf(interior.cangkang, true); if (pintu) C.traverse(o => { if (/^bukaan/.test(o.name)) o.visible = false; }); G.add(C); await pakaiTemplate(template.id); await siapkan?.(G); return true; })().catch(e => { console.warn('interior', e.message); siap = null; return false; });
  async function pakaiTemplate(id) { const t = interior.template.find(t => t.id === id); if (!t) return; template = t; const o = t.aset ? await pasangGltf(t.aset, false) : null; if (template !== t) return; if (perabot) G.remove(perabot); perabot = o; if (o) G.add(o); terapkan(); if (aktif) halang.aktifkan(aktif.i, kotak()); saatBerubah?.(); }
  async function aktifkan(o) { if (aktif?.i === o?.i) return; if (aktif) kum.lewat.delete(aktif.k); aktif = o; bukaan = 0; if (!o) { G.visible = false; halang.aktifkan(null); kawasan.segarkan(); saatBerubah?.(); return; }
    if (!await muatInterior() || aktif !== o) return; o.k = daftar.indexOf(o); kum.lewat.add(o.k); G.matrix.copy(pose(o.h)); G.matrixWorldNeedsUpdate = true; G.visible = true; halang.aktifkan(o.i, kotak()); kawasan.segarkan(); saatBerubah?.(); }
  const terdekat = (x, y) => { let d = 1e9, k = null; for (const o of daftar) { const [px, py] = dunia(o.h, interior?.pintuMasuk?.x || 0, interior?.pintuMasuk?.y || 4), j = Math.hypot(px - x, py - y); if (j < d) { d = j; k = o; } } return [k, d]; };
  const diDalam = (x, y) => { if (!aktif || !G.visible) return false; const [u, v] = lokal(aktif.h, x, y); return Math.abs(u) < 3 && v > (interior.pintuMasuk?.y ?? 4) && v < 11; };
  const lantai = (x, y) => { if (!diDalam(x, y)) return 0; const L = interior.lantai; if (!Array.isArray(L)) return L || 0; const [u, v] = lokal(aktif.h, x, y); let z = 0; for (const [a, b, c, d, t] of L) if (u >= a && u <= c && v >= b && v <= d) z = t; return z; };
  let jeda = 0;
  function perbarui(dt, S, jalan) {
    if (!interior || !kum) return; if (jalan && (jeda -= dt) < 0) { jeda = .3; const [o, d] = terdekat(S.x, S.y); if (o && d < 13 && !diDalam(S.x, S.y)) aktifkan(o); else if (d > 20 && aktif) aktifkan(null); }
    if (pintu && aktif) { const [u, v] = lokal(aktif.h, S.x, S.y), p = interior.pintuMasuk, dekat = Math.hypot(u - p.x, v - p.y) < 2.3 || diDalam(S.x, S.y); bukaan = lunak(bukaan, dekat ? 1 : 0, dt, 4); const a = (p.ayun ?? 95) * Math.PI / 180 * bukaan; for (const m of pintu) { const [ex, ey] = p.engsel || [p.x - .45, p.y]; m.matrix.makeTranslation(ex, 0, -ey).multiply(putar.makeRotationY(a)).multiply(geser.makeTranslation(-ex, 0, ey)).multiply(m.userData.dasar); m.matrixWorldNeedsUpdate = true; } }
  }
  const putar = new THREE.Matrix4(), geser = new THREE.Matrix4();
  async function masuk(ruang, h) { const [o] = h ? [daftar.find(d => d.h === h)] : terdekat(-15, 34); await aktifkan(o); const r = interior.ruang.find(r => r.id === ruang) || interior.ruang[0], [x, y] = dunia(o.h, r.x, r.y); return { x, y, yaw: o.h.r + r.yaw * Math.PI / 180, pintu: dunia(o.h, interior.pintuMasuk?.x || 0, (interior.pintuMasuk?.y || 4) - .3) }; }

  // ---- bedah spek
  const URAI = { pondasi: 0, lantai: 1.3, sanitair: 1.9, dinding: 2.7, kusen: 2.7, plafon: 6.4, 'rangka-beton': 2.7, 'rangka-atap': 7.8, atap: 9.6 };
  const B = { grup: new THREE.Group(), lapis: {}, mati: new Set(), urai: 0, tuju: 0, potong: 0, rumah: null, pilih: null }, bidang = new THREE.Plane(new THREE.Vector3(0, 0, 1), 1e4); B.grup.visible = false; B.grup.matrixAutoUpdate = false; adegan.add(B.grup); let muatBedah = null; const garisBedah = matGaris.clone(); garisBedah.color = matGaris.color; garisBedah.clippingPlanes = [bidang]; // warna ikut matGaris
  const siapBedah = () => muatBedah ||= muat('struktur-' + spek.rumah).then(g => { g.scene.updateMatrixWorld(true); for (const l of [...spek.lapisan, { id: 'rangka-beton' }]) { const o = g.scene.getObjectByName(l.id); if (!o) continue; const w = new THREE.Group(); w.name = l.id; const isi = o.clone(true); w.add(isi); w.traverse(m => { if (m.isMesh) { m.material = bahan(m.material.name, null, 'bedah-' + l.id); m.material.clippingPlanes = [bidang]; m.material.side = THREE.DoubleSide; m.castShadow = m.receiveShadow = true; m.userData.lapis = l.id; } }); B.lapis[l.id] = w; if (l.id === 'pondasi') B.dalam = -Math.min(0, new THREE.Box3().setFromObject(w).min.y); B.grup.add(w); } });
  let lewatB = null;
  async function buka(h) { await siapBedah(); tutup(true); terapkan(); B.rumah = h; const i = daftar.findIndex(o => o.h === h); lewatB = i; await aktifkan(null); kum.lewat.add(i); B.grup.matrix.copy(pose(h)); B.grup.matrixWorldNeedsUpdate = true; B.grup.visible = true; kawasan.segarkan(); }
  function tutup() { if (!B.rumah) return; kum.lewat.delete(lewatB); B.rumah = null; B.grup.visible = false; pilih(null); kawasan.segarkan(); }
  function pilih(id) { B.pilih = id; for (const [k, w] of Object.entries(B.lapis)) w.traverse(m => { if (m.isMesh) { m.material.emissive.set(id === k ? 0x35bea3 : 0); m.material.emissiveIntensity = id === k ? .28 : 0; } }); }
  function perbaruiBedah(dt) { if (!B.rumah) return false; const lama = B.urai; B.urai = lunak(B.urai, B.tuju, dt, 7); if (Math.abs(B.urai - B.tuju) < .001) B.urai = B.tuju; B.angkat = lunak(B.angkat || 0, saring && !saring.includes('kusen') ? 1 : B.tuju, dt, 7); for (const [k, w] of Object.entries(B.lapis)) w.position.y = (URAI[k] || 0) * B.urai + (B.dalam || 0) * B.angkat; // pondasi diangkat keluar dari tanah supaya terlihat
    const h = B.rumah, n = new THREE.Vector3(-Math.sin(h.r), 0, -Math.cos(h.r)), [x, y] = dunia(h, 0, B.potong * 11.4 - .2); bidang.setFromNormalAndCoplanarPoint(n, new THREE.Vector3(x, 0, -y)); return lama !== B.urai; } // buang bagian di depan bidang potong
  const kena = s => { if (!B.rumah) return null; for (const k of s.intersectObject(B.grup, true)) if (k.object.userData.lapis && bidang.distanceToPoint(k.point) >= 0 && k.object.parent.visible && B.lapis[k.object.userData.lapis].visible) return k.object.userData.lapis; return null; };

  return { perbarui, lantai, diDalam, terdekat, masuk, pakaiTemplate, aktifkan, template: () => template?.id, aktif: () => aktif, bedah: { B, buka, tutup, pilih, perbarui: perbaruiBedah, kena, aturLapis: (id, x) => { B.mati[x ? 'delete' : 'add'](id); terapkan(); } }, gaya(s, t) { saring = s; tepi = t; terapkan(); } };
}
