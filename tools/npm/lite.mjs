// full models -> models/*.glb (same meshes, lighter maps) and models/lite/*.glb (phones: fewer triangles, small maps)
const W=process.env.OSECHI;
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dedup,prune,meshopt,dequantize,weld} from '@gltf-transform/functions';import {MeshoptEncoder,MeshoptDecoder,MeshoptSimplifier as MS} from 'meshoptimizer';import fs from 'fs';
const W=W,SRC=W+'/out/full',SITE=W+'/site/models',only=process.argv.slice(2);await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready,MS.ready]);fs.mkdirSync(SITE+'/lite',{recursive:true});
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
// share of the triangles a phone gets; thin, many-pieced food keeps more
const KEEP={tazukuri:.34,ebi:.32,namasu:.42,ninjin:.2,renkon:.26,kinusaya:.4,sara:.85,lid:.35};const sum=[0,0,0];
const maps=(d,name,tag)=>{for(const m of d.getRoot().listMaterials()){for(const [k,t] of [['c',m.getBaseColorTexture()],['r',m.getMetallicRoughnessTexture()],['n',m.getNormalTexture()]])if(t)t.setImage(new Uint8Array(fs.readFileSync(`${W}/out/maps/${name}-${k}-${tag}.webp`))).setMimeType('image/webp')}};
const col=(a,n)=>{const o=new Float32Array(a.getCount()*n),e=[];for(let i=0;i<a.getCount();i++){a.getElement(i,e);for(let c=0;c<n;c++)o[i*n+c]=e[c]}return o};
function fewer(d,name){for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){const shade=p.getMaterial()?.getName()==='shade',box=/^(lacquer|rim|inner|goldpaper)$/.test(p.getMaterial()?.getName()||'');const P=p.getAttribute('POSITION'),pos=col(P,3),N=pos.length/3,A=[],w=[];
  const add=(s,n,k)=>{const a=p.getAttribute(s);if(a){A.push([col(a,a.getElementSize()),a.getElementSize(),n]);for(let i=0;i<n;i++)w.push(k)}};if(shade){const a=p.getAttribute('_LA')||p.getAttribute('_la');const c=col(a,4),o=new Float32Array(N);for(let i=0;i<N;i++)o[i]=c[i*4+3];A.push([o,1,1]);w.push(3)}else{add('NORMAL',3,.35);add('TEXCOORD_0',2,.5);add('_LA',4,.5);add('_LB',3,.5)}
  // points buried between two pieces are black in the box; with fewer triangles that black would spread, so it is taken from the lit points around
  const LA=p.getAttribute('_LA'),LB=p.getAttribute('_LB');if(!shade&&LA&&LB){const a=col(LA,LA.getElementSize()),b=col(LB,LB.getElementSize()),sa=LA.getElementSize(),sb=LB.getElementSize(),I=p.getIndices().getArray(),q=new Float32Array(N);const lum=(v,i,s)=>.2126*v[i*s]**2+.7152*v[i*s+1]**2+.0722*v[i*s+2]**2;for(let i=0;i<N;i++)q[i]=lum(b,i,sb)/Math.max(lum(a,i,sa),4e-4);
   for(let k=0;k<4;k++){const S_=new Float32Array(N*3),c=new Uint16Array(N);for(let t=0;t<I.length;t+=3)for(let e=0;e<3;e++){const u=I[t+e],v=I[t+(e+1)%3];for(const[x,y]of[[u,v],[v,u]])if(q[x]<.22&&q[y]>=.22){for(let g=0;g<3;g++)S_[x*3+g]+=b[y*sb+g];c[x]++}}for(let i=0;i<N;i++)if(c[i]){for(let g=0;g<3;g++)b[i*sb+g]=S_[i*3+g]/c[i];q[i]=.3}}
   const e=[];for(let i=0;i<N;i++){LB.getElement(i,e);for(let g=0;g<3;g++)e[g]=b[i*sb+g];LB.setElement(i,e)}}
  const S=w.length,at=new Float32Array(N*S);let off=0;for(const[a,st,n]of A){for(let i=0;i<N;i++)for(let c=0;c<n;c++)at[i*S+off+c]=a[i*st+c];off+=n}
  if(shade){ // an even grid: every second line is left out
   const u=c=>[...new Set(Array.from({length:N},(_,i)=>Math.round(pos[i*3+c]*2e3)))].sort((a,b)=>a-b),X=u(0),Z=u(2),at2=new Map();for(let i=0;i<N;i++)at2.set(Math.round(pos[i*3]*2e3)+','+Math.round(pos[i*3+2]*2e3),i);if(X.length*Z.length!==N)throw Error(name+' shade is no grid '+X.length+' '+Z.length+' '+N);
   const pick=a=>a.filter((_,i)=>i%2===0||i===a.length-1),x=pick(X),z=pick(Z),r=[];for(let i=0;i+1<x.length;i++)for(let k=0;k+1<z.length;k++){const q=(a,b)=>at2.get(a+','+b),a=q(x[i],z[k]),b=q(x[i],z[k+1]),c=q(x[i+1],z[k+1]),d_=q(x[i+1],z[k]);r.push(a,b,c,a,c,d_)}
   p.setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(r)).setBuffer(d.getRoot().listBuffers()[0]));sum[2]+=r.length/3;log.push('shade '+r.length/3);continue}
  const ix=new Uint32Array(p.getIndices().getArray()),keep=shade?.07:box?.45:KEEP[name]??.25,target=Math.floor(ix.length*keep/3)*3;const [r,err]=MS.simplifyWithAttributes(ix,pos,3,at,S,w,null,target,shade?.05:.02,[]);
  p.setIndices(d.createAccessor().setType('SCALAR').setArray(r).setBuffer(d.getRoot().listBuffers()[0]));sum[2]+=r.length/3;log.push(`${p.getMaterial()?.getName()} ${ix.length/3}>${r.length/3} e${err.toFixed(4)}`)}}
let log=[];
for(const f of fs.readdirSync(SRC).filter(f=>f.endsWith('.glb')&&(!only.length||only.includes(f.slice(0,-4))))){const name=f.slice(0,-4);log=[];
 let d=await io.read(`${SRC}/${f}`);maps(d,name,'base');const o={encoder:MeshoptEncoder,level:'high',quantizePosition:13,quantizeNormal:8,quantizeTexcoord:12,quantizeColor:8};await d.transform(prune({keepAttributes:true}),meshopt(o));await io.write(`${SITE}/${f}`,d);
 d=await io.read(`${SRC}/${f}`);maps(d,name,'lite');fewer(d,name);await d.transform(prune({keepAttributes:true}),meshopt(o));await io.write(`${SITE}/lite/${f}`,d);
 const a=fs.statSync(`${SITE}/${f}`).size,b=fs.statSync(`${SITE}/lite/${f}`).size;sum[0]+=a;sum[1]+=b;console.log(name,a>>10,b>>10,log.join(' | '))}
console.log('desktop',(sum[0]/1e6).toFixed(1),'MB, phone',(sum[1]/1e6).toFixed(1),'MB,',sum[2],'triangles');
