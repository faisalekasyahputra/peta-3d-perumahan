// Naik, mengemudi, dan merebut kendaraan. buatKemudi(...) -> { aktif, a, dekat, naik, turun, batal, perbarui, latar }.
// Kendaraan parkir maupun yang lewat memakai benda yang sama di warga.js; selama `bebas`, letaknya diatur dari sini. Yang ditinggal jauh kembali sendiri ke asalnya.
const SPEK = { // laju maju dan mundur (m/dtk), gas, setir (rad), setengah lebar dan panjang, jarak kamera, tinggi kamera, langkah turun ke samping
  mobil: { maks: 9, mundur: 3, gas: 3.4, setir: .6, W: .88, L: 1.98, kamera: 7, atas: 1.55, samping: 1.5 },
  motor: { maks: 10, mundur: 1.2, gas: 4, setir: .5, W: .3, L: .9, kamera: 4.6, atas: 1.5, samping: .8 },
  sepeda: { maks: 5.4, mundur: .8, gas: 2, setir: .5, W: .25, L: .85, kamera: 4.4, atas: 1.5, samping: .75 } };
const REM = 8, NAIK = .38, JAUH = 40, jepit = (x, a, b) => Math.min(b, Math.max(a, x)), lipat = a => Math.atan2(Math.sin(a), Math.cos(a));

