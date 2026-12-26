// Tur Perumahan Contoh: memuat, menyambung modul, putaran gambar, dan tombol.
import * as THREE from 'three';
import { GLTFLoader } from './vendor/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/jsm/libs/meshopt_decoder.module.js';
import { U, aturMode as aturGaya, buatBahan, pasang } from './modul/bahan.js';
import { buatKawasan, buatHalang, matGaris, letak, UKURAN } from './modul/kawasan.js';
import { buatKendali } from './modul/kendali.js';
import { buatRumah } from './modul/rumah.js';
import { buatUkur } from './modul/ukur.js';
import { buatUI } from './modul/ui.js';
import { buatHUD, SUDUT } from './modul/hud.js';
import { buatTokoh, TOKOH } from './modul/tokoh.js';
import { buatJatuh } from './modul/jatuh.js'; import { buatKemudi } from './modul/kemudi.js'; import { buatBayu } from './modul/bayu.js';
import { alamat } from './modul/alamat.js';

const $ = s => document.querySelector(s), arg = new URLSearchParams(location.search), badan = document.body;
const simpan = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { return null; } };
const sentuh = matchMedia('(pointer:coarse)').matches, tenang = matchMedia('(prefers-reduced-motion:reduce)').matches, uji = arg.has('uji');
const mutu = arg.get('mutu') || simpan('mutu') || (sentuh || (navigator.hardwareConcurrency || 8) <= 4 ? 'ringan' : 'penuh'), ringan = mutu === 'ringan';
const gagal = t => { $('#gagal-teks').textContent = t; $('#gagal').hidden = false; };
const kanvasHilang = k => k.addEventListener('webglcontextlost', e => { e.preventDefault(); gagal('Kartu grafis berhenti merespons. Muat ulang, atau pakai mutu Ringan.'); });
if (arg.has('polos')) badan.dataset.polos = 1;

let renderer; try { renderer = new THREE.WebGLRenderer({ canvas: $('#kanvas'), antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: uji }); } catch { gagal('Peramban ini tidak menyediakan WebGL. Coba buka lewat Chrome atau Safari versi terbaru.'); throw new Error('tanpa WebGL'); }
renderer.toneMapping = THREE[arg.get('nada') || 'NeutralToneMapping']; renderer.toneMappingExposure = 1.0; renderer.localClippingEnabled = true; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.info.autoReset = false;
kanvasHilang(renderer.domElement);
const adegan = new THREE.Scene(), kamera = new THREE.PerspectiveCamera(60, 1, .12, 1600), kanvas = renderer.domElement;
const ARAH = new THREE.Vector3(-.45, .70, .55).normalize(); U.uMatahari.value.copy(ARAH);
const surya = new THREE.DirectionalLight(0xfff6e8, 3.4); surya.castShadow = true; surya.shadow.mapSize.setScalar(ringan ? 1536 : 3072); surya.shadow.bias = -.0004; surya.shadow.normalBias = .035; surya.shadow.radius = 2; adegan.add(surya, surya.target);

// bayangan: peta tetap di sekitar titik pandang, digambar ulang hanya saat titiknya bergeser
const bayang = { c: new THREE.Vector3(1e9), r: 0 }, kanan = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), ARAH).normalize(), atas = new THREE.Vector3().crossVectors(ARAH, kanan);
function aturBayang(paksa) {
  const h = kamera.position.y, d = kamera.getWorldDirection(new THREE.Vector3()), r = h < 6 ? 46 : Math.min(150, 46 + h * 1.1);
  const maju = h < 6 ? 24 : Math.min(120, d.y < -.05 ? h * Math.hypot(d.x, d.z) / -d.y : 120), c = new THREE.Vector3(kamera.position.x + d.x * maju, 0, kamera.position.z + d.z * maju);
  if (h > 150) { c.set(12, 0, -80); }
  if (!paksa && c.distanceTo(bayang.c) < r * .28 && Math.abs(r - bayang.r) < bayang.r * .25) return false;
  const t = 2 * r / surya.shadow.mapSize.x, a = Math.round(c.dot(kanan) / t) * t, b = Math.round(c.dot(atas) / t) * t; bayang.c.copy(c); bayang.r = r;
  const pusat = kanan.clone().multiplyScalar(a).addScaledVector(atas, b).addScaledVector(ARAH, c.dot(ARAH));
  surya.target.position.copy(pusat); surya.position.copy(pusat).addScaledVector(ARAH, 160); const k = surya.shadow.camera; k.left = k.bottom = -r; k.right = k.top = r; k.near = 10; k.far = 330; k.updateProjectionMatrix(); surya.target.updateMatrixWorld(); surya.updateMatrixWorld();
  kawasan.untukBayang(kamera, c, r * 1.3); renderer.shadowMap.needsUpdate = true; return true;
}

// pemuatan
const pemuatT = new THREE.TextureLoader(), pemuatG = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); let total = 0, selesai = 0; const kas = {};
const hitung = p => { total++; return p.finally(() => { selesai++; $('#muat-bar').value = selesai / Math.max(total, 40); }); };
const ulangi = f => f().catch(() => new Promise(r => setTimeout(r, 700)).then(f)), muatTekstur = n => hitung(ulangi(() => pemuatT.loadAsync(alamat(n))).catch(() => { throw new Error('tekstur gagal dimuat: ' + n); })), muat = n => kas[n] ||= hitung(ulangi(() => pemuatG.loadAsync(alamat(n + '.glb'))));
const pilihan = async (jalur) => { try { return await import(jalur); } catch (e) { console.warn('modul belum ada', jalur, e.message); return null; } };

