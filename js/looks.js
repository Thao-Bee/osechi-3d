// Studio reflections and food materials. The soft light itself was path traced and is stored in the models.
import * as THREE from 'three';
import { RIG } from './rig.js';
import { small } from './level.js';

// film-like curve: colours stay rich, only the brightest parts roll off
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',
  'vec3 CustomToneMapping(vec3 color){vec3 c=AgXToneMapping(color);c=pow(c,vec3(1.5))*1.30;return clamp(mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.17),0.,1.);}');

// uHole: middle and half size of the place a dish has just left, uOut: how far it is out
export const shared = { uBox: { value: 1 }, uSat: { value: 1 }, uHole: { value: new THREE.Vector4(0, 0, 1, 1) }, uHole2: { value: new THREE.Vector4(0, 0, 1, 1) }, uOut: { value: new THREE.Vector2() } };
// the plate: flat part, edge, rise of the edge, height of the flat part (the same numbers shape the model, tools/models/v3/sara.py)
export const PLATE = { flat: 6, edge: 9, rise: 1.25, well: .62 };
const PROF = `float prof(vec2 q){float t=clamp((length(q)-${PLATE.flat.toFixed(1)})/${(PLATE.edge - PLATE.flat).toFixed(1)},0.,1.);return ${PLATE.rise}*t*t*(1.6-.6*t);}`;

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
  const g = new THREE.PMREMGenerator(renderer), rt = g.fromScene(s, .008, .1, 200); g.dispose(); s.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); return rt.texture;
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

/* ----- pictures: decoded one at a time, handed to the graphics card, then let go ----- */
// through an <img>, since some hosts don't let a page fetch blob: addresses
export const bitmap = (url, turn = 'none') => new Promise((done, fail) => { const i = new Image(); i.onload = () => createImageBitmap(i, { imageOrientation: turn, premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).catch(() => createImageBitmap(i)).then(b => { i.onload = i.onerror = null; i.removeAttribute('src'); done(b); }, () => done(i)); i.onerror = fail; i.src = url; });
let card = null; export const useCard = r => { card = r; };
export const upload = t => { if (!t?.image || t.userData.up) return; t.userData.up = true; card.initTexture(t); t.image.close?.(); };
// takes the place of another picture of the same kind
export const picture = async (url, like, turn) => { const t = new THREE.Texture(await bitmap(url, turn)); t.flipY = false; if (like) { for (const k of ['colorSpace', 'wrapS', 'wrapT', 'anisotropy', 'magFilter', 'minFilter', 'channel']) t[k] = like[k]; } t.needsUpdate = true; return t; };

// gold picture on the lid
export const lidMaps = {};
export async function loadLid(base = '') {
  const k = small ? 's/' : '', c = await picture(base + `assets/${k}lid.webp`), r = await picture(base + `assets/${k}lid_mr.webp`);
  c.colorSpace = THREE.SRGBColorSpace; for (const t of [c, r]) { t.anisotropy = 8; upload(t); }
  Object.assign(lidMaps, { map: c, roughnessMap: r, metalnessMap: r });
}

// soft shade on the table, path traced with the rest
export const shadeMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: 1 }, uP: { value: new THREE.Vector3() }, uG: { value: new THREE.Vector4(0, 0, 0, 1) } },
  // uP: middle of the plate under it, and how far it lies on the plate: then it follows the plate and ends at its edge
  vertexShader: `attribute vec4 _la;varying float a;uniform vec3 uP;uniform vec4 uG;${PROF}void main(){a=_la.a;vec3 p=position;vec2 q=p.xz*uG.w+uG.xz-uP.xy;p.y+=uP.z*(prof(q)+.03)/uG.w;a*=1.-step(.001,uP.z)*smoothstep(${(PLATE.edge - .55).toFixed(2)},${(PLATE.edge - .06).toFixed(2)},length(q));gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
  fragmentShader: 'varying float a;uniform float k;uniform vec3 uP;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){gl_FragColor=vec4(mix(vec3(.035,.03,.028),vec3(.085,.062,.045),uP.z),clamp((1.-pow(1.-a,1.35))*mix(.76,.66,uP.z)*k+(h(gl_FragCoord.xy)-.5)/160.,0.,1.)*step(.002,a));}' });

// boards of pale cypress: every board shows another part of the same long picture; light falls from the window at the back left
export async function table(base = '') {
  const t = await picture(base + `assets/${small ? 's/' : ''}wood.webp`, null, 'flipY'); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; upload(t);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(420, 420), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { map: { value: t }, far: { value: new THREE.Vector2(70, 170) } },
    vertexShader: 'varying vec2 p;void main(){p=vec2(position.x,-position.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 p;uniform sampler2D map;uniform vec2 far;
float h(float n){return fract(sin(n*91.7)*4375.85);}
float h2(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}
void main(){
  vec2 q=vec2(.985*p.x+.174*p.y,-.174*p.x+.985*p.y)+vec2(0.,3.5);const float W=15.;float b=floor(q.y/W),v=q.y-b*W;
  vec2 uv=vec2((q.x+h(b+3.)*190.)/50.,(v+h(b+11.)*24.)/25.);
  vec3 c=textureGrad(map,uv,dFdx(q)/vec2(50.,25.),dFdy(q)/vec2(50.,25.)).rgb*(.965+.07*h(b+7.));
  float e=min(v,W-v),w=max(fwidth(q.y),.02);c*=1.-.55*(1.-smoothstep(.018,.018+w*1.3,e))*min(1.,.05/w);c*=1.+.05*smoothstep(.22,.07,v)*step(.05,v);
  float l=dot(p,vec2(-.55,-.83));c*=mix(1.0,1.16,smoothstep(-55.,60.,l));c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.86);
  float r=length(p);gl_FragColor=vec4(c+(h2(gl_FragCoord.xy)-.5)/200.,1.-smoothstep(far.x,far.y,r));
}` }));
  m.rotation.x = -Math.PI / 2; m.position.y = -.03; m.renderOrder = -2; m.raycast = () => {}; return m;
}

