// Pemeriksa data tur.  node alat/periksa.mjs         periksa web/, keluar 1 bila ada yang salah
//                      node alat/periksa.mjs --uji   buktikan setiap pemeriksaan menangkap contoh rusak
import { existsSync, readFileSync, readdirSync, statSync } from 'fs'; import { dirname, join, relative, resolve } from 'path'; import { fileURLToPath } from 'url';

export const AKAR = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const BATAS = 25 * 1024 * 1024;                                          // batas satu berkas Cloudflare Pages
export const TAPAK = { azalea: [6, 11], amarilis: [5.8, 13] };                   // lebar, panjang kavling (samakan dengan UKURAN di kawasan.js)
const TOLERANSI = .05;                                                          // meter tembus yang masih dianggap dinding menempel (pembulatan koordinat)
const TANPA_DAFTAR = new Set(['teduh', 'daun', 'pohon_jauh', 'papan_nama', 'papan_blok']); // material khusus yang dipasang kode web
const DIPAKAI = ['gerbang', 'mushola', 'tembok', 'lampu-jalan', 'tiang-listrik'];    // selain tipe rumah dan tanaman di tata.json
const EM = /\u2014|&mdash;|&#8212;|&#x2014;|\\u2014/i;

export const semuaBerkas = d => !existsSync(d) ? [] : readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? semuaBerkas(join(d, e.name)) : [join(d, e.name)]);

// Nama material sebuah GLB; melempar galat bila berkasnya rusak.
export function bacaGlb(b) {
  if (b.length < 20 || b.toString('latin1', 0, 4) !== 'glTF') throw Error('bukan GLB (tanda glTF tidak ada)');
  if (b.readUInt32LE(4) !== 2) throw Error('versi GLB ' + b.readUInt32LE(4) + ', seharusnya 2');
  if (b.readUInt32LE(8) !== b.length) throw Error(`terpotong: tertulis ${b.readUInt32LE(8)} byte, berkas ${b.length} byte`);
  let json, biner = 0;
  for (let i = 12; i < b.length;) { const n = b.readUInt32LE(i), jenis = b.readUInt32LE(i + 4); if (i + 8 + n > b.length) throw Error('potongan data melewati akhir berkas'); if (jenis === 0x4E4F534A) json = JSON.parse(b.toString('utf8', i + 8, i + 8 + n)); else if (jenis === 0x004E4942) biner = n; i += 8 + n; }
  if (!json) throw Error('tidak ada bagian JSON');
  if (!json.meshes?.length) throw Error('tidak berisi mesh');
  for (const v of json.bufferViews || []) if (!v.buffer && !v.extensions?.EXT_meshopt_compression && (v.byteOffset || 0) + v.byteLength > biner) throw Error('bufferView melewati data biner');
  return (json.materials || []).map(m => m.name || '(tanpa nama)');
}

function bacaWeb(web) {
  const nama = f => relative(web, f).replaceAll('\\', '/'), M = { berkas: {}, json: {}, glb: {}, teks: {}, salah: [] };
  for (const f of semuaBerkas(web)) {
    const n = nama(f); M.berkas[n] = statSync(f).size; if (n.startsWith('vendor/') || n.startsWith('uji-')) continue;
    if (/\.(js|mjs|css|html|json|svg|txt)$/.test(n)) M.teks[n] = readFileSync(f, 'utf8');
    if (n.endsWith('.json')) try { M.json[n] = JSON.parse(M.teks[n]); } catch (e) { M.salah.push(`${n}: JSON tidak valid, ${e.message}`); }
    if (n.endsWith('.glb')) try { M.glb[n] = bacaGlb(readFileSync(f)); } catch (e) { M.salah.push(`${n}: GLB rusak, ${e.message}`); }
  }
  return M;
}

