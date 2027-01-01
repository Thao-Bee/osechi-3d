import {C,r1,mound,flip,g,cut,p,o,l,rr,at,blob,petal5,head,H,body,cloud,pine,koban,spark,face,fish,heart,spiral} from './kit.mjs';
export const buri=()=>{const st=[[40,408,126,'#ffd568'],[166,352,126,'#ffb54a'],[292,284,126,'#f2803a'],[418,204,142,'#dd3b22']];
 const F=(s,x,y,f,fin,ex='')=>flip(fish(s,{f,b:'#fbfaf0',fin,ln:'#ffffff70'})+'',x,y,1,-12)+ex;
 const big=g(flip(g(fish(.98,{f:'#2f6ea8',b:'#fbfaf0',fin:'#1f3f74'})+g(l('M-60,2C-20,-4 30,-4 76,2','#ffd24a',6),'scale(.98)')+cut(p('M-92,-26C-76,-46 -44,-54 -24,-50L-28,-36C-50,-40 -72,-32 -84,-14Z',C.white)+p('M-26,-50L2,-74L4,-58L20,-50L-22,-38Z',C.white)+o(-66,-38,7,C.verm),'','2')),0,0,1,-10),'translate(470 124)');
 return {bg:'#9bdcf0',layers:[['',cut(o(318,236,188,'#d8f3f8'))+cloud(110,96,.86)+cloud(300,64,.6)],
 ['',st.map(([x,y,w,f],i)=>cut(p(`M${x},${y}H${x+w}V488H${x}Z`,f))+l(`M${x+12},${y+12}H${x+w-12}`,'#ffffff90',5)).join('')+cut(blob([[24,470],[160,458],[300,466],[440,456],[580,472],[560,508],[300,512],[40,508]],'url(#seaS)'),'','2')],
 ['hopA',F(.36,100,372,'#8cc6a0','#4f9a63')],['hopB',F(.5,228,304,'#5fb0b8','#2f7f8c')],['hopC',F(.68,346,222,'#4a93c4','#2b5f96')],
 ['hopD',big],['glow',spark(566,54,1,C.pale)+spark(396,60,.8,C.white)+spark(574,178,.7,C.white)]]};};
// mizuhiki: five cords side by side
const cords=(P,cols,w=7)=>{let q='';for(let i=0;i<5;i++){const k=i-2;q+=l(P(k*w),cols,w*.86)+l(P(k*w),'#00000018',1.4);}return q;};
const dove=(s)=>g(cut(p('M-20,-6C-30,-50 -6,-96 44,-116C48,-76 40,-36 22,-2Z','#eef3ef'))+cut(p('M-96,-16C-88,-40 -56,-44 -42,-24C-14,-18 30,-20 62,-2L122,-14L104,8L124,24L70,24C30,48 -40,40 -62,8C-70,-4 -76,-10 -96,-12Z',C.white))+cut(p('M-16,0C-10,-50 30,-90 86,-92C80,-50 58,-10 26,14C6,18 -10,12 -16,0Z',C.white))+l('M14,-14C30,-34 46,-52 62,-74M26,2C42,-16 58,-38 70,-58','#cfd8d4',3)+o(-70,-24,4.6,C.sumi,5.6)+o(-58,-12,9,'url(#ck)')+p('M-94,-20L-112,-10L-92,-8Z',C.gold),`scale(${s})`);
export const namasu=()=>({bg:'#a5dcc4',layers:[
 ['',cut(o(300,236,188,'#e2f5e6'))+cloud(92,210,.72)+cloud(512,222,.76)+mound(452,'#6fb58b',262,44)+petal5(112,452,20,C.rose,10)+petal5(486,456,18,C.white,30,C.gold)+petal5(160,474,13,C.white,0,C.gold)+petal5(444,476,14,C.rose,50)],
 ['bob',cut(cords(k=>`M300,322C${232+k*.2},${236+k} ${116+k},${204+k} ${92+k},${292}C${78+k},${372-k} ${214},${402-k} 300,${330+k*.4}`,C.white))+cut(cords(k=>`M300,322C${368-k*.2},${236+k} ${484-k},${204+k} ${508-k},${292}C${522-k},${372-k} ${386},${402-k} 300,${330+k*.4}`,C.verm))+
  cut(cords(k=>`M292,330C${262+k},${380} ${236+k},${420+k*.4} ${190+k},${452+k*.5}`,C.white))+cut(cords(k=>`M308,330C${338+k},${380} ${364+k},${420-k*.4} ${410+k},${452-k*.5}`,C.verm))+
  cut(p('M262,296C282,282 318,282 338,296C346,318 346,338 338,358C318,370 282,370 262,358C254,338 254,318 262,296Z',C.gold))+l('M270,308C288,298 312,298 330,308M266,326C288,318 312,318 334,326M268,344C288,352 312,352 332,344','#b97508',3.4)],
 ['glide',flip(dove(1),192,166,1,-6)],['glideb',g(dove(.94),'translate(414 150) rotate(-4)')]]});
