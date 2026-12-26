// Uji dist/ di server statis polos (python http.server), di akar dan di subfolder.  node alat/uji-dist.mjs [port] [akar|subfolder|hp]
import { spawn, execSync } from 'child_process'; import { createRequire } from 'module'; import { basename, dirname, join } from 'path'; import { setTimeout as tunggu } from 'timers/promises'; import { AKAR } from './periksa.mjs';
const pw = createRequire(join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright'), port = +(process.argv[2] || 5281), DIST = join(AKAR, 'dist');
const b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }); let gagal = 0;
const kasus = [['akar', DIST, '/', false], ['subfolder', dirname(AKAR), `/${encodeURIComponent(basename(AKAR))}/dist/`, false], ['hp', DIST, '/', true]];
for (const [i, [nama, folder, jalur, hp]] of kasus.entries()) {
  if (process.argv[3] && process.argv[3] !== nama) continue;
  // peramban yang macet tidak boleh menggantung uji
  const jaga = setTimeout(() => { console.error(nama, 'MACET lebih dari 120 detik'); s.kill(); b.close().finally(() => process.exit(1)); setTimeout(() => process.exit(1), 5000); }, 120000);
  const s = spawn('python', ['-m', 'http.server', String(port + i), '--bind', '127.0.0.1', '--directory', folder], { stdio: 'ignore' });
  try {
    for (let n = 0; ; n++) { try { await fetch(`http://127.0.0.1:${port + i}/`); break; } catch (e) { if (n > 40) throw e; await tunggu(150); } } if (s.exitCode !== null) throw Error(`port ${port + i} sudah dipakai`);
    const c = await b.newContext(hp ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } }), p = await c.newPage(), hilang = [], luar = [], log = []; let unduh = 0;
    const cdp = await c.newCDPSession(p); await cdp.send('Network.enable'); cdp.on('Network.loadingFinished', e => { unduh += e.encodedDataLength; });
    p.on('response', r => { if (r.status() >= 400) hilang.push(new URL(r.url()).pathname.slice(jalur.length)); }); p.on('request', r => { if (/^http/.test(r.url()) && !r.url().startsWith(`http://127.0.0.1:${port + i}${jalur}`)) luar.push(r.url()); }); p.on('pageerror', e => log.push(String(e).slice(0, 300)));
    const t = Date.now(); await p.goto(`http://127.0.0.1:${port + i}${jalur}?tempat=0`); const siap = await p.waitForFunction(() => document.body.dataset.siap, null, { timeout: 60000 }).then(() => Date.now() - t, () => 0), awal = unduh; await p.waitForTimeout(2500);
    await p.screenshot({ path: join(AKAR, `bukti/dist-${nama}.jpg`), type: 'jpeg', quality: 85 }); if (!siap || log.length || luar.length) gagal++;
    console.log(nama, siap ? `siap ${siap} ms` : 'TIDAK SIAP', `unduh sampai siap ${(awal / 1e6).toFixed(2)} MB (tanpa kompresi server)`, hilang.length ? 'tidak ada: ' + [...new Set(hilang)].join(', ') : 'tanpa 404', luar.length ? 'KE LUAR: ' + luar.join(', ') : '', ...log); await c.close();
  } finally { clearTimeout(jaga); s.kill(); }
}
await b.close(); process.exitCode = gagal ? 1 : 0;
