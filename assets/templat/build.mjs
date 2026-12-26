// Hasil siap unggah.  node build.mjs            periksa, lalu dist/ dan dist-perumahan-contoh-tur.zip
//                     node build.mjs --paksa    tetap membangun walau periksa gagal; ZIP diberi nama DRAF
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'fs'; import { createHash } from 'crypto'; import { createRequire } from 'module'; import { homedir } from 'os'; import { dirname, extname, join, relative, resolve } from 'path'; import { crc32, deflateRawSync, gzipSync } from 'zlib';
import { AKAR, BATAS, lapor, periksaWeb, semuaBerkas } from './alat/periksa.mjs';

const WEB = join(AKAR, 'web'), DIST = join(AKAR, 'dist'), paksa = process.argv.includes('--paksa'), NAMA = 'dist-perumahan-contoh-tur';
const ISI = new Set(['.webp', '.glb', '.json', '.ktx2', '.wasm', '.png', '.jpg', '.avif', '.svg', '.ico', '.woff2', '.mp3', '.ogg', '.mp4', '.txt', '.xml', '.webmanifest']);
const HASH = '-[0-9A-Z]{8}\\.', garis = p => p.replaceAll('\\', '/'), berhenti = t => { console.error('\nBuild berhenti: ' + t); process.exit(1); };

function ambilEsbuild() {
  const kas = [process.env.npm_config_cache, process.env.LOCALAPPDATA && join(process.env.LOCALAPPDATA, 'npm-cache'), join(homedir(), '.npm')].filter(Boolean), ada = [];
  for (const k of new Set(kas)) { const d = join(k, '_npx'); if (existsSync(d)) for (const n of readdirSync(d)) { const p = join(d, n, 'node_modules/esbuild/package.json'); if (existsSync(p)) ada.push([JSON.parse(readFileSync(p)).version, p]); } }
  ada.sort((a, b) => b[0].localeCompare(a[0], 'en', { numeric: true }));
  for (const [v, p] of ada) try { const e = createRequire(p)('esbuild'); console.log('esbuild', v, 'dari', dirname(p)); return e; } catch (e) { console.warn('  esbuild di', dirname(p), 'tidak bisa dipakai:', e.message); }
  berhenti(`esbuild tidak ada di cache npm lokal (dicari di ${kas.map(k => join(k, '_npx')).join(', ')}).\nBuild ini sengaja tidak mengunduh. Kalau disetujui, jalankan sekali: npx esbuild --version, lalu ulangi build.`);
}

if (!lapor(periksaWeb(WEB))) { if (!paksa) berhenti('data belum lolos pemeriksaan. dist/ tidak disentuh.'); console.warn('\n  PERHATIAN: --paksa dipakai. Hasil ini DRAF, jangan diunggah.\n'); }
// proyek baru dari templat: berkas contoh (rumah, gerbang, tata letak proyek lain) tidak boleh ikut terbit. Yang memang dipakai, hapus barisnya dari contoh.json
const contoh = join(AKAR, 'contoh.json'), sisa = existsSync(contoh) ? Object.entries(JSON.parse(readFileSync(contoh, 'utf8'))).filter(([f, h]) => existsSync(join(AKAR, f)) && createHash('sha256').update(readFileSync(join(AKAR, f))).digest('hex') === h).map(([f]) => f) : [];
if (sisa.length) { const t = `${sisa.length} berkas masih contoh dari proyek lain:\n  ${sisa.join('\n  ')}`; if (!paksa) berhenti(t); console.warn('  ' + t); }
const esbuild = ambilEsbuild(), hasil = new Map(), html = readFileSync(join(WEB, 'index.html'), 'utf8').replace(/<!--[\s\S]*?-->/g, '');

