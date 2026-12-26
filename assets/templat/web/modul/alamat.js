// Satu pintu untuk alamat berkas. Dev: folder biasa. Build: nama ber-hash dari manifes yang disuntik build.mjs.
//   alamat('azalea.glb')           -> ./aset/azalea.glb
//   alamat('tekstur/kayu-w.webp')  -> ./aset/tekstur/kayu-w.webp
//   alamat('data/spek.json')       -> ./data/spek.json
const MANIFES = typeof __MANIFES__ === 'undefined' ? null : __MANIFES__;
export const alamat = nama => { const k = nama.startsWith('data/') ? nama : 'aset/' + nama; return './' + (MANIFES?.[k] ?? k); };
