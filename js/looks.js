// Studio reflections and food materials. The soft light itself was path traced and is stored in the models.
import * as THREE from 'three';
import { RIG } from './rig.js';

// film-like curve: colours stay rich, only the brightest parts roll off
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',
  'vec3 CustomToneMapping(vec3 color){color*=toneMappingExposure;vec3 s=vec3(.62),r=vec3(.38);return mix(color,s+r*(1.-exp(-(color-s)/r)),step(s,color));}');

export const shared = { uBox: { value: 1 }, uSat: { value: 1.16 }, };

// The same light tent the models were lit in, here only for the reflections.
export function makeStudio(renderer) {
  const s = new THREE.Scene(), v = a => new THREE.Vector3(...a);
  s.add(new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, uniforms: { a: { value: v(RIG.sky.low) }, b: { value: v(RIG.sky.mid) }, c: { value: v(RIG.sky.high) } },
    vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p;uniform vec3 a,b,c;void main(){float t=p.y*.5+.5;gl_FragColor=vec4(t<.54?mix(a,b,clamp((t-.25)/.29,0.,1.)):mix(b,c,clamp((t-.54)/.43,0.,1.)),1.);}'
  })));
  for (const [x, y, z, w, h, i, c] of RIG.panels) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  }
  const g = new THREE.PMREMGenerator(renderer), rt = g.fromScene(s, .008, .1, 200); g.dispose(); return rt.texture;
}

// name -> surface. coat: wet film, rough: its roughness, normal: strength of the fine relief
const LOOK = {
  kuromame: { coat: .9, rough: .06, normal: .8 }, kazunoko: { coat: .8, rough: .14 }, tazukuri: { coat: .8, rough: .14, normal: 1.1 }, datemaki: { coat: .16, rough: .34 },
  kamaboko: { coat: .3, rough: .26, normal: .9 }, kinton: { coat: .85, rough: .11 }, konbumaki: { coat: .8, rough: .15 }, ebi: { coat: .75, rough: .15 }, buri: { coat: 1, rough: .1 },
  namasu: { coat: .6, rough: .16, normal: .8, gain: 1.7 }, renkon: { coat: .7, rough: .13 }, satoimo: { coat: .8, rough: .12 }, kuwai: { coat: .7, rough: .15 }, ninjin: { coat: .75, rough: .13 }, shiitake: { coat: .8, rough: .16 }
};
// parts without pictures
const PART = {
  goldcup: { gain: 1.25, metalness: .6, roughness: .4 }, goldpaper: { metalness: .6, roughness: .42 }, gold: { metalness: 1, roughness: .24, side: THREE.DoubleSide }, rim: { metalness: 1, roughness: .2 },
  flake: { roughness: .6, side: THREE.DoubleSide }, sesame: { roughness: .42 }, zest: { roughness: .4 }, whisker: { roughness: .35 },
  leaf: { roughness: .5, side: THREE.DoubleSide, coat: .18, rough: .34 }, berry: { roughness: .2, coat: 1, rough: .08 }, roe: { roughness: .1, coat: 1, rough: .03 },
  mochi: { roughness: .5, coat: .15, rough: .4 }, twig: { roughness: .8 }, kumquat: { roughness: .3, coat: .7, rough: .16 }, ginkgo: { roughness: .3, coat: .7, rough: .14 }, fu: { roughness: .6 }, gobo: { roughness: .3, coat: .7, rough: .18 },
  lid: { roughness: .16, coat: .7, rough: .04, env: .42 }, inner: { roughness: .3, coat: .4, rough: .1 }, lacquer: { roughness: .2, coat: .5, rough: .035, spec: .3, env: .24 }
};

// gold picture on the lid
export const lidMaps = {};
export async function loadLid(base = '') {
  const L = new THREE.TextureLoader(), [c, r] = await Promise.all([L.loadAsync(base + 'assets/lid.webp'), L.loadAsync(base + 'assets/lid_mr.webp')]);
  c.colorSpace = THREE.SRGBColorSpace; for (const t of [c, r]) { t.flipY = false; t.anisotropy = 8; }
  Object.assign(lidMaps, { map: c, roughnessMap: r, metalnessMap: r });
}

