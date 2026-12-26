// Cover Reel tanpa tombol: Ki Bayu di puncak hempasan. node promo/trailer/kover.mjs [LEBARxTINGGI] [alamat]
// Keluar ke bukti/video/final/trailer-kover.jpg. Reel meminta 1080x1920; bagian penting di 4:5 tengah karena kisi profil memotongnya.
import { createRequire } from 'module'; import { execSync } from 'child_process'; import { join } from 'path'; import { mkdirSync } from 'fs';
const pw = createRequire(join(execSync('npm root -g').toString().trim(), 'x.js'))('playwright');
const [, , ukuran = '1080x1920', alamat = 'http://localhost:5270/'] = process.argv, [width, height] = ukuran.split('x').map(Number), keluar = 'bukti/video/final/trailer-kover.jpg';
const MULAI = [0, 62], KAMERA = [1.6, 1.7, -2.7], LIHAT = [-.7, .35, 3], FOV = 84; // titik terbang (m, denah); kamera dan arah pandang relatif terhadap tokoh
const b = await pw.chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await (await b.newContext({ viewport: { width, height } })).newPage();
await p.goto(alamat + '?uji&tetap&mutu=penuh&ui=tamu'); await p.waitForFunction(() => document.body.dataset.siap, null, { timeout: 90000 });
const terangkat = await p.evaluate(async ({ MULAI, KAMERA, LIHAT, FOV }) => {
  const maju = n => { for (let i = 0; i < n; i++) tur.langkah(1 / 30); tur.gambar(1 / 30); }, spasi = x => dispatchEvent(new KeyboardEvent(x, { code: 'Space' }));
  tur.masuk(); await tur.aksi.tokoh('orang-bapak'); tur.aksi.kamera('jalan', 0); tur.letakKamera([...MULAI, 1.6, 0]); maju(5);
  tur.aksi.berubah(); maju(40); tur.aksi.terbang(); spasi('keydown'); maju(34); spasi('keyup'); maju(30); tur.aksi.hempas(); maju(95);
  tur.renderer.domElement.id = 'kanvas-kover'; const s = document.createElement('style'); s.textContent = '*{visibility:hidden!important}#kanvas-kover{visibility:visible!important}'; document.head.append(s);
  const g = tur.tokoh.G.position, k = tur.kamera; k.position.set(g.x + KAMERA[0], g.y + KAMERA[1], g.z + KAMERA[2]); k.up.set(0, 1, 0); k.lookAt(g.x + LIHAT[0], g.y + LIHAT[1], g.z + LIHAT[2]); k.fov = FOV; k.updateProjectionMatrix(); k.updateMatrixWorld(); tur.gambar(0, true); return tur.bayu.berangin();
}, { MULAI, KAMERA, LIHAT, FOV });
mkdirSync('bukti/video/final', { recursive: true }); await p.waitForTimeout(300); await p.screenshot({ path: keluar, type: 'jpeg', quality: 94 }); await b.close();
if (!terangkat) { console.error('rumahnya tidak terangkat'); process.exit(1); } console.log(keluar);