const data = n => fetch(alamat(`data/${n}.json`)).then(r => r.ok ? r.json() : null).catch(() => null);
let kawasan, kendali, langit, intro, warga, sekitar, tata, halang, rumah, ukurAlat, ui, isi, spek, interior, sumbu, gaya = 'nyata', skalaPiksel = 1, tokoh, hud, jatuh, kemudi, bayu, siapMain = false;
async function mulai() {
  await MeshoptDecoder.ready; [tata, isi, spek, interior] = await Promise.all([fetch(alamat('tata.json')).then(r => r.json()), data('tur'), data('spek'), data('interior')]);
  const [mLangit, mIntro, mWarga, mSekitar, B, daunT, daunN, jauhT] = await Promise.all([pilihan('./modul/langit.js'), pilihan('./modul/intro.js'), pilihan('./modul/warga.js'), pilihan('./modul/sekitar.js'), buatBahan({ renderer, ringan, muatTekstur }), muatTekstur('tekstur/daun-warna.webp'), muatTekstur('tekstur/daun-normal.webp'), muatTekstur('tekstur/pohon-jauh.webp').catch(() => null)]);
  for (const t of [daunT, daunN, jauhT]) if (t) { t.flipY = false; t.anisotropy = 4; if (t !== daunN) t.colorSpace = THREE.SRGBColorSpace; }
  const bDaun = {}, matTanaman = n => { if (n !== 'daun' && n !== 'pohon_jauh') return null; return bDaun[n] ||= pasang(new THREE.MeshStandardMaterial({ name: n, map: n === 'daun' ? daunT : jauhT || daunT, normalMap: n === 'daun' && !ringan ? daunN : null, alphaTest: n === 'daun' ? .42 : .5, side: THREE.DoubleSide, roughness: .92 }), { daun: true, polos: true }); };
  if (mLangit) { langit = mLangit.buatLangit(THREE, { matahari: ARAH, muatTekstur, ringan }); adegan.add(langit.grup); if (mLangit.WARNA_CAKRAWALA) U.uKabut.value.setRGB(...mLangit.WARNA_CAKRAWALA); }
  else adegan.background = U.uKabut.value;
  { const s = new THREE.Scene(), k = langit?.kubah; if (k) { const p = k.parent; s.add(k); const g = new THREE.Mesh(new THREE.CircleGeometry(400, 24).rotateX(-Math.PI / 2).translate(0, -3, 0), new THREE.MeshBasicMaterial({ color: 0x8b8a78 })); s.add(g); const pm = new THREE.PMREMGenerator(renderer); adegan.environment = pm.fromScene(s, 0, .1, 2000).texture; p.add(k); adegan.environmentIntensity = .75; } }
  kawasan = await buatKawasan({ tata, muat, muatTekstur, bahan: B.bahan, siap: B.siap, ringan, matTanaman }); adegan.add(kawasan.grup); halang = buatHalang(tata);
  if (mWarga) try { warga = await mWarga.buatWarga(THREE, muat, tata, { bahan: B.bahan, ringan }); adegan.add(warga.grup); tokoh = buatTokoh(THREE, { adegan, warga }); halang.hidup = tabrakWarga; } catch (e) { console.warn('warga', e); }
  Object.assign(B.data, await fetch(alamat('interior-material.json')).then(r => r.ok ? r.json() : {}).catch(() => ({})));
  if (mSekitar) try { const d = await fetch(alamat('sekitar.json')).then(r => r.json()); sekitar = mSekitar.buatSekitar(THREE, { data: d, bahan: B.bahan, ringan }); adegan.add(sekitar.grup); $('#osm').hidden = false; } catch (e) { console.warn('sekitar', e.message); }
  rumah = buatRumah({ adegan, kawasan, halang, tata, muat, muatTekstur, bahan: B.bahan, interior, spek, siapkan: o => Promise.race([renderer.compileAsync(o, kamera, adegan).catch(() => { }), new Promise(r => setTimeout(r, 8000))]), saatBerubah: () => { ui?.tandai('template', rumah.template()); bayang.r = 0; } });
  { const g = (a, b, w) => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b].map(v => new THREE.Vector3(...v))), new THREE.LineBasicMaterial({ color: w, toneMapped: false })); sumbu.add(l); }; sumbu = new THREE.Group(); g([-300, .04, 0], [300, .04, 0], 0xc8322b); g([0, .04, 200], [0, .04, -300], 0x2f8a45); g([0, 0, 0], [0, 200, 0], 0x2b5fc0); sumbu.visible = false; adegan.add(sumbu); }
  kendali = buatKendali({ kamera, kanvas, tongkat: $('#tongkat'), halang, lantai: rumah.lantai, saatKetuk: ketuk }); ukurAlat = buatUkur({ adegan, kamera, kawasan, label: $('#label-ukur') }); kanvas.addEventListener('pointermove', e => ukurAlat.gerak(e.clientX, e.clientY));
  if (tokoh) jatuh = buatJatuh(THREE, { adegan, kamera, kendali, tokoh, halang, lantai: rumah.lantai, tata, warga, iris: $('#iris') });
  if (tokoh) kemudi = buatKemudi({ kendali, warga, halang, rumah, tokohKini: tokoh.nama, pesan: (t, d) => ui.pesan(t, d), petunjuk: () => sentuh ? 'Tongkat untuk gas dan belok. Tombol Turun untuk berhenti.' : 'W gas, S rem dan mundur, A dan D belok, E turun.' }); if (tokoh) { bayu = buatBayu(THREE, { adegan, kendali, kawasan, warga, tokoh, rumah, sentuh, tenang, ringan, segarBayang: () => { bayang.r = 0; }, pesan: (t, d) => ui.pesan(t, d) }); kendali.S.gagal = () => ui.pesan('Di bawah ada bangunan. Geser ke atas jalan, lalu mendarat.', 3000); }
  if (mIntro) intro = mIntro.buatIntro(THREE, { kamera });
  tombol(); hud = buatHUD({ tata, data: isi, interior, aksi, sentuh, mutu }); ui.tandai('mutu', mutu); aksi.sudut(arg.get('sudut') || simpan('sudut') || 'jauh', 0); if (tokoh) await aksi.tokoh(simpan('tokoh') || TOKOH[0][0]); aksi.ikut((simpan('ikut-pilihan') ?? (sentuh ? '1' : '0')) === '1'); // bawaan HP: ikut arah; kunci lama 'ikut' tersimpan tanpa dipilih pengunjung, jadi diabaikan
  if (!sentuh) $('#m-datar').closest('section').remove(); ukuran(); addEventListener('resize', ukuran);
  $('#muat-teks').textContent = 'Menata cahaya'; kendali.pindah(0); await Promise.race([renderer.compileAsync(adegan, kamera).catch(() => { }), new Promise(r => setTimeout(r, 12000))]); aturTampil(); gambar(0, true); // sebagian ponsel tidak pernah melapor selesai, jadi dibatasi 12 detik
  if (intro && !uji && !arg.has('tempat') && !tenang) { for (const t of [.2, .35, .5, .7, .9]) { intro.poseDi(t * intro.DURASI); bayang.r = 0; gambar(0, true); await new Promise(r => setTimeout(r)); } bayang.r = 0; } // pemanasan: tekstur dan buffer sudah di GPU sebelum kamera terbang
  if (jatuh && !uji && !tenang) { for (const a of isi.adegan.slice(0, 2)) { jatuh.mulai(a); for (const d of [.5, .5]) { jatuh.perbarui(d); gambar(0, true); await new Promise(r => setTimeout(r)); } jatuh.batal(); } kendali.pindah(0); bayang.r = 0; } // shader sorot, debu, dan badan yang rebah ikut siap, supaya terjun pertama tidak tersendat
  const a = arg.get('gaya'); if (a) pakaiGaya(a);
  siapMain = true; if (arg.has('tempat') || arg.has('mode') || arg.has('kamera') || !intro || tenang) { masuk(); if (arg.has('kamera')) { aksi.sudut(arg.get('sudut') || 'mata', 0); letakKamera(arg.get('kamera').split(',').map(Number)); } else if (arg.has('tempat')) aksi.adegan(arg.get('tempat'), 0); if (arg.has('mode')) aksi.kamera(arg.get('mode'), 0); } else putarIntro();
  if (!uji) renderer.setAnimationLoop(putar);
  window.tur = { jatuh, kemudi, bayu, tokoh, hud, langkah, ketuk, halang, interior, spek, THREE, isi, poseJalur, letakFilm, mulaiFilm: () => { film = { diam: true, t: 0, i: 0, daftar: [[[1e9, 0, 0, 0, 0, 0, 0]]] }; }, renderer, adegan, kamera, kendali, kawasan, langit, intro, warga, sekitar, rumah, aksi, tata, U, bingkai, gambar, pakaiGaya, letakKamera, masuk, ukur, aturIntro: t => { badan.dataset.tahap = 'intro'; tIntro = t; } }; badan.dataset.siap = 1;
}
function letakKamera([x, y, z, yaw = 0, pitch = 0, fov]) { if (z > 6 && kendali.S.mode !== 'drone') aksi.kamera('drone', 0); Object.assign(kendali.S, { x, y, tinggi: z, yaw: yaw * Math.PI / 180, pitch: pitch * Math.PI / 180 }); kendali.pindah(0); if (fov) { kamera.fov = fov; kamera.updateProjectionMatrix(); } }

