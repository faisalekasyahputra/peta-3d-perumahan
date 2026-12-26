// Video dari adegan web yang sama, bingkai demi bingkai (waktu ditentukan, jadi selalu mulus).
// node video.mjs [lanskap|potret] [nama-shot ...]   hasil: bukti/video/kerja/<rasio>/<shot>.mp4, lalu bukti/video/final/tur-<rasio>.mp4
import { createRequire } from 'module'; import { execSync, spawn } from 'child_process'; import { join } from 'path'; import { mkdirSync, writeFileSync, existsSync, readFileSync, renameSync } from 'fs';
const pw = createRequire(join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright');
const [, , rasio = 'lanskap', ...pilih] = process.argv, FPS = 30, [w, h] = rasio === 'potret' ? [1080, 1920] : [1920, 1080], folder = `bukti/video/kerja/${rasio}`; mkdirSync(folder, { recursive: true }); mkdirSync('bukti/video/final', { recursive: true });
// Jalur ada di web/data/tur.json > jalur: [detik, x, y, tinggi, yaw derajat, pitch derajat, fov]; x,y kawasan
const SHOT = JSON.parse(readFileSync('web/data/tur.json', 'utf8')).jalur;
const nama = pilih.length ? pilih : Object.keys(SHOT);
const b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
// Chrome sesekali gagal memotret saat dua halaman berbagi GPU: ulangi, adegannya diam di waktu yang sama
async function jepret(p) { for (let k = 0; ; k++) try { return await p.screenshot({ type: 'jpeg', quality: 96 }); } catch (e) { if (k > 4) throw e; await new Promise(r => setTimeout(r, 400)); } }
async function rekam(n) {
  const s = SHOT[n], total = Math.round((s.intro || s.at(-1)[0]) * FPS), p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto('http://localhost:5270/?uji&polos&tetap&mutu=penuh&ui=tamu'); await p.waitForFunction(() => document.body.dataset.siap, null, { timeout: 60000 });
  await p.evaluate(s => { const T = tur.THREE; if (s.intro) { tur.aturIntro(0); window.klik = t => tur.bingkai(t); return; }
tur.masuk(); tur.mulaiFilm(); window.klik = t => { tur.letakFilm(tur.poseJalur(s, t)); tur.bingkai(t + 20); }; }, s);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', `${folder}/${n}.sementara.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] }), beres = new Promise(r => ff.on('close', r));
  for (let i = 0; i < total; i++) { if (await p.evaluate(t => { klik(t); return !document.getElementById('gagal').hidden; }, i / FPS)) { ff.stdin.end(); await beres; await p.close(); throw Error(`${n}: konteks WebGL hilang di bingkai ${i}`); } const g = await jepret(p); if (!ff.stdin.write(g)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); const kode = await beres; await p.close(); if (kode) throw Error(n + ': ffmpeg ' + kode); renameSync(`${folder}/${n}.sementara.mp4`, `${folder}/${n}.mp4`); console.log(n, total, 'bingkai');
}
const antre = [...nama]; await Promise.all([1, 2].map(async () => { while (antre.length) { const n = antre.shift(); for (let k = 0; ; k++) try { await rekam(n); break; } catch (e) { if (k > 1) throw e; console.warn('ulang', e.message.split('\n')[0]); } } })); await b.close();
const ada = Object.keys(SHOT).filter(n => existsSync(`${folder}/${n}.mp4`)); writeFileSync(`${folder}/daftar.txt`, ada.map(n => `file '${n}.mp4'`).join('\n')); execSync(`ffmpeg -v error -y -f concat -safe 0 -i ${folder}/daftar.txt -c copy bukti/video/final/tur-${rasio}.mp4`); console.log('selesai', ada.length, 'shot');
