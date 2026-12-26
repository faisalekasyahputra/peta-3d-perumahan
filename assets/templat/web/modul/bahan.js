// Pabrik material: satu daftar nama material dipakai semua aset, tekstur dibagi bersama, dan mode tampilan cukup mengganti satu angka.
import * as THREE from 'three';
import { alamat } from './alamat.js';

export const U = { // seragam bersama semua material
  uMode: { value: 0 },                       // 0 nyata, 1 clay, 2 blueprint, 3 garis tepi
  uWaktu: { value: 0 },
  uLangit: { value: new THREE.Color(0.56, 0.68, 0.86) },    // pancaran langit untuk cahaya tak langsung
  uTanah: { value: new THREE.Color(0.30, 0.27, 0.22) },
  uKabut: { value: new THREE.Color(0.76, 0.84, 0.92) },
  uMatahari: { value: new THREE.Vector3() },
  uWarnaMatahari: { value: new THREE.Color(1, .965, .91) },
  uPudar: { value: new THREE.Vector2(95, 215) },   // jarak dari kawasan: mulai dan selesai memudar
  uPekat: { value: .00062 },                       // kerapatan kabut jarak
  uNoise: { value: null },
};
const MODE = { nyata: 0, clay: 1, blueprint: 2, garis: 3, kerangka: 0, pondasi: 0 };
export const aturMode = n => { U.uMode.value = MODE[n] ?? 0; };

const VERT_KEPALA = `
varying vec3 vDunia; varying vec2 vCahaya;
uniform float uWaktu;
#ifdef DAUN
attribute vec4 warnaDaun; varying float vTeduh;
#endif
#ifdef PETA_CAHAYA
attribute vec2 uvCahaya;
#endif
#ifdef CAHAYA_TITIK
attribute vec4 cahayaTitik;
#endif
`;
const VERT_POSISI = `#include <begin_vertex>
#ifdef PETA_CAHAYA
vCahaya = uvCahaya;
#endif
#ifdef CAHAYA_TITIK
vCahaya = cahayaTitik.rg;
#endif
#ifdef DAUN
vTeduh = warnaDaun.r;
{ vec3 asal = (modelMatrix * instanceMatrix * vec4(0.,0.,0.,1.)).xyz;
  float f = asal.x*.31 + asal.z*.27;
  float ayun = sin(uWaktu*1.1+f)+.5*sin(uWaktu*2.3+f*1.7+position.y);
  transformed.xz += warnaDaun.g * vec2(ayun*.05, ayun*.035) + warnaDaun.g*.02*vec2(sin(uWaktu*5.+position.x*3.+f),cos(uWaktu*4.3+position.z*3.)); }
#endif
`;
const VERT_AKHIR = `#include <project_vertex>
{ vec4 d = vec4(transformed,1.);
#ifdef USE_INSTANCING
 d = instanceMatrix*d;
#endif
 vDunia = (modelMatrix*d).xyz; }`;
