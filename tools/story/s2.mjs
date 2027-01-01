import {C,r1,mound,flip,g,cut,p,o,l,rr,at,blob,petal5,head,H,body,cloud,pine,koban,spark,face,fish,heart,spiral} from './kit.mjs';
const ear=(x,y,s,r=0,fx=1)=>{let q='';for(let i=0;i<9;i++){const t=i/8,a=-1.35+t*2.1,X=46+Math.cos(a)*46-46+10,Y=-150+Math.sin(a)*46+40;q+=o(r1(X-8),r1(Y-4),7,C.gold,11,`transform="rotate(${r1(a*57+20)} ${r1(X-8)} ${r1(Y-4)})"`)+o(r1(X+8),r1(Y+5),7,'#ffc94a',11,`transform="rotate(${r1(a*57+60)} ${r1(X+8)} ${r1(Y+5)})"`);}
 return g(cut(l('M0,0C-4,-60 0,-110 16,-152C34,-166 50,-150 56,-126','#c9982e',5)+p('M-2,-20C-30,-60 -34,-90 -30,-116C-14,-90 -4,-60 0,-36Z','#c8c04a'),'','2')+cut(q,'','2'),at(x,y,s,r,fx));};
const bale=(x,y,s)=>g(cut(rr(-62,-34,124,68,30,'#e6bd6a'))+l('M-50,-14h104M-52,4h108M-46,20h96','#c99a45',2.4)+cut(rr(-34,-37,9,74,4,'#a8742f')+rr(-4,-37,9,74,4,'#a8742f')+rr(26,-37,9,74,4,'#a8742f'),'','2')+cut(o(62,0,17,'#f4d893',33),'','2')+g(spiral(14,2.5,2.4,'#b98a3b'),'translate(62 0) scale(.9 1.9)'),at(x,y,s));
const hat=()=>({back:'',front:cut(p('M-102,-22C-70,-62 -40,-96 0,-108C40,-96 70,-62 102,-22C60,-38 -60,-38 -102,-22Z','#f2cf80'))+l('M-60,-42C-40,-66 -20,-86 0,-100C20,-86 40,-66 60,-42M-30,-38C-20,-62 -8,-84 0,-98C8,-84 20,-62 30,-38','#c9974a',2.6)+cut(p('M-64,-20C-60,-38 60,-38 64,-20C40,-28 -40,-28 -64,-20Z',C.white),'','2')});
// a tied bundle of ripe rice, held at the band
const sheaf=(x,y,s,r)=>{let st='',gr='';for(let i=-3;i<=3;i++){st+=l(`M${i*3},0C${i*4},-30 ${i*9},-54 ${i*13},-74M${i*3},0C${i*5},24 ${i*7},44 ${i*9},62`,'#d8ae48',5);const X=i*14,Y=-78-(3-Math.abs(i))*9;for(let k=0;k<5;k++){const a=i*13;const q=k*13;gr+=`<g transform="translate(${X} ${Y}) rotate(${a})">${o(-5,-q+14,6,C.gold,10,`transform="rotate(-22 -5 ${-q+14})"`)}${o(5,-q+8,6,'#ffc94a',10,`transform="rotate(22 5 ${-q+8})"`)}</g>`;}}
 return g(cut(st,'','2')+cut(gr,'','2')+cut(rr(-15,-8,30,14,5,C.verm),'','2'),at(x,y,s,r));};
export const tazukuri=()=>{let bk='';for(let i=0;i<9;i++)bk+=ear(70+i*56,430-Math.abs(i-4)*3,.92+(i%3)*.06,-8+(i*7)%16,i<5?1:-1);
 return {bg:'#84cdec',layers:[['',cut(o(300,220,172,'#ffe9a0'))+cut(o(300,220,120,C.orange))+cloud(86,110,.78)+cloud(520,84,.74)],
 ['sway',bk],
 ['nod',g(sheaf(-96,-132,.98,-16)+sheaf(96,-132,.98,16)+body({f:'url(#strI)',obi:C.verm,arms:[74,-74]})+head(0,-206,56,hat(),{eyes:'smile',mouth:'open'}),'translate(300 458) scale(1.16)')],
 ['',mound(448,'url(#seaS)',276,48)+bale(104,436,.94)+bale(150,392,.0001)],
 ['hop',g(fish(.5,{f:'#8fa3b5',b:'#f3f6f8',fin:'#6c8196'}),'translate(470 412) rotate(24)')+g(fish(.36,{f:'#8fa3b5',b:'#f3f6f8',fin:'#6c8196'}),'translate(406 448) rotate(-16)')+g(cut(o(536,446,7,C.white,10)+o(516,458,5,C.white,7)),'','')]]};};