// how a dish gives way: one smooth field for all its pieces, so nothing can slide through anything else
export const softness = () => ({ uS: { value: new THREE.Vector4(0, 0, 0, 0) }, uW: { value: 0 }, uG: { value: new THREE.Vector4(0, 0, 0, 1) }, uD: { value: new THREE.Vector4(0, 0, 5, 3) }, uGlow: { value: 0 }, uBox: { value: 1 }, uP: { value: new THREE.Vector3() } });
const FIELD = `
#ifdef SOFT
{vec3 p=transformed*uG.w+uG.xyz;vec2 c=p.xz-uD.xy,r=c/uD.z;float h=clamp(p.y/uD.w,0.,1.5),t=uW*(1.-smoothstep(.45,.86,max(abs(r.x),abs(r.y))));
c=mat2(cos(t),sin(t),-sin(t),cos(t))*c;p.xz=uD.xy+c*(1.+uS.x*.5*(1.-.5*h))+uS.yz*h*h;p.y=p.y*(1.-uS.x)-uS.w*dot(r,r)+uP.z*prof(p.xz-uP.xy);transformed=(p-uG.xyz)/uG.w;}
#endif`;

export function food(mat, name) {
  if (mat.name === 'shade') return shadeMat();
  const part = PART[mat.name], photo = !part && !!mat.map && mat.name !== 'lid'; let L = part || LOOK[name] || {};
  const m = new THREE.MeshPhysicalMaterial(part
    ? { metalness: L.metalness ?? 0, roughness: L.roughness, vertexColors: true, side: L.side ?? THREE.FrontSide }
    : { map: mat.map, normalMap: mat.normalMap, roughnessMap: mat.roughnessMap, roughness: 1, metalness: 0 });
  if (!part) { m.normalScale.setScalar(L.normal ?? 1); for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 4; }
  if (L.spec) m.specularIntensity = L.spec;
  if (photo) { L = { env: mat.name === 'garnish' ? .42 : 1 }; m.ior = 1.42; }
  m.clearcoat = L.coat ?? 0; m.clearcoatRoughness = L.rough ?? 0; m.name = mat.name;
  if (mat.name === 'lid') { m.vertexColors = false; Object.assign(m, lidMaps, { roughness: 1, metalness: 1 }); }
  bakedLight(m, L.gain, L.env, photo); return m;
}