// Dalamnya dua kavling saling tembus (meter), 0 bila terpisah. Uji sumbu pemisah untuk dua persegi panjang berputar.
export function tembus(a, b) {
  const sudut = h => { const [w, p] = h.tapak || TAPAK[h.t], c = Math.cos(h.r), s = Math.sin(h.r); return [[-w / 2, 0], [w / 2, 0], [w / 2, p], [-w / 2, p]].map(([u, v]) => [h.x + u * c - v * s, h.y + u * s + v * c]); };
  const A = sudut(a), B = sudut(b); let d = Infinity;
  for (const r of [a.r, a.r + Math.PI / 2, b.r, b.r + Math.PI / 2]) { const c = Math.cos(r), s = Math.sin(r), p = P => P.map(([x, y]) => x * c + y * s), pa = p(A), pb = p(B); d = Math.min(d, Math.max(...pa) - Math.min(...pb), Math.max(...pb) - Math.min(...pa)); }
  return Math.max(0, d);
}

export function periksa(M) {
  const G = [...M.salah], W = [], angka = (...v) => v.every(Number.isFinite), ada = n => M.berkas[`aset/${n}.glb`] !== undefined;

  // tata letak
  const T = M.json['aset/tata.json'];
  if (!T) { if (M.berkas['aset/tata.json'] === undefined) G.push('aset/tata.json tidak ada'); }
  else if (!Array.isArray(T.rumah) || !T.rumah.length) G.push('tata.json: daftar "rumah" kosong atau tidak ada');
  else {
    const nama = h => `${h.blok} no ${h.no}`, id = new Set(), sah = [];
    T.rumah.forEach((h, i) => {
      if (!h.blok || h.no === undefined) G.push(`tata.json rumah[${i}]: blok atau no kosong`); const k = JSON.stringify([h.blok, String(h.no)]); if (id.has(k)) G.push(`tata.json: ID ganda, ${nama(h)}`); id.add(k);
      if (!Object.hasOwn(TAPAK, h.t)) G.push(`tata.json: tipe rumah "${h.t}" tidak dikenal di ${nama(h)} (yang dikenal: ${Object.keys(TAPAK).join(', ')})`); else if (!angka(h.x, h.y, h.r)) G.push(`tata.json: x, y atau r bukan angka di ${nama(h)}`); else sah.push(h);
    });
    sah.forEach((a, i) => { for (const b of sah.slice(0, i)) { const d = tembus(a, b); if (d > TOLERANSI) G.push(`tata.json: kavling bertumpuk ${d.toFixed(2)} m, ${nama(b)} dengan ${nama(a)}`); } });
    for (const [n, x, y, r] of T.perabot || []) if (n === 'gardu-taman') { const g = { x: x - .45 * -Math.sin(r), y: y - .45 * Math.cos(r), r, tapak: [3.7, 3.8] }; for (const h of sah) { const d = tembus(g, h); if (d > TOLERANSI) G.push(`tata.json: gardu taman menembus ${nama(h)} sedalam ${d.toFixed(2)} m`); } }
    for (const n of new Set([...T.rumah.map(h => h.t), ...(T.tanaman || []).map(t => t[0]), ...DIPAKAI])) if (!ada(n)) W.push(`aset/${n}.glb belum ada, bagian itu tidak tampil di tur`);
  }

  // id unik per daftar dan medan aset, di kedalaman mana pun
  const telusur = (v, jalur) => {
    if (Array.isArray(v)) { const id = new Set(); v.forEach((x, i) => { if (x && typeof x === 'object' && x.id !== undefined) { if (id.has(x.id)) G.push(`${jalur}: id ganda "${x.id}"`); id.add(x.id); } telusur(x, `${jalur}[${i}]`); }); }
    else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) {
      if (k === 'aset') for (const n of [x].flat()) if (n !== null && (typeof n !== 'string' || !ada(n))) G.push(`${jalur}.aset: "${n}" menunjuk web/aset/${n}.glb yang tidak ada`);
      telusur(x, `${jalur}.${k}`);
    }
  };
  for (const [n, v] of Object.entries(M.json)) if (n.startsWith('data/')) telusur(v, n);
  { const i = M.json['data/interior.json']?.cangkang, r = M.json['data/spek.json']?.rumah;
    if (i && !ada(i)) G.push(`data/interior.json.cangkang: web/aset/${i}.glb tidak ada`); if (r && !ada('struktur-' + r)) G.push(`data/spek.json.rumah: web/aset/struktur-${r}.glb tidak ada`); }

  // material
  const D = M.json['aset/material.json'];
  if (!D) { if (M.berkas['aset/material.json'] === undefined) G.push('aset/material.json tidak ada'); }
  else {
    const DI = M.json['aset/interior-material.json'] || {}; // daftar tambahan, berlaku untuk interior-*.glb dan struktur-*.glb
    for (const [n, daftar] of Object.entries(M.glb)) for (const m of new Set(daftar)) if (!Object.hasOwn(D, m) && !(/^aset\/(interior|struktur)/.test(n) && Object.hasOwn(DI, m)) && !TANPA_DAFTAR.has(m)) G.push(`${n}: material "${m}" tidak ada di aset/material.json`);
    for (const t of new Set(Object.values(D).map(d => d.tekstur).filter(Boolean))) for (const s of ['w', 'n']) if (M.berkas[`aset/tekstur/${t}-${s}.webp`] === undefined) G.push(`material.json: tekstur aset/tekstur/${t}-${s}.webp tidak ada`);
  }

  for (const [n, u] of Object.entries(M.berkas)) if (u >= BATAS) G.push(`${n}: ${(u / 1048576).toFixed(1)} MiB, harus di bawah 25 MiB`);
  for (const [n, t] of Object.entries(M.teks)) t.split('\n').forEach((b, i) => { if (EM.test(b)) G.push(`${n}:${i + 1}: ada em dash, ganti dengan koma, titik atau titik dua`); });
  return { galat: G, peringatan: W, M };
}
export const periksaWeb = (web = join(AKAR, 'web')) => periksa(bacaWeb(web));

