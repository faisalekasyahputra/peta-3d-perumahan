// Tokoh pengunjung: berjalan mengikuti kendali, dilihat dari mata, bahu, atau belakang.
export const TOKOH = [['orang-bapak', 'Bapak', 1.6], ['orang-ibu', 'Ibu', 1.52], ['orang-remaja', 'Remaja', 1.56], ['orang-anak-perempuan', 'Anak perempuan', 1.12], ['orang-anak-laki', 'Anak laki-laki', 1.2]]; // aset, nama, tinggi mata
// Pose jatuh: arah tiap ruas di kerangka tokoh (x ke samping luar, y ke kepala, z ke depan dada)
const RUAS = ['perut', 'dada', 'leher', 'kepala', 'lengan', 'hasta', 'tangan', 'paha', 'betis'], POSE = {
  panik: [[0, 1, -.1], [0, 1, -.2], [0, .85, -.5], [0, .7, -.7], [.8, .55, -.1], [.3, .9, .2], [.3, .9, .2], [.4, -.85, .2], [.2, -.75, -.6]],
  kapar: [[0, 1, 0], [0, 1, -.03], [0, 1, -.1], [0, 1, -.2], [.93, .36, -.05], [.5, .86, .04], [.4, .9, .02], [.42, -.9, 0], [.3, -.95, -.03]],
  melayang: [[0, 1, .04], [0, 1, 0], [0, 1, 0], [0, 1, .05], [.5, -.85, -.12], [.38, -.9, .2], [.3, -.95, .15], [.1, -.97, .22], [.05, -.9, -.42]],
  himpun: [[0, 1, .16], [0, 1, .14], [0, 1, .1], [0, 1, .12], [.5, -.78, .36], [-.5, .12, .85], [-.5, .3, .8], [.14, -.8, .58], [.05, -.85, -.5]],
  angkat: [[0, 1, -.06], [0, 1, -.12], [0, 1, -.12], [0, 1, -.2], [.82, .56, .08], [.5, .86, .12], [.45, .88, .1], [.14, -.98, .02], [.08, -.96, -.25]],
  lompat: [[0, 1, .12], [0, 1, .1], [0, 1, .02], [0, 1, 0], [.75, .1, .45], [.35, .7, .55], [.3, .8, .4], [.16, -.72, .68], [.06, -.8, -.6]],
  jongkok: [[0, .95, .3], [0, .94, .34], [0, 1, .1], [0, 1, .06], [.45, -.8, .35], [.1, -.75, .6], [.1, -.8, .5], [.24, -.58, .78], [.1, -.9, -.42]] };
