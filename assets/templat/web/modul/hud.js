// HUD Pengunjung: peta mini kiri bawah, peta penuh, tombol aksi, dan menu. Tindakan dari app.js, isi dari web/data/tur.json.
import { ikon } from './ikon.js';
import { TOKOH } from './tokoh.js';
import { alamat } from './alamat.js';
const $ = s => document.querySelector(s), el = (t, a = {}, ...isi) => { const e = document.createElement(t); for (const [k, v] of Object.entries(a)) k.startsWith('on') ? e[k] = v : k === 'html' ? e.innerHTML = v : v != null && e.setAttribute(k, v); e.append(...isi); return e; };
export const SUDUT = [['jauh', 'Dari belakang'], ['bahu', 'Dekat bahu'], ['mata', 'Mata sendiri']];
const X0 = -50, X1 = 168, Y0 = -24, Y1 = 224, S = 5; // batas gambar peta (m) dan piksel per meter

function gambarPeta(tata) { // satu kali, dipakai peta mini dan peta penuh
  const k = el('canvas', { width: (X1 - X0) * S, height: (Y1 - Y0) * S }), g = k.getContext('2d'); g.fillStyle = '#cfe0cd'; g.fillRect(0, 0, k.width, k.height); g.setTransform(S, 0, 0, -S, -X0 * S, Y1 * S);
  const P = (Q, isi) => { g.beginPath(); Q.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fillStyle = isi; g.fill(); }, kotak = (o, w, a, d, isi) => { const c = Math.cos(o.r), s = Math.sin(o.r); P([[-w, a], [w, a], [w, d], [-w, d]].map(([u, v]) => [o.x + u * c - v * s, o.y + u * s + v * c]), isi); };
  P(tata.desa, '#aeb9b4'); tata.paving.forEach(p => P(p, '#fff')); if (tata.kerikil) P(tata.kerikil, '#ece7da'); tata.hijau.forEach(p => P(p, '#8cc79b'));
  for (const h of tata.rumah) { const az = h.t === 'azalea'; kotak(h, az ? 3 : 2.9, 0, az ? 11 : 13, '#e4ebe6'); kotak(h, az ? 2.8 : 2.7, az ? 3.9 : 4, az ? 11 : 13, az ? '#7f9c8c' : '#a89a86'); }
  kotak(tata.mushola, 3.4, 0, 13, '#35bea3'); P([[8.9, 9.3], [16.3, 9.3], [16.3, 14.8], [5.3, 14.8], [5.3, 13.6], [8.9, 13.6]], '#245941'); return k;
}

