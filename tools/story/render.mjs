const W=process.env.OSECHI;
import {open} from '../shot/serve.mjs';import {defs} from './kit.mjs';import fs from 'fs';
const all={};for(const f of ['s1','s2','s3','s4'])if(fs.existsSync(`./${f}.mjs`))Object.assign(all,await import(`./${f}.mjs`));
const want=process.argv[2]&&process.argv[2]!=='all'?process.argv[2].split(','):Object.keys(all);fs.mkdirSync('/tmp/art',{recursive:true});
const S=await open(W);const W=960,Hh=832;const c=await S.b.newContext({viewport:{width:W,height:Hh}});const pg=await c.newPage();const meta={};
for(const id of want){const s=all[id]();meta[id]={bg:s.bg,a:s.layers.map(x=>x[0])};
 const svg=q=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 520" width="${W}" height="${Hh}" style="position:absolute;inset:0;display:block;overflow:hidden">${defs()}${q}</svg>`;
 if(process.argv[3]==='final'){for(let i=0;i<s.layers.length;i++){await pg.setContent(`<body style="margin:0;background:transparent">${svg(s.layers[i][1])}</body>`);await pg.screenshot({path:`/tmp/art/${id}-${i}.png`,omitBackground:true});}}
 else{await pg.setContent(`<body style="margin:0;background:${s.bg}">${svg(s.layers.map(x=>g(x[1])).join(''))}</body>`);await pg.screenshot({path:`/tmp/art/${id}.png`});}}
function g(s){return `<g>${s}</g>`}
if(process.argv[3]==='final'){const old=fs.existsSync('meta.json')?JSON.parse(fs.readFileSync('meta.json')):{};fs.writeFileSync('meta.json',JSON.stringify({...old,...meta}));}
await S.close();
