// Jalur kamera pembuka: langit -> menembus awan -> kawasan -> gerbang. Deterministik: poseDi(detik) selalu sama untuk detik yang sama.
export const DURASI = 14;

// detik, posisi, titik pandang, fov lanskap, fov potret, mundur potret (0..1)
const KUNCI = [
  [0.0, [66, 420, 480], [0, 338, -200], 42, 56, 0],
  [2.4, [56, 384, 392], [0, 232, -150], 42, 56, .2],
  [4.4, [42, 275, 296], [-2, 96, -70], 45, 59, .6],
  [5.7, [30, 192, 236], [-4, 28, -56], 49, 63, 1],
  [7.2, [10, 129, 176], [-6, 2, -52], 45, 60, 1],
  [9.2, [-22, 68, 104], [-5, 2, -42], 43, 58, .8],
  [11.2, [-19, 26, 56], [-1, 3, -34], 45, 59, .4],
  [12.7, [-4.6, 6.4, 21], [.4, 2.1, -31], 48, 61, .1],
  [14.0, [.6, 1.7, 6.5], [.6, 1.7, -30], 50, 62, 0],
];

// Spline kubik C2 (kecepatan dan percepatan menerus). Awal meluncur pelan, akhir berhenti.
function spline(T, Y, v0) {
  const n = T.length, a = Array(n), b = Array(n), m = Array(n); b[0] = 1; a[0] = 0; m[0] = v0;
  const A = [0], B = [1], C = [0], D = [v0];
  for (let i = 1; i < n - 1; i++) { const h0 = T[i] - T[i - 1], h1 = T[i + 1] - T[i]; A[i] = 1 / h0; B[i] = 2 * (1 / h0 + 1 / h1); C[i] = 1 / h1; D[i] = 3 * ((Y[i] - Y[i - 1]) / h0 ** 2 + (Y[i + 1] - Y[i]) / h1 ** 2); }
  A[n - 1] = 0; B[n - 1] = 1; D[n - 1] = 0; C[n - 1] = 0;
  for (let i = 1; i < n; i++) { const w = A[i] / B[i - 1]; B[i] -= w * C[i - 1]; D[i] -= w * D[i - 1]; }
  m[n - 1] = D[n - 1] / B[n - 1]; for (let i = n - 2; i >= 0; i--) m[i] = (D[i] - C[i] * m[i + 1]) / B[i];
  return t => { let i = 0; while (i < n - 2 && t > T[i + 1]) i++; const h = T[i + 1] - T[i], s = (t - T[i]) / h, s2 = s * s, s3 = s2 * s; return (2 * s3 - 3 * s2 + 1) * Y[i] + (s3 - 2 * s2 + s) * h * m[i] + (3 * s2 - 2 * s3) * Y[i + 1] + (s3 - s2) * h * m[i + 1]; };
}

/** tujuan opsional: { posisi:[x,y,z], lihat:[x,y,z] } pose berhenti. */
export function buatIntro(THREE, { kamera, tujuan = {} }) {
  const K = KUNCI.map(k => [...k]), z = K[K.length - 1]; if (tujuan.posisi) z[1] = [...tujuan.posisi]; if (tujuan.lihat) z[2] = [...tujuan.lihat];
  const T = K.map(k => k[0]), jalur = f => { const Y = K.map(f); return spline(T, Y, (Y[1] - Y[0]) / (T[1] - T[0]) * .45); };
  const P = [0, 1, 2].map(i => jalur(k => k[1][i])), L = [0, 1, 2].map(i => jalur(k => k[2][i])), fL = jalur(k => k[3]), fP = jalur(k => k[4]), mundur = jalur(k => k[5]);
  const lihat = new THREE.Vector3(); let dilewati = false;

  /** Pasang pose kamera pada detik tertentu; mengembalikan {t, posisi, lihat, fov}. */
  function poseDi(detik) {
    const s = Math.min(DURASI, Math.max(0, detik)), potret = Math.min(1, Math.max(0, (1.25 - (kamera.aspect || 1)) / .6)), g = 1 + .16 * potret * Math.max(0, mundur(s));
    lihat.set(L[0](s), L[1](s), L[2](s)); kamera.position.set(P[0](s), P[1](s), P[2](s)).sub(lihat).multiplyScalar(g).add(lihat);
    const fov = fL(s) + (fP(s) - fL(s)) * potret; if (Math.abs(kamera.fov - fov) > 1e-4) { kamera.fov = fov; kamera.updateProjectionMatrix(); }
    kamera.up.set(0, 1, 0); kamera.lookAt(lihat); kamera.updateMatrixWorld();
    return { t: s / DURASI, posisi: kamera.position, lihat, fov };
  }
  /** waktuDetik = detik sejak intro mulai. */
  function perbarui(waktuDetik) { const { t } = poseDi(dilewati ? DURASI : waktuDetik); return { t, selesai: t >= 1 }; }
  return { DURASI, perbarui, poseDi, lewati() { dilewati = true; return perbarui(DURASI); } };
}
