// Potret dan pengukuran: node uji.mjs [hp|laptop] "query1" "query2" ...   (server harus hidup di 5270)
import { createRequire } from 'module'; import { execSync } from 'child_process'; import { join } from 'path';
const pw = createRequire(join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright');
const [, , alat = 'laptop', ...daftar] = process.argv, hp = alat === 'hp';
const b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--disable-gpu-vsync'] });
// P=1: potret bersamaan (cepat, angka fps tidak dipakai)
const satu = async q => {
  const [kueri, nama, tunggu = 0, kode] = q.split('|'), c = await b.newContext(hp ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } }), p = await c.newPage(); let unduh = 0;
  const cdp = await c.newCDPSession(p); await cdp.send('Network.enable'); cdp.on('Network.loadingFinished', e => unduh += e.encodedDataLength);
  const log = []; p.on('console', m => { if (['error', 'warning'].includes(m.type())) !/404|belum ada/.test(m.text()) && log.push(m.text().slice(0, 700)); }); p.on('pageerror', e => log.push('GALAT ' + String(e.stack || e).slice(0, 500)));
  const t0 = Date.now(); await p.goto('http://localhost:5270/?' + kueri); const siap = await p.waitForFunction(() => document.body.dataset.siap, null, { timeout: 45000 }).then(() => Date.now() - t0, () => 'TIDAK SIAP');
  if (kode) await p.evaluate(kode).catch(e => log.push('kode ' + e)); await p.waitForTimeout(+tunggu || 900);
  if (nama) await p.screenshot({ path: `bukti/${nama}.jpg`, quality: 88, type: 'jpeg' });
  console.log(nama, 'siap', siap, 'ms unduh', (unduh / 1e6).toFixed(2), 'MB', JSON.stringify(await p.evaluate(() => { const u = window.tur?.ukur(); if (u) u.rusak = u.rusak.map(r => r.split(':')[0]).join(' '); return u; }).catch(() => null))); [...new Set(log)].slice(0, 6).forEach(l => console.log('  !', l)); await c.close();
};
if (process.env.P) await Promise.all(daftar.map(satu)); else for (const q of daftar) await satu(q);
await b.close();