// 1. titik masuk dan alias dibaca dari index.html, jadi tidak ada daftar kedua yang harus dirawat
const alias = {}; for (const m of html.matchAll(/<script[^>]*type="importmap"[^>]*>([\s\S]*?)<\/script>/g)) for (const [k, v] of Object.entries(JSON.parse(m[1]).imports || {})) alias[k.replace(/\/$/, '')] = join(WEB, v);
const atribut = (tag, a) => new RegExp(`\\s${a}="([^"]*)"`).exec(tag)?.[1], lokal = u => u && !/^(?:[a-z]+:|\/\/|#)/i.test(u);
const tagJs = [...html.matchAll(/<script[^>]*\ssrc="[^"]*"[^>]*><\/script>/g)].map(m => m[0]).filter(t => lokal(atribut(t, 'src'))), tagCss = [...html.matchAll(/<link[^>]*>/g)].map(m => m[0]).filter(t => atribut(t, 'rel') === 'stylesheet' && lokal(atribut(t, 'href')));
if (!tagJs.length) berhenti('index.html tidak memuat berkas JS lokal.');

// 2. import(peubah) tidak terbaca esbuild. Ganti dengan peta dari setiap './...js' yang tertulis di berkas yang sama.
const dinamis = { name: 'impor-dinamis', setup(b) { b.onLoad({ filter: /\.m?js$/ }, a => {
  if (garis(a.path).includes('/web/vendor/')) return; let s = readFileSync(a.path, 'utf8'); if (!/\bimport\(\s*[A-Za-z_$][\w$.]*\s*\)/.test(s)) return;
  const jalur = [...new Set([...s.matchAll(/(?<!\bfrom\s*)['"`](\.{1,2}\/[\w./-]+\.js)['"`]/g)].map(m => m[1]))].filter(j => existsSync(resolve(dirname(a.path), j)));
  s = s.replace(/\bimport\(\s*([A-Za-z_$][\w$.]*)\s*\)/g, '__imporDinamis($1)') + `\nconst __petaImpor = {${jalur.map(j => `${JSON.stringify(j)}: () => import(${JSON.stringify(j)})`).join(', ')}};\nfunction __imporDinamis(j) { return __petaImpor[j] ? __petaImpor[j]() : Promise.reject(new Error('modul tidak ikut build: ' + j)); }\n`;
  return { contents: s, loader: 'js' }; }); } };
const bundel = define => esbuild.build({ absWorkingDir: WEB, entryPoints: [...tagJs.map(t => atribut(t, 'src')), ...tagCss.map(t => atribut(t, 'href'))].map(u => join(WEB, u.split('?')[0])), bundle: true, minify: true, splitting: true, format: 'esm', charset: 'utf8', alias, define, plugins: [dinamis], outdir: DIST, write: false, metafile: true, logLevel: 'error', legalComments: 'eof',
  entryNames: 'kode/[name]-[hash]', chunkNames: 'kode/[name]-[hash]', assetNames: 'aset/[name]-[hash]', loader: Object.fromEntries(['.webp', '.png', '.jpg', '.svg', '.avif', '.woff2'].map(e => [e, 'file'])) }).catch(e => berhenti('esbuild gagal, dist/ tidak disentuh.\n' + (e.errors ? '' : e.stack)));

// 3. aset ber-hash hanya bila semua pemanggilan lewat alamat(); kalau belum, nama asli dipertahankan
const coba = await bundel({}), sumber = Object.keys(coba.metafile.inputs).filter(f => !f.startsWith('vendor/') && f.endsWith('.js')), langsung = [];
for (const f of sumber) if (!f.endsWith('modul/alamat.js')) readFileSync(join(WEB, f), 'utf8').split('\n').forEach((b, i) => { if (/['"`](?:\.\/(?:aset|data)\/|aset\/)|fetch\(\s*['"`]data\//.test(b.replace(/^\s*(?:\/\/|\*).*/, ''))) langsung.push(`${f}:${i + 1}`); });
const pakaiAlamat = sumber.some(f => f.endsWith('modul/alamat.js')), berhash = pakaiAlamat && !langsung.length, manifes = {};
if (!berhash) console.warn(`  Aset memakai nama asli tanpa cache panjang, karena ${pakaiAlamat ? 'masih ada alamat langsung' : 'kode belum memakai alamat()'}${langsung.length ? ': ' + langsung.join(', ') : ''}`);
for (const f of semuaBerkas(WEB)) {
  const n = garis(relative(WEB, f)), e = extname(n).toLowerCase(); if (/^(vendor|modul)\/|(^|\/)\.|^uji-/.test(n) || ['.js', '.css', '.html'].includes(e)) continue;
  if (!ISI.has(e)) { console.warn('  dilewati, jenis berkas tidak dikenal:', n); continue; }
  let b = readFileSync(f); if (e === '.json') b = Buffer.from(JSON.stringify(JSON.parse(b)));
  const punyaHash = /^(aset|data)\//.test(n); let k = n; if (berhash && punyaHash) { k = n.slice(0, -e.length) + '-' + createHash('sha256').update(b).digest('hex').slice(0, 8).toUpperCase() + e; manifes[n] = k; }
  hasil.set(k, b);
}
const B = berhash ? await bundel({ __MANIFES__: JSON.stringify(manifes) }) : coba;
for (const o of B.outputFiles) hasil.set(garis(relative(DIST, o.path)), Buffer.from(o.contents));
for (const [n, b] of hasil) if (n.startsWith('kode/') && n.endsWith('.js') && /\bimport\((?!["'])/.test(b.toString())) berhenti(`${n} masih memuat import() dengan jalur yang tidak bisa dibaca. Tulis jalurnya sebagai teks tetap di berkas yang memanggil.`);

// 4. halaman: tautan menunjuk hasil build, importmap dan vendor dibuang
const keluar = Object.entries(B.metafile.outputs).map(([p, o]) => [garis(relative(DIST, resolve(WEB, p))), o]), dari = u => keluar.find(([p, o]) => o.entryPoint === u.split('?')[0].replace(/^\.\//, '') && extname(p) === extname(u.split('?')[0]))?.[0] ?? berhenti('hasil untuk ' + u + ' tidak ditemukan');
let h = html.replace(/\s*<script[^>]*type="importmap"[^>]*>[\s\S]*?<\/script>/g, '').replace(/<link[^>]*rel="modulepreload"[^>]*>\n?/g, '');
const awal = new Set(), telusur = p => { for (const i of keluar.find(([q]) => q === p)[1].imports) if (i.kind === 'import-statement') { const q = garis(relative(DIST, resolve(WEB, i.path))); if (!awal.has(q)) { awal.add(q); telusur(q); } } };
for (const t of tagJs) { const p = dari(atribut(t, 'src')); telusur(p); h = h.replace(t, () => t.replace(atribut(t, 'src'), p)); }
for (const t of tagCss) h = h.replace(t, () => t.replace(atribut(t, 'href'), dari(atribut(t, 'href'))));
h = h.replace('</head>', () => [...awal].map(p => `<link rel="modulepreload" href="${p}">\n`).join('') + '</head>').replace(/(["'(\s,])(\.\/)?((?:aset|data)\/[\w./-]+)/g, (s, a, b, n) => manifes[n] ? a + manifes[n] : s);
hasil.set('index.html', Buffer.from(h));
hasil.set('404.html', Buffer.from('<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Halaman tidak ditemukan</title><body style="font:16px system-ui;margin:3rem"><h1>Halaman tidak ditemukan</h1><p>Periksa lagi alamat yang dibuka.</p></body></html>\n'));
for (const m of h.matchAll(/\s(?:src|href|poster)="([^"]*)"/g)) if (lokal(m[1]) && !hasil.has(m[1].split(/[?#]/)[0].replace(/^\.\//, ''))) berhenti(`index.html menunjuk ${m[1]} yang tidak ada di hasil build.`);
if (/<script[^>]*type="module"(?![^>]*\ssrc=)/.test(h)) berhenti('index.html memuat modul inline; pindahkan ke berkas .js supaya ikut dibundel.');

// 5. aturan cache dan MIME
const LAMA = 'public, max-age=31536000, immutable', CEK = 'no-cache';
hasil.set('_headers', Buffer.from(`# Cloudflare Pages\n/\n  Cache-Control: ${CEK}\n/index.html\n  Cache-Control: ${CEK}\n/kode/*\n  Cache-Control: ${LAMA}\n/aset/*\n  Cache-Control: ${berhash ? LAMA : CEK}\n/data/*\n  Cache-Control: ${berhash ? LAMA : CEK}\n`));
hasil.set('.htaccess', Buffer.from(`# Hostinger, Apache dan LiteSpeed
<IfModule mod_mime.c>
  AddType text/javascript .js
  AddType model/gltf-binary .glb
  AddType image/webp .webp
  AddType image/ktx2 .ktx2
  AddType application/wasm .wasm
  AddType application/json .json
</IfModule>
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/javascript application/javascript application/json model/gltf-binary application/wasm image/svg+xml
</IfModule>
<IfModule mod_brotli.c>
  AddOutputFilterByType BROTLI_COMPRESS text/html text/css text/javascript application/javascript application/json model/gltf-binary application/wasm image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive Off
</IfModule>
<IfModule mod_headers.c>
  Header set Cache-Control "${CEK}"
  <FilesMatch "${HASH}[a-z0-9]+$">
    Header set Cache-Control "${LAMA}"
  </FilesMatch>
</IfModule>
`));

// 6. tulis dist/ dan ZIP; dist lama baru diganti setelah semua di atas berhasil
for (const [n, b] of hasil) if (b.length >= BATAS) berhenti(`${n} ${(b.length / 1048576).toFixed(1)} MiB, harus di bawah 25 MiB.`);
if (existsSync(DIST)) for (const n of readdirSync(DIST)) rmSync(join(DIST, n), { recursive: true, force: true }); for (const [n, b] of hasil) { const p = join(DIST, n); mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, b); }
function zip(daftar) {
  const badan = [], pusat = []; let letak = 0; const t = new Date(), jam = t.getHours() << 11 | t.getMinutes() << 5 | t.getSeconds() >> 1, tgl = t.getFullYear() - 1980 << 9 | t.getMonth() + 1 << 5 | t.getDate();
  for (const [n, b] of daftar) {
    const nama = Buffer.from(n), d = deflateRawSync(b, { level: 9 }), k = Buffer.alloc(26); k.writeUInt16LE(20, 0); k.writeUInt16LE(0x800, 2); k.writeUInt16LE(8, 4); k.writeUInt16LE(jam, 6); k.writeUInt16LE(tgl, 8); k.writeUInt32LE(crc32(b), 10); k.writeUInt32LE(d.length, 14); k.writeUInt32LE(b.length, 18); k.writeUInt16LE(nama.length, 22);
    badan.push(Buffer.from('PK\x03\x04', 'latin1'), k, nama, d); const e = Buffer.alloc(14); e.writeUInt32LE(letak, 10); pusat.push(Buffer.from('PK\x01\x02\x14\x00', 'latin1'), k, e, nama); letak += 30 + nama.length + d.length;
  }
  const p = Buffer.concat(pusat), a = Buffer.alloc(22); a.write('PK\x05\x06', 'latin1'); a.writeUInt16LE(daftar.length, 8); a.writeUInt16LE(daftar.length, 10); a.writeUInt32LE(p.length, 12); a.writeUInt32LE(letak, 16); return Buffer.concat([...badan, p, a]);
}
const isiZip = zip([...hasil]), berkasZip = `${NAMA}${paksa ? '-DRAF' : ''}.zip`; for (const n of [NAMA, NAMA + '-DRAF']) rmSync(join(AKAR, n + '.zip'), { force: true }); writeFileSync(join(AKAR, berkasZip), isiZip);
const MB = n => (n / 1e6).toFixed(2) + ' MB', jml = f => [...hasil].filter(([n]) => f(n)).reduce((s, [, b]) => [s[0] + b.length, s[1] + gzipSync(b).length], [0, 0]).map(MB).join(', gzip ');
console.log(`\ndist/ ${hasil.size} berkas, ${jml(() => true)}\n  kode ${jml(n => n.startsWith('kode/'))}\n  aset dan data ${jml(n => /^(aset|data)\//.test(n))}, nama ${berhash ? 'ber-hash' : 'asli'}\n${berkasZip} ${MB(isiZip.length)}`);