const kumq=(R,f,x=0)=>g(cut(blob([[-66,4],[-50,-44],[0,-60],[50,-44],[66,4],[48,50],[0,66],[-48,50]],'#ff9a2b'))+o(-34,-24,9,'#ffffff80',14,'transform="rotate(34 -34 -24)"')+[[-44,30],[-28,44],[40,34],[24,48],[48,-14],[0,54]].map(([a,b])=>o(a,b,2.6,'#e07a12')).join('')+g(face(62,f),'translate(0 4)'),`scale(${R/66})`);
const leafy=(x,y,s,r)=>cut(p('M0,0C14,-34 48,-46 84,-36C74,-4 36,16 0,0Z',C.leaf)+l('M4,-2C28,-14 50,-24 74,-32','#3f7a34',3),at(x,y,s,r),'2');
export const kinkan=()=>({bg:'#84d3cd',layers:[
 ['glow',cut(o(300,236,188,'#dff5ec'))+cut([...Array(12)].map((_,i)=>p('M-8,-198L8,-198L5,-222L-5,-222Z',C.pale,`transform="translate(300 236) rotate(${i*30})"`)).join(''),'','2')],
 ['nod',leafy(226,230,1.3,150)+leafy(374,230,1.3,-10)+g(kumq(126,{eyes:'smile',mouth:'open'}),'translate(300 300)')+g(cut(p('M-76,0L-92,-82L-46,-44L0,-104L46,-44L92,-82L76,0C40,12 -40,12 -76,0Z',C.gold))+cut(p('M-78,-10C-40,4 40,4 78,-10L76,10C40,22 -40,22 -76,10Z','#ffd568'),'','2')+cut(o(-92,-86,10,C.verm)+o(0,-110,12,C.verm)+o(92,-86,10,C.verm)+o(0,2,10,C.verm)+o(-42,-2,7,C.blue)+o(42,-2,7,C.blue),'','2'),'translate(300 196) scale(.98)')],
 ['',cut(blob([[120,424],[200,404],[300,410],[400,404],[480,424],[496,470],[400,482],[300,478],[200,482],[104,470]],C.plum))+l('M140,446C220,436 380,436 460,446',C.gold,5)+cut(o(112,470,10,C.gold)+o(488,470,10,C.gold),'','2')],
 ['hop',g(leafy(0,-46,.5,-30)+kumq(44,{eyes:'smile',mouth:'smile'}),'translate(84 424)')+g(leafy(0,-46,.5,-30)+kumq(44,{eyes:'smile',mouth:'smile'}),'translate(516 424)')],
 ['fall',koban(84,130,.94,22)+koban(516,120,.96,-18)+koban(64,270,.8,-24)+koban(540,272,.8,26)+koban(150,50,.72,-34)+koban(452,46,.74,30)]]});
const lotus=(R,f='#fbe6c4')=>{let d='';const N=8;for(let i=0;i<=96;i++){const a=i/96*6.283,q=R*(.86+.14*Math.sqrt(Math.abs(Math.cos(a*N/2))));d+=(i?'L':'M')+r1(Math.cos(a)*q)+','+r1(Math.sin(a)*q);}d+='Z';for(let i=0;i<N;i++){const a=(i+.0)/N*6.283,cx=Math.cos(a)*R*.56,cy=Math.sin(a)*R*.56,rx=R*.2,ry=R*.15,c=Math.cos(a),s=Math.sin(a);d+=`M${r1(cx-c*rx)},${r1(cy-s*rx)}A${r1(rx)},${r1(ry)} ${r1(a*57.3)} 1 0 ${r1(cx+c*rx)},${r1(cy+s*rx)}A${r1(rx)},${r1(ry)} ${r1(a*57.3)} 1 0 ${r1(cx-c*rx)},${r1(cy-s*rx)}Z`;}
 const cr=R*.15;d+=`M${-cr},0A${cr},${cr} 0 1 0 ${cr},0A${cr},${cr} 0 1 0 ${-cr},0Z`;return p(d,f,'fill-rule="evenodd"');};
