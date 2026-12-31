// Studio lighting and food materials.
import * as THREE from 'three';

export const shared = { uBox: { value: 1 }, uBounce: { value: new THREE.Color(0xffffff) }, uBounceK: { value: .22 }, uSat: { value: 1.16 } };

// A photographer's light tent built from glowing panels, baked once into a reflection map.
export function makeStudio(renderer) {
  const s = new THREE.Scene();
  const panel = (x, y, z, w, h, i, c = 0xffffff) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide,
    vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p;void main(){float y=p.y;vec3 c=mix(vec3(.26,.25,.24),vec3(.44,.46,.50),smoothstep(-.1,.9,y));c=mix(vec3(.16,.15,.145),c,smoothstep(-.5,.08,y));gl_FragColor=vec4(c,1.);}'
  })));
  panel(-9, 15, -9, 13, 9, 10., 0xfffaf2);     // big window, back left
  panel(15, 9, 3, 5, 12, 4.6, 0xf2f6ff);       // tall strip, right
  panel(-15, 5, 8, 4, 9, 2.4, 0xfff1df);       // warm strip, left front
  panel(3, 18, 10, 9, 4, 3.2);                 // overhead front
  panel(0, 3, 22, 16, 5, .9);                  // front fill
  const g = new THREE.PMREMGenerator(renderer), rt = g.fromScene(s, .015, .1, 100); g.dispose(); return rt.texture;
}

// name -> look. sss: light that passes through the food, tint: its colour.
const LOOK = {
  kuromame: { clearcoat: .8, clearcoatRoughness: .08, sss: 0, normal: .8, ior: 1.5 },
  kazunoko: { clearcoat: .7, clearcoatRoughness: .16, sss: .8, tint: 0xffc840, normal: 1.0 },
  tazukuri: { clearcoat: .75, clearcoatRoughness: .16, sss: .05, tint: 0xd08030, normal: 1.1 },
  datemaki: { clearcoat: .18, clearcoatRoughness: .35, sss: .38, tint: 0xffc04a, normal: 1.0 },
  kamaboko: { clearcoat: .35, clearcoatRoughness: .28, sss: .5, tint: 0xffe4d8, normal: .9 },
  kinton: { clearcoat: .7, clearcoatRoughness: .14, sss: .5, tint: 0xffc428, normal: 1.0 },
  konbumaki: { clearcoat: .7, clearcoatRoughness: .18, sss: .04, tint: 0x90a030, normal: 1.0 },
  ebi: { clearcoat: .75, clearcoatRoughness: .16, sss: .32, tint: 0xff7a3c, normal: 1.0 },
  buri: { clearcoat: 1, clearcoatRoughness: .1, sss: .22, tint: 0xff9a3c, normal: 1.0 },
  namasu: { clearcoat: .8, clearcoatRoughness: .12, sss: .6, tint: 0xffe8d0, normal: .8 },
  renkon: { clearcoat: .65, clearcoatRoughness: .15, sss: .55, tint: 0xffdca8, normal: 1.0 },
  satoimo: { clearcoat: .7, clearcoatRoughness: .16, sss: .6, tint: 0xf5dcc0, normal: 1.0 },
  kuwai: { clearcoat: .6, clearcoatRoughness: .18, sss: .38, tint: 0xffdf80, normal: 1.0 },
  ninjin: { clearcoat: .6, clearcoatRoughness: .16, sss: .22, tint: 0xff8a20, normal: 1.0 },
  shiitake: { clearcoat: .6, clearcoatRoughness: .2, sss: .06, tint: 0xa06030, normal: 1.0 }
};
// plain (untextured) parts
const PART = {
  porcelain: { color: 0xfdfcfa, roughness: .16, clearcoat: 1, clearcoatRoughness: .04 },
  celadon: { color: 0x1c7d6b, roughness: .2, clearcoat: 1, clearcoatRoughness: .05 },
  gold: { color: 0xffc552, metalness: 1, roughness: .26, side: THREE.DoubleSide },
  flake: { vertexColors: true, roughness: .6, side: THREE.DoubleSide, sss: .5, tint: 0xffb090 },
  sesame: { vertexColors: true, roughness: .42, sss: .2, tint: 0xffe0a0 },
  leaf: { vertexColors: true, roughness: .38, side: THREE.DoubleSide, clearcoat: .35, clearcoatRoughness: .3, sss: .35, tint: 0x9ad24a },
  berry: { vertexColors: true, roughness: .2, clearcoat: 1, clearcoatRoughness: .08, sss: .1, tint: 0xff3020 },
  whisker: { vertexColors: true, roughness: .35, sss: .15, tint: 0xff6a30 },
  zest: { vertexColors: true, roughness: .4, sss: .4, tint: 0xffd020 },
  rim: { color: 0xf0b24a, metalness: 1, roughness: .22 },
  lid: { color: 0xffffff, roughness: .16, clearcoat: 1, clearcoatRoughness: .04 },
  inner: { vertexColors: true, roughness: .3, clearcoat: .35, clearcoatRoughness: .12, specularIntensity: .6 },
  lacquer: { vertexColors: true, roughness: .17, clearcoat: 1, clearcoatRoughness: .05 }
};