// soft shade on the table, path traced with the rest
export const shadeMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: 1 } },
  vertexShader: 'attribute vec4 _la;varying float a;void main(){a=_la.a;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: 'varying float a;uniform float k;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){gl_FragColor=vec4(.10,.035,.02,clamp(a*.82*k+(h(gl_FragCoord.xy)-.5)/160.,0.,1.)*step(.002,a));}' });

export function food(mat, name) {
  if (mat.name === 'shade') return shadeMat();
  const part = PART[mat.name], L = part || LOOK[name] || {};
  const m = new THREE.MeshPhysicalMaterial(part
    ? { metalness: L.metalness ?? 0, roughness: L.roughness, vertexColors: true, side: L.side ?? THREE.FrontSide }
    : { map: mat.map, normalMap: mat.normalMap, roughnessMap: mat.roughnessMap, roughness: 1, metalness: 0 });
  if (!part) { m.normalScale.setScalar(L.normal ?? 1); for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 4; }
  if (L.spec) m.specularIntensity = L.spec;
  m.clearcoat = L.coat ?? 0; m.clearcoatRoughness = L.rough ?? 0; m.name = mat.name;
  if (mat.name === 'lid') { m.vertexColors = false; Object.assign(m, lidMaps, { roughness: 1, metalness: 1 }); }
  bakedLight(m, L.gain, L.env); return m;
}

// Uses the stored light (alone / in the box) for the body of the food and adds live, moving reflections on top.
export function bakedLight(m, gain = 1, env = 1) {
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, shared, { uGain: { value: gain }, uEnv: { value: env } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _la;attribute vec4 _lb;uniform float uBox;varying vec4 vL;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n{vec4 l=mix(_la,_lb,uBox);vL=vec4(l.rgb*l.rgb*3.,l.a);}');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vL;uniform float uSat,uGain,uEnv;')
      .replace('#include <roughnessmap_fragment>', 'diffuseColor.rgb=max(mix(vec3(dot(diffuseColor.rgb,vec3(.2126,.7152,.0722))),diffuseColor.rgb,uSat),0.);\n#include <roughnessmap_fragment>')
      .replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
#if NUM_DIR_LIGHTS > 0
  reflectedLight.directDiffuse=vec3(0.);reflectedLight.directSpecular=vec3(0.);
  #ifdef USE_CLEARCOAT
  clearcoatSpecularDirect=vec3(0.);
  #endif
#endif`)
      .replace('#include <aomap_fragment>', `{
  const vec3 W=vec3(.2126,.7152,.0722);float a=vL.a;
  #ifdef USE_NORMALMAP
  float k=clamp(dot(getIBLIrradiance(normal),W)/max(dot(getIBLIrradiance(nonPerturbedNormal),W),1e-3),.25,2.2);
  #else
  float k=1.;
  #endif
  vec3 base=diffuseColor.rgb*(1.-metalness*.75);
  reflectedLight.indirectDiffuse=base*vL.rgb*k*uGain*mix(.42,1.08,smoothstep(.06,.62,a));
  float dv=saturate(dot(normal,geometryViewDir)),so=saturate(pow(dv+a,exp2(-16.*material.roughness-1.))-1.+a);
  so*=smoothstep(.02,.6,a)*clamp(dot(vL.rgb,W)*1.6,.0,1.15)*uEnv;
  reflectedLight.indirectSpecular*=so;
  #ifdef USE_CLEARCOAT
  clearcoatSpecularIndirect*=so;
  #endif
}`).replace('#include <lights_physical_fragment>', 'float metalness=metalnessFactor;\n#include <lights_physical_fragment>');
  };
  m.customProgramCacheKey = () => 'osechi2'; return m;
}
