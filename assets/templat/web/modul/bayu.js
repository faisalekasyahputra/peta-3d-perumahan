// Ki Bayu, Penjaga Angin (tokoh orisinal): berubah wujud, terbang, menerbangkan kawasan, lalu memulangkannya.
// Tidak ada yang rusak: tiap rumah, pohon, dan kendaraan diangkat utuh oleh angkat(), rumus dari waktu, jadi pulangnya selalu persis ke tempat semula.
// Mushola, gerbang berlogo, dan warga sengaja tidak ikut.
const R = 95, LAJU = 38, SIAP = .7, PULANG = 1.9, EMAS = 0xe3b32c, HIJAU = '#1f4a38';
const jepit = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), halus = x => { x = jepit(x); return x * x * (3 - 2 * x); }, acak = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };

export function buatBayu(THREE, { adegan, kendali, kawasan, warga, tokoh, rumah, segarBayang, pesan, sentuh, tenang, ringan }) {
  const S = kendali.S, V = (x, y, z) => new THREE.Vector3(x, y, z); let wujud = false, muncul = 0, jam = 0, tw = -1, tb = -1, cx = 0, cz = 0, bingkai = 0, sikap = 0, dulu = [0, 0, 0], laju = 0;
  const q = new THREE.Quaternion(), e = new THREE.Euler(), M = new THREE.Matrix4(), p = V(), a = V(), SATU = V(1, 1, 1), Y = V(0, 1, 0);

  // ---- angin: gerakan satu benda utuh yang pangkalnya di (x, z); (px, pz) titik putarnya. false = diam di tempat
  function angkat(x, z, hasil, px = x, pz = z) {
    const dx = px - cx, dz = pz - cz, d = Math.hypot(dx, dz) || .01, t = tw - SIAP - d / LAJU; if (tw < 0 || d > R || t <= 0) return false;
    let k = (1 - Math.exp(-1.5 * t)) * (.12 + .88 * halus((R - d) / (R * .55))); if (tb >= 0) k *= 1 - halus((tb - (R - d) / 60) / PULANG); if (k < .0004) return false;
    const h = acak(x, z), i = acak(z, x + 3), j = acak(x + 7, z), keluar = k * (3 + 6 * i), samping = k * 4 * Math.sin(jam * .13 + h * 6), naik = k * (4 + 10 * h) + k * .6 * Math.sin(jam * .9 + i * 6.3);
    e.set(k * .3 * Math.sin(jam * .5 + h * 6.3), k * (j - .5) * 1.5, k * .3 * Math.sin(jam * .43 + j * 6.3)); q.setFromEuler(e);
    hasil.compose(p.set(px + (dx * keluar - dz * samping) / d, 3 + naik, pz + (dz * keluar + dx * samping) / d), q, SATU).multiply(M.makeTranslation(-px, -3, -pz)); return true;
  }
  const tapak = x => kawasan.kum.forEach(k => { if (k.nama === 'tapak') k.mati = !x; }); // tanah kavling tampak selama rumahnya melayang
  function pasangAngin(x) { kawasan.angin(x ? angkat : null); warga.angin(x ? angkat : null); tapak(x); kawasan.segarkan(); segarBayang(); }
  function redakan() { if (tw < 0) return; tw = tb = -1; pasangAngin(false); }

  // ---- pakaian: jubah bermotif kawung, ikat kepala, dan lingkaran daun di punggung
  const G = new THREE.Group(), dada = new THREE.Group(), kepala = new THREE.Group(); G.visible = false; G.add(dada, kepala); tokoh.G.add(G);
  const emas = new THREE.MeshStandardMaterial({ color: EMAS, metalness: .55, roughness: .38, emissive: EMAS, emissiveIntensity: .18, side: THREE.DoubleSide });
  const kain = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 384; const g = c.getContext('2d'); g.fillStyle = HIJAU; g.fillRect(0, 0, 256, 384); g.fillStyle = '#c79a2b';
    for (let y = 0; y < 13; y++) for (let x = 0; x < 9; x++) { g.save(); g.translate(x * 32, y * 32); for (let k = 0; k < 4; k++) { g.rotate(Math.PI / 2); g.beginPath(); g.ellipse(8.5, 8.5, 8.4, 4, Math.PI / 4, 0, 7); g.fill(); } g.restore(); }
    g.fillStyle = HIJAU; g.fillRect(20, 0, 216, 250); g.fillStyle = '#e3b32c'; for (const r of [[0, 0, 9, 384], [247, 0, 9, 384], [0, 374, 256, 10], [16, 250, 224, 5]]) g.fillRect(...r); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.MeshStandardMaterial({ map: t, roughness: .8, side: THREE.DoubleSide }); })();
  const NX = 8, NY = 10, jubah = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, NX, NY), kain); jubah.castShadow = true; jubah.frustumCulled = false;
  const kerah = new THREE.Mesh(new THREE.CylinderGeometry(.115, .25, .13, 20, 1, true), kain); kerah.scale.z = .74; kerah.position.set(0, .2, -.02); const tepi = new THREE.Mesh(new THREE.TorusGeometry(.25, .011, 6, 28).rotateX(Math.PI / 2), emas); tepi.scale.z = .74; tepi.position.set(0, .135, -.02);
  const daun = (() => { const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(.055, .08, 0, .21); s.quadraticCurveTo(-.055, .08, 0, 0); return new THREE.ShapeGeometry(s, 5); })();
  const lingkar = new THREE.Group(); lingkar.position.set(0, .16, -.34); lingkar.add(new THREE.Mesh(new THREE.TorusGeometry(.36, .009, 6, 48), emas)); for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(daun, emas), s = i / 12 * Math.PI * 2; m.position.set(Math.sin(s) * .38, Math.cos(s) * .38, 0); m.rotation.z = -s - .5; lingkar.add(m); }
  dada.add(jubah, kerah, tepi, lingkar); const ikat = new THREE.Mesh(new THREE.TorusGeometry(.103, .011, 6, 28).rotateX(Math.PI / 2), emas), pucuk = new THREE.Mesh(daun, emas); ikat.scale.z = 1.12; pucuk.scale.setScalar(.55); pucuk.position.set(0, 0, .122); kepala.add(ikat, pucuk);
  function kibar() { // jubah: makin cepat makin terangkat ke belakang
    const P = jubah.geometry.attributes.position, buka = .16 + Math.min(1.05, laju * .085) + (S.terbang ? .16 : 0); let y = .19, z = -.15; for (let j = 0; j <= NY; j++) { const f = j / NY, s = buka * (.55 + .45 * f) + .13 * f * Math.sin(jam * (3 + laju * .5) - f * 4), lebar = .43 + .42 * f; if (j) { y -= Math.cos(s) * .108; z -= Math.sin(s) * .108; } for (let i = 0; i <= NX; i++) { const u = i / NX * 2 - 1; P.setXYZ(j * (NX + 1) + i, u * lebar / 2, y, z + (1 - f) * .1 * u * u + .035 * f * Math.sin(u * 4 + jam * 4)); } } P.needsUpdate = true; jubah.geometry.computeVertexNormals(); }
  const ikutTulang = (g, b, o) => { const Q = o.dasarBayu ||= {}; Q[b.name] ||= (() => { let r = new THREE.Quaternion(); o.akar.traverse(m => { const i = m.isSkinnedMesh ? m.skeleton.bones.indexOf(b) : -1; if (i >= 0) r.setFromRotationMatrix(M.copy(m.skeleton.boneInverses[i]).invert()); }); return r.invert(); })();
    b.updateWorldMatrix(true, false); tokoh.G.updateWorldMatrix(true, false); M.copy(tokoh.G.matrixWorld).invert().multiply(b.matrixWorld).decompose(g.position, g.quaternion, a); g.quaternion.multiply(Q[b.name]); };

  // ---- daun beterbangan dan gelombang di tanah
  const N = ringan ? 120 : 240, D = new THREE.InstancedMesh(daun, new THREE.MeshStandardMaterial({ roughness: .7, side: THREE.DoubleSide, emissive: 0x3c5c20, emissiveIntensity: .35 }), N); D.frustumCulled = false; D.visible = false; { const c = new THREE.Color(); for (let i = 0; i < N; i++) D.setColorAt(i, c.set([0x35bea3, 0xe3b32c, 0x7fae4a][i % 3])); } adegan.add(D);
  const ombak = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 72, 1, true).translate(0, .5, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { k: { value: 0 }, t: { value: 0 } }, vertexShader: 'varying vec2 u_; void main(){ u_=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u_; uniform float k,t; void main(){ float g=.62+.38*sin(u_.x*170.+u_.y*9.-t*7.)*sin(u_.x*61.+t*3.); gl_FragColor=vec4(.80,.97,.91,k*g*pow(1.-u_.y,1.7)); }' })); m.visible = false; m.frustumCulled = false; m.renderOrder = 5; adegan.add(m); return m; });
  function efek() {
    const pusatY = S.tinggi - S.mata, luas = tw < 0 ? 0 : halus((tw - SIAP) / 2) * (tb < 0 ? 1 : 1 - halus(tb / 3)), giat = Math.max(luas, muncul > 0 && muncul < 1 ? 1 : 0); D.visible = wujud || muncul > 0; if (D.visible) { for (let i = 0; i < N; i++) { const h = acak(i, 1), j = acak(i, 2), dekat = i < N * (.1 + .5 * giat), s = jam * (.5 + h) * (luas > .1 ? .5 : 1.7) + i * 2.4, r = (.55 + j * .8) * (1 - luas) + luas * (4 + h * R * .75), y = (.1 + (h * 1.9 + jam * .35 * (.4 + j)) % 1.9) * (1 - luas) + luas * (-pusatY + 1.5 + j * 17 + Math.sin(jam + i) * .8), b = dekat || luas > .02 ? .34 + luas * (.6 + 2.3 * j) : 0; e.set(jam * 2 * j + i, s, jam * h * 3); q.setFromEuler(e); a.set(b, b, b); D.setMatrixAt(i, M.compose(p.set((luas > .02 ? S.x + (cx - S.x) * luas : S.x) + Math.cos(s) * r, pusatY + y, -(S.y) + (cz + S.y) * luas + Math.sin(s) * r), q, a)); } D.instanceMatrix.needsUpdate = true; }
    ombak.forEach((m, i) => { const t = tb >= 0 ? -1 : tw - SIAP - i * .28, r = t * LAJU; m.visible = tw >= 0 && t > 0 && r < R; if (!m.visible) return; m.position.set(cx, -.1, cz); m.scale.set(r, 3.4 - i * 1.2, r); m.material.uniforms.k.value = .62 * (1 - r / R); m.material.uniforms.t.value = jam; }); }

  // ---- tindakan
  const cara = () => sentuh ? 'Tongkat untuk arah, tombol Naik dan Turun untuk tinggi.' : 'W A S D arah, Spasi naik, Q turun, R untuk Hempas Bayu.';
  function berubah() { if (S.mode !== 'jalan' || S.kunci || S.kendara || kendali.sibuk()) return; if (wujud) { if (S.terbang || tw >= 0) return pesan('Mendarat dulu, baru kembali seperti semula.', 3000); wujud = false; S.bayu = false; pesan('Kembali seperti semula.', 2500); return; } wujud = S.bayu = true; muncul = 0; if (S.sudut === 'mata') kendali.aturSudut('jauh', .5); pesan('Kamu jadi Ki Bayu, Penjaga Angin. ' + (sentuh ? 'Tekan Terbang.' : 'Tekan T untuk terbang.'), 5000); }
  function terbang() { if (!wujud || S.mode !== 'jalan' || kendali.sibuk()) return; if (S.terbang) { if (tw >= 0) pulihkan(); S.mendarat = true; return; } if (rumah.diDalam(S.x, S.y)) return pesan('Keluar rumah dulu, baru terbang.', 3000); rumah.aktifkan(null); S.terbang = true; S.mendarat = false; S.udara = Math.max(S.udara || 0, .02); S.naikV = 0; S.dorong = 1; pesan(cara(), 6000); }
  function hempas() { if (!S.terbang || S.mendarat) return; if (tw >= 0) return pulihkan(); cx = S.x; cz = -S.y; tw = 0; tb = -1; pasangAngin(true); S.dorong = 1; pesan('Hempas Bayu!', 2500); }
  function pulihkan() { if (tb >= 0 || tw < 0) return; tb = 0; pesan('Semua pulang ke tempatnya.', 3500); }
  function batal() { redakan(); if (S.terbang) { S.terbang = S.mendarat = false; S.tinggi -= S.udara; S.udara = 0; } } // pindah tempat atau mode
  function perbarui(dt) { // sebelum gambar
    jam += dt; muncul = jepit(muncul + (wujud ? dt / .9 : -dt / .5)); S.lapang = (S.lapang || 0) + ((tw >= 0 ? 1 : 0) - (S.lapang || 0)) * (1 - Math.exp(-dt * 2.2));
    if (tw >= 0) { const dahulu = tw; tw += dt; if (dahulu < SIAP && tw >= SIAP && !tenang) S.getar = .7; if (tb >= 0 && (tb += dt) > R / 60 + PULANG + .1) { redakan(); if (!tenang) S.getar = .3; } else { kawasan.segarkan(); if (++bingkai % (ringan ? 6 : 3) === 0) segarBayang(); } }
    const mau = tw < 0 || tb >= 0 ? 0 : tw < SIAP ? 1 : tw < SIAP + 2.6 ? 2 : 0; S.himpun = (S.himpun || 0) + ((mau === 1 ? 1 : 0) - (S.himpun || 0)) * (1 - Math.exp(-dt * 11)); S.angkat = (S.angkat || 0) + ((mau === 2 ? 1 : 0) - (S.angkat || 0)) * (1 - Math.exp(-dt * 10));
  }
  function gaun(dt) { // sesudah tokoh diposekan
    const o = tokoh.orang(); G.visible = muncul > .02 && !!o && tokoh.G.visible; if (dt) { const v = Math.hypot(S.x - dulu[0], S.y - dulu[1], S.tinggi - dulu[2]) / dt; laju += ((v < 60 ? v : 0) - laju) * (1 - Math.exp(-dt * 5)); } dulu = [S.x, S.y, S.tinggi]; efek(); if (!G.visible) return;
    const T = tokoh.ruas(), k = S.mata / 1.6, m = halus(muncul); ikutTulang(dada, T.dada, o); ikutTulang(kepala, T.kepala, o); dada.scale.setScalar(k * (.2 + .8 * m)); kepala.scale.setScalar(k * (.2 + .8 * m)); ikat.position.y = .165; pucuk.position.y = .16; lingkar.rotation.z = jam * .5 + luasPutar(); kibar();
  }
  const luasPutar = () => tw < 0 ? 0 : tw * 2.4;
  return { aktif: () => wujud, berangin: () => tw >= 0, sibuk: () => !!S.terbang || tw >= 0, berubah, terbang, hempas, batal, perbarui, gaun, angkat };
}
