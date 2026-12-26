// Pindah tempat dengan jatuh dari langit: layar menutup jadi lingkaran di tempat lama, terbuka di tujuan, tokoh jatuh ke sorot cahaya, terkapar, bangkit.
// buatJatuh(...) -> { aktif, mulai(tuju, usai), lewati, batal, perbarui, titik }. Waktu dalam detik sejak mulai.
const TUTUP = .22, TERBANG = .72, KAPAR = .34, BANGKIT = .62, MENDARAT = TUTUP + TERBANG, BANGUN = MENDARAT + KAPAR, SELESAI = BANGUN + BANGKIT, TINGGI = 9.5, REBAH = .15;
const jepit = x => Math.min(1, Math.max(0, x)), halus = x => { x = jepit(x); return x * x * (3 - 2 * x); }, lerp = (a, b, k) => a + (b - a) * k;
const TAJUK = { 'pohon-a': 3.2, 'pohon-b': 3.2, kelapa: 2, cemara: 1.4 }; // jari-jari tajuk yang harus dihindari

export function buatJatuh(THREE, { adegan, kamera, kendali, tokoh, halang, lantai, tata, warga, iris }) {
  const pohon = tata.tanaman.filter(t => TAJUK[t[0]]), S = kendali.S, v = new THREE.Vector3(), M = new THREE.Matrix4(); let A = null;
  const kaca = (vs, fs, u, campur) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: campur });
  const uK = { k: { value: 0 } }, uD = { t: { value: 9 }, px: { value: 1 } };
  const sorot = new THREE.Mesh(new THREE.CylinderGeometry(.75, 1.35, 16, 40, 1, true).translate(0, 8, 0), kaca('varying vec3 n,p; varying float h; void main(){ h=position.y/16.; n=normalMatrix*normal; vec4 q=modelViewMatrix*vec4(position,1.); p=q.xyz; gl_Position=projectionMatrix*q; }', 'uniform float k; varying vec3 n,p; varying float h; void main(){ float t=abs(dot(normalize(n),normalize(p))); gl_FragColor=vec4(1.,.99,.95,k*.34*t*t*(1.-.55*h)); }', uK, THREE.AdditiveBlending));
  const alas = new THREE.Mesh(new THREE.CircleGeometry(1.5, 40).rotateX(-Math.PI / 2), kaca('varying vec2 q; void main(){ q=position.xz/1.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', 'uniform float k; varying vec2 q; void main(){ gl_FragColor=vec4(1.,.99,.95,k*.3*(1.-smoothstep(.72,1.,length(q)))); }', uK, THREE.AdditiveBlending));
  const N = 46, arah = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const a = i * 2.399, r = .7 + (i * 7 % 10) / 10; arah.set([Math.cos(a) * r, .3 + (i * 3 % 7) / 9, Math.sin(a) * r], i * 3); }
  const debu = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(arah, 3)), kaca('uniform float t,px; varying float a; void main(){ float u=1.-exp(-t*4.); vec3 p=vec3(position.x*(.35+1.3*u),.08+position.y*u*.55,position.z*(.35+1.3*u)); vec4 q=modelViewMatrix*vec4(p,1.); a=(1.-smoothstep(.1,.85,t))*step(0.,t); gl_PointSize=px*(.2+.5*u)/-q.z; gl_Position=projectionMatrix*q; }', 'varying float a; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(.74,.7,.62,a*.42*(1.-smoothstep(.2,1.,r))); }', uD, THREE.NormalBlending));
  const grup = new THREE.Group(); grup.add(sorot, alas, debu); grup.visible = false; grup.traverse(o => { o.frustumCulled = false; o.renderOrder = 5; }); alas.position.y = .03; adegan.add(grup);

  const lapang = (x, y) => !halang(x, y, .8) && !halang.beratap(x, y) && !pohon.some(t => Math.hypot(t[1] - x, t[2] - y) < TAJUK[t[0]]) && !warga.tokoh.some(t => Math.hypot(t.x - x, t.y - y) < (t.jenis === 'orang' ? 1.2 : 2.8));
  function titik(x, y) { // tempat mendarat terdekat yang terbuka ke langit; null bila tidak ada dalam 5 m
    for (let r = 0; r <= 5; r += .5) for (let a = 0; a < 6.28; a += r ? .5 / r : 7) { const u = x + Math.cos(a) * r, w = y + Math.sin(a) * r; if (lapang(u, w)) return { x: u, y: w }; } return null; }
  function gelap(r, pekat, x, y) { iris.hidden = pekat <= .003; if (!iris.hidden) iris.style.background = `radial-gradient(circle at ${x.toFixed(0)}px ${y.toFixed(0)}px,rgba(13,26,20,0) ${r.toFixed(0)}px,rgba(13,26,20,${pekat.toFixed(3)}) ${(r + 6 + 90 * (1 - pekat)).toFixed(0)}px)`; }
  function layar(x, z, y) { v.set(x, z, -y).project(kamera); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; }

  function tiba() { // sekali, saat layar gelap: pindahkan tokoh dan pasang kamera penonton
    const q = A.tuju; A.tiba = true; S.udara = 0; S.mode = 'jalan'; Object.assign(S, { x: q.x, y: q.y, yaw: q.yaw || 0, pitch: 0, tinggi: S.mata + lantai(q.x, q.y) });
    const lama = S.sudut; S.sudut = 'jauh'; S.jauh = 99; const p = kendali.pose(); S.sudut = lama; if (lama === 'bahu') S.jauh = 1.7; // 99: jarak penuh saat itu juga, tanpa mundur perlahan
    A.dasar = lantai(q.x, q.y); A.mata = p.pos; A.mata.y += halang.beratap(p.pos.x, -p.pos.z) ? 0 : .7; A.fov = p.fov; A.lihat = TINGGI * .55; grup.position.set(q.x, A.dasar, -q.y); grup.visible = true; A.saatTiba?.();
  }
  function akhiri(detik) { const u = A?.usai; A = null; grup.visible = false; iris.hidden = true; S.kunci = false; uD.t.value = 9; tokoh.jatuh(null); kendali.pindah(detik); u?.(); }
  return { aktif: () => !!A, titik,
    mulai(tuju, { saatTiba, usai } = {}) { // dipanggil lagi di tengah jalan: langsung ke tujuan terakhir, tidak antre
      const ulang = A?.tiba; A = { t: A ? A.t : 0, tuju, saatTiba, usai, pusat: S.mode === 'jalan' && S.sudut !== 'mata' ? layar(S.x, S.tinggi - .6, S.y) : [innerWidth / 2, innerHeight / 2] }; S.kunci = true; if (ulang) A.t = TUTUP; },
    lewati() { if (!A) return; if (!A.tiba) tiba(); akhiri(.35); },
    batal() { if (!A) return; if (!A.tiba) tiba(); A.usai = null; akhiri(0); }, // tindakan lain mengambil alih
    perbarui(dt) {
      A.t += dt; const t = A.t, penuh = Math.hypot(innerWidth, innerHeight), kecil = Math.min(innerWidth, innerHeight);
      if (t < TUTUP) return gelap(penuh * .6 * (1 - halus(t / TUTUP)), 1, ...A.pusat);
      if (!A.tiba) tiba(); if (t >= SELESAI) return akhiri(.4);
      const f = jepit((t - TUTUP) / TERBANG), l = t - MENDARAT, k = jepit((t - BANGUN) / BANGKIT), z = l < 0 ? lerp(TINGGI, REBAH, f * (.45 + .55 * f)) : REBAH + .16 * Math.exp(-l * 9) * Math.abs(Math.sin(l * 17));
      tokoh.jatuh({ z, miring: l < 0 ? 62 + 26 * f + 9 * Math.sin(t * 9) * (1 - f) : 90 * (1 - halus(k * 1.12)), guling: l < 0 ? .35 * Math.sin(t * 7) * (1 - f) : 0, kapar: l < 0 ? halus((f - .82) / .18) : 1, bangun: halus(k * 1.9), sisa: 1 - halus((k - .42) / .58), kaki: halus(k * 1.25), t, rendah: l < 0 ? jepit(1 - z / TINGGI) : 1 });
      A.lihat += (Math.max(.55, z * .8) - A.lihat) * (1 - Math.exp(-dt * 13)); const guncang = l > 0 ? .07 * Math.exp(-l * 11) * Math.sin(l * 62) : 0;
      kamera.position.copy(A.mata); kamera.position.y += guncang; kamera.fov = A.fov; M.lookAt(kamera.position, v.set(S.x, A.dasar + A.lihat + guncang * .5, -S.y), kamera.up); kamera.quaternion.setFromRotationMatrix(M); kamera.updateProjectionMatrix(); kamera.updateMatrixWorld();
      uK.k.value = halus((t - TUTUP) / .2) * (1 - halus(k * 1.3)); uD.t.value = l; uD.px.value = innerHeight * Math.min(2, devicePixelRatio);
      const buka = halus((t - TUTUP) / .28), usai = halus(k); gelap(lerp(kecil * .4 * buka, penuh * .6, usai), lerp(1, .42, buka) * (1 - usai), ...layar(S.x, A.dasar + Math.min(z + .2, A.lihat + .8), S.y));
    } };
}
