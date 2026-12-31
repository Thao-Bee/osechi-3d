// pictures of each dish for the list: node thumbs.mjs [names]
const W=process.env.OSECHI;
import {open} from './serve.mjs';import fs from 'fs';const S=await open(W);
const P={kinkan:[20,42],gobo:[20,42],kinusaya:[60,46],tazukuri:[18,46],datemaki:[30,42],konbumaki:[14,36],kazunoko:[12,46],kuromame:[18,46],kinton:[18,46],kamaboko:[-16,40],ebi:[100,54],buri:[14,44],namasu:[16,42],renkon:[34,36],satoimo:[14,42],kuwai:[14,28],ninjin:[12,56],shiitake:[12,50]};
const only=process.argv.slice(2);const p=await S.b.newPage({viewport:{width:720,height:620}});for(const n of(only.length?only:Object.keys(P))){await p.goto(`${S.url}shot/v2.html?n=${n}:${P[n][0]}:${P[n][1]}:1.04:t&w=720&h=620&c=1&e=1.2&d=${process.env.DIR||'out/raw'}`);await p.waitForFunction(()=>document.title==='done',null,{timeout:40000});await p.screenshot({path:`${process.env.TH||W+'/out'}/th_${n}.png`,omitBackground:true})}await S.close();