// putaran gambar
let lalu = 0, waktu = 0, tIntro = -1; const rekam = [];
function putar(ms) { const dt = Math.min(.1, (ms - lalu) / 1000 || 0); if (lalu) { rekam.push(ms - lalu); if (rekam.length > 600) rekam.shift(); sesuaikan(ms - lalu); } lalu = ms; langkah(dt); gambar(dt); }
function langkah(dt) { waktu += dt; if (tIntro >= 0) { tIntro += dt; intro.poseDi(tIntro); langit?.aturIntro(tIntro / intro.DURASI); if (tIntro >= intro.DURASI) masuk(); } else if (film) jalankanFilm(dt); else if (jatuh?.aktif()) jatuh.perbarui(dt); else if (kemudi?.aktif()) kemudi.perbarui(dt); else kendali.perbarui(dt); hidupkan(dt); }
function bingkai(t, dt = 1 / 30) { waktu = t; if (tIntro >= 0) { intro.poseDi(tIntro = t); langit?.aturIntro(t / intro.DURASI); } hidupkan(dt); gambar(dt); } // untuk video: waktu ditentukan dari luar
let naik = 0; const kecil = matchMedia('(max-width:760px)'), pendek = matchMedia('(orientation:landscape) and (max-height:480px)');
function gambar(dt, paksa) {
  { const n = kecil.matches && badan.dataset.panel && tIntro < 0 ? .13 : pendek.matches && tIntro < 0 && !film && badan.dataset.ui === 'tamu' && kendali.S.mode === 'jalan' && !badan.dataset.polos ? .17 : 0; if (n !== naik) { naik = n; n ? kamera.setViewOffset(innerWidth, innerHeight, 0, innerHeight * n, innerWidth, innerHeight) : kamera.clearViewOffset(); } } // ponsel: gambar naik supaya tidak tertutup panel

  U.uWaktu.value = waktu; kamera.updateMatrixWorld(); const k = kamera.position.y; kamera.near = k > 60 ? 2 : .12; kawasan.bukaPandangan(kendali.S.mode === 'orbit' ? kendali.O : null);kamera.far = k > 150 ? 3000 : 1600; kamera.updateProjectionMatrix();
  U.uPekat.value = kendali.S.mode === 'peta' && tIntro < 0 ? .00004 : .00062 / (1 + Math.max(0, k - 10) / 70); langit?.perbarui(dt, kamera, waktu); { const S = kendali.S, x = !film && tIntro < 0 && S.mode === 'jalan'; warga?.perbarui(dt, kamera, x ? [S.x, S.y] : null, x && tokoh?.melambai()); tokoh?.perbarui(dt, S, x && (jatuh?.aktif() || S.sudut !== 'mata' && S.jauh > .95) && !badan.dataset.polos, S.tinggi - S.mata); bayu?.gaun(dt); } renderer.info.reset();
  if (k < 700 || paksa) aturBayang(paksa); kawasan.perbarui(kamera, paksa); renderer.render(adegan, kamera);
}
function ukur() { const a = rekam.slice(-300).sort((x, y) => x - y), i = renderer.info; return { fps: +(1000 * a.length / a.reduce((s, x) => s + x, 0)).toFixed(1), p95: a[Math.floor(a.length * .95)], panggilan: i.render.calls, segitiga: i.render.triangles, program: i.programs.length, tekstur: i.memory.textures, skala: skalaPiksel, rusak: kawasan.rusak, tahap: badan.dataset.tahap, gaya, ukuran: [kanvas.width, kanvas.height], mutu }; }
let hitungan = 0, jumlah = 0, buruk = 0; function sesuaikan(ms) { if (ms > 250 || arg.has('tetap')) return; hitungan++; jumlah += ms; if (jumlah < 1500) return; const f = 1000 * hitungan / jumlah; hitungan = jumlah = 0; if (f < 46) { if (++buruk > 1 && skalaPiksel > .55) { skalaPiksel = Math.max(.55, skalaPiksel * .85); ukuran(); buruk = 0; } } else { buruk = 0; if (f > 57 && skalaPiksel < 1) { skalaPiksel = Math.min(1, skalaPiksel * 1.06); ukuran(); } } }
function ukuran() { const w = innerWidth, h = innerHeight, batas = ringan ? 1.1e6 : 2.6e6; renderer.setPixelRatio(Math.min(devicePixelRatio, ringan ? 1.5 : 2, Math.sqrt(batas / (w * h))) * skalaPiksel); renderer.setSize(w, h, false); kamera.aspect = w / h; kamera.updateProjectionMatrix(); if (kendali && tIntro < 0) kendali.pindah(0); }