const dateRoll=(R)=>{let d='';for(let i=0;i<=40;i++){const a=i/40*6.283,q=R*(i%2?1:.9);d+=(i?'L':'M')+r1(Math.cos(a)*q)+','+r1(Math.sin(a)*q);}return cut(p(d+'Z','#c97a2c'))+cut(o(0,0,R*.84,'#ffd44f'),'','2')+spiral(R*.72,2.6,R*.09,'#cf8530');};
export const datemaki=()=>({bg:'#ffb39c',layers:[
 ['',cut(o(300,232,182,'#ffe3cf'))+mound(452,'#e2705a')+g(cut(rr(-58,-26,116,26,5,C.indigo))+cut(rr(-50,-50,104,24,5,C.pine))+cut(rr(-56,-76,108,26,5,C.gold))+rr(-44,-20,88,5,2,'#ffffff66')+rr(-38,-43,80,4,2,'#ffffff66')+rr(-44,-69,84,4,2,'#ffffff88'),'translate(486 478)')],
 ['nod',g(body({f:'url(#yaga)',obi:C.verm,arms:[46,-46]})+head(0,-212,60,H.bob(),{eyes:'dot',mouth:'open'}),'translate(300 462) scale(1.14)')],
 ['',cut(p('M108,300C180,318 260,308 330,302C400,296 440,306 492,300L492,420C430,428 380,414 320,422C240,432 170,436 108,420Z',C.white))+l('M176,332v64M206,330v54M236,330v70M266,328v44',C.sumi,6)+g(cut(p('M-60,34L-22,-22L0,4L22,-26L62,34Z',C.pine),'','2')+cut(o(38,-26,13,C.verm),'','2'),'translate(372 362)')],
 ['roll',g(dateRoll(62),'translate(96 356)')],['rollb',g(dateRoll(62),'translate(504 352)')],['',cut(o(214,310,14,C.skin,15)+o(386,304,14,C.skin,15),'','2')],
 ['glow',spark(120,120,1.3)+spark(484,140,1.1,C.white)+spark(440,70,.8)+spark(170,64,.8,C.white)]]});
export const konbumaki=()=>{const kelp=(d,w=22)=>cut(l(d,'#2f6b43',w)+l(d,'#57905a',w*.26));
 const kid=(f,obi,hair,x,y,s,r)=>g(body({f,obi,arms:[150,-150]})+head(0,-206,58,hair,{eyes:'smile',mouth:'open'}),`translate(${x} ${y}) rotate(${r}) scale(${s})`);
 const roll=g(cut(l('M-26,44L-38,78M26,44L40,76',C.sumi,8)+l('M-62,-10L-96,-60M62,-10L96,-60',C.sumi,8),'','2')+cut(rr(-74,-48,148,98,40,'#2c5b3c'))+l('M-60,-26C-20,-36 20,-36 60,-26M-62,34C-20,42 20,42 62,34','#4f8a58',4)+cut(rr(-58,-50,13,102,6,'#f2d79a')+rr(45,-50,13,102,6,'#f2d79a'),'','2')+o(0,2,42,C.skin,34)+face(50,{mouth:'open'}));
 const conf=[[70,80,C.verm],[130,40,C.gold],[210,74,C.white],[300,36,C.blue],[392,70,C.gold],[470,38,C.verm],[536,92,C.white],[560,190,C.blue],[40,186,C.gold],[250,30,C.leaf],[350,90,C.verm]];
 const st=(d,c)=>cut(l(d,c,8),'','2');
 return {bg:'#ff9f92',layers:[['',cut(o(300,240,190,'#ffe0cb'))+mound(460,'#6fae78',262,40)],
 ['sway',st('M40,20C10,50 70,70 40,104C12,134 66,152 42,186',C.gold)+st('M562,20C592,50 532,70 562,104C590,134 536,152 560,186',C.blue)+st('M176,14C156,34 196,48 176,72',C.verm)+st('M424,14C444,34 404,48 424,72',C.leaf)],
 ['jump',kid('url(#chkG)',C.gold,H.boy(),124,438,.98,-5)],['jumpb',kid('url(#dotR)',C.pale,H.bob(),478,438,.98,5)],
 ['jumpc',g(roll,'translate(300 292) scale(1.42)')+l('M262,446h76','#00000028',9)],
 ['fall',conf.filter((_,i)=>i!=0&&i!=8&&i!=7).map(([x,y,f],i)=>cut(i%3?rr(-7,-11,14,22,2,f):o(0,0,9,f),at(x,y+8,1,i*37),'2')).join('')]]};};