export const renkon=()=>({bg:'#ffc2a8',layers:[
 ['',cut(o(316,236,188,'#ffe9cf'))],
 ['rise',cut(o(430,212,78,C.verm))+cut([...Array(12)].map((_,i)=>p('M-7,-94L7,-94L4,-118L-4,-118Z',C.gold,`transform="translate(430 212) rotate(${i*30})"`)).join(''),'','2')],
 ['',cut(p('M250,330C300,262 350,270 392,306C430,262 500,250 566,318C584,360 580,420 560,450L250,452Z','#5f9f6a'))+cut(blob([[28,444],[150,410],[290,372],[430,356],[560,376],[580,440],[540,490],[300,504],[60,494]],'#8cc65a'))+
  cut(p('M196,500C230,458 330,452 372,424C410,398 344,388 372,366C392,350 420,344 432,318L442,320C440,350 424,362 416,374C404,392 462,402 430,440C396,476 330,472 320,502Z','#fff0cf'),'','2')+[[258,420],[486,410],[526,440],[470,458]].map(([x,y],i)=>petal5(x,y,13,i%2?C.rose:C.white,i*20,C.gold)).join('')+cloud(300,112,.66)+cloud(536,104,.6)],
 ['nod',g(body({f:'url(#seaB)',obi:C.gold,arms:[10,-112]})+head(0,-208,62,H.boy(),{look:1,eyes:'dot',mouth:'open'}),'translate(136 478) scale(1.2)')],
 ['look',g(cut(lotus(72)),'translate(238 232) scale(1.08)')+cut(o(226,314,15,C.skin),'','2')]]});
const taro=(R,f)=>g(cut(blob([[-62,10],[-46,-40],[0,-62],[46,-40],[62,10],[46,54],[0,68],[-46,54]],'#b98a63'))+l('M-50,-18C-20,-30 20,-30 50,-18M-58,10l12,2M58,10l-12,2M-50,36C-20,46 20,46 50,36','#8d6240',3.4)+cut(o(0,6,46,'#fdeedd',34),'','2')+g(face(56,f),'translate(0 2)'),`scale(${R/66})`);
const tleaf=(x,y,s,r)=>g(cut(l('M0,0C6,60 0,120 -6,170',C.leaf,9),'','2')+cut(p('M0,18C-20,-4 -64,10 -84,-26C-76,-76 -30,-116 0,-124C30,-116 76,-76 84,-26C64,10 20,-4 0,18Z','#4f9a5b')+l('M0,10L0,-104M0,-10L-56,-34M0,-10L56,-34M0,-46L-40,-74M0,-46L40,-74','#a6d69a',4)),at(x,y,s,r));
export const satoimo=()=>({bg:'#d6bdf0',layers:[
 ['sway',tleaf(300,150,1.05,0)+tleaf(190,196,.84,-34)+tleaf(410,196,.84,34)],
 ['',mound(440,'#9a6a45',276,56)],
 ['nod',g(cut(l('M-52,14C-84,26 -96,46 -92,66M52,14C84,26 96,46 92,66','#b98a63',15),'','2')+taro(66,{eyes:'smile',mouth:'smile'}),'translate(300 318) scale(1.9)')],
 ['hopA',g(taro(48,{mouth:'open'}),'translate(104 424) rotate(-6)')+g(taro(44,{mouth:'smile',eyes:'dot'}),'translate(398 446) rotate(4)')],
 ['hopB',g(taro(44,{mouth:'smile'}),'translate(206 450) rotate(4)')+g(taro(50,{mouth:'open'}),'translate(500 420) rotate(6)')],
 ['hopC',g(taro(40,{mouth:'open',eyes:'dot'}),'translate(302 462)')+heart(114,312,.72,C.rose,-10)+heart(490,306,.8,C.verm,10)]]});