// intro
const tegak = () => innerWidth < innerHeight, tawarkan = () => hud?.tawar(sentuh && tegak() && simpan('datar') == null && badan.dataset.tahap === 'main' && badan.dataset.ui === 'tamu'); addEventListener('resize', () => tawarkan());
function putarIntro() { if (!intro) return; badan.dataset.tahap = 'intro'; tIntro = 0; kendali.S.kunci = true; }
function masuk() { if (tIntro >= 0) { const j = tIntro < (intro.DURASI || 0); tIntro = -1; langit?.aturIntro?.(1); awal(); kendali.pindah(j ? 2.2 : 0); } badan.dataset.tahap = 'main'; badan.dataset.mode = kendali.S.mode; kendali.S.kunci = false; ui.petunjuk(kendali.S.mode); tawarkan(); }
function awal() { Object.assign(kendali.S, { mode: 'jalan', x: .6, y: -6.5, yaw: 0, pitch: 0, tinggi: 1.6 }); ui.tandai('kamera', 'jalan'); ui.tandai('adegan', 'gerbang'); ui.henti('gerbang'); }

// yang hidup tiap bingkai selain kamera
let jedaTeks = 0;
function hidupkan(dt) {
  const S = kendali.S; if (tIntro < 0 && !film) kemudi?.latar(dt); bayu?.perbarui(dt); rumah.perbarui(dt, S, S.mode === 'jalan' && !bayu?.sibuk() && tIntro < 0 && !jatuh?.aktif()); /* interior terdekat dimuat sesudah tokoh berdiri, bukan di tengah jatuh */ if (rumah.bedah.perbarui(dt)) bayang.r = 0; ukurAlat.perbarui();
  S.lebar = (S.lebar || 0) + ((S.mode === 'jalan' && rumah.diDalam(S.x, S.y) ? 1 : 0) - (S.lebar || 0)) * Math.min(1, dt * 4); // lensa melebar di dalam rumah
  if ((jedaTeks -= dt) < 0) { jedaTeks = badan.dataset.ui === 'tamu' ? .09 : .2; badan.toggleAttribute('data-kendara', !!kemudi?.aktif()); badan.toggleAttribute('data-bayu', !!bayu?.aktif()); badan.toggleAttribute('data-terbang', !!S.terbang); hud?.bayu(!!bayu?.aktif(), !!S.terbang, !!bayu?.berangin()); hud?.kendaraan(tIntro < 0 && !film && !jatuh?.aktif() ? kemudi?.dekat() : null, kemudi?.a()?.jenis); badan.toggleAttribute('data-dalam', S.mode === 'jalan' && !film && rumah.diDalam(S.x, S.y)); if (hud && badan.dataset.ui === 'tamu') { const V = S.mode === 'orbit' ? kendali.O : S.mode === 'peta' ? kendali.P : S; $('#h-rumah')?.classList.toggle('keluar', badan.hasAttribute('data-dalam')); $('#h-rumah')?.querySelector('span').replaceChildren(badan.hasAttribute('data-dalam') ? 'Keluar rumah' : 'Masuk rumah'); hud.perbarui(V.x, V.y, V === S ? S.yaw : V.azimut, namaTempat(V.x, V.y), S.mode === 'jalan'); } ui.letak(S.mode === 'jalan' || S.mode === 'drone' ? `x ${S.x.toFixed(1)}  y ${S.y.toFixed(1)}  tinggi ${S.tinggi.toFixed(1)} m`.replaceAll('.', ',') : ''); }
}
// sinematik: jalur dari data/tur.json, dipakai juga oleh video.mjs
let film = null; const halus = x => { x = Math.min(1, Math.max(0, x)); return .82 * x + .18 * x * x * (3 - 2 * x); };
function poseJalur(s, t) { const D = s.at(-1)[0], u = halus(t / D) * D; let i = 0; while (i < s.length - 2 && u > s[i + 1][0]) i++; const f = (u - s[i][0]) / (s[i + 1][0] - s[i][0]); return [1, 2, 3, 4, 5, 6].map(k => { const P = j => s[Math.min(s.length - 1, Math.max(0, j))][k], a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2); return s.length < 3 ? b + (c - b) * f : .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f); }); }
function letakFilm([x, y, z, a, p, f]) { kamera.position.set(x, z, -y); kamera.quaternion.setFromEuler(new THREE.Euler(p * Math.PI / 180, a * Math.PI / 180, 0, 'YXZ')); kamera.fov = f * (kamera.aspect < 1 ? 1.4 : 1); kamera.updateProjectionMatrix(); }
function jalankanFilm(dt) { film.t += dt; const s = film.daftar[film.i]; if (film.t > s.at(-1)[0]) { film.t = 0; if (++film.i >= film.daftar.length) return aksi.film(); } letakFilm(poseJalur(film.daftar[film.i], film.t)); }