// gold picture on the lid
export const lidMaps = {};
export async function loadLid(base = '') {
  const L = new THREE.TextureLoader(), [c, r] = await Promise.all([L.loadAsync(base + 'assets/lid.webp'), L.loadAsync(base + 'assets/lid_mr.webp')]);
  c.colorSpace = THREE.SRGBColorSpace; for (const t of [c, r]) { t.flipY = false; t.anisotropy = 8; }
  Object.assign(lidMaps, { map: c, roughnessMap: r, metalnessMap: r });
}

export function food(mat, name) {
  const part = PART[mat.name], L = part || LOOK[name] || {};
  const m = new THREE.MeshPhysicalMaterial(part
    ? { color: L.color ?? 0xffffff, metalness: L.metalness ?? 0, roughness: L.roughness, vertexColors: !!L.vertexColors, side: L.side ?? THREE.FrontSide }
    : { map: mat.map, normalMap: mat.normalMap, roughnessMap: mat.roughnessMap, roughness: 1, metalness: 0 });
  if (!part) { m.normalScale.setScalar(L.normal ?? 1); for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 4; }
  if (L.ior) m.ior = L.ior;
  if (L.specularIntensity) m.specularIntensity = L.specularIntensity;
  if (!part && L.color) m.color.set(L.color);
  m.clearcoat = L.clearcoat ?? 0; m.clearcoatRoughness = L.clearcoatRoughness ?? 0; m.name = mat.name;
  if (mat.name === 'lid') Object.assign(m, lidMaps, { roughness: 1, metalness: 1 });
  occlude(m, L.sss ?? 0, L.tint ?? 0xffffff); return m;
}

// Adds baked occlusion (alone / in the box), light bounced from the coloured floor, and soft light through the food.
export function occlude(m, sss = 0, tint = 0xffffff) {
  const u = { uSss: { value: sss }, uTint: { value: new THREE.Color(tint) } };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, shared, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _ao;varying vec2 vAo;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAo=_ao.xy;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec2 vAo;uniform float uBox,uBounceK,uSss,uSat;uniform vec3 uBounce,uTint;
vec3 multiBounce(float a,vec3 c){vec3 x=2.0404*c-.3324,y=-4.7951*c+.6417,z=2.7552*c+.6903;return max(vec3(a),((a*x+y)*a+z)*a);}`)
      .replace('#include <roughnessmap_fragment>', `diffuseColor.rgb=max(mix(vec3(dot(diffuseColor.rgb,vec3(.2126,.7152,.0722))),diffuseColor.rgb,uSat),0.);
#include <roughnessmap_fragment>`)
      .replace('#include <aomap_fragment>', `
{ float ao=pow(mix(vAo.x,vAo.y,uBox),1.-.55*min(uSss,1.)); vec3 mb=multiBounce(ao,diffuseColor.rgb);
  vec3 wn=inverseTransformDirection(normal,viewMatrix);
  reflectedLight.indirectDiffuse+=diffuseColor.rgb*uBounce*uBounceK*clamp(.45-.55*wn.y,0.,1.)*(1.-.6*uBox);
  if(uSss>0.){ vec3 back=getIBLIrradiance(-normal)*.5+getIBLIrradiance(normal)*.5;
    reflectedLight.indirectDiffuse+=diffuseColor.rgb*uTint*back*RECIPROCAL_PI*uSss*.30;
    float fr=pow(1.-saturate(dot(normal,geometryViewDir)),2.5); reflectedLight.indirectDiffuse+=uTint*diffuseColor.rgb*fr*uSss*.16; mb=mix(mb,sqrt(mb),uSss*.5); }
  reflectedLight.indirectDiffuse*=mb;
  float dv=saturate(dot(normal,geometryViewDir)),so=saturate(pow(dv+ao,exp2(-16.*material.roughness-1.))-1.+ao);
  so*=smoothstep(.0,.55,ao); reflectedLight.indirectSpecular*=so;
  #ifdef USE_CLEARCOAT
  clearcoatSpecularIndirect*=so;
  #endif
}`);
  };
  m.customProgramCacheKey = () => 'osechi' + (sss > 0 ? 1 : 0);
  return m;
}