export function buatTokoh(THREE, { adegan, warga }) {
  const G = new THREE.Group(), bayang = warga.buatBayang(); G.visible = bayang.visible = false; adegan.add(G, bayang); bayang.scale.set(.66, 1, .58);
  let orang = null, nama = '', arah = Math.PI, fase = 0, gerak = 0, lari = 0, sapa = 0, lx = 0, ly = 0; const kas = {};
  let J = null; const Y = new THREE.Vector3(0, 1, 0), a = new THREE.Vector3(), u = new THREE.Vector3(), q = new THREE.Quaternion(), p = new THREE.Quaternion(), e = new THREE.Euler();
  function tekuk(o, campur, sisa, t) { // putar ruas ke arah pose; mengembalikan tinggi pinggul bila telapak menapak
    const T = o.ruas ||= (() => { const r = {}; o.akar.traverse(b => { if (b.isBone) r[b.name] = b; }); return r; })(), hitung = sisa => { const D = {}; (function jalan(b, Q) {
      const n = b.name.replace(/_k[ia]$/, ''), s = b.name.endsWith('_ka') ? -1 : 1, i = RUAS.indexOf(n); q.copy(Q).multiply(b.quaternion);
      if (i >= 0 && sisa > 0) { u.set(0, 0, 0); for (const k in campur) u.add(a.fromArray(POSE[k][i]).normalize().multiplyScalar(campur[k])); if (i > 3) { u.x *= s; const g = .55 * campur.panik * Math.sin(t * 19 + s * 1.57 + i); u.z += g; } u.normalize(); a.copy(Y).applyQuaternion(q); p.setFromUnitVectors(a, u).multiply(q); b.quaternion.slerp(Q.clone().invert().multiply(p), sisa); q.copy(Q).multiply(b.quaternion); }
      const W = D[b.name] = q.clone(); for (const c of b.children) if (c.isBone) jalan(c, W); })(T.pinggul, new THREE.Quaternion());
      return Math.min(...['_ki', '_ka'].map(s => a.copy(T['betis' + s].position).applyQuaternion(D['paha' + s]).y + u.copy(T['kaki' + s].position).applyQuaternion(D['betis' + s]).y + T['paha' + s].position.y)); };
    o.asli = Object.values(T).map(b => [b, b.quaternion.clone()]); const tumit = T.pinggul.position.y + hitung(0); return tumit - hitung(sisa);
  }
  const beda = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));
  async function pakai(n) { nama = n; const o = kas[n] ||= await warga.orang(n); if (nama !== n) return; if (orang) G.remove(orang.akar); orang = o; o.L0.visible = true; if (o.L1) o.L1.visible = false; G.add(o.akar); }
  return { G, pakai, orang: () => orang, ruas: () => orang.ruas ||= (() => { const r = {}; orang.akar.traverse(b => { if (b.isBone) r[b.name] = b; }); return r; })(), nama: () => nama, melambai: () => sapa > 0, jatuh(x) { J = x; if (x) gerak = lari = sapa = 0; }, lambai() { sapa = 2.6; },
    perbarui(dt, S, tampak, lantai) {
      const dx = S.x - lx, dy = S.y - ly, d = Math.hypot(dx, dy), pindah = d > 1.5; lx = S.x; ly = S.y; sapa = Math.max(0, sapa - dt);
      const v = pindah || !dt ? 0 : d / dt; gerak += (Math.min(1, v / 1.2) - gerak) * (1 - Math.exp(-dt * 9)); if (pindah) arah = S.yaw + Math.PI;
      if (v > .15) arah += beda(Math.atan2(dx, -dy), arah) * (1 - Math.exp(-dt * 10)); // 0 = menghadap -y
      const N = S.kendara; G.visible = bayang.visible = !!orang && tampak && N?.jenis !== 'mobil'; if (!G.visible) return;
      if (N) { if (orang.asli) { for (const [b, x] of orang.asli) b.quaternion.copy(x); orang.asli = null; } bayang.visible = false; arah = N.r; G.position.copy(N.badan.position); G.rotation.copy(N.badan.rotation); const A = orang.aksi; for (const k in A) A[k].setEffectiveWeight(k === N.klip ? 1 : 0); if (N.klip === 'kayuh') { A.kayuh.timeScale = 0; A.kayuh.time = ((N.jarak || 0) / 3.7 + 1e4) % 1 * A.kayuh.getClip().duration; } orang.mix.update(dt); return; } // duduk di motor atau sepeda
      G.position.set(S.x, lantai, -S.y); G.rotation.set(0, arah, 0, 'YXZ'); const udara = S.udara || 0; bayang.position.set(S.x, lantai - udara + .014, -S.y);
      if (orang.asli) { for (const [b, x] of orang.asli) b.quaternion.copy(x); orang.asli = null; } bayang.scale.set(.66, 1, .58);
      const A = orang.aksi; lari += ((A.lari && v > 3.3 ? 1 : 0) - lari) * (1 - Math.exp(-dt * 8)); // jalan 2,4 m/s, lari 4,8 m/s; keduanya mulai dari kaki kiri mendarat, jadi fasenya sama
      if (v) fase += Math.min(d, 1) / (orang.langkah * Math.max(1, .62 + v * .2) * (1 - lari) + (orang.lari || 1) * lari); // makin cepat, langkahnya makin panjang
      const w = sapa > 0 && gerak < .3 && A.lambai ? Math.min(1, sapa * 4, (2.6 - sapa) * 5) : 0;
      for (const k in A) A[k].setEffectiveWeight(k === 'jalan' ? gerak * (1 - w) * (1 - lari) : k === 'lari' ? gerak * (1 - w) * lari : k === 'lambai' ? w : k === 'diam' ? (1 - gerak) * (1 - w) : 0);
      for (const k of ['jalan', 'lari']) if (A[k]) { A[k].timeScale = 0; A[k].time = (fase % 1) * A[k].getClip().duration; } orang.mix.update(dt);
      if (!J && S.terbang) { const r = Math.min(1, udara / .5), h = S.himpun || 0, n = S.angkat || 0; tekuk(orang, { panik: 0, melayang: Math.max(.001, 1 - h - n), himpun: h, angkat: n }, r, 0); G.rotation.set(Math.min(.75, v * .045) * r * (1 - n), arah, 0, 'YXZ'); G.position.y += Math.sin(performance.now() / 520) * .05 * r; bayang.scale.multiplyScalar(Math.max(.35, 1 - udara * .03)); }
      else if (!J && (udara > 0 || S.hentak > 0)) { const w = udara > 0 ? Math.min(1, udara / .22) * .9 : S.hentak / .2 * .45, h = tekuk(orang, udara > 0 ? { panik: 0, lompat: 1 } : { panik: 0, jongkok: 1 }, w, 0); if (!udara) G.position.y += h - orang.ruas.pinggul.position.y; bayang.scale.multiplyScalar(1 - .35 * udara); }
      if (J) { // jatuh.js: letak pinggul, kemiringan, dan campuran pose
        const h = tekuk(orang, { panik: 1 - J.kapar, kapar: J.kapar * (1 - J.bangun), jongkok: J.bangun }, J.sisa, J.t), P = orang.ruas.pinggul, r = Math.sin(J.miring * Math.PI / 180) * J.rendah;
        arah = S.yaw + Math.PI; G.quaternion.setFromAxisAngle(Y, arah).multiply(q.setFromEuler(e.set(J.miring * Math.PI / 180, 0, J.guling, 'ZXY')));
        G.position.set(S.x, lantai + J.z + (h - J.z) * J.kaki, -S.y).sub(a.copy(P.position).applyQuaternion(G.quaternion)); bayang.scale.set((.66 + .5 * r) * J.rendah, 1, (.58 + 1.35 * r) * J.rendah); bayang.rotation.y = arah;
      }
    } };
}