function pakaiGaya(n) {
  if (!isi.gaya.some(g => g.id === n)) n = 'nyata'; gaya = n; aturGaya(n); const tepi = n === 'blueprint' || n === 'garis', dalam = n === 'kerangka' || n === 'pondasi';
  kamera.layers[tepi ? 'enable' : 'disable'](1); if (tepi) kawasan.siapkanGaris(); matGaris.color.set(n === 'garis' ? 0x1d2a26 : 0x9fc4ff); matGaris.opacity = n === 'garis' ? .75 : .85;
  if (langit) langit.grup.visible = n === 'nyata' || dalam; adegan.background = n === 'nyata' || dalam ? null : new THREE.Color({ clay: 0xe4e3e0, garis: 0xdfe9ec }[n] || 0x0b2142); surya.intensity = n === 'clay' ? 2.6 : n === 'garis' ? 3.3 : 3.4;
  if (dalam) muatStruktur().then(aturTampil); aturTampil(); ui.tandai('gaya', n);
}
const tagMati = new Set(); let strukturSiap = null;
const muatStruktur = () => strukturSiap ||= Promise.all(['azalea', 'amarilis'].map(async t => { const k = await kawasan.aset('struktur-' + t, tata.rumah.filter(h => h.t === t).map(h => letak(h.x, h.y, h.r)), [1e4], { radius: 8, struktur: true, garis: false }); if (k) k.untuk = t; }));
const LAPIS = { kerangka: ['pondasi', 'rangka-beton', 'rangka', 'rangka-atap', 'kusen'], pondasi: ['pondasi', 'lantai'] };
function aturTampil() { // satu tempat yang memutuskan apa yang tampak: gaya + tag
  const mati = new Set(isi.tag.filter(t => tagMati.has(t.id)).flatMap(t => t.aset || [t.id])), dalam = LAPIS[gaya], ada = new Set(kawasan.kum.filter(k => k.untuk && k.nama !== 'tapak').map(k => k.untuk));
  for (const k of kawasan.kum) {
    if (k.untuk) { k.tanaman = false; k.mati = !dalam || mati.has(k.untuk); if (dalam) for (const t of k.tingkat) for (const b of t.benda) b.userData.mati = !dalam.includes(b.userData.node); }
    else k.mati = mati.has(k.nama) || (gaya === 'blueprint' && k.tanaman) || (!!dalam && (ada.has(k.nama) || k.nama === 'rumput'));
  }
  rumah.gaya(dalam || null, gaya === 'blueprint' || gaya === 'garis');
  if (warga) warga.grup.visible = !tagMati.has('warga') && gaya !== 'blueprint' && !rumah.bedah.B.rumah; if (sekitar) sekitar.grup.visible = !tagMati.has('sekitar'); sumbu.visible = !tagMati.has('sumbu'); kawasan.segarkan(); bayang.r = 0; bayang.c.set(1e9, 0, 0);
}

