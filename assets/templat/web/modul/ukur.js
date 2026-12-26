// Alat ukur: dua ketukan pada permukaan model, garis tegak lurus sumbu bila menempel sumbu.
import * as THREE from 'three';
export function buatUkur({ adegan, kamera, kawasan, label }) {
  const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3)), garis = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xc8322b, depthTest: false, toneMapped: false })), sinar = new THREE.Raycaster(), titik = [], alas = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), t = new THREE.Vector3();
  garis.renderOrder = 99; garis.frustumCulled = false; garis.visible = false; adegan.add(garis); let hidup = false;
  function kena(px, py) { sinar.setFromCamera(new THREE.Vector2(px / innerWidth * 2 - 1, 1 - py / innerHeight * 2), kamera); sinar.camera = kamera; let b = null;
    const benda = kawasan.kum.filter(k => !k.tanaman && !k.mati).flatMap(k => k.tingkat.flatMap(t => t.benda)).filter(m => m.visible && !m.userData.garis); for (const m of benda) m.boundingSphere = null; // salinan berubah tiap pandangan
    for (const k of sinar.intersectObjects(benda, false)) { b = k.point; break; } const g = sinar.ray.intersectPlane(alas, new THREE.Vector3()); return b && (!g || b.distanceTo(kamera.position) < g.distanceTo(kamera.position) + .02) ? b : g; }
  function gambar(a, b) { geo.attributes.position.setXYZ(0, a.x, a.y, a.z); geo.attributes.position.setXYZ(1, b.x, b.y, b.z); geo.attributes.position.needsUpdate = true; garis.visible = true; const s = [['x', 0xc8322b], ['z', 0x2f8a45], ['y', 0x2b5fc0]].find(([k]) => { const d = b.clone().sub(a); return Math.abs(d[k]) > d.length() * .998; }); garis.material.color.set(s ? s[1] : 0x222222); }
  const teks = () => titik.length === 2 ? titik[0].distanceTo(titik[1]).toFixed(2).replace('.', ',') + ' m' : '';
  return { atur(x) { hidup = x; titik.length = 0; garis.visible = false; label.hidden = true; }, aktif: () => hidup,
    ketuk(px, py) { const p = kena(px, py); if (!p) return ''; if (titik.length === 2) titik.length = 0; titik.push(p); if (titik.length === 1) { garis.visible = false; label.hidden = true; } else gambar(...titik); return teks(); },
    gerak(px, py) { if (!hidup || titik.length !== 1) return; const g = kena(px, py); if (g) gambar(titik[0], g); },
    perbarui() { if (!hidup || titik.length !== 2) return; t.addVectors(...titik).multiplyScalar(.5).project(kamera); label.hidden = t.z > 1; label.textContent = teks(); label.style.translate = `${((t.x + 1) / 2 * innerWidth).toFixed(1)}px ${((1 - t.y) / 2 * innerHeight).toFixed(1)}px`; }, teks };
}
