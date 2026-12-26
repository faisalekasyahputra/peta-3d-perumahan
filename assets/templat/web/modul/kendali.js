// Tiga cara bergerak: jalan (setinggi mata), drone (terbang bebas), peta (isometrik). Koordinat x, y kawasan; three = (x, tinggi, -y).
import * as THREE from 'three';
const { clamp, lerp } = THREE.MathUtils, halus = t => t * t * t * (t * (t * 6 - 15) + 10);
export const MATA = 1.6;

export function buatKendali({ kamera, kanvas, tongkat, halang, lantai = () => 0, saatKetuk }) {
  const S = { mode: 'jalan', x: 0, y: -16, tinggi: MATA, yaw: 0, pitch: 0, kunci: true, mata: MATA, sudut: 'mata', ikut: false };       // jalan & drone
  const P = { x: 26, y: 92, azimut: -.5, miring: .74, jarak: 640, z: 0, fov: 20, min: 70, max: 900 };                                // peta
  const O = { x: 0, y: 0, z: 1.9, azimut: .5, miring: .22, jarak: 15, fov: 42, min: 6, max: 60 };                       // orbit satu rumah
  let ingat = null;                                                                                // posisi jalan kaki terakhir
  const putaran = () => S.mode === 'peta' ? P : S.mode === 'orbit' ? O : null;
  const tekan = new Set(), jari = new Map(), stik = { x: 0, y: 0 }, laju = new THREE.Vector3(); let naik = 0, lari = false, tuju = null, lintas = null, cubit = null, geser = 0, diam = 0;
  const e = new THREE.Euler(0, 0, 0, 'YXZ'), v = new THREE.Vector3(), q = new THREE.Quaternion(), M = new THREE.Matrix4();
  const tegak = () => kanvas.clientWidth < kanvas.clientHeight;

  function pose(mode = S.mode) { // pose kamera yang diminta mode sekarang
    if (mode === 'peta' || mode === 'orbit') {
      const V = mode === 'peta' ? P : O, j = V.jarak * (tegak() ? 1.55 : 1), c = Math.cos(V.miring);
      const pos = new THREE.Vector3(V.x + Math.sin(V.azimut) * c * j, Math.max(V.z + Math.sin(V.miring) * j, .4), -(V.y - Math.cos(V.azimut) * c * j));
      M.lookAt(pos, v.set(V.x, V.z, -V.y), kamera.up); return { pos, rot: new THREE.Quaternion().setFromRotationMatrix(M), fov: V.fov };
    }
    if (mode === 'jalan' && S.sudut !== 'mata') { // orang ketiga: kamera di belakang tokoh, maju sendiri bila ada dinding
      const N = S.kendara, bahu = S.sudut === 'bahu', mau = N ? N.kamera * (bahu ? .72 : 1) : (bahu ? 1.75 : 3.7) + (S.terbang ? 1.4 + 6 * (S.lapang || 0) : 0), p = clamp(S.pitch - (bahu ? .06 : .16) - .34 * (S.terbang && S.lapang || 0), -1.2, .35), c = Math.cos(S.yaw), s = Math.sin(S.yaw), kaki = S.tinggi - S.mata, z0 = N ? N.atas : kaki + S.mata * (bahu ? .98 : .92), sisi = bahu && !N ? .42 : 0;
      let gx = S.x, gy = S.y; for (let i = 1; i <= 3; i++) { const x = S.x + c * sisi * i / 3, y = S.y + s * sisi * i / 3; if (sisi && halang.pejal(x, y, .2)) break; gx = x; gy = y; }
      const mx = s * Math.cos(p), my = -c * Math.cos(p); let d = 0; for (; d < mau; d += .1) if (!(S.terbang && (S.udara > 8 || S.lapang > .05)) && halang.pejal(gx + mx * d, gy + my * d, .2)) break; d = Math.max(.05, Math.min(d - .1, mau));
      S.jauh = d < S.jauh ? d : S.jauh + (d - S.jauh) * .07; d = S.jauh || (S.jauh = d); const x = gx + mx * d, y = gy + my * d, atap = S.udara < 3 && halang.beratap(x, y) || S.udara < 3 && halang.beratap(S.x, S.y) ? kaki + 2.3 : 99;
      const k = clamp((d - .45) / .55, 0, 1); // ruang sempit: kamera masuk ke mata tokoh
      e.set(lerp(S.pitch, p, k), S.yaw, 0); return { pos: new THREE.Vector3(S.x, S.tinggi, -S.y).lerp(v.set(x, clamp(z0 - Math.sin(p) * d + (bahu ? .06 : .28), .3, atap), -y), k), rot: new THREE.Quaternion().setFromEuler(e), fov: lerp((tegak() ? 74 : 60) + 13 * (S.lebar || 0), tegak() ? 72 : 56, k) };
    }
    const N = mode === 'jalan' && S.kendara, d = N ? (N.jenis === 'mobil' ? 1.1 : .3) : 0; // dari mata pengemudi; mobil: dari atas kap
    e.set(S.pitch, S.yaw, 0); return { pos: new THREE.Vector3(S.x + (N ? Math.sin(N.r) * d : 0), N ? 1.45 : S.tinggi, -(S.y - (N ? Math.cos(N.r) * d : 0))), rot: new THREE.Quaternion().setFromEuler(e), fov: mode === 'drone' ? (tegak() ? 68 : 52) : (tegak() ? 74 : 60) + 13 * (S.lebar || 0) };
  }
  const pasang = p => { kamera.position.copy(p.pos); kamera.quaternion.copy(p.rot); if (Math.abs(kamera.fov - p.fov) > .01) { kamera.fov = p.fov; kamera.updateProjectionMatrix(); } };
  function pindah(detik = 1.6) { // dari pose layar sekarang ke pose mode, melengkung bila jauh
    const ke = pose(), dari = { pos: kamera.position.clone(), rot: kamera.quaternion.clone(), fov: kamera.fov }, d = Math.hypot(ke.pos.x - dari.pos.x, ke.pos.z - dari.pos.z);
    tuju = null; laju.set(0, 0, 0); lintas = detik <= 0 ? null : { dari, t: 0, detik: detik + Math.min(1.6, d / 120), naik: S.mode === 'jalan' && dari.pos.y < 5 && d > 6 ? Math.min(26, 5 + d * .22) : 0 }; if (!lintas) pasang(ke);
  }
  function aturMode(m, detik) {
    const lama = S.mode; if (m === lama) return; if (lama === 'jalan') ingat = { x: S.x, y: S.y, yaw: S.yaw, pitch: S.pitch }; S.mode = m;
    if (m === 'jalan') { if (ingat) Object.assign(S, ingat); S.tinggi = S.mata + lantai(S.x, S.y); carikanTempat(); }
    if (m === 'drone') { S.tinggi = 24; S.pitch = -.42; if (lama === 'peta') { S.x = P.x; S.y = P.y - 40; S.yaw = 0; } if (lama === 'orbit') { S.x = O.x; S.y = O.y; } S.x += Math.sin(S.yaw) * 22; S.y -= Math.cos(S.yaw) * 22; }
    if (m === 'peta') Object.assign(P, { x: 26, y: 92, jarak: 640, azimut: -.5, miring: .74 });
    if (m === 'orbit') Object.assign(O, { fov: 42, max: 60, miring: .22, jarak: 15 });
    pindah(detik);
  }
  function kitari(x, y, r, detik) { Object.assign(O, { x, y, z: 1.9, azimut: r + .5, miring: .22, jarak: 15, fov: 42, max: 60 }); if (S.mode !== 'orbit') aturMode('orbit', detik); else pindah(detik); }
  function pandang(id, r, detik) { // atas, depan, samping: lensa sangat panjang supaya mendekati gambar tampak
    const V = putaran(); V.miring = id === 'atas' ? 1.5695 : .03; V.azimut = id === 'samping' ? r + Math.PI / 2 : id === 'depan' ? r : V === P ? 0 : r;
    if (V === O) Object.assign(O, { fov: 9, max: 260, jarak: id === 'depan' ? 62 : 105, z: 2.2 }); pindah(detik);
  }
  function carikanTempat() { // titik bebas terdekat, spiral
    for (let r = 0; r < 60; r += .8) for (let a = 0; a < 6.28; a += r ? .8 / r : 7) { const x = S.x + Math.cos(a) * r, y = S.y + Math.sin(a) * r; if (!halang(x, y, .5)) { S.x = x; S.y = y; return; } } }
  function ke(t, detik, lewat) { // lewat: [x, y] titik antara, misalnya ambang pintu, supaya tidak melambung atau menembus dinding
    S.mode = 'jalan'; Object.assign(S, { x: t.x, y: t.y, yaw: t.yaw || 0, pitch: t.pitch || 0, tinggi: S.mata + lantai(t.x, t.y) }); pindah(detik); if (lintas && lewat) { const a = lintas.dari.pos, b = pose().pos, v = new THREE.Vector3(lewat[0], b.y, -lewat[1]), u = a.distanceTo(v), w = v.distanceTo(b); if (u < 14) { lintas.lewat = v; lintas.bagi = u / (u + w); lintas.naik = 0; } } }

  const K = { KeyW: 'w', ArrowUp: 'w', KeyS: 's', ArrowDown: 's', KeyA: 'a', KeyD: 'd', ArrowLeft: 'kiri', ArrowRight: 'kanan', KeyQ: 'turun', KeyE: 'naik', Space: 'naik', ShiftLeft: 'lari', ShiftRight: 'lari' };
  addEventListener('keydown', ev => { if (/INPUT|SELECT|BUTTON/.test(ev.target.tagName) && /Arrow|Space|Enter/.test(ev.code)) return; if (K[ev.code] && !ev.ctrlKey && !ev.metaKey) { tekan.add(K[ev.code]); tuju = null; if (ev.code.startsWith('Arrow')) ev.preventDefault(); } });
  addEventListener('keyup', ev => tekan.delete(K[ev.code])); addEventListener('blur', () => { tekan.clear(); jari.clear(); cubit = null; });
  kanvas.addEventListener('pointerdown', ev => { if (S.kunci) return; kanvas.setPointerCapture(ev.pointerId); jari.set(ev.pointerId, { x: ev.clientX, y: ev.clientY, putar: ev.button === 2 || ev.shiftKey }); geser = jari.size > 1 ? 99 : 0; cubit = null; });
  kanvas.addEventListener('pointermove', ev => {
    const j = jari.get(ev.pointerId); if (!j || S.kunci) return; const dx = ev.clientX - j.x, dy = ev.clientY - j.y; j.x = ev.clientX; j.y = ev.clientY; geser += Math.abs(dx) + Math.abs(dy);
    const V = putaran();
    if (V) {
      if (jari.size === 2) { const [a, b] = [...jari.values()], d = Math.hypot(a.x - b.x, a.y - b.y), s = Math.atan2(b.y - a.y, b.x - a.x); if (cubit) { V.jarak = clamp(V.jarak * cubit.d / d, V.min, V.max); let ds = s - cubit.s; if (ds > Math.PI) ds -= 2 * Math.PI; if (ds < -Math.PI) ds += 2 * Math.PI; if (V === P) P.azimut += ds; } cubit = { d, s }; return; }
      if (j.putar || V === O) { V.azimut -= dx * .006; V.miring = clamp(V.miring + dy * .004, V === O ? -.05 : .35, 1.5695); return; }
      const m = 2 * Math.tan(P.fov / 2 * Math.PI / 180) * P.jarak * (tegak() ? 1.55 : 1) / kanvas.clientHeight, c = Math.cos(P.azimut), s = Math.sin(P.azimut), u = -dx * m, w = dy * m / Math.sin(P.miring);
      P.x = clamp(P.x + u * c - w * s, -60, 110); P.y = clamp(P.y + u * s + w * c, -25, 200);
    } else { const f = kamera.fov / kanvas.clientHeight * Math.PI / 180 * 1.35; S.yaw += dx * f; S.pitch = clamp(S.pitch + dy * f, -1.35, 1.1); diam = 1.2; }
  });
  const lepas = ev => { if (!jari.delete(ev.pointerId)) return; cubit = null; if (geser < 7 && ev.type === 'pointerup' && !S.kunci) saatKetuk?.(ev.clientX, ev.clientY); };
  kanvas.addEventListener('pointerup', lepas); kanvas.addEventListener('pointercancel', lepas); kanvas.addEventListener('contextmenu', ev => ev.preventDefault());
  kanvas.addEventListener('wheel', ev => { ev.preventDefault(); if (S.kunci) return; const k = Math.exp(clamp(ev.deltaY, -200, 200) * .0012); const V = putaran(); if (V) V.jarak = clamp(V.jarak * k, V.min, V.max); else if (S.mode === 'drone') S.tinggi = clamp(S.tinggi * k, 3, 130); }, { passive: false });
  { // tongkat sentuh
    const tuas = tongkat.firstElementChild; let id = null;
    const gerak = ev => { const b = tongkat.getBoundingClientRect(), r = b.width / 2, x = (ev.clientX - b.x - r) / r, y = (ev.clientY - b.y - r) / r, d = Math.max(1, Math.hypot(x, y)); stik.x = x / d; stik.y = y / d; tuas.style.transform = `translate(${stik.x * r * .55}px,${stik.y * r * .55}px)`; tuju = null; };
    tongkat.addEventListener('pointerdown', ev => { if (id !== null && tongkat.hasPointerCapture(id)) return; id = ev.pointerId; tongkat.setPointerCapture(id); gerak(ev); }); tongkat.addEventListener('pointermove', ev => ev.pointerId === id && gerak(ev));
    const usai = ev => { if (ev.pointerId !== id) return; id = null; stik.x = stik.y = 0; tuas.style.transform = ''; }; tongkat.addEventListener('pointerup', usai); tongkat.addEventListener('pointercancel', usai);
  }

  const GAYA = 12.5, LONCAT = 4.1; // melompat setinggi 0,67 m
  function lompat() { if (S.mode !== 'jalan' || S.kunci || S.kendara || S.terbang || lintas || S.udara > 0) return false; S.naikV = LONCAT; S.udara = .001; return true; }
  function masukan() { const p = { maju: (tekan.has('w') ? 1 : 0) - (tekan.has('s') ? 1 : 0) - stik.y, samping: (tekan.has('d') || tekan.has('kanan') ? 1 : 0) - (tekan.has('a') || tekan.has('kiri') ? 1 : 0) + stik.x }; return { maju: clamp(p.maju, -1, 1), samping: clamp(p.samping, -1, 1) }; }
  function layar(dt) { diam = Math.max(0, diam - dt); if (!meluncur(dt)) pasang(pose()); } // saat berkendara letaknya diatur kemudi.js
  function meluncur(dt) {
    if (lintas) { lintas.t += dt / lintas.detik; const k = halus(Math.min(1, lintas.t)), a = lintas.dari, b = pose();
      const L = lintas; if (!L.lewat) kamera.position.lerpVectors(a.pos, b.pos, k); else if (k < L.bagi) kamera.position.lerpVectors(a.pos, L.lewat, k / L.bagi); else kamera.position.lerpVectors(L.lewat, b.pos, (k - L.bagi) / (1 - L.bagi)); kamera.position.y += Math.sin(k * Math.PI) * lintas.naik; kamera.quaternion.slerpQuaternions(a.rot, b.rot, k); kamera.fov = lerp(a.fov, b.fov, k); kamera.updateProjectionMatrix(); if (lintas.t >= 1) lintas = null; return true; } }
  function perbarui(dt) {
    if (meluncur(dt)) return;
    let maju = (tekan.has('w') ? 1 : 0) - (tekan.has('s') ? 1 : 0) - stik.y, samping = (tekan.has('d') ? 1 : 0) - (tekan.has('a') ? 1 : 0) + stik.x; const putar = (tekan.has('kiri') ? 1 : 0) - (tekan.has('kanan') ? 1 : 0), p = Math.hypot(maju, samping); if (p > 1) { maju /= p; samping /= p; }
    if (S.mode === 'orbit') { O.azimut -= (putar + samping) * dt * 1.1; O.jarak = clamp(O.jarak * (1 - maju * dt), O.min, O.max); pasang(pose()); return; }
    if (S.mode === 'peta') { P.azimut -= putar * dt * 1.1; const g = P.jarak * .5 * dt, c = Math.cos(P.azimut), s = Math.sin(P.azimut); P.x = clamp(P.x + (samping * c - maju * s) * g, -60, 110); P.y = clamp(P.y + (samping * s + maju * c) * g, -25, 200); pasang(pose()); return; }
    S.yaw += putar * dt * 1.5; const terbang = S.mode === 'drone', cepat = (terbang ? 6 + S.tinggi * .35 : 2.4) * (tekan.has('lari') || lari ? 2 : 1), c = Math.cos(S.yaw), s = Math.sin(S.yaw);
    let vx = (samping * c - maju * s) * cepat, vy = (samping * s + maju * c) * cepat;
    if (tuju) { const dx = tuju.x - S.x, dy = tuju.y - S.y, d = Math.hypot(dx, dy); if (d < .25) tuju = null; else { const l = Math.min(4.2, d * 2); vx = dx / d * l; vy = dy / d * l; } }
    const h = 1 - Math.exp(-dt * 8); laju.x += (vx - laju.x) * h; laju.y += (vy - laju.y) * h; const nx = S.x + laju.x * dt, ny = S.y + laju.y * dt;
    if (terbang) { S.x = clamp(nx, -110, 140); S.y = clamp(ny, -90, 230); const z = (tekan.has('naik') ? 1 : 0) - (tekan.has('turun') ? 1 : 0) + naik; laju.z += (z * (4 + S.tinggi * .3) - laju.z) * h; S.tinggi = clamp(S.tinggi + laju.z * dt, 3, 130); }
    else if (S.terbang) { // bayu.js
      const g = 3.2, bx = laju.x * dt * (g - 1), by = laju.y * dt * (g - 1), angin = S.lapang > .05, lolos = (x, y) => S.udara > 8 || angin || !halang(x, y, .4), X = clamp(nx + bx, -75, 185), Z = clamp(ny + by, -45, 235); if (lolos(X, S.y)) S.x = X; else laju.x = 0; if (lolos(S.x, Z)) S.y = Z; else laju.y = 0;
      const diatas = halang(S.x, S.y, .4), z = (tekan.has('naik') ? 1 : 0) - (tekan.has('turun') ? 1 : 0) + naik; S.dorong = Math.max(0, (S.dorong || 0) - dt); if (S.mendarat && diatas && !angin && S.udara < 9) { S.mendarat = false; S.dorong = .6; S.gagal?.(); }
      S.naikV += ((S.mendarat ? angin ? 0 : -Math.min(9, 1.2 + S.udara * 1.3) : (S.dorong ? 5.5 : 0) + clamp(z, -1, 1) * 7) - S.naikV) * (1 - Math.exp(-dt * 6)); const dasar = S.mendarat ? 0 : diatas ? Math.min(S.udara, 8.2) : .9; S.udara = Math.min(48, S.udara + S.naikV * dt); if (S.udara < dasar) { S.udara = dasar; S.naikV = Math.max(0, S.naikV); }
      if (S.mendarat && S.udara <= 0) { S.udara = 0; S.terbang = S.mendarat = false; S.hentak = .2; laju.set(0, 0, 0); } S.tinggi = S.mata + lantai(S.x, S.y) + S.udara; diam = Math.max(0, diam - dt); }
    else { const bebas = (x, y) => (!halang(x, y) || (halang(S.x, S.y) && !halang(x, y, .05))) && !halang.hidup?.(x, y, S.x, S.y); if (bebas(nx, S.y)) S.x = nx; else { laju.x = 0; } if (bebas(S.x, ny)) S.y = ny; else { laju.y = 0; } if (tuju && Math.hypot(laju.x, laju.y) < .05) tuju = null;
      // kamera ikut arah jalan: berputar halus ke belakang tokoh, berhenti selama jari menengok. Mundur lurus tidak membalik kamera, kecuali berjalan ke titik yang diketuk
      diam = Math.max(0, diam - dt); const l = Math.hypot(laju.x, laju.y); if (S.ikut && !diam && l > .4) { const b = Math.atan2(-laju.x, laju.y) - S.yaw, a = Math.atan2(Math.sin(b), Math.cos(b)); S.yaw += (tuju ? clamp(a, -1.2, 1.2) : Math.sin(a)) * Math.min(1, l / 2.4) * (1 - Math.exp(-dt * 1.9)); }
      let z = S.tinggi - (S.udara || 0); z += (S.mata + lantai(S.x, S.y) - z) * (1 - Math.exp(-dt * 9)); S.hentak = Math.max(0, (S.hentak || 0) - dt); if (S.udara > 0) { S.udara += S.naikV * dt; S.naikV -= GAYA * dt; if (S.udara <= 0) { S.udara = 0; S.hentak = .2; } } S.tinggi = z + (S.udara || 0); }
    pasang(pose()); if (S.getar > 0) { S.getar -= dt; const k = S.getar * .22; kamera.position.x += Math.sin(S.getar * 71) * k; kamera.position.y += Math.sin(S.getar * 93) * k; }
  }
  return { lompat, masukan, layar, menengok: () => diam > 0, S, P, O, aturLari: x => lari = x, aturSudut(id, detik) { if (S.sudut === id) return; S.sudut = id; S.jauh = 0; if (S.mode === 'jalan' && !S.kunci) pindah(detik); }, perbarui, aturMode, kitari, pandang, pindah, ke, pose, aturNaik: n => naik = n, jalanKe: (x, y) => { tuju = { x, y }; }, sibuk: () => !!lintas };
}