// tindakan untuk tombol
const cepat = tenang ? 0 : 1.6, sudut = () => rumah.bedah.B.rumah || rumah.terdekat(kendali.S.mode === 'orbit' ? kendali.O.x : kendali.S.x, kendali.S.mode === 'orbit' ? kendali.O.y : kendali.S.y)[0]?.h || tata.rumah.find(h => h.t === 'azalea');
const tengah = h => { const v = UKURAN[h.t][1] * .42; return [h.x - v * Math.sin(h.r), h.y + v * Math.cos(h.r), h.r]; };
let sasaran = null, sudutTamu = 'mata'; const TIPE = { azalea: 'Azalea', amarilis: 'Amarilis' };
const namaTempat = (x, y) => { if (y < 9 && x > -8 && x < 19) return 'Gerbang'; let d = 1e9, n = ''; for (const h of tata.rumah) { const j = Math.hypot(h.x - 3 * -Math.sin(h.r) - x, h.y - 3 * Math.cos(h.r) - y); if (j < d) { d = j; n = 'Blok ' + h.blok; } } return Math.hypot(tata.mushola.x - x, tata.mushola.y - y) < Math.min(d, 14) ? 'Mushola' : n; };
function tabrakWarga(x, y, x0, y0) { // orang dan kendaraan yang bergerak juga padat, tetapi tidak pernah menjepit: menjauh selalu boleh
  for (const t of warga.tokoh) { if (t === kemudi?.a()) continue; const dx = x - t.x, dy = y - t.y; if (dx * dx + dy * dy > 12) continue; const c = Math.cos(t.r), s = Math.sin(t.r), W = t.jenis === 'orang' ? .2 : t.jenis === 'mobil' ? .98 : .33, L = t.jenis === 'orang' ? .2 : t.jenis === 'mobil' ? 1.98 : .92, u = Math.abs(dx * c + dy * s) - W, v = Math.abs(-dx * s + dy * c) - L; if (u < .22 && v < .22 && dx * dx + dy * dy < (x0 - t.x) ** 2 + (y0 - t.y) ** 2) return true; } return false;
}
const judul = () => { const m = kendali.S.mode; if (m === 'orbit') ui.judul('Rumah ' + TIPE[sasaran.t], `Blok ${sasaran.blok} ${sasaran.no}`, 'orbit'); else if (m === 'peta') ui.judul('Seluruh kawasan', 'Dari gerbang sampai mushola.', 'peta'); else if (m === 'drone') ui.judul('Dari udara', 'Terbang bebas di atas kawasan.', 'drone'); else ui.judul('Jalan bebas', 'Pilih tempat dengan panah, atau jalan sendiri.'); };
const selaras = () => { const m = film ? '' : kendali.S.mode; badan.dataset.mode = m; ui.tandai('kamera', m); ui.tandai('film', film ? 'film' : ''); ui.tandai('pandang', ''); $('#kartu').hidden = true; if (matchMedia('(max-width:760px),(max-height:480px)').matches && badan.dataset.panel !== 'bedah' && badan.dataset.panel !== 'interior') ui.tutup(); };
const lepas = () => { kemudi?.batal(); bayu?.batal(); };
const hentikan = () => { jatuh?.batal(); lepas(); if (film) { film = null; kendali.pindah(cepat); } if (rumah.bedah.B.rumah) { rumah.bedah.tutup(); kawasan.kosongkan(null); aturTampil(); ui.tandai('bedah', ''); ui.spek(null); } };
// pindah tempat: tokoh jatuh dari langit ke titik terbuka terdekat. Mode teknis, gerak dikurangi, dan titik tanpa langit terbuka: kamera meluncur seperti biasa
function terjun(q, d, saatTiba = selaras, usai) {
  const t = d > 0 && !tenang && jatuh && badan.dataset.ui === 'tamu' && !badan.dataset.polos && !film && jatuh.titik(q.x, q.y); if (!t) { hentikan(); kendali.ke(q, d); saatTiba(); return usai?.(); }
  if (!jatuh.aktif()) hentikan(); jatuh.mulai({ ...q, ...t }, { saatTiba, usai });
}
const bebas = () => { selaras(); judul(); };
const aksi = {
  kamera(m, d = cepat) { hentikan(); if (m === 'orbit') { sasaran = sudut(); kendali.kitari(...tengah(sasaran), d); } else kendali.aturMode(m, d); selaras(); ui.petunjuk(m); ui.tandai('adegan', ''); judul(); },
  pandang(id) { lepas(); if (film) hentikan(); if (kendali.S.mode === 'jalan' || kendali.S.mode === 'drone') { if (id === 'atas') kendali.aturMode('peta', 0); else { sasaran = sudut(); kendali.kitari(...tengah(sasaran), 0); } } else if (kendali.S.mode === 'peta' && id !== 'atas') { sasaran = sudut(); kendali.kitari(...tengah(sasaran), 0); } kendali.pandang(id, (sasaran || sudut()).r, cepat); selaras(); ui.tandai('pandang', id); },
  adegan(id, d = tenang ? 0 : 1.8) { const a = isi.adegan.find(a => a.id === id) || isi.adegan[0]; terjun({ x: a.x, y: a.y, yaw: a.yaw * Math.PI / 180 }, d); ui.tandai('adegan', a.id); ui.henti(a.id); },
  gaya: pakaiGaya,
  sudut(id, d = tenang ? 0 : .5) { id = SUDUT.some(s => s[0] === id) ? id : SUDUT[(SUDUT.findIndex(s => s[0] === kendali.S.sudut) + 1) % SUDUT.length][0]; if (!tokoh) id = 'mata'; sudutTamu = id; if (badan.dataset.ui !== 'teknis') kendali.aturSudut(id, d); ui.tandai('sudut', id); if (d) { simpan('sudut', id); ui.pesan('Kamera: ' + SUDUT.find(s => s[0] === id)[1].toLowerCase(), 2500); } },
  ikut(x = !kendali.S.ikut) { kendali.S.ikut = x; if (siapMain) simpan('ikut-pilihan', x ? 1 : 0); $('#m-ikut')?.setAttribute('aria-checked', x); if (siapMain) ui.pesan(x ? 'Kamera ikut arah jalan.' : 'Kamera tetap, putar sendiri dengan ' + (sentuh ? 'usapan.' : 'seretan.'), 2500); },
  layar() { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen({ navigationUI: 'hide' }).catch(() => ui.pesan('Peramban ini tidak mengizinkan layar penuh.')); },
  async mendatar() { // Android: layar penuh lalu dikunci mendatar. iPhone tidak menyediakannya, jadi diberi petunjuk
    try { if (document.fullscreenElement) { await document.exitFullscreen(); return; } await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation.lock('landscape'); simpan('datar', 1); } catch { if (tegak()) ui.pesan('Putar HP ke samping. Kalau tampilannya tidak ikut, matikan dulu kunci rotasi di HP.', 7000); }
  }, tolakMendatar() { simpan('datar', 0); ui.pesan('Bisa diubah kapan saja di Menu.', 3000); },
  async tokoh(id) { const t = TOKOH.find(t => t[0] === id) || TOKOH[0]; simpan('tokoh', t[0]); ui.tandai('tokoh', t[0]); const S = kendali.S; lepas(); S.tinggi += t[2] - S.mata; S.mata = t[2]; await tokoh.pakai(t[0]); },
  lambai() { tokoh?.lambai(); if (kendali.S.sudut === 'mata') ui.pesan('Kamu melambai. Warga di dekatmu membalas.', 2500); }, lari(x) { kendali.aturLari(x); },
  keTitik(x, y) { if (halang(x, y, .4)) return false; terjun({ x, y, yaw: kendali.S.yaw }, tenang ? 0 : 1.6, bebas); ui.tandai('adegan', ''); return true; },
  ui(m) { jatuh?.batal(); lepas(); m = m === 'teknis' ? m : 'tamu'; if (m === 'tamu') { if (ukurAlat.aktif()) aksi.ukur(); if (rumah.bedah.B.rumah) { hentikan(); kendali.kitari(...tengah(sasaran), cepat); } if (gaya !== 'nyata') pakaiGaya('nyata'); ui.tutup(); } badan.dataset.ui = m; ui.tandai('ui', m); kendali.aturSudut(m === 'teknis' ? 'mata' : sudutTamu, 0); simpan('ui', m); if (siapMain) selaras(); },
  lompat() { kendali.lompat(); }, berubah() { if (!jatuh?.aktif() && !film) bayu?.berubah(); jedaTeks = 0; }, terbang() { bayu?.terbang(); jedaTeks = 0; }, hempas() { bayu?.hempas(); jedaTeks = 0; }, aturNaik: n => kendali.aturNaik(n), naik() { if (jatuh?.aktif() || film) return; if (kemudi?.aktif()) kemudi.turun(); else kemudi?.naik(); jedaTeks = 0; },
  keluar() { jatuh?.batal(); lepas(); const h = rumah.aktif()?.h || sudut(), j = 4; kendali.ke({ x: h.x + Math.sin(h.r) * j, y: h.y - Math.cos(h.r) * j, yaw: h.r }, cepat); selaras(); },
  tag(id, x) { tagMati[x ? 'delete' : 'add'](id); aturTampil(); },
  ukur() { const x = !ukurAlat.aktif(); ukurAlat.atur(x); badan.toggleAttribute('data-ukur', x); ui.tandai('ukur', x ? 'ukur' : ''); ui.ukuran(''); ui.pesan(x ? (sentuh ? 'Ketuk dua titik pada model. Hasilnya ukuran model, bukan gambar kerja.' : 'Klik dua titik pada model. Hasilnya ukuran model, bukan gambar kerja.') : '', 0); if (x && sentuh) ui.tutup(); },
  film() { if (film) { hentikan(); selaras(); return; } hentikan(); film = { t: 0, i: 0, daftar: Object.values(isi.jalur).filter(Array.isArray) }; selaras(); ui.pesan('Sinematik berjalan. Tekan tombol yang sama untuk berhenti.'); },
  async bedah(h) { lepas(); if (rumah.bedah.B.rumah && !h) { hentikan(); kendali.kitari(...tengah(sasaran), cepat); return selaras(); } if (film) hentikan(); sasaran = h || sudut(); try { await rumah.bedah.buka(sasaran); kawasan.kosongkan(tengah(sasaran)); aturTampil(); } catch (e) { console.warn(e); return ui.pesan('Model lapisan rumah belum bisa dimuat. Coba lagi.'); }
    kendali.kitari(...tengah(sasaran), cepat); Object.assign(kendali.O, { z: kamera.aspect < 1 ? 6.4 : 6, jarak: kamera.aspect < 1 ? 37 : 28, miring: .3, max: 90 }); kendali.pindah(cepat); selaras(); ui.tandai('bedah', 'bedah'); ui.bukaPanel('bedah'); aksi.urai(1); $('#s-urai').value = 1; ui.pesan(`Geser Urai untuk menyatukan rumah. ${sentuh ? 'Ketuk' : 'Klik'} bagian rumah untuk melihat speknya.`); },
  urai(x) { rumah.bedah.B.tuju = x; }, potong(x) { rumah.bedah.B.potong = x; }, lapis: (id, x) => { rumah.bedah.aturLapis(id, x); bayang.r = 0; },
  async pilihLapis(id) { if (!rumah.bedah.B.rumah) await aksi.bedah(sudut()); rumah.bedah.pilih(id); ui.spek(spek.lapisan.find(l => l.id === id)); },
  async template(id) { ui.tandai('template', id); await rumah.pakaiTemplate(id); if (!rumah.aktif()) aksi.ruang(interior.ruang[0].id); },
  async ruang(id) { hentikan(); ui.pesan('Membuka rumah contoh'); const S = kendali.S, dalam = S.mode === 'jalan' && rumah.diDalam(S.x, S.y), t = await rumah.masuk(id, S.mode === 'jalan' && rumah.aktif()?.h), h = rumah.aktif().h, j = 5.5;
    const masuki = t => { kendali.ke({ ...t, pitch: -.14 }, tenang ? 0 : 1.4, !dalam && t.pintu); selaras(); ui.tandai('adegan', ''); ui.petunjuk('jalan'); }; if (dalam) return masuki(t);
    terjun({ x: h.x + Math.sin(h.r) * j, y: h.y - Math.cos(h.r) * j, yaw: h.r }, tenang ? 0 : 1, bebas, async () => masuki(await rumah.masuk(id, h))); }, // dari luar: mendarat di depan pintu dulu, baru masuk
  mutu(m) { if (m === mutu) return; simpan('mutu', m); const u = new URL(location); u.searchParams.delete('mutu'); u.searchParams.set('mode', kendali.S.mode); location.href = u; }, ulang() { hentikan(); putarIntro(); },
};
function tombol() {
  isi.tag.filter(t => t.mati).forEach(t => tagMati.add(t.id));
  ui = buatUI({ data: isi, interior, spek, sentuh, aksi, gayaAda: isi.gaya.map(g => g.id) }); ui.tandai('mutu', mutu); ui.tandai('gaya', gaya); ui.tandai('template', rumah.template()); aksi.ui(arg.get('ui') || simpan('ui')); if (innerWidth > 1100) badan.setAttribute('data-baki', ''); else $('#buka-baki').setAttribute('aria-expanded', 'false');
  document.querySelectorAll('[data-naik]').forEach(b => { b.onpointerdown = () => kendali.aturNaik(+b.dataset.naik); b.onpointerup = b.onpointerleave = b.onpointercancel = () => kendali.aturNaik(0); });
  $('#lewati').onclick = masuk; kanvas.addEventListener('pointerdown', () => jatuh?.lewati());
  addEventListener('keydown', e => { if (/INPUT/.test(e.target.tagName) || hud?.terbuka() || e.ctrlKey || e.metaKey || e.altKey) return; if (tIntro >= 0) { if (e.code === 'Escape') masuk(); return; } if (jatuh?.aktif()) { if (!e.repeat && !/BUTTON|^A$/.test(e.target.tagName)) jatuh.lewati(); return; } const k = isi.kamera.find(k => e.code === 'Digit' + k.kunci); if (k) aksi.kamera(k.id); else if (e.code === 'KeyI' && badan.dataset.ui === 'tamu') hud?.buka.info(); else if (e.code === 'KeyV' && badan.dataset.ui === 'tamu') aksi.sudut(); else if (e.code === 'KeyG' && badan.dataset.ui === 'tamu') aksi.ikut(); else if (e.code === 'KeyF') aksi.lambai(); else if (/^Key[BTR]$/.test(e.code) && !e.repeat && kendali.S.mode === 'jalan' && badan.dataset.ui === 'tamu') aksi[{ KeyB: 'berubah', KeyT: 'terbang', KeyR: 'hempas' }[e.code]](); else if (e.code === 'Space' && kendali.S.mode === 'jalan' && !/BUTTON|^A$/.test(e.target.tagName)) { e.preventDefault(); aksi.lompat(); } else if (e.code === 'KeyE' && !e.repeat && kendali.S.mode === 'jalan' && badan.dataset.ui === 'tamu') aksi.naik(); else if (e.code === 'KeyM' && badan.dataset.ui === 'tamu') hud.buka.peta(); else if (e.code === 'KeyT') aksi.ukur(); else if (e.code === 'KeyB' && spek) aksi.bedah(); else if (e.code === 'Escape') { if (ukurAlat.aktif()) aksi.ukur(); else if (film) aksi.film(); else ui.tutup(); } });
  addEventListener('click', e => { if (e.detail) e.target.closest?.('#hud button, #tamu button')?.blur(); }); // sesudah diklik, spasi kembali berarti melompat
  document.addEventListener('visibilitychange', () => { lalu = 0; });
}
const sinar = new THREE.Raycaster(), alas = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0); let pilih = null;
function ketuk(px, py) {
  if (film) return aksi.film(); if (ukurAlat.aktif()) return ui.ukuran(ukurAlat.ketuk(px, py));
  sinar.setFromCamera(new THREE.Vector2(px / innerWidth * 2 - 1, 1 - py / innerHeight * 2), kamera); const t = sinar.ray.intersectPlane(alas, new THREE.Vector3()), kena = rumahKena(sinar.ray), S = kendali.S; $('#kartu').hidden = true;
  if (rumah.bedah.B.rumah) { const l = rumah.bedah.kena(sinar); rumah.bedah.pilih(l); ui.spek(l && spek.lapisan.find(s => s.id === l)); if (l) ui.bukaPanel('bedah'); return; }
  if (S.kendara || S.terbang) return;
  if (S.mode === 'jalan') { const tanah = t && t.distanceTo(kamera.position) < 90; if (tanah && !halang(t.x, -t.z) && (!kena || rumah.diDalam(S.x, S.y) || rumah.diDalam(t.x, -t.z))) kendali.jalanKe(t.x, -t.z); return; }
  if (kena) { pilih = kena; if (S.mode === 'orbit') { sasaran = kena; kendali.kitari(...tengah(kena), cepat); judul(); } $('#kartu-nama').textContent = `Blok ${kena.blok} ${kena.no}`; $('#kartu-tipe').textContent = `Tipe ${TIPE[kena.t]}`; $('#kartu').hidden = false; }
}
$('#kartu-ke').onclick = () => { const h = pilih, j = 5.5; terjun({ x: h.x + Math.sin(h.r) * j, y: h.y - Math.cos(h.r) * j, yaw: h.r }, cepat, bebas); };
function rumahKena(r) { let d = 1e9, k = null; const kotak = new THREE.Box3(), m = new THREE.Matrix4(), s = new THREE.Ray(), p = new THREE.Vector3(); for (const h of tata.rumah) { const [w, l] = UKURAN[h.t]; m.makeRotationY(h.r).setPosition(h.x, 0, -h.y).invert(); s.copy(r).applyMatrix4(m); kotak.min.set(-w / 2, 0, -l); kotak.max.set(w / 2, 4.6, 0); const q = s.intersectBox(kotak, p); if (q) { const j = q.distanceTo(s.origin); if (j < d) { d = j; k = h; } } } return k; }

mulai().catch(e => { console.error(e); gagal('Sebagian berkas gagal dimuat. Periksa sambungan internet, lalu coba lagi.'); });