export function buatKemudi({ kendali, warga, halang, rumah, pesan, petunjuk, tokohKini }) {
  const S = kendali.S; let A = null, awal = null, t = 0, mauTurun = false, setir = 0, jeda = 0, mentok = 0, geser = 0;
  const titik = Object.fromEntries(Object.entries(SPEK).map(([k, { W, L }]) => { const T = []; for (let v = -L; v <= L + .01; v += L / 4) T.push([-W, v], [W, v]); if (W > .5) for (let u = -W / 2; u <= W; u += W / 2) T.push([u, -L], [u, L]); return [k, T]; })); // cukup rapat supaya tiang tidak lolos di sela
  const dunia = (x, y, r, u, v) => [x + u * Math.cos(r) + v * Math.sin(r), y + u * Math.sin(r) - v * Math.cos(r)]; // v ke depan
  const nabrak = (a, x, y, r) => { let n = 0; for (const [u, v] of titik[a.jenis]) { const p = dunia(x, y, r, u, v); if (halang(...p, .06) || rumah.diDalam(...p)) n++; } return n; };
  const kenaWarga = (a, x, y, r) => titik[a.jenis].some(([u, v]) => halang.hidup?.(...dunia(x, y, r, u, v), ...dunia(a.x, a.y, a.r, u, v)));
  const jarak = (o, L, W) => { const dx = S.x - o.x, dy = S.y - o.y, c = Math.cos(o.r), s = Math.sin(o.r); return Math.hypot(Math.max(0, Math.abs(dx * c + dy * s) - W), Math.max(0, Math.abs(-dx * s + dy * c) - L)); };
  function dekat() { // kendaraan terdekat yang bisa dijangkau
    if (A || S.bayu || S.mode !== 'jalan' || S.kunci || rumah.diDalam(S.x, S.y)) return null; let m = null, d = 9;
    const cek = (o, lagi) => { const { W, L } = SPEK[o.jenis], j = jarak(o, L, W); if (j < d && j < (o.v > .5 ? 2.6 : 1.5)) { d = j; m = { ...lagi, jenis: o.jenis }; } };
    for (const a of warga.tokoh) if (a.kend) cek(a, { a, rebut: !!a.jl && !a.bebas }); warga.parkir.forEach((p, i) => { if (!warga.diambil.has(i)) cek({ x: p.x, y: p.y, r: p.arah || 0, jenis: p.jenis, v: 0 }, { i }); }); return m;
  }
  function sisi(a, r = .3, lega = 0) { const { L } = SPEK[a.jenis], samping = SPEK[a.jenis].samping + lega; for (const [u, v] of [[-samping, 0], [samping, 0], [-samping, -1], [samping, -1], [0, -L - .8], [0, L + .8]]) { const p = dunia(a.x, a.y, a.r, u, v); if (!halang(...p, r) && ![.55, .65, .75, .85, .95].some(k => halang(...dunia(a.x, a.y, a.r, u * k, v * k), .08)) && !warga.tokoh.some(t => t !== a && Math.hypot(t.x - p[0], t.y - p[1]) < (t.jenis === 'mobil' ? 2 : .7))) return p; } return null; }
  function naik(m = dekat()) {
    if (!m) return false; if (/anak/.test(tokohKini()) && m.jenis !== 'sepeda') { pesan('Anak-anak naik sepeda saja, ya. Ganti tokoh di Menu untuk ' + m.jenis + '.', 4000); return false; }
    A = m.a || warga.ambilParkir(m.i); if (m.i != null) halang.parkir(m.i, false);
    if (m.rebut) { A.bebas = true; if (A.orang) A.orang.akar.visible = false; const p = sisi(A, .2, .5) || sisi(A, .2); if (p) A.pemilik = warga.tambahOrang(p[0], p[1], A.r, tokohKini()); if (A.pemilik) A.pemilik.kejar = 2.8; }
    geser = 0; for (const g of [0, .15, -.15, .3, -.3, .45, -.45, .6, -.6]) if (!nabrak(A, ...dunia(A.x, A.y, A.r, 0, g), A.r)) { geser = g; break; } // bumper mepet tembok: beringsut lepas dulu selagi orangnya naik
    awal = [S.x, S.y]; t = 0; mauTurun = false; setir = 0; S.kendara = null; pesan(m.rebut ? 'Pinjam dulu ya! ' + petunjuk() : petunjuk(), 6000); return true;
  }
  function lepas(p) { const a = A; A = null; S.kendara = null; S.udara = 0; a.v = 0; a.lengkung = 0; if (p) { S.x = p[0]; S.y = p[1]; } S.tinggi = S.mata; }
  function turun() { if (A) mauTurun = true; }
  function batal() { if (A) lepas(sisi(A)); } // pindah tempat atau mode: langsung lepas
  function perbarui(dt) {
    const a = A, K = SPEK[a.jenis];
    if (t < NAIK) { t += dt; a.v -= jepit(a.v, -12 * dt, 12 * dt); { const g = a.v * dt + geser * dt / NAIK; a.x += Math.sin(a.r) * g; a.y -= Math.cos(a.r) * g; } const k = jepit(t / NAIK, 0, 1), g = a.jenis === 'mobil' ? .6 : 1; S.x = awal[0] + (a.x - awal[0]) * k * g; S.y = awal[1] + (a.y - awal[1]) * k * g; S.udara = Math.sin(k * Math.PI) * .45; S.tinggi = S.mata + S.udara;
      if (t >= NAIK) { S.udara = 0; S.tinggi = S.mata; a.klip = { motor: 'duduk_motor', sepeda: 'kayuh' }[a.jenis]; S.kendara = Object.assign(a, { kamera: K.kamera, atas: K.atas }); a.v = 0; S.x = a.x; S.y = a.y; kendali.pindah(.55); } kendali.layar(dt); return; }
    let { maju, samping } = kendali.masukan(); if (mauTurun) maju = samping = 0;
    if (mauTurun || maju * a.v < -.01) a.v -= jepit(a.v, -REM * dt, REM * dt); else if (Math.abs(maju) > .08) a.v += maju * K.gas * dt; else a.v -= jepit(a.v, -1.4 * dt, 1.4 * dt);
    a.v = jepit(a.v, -K.mundur, K.maks * (maju > .08 ? Math.max(.35, maju) : 1));
    if (mauTurun && Math.abs(a.v) < .3) { mauTurun = false; const p = sisi(a); if (p) { lepas(p); kendali.pindah(.45); return; } a.v = 0; pesan('Belum muat untuk turun di sini. Maju atau mundur sedikit.', 3500); }
    setir += (-samping * K.setir - setir) * (1 - Math.exp(-dt * 6)); const batas = 3.6 / Math.max(.5, a.v * a.v), k = jepit(Math.tan(setir) / a.J.sumbu, -batas, batas), r = a.r + k * a.v * dt, x = a.x + Math.sin(r) * a.v * dt, y = a.y - Math.cos(r) * a.v * dt; a.lengkung = k;
    if (Math.abs(a.v) > .001) { const n = nabrak(a, x, y, r); if (n && n >= nabrak(a, a.x, a.y, a.r) || kenaWarga(a, x, y, r)) { a.bentur = Math.abs(a.v); a.v = Math.abs(a.v) > 1 ? -a.v * .18 : 0; mentok += dt;
      if (Math.abs(samping) > .2 && maju) { const q = lipat(a.r - samping * maju * (a.jenis === 'mobil' ? .5 : 1.3) * dt); if (nabrak(a, a.x, a.y, q) <= nabrak(a, a.x, a.y, a.r) && !kenaWarga(a, a.x, a.y, q)) a.r = q; } // mentok sambil berbelok: moncongnya digeser pelan supaya bisa lepas
      if (mentok > .5) { mentok = -6; pesan('Mentok. Mundur sedikit sambil belok.', 2500); } } else { a.x = x; a.y = y; a.r = lipat(r); if (mentok > 0) mentok = 0; } }
    if (mentok < 0) mentok = Math.min(0, mentok + dt);
    S.x = a.x; S.y = a.y; S.tinggi = S.mata; if (!kendali.menengok()) S.yaw += lipat(a.r - Math.PI - S.yaw) * (1 - Math.exp(-dt * (S.sudut === 'mata' ? 9 : 3.2))); kendali.layar(dt);
  }
  function latar(dt) { // pemilik yang ditinggal, dan kendaraan yang pulang sendiri
    for (const a of warga.tokoh) { const p = a.pemilik; if (!p) continue; const dx = a.x - p.x, dy = a.y - p.y, d = Math.hypot(dx, dy), lari = (p.kejar -= dt) > 0 && d > 3; p.v += ((lari ? 3.4 : 0) - p.v) * (1 - Math.exp(-dt * 7)); p.r += lipat(Math.atan2(dx, -dy) - p.r) * (1 - Math.exp(-dt * 8)); const x = p.x + dx / (d || 1) * p.v * dt, y = p.y + dy / (d || 1) * p.v * dt; if (p.v > .05 && d > 2.6 && !halang(x, y, .2)) { p.x = x; p.y = y; } else p.v = 0; }
    if ((jeda -= dt) > 0) return; jeda = .5;
    for (const a of [...warga.tokoh]) if (a.bebas && a !== A) { const q = warga.asal(a), jauh = o => Math.hypot(o.x - S.x, o.y - S.y) > JAUH; if (!jauh(a) || !jauh(q) || warga.tokoh.some(b => b !== a && b !== a.pemilik && Math.hypot(b.x - q.x, b.y - q.y) < (b.kend ? 8 : 2) && a.jl)) continue; if (a.pemilik) { warga.hapusOrang(a.pemilik); a.pemilik = null; } if (warga.pulang(a) != null) halang.parkir(a.asal, true); }
  }
  return { aktif: () => !!A, a: () => A, dekat, naik, turun, batal, perbarui, latar };
}