function uji() {
  const glb = j => { const t = Buffer.from(JSON.stringify(j).padEnd(400)), k = Buffer.alloc(20); k.write('glTF'); k.writeUInt32LE(2, 4); k.writeUInt32LE(20 + t.length, 8); k.writeUInt32LE(t.length, 12); k.writeUInt32LE(0x4E4F534A, 16); return Buffer.concat([k, t]); };
  const sehat = () => { // dua rumah menempel, satu di belakangnya terbalik
    const glbs = ['azalea', 'amarilis', 'isi-a', ...DIPAKAI].map(n => `aset/${n}.glb`), berkas = Object.fromEntries([...glbs, 'aset/tata.json', 'aset/material.json', 'aset/tekstur/kayu-w.webp', 'aset/tekstur/kayu-n.webp'].map(n => [n, 1000]));
    return { salah: [], berkas, glb: Object.fromEntries(glbs.map(n => [n, ['kayu', 'daun']])), teks: { 'index.html': '<p>Teks biasa - aman</p>' }, json: {
      'aset/tata.json': { rumah: [{ t: 'azalea', blok: 'A', no: 1, x: 0, y: 0, r: 0 }, { t: 'azalea', blok: 'A', no: 2, x: 6, y: 0, r: 0 }, { t: 'amarilis', blok: 'B', no: 1, x: 0, y: 24, r: Math.PI }] },
      'aset/material.json': { kayu: { tekstur: 'kayu' } }, 'data/interior.json': { rumah: 'azalea', template: [{ id: 'a', aset: 'isi-a' }, { id: 'b', aset: null }] } } }; };
  const T = m => m.json['aset/tata.json'].rumah, I = m => m.json['data/interior.json'].template;
  const kasus = [
    ['ID rumah ganda', m => { T(m)[1].no = 1; }, /ID ganda, A no 1/], ['tipe tidak dikenal', m => { T(m)[0].t = 'melati'; }, /"melati" tidak dikenal/], ['koordinat kosong', m => { T(m)[0].x = null; }, /bukan angka/],
    ['kavling bertumpuk ke samping', m => { T(m)[1].x = 5; }, /bertumpuk 1\.00 m/], ['gardu menembus rumah', m => { const h = T(m)[0]; m.json['aset/tata.json'].perabot = [['gardu-taman', h.x, h.y + 3, h.r]]; }, /gardu taman menembus/], ['kavling bertumpuk karena rotasi', m => { T(m)[1].r = .6; }, /bertumpuk/], ['kavling bertumpuk di belakang', m => { T(m)[2].y = 22; }, /bertumpuk 2\.00 m/],
    ['medan aset hilang', m => { I(m)[0].aset = 'hantu'; }, /hantu\.glb yang tidak ada/], ['cangkang hilang', m => { m.json['data/interior.json'].cangkang = 'hantu'; }, /cangkang: .*hantu/], ['struktur spek hilang', m => { m.json['data/spek.json'] = { rumah: 'azalea' }; }, /struktur-azalea/], ['id daftar ganda', m => { I(m)[1].id = 'a'; }, /id ganda "a"/], ['material tidak terdaftar', m => { m.glb['aset/isi-a.glb'].push('marmer'); }, /"marmer" tidak ada/],
    ['koordinat sedikit bertumpuk', m => { T(m)[1].x = 5.9; }, /bertumpuk 0\.10 m/], ['tekstur hilang', m => { delete m.berkas['aset/tekstur/kayu-n.webp']; }, /kayu-n\.webp tidak ada/], ['berkas terlalu besar', m => { m.berkas['aset/azalea.glb'] = BATAS; }, /di bawah 25 MiB/], ['em dash', m => { m.teks['index.html'] = 'Rumah \u2014 taman'; }, /em dash/], ['em dash entitas', m => { m.teks['index.html'] = 'Rumah &mdash; taman'; }, /em dash/],
  ];
  let gagal = 0; const cek = (n, ok, ket = '') => { console.log(ok ? '  ok   ' : '  GAGAL', n, ok ? '' : ket); if (!ok) gagal++; };
  const s = periksa(sehat()); cek('contoh sehat lolos', !s.galat.length && !s.peringatan.length, JSON.stringify([s.galat, s.peringatan]));
  for (const [n, rusak, pola] of kasus) { const m = sehat(); rusak(m); const g = periksa(m).galat; cek(n, g.some(x => pola.test(x)), 'tidak tertangkap: ' + JSON.stringify(g)); }
  const baik = glb({ meshes: [{}], materials: [{ name: 'kayu' }] }), lempar = b => { try { bacaGlb(b); return false; } catch { return true; } };
  cek('GLB sehat terbaca', bacaGlb(baik)[0] === 'kayu'); cek('GLB terpotong', lempar(baik.subarray(0, 200))); cek('GLB palsu', lempar(Buffer.from('<!doctype html>'.padEnd(99)))); cek('GLB tanpa mesh', lempar(glb({}))); 
  console.log(gagal ? `${gagal} uji gagal` : 'Semua uji pemeriksa lolos'); return !gagal;
}

export function lapor({ galat, peringatan, M }) {
  for (const w of peringatan) console.log('  peringatan:', w); for (const g of galat) console.error('  SALAH:', g);
  console.log(galat.length ? `Periksa gagal: ${galat.length} masalah` : `Periksa lolos: ${M.json['aset/tata.json'].rumah.length} rumah, ${Object.keys(M.glb).length} GLB, ${Object.keys(M.json).length} JSON`); return !galat.length;
}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exitCode = (process.argv.includes('--uji') ? uji() : lapor(periksaWeb())) ? 0 : 1;
