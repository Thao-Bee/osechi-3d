const W=process.env.OSECHI;
// bundles only the parts of three.js the site uses -> vendor/three.min.js
import {build} from 'esbuild';import fs from 'fs';const s=['looks','world'].map(f=>fs.readFileSync(`${W}/site/js/${f}.js`,'utf8')).join('');const n=[...new Set([...s.matchAll(/THREE\.(\w+)/g)].map(m=>m[1]))].sort();
fs.writeFileSync('entry.js',`export {${n.join(',')}} from 'three';export {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';export {OrbitControls} from 'three/addons/controls/OrbitControls.js';export {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';`);
await build({entryPoints:['entry.js'],bundle:true,minify:true,format:'esm',legalComments:'none',banner:{js:'/* three.js r188, MIT licence, see LICENSE-three.txt. Includes GLTFLoader, OrbitControls and meshoptimizer (MIT). */'},outfile:W+'/site/vendor/three.min.js'});