export const kazunoko=()=>{const B=[[92,392,.28,8],[176,412,.26,-10],[262,400,.28,6],[330,442,.26,-4],[412,402,.28,10],[506,410,.27,-8],[140,328,.24,-6],[460,334,.24,8],[300,344,.24,0],[212,466,.2,6],[420,470,.2,-6]];
 const baby=([x,y,s,r],i)=>g(fish(s*1.3,{f:'#ffd34d',b:'#fff3c9',fin:'#f0a01f',ln:'#ffffffaa'}),`translate(${x} ${y}) rotate(${r}) scale(${i%2?-1:1} 1)`);
 return {bg:'#6fc8e4',layers:[['',cut(blob([[40,210],[150,110],[300,80],[450,112],[560,214],[548,400],[420,486],[300,498],[170,486],[52,400]],'#a9e2ef'))+cut(l('M52,486C36,440 70,420 54,370M80,490C72,450 96,430 86,400',C.leaf,11)+l('M548,486C566,440 530,420 548,372M520,490C528,456 506,436 516,408',C.leaf,11))+[[90,160,10],[510,140,12],[470,92,7],[140,100,8]].map(([x,y,r])=>o(x,y,r,'none',r,`stroke="#fff" stroke-width="4"`)).join('')],
 ['swimL',flip(fish(1.06,{f:'#3f7fb8',b:'#f4f7f4',fin:'#24437e'}),170,232,1,-4)],
 ['swimR',g(fish(.98,{f:'#e9797f',b:'#fff4ea',fin:'#b93a4a'}),'translate(430 236) rotate(-4)')],
 ['beat',heart(300,132,1.35)+heart(348,98,.6,C.rose,16)],
 ['swimB',B.filter((_,i)=>i%2).map((b,i)=>baby(b,i)).join('')],['swimL',B.filter((_,i)=>!(i%2)).map((b,i)=>baby(b,i+1)).join('')]]};};
const chest=(x,y,s,r=0)=>g(cut(p('M0,-44C30,-24 46,0 38,26C22,42 -22,42 -38,26C-46,0 -30,-24 0,-44Z','#8a4a22'))+cut(p('M-38,24C-20,14 20,14 38,24C30,42 -30,42 -38,24Z','#e8c48a'),'','2')+l('M-16,-10C-20,0 -20,6 -18,12','#ffffff70',5),at(x,y,s,r));
export const kinton=()=>{const pile=[];for(let r=0;r<4;r++)for(let i=0;i<9;i++)if(r<1||Math.abs(i-4)>r)pile.push([300+(i-4)*55+(r%2)*9*(i<4?1:-1),456-r*25,(i*53+r*31)%70-35]);
 const cat=g(cut(l('M62,-30C110,-30 116,-80 92,-96',C.white,20))+cut(p('M-66,0C-86,-60 -60,-120 0,-124C60,-120 86,-60 66,0C40,14 -40,14 -66,0Z',C.white))+cut(p('M-56,-182L-62,-246L-16,-220ZM56,-182L62,-246L16,-220Z',C.white)+p('M-52,-204L-55,-232L-32,-218ZM52,-204L55,-232L32,-218Z',C.pink))+cut(p('M-74,-166C-74,-206 -40,-226 0,-226C40,-226 74,-206 74,-166C74,-126 40,-110 0,-110C-40,-110 -74,-126 -74,-166Z',C.white))+cut(p('M-30,-224C-14,-228 8,-228 20,-225C14,-206 -14,-202 -30,-224Z',C.orange),'','2')+g(face(66,{eyes:'smile',mouth:'smile'})+p('M-5,8L5,8L0,14Z',C.rose)+l('M-44,10L-66,6M-44,18L-66,22M44,10L66,6M44,18L66,22','#bcae9e',2.6),'translate(0 -172)')+cut(p('M40,-92C62,-104 82,-136 84,-168C66,-180 102,-226 122,-196C134,-176 122,-130 86,-92C72,-78 50,-70 36,-78Z',C.white))+g(o(96,-196,5,C.pink)+o(110,-196,5,C.pink)+o(104,-183,8,C.pink,7))+cut(p('M-50,-118C-20,-102 20,-102 50,-118L54,-104C20,-86 -20,-86 -54,-104Z',C.verm)+o(0,-90,13,C.gold),'','2')+l('M-7,-88h14M0,-88v8',C.brown,2.6)+g(koban(0,0,1.25,8),'translate(-14 -52)')+cut(o(-34,-50,15,C.white,13),'','2'));
 return {bg:'#cfb2ee',layers:[['glow',cut(o(300,232,186,'#f1e2ff'))+cut([...Array(12)].map((_,i)=>p('M-9,-196L9,-196L6,-224L-6,-224Z',C.pale,`transform="translate(300 232) rotate(${i*30+15})"`)).join(''),'','2')],
 ['nod',g(cat,'translate(288 434) scale(1.28)')],
 ['',pile.map(([x,y,r])=>koban(r1(x),y,1,r)).filter((_,i)=>1).join('')+chest(92,418,1.15,-10)+chest(506,414,1.2,12)+chest(446,446,.84,-14)],
 ['fall',koban(92,120,.9,24)+koban(510,110,.96,-20)+koban(150,210,.7,-30)+koban(470,214,.74,30)+spark(56,210,1.1,C.white)+spark(548,206,1,C.white)]]};};