export function buatHUD({ tata, data, interior, aksi, sentuh, mutu }) {
  const peta = gambarPeta(tata), lihat = new Set();
  const tekan = (id, nama, ik, klik, kunci) => el('button', { type: 'button', id, class: 'aksi', 'data-kunci': kunci, title: nama + (kunci && !sentuh ? ` (${kunci})` : ''), 'aria-label': nama, html: ikon(ik) + `<span>${nama}</span>`, onclick: klik });
  // ---- layar: peta mini, tempat sekarang, tombol aksi ----
  const D = 168, dpr = Math.min(2, devicePixelRatio), mini = el('canvas', { width: D * dpr, height: D * dpr }), g = mini.getContext('2d');
  const lari = tekan('h-lari', 'Lari', 'lari', () => { const x = lari.getAttribute('aria-pressed') !== 'true'; lari.setAttribute('aria-pressed', x); aksi.lari(x); }); lari.setAttribute('aria-pressed', 'false');
  const H = el('div', { id: 'hud' },
    el('div', { id: 'h-sistem', role: 'group', 'aria-label': 'Bantuan dan layar' }, tekan('h-info', 'Cara main', 'info', () => dInfo.showModal(), 'I'), document.fullscreenEnabled ? tekan('h-layar', 'Layar penuh', 'penuh', () => aksi.layar()) : '', tekan('h-menu', 'Menu', 'menu', () => bukaMenu())),
    el('button', { type: 'button', id: 'h-peta', 'aria-label': 'Buka peta kawasan', 'aria-haspopup': 'dialog', title: 'Buka peta' + (sentuh ? '' : ' (M)'), onclick: () => bukaPeta() }, mini, el('b', { id: 'h-tempat', 'aria-live': 'polite' })),
    el('div', { id: 'h-aksi', role: 'group', 'aria-label': 'Aksi' }, tekan('h-naik', 'Naik', 'mobil', () => aksi.naik(), 'E'), tekan('h-lompat', 'Lompat', 'lompat', () => aksi.lompat(), 'Spasi'), tekan('h-kaki', 'Jalan kaki', 'jalan', () => aksi.kamera('jalan')), tekan('h-bayu', 'Berubah', 'bayu', () => aksi.berubah(), 'B'), tekan('h-terbang', 'Terbang', 'terbang', () => aksi.terbang(), 'T'), tekan('h-hempas', 'Hempas', 'angin', () => aksi.hempas(), 'R'), ...[['h-atas', 'Naik', 'naik', 1], ['h-bawah', 'Turun', 'turun', -1]].map(([i, n, k, z]) => { const b = tekan(i, n, k); b.onpointerdown = () => aksi.aturNaik(z); b.onpointerup = b.onpointerleave = b.onpointercancel = () => aksi.aturNaik(0); b.oncontextmenu = e => e.preventDefault(); return b; }), lari, tekan('h-lambai', 'Lambai', 'lambai', () => aksi.lambai(), 'F'), interior && tekan('h-rumah', 'Masuk rumah', 'pintu', () => document.body.hasAttribute('data-dalam') ? aksi.keluar() : aksi.ruang(interior.ruang[0].id)) || '', tekan('h-sudut', 'Ganti kamera', 'sudut', () => aksi.sudut(), 'V')));
  // Banyak jari: peramban HP hanya mengirim click untuk jari pertama, jadi tombol aksi bekerja saat disentuh; click susulannya dibatalkan supaya tidak jatuh ke tombol yang baru muncul
  for (const b of H.querySelectorAll('#h-aksi .aksi')) { b.addEventListener('pointerdown', e => { if (e.pointerType === 'touch') b.onclick?.(); }); b.addEventListener('touchend', e => e.preventDefault()); }
  document.body.append(H); document.body.toggleAttribute('data-tanpa-layar', !document.fullscreenEnabled); for (const b of document.querySelectorAll('#tinggi button')) { b.setAttribute('aria-label', b.textContent); b.innerHTML = ikon(+b.dataset.naik > 0 ? 'naik' : 'turun'); }
  addEventListener('fullscreenchange', () => { const b = $('#h-layar'), x = !!document.fullscreenElement, n = x ? 'Keluar layar penuh' : 'Layar penuh'; if (b) { b.innerHTML = ikon(x ? 'kecil' : 'penuh') + `<span>${n}</span>`; b.setAttribute('aria-label', n); b.title = n; } });

  // ---- peta penuh ----
  const X = x => (x - X0) / (X1 - X0) * 100 + '%', Y = y => (Y1 - y) / (Y1 - Y0) * 100 + '%', titik = el('i', { class: 'aku' }), bidang = el('div', { class: 'bidang' });
  bidang.append(peta, titik); const pusat = {}; for (const h of tata.rumah) { const b = pusat[h.blok] ||= [0, 0, 0]; b[0] += h.x - 6 * Math.sin(h.r); b[1] += h.y + 6 * Math.cos(h.r); b[2]++; } for (const [n, [x, y, j]] of Object.entries(pusat)) bidang.append(el('span', { class: 'blok', style: `left:${X(x / j)};top:${Y(y / j)}` }, n));
  const pin = data.adegan.map(a => { const b = el('button', { type: 'button', class: 'pin', 'data-id': a.id, style: `left:${X(a.x)};top:${Y(a.y)}`, html: ikon(a.ikon) + `<span>${a.nama}</span>`, onclick: e => { e.stopPropagation(); dPeta.close(); aksi.adegan(a.id); } }); bidang.append(b); return b; });
  bidang.onclick = e => { const r = bidang.getBoundingClientRect(), x = X0 + (e.clientX - r.left) / r.width * (X1 - X0), y = Y1 - (e.clientY - r.top) / r.height * (Y1 - Y0); if (aksi.keTitik(x, y)) dPeta.close(); else $('#peta-ket').textContent = 'Titik itu bukan jalan. Pilih bagian putih atau nama tempat.'; };
  const tutup = d => el('button', { type: 'button', class: 'tutup', onclick: () => d().close() }, 'Tutup'), luar = d => { d.onclick = e => { if (e.target === d) d.close(); }; document.body.append(d); return d; };
  const dPeta = luar(el('dialog', { id: 'd-peta', 'aria-label': 'Peta kawasan' }, el('div', { class: 'atas' }, el('h2', {}, 'Peta kawasan'), el('p', { id: 'peta-ket' }), tutup(() => dPeta)), bidang));

  // ---- menu ----
  const pilih = (grup, id, nama, klik, isi) => el('button', { type: 'button', 'data-grup': grup, 'data-id': id, 'aria-pressed': 'false', onclick: klik, html: isi || nama }), bagian = (judul, ...isi) => el('section', {}, el('h3', {}, judul), ...isi), lalu = f => () => { dMenu.close(); f(); };
  const tempat = data.adegan.map(a => pilih('adegan', a.id, '', lalu(() => aksi.adegan(a.id)), `${ikon(a.ikon)}<b>${a.nama}</b><span>${a.ket}</span><i class="sudah">Sudah dikunjungi</i>`));
  const cara = data.tamu.filter(t => t.id !== 'interior' || interior).map(t => pilih(t.id === 'film' ? 'film' : 'kamera', t.id, '', lalu(() => t.id === 'film' ? aksi.film() : t.id === 'interior' ? aksi.ruang(interior.ruang[0].id) : aksi.kamera(t.id)), ikon(t.id) + `<span>${t.nama}</span>`)); cara.splice(3, 0, pilih('kamera', 'drone', '', lalu(() => aksi.kamera('drone')), ikon('drone') + '<span>Terbang</span>'));
  // ---- cara main: tiap baris [ikon, nama, kerjanya, tombol papan ketik]; hanya yang berlaku di perangkat ini
  const petunjuk = [
    ['Bergerak', ...(sentuh ? [['tongkat', 'Tongkat kiri', 'Berjalan ke segala arah'], ['usap', 'Usap layar', 'Melihat sekeliling'], ['ketuk', 'Ketuk jalan', 'Berjalan ke titik itu'], ['lari', 'Lari', 'Sentuh sekali untuk lari, sekali lagi untuk jalan']] : [['jalan', 'Jalan', 'Bisa juga klik jalannya', 'W A S D'], ['usap', 'Lihat sekeliling', 'Tahan lalu geser tetikus', 'Seret'], ['lari', 'Lari', 'Tahan sambil berjalan', 'Shift']]), ['lompat', 'Lompat', 'Melompat di tempat atau sambil lari', 'Spasi'], ['lambai', 'Lambai', 'Menyapa tetangga', 'F']],
    ['Kendaraan', ['mobil', 'Naik atau rebut', 'Dekati mobil, motor, atau sepeda, tombolnya muncul', 'E'], ['jalan', 'Turun', 'Tombol yang sama selagi berkendara', 'E']],
    ['Ki Bayu', ['bayu', 'Berubah', 'Jadi Ki Bayu, Penjaga Angin', 'B'], ['orang', 'Kembali', 'Jadi tokoh semula', 'B'], ['terbang', 'Terbang', 'Muncul sesudah berubah', 'T'], ['naik', 'Naik dan turun', 'Mengatur tinggi terbang', 'Spasi, Q'], ['angin', 'Hempas', 'Mengangkat rumah, pohon, dan kendaraan', 'R'], ['pulih', 'Pulihkan', 'Semua kembali ke tempatnya', 'R'], ['mendarat', 'Mendarat', 'Turun ke jalan', 'T']],
    ['Lainnya', interior && ['pintu', 'Masuk rumah', 'Melihat isi rumah'], ['sudut', 'Ganti kamera', 'Dari belakang, dekat bahu, atau mata sendiri', 'V'], ['tempat', 'Peta', sentuh ? 'Ketuk peta kecil untuk pindah tempat' : 'Klik peta kecil untuk pindah tempat', 'M'], ['menu', 'Menu', 'Pilih tokoh, tempat, dan cara melihat'], document.fullscreenEnabled ? ['penuh', 'Layar penuh', 'Sentuh lagi untuk keluar'] : ['penuh', 'Layar penuh', 'Di iPhone: Bagikan, lalu Tambah ke Layar Utama']]];
  const dInfo = luar(el('dialog', { id: 'd-info', 'aria-label': 'Cara main' }, el('div', { class: 'atas' }, el('h2', {}, 'Cara main'), tutup(() => dInfo)), el('div', { class: 'isi' }, ...petunjuk.map(([judul, ...b]) => el('section', {}, el('h3', {}, judul), el('ul', {}, ...b.filter(Boolean).map(([i, n, k, t]) => el('li', { html: `${ikon(i)}<p><b>${n}</b><span>${k}</span></p>${t && !sentuh ? `<kbd>${t}</kbd>` : ''}` }))))))));
  const dMenu = luar(el('dialog', { id: 'd-menu', 'aria-label': 'Menu' }, el('div', { class: 'atas' }, el('h2', {}, 'Menu'), tutup(() => dMenu)),
    bagian('Pilih tokoh', el('div', { class: 'tokoh' }, ...TOKOH.map(([id, n]) => pilih('tokoh', id, '', () => aksi.tokoh(id), `<img src="${alamat('tokoh/' + id + '.webp')}" alt="" width="120" height="160" loading="lazy"><span>${n}</span>`)))),
    bagian('Kamera', el('div', { class: 'tiga' }, ...SUDUT.map(([id, n]) => pilih('sudut', id, n, () => aksi.sudut(id)))), el('button', { type: 'button', id: 'm-ikut', class: 'sakelar', role: 'switch', 'aria-checked': 'false', html: ikon('ikut') + '<span>Kamera ikut arah jalan</span><i></i>', onclick: () => aksi.ikut() })),
    bagian('Tempat', el('p', { id: 'jejak' }), el('div', { class: 'tempat' }, ...tempat)), bagian('Cara melihat', el('div', { class: 'cara' }, ...cara)),
    bagian('Layar', el('button', { type: 'button', id: 'm-datar', class: 'sakelar', html: ikon('mendatar') + '<span>Layar mendatar penuh</span>', onclick: lalu(() => aksi.mendatar()) })),
    bagian('Gambar', el('div', { class: 'tiga' }, ...[['ringan', 'Ringan'], ['penuh', 'Penuh']].map(([i, n]) => pilih('mutu', i, n, () => aksi.mutu(i))), el('button', { type: 'button', onclick: lalu(() => aksi.ui('teknis')) }, 'Mode teknis')))));
  const bukaPeta = () => { $('#peta-ket').textContent = 'Pilih tempat, atau jalan mana saja.'; dPeta.showModal(); }, bukaMenu = () => dMenu.showModal();

  // ---- tawaran layar mendatar: sekali, hanya ponsel tegak ----
  const tawar = el('div', { id: 'h-tawar', role: 'group', 'aria-label': 'Layar mendatar', hidden: '' }, el('span', { html: ikon('mendatar') }), el('p', {}, 'Lebih lega kalau layarnya mendatar.'), el('button', { type: 'button', class: 'ya', onclick: () => { tawar.hidden = true; aksi.mendatar(); } }, 'Putar layar'), el('button', { type: 'button', onclick: () => { tawar.hidden = true; aksi.tolakMendatar(); } }, 'Tetap tegak')); H.append(tawar);

  const jejak = () => { $('#jejak').textContent = `${lihat.size} dari ${data.adegan.length} tempat sudah dikunjungi.`; data.adegan.forEach((a, i) => { tempat[i].toggleAttribute('data-lihat', lihat.has(a.id)); pin[i].toggleAttribute('data-lihat', lihat.has(a.id)); }); }; jejak();
  let teks = '', akhir = '', kini = 'x'; const bNaik = $('#h-naik'); bNaik.hidden = true;
  let kb = ''; const ganti = (id, n, k, i) => { const b = $(id); b.innerHTML = ikon(i) + `<span>${n}</span>`; b.setAttribute('aria-label', n); b.title = n + (sentuh ? '' : ` (${k})`); };
  return { bayu(w, t, a) { const j = [w, t, a].join(); if (j === kb) return; kb = j; ganti('#h-bayu', w ? 'Kembali' : 'Berubah', 'B', w ? 'orang' : 'bayu'); ganti('#h-terbang', t ? 'Mendarat' : 'Terbang', 'T', t ? 'mendarat' : 'terbang'); ganti('#h-hempas', a ? 'Pulihkan' : 'Hempas', 'R', a ? 'pulih' : 'angin'); }, buka: { peta: bukaPeta, menu: bukaMenu, info: () => dInfo.showModal() }, terbuka: () => dPeta.open || dMenu.open || dInfo.open, kendaraan(m, naik) { const k = naik ? 'Turun' : m ? `${m.rebut ? 'Rebut' : 'Naik'} ${m.jenis}` : '', j = k + (m?.jenis || naik || ''); if (j === kini) return; kini = j; bNaik.hidden = !k; if (!k) return; bNaik.innerHTML = ikon(naik ? 'jalan' : m.jenis) + `<span>${k}</span>`; bNaik.setAttribute('aria-label', k); bNaik.title = k + (sentuh ? '' : ' (E)'); },
    lihat, tawar: x => tawar.hidden = !x,
    perbarui(x, y, yaw, nama, jalan) { // peta mini: arah pandang selalu ke atas
      if (nama !== teks) $('#h-tempat').textContent = teks = nama;
      if (jalan) for (const a of data.adegan) if (!lihat.has(a.id) && Math.hypot(a.x - x, a.y - y) < 7) { lihat.add(a.id); jejak(); }
      if (dPeta.open) { titik.style.left = X(x); titik.style.top = Y(y); titik.style.rotate = -yaw + 'rad'; }
      const k = [x.toFixed(1), y.toFixed(1), yaw.toFixed(2), lihat.size].join(); if (k === akhir) return; akhir = k; const R = D / 2, z = 2.1; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#cfe0cd'; g.fillRect(0, 0, D, D); g.save(); g.translate(R, R); g.rotate(yaw); g.scale(z / S, z / S); g.drawImage(peta, -(x - X0) * S, -(Y1 - y) * S); g.restore();
      g.fillStyle = '#fff'; for (const a of data.adegan) { const dx = (a.x - x) * z, dy = -(a.y - y) * z, c = Math.cos(yaw), s = Math.sin(yaw); let u = dx * c - dy * s, v = dx * s + dy * c; const d = Math.hypot(u, v), B = R - 9; if (d > B) { u *= B / d; v *= B / d; } if (d < 8) continue; g.beginPath(); g.arc(R + u, R + v, 4.6, 0, 7); g.fillStyle = lihat.has(a.id) ? '#245941' : '#e3b32c'; g.fill(); g.lineWidth = 1.5; g.strokeStyle = '#fff'; g.stroke(); }
      { const nx = -Math.sin(tata.utara), ny = -Math.cos(tata.utara), c = Math.cos(yaw), s = Math.sin(yaw), u = nx * c - ny * s, v = nx * s + ny * c; g.font = '700 13px "Segoe UI",system-ui,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 3; g.strokeStyle = '#f6fbf8'; g.fillStyle = '#1c3429'; g.strokeText('U', R + u * (R - 13), R + v * (R - 13)); g.fillText('U', R + u * (R - 13), R + v * (R - 13)); }
      g.translate(R, R); g.beginPath(); g.moveTo(0, -11); g.lineTo(8, 9); g.lineTo(0, 5); g.lineTo(-8, 9); g.closePath(); g.fillStyle = '#c8322b'; g.fill(); g.lineWidth = 2; g.strokeStyle = '#fff'; g.stroke();
    } };
}