// Uses the stored light (alone / in the box) for the body of the food and adds live, moving reflections on top.
export function bakedLight(m, gain = 1, env = 1, photo = false) {
  if (photo) m.defines = { ...m.defines, PHOTO: '' };
  if (m.name === 'garnish') m.defines.GARNISH = '';
  if (photo && m.name !== 'garnish') { m.defines.SOFT = ''; m.userData.soft = softness(); }
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, shared, { uGain: { value: gain }, uEnv: { value: env } }, m.userData.soft || {});
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _la;attribute vec4 _lb;uniform float uBox;uniform vec2 uOut;uniform vec4 uHole,uHole2;varying vec4 vL;varying vec3 vQ;\n#ifdef SOFT\nuniform vec4 uS,uG,uD;uniform float uW;uniform vec3 uP;\n' + PROF + '\n#else\nfloat out_(vec2 p,vec4 h,float o){vec2 d=max(abs(p-h.xy)-h.zw,vec2(0.));return o*(1.-smoothstep(.0,1.6,length(d)));}\n#endif')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n{float ub=uBox;\n#ifndef SOFT\nvec2 hp=(modelMatrix*vec4(position,1.)).xz;float ho=max(out_(hp,uHole,uOut.x),out_(hp,uHole2,uOut.y));ub*=1.-ho;\n#endif\nvec4 l=mix(_la,_lb,ub);vL=vec4(l.rgb*l.rgb*3.,l.a);vec3 q=clamp(_lb.rgb*_lb.rgb/max(_la.rgb*_la.rgb,vec3(4e-4)),0.,1.6);vQ=mix(vec3(1.),q,uBox);\n#ifdef GARNISH\nvQ=mix(clamp(_lb.rgb*_lb.rgb/max(_la.rgb*_la.rgb,vec3(4e-4)),0.,1.15),vec3(1.),ho);\n#endif\n}' + FIELD);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vL;varying vec3 vQ;uniform float uSat,uGain,uEnv;\n#ifdef SOFT\nuniform float uGlow;\n#endif')
      .replace('#include <opaque_fragment>', '#ifdef SOFT\n{float f=1.-saturate(dot(normal,normalize(vViewPosition)));outgoingLight+=uGlow*(outgoingLight*.36+vec3(1.,.70,.34)*(.045+.80*f*f*f));}\n#endif\n#include <opaque_fragment>')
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
  #ifdef PHOTO
  reflectedLight.indirectDiffuse=diffuseColor.rgb*1.25*vQ;
  #endif
  float dv=saturate(dot(normal,geometryViewDir)),so=saturate(pow(dv+a,exp2(-16.*material.roughness-1.))-1.+a);
  #ifdef PHOTO
  so*=smoothstep(.0,.5,a)*mix(.35,1.,smoothstep(.02,.35,dot(vL.rgb,W)))*uEnv;
  #else
  so*=smoothstep(.02,.6,a)*clamp(dot(vL.rgb,W)*1.6,.0,1.15)*uEnv;
  #endif
  reflectedLight.indirectSpecular*=so;
  #ifdef USE_CLEARCOAT
  clearcoatSpecularIndirect*=so;
  #endif
}`).replace('#include <lights_physical_fragment>', 'float metalness=metalnessFactor;\n#include <lights_physical_fragment>');
  };
  m.customProgramCacheKey = () => 'osechi5' + photo + !!m.userData.soft + (m.name === 'garnish'); return m;
}
