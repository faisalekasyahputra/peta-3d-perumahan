// Lingkungan nyata di luar kawasan dari aset/sekitar.json (OpenStreetMap + ketinggian SRTM): jalan, bangunan warga, bukit.
// Dataran kawasan tetap datar; relief baru naik mulai 180 m dari kawasan. Bagian yang lebih rendah dari kawasan tetap di bawah tanah utama.
const MULAI = 180, PENUH = 340, DASAR = -.35;
const PUSAT = [[-8, 40], [18, 125], [75, 160]];                          // sama dengan jarakKawasan() di bahan.js
const jarak = (x, y) => Math.min(...PUSAT.map(([a, b]) => Math.hypot(x - a, y - b)));

export function buatSekitar(THREE, { data, bahan, ringan = false }) {
  const grup = new THREE.Group(); grup.name = 'sekitar';
  const mesh = (pos, uv, idx, mat, nama, bayang = false) => {
    if (!pos.length) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); if (idx) g.setIndex(idx); g.computeVertexNormals();
    const o = new THREE.Mesh(g, mat); o.name = nama; o.castShadow = bayang; o.receiveShadow = true; o.matrixAutoUpdate = false; grup.add(o); return o;
  };

  // ketinggian: titik grid yang sudah dilandaikan di dekat kawasan; tinggi() mengikuti segitiga mesh persis
  const K = data.ketinggian, L = K?.langkah, Z = K && K.z.map((z, i) => {
    const t = Math.min(1, Math.max(0, (jarak(K.x0 + (i % K.nx) * L, K.y0 + Math.floor(i / K.nx) * L) - MULAI - L * 1.5) / (PENUH - MULAI)));   // 1,5 petak: segitiga pertama pun mulai di luar 180 m
    return z * t * t * (3 - 2 * t);
  });
  const tinggi = (x, y) => {
    if (!Z) return 0; const u = (x - K.x0) / L, v = (y - K.y0) / L, i = Math.floor(u), k = Math.floor(v); if (i < 0 || k < 0 || i >= K.nx - 1 || k >= K.ny - 1) return 0;
    const p = u - i, q = v - k, n = k * K.nx + i, a = Z[n], b = Z[n + 1], c = Z[n + K.nx], d = Z[n + K.nx + 1];
    return Math.max(0, p + q <= 1 ? a + (b - a) * p + (c - a) * q : d + (c - d) * (1 - p) + (b - d) * (1 - q));
  };
  if (Z) {
    const pos = [], uv = [], idx = []; Z.forEach((z, i) => { const x = K.x0 + (i % K.nx) * L, y = K.y0 + Math.floor(i / K.nx) * L; pos.push(x, z + DASAR, -y); uv.push(x, y); });
    for (let k = 0; k < K.ny - 1; k++) for (let i = 0; i < K.nx - 1; i++) { const a = k * K.nx + i, b = a + 1, c = a + K.nx, d = c + 1; if (Z[a] || Z[b] || Z[c] || Z[d]) idx.push(a, b, c, b, d, c); }
    mesh(pos, uv, idx, bahan('rumput'), 'bukit');
  }

  { // jalan: pita per ruas, digabung satu mesh. Makin jauh makin terangkat supaya tidak berebut kedalaman dengan tanah
    const pos = [], uv = [], idx = [], langkah = ringan ? 40 : 20;
    for (const j of data.jalan) {
      const P = [j.titik[0]]; for (let i = 1; i < j.titik.length; i++) { const [a, b] = [j.titik[i - 1], j.titik[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / langkah); for (let k = 1; k <= n; k++) P.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); }
      let s = 0; const awal = pos.length / 3;
      P.forEach(([x, y], i) => {
        const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d; if (i) s += Math.hypot(x - a[0], y - a[1]);
        const h = tinggi(x, y), r = jarak(x, y), z = h > 0 ? h + .25 : -.07 + Math.max(0, r - 60) * .0006;
        for (const e of [1, -1]) { const w = e * j.lebar / 2; pos.push(x + nx * w, z, -(y + ny * w)); uv.push(w, s); }
        if (i) { const n = awal + i * 2; idx.push(n - 2, n - 1, n, n - 1, n + 1, n); }
      });
    }
    mesh(pos, uv, idx, bahan('aspal'), 'jalan-warga');
  }

  { // bangunan: dinding mengikuti tapak OSM, atap pelana di atas kotak pembungkus searah sisi terpanjang
    const D = { p: [], u: [] }, A = { p: [], u: [] };
    const segi = (T, q, w) => { for (const i of [0, 1, 2]) { T.p.push(q[i][0], q[i][2], -q[i][1]); T.u.push(...w[i]); } };
    const empat = (T, [a, b, c, d], [e, f, g, h]) => { segi(T, [a, b, c], [e, f, g]); segi(T, [a, c, d], [e, g, h]); };
    for (const b of data.bangunan) {
      let P = b.tapak; if (P.reduce((s, p, i) => { const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) < 0) P = [...P].reverse();   // berlawanan jarum jam
      const S = P.map((p, i) => { const q = P[(i + 1) % P.length]; return [p, q, Math.hypot(q[0] - p[0], q[1] - p[1])]; }), [m, n, l] = S.reduce((a, c) => c[2] > a[2] ? c : a), c = (n[0] - m[0]) / l, s = (n[1] - m[1]) / l;
      const z = Math.min(...P.map(p => tinggi(...p))) - .3, t = z + .3 + b.tinggi;
      for (const [p, q, w] of S) empat(D, [[...p, z], [...q, z], [...q, t], [...p, t]], [[0, 0], [w, 0], [w, t - z], [0, t - z]]);
      const U = P.map(p => p[0] * c + p[1] * s), V = P.map(p => -p[0] * s + p[1] * c), o = .7, u0 = Math.min(...U), u1 = Math.max(...U), v0 = Math.min(...V), v1 = Math.max(...V), vm = (v0 + v1) / 2, h = (v1 - v0) / 2 * .6;
      const X = (u, v, e) => [u * c - v * s, u * s + v * c, e], ot = t - o * .6, m2 = Math.hypot((v1 - v0) / 2 + o, h + o * .6), pj = u1 - u0 + 2 * o, W = [[0, 0], [pj, 0], [pj, m2], [0, m2]];
      empat(A, [X(u0 - o, v0 - o, ot), X(u1 + o, v0 - o, ot), X(u1 + o, vm, t + h), X(u0 - o, vm, t + h)], W); empat(A, [X(u1 + o, v1 + o, ot), X(u0 - o, v1 + o, ot), X(u0 - o, vm, t + h), X(u1 + o, vm, t + h)], W);
      segi(D, [X(u0, v1, t), X(u0, v0, t), X(u0, vm, t + h)], [[0, 0], [v1 - v0, 0], [(v1 - v0) / 2, h]]); segi(D, [X(u1, v0, t), X(u1, v1, t), X(u1, vm, t + h)], [[0, 0], [v1 - v0, 0], [(v1 - v0) / 2, h]]);
    }
    mesh(D.p, D.u, null, bahan('cat_putih'), 'dinding-warga', !ringan); mesh(A.p, A.u, null, bahan('genteng'), 'atap-warga', !ringan);
  }
  return { grup };
}
