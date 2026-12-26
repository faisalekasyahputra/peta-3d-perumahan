// Antarmuka: toolbar, tab adegan, panel samping, bilah status. Isi dari web/data/, tindakan dari app.js.
import { ikon, merek } from './ikon.js';
const $ = s => document.querySelector(s), el = (t, a = {}, ...isi) => { const e = document.createElement(t); for (const [k, v] of Object.entries(a)) k.startsWith('on') ? e[k] = v : k === 'html' ? e.innerHTML = v : v != null && e.setAttribute(k, v); e.append(...isi); return e; };
export function buatUI({ data, interior, spek, sentuh, aksi, gayaAda }) {
  const tombol = (id, nama, grup, klik, kunci) => el('button', { type: 'button', class: 'alat', 'data-grup': grup, 'data-id': id, 'aria-pressed': 'false', title: nama + (kunci ? ` (${kunci})` : ''), html: ikon(id) + `<span>${nama}</span>`, onclick: klik });
  const kelompok = (nama, ...isi) => el('div', { role: 'group', 'aria-label': nama, class: 'kelompok' }, ...isi);
  const kamera = () => data.kamera.map(k => tombol(k.id, k.nama, 'kamera', () => aksi.kamera(k.id), k.kunci)), pandang = () => data.pandang.map(k => tombol(k.id, k.nama, 'pandang', () => aksi.pandang(k.id)));
  const lain = () => [tombol('ukur', 'Ukur', 'ukur', () => aksi.ukur(), 'T'), spek && tombol('bedah', 'Bedah spek', 'bedah', () => aksi.bedah(), 'B'), tombol('film', 'Sinematik', 'film', () => aksi.film())].filter(Boolean);
  $('#alat').append(kelompok('Mode kamera', ...kamera()), kelompok('Pandangan', ...pandang()), kelompok('Alat', ...lain()));
  $('#tab').append(...data.adegan.map(a => el('button', { type: 'button', 'data-grup': 'adegan', 'data-id': a.id, 'aria-pressed': 'false', onclick: () => aksi.adegan(a.id) }, a.nama)));

  // mode Pengunjung: satu tempat berhenti dan sisanya di menu HUD; saat di dalam rumah, isinya ruang dan rencana interior
  let henti = 0; const maju = n => { henti = (henti + n + data.adegan.length) % data.adegan.length; aksi.adegan(data.adegan[henti].id); };
  const panah = (n, t) => el('button', { type: 'button', class: 'panah', 'data-arah': n, 'data-nama': t, 'aria-label': t, onclick: () => maju(n) });
  $('#tamu').append(el('div', { class: 'luar henti' }, panah(-1, 'Tempat sebelumnya'), el('i', { id: 'henti-ikon' }), el('p', { 'aria-live': 'polite' }, el('b', { id: 'henti-nama' }), el('span', { id: 'henti-ket' })), panah(1, 'Tempat berikutnya')));
  $('#sosial').append(...data.kontak.sosial.map(s => el('a', { href: s.url, target: '_blank', rel: 'noopener', 'aria-label': s.nama + ', buka di tab baru', title: s.nama, html: merek(s.id) })));
  const panahKe = () => document.querySelectorAll('.panah').forEach(b => { const n = +b.dataset.arah, a = data.adegan[(henti + n + data.adegan.length) % data.adegan.length], i = ikon(a.ikon); b.innerHTML = n < 0 ? ikon('kiri') + i : i + ikon('kanan'); b.setAttribute('aria-label', `${b.dataset.nama}: ${a.nama}`); b.title = a.nama; }); panahKe();
  if (interior) $('#tamu').append(el('div', { class: 'dalam' }, el('b', {}, 'Rencana interior'), el('div', { class: 'deret' }, ...interior.template.map(t => el('button', { type: 'button', 'data-grup': 'template', 'data-id': t.id, 'aria-pressed': 'false', onclick: () => aksi.template(t.id) }, t.nama)))),
    el('div', { class: 'dalam' }, el('b', {}, 'Ruang'), el('div', { class: 'deret' }, ...interior.ruang.map(r => el('button', { type: 'button', onclick: () => aksi.ruang(r.id) }, r.nama)), el('button', { type: 'button', class: 'utama', onclick: () => aksi.keluar() }, 'Keluar rumah'))));
  document.querySelectorAll('#ganti-ui button').forEach(b => b.onclick = () => aksi.ui(b.dataset.id));

  // panel samping: di desktop semua terbuka-tutup, di ponsel satu lembar per tombol
  const panel = (id, judul, ...isi) => { const d = el('details', { id: 'p-' + id, class: 'panel' }, el('summary', {}, judul), el('div', { class: 'isi' }, ...isi)); $('#baki').append(d); return d; };
  panel('kamera', 'Kamera', el('div', { class: 'kisi' }, ...kamera(), ...pandang(), ...lain())).classList.add('hanya-hp');
  panel('adegan', 'Adegan', ...data.adegan.map(a => el('button', { type: 'button', class: 'baris', 'data-grup': 'adegan', 'data-id': a.id, onclick: () => aksi.adegan(a.id) }, a.nama))).classList.add('hanya-hp');
  panel('gaya', 'Style', el('div', { class: 'kisi gaya' }, ...data.gaya.filter(g => gayaAda.includes(g.id)).map(g => el('button', { type: 'button', 'data-grup': 'gaya', 'data-id': g.id, 'aria-pressed': 'false', onclick: () => aksi.gaya(g.id), html: `<i class="contoh c-${g.id}">${ikon('gaya')}</i>${g.nama}` })))).open = true;
  if (interior) panel('interior', 'Rencana interior', el('div', { class: 'kisi teks' }, ...interior.template.map(t => el('button', { type: 'button', 'data-grup': 'template', 'data-id': t.id, 'aria-pressed': 'false', onclick: () => aksi.template(t.id) }, t.nama))), el('p', {}, 'Pergi ke ruang'), el('div', { class: 'kisi teks' }, ...interior.ruang.map(r => el('button', { type: 'button', onclick: () => aksi.ruang(r.id) }, r.nama)))).open = true;
  if (spek) panel('bedah', 'Bedah spek', el('button', { type: 'button', class: 'utama', 'data-grup': 'bedah', 'data-id': 'bedah', 'aria-pressed': 'false', onclick: () => aksi.bedah() }, 'Urai rumah Azalea'),
    el('label', {}, 'Urai', el('input', { type: 'range', id: 's-urai', min: 0, max: 1, step: .01, value: 0, oninput: e => aksi.urai(+e.target.value) })), el('label', {}, 'Bidang potong', el('input', { type: 'range', id: 's-potong', min: 0, max: 1, step: .005, value: 0, oninput: e => aksi.potong(+e.target.value) })),
    ...[...spek.lapisan].reverse().map(l => el('div', { class: 'lapis' }, el('input', { type: 'checkbox', checked: '', 'aria-label': 'Tampilkan ' + l.nama, onchange: e => aksi.lapis(l.id, e.target.checked) }), el('button', { type: 'button', 'data-grup': 'lapis', 'data-id': l.id, 'aria-pressed': 'false', onclick: () => aksi.pilihLapis(l.id) }, l.nama))),
    el('div', { id: 'spek', hidden: '' }, el('b'), el('p')), el('a', { class: 'tanya', id: 'tanya', target: '_blank', rel: 'noopener', html: $('.kontak svg').outerHTML + 'Tanya spek ke ' + data.kontak.nama }));
  panel('tag', 'Tag', ...data.tag.map(t => el('label', { class: 'tag' }, Object.assign(el('input', { type: 'checkbox', onchange: e => aksi.tag(t.id, e.target.checked) }), { checked: !t.mati }), t.nama)));
  panel('mutu', 'Mutu gambar', el('div', { class: 'kisi teks' }, ...[['penuh', 'Penuh'], ['ringan', 'Ringan']].map(([i, n]) => el('button', { type: 'button', 'data-grup': 'mutu', 'data-id': i, 'aria-pressed': 'false', onclick: () => aksi.mutu(i) }, n))), el('button', { type: 'button', class: 'baris', onclick: () => aksi.ulang() }, 'Putar lagi pembukaan'));
  const tutup = () => { document.body.dataset.panel = ''; };
  $('#bawah').append(...[['kamera', 'jalan', 'Kamera'], ['adegan', 'tempat', 'Adegan'], ['gaya', 'gaya', 'Style'], interior && ['interior', 'interior', 'Interior'], spek && ['bedah', 'bedah', 'Bedah'], ['tag', 'tag', 'Tag'], ['mutu', 'setelan', 'Mutu']].filter(Boolean).map(([id, ik, n]) => el('button', { type: 'button', 'data-panel': id, html: ikon(ik) + `<span>${n}</span>`, onclick: () => { const b = document.body.dataset; if (b.panel === id) return tutup(); b.panel = id; $('#p-' + id).open = true; } })));
  $('#tutup-baki').onclick = tutup; $('#buka-baki').onclick = () => { const b = document.body; b.toggleAttribute('data-baki'); $('#buka-baki').setAttribute('aria-expanded', b.hasAttribute('data-baki')); };
  let jam; const U = {
    tandai(grup, id) { document.querySelectorAll(`[data-grup="${grup}"]`).forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id)); },
    henti(id) { const i = data.adegan.findIndex(a => a.id === id); if (i < 0) return; henti = i; panahKe(); U.judul(data.adegan[i].nama, data.adegan[i].ket, data.adegan[i].ikon); },
    judul(n, k, i = 'jalan') { $('#henti-ikon').innerHTML = ikon(i); $('#henti-nama').textContent = n; $('#henti-ket').textContent = k; },
    pesan(t, lama = 7000) { $('#pesan').textContent = t; document.body.toggleAttribute('data-pesan', !!t); clearTimeout(jam); if (lama) jam = setTimeout(() => document.body.removeAttribute('data-pesan'), lama); },
    ukuran(t) { $('#ukuran').textContent = t || ''; }, letak(t) { if ($('#letak').textContent !== t) $('#letak').textContent = t; },
    spek(l) { U.tandai('lapis', l?.id); const k = $('#spek'); if (!k) return; k.hidden = !l; if (l) { k.children[0].textContent = l.nama; k.children[1].textContent = l.isi; } U.wa('#tanya', l ? `Halo NamaKontak, saya mau tanya spek ${l.nama.toLowerCase()} rumah Azalea di Perumahan Contoh.` : 'Halo NamaKontak, saya mau tanya spek rumah Azalea di Perumahan Contoh.'); },
    wa(s, teks) { const a = $(s); if (a) a.href = `https://wa.me/${data.kontak.wa}?text=${encodeURIComponent(teks)}`; },
    petunjuk(id) { U.pesan(data.kamera.find(k => k.id === id).petunjuk[sentuh ? 1 : 0]); }, tutup, bukaPanel(id) { document.body.dataset.panel = id; document.body.setAttribute('data-baki', ''); $('#p-' + id).open = true; } };
  U.spek(null); U.wa('.kontak', 'Halo NamaKontak, saya baru melihat tur Perumahan Contoh dan mau bertanya.'); return U;
}
