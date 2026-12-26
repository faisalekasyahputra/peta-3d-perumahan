// Tata letak video gabungan, dipakai gabung.mjs dan outro.mjs supaya sambungannya pas. kotak: [x, y, lebar, tinggi] gambar 16:9
export const F = 'bukti/video/kerja/trailer', SELESAI = 44, L = 'linear-gradient(180deg,#1d4a37,#10261c)';
const k = y => ({ laptop: [40, y, 1000, 562.5], hp: [40, y + 691, 1000, 562.5] });
export const TATA = { feed: { w: 1080, h: 1350, kotak: k(48), pil: 651, latar: L }, cerita: { w: 1080, h: 1920, kotak: k(333), pil: 936, latar: L } };
// bingkai perangkat: --b 1 = tampak penuh, 0 = hilang (saat mengecil ke layar 3D)
export const GAYA = `#iklan{position:fixed;inset:0;z-index:99;overflow:hidden;--b:1} #iklan .alas{position:absolute;inset:0} #iklan .p{position:absolute;left:0;top:0;transform-origin:0 0;border-radius:calc(var(--b)*8px);box-shadow:0 0 0 calc(var(--b)*11px) #0c1411,0 0 0 calc(var(--b)*12.5px) #ffffff3d,0 calc(var(--b)*16px) 40px rgba(0,0,0,calc(var(--b)*.4))}
#iklan .p.hp{border-radius:calc(var(--b)*34px);box-shadow:0 0 0 calc(var(--b)*17px) #0c1411,0 0 0 calc(var(--b)*19px) #ffffff4d,0 calc(var(--b)*16px) 40px rgba(0,0,0,calc(var(--b)*.4))} #iklan .p img{display:block;width:100%;height:100%;border-radius:inherit} #iklan .cap{position:absolute;left:50%;top:50%;width:820px;height:auto;filter:drop-shadow(0 0 40px #fff)}`;