const FRAG_KEPALA = `
varying vec3 vDunia; varying vec2 vCahaya;
uniform float uMode; uniform vec3 uLangit,uTanah,uKabut,uMatahari,uWarnaMatahari; uniform vec2 uPudar; uniform float uPekat; uniform sampler2D uNoise;
#ifdef DAUN
varying float vTeduh;
#endif
#ifdef PETA_CAHAYA
uniform sampler2D petaCahaya;
#endif
#ifdef TEKSTUR
uniform sampler2D petaN; uniform vec2 ukuran; uniform float kuatN;
#endif
float jarakKawasan(vec2 p){ // jarak ke tiga lingkaran kasar kawasan (x, z=-y)
  float a=length(p-vec2(-8.,-40.)), b=length(p-vec2(18.,-125.)), c=length(p-vec2(75.,-160.));
  return min(a,min(b,c)); }
`;
// warna dasar + variasi besar supaya ubin tidak tampak berulang
const FRAG_WARNA = `#include <map_fragment>
#ifndef POLOS
{ vec2 q = vDunia.xz + vDunia.y*vec2(.37,.61);
  vec4 n1 = texture2D(uNoise, q/9.3), n2 = texture2D(uNoise, q/31.);
  float v = (n1.r-.5)*.16 + (n2.g-.5)*.20;
  diffuseColor.rgb *= 1.0 + v*VARIASI; }
#endif
if (uMode < .5) { float t_=dot(diffuseColor.rgb,vec3(.3,.6,.1)); float jn=max(diffuseColor.r-diffuseColor.g,0.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(t_),clamp(jn*.9,0.,.22)); } // merah tidak meledak
if (uMode > .5 && uMode < 1.5) diffuseColor.rgb = vec3(.62,.60,.57);
if (uMode > 2.5) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.), .14);
`;
const FRAG_KASAR = `#include <roughnessmap_fragment>
#ifdef TEKSTUR
vec3 tn = texture2D(petaN, vMapUv).xyz;
roughnessFactor = clamp(roughnessFactor*tn.b, .04, 1.);
#endif
if (uMode > .5) roughnessFactor = .95;
`;
const FRAG_NORMAL = `#include <normal_fragment_maps>
if (uMode > .5 && uMode < 1.5) metalnessFactor = 0.; // clay: logam ikut jadi tanah liat
#ifdef TEKSTUR
if (uMode < .5) { // bingkai singgung dari turunan layar: hemat atribut
  vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition); vec2 s0=dFdx(vMapUv), s1=dFdy(vMapUv);
  vec3 N=normal, a=cross(q1,N), b=cross(N,q0); vec3 T=a*s0.x+b*s1.x, B=a*s0.y+b*s1.y;
  float d=max(dot(T,T),dot(B,B)); float k=d==0.?0.:inversesqrt(d);
  vec2 m=(tn.xy*2.-1.)*kuatN; normal=normalize(T*(m.x*k)+B*(m.y*k)+N*sqrt(max(1.-dot(m,m),.05))); }
#endif
`;
const FRAG_AO = `
{ // cahaya tak langsung dihitung sendiri: peta panggangan, atau kubah langit sederhana
  vec3 nD = inverseTransformDirection(normal, viewMatrix);
  vec3 dasar = diffuseColor.rgb*(1.-metalnessFactor);
  float buka = 1.;
#if defined(PETA_CAHAYA) || defined(CAHAYA_TITIK)
  #ifdef CAHAYA_TITIK
  vec3 lm = vec3(pow(vCahaya.x, 2.2));
  #else
  vec3 lm = pow(texture2D(petaCahaya, vCahaya).rgb, vec3(2.2));
  #endif
  buka = min(1.,lm.g*1.6);
  #ifdef DALAM
  reflectedLight.indirectDiffuse = dasar*mix(lm,vec3(dot(lm,vec3(.3,.6,.1))),.6)*vec3(1.08,1.08,1.07); // putih tetap putih
  #else
  reflectedLight.indirectDiffuse = dasar*lm*mix(uLangit, vec3(dot(uLangit,vec3(.333))), .72)*1.55;
  #endif
#elif defined(DALAM)
  reflectedLight.indirectDiffuse = dasar*mix(vec3(.50,.48,.455),vec3(.84,.835,.82),nD.y*.5+.5)*1.12;
#else
  float h = nD.y*.5+.5;
  #ifdef DAUN
  buka = mix(.28,1.,vTeduh); h = mix(.62,h,.5);
  #endif
  reflectedLight.indirectDiffuse = dasar*mix(uTanah,uLangit,h)*1.25*buka;
#endif
  reflectedLight.indirectSpecular *= buka;
#ifdef DALAM
  reflectedLight.indirectSpecular = vec3(dot(reflectedLight.indirectSpecular,vec3(.3,.5,.2)))*.5; // ruang tidak memantulkan langit biru
#endif
#ifdef DAUN
  // cahaya menembus daun
  float tembus = pow(max(dot(normalize(vDunia-cameraPosition), uMatahari),0.),3.)*.9 + max(dot(-nD,uMatahari),0.)*.35;
  reflectedLight.directDiffuse += dasar*vec3(1.1,1.15,.55)*uWarnaMatahari*tembus*buka*.8;
#endif
}
`;
const FRAG_AKHIR = `
if (uMode > 1.5 && uMode < 2.5) { vec3 nB=inverseTransformDirection(normal, viewMatrix); outgoingLight = mix(vec3(.018,.075,.19), vec3(.035,.13,.30), .5+.5*nB.y*.6+.2*nB.x);
#ifdef SOROT
outgoingLight += totalEmissiveRadiance*.6;
#endif
}
#include <opaque_fragment>
`;
const FRAG_KABUT = `
{ // udara: kabut jarak + luar kawasan memudar
  float j = length(vDunia-cameraPosition); float tipis = exp(-max(vDunia.y,0.)*.004);
  float k = 1.-exp(-j*uPekat*tipis);
  float p = smoothstep(uPudar.x,uPudar.y,jarakKawasan(vDunia.xz));
  vec3 kb = uMode>2.5 ? vec3(.80,.85,.87) : uMode>1.5 ? vec3(.012,.05,.135) : uMode>.5 ? vec3(.80,.80,.79) : uKabut;
  gl_FragColor.rgb = mix(gl_FragColor.rgb, kb, clamp(max(k,p),0.,1.)); }
#include <tonemapping_fragment>
`;

