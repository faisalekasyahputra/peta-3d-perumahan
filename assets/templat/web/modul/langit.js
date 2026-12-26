// Langit siang netral + lapisan awan intro. Semua warna linear dan ikut tone mapping renderer.
// Kabut dunia harus memakai WARNA_CAKRAWALA dan dicampur SEBELUM tone mapping, supaya tepi dunia menyatu dengan kubah.
export const WARNA_CAKRAWALA = [0.76, 0.84, 0.92];

// Sisipkan ke shader tanah: matahari *= bayangAwan(posisiDunia, waktu);  hasil 0.62..1
export const GLSL_BAYANG_AWAN = `
float ba_acak(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*7.13); }
float ba_derau(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(ba_acak(i),ba_acak(i+vec2(1,0)),f.x),mix(ba_acak(i+vec2(0,1)),ba_acak(i+vec2(1,1)),f.x),f.y); }
float bayangAwan(vec3 p,float waktu){ vec2 q=(p.xz-vec2(waktu*2.2,waktu*.5))*.011; float n=ba_derau(q)*.6+ba_derau(q*2.3+7.)*.28+ba_derau(q*5.1+3.)*.12; return mix(1.,.62,smoothstep(.52,.72,n)); }
`;

const lembut = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const lurus = (a, b, x) => Math.min(1, Math.max(0, (x - a) / (b - a)));
function pengacak(s) { return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// Derau fbm yang menyambung di tepi. R: gumpalan besar, G: serat halus.
function teksturDerau(THREE, n) {
  const r = pengacak(9), d = new Uint8Array(n * n * 4);
  [[4, 6], [9, 4]].forEach(([dasar, oktaf], k) => {
    const a = new Float32Array(n * n); let kuat = 1, p = dasar;
    for (let o = 0; o < oktaf && p <= n; o++, p *= 2, kuat *= .52) {
      const g = Float32Array.from({ length: p * p }, r);
      for (let y = 0; y < n; y++) {
        const v = y / n * p, y0 = v | 0, y1 = (y0 + 1) % p, w = v - y0, fy = w * w * (3 - 2 * w);
        for (let x = 0; x < n; x++) { const u = x / n * p, x0 = u | 0, x1 = (x0 + 1) % p, q = u - x0, fx = q * q * (3 - 2 * q); a[y * n + x] += kuat * ((g[y0 * p + x0] * (1 - fx) + g[y0 * p + x1] * fx) * (1 - fy) + (g[y1 * p + x0] * (1 - fx) + g[y1 * p + x1] * fx) * fy); }
      }
    }
    let lo = 1e9, hi = -1e9; for (const v of a) { if (v < lo) lo = v; if (v > hi) hi = v; }
    for (let i = 0; i < a.length; i++) d[i * 4 + k] = (a[i] - lo) / (hi - lo) * 255;
  });
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

const AKHIR = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

/** terang: pengali putih awan. 1 untuk ACES/Neutral, sekitar 1.8 untuk AgX yang meredam putih.
 *  muatTekstur(alamat) -> Texture atau Promise<Texture>; alamat relatif terhadap folder aset. */
export function buatLangit(THREE, { matahari, muatTekstur, ringan = false, terang = 1 }) {
  const surya = matahari.clone().normalize(), derau = teksturDerau(THREE, ringan ? 128 : 256);
  const S = { // seragam bersama
    uSurya: { value: surya }, uCakra: { value: new THREE.Color(...WARNA_CAKRAWALA) }, uDerau: { value: derau }, uWaktu: { value: 0 },
    uAtlas: { value: null }, uPutih: { value: 0 }, uLaut: { value: 1 }, uAspek: { value: 1 }, uTerang: { value: terang },
  };
  const grup = new THREE.Group(); grup.name = 'langit';
  const bahan = (vertexShader, fragmentShader, lain = {}) => new THREE.ShaderMaterial({ uniforms: S, vertexShader, fragmentShader: 'uniform vec3 uSurya,uCakra; uniform sampler2D uDerau,uAtlas; uniform float uWaktu,uPutih,uLaut,uAspek,uTerang;\n' + fragmentShader, ...lain });
  const tambah = (geo, mat, urut) => { const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = urut; m.raycast = () => {}; m.castShadow = m.receiveShadow = false; grup.add(m); return m; };

  // Kubah: digambar terakhir di antara benda padat (z = jauh), jadi piksel tertutup tidak dihitung dan tidak bergantung pada kamera.far
  const kubah = tambah(new THREE.SphereGeometry(1, 32, 24), bahan(`varying vec3 vA; void main(){ vA=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position*10.,1.); gl_Position=p.xyww; }`, `
varying vec3 vA;
void main(){
  vec3 a=normalize(vA); float h=max(a.y,0.);
  vec3 c=mix(vec3(.062,.185,.50),vec3(.17,.38,.72),exp(-h*3.0)); c=mix(c,uCakra,exp(-h*h/(h+.07)*12.));
  float s=max(dot(a,uSurya),0.); c+=vec3(1.,.96,.9)*(pow(s,6.)*.10+pow(s,60.)*.22);
  if(a.y>.004){
    vec2 q=a.xz/(a.y+.16)*.21+vec2(uWaktu*.0011,uWaktu*.0003);
    float n=texture2D(uDerau,q).r, g=texture2D(uDerau,q*vec2(2.1,3.3)+n*.12).g, n2=texture2D(uDerau,q+uSurya.xz*.03).r;
    float d=n*.68+g*.32, awan=smoothstep(.47,.80,d)*smoothstep(.01,.16,a.y);
    vec3 putih=uTerang*mix(vec3(.66,.74,.84),vec3(1.25,1.23,1.20),clamp(.62+(n-n2)*2.6,0.,1.));
    c=mix(c,putih,awan*.82);
  }
  c+=vec3(1.,.97,.9)*smoothstep(.9993,.9998,s)*5.*step(0.,a.y);
  gl_FragColor=vec4(c,1.);${AKHIR}}`, { side: THREE.BackSide, depthWrite: false }), 900);

  // Lautan awan jauh sampai cakrawala: satu cakram, hanya saat kamera di atas lapisan
  const cakram = new THREE.RingGeometry(1, 9000, 48, 8); cakram.rotateX(-Math.PI / 2);
  { const p = cakram.attributes.position; for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getZ(i)) / 9000, k = r * r; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } }
  const laut = tambah(cakram, bahan(`varying vec3 vP; void main(){ vP=vec3(position.x,178.,position.z-300.); vec4 p=projectionMatrix*viewMatrix*vec4(vP,1.); p.z=min(p.z,p.w*.99999); gl_Position=p; }`, `
varying vec3 vP;
void main(){
  vec2 q=(vP.xz+vec2(uWaktu*1.6,0.))*.00062; float j=length(vP-cameraPosition);
  float n=texture2D(uDerau,q).r, g=texture2D(uDerau,q*2.7+n*.15).g, m=texture2D(uDerau,q+uSurya.xz*.018).r*.82+texture2D(uDerau,(q+uSurya.xz*.018)*2.7+n*.15).g*.18;
  float d=n*.82+g*.18, a=smoothstep(.16,.56,d);
  vec3 c=uTerang*mix(vec3(.22,.33,.50),vec3(1.40,1.37,1.32),clamp(.40+(d-m)*4.6*exp(-j*.0007)+(d-.5)*.5,0.,1.));
  c=mix(c,uCakra,1.-exp(-j*.00034));
  a*=mix(.55,1.,smoothstep(500.,1300.,j))*uLaut*smoothstep(190.,250.,cameraPosition.y)*smoothstep(60.,220.,j);
  a*=1.-smoothstep(4500.,8500.,j)*.6;
  gl_FragColor=vec4(c,a);${AKHIR}}`, { transparent: true, depthWrite: false, side: THREE.DoubleSide }), 920);

  // Papan awan. jenis: 0 lapisan, 1 bingkai jendela, 2 jauh (menetap setelah intro)
  const r = pengacak(27), daftar = [], a2 = () => r() + r() - 1;
  const papan = (jenis, x, y, z, u, o = 1) => daftar.push({ jenis, x, y, z, u, o, b: jenis === 2 ? daftar.length % 4 : r() * 4 | 0, c: r() < .5 ? -1 : 1 });
  const banyak = ringan ? 54 : 84;
  for (let i = 0; i < banyak; i++) {
    if (i % 5 < 2) { const k = r(); papan(0, 30 + a2() * 210, 158 + r() * 52, 330 - k * 330 + a2() * 60, 170 + r() * 130); }          // rapat di jalur turun
    else { const k = Math.sqrt((i + r()) / banyak); const s = (r() - .5) * 2; papan(0, s * (260 + k * 1000), 150 + r() * 62, 330 - k * 1650, (210 + r() * 170) * (1 + k * .75)); }
  }
  for (let i = 0; i < 18; i++) { const s = i / 18 * 6.283 + r() * .2, u = 120 + r() * 70; papan(1, 15 + Math.cos(s) * (128 + r() * 46), 74 + r() * 44 + Math.sin(s) * 16, 25 + Math.sin(s) * (112 + r() * 40), u); }
  for (const s of [-1, 1]) { papan(1, 4 + s * 84, 40, 100, 92); papan(1, 2 + s * 52, 28, 112, 58, .7); }   // sudut bawah jendela
  for (let i = 0; i < 15; i++) { const s = i / 15 * 6.283 + r() * .3, j = 900 + r() * 500; papan(2, Math.cos(s) * j, 175 + r() * 150, -120 + Math.sin(s) * j, 330 + r() * 260, .92); }
  const N = daftar.length, geo = new THREE.InstancedBufferGeometry(), dasar = new THREE.PlaneGeometry(1, 1);
  geo.index = dasar.index; geo.setAttribute('position', dasar.attributes.position); geo.setAttribute('uv', dasar.attributes.uv);
  const aP = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(THREE.DynamicDrawUsage), aS = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3).setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('aP', aP); geo.setAttribute('aS', aS); geo.instanceCount = 0;
  const awan = tambah(geo, bahan(`
attribute vec4 aP; attribute vec3 aS; uniform vec3 uSurya; uniform float uWaktu;
varying vec4 vUv; varying vec2 vL; varying vec4 vK;
void main(){
  vec3 d=aP.xyz-cameraPosition; float j=length(d); d/=j;
  // sumbu dari arah pandang + atas kamera: tidak pernah berputar mendadak walau tepat di atas atau di bawah kamera
  vec3 atas=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);
  vec3 kanan=normalize(cross(d,atas)); atas=cross(kanan,d);
  vec3 p=aP.xyz+(kanan*position.x+atas*position.y)*aP.w;
  float turun=clamp(asin(clamp(-d.y,-1.,1.))*57.3,6.,78.), b=turun<40.?(turun-6.)/34.:1.+(turun-40.)/38., b0=min(floor(b),1.);
  vec2 u=vec2(uv.x*.984+.008,uv.y*.984+.008); if(aS.y<0.) u.x=1.-u.x;
  vUv=vec4((u.x+aS.x)/4., 1.-(b0+1.-u.y)/3., 1.-(b0+2.-u.y)/3., smoothstep(.15,.85,b-b0));
  vec2 sh=normalize(uSurya.xz+1e-4); float sx=dot(sh,normalize(kanan.xz+1e-5))*aS.y, blk=max(dot(sh,normalize(d.xz+1e-5)),0.);
  vL=vec2(.5-.5*sx,.5+.5*sx)*(1.-.30*blk);
  vK=vec4(aS.z*smoothstep(.10,.50,j/aP.w), 1.-exp(-max(j-150.,0.)*.00034), pow(max(dot(d,uSurya),0.),7.), smoothstep(.34,-.05,-d.y));
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); gl_Position.z=min(gl_Position.z,gl_Position.w*.99999);
  if(vK.x<.004) gl_Position=vec4(2.,2.,2.,1.);
}`, `
varying vec4 vUv; varying vec2 vL; varying vec4 vK;
void main(){
  vec4 t=mix(texture2D(uAtlas,vUv.xy),texture2D(uAtlas,vUv.xz),vUv.w);
  if(t.a<.004) discard;
  vec3 k=t.rgb*t.rgb;   // akar cahaya -> linear: matahari kiri, matahari kanan, langit
  float m=dot(k.rg,vL);
  m=pow(m,1.55);   // celah lebih gelap, puncak tetap putih
  vec3 c=(vec3(1.,.975,.94)*m*2.0+vec3(.46,.62,.86)*(k.b*k.b*k.b*.50+.07)+vec3(.66,.73,.83)*vK.w*(.18+.16*k.b))*uTerang;
  c+=vec3(1.,.97,.92)*vK.z*(1.-t.a)*.7;
  c=mix(c,uCakra*1.02,vK.y);
  gl_FragColor=vec4(c,t.a*vK.x);${AKHIR}}`, { transparent: true, depthWrite: false }), 940);
  awan.visible = false;
  Promise.resolve(muatTekstur('tekstur/awan.webp')).then(t => {
    t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 4; t.needsUpdate = true; S.uAtlas.value = t; awan.visible = true;
  });

  // Isi awan: putih yang menutup dari tepi, lalu robek dari tengah seperti jendela
  const kabutDekat = tambah(new THREE.PlaneGeometry(2, 2), bahan(`varying vec2 vU; void main(){ vU=position.xy; gl_Position=vec4(position.xy,0.,1.); }`, `
varying vec2 vU;
float lapis(vec2 p,float f){ float s=fract(f); vec2 q=p*(1.15-s*.85)+floor(f)*vec2(.37,.61); return (texture2D(uDerau,q*.34).r*.72+texture2D(uDerau,q*.55).g*.28)*(1.-abs(2.*s-1.)); }
void main(){
  vec2 p=vU*vec2(uAspek,1.); float f=uWaktu*.42;
  float n=lapis(p,f)+lapis(p+3.7,f+.5);          // dua lapis berselang: terus mengalir melewati kamera
  float r=length(p)/length(vec2(uAspek,1.));
  float b=n*.62+(1.-r)*.44; float a=smoothstep(b-.30,b+.30,uPutih*1.62-.30);
  vec3 c=uTerang*mix(vec3(.74,.82,.92),vec3(1.35,1.33,1.30),clamp(n*1.15+uPutih*.35-.1,0.,1.));
  gl_FragColor=vec4(c,a);${AKHIR}}`, { transparent: true, depthWrite: false, depthTest: false }), 960);

  const kabut = new THREE.FogExp2(0xffffff, .00135); kabut.color.setRGB(...WARNA_CAKRAWALA);
  let intro = 1; const mata = new THREE.Vector3(), arah = new THREE.Vector3();
  function aturIntro(t) {
    intro = Math.min(1, Math.max(0, t));
    S.uPutih.value = lurus(.345, .416, intro) * (1 - lurus(.404, .478, intro)); S.uLaut.value = 1 - lembut(.40, .45, intro);
    laut.visible = S.uLaut.value > .001; kabutDekat.visible = S.uPutih.value > .001;
  }
  aturIntro(1);
  const URUT = [];
  function perbarui(dt, kamera, waktu) {
    S.uWaktu.value = waktu; S.uAspek.value = kamera.aspect || 1; kamera.updateMatrixWorld(); kamera.getWorldPosition(mata); kamera.getWorldDirection(arah);
    const ty = Math.tan(kamera.fov * Math.PI / 360), tx = ty * S.uAspek.value, E = kamera.matrixWorld.elements;
    const lapisan = 1 - lembut(.47, .60, intro), bingkai = lembut(.33, .40, intro) * (1 - lembut(.60, .74, intro)); URUT.length = 0;
    for (const q of daftar) {
      q.k = q.o * (q.jenis === 0 ? lapisan : q.jenis === 1 ? bingkai : 1); if (q.k < .01) continue;
      q.xx = q.x + (q.jenis === 2 ? 0 : waktu * 1.6); q.j = (q.xx - mata.x) ** 2 + (q.y - mata.y) ** 2 + (q.z - mata.z) ** 2; 
      if (q.jenis === 1) { // bingkai: papan yang masuk ke tengah pandangan menipis, sehingga jendela tetap terbuka
        const a = q.xx - mata.x, b = q.y - mata.y, c = q.z - mata.z, z = Math.max(1, a * arah.x + b * arah.y + c * arah.z), h = q.u * .33 / z;
        q.k *= lembut(.38, .78, Math.hypot(Math.max(0, Math.abs(a * E[0] + b * E[1] + c * E[2]) / z - h) / tx, Math.max(0, Math.abs(a * E[4] + b * E[5] + c * E[6]) / z - h * .6) / ty)); if (q.k < .01) continue;
      }
      URUT.push(q);
    }
    URUT.sort((a, b) => b.j - a.j);
    URUT.forEach((q, i) => { aP.setXYZW(i, q.xx, q.y, q.z, q.u); aS.setXYZ(i, q.b, q.c, q.k); });
    geo.instanceCount = URUT.length; aP.needsUpdate = aS.needsUpdate = true;
  }
  return { grup, kubah, perbarui, aturIntro, kabut };
}