export function pasang(m, { petaCahaya = null, daun = false, teksturN = null, ukuran = [1, 1], kuatN = 1, variasi = 1, polos = false, dalam = false, depan = null } = {}) {
  m.defines = { ...(m.defines || {}), VARIASI: variasi.toFixed(2) };
  if (petaCahaya) m.defines.PETA_CAHAYA = 1; if (daun) m.defines.DAUN = 1; if (teksturN) m.defines.TEKSTUR = 1; if (polos) m.defines.POLOS = 1; if (dalam) m.defines.DALAM = 1; if (dalam === 'titik') m.defines.CAHAYA_TITIK = 1; // cahaya panggang per titik (perabot)
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { petaCahaya: { value: petaCahaya }, petaN: { value: teksturN }, ukuran: { value: new THREE.Vector2(...ukuran) }, kuatN: { value: kuatN } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_KEPALA).replace('#include <begin_vertex>', VERT_POSISI).replace('#include <project_vertex>', VERT_AKHIR);
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG_KEPALA)
      .replace('#include <map_fragment>', FRAG_WARNA).replace('#include <roughnessmap_fragment>', FRAG_KASAR)
      .replace('#include <normal_fragment_maps>', FRAG_NORMAL).replace('#include <aomap_fragment>', FRAG_AO)
      .replace('#include <opaque_fragment>', FRAG_AKHIR).replace('#include <tonemapping_fragment>', FRAG_KABUT);
    if (daun) f = f.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));
    if (depan) f = depan(f, s);
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => JSON.stringify(m.defines) + (depan ? depan.toString().length : '');
  return m;
}

export async function buatBahan({ renderer, ringan, muatTekstur }) {
  const data = await fetch(alamat('material.json')).then(r => r.json());
  const aniso = Math.min(ringan ? 4 : 8, renderer.capabilities.getMaxAnisotropy()), tek = {};
  const ambil = async (n, warna) => {
    const k = n; if (tek[k]) return tek[k];
    return tek[k] = muatTekstur(`tekstur/${n}.webp`).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (warna) t.colorSpace = THREE.SRGBColorSpace; return t; });
  };
  U.uNoise.value = await ambil('noise-w', false);
  const nama = new Set(Object.values(data).map(d => d.tekstur).filter(Boolean)), siap = {};
  await Promise.all([...nama].map(async n => { const [w, k] = await Promise.all([ambil(n + '-w', true), ambil(n + '-n', false)]); siap[n] = { w, k }; }));
  const kulkas = new Map();
  function bahan(n, petaCahaya = null, varian = '') {
    const kunci = n + '|' + (petaCahaya?.uuid || '') + '|' + varian; if (kulkas.has(kunci)) return kulkas.get(kunci);
    const d = data[n] || { warna: [.7, .7, .7], kasar: .8, logam: 0, ukuran: [1, 1], normal: 1 }, t = d.tekstur && siap[d.tekstur];
    const m = new THREE.MeshStandardMaterial({ name: n, color: new THREE.Color().setRGB(...d.warna, THREE.SRGBColorSpace), roughness: d.kasar, metalness: d.logam });
    if (t) { m.map = t.w.clone(); m.map.repeat.set(1 / d.ukuran[0], 1 / d.ukuran[1]); m.map.needsUpdate = true; }
    if (n === 'kaca') { m.envMapIntensity = 1.6; m.roughness = .05; }
    if (n === 'lampu') { m.emissive.set(0xffe3b8); m.emissiveIntensity = .9; }
    if (d.alfa) { m.transparent = true; m.opacity = d.alfa; m.depthWrite = false; }
    if (n === 'cat_mobil') { m.envMapIntensity = 1.2; }
    if (n === 'daun') m.side = THREE.DoubleSide; // helai tanaman hias hanya satu lapis
    pasang(m, { dalam: varian === 'titik' ? 'titik' : varian === 'dalam', petaCahaya, teksturN: t?.k, kuatN: d.normal ?? 1, variasi: ['kaca', 'cat_mobil', 'krom', 'lampu'].includes(n) ? 0 : n.startsWith('cat') ? .35 : 1 });
    if (varian.startsWith('bedah')) m.defines.SOROT = 1; // lapisan yang dipilih tetap menyala di blueprint
    kulkas.set(kunci, m); return m;
  }
  return { bahan, siap, data, semua: () => [...kulkas.values()] };
}
