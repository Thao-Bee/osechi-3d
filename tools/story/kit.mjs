// Cut washi paper: every piece is a sheet with fibres, a hand-cut edge, a lit rim and its own shadow.
export const C={verm:'#dd3b22',red:'#b5241a',gold:'#f2aa1c',pale:'#ffd568',cream:'#fff1d6',white:'#fffbf2',indigo:'#24437e',blue:'#3f7fb8',sky:'#8fcfe3',pine:'#256148',leaf:'#6ea53d',lime:'#a9cc4f',pink:'#f5a59b',rose:'#e9697a',plum:'#7b3a72',brown:'#7c4a2a',tan:'#c98f55',sumi:'#2b211e',skin:'#fbd9b6',silver:'#e8e3dc',grey:'#a8a29c',orange:'#f0852a'};
let n=0;
export const r1=v=>Math.round(v*10)/10;
export const g=(s,t='',a='')=>`<g ${t?`transform="${t}"`:''} ${a}>${s}</g>`;
export const cut=(s,t='',k='')=>`<g filter="url(#cut${k})" ${t?`transform="${t}"`:''}>${s}</g>`;
export const p=(d,f,a='')=>`<path d="${d}" fill="${f}" ${a}/>`;
export const o=(x,y,rx,f,ry=rx,a='')=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${f}" ${a}/>`;
export const l=(d,c,w=4,a='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${a}/>`;
export const rr=(x,y,w,h,r,f,a='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${a}/>`;
export const at=(x,y,s=1,r=0,fx=1)=>`translate(${x} ${y}) rotate(${r}) scale(${s*fx} ${s})`;
// closed soft outline through points
export const blob=(pts,f,a='',k=.5)=>{const N=pts.length;let d=`M${pts[0]}`;for(let i=0;i<N;i++){const a0=pts[(i-1+N)%N],b=pts[i],c=pts[(i+1)%N],e=pts[(i+2)%N],q=k/3*1;d+=`C${r1(b[0]+(c[0]-a0[0])*q)},${r1(b[1]+(c[1]-a0[1])*q)} ${r1(c[0]-(e[0]-b[0])*q)},${r1(c[1]-(e[1]-b[1])*q)} ${c[0]},${c[1]}`;}return p(d+'Z',f,a);};
export const petal5=(x,y,r,f,rot=0,mid=C.pale,s=1)=>{let q='';for(let i=0;i<5;i++)q+=g(p(`M0,0C${-r*.62},${-r*.35} ${-r*.5},${-r*1.05} 0,${-r}C${r*.5},${-r*1.05} ${r*.62},${-r*.35} 0,0Z`,f),`rotate(${i*72})`);let st='';for(let i=0;i<10;i++){const a=i*36*Math.PI/180;st+=l(`M0,0L${r1(Math.cos(a)*r*.42)},${r1(Math.sin(a)*r*.42)}`,mid,r*.05)+o(r1(Math.cos(a)*r*.46),r1(Math.sin(a)*r*.46),r*.055,mid);}return g(cut(q)+st+o(0,0,r*.12,mid),`translate(${x} ${y}) rotate(${rot}) scale(${s})`);};
// patterned paper
const pat=(id,w,h,bg,s,t='')=>`<pattern id="${id}" width="${w}" height="${h}" patternUnits="userSpaceOnUse" patternTransform="${t}"><rect width="${w}" height="${h}" fill="${bg}"/>${s}</pattern>`;
const seig=(bg,ln)=>{let s='';for(const [x,y] of [[0,0],[30,0],[15,7.5],[0,15],[30,15],[15,22.5]])for(const r of [15,10,5])s+=`<circle cx="${x}" cy="${y}" r="${r}" fill="${bg}" stroke="${ln}" stroke-width="1.6"/>`;return s;};
export const defs=()=>`<defs>
${['',"2","3"].map((k,i)=>{const sh=[[2,3,2.2,.34,5,8],[1,1.6,1.1,.32,2.4,4],[3,6,4,.34,9,13]][i];return `<filter id="cut${k}" x="-25%" y="-25%" width="150%" height="175%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="${i+3}" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="${[3.2,1.8,3.6][i]}" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency="${['.03 .22','.24 .035','.04 .2'][i]}" numOctaves="3" seed="${i*7+9}" result="f"/><feColorMatrix in="f" values=".3 .18 0 0 .77  .3 .18 0 0 .765  .3 .18 0 0 .755  0 0 0 0 1" result="li"/>
<feComposite in="d" in2="li" operator="arithmetic" k1="1.02" k2="0" k3="0" k4="0" result="m"/><feComposite in="m" in2="d" operator="in" result="pp"/>
<feOffset in="d" dx="1.6" dy="2" result="off"/><feComposite in="d" in2="off" operator="out" result="rim"/><feColorMatrix in="rim" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 .94  0 0 0 .5 0" result="rimw"/>
<feMorphology in="d" operator="erode" radius=".2" result="sa"/><feGaussianBlur in="sa" stdDeviation="${sh[2]}" result="b1"/><feOffset in="b1" dx="${sh[0]}" dy="${sh[1]}" result="b2"/><feColorMatrix in="b2" values="0 0 0 0 .2  0 0 0 0 .08  0 0 0 0 .04  0 0 0 ${sh[3]} 0" result="s1"/>
<feGaussianBlur in="sa" stdDeviation="${sh[4]}" result="c1"/><feOffset in="c1" dx="${sh[0]}" dy="${sh[5]}" result="c2"/><feColorMatrix in="c2" values="0 0 0 0 .2  0 0 0 0 .08  0 0 0 0 .04  0 0 0 .2 0" result="s2"/>
<feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="pp"/><feMergeNode in="rimw"/></feMerge></filter>`;}).join('')}
<radialGradient id="ck"><stop offset="0" stop-color="#ef6a5a" stop-opacity=".62"/><stop offset="1" stop-color="#ef6a5a" stop-opacity="0"/></radialGradient>
${pat('seaB',30,15,C.indigo,seig(C.indigo,'#8fb5dd'))}${pat('seaS',30,15,C.blue,seig(C.blue,'#d7eef6'),'scale(1.5)')}
${pat('dotR',22,22,C.verm,o(5,5,3.2,C.cream)+o(16,16,3.2,C.cream))}
${pat('dotP',26,26,C.plum,o(6,6,3,'#f6c9d6')+o(19,19,3,'#f6c9d6'))}
${pat('strI',14,14,C.indigo,`<path d="M4,0V14" stroke="#9fc0e4" stroke-width="2"/>`)}
${pat('strB',16,16,'#8a6040',`<path d="M5,0V16M11,0V16" stroke="#e7c99a" stroke-width="1.6"/>`)}
${pat('chkG',28,28,C.pine,`<path d="M0,0h14v14H0zM14,14h14v14H14z" fill="#4f9a63"/>`)}
${pat('asa',36,62.35,'#c93a2a',(()=>{let s='';const L=(a,b,c,d)=>s+=`M${a},${b}L${c},${d}`;let w=36,h=62.35;for(const [x,y] of [[0,0],[36,0],[18,31.18],[0,62.35],[36,62.35]])for(let i=0;i<6;i++){const a=(i*60+30)*Math.PI/180;L(x,y,x+Math.cos(a)*20.8,y+Math.sin(a)*20.8);const b=(i*60)*Math.PI/180;L(x,y,x+Math.cos(b)*18,y+Math.sin(b)*18);}return `<path d="${s}" stroke="#ffd9a8" stroke-width="1.5"/>`;})())}
${pat('yaga',30,40,'#6a4c9c',`<path d="M0,0L7.5,10L15,0V20L7.5,30L0,20ZM15,20L22.5,30L30,20V40L22.5,50L15,40ZM15,-20L22.5,-10L30,-20V0L22.5,10L15,0Z" fill="#eadcf7"/>`)}
${pat('ume',44,44,C.rose,(()=>{let s='';for(const [x,y] of [[11,11],[33,33]])for(let i=0;i<5;i++){const a=i*72*Math.PI/180-1.57;s+=o(r1(x+Math.cos(a)*4.6),r1(y+Math.sin(a)*4.6),3.6,C.cream);}return s;})())}
</defs>`;
// faces: ink on paper. look: -1..1 turns the face
export const face=(R,{look=0,eyes='smile',mouth='smile',age=0,tilt=0,cheek=1}={})=>{const s=R/60,x=look*15,e=20;let q='';
 const ey=(ex)=>eyes==='smile'?l(`M${ex-8},3Q${ex},-7 ${ex+8},3`,C.sumi,4):eyes==='closed'?l(`M${ex-8},-2Q${ex},6 ${ex+8},-2`,C.sumi,4):eyes==='up'?o(ex,-3,5.2,C.sumi,6.6)+o(ex+1.4,-6,1.9,'#fff'):o(ex,0,4.8,C.sumi,6.2)+o(ex+1.6,-2.4,1.7,'#fff');
 q+=ey(x-e)+ey(x+e);if(cheek)q+=o(x-e-11,15,13,'url(#ck)')+o(x+e+11,15,13,'url(#ck)');
 q+=mouth==='open'?p(`M${x-11},14Q${x},12 ${x+11},14Q${x+10},31 ${x},31Q${x-10},31 ${x-11},14Z`,'#a8261c')+p(`M${x-7},26Q${x},20 ${x+7},26Q${x},33 ${x-7},26Z`,'#f28b7d'):mouth==='o'?o(x,20,5,'#a8261c',6):l(`M${x-8},16Q${x},25 ${x+8},16`,C.sumi,3.6);
 if(age)q+=l(`M${x-e-9},-15q8,-6 17,-3M${x+e+9},-15q-8,-6 -17,-3`,'#cfc6ba',4)+l(`M${x-e-15},4l-6,-3M${x-e-15},8l-6,2M${x+e+15},4l6,-3M${x+e+15},8l6,2`,'#c98f6c',2.2);
 return g(q,`rotate(${tilt}) scale(${s})`);};
export const head=(x,y,R,hair,f={},skin=C.skin,rot=0)=>{const s=R/60,ear=hair.noear?'':o(-58,6,11,skin,13)+o(58,6,11,skin,13);return g((hair.back?cut(hair.back):'')+cut(ear+p('M-58,-4C-58,-44 -32,-60 0,-60C32,-60 58,-44 58,-4C60,34 34,58 0,58C-34,58 -60,34 -58,-4Z',skin))+face(60,f)+(hair.front?cut(hair.front,'','2'):'')+(hair.top||''),`translate(${x} ${y}) rotate(${rot}) scale(${s})`);};
export const H={
 boy:(c=C.sumi)=>({front:p('M-62,0C-70,-52 -34,-78 2,-76C40,-76 70,-48 62,0C56,-14 50,-22 44,-30C34,-24 24,-22 14,-34C2,-22 -12,-22 -20,-34C-30,-22 -44,-26 -48,-22C-54,-16 -58,-8 -62,0Z',c)+p('M-4,-72C-8,-88 4,-96 14,-94C8,-88 8,-82 10,-72Z',c)}),
 bob:(c=C.sumi)=>({back:p('M-70,44C-78,-20 -66,-74 0,-76C66,-74 78,-20 70,44C60,54 44,52 38,46L-38,46C-44,52 -60,54 -70,44Z',c),front:p('M-66,20C-72,-46 -40,-76 0,-76C40,-76 72,-46 66,20C60,4 56,-8 54,-20C20,-14 -20,-14 -54,-20C-56,-8 -60,4 -66,20Z',c)}),
 bun:(c=C.sumi,pin=C.verm)=>({back:o(0,-82,27,c,24)+p('M-64,16C-72,-46 -40,-76 0,-76C40,-76 72,-46 64,16Z',c),front:p('M-63,8C-70,-46 -40,-74 0,-74C40,-74 70,-46 63,8C56,-22 32,-40 0,-52C-32,-40 -56,-22 -63,8Z',c),top:cut(o(30,-74,10,pin)+o(44,-66,6,C.pale),'','2')}),
 oldman:()=>({back:'',front:p('M-64,14C-74,-2 -68,-28 -56,-34C-52,-20 -54,-4 -58,12ZM64,14C74,-2 68,-28 56,-34C52,-20 54,-4 58,12Z',C.silver)+p('M-16,-58C-12,-74 10,-76 16,-58C6,-62 -6,-62 -16,-58Z',C.silver),top:''}),
 scarf:(c=C.white,d=C.indigo)=>({back:p('M40,-30C70,-34 92,-20 96,-6C80,-8 66,-6 52,-8Z',c),front:p('M-64,-10C-66,-56 -34,-76 0,-76C34,-76 66,-56 64,-10C40,-30 -40,-30 -64,-10Z',c),top:g(o(-34,-46,5,d)+o(-10,-56,5,d)+o(16,-55,5,d)+o(38,-42,5,d))}),
 hachi:(c=C.sumi)=>{const b=H.boy(c);return {front:b.front,top:cut(p('M-64,-14C-40,-34 40,-34 64,-14L62,-30C40,-50 -40,-50 -62,-30Z',C.white)+p('M60,-24L90,-44L86,-26L98,-16L62,-14Z',C.white)+o(0,-37,8,C.verm),'','2')};}
};
// standing child or grown-up in kimono; feet at 0,0. arms: [left angle, right angle], 0 = hanging
export const body=({f='url(#dotR)',obi=C.pale,arms=[14,-14],hand=C.skin,w=1,collar=C.white,feet=1,h=1})=>{
 const arm=(s,a)=>g(cut(o(0,76,11,hand)+p('M-17,-8C-20,20 -24,48 -27,66C-10,74 12,74 27,66C24,44 20,18 15,-8Z',f)),`translate(${s*30*w} ${-142*h}) rotate(${a}) scale(${s*-1} 1)`);
 return (feet?cut(p('M-34,2C-40,-10 -12,-12 -8,2ZM34,2C40,-10 12,-12 8,2Z',C.white)+p('M-38,8L-4,8L-6,0L-34,0ZM38,8L4,8L6,0L34,0Z',C.sumi),'','2'):'')+
 cut(p(`M${-52*w},-4C${-60*w},${-60*h} ${-46*w},${-130*h} ${-30*w},${-158*h}L${30*w},${-158*h}C${46*w},${-130*h} ${60*w},${-60*h} ${52*w},-4C30,4 -30,4 ${-52*w},-4Z`,f))+
 cut(p(`M${-22*w},${-160*h}L-4,${-112*h}L8,${-112*h}L${24*w},${-160*h}L${12*w},${-160*h}L0,${-128*h}L${-11*w},${-160*h}Z`,collar),'','2')+
 l(`M4,${-108*h}C10,${-70*h} 14,-40 16,-6`,'#00000030',2.5)+
 cut(p(`M${-47*w},${-116*h}C-20,${-110*h} 20,${-110*h} ${47*w},${-116*h}L${51*w},${-84*h}C20,${-78*h} -20,${-78*h} ${-51*w},${-84*h}Z`,obi),'','2')+arm(-1,arms[0])+arm(1,arms[1]);};
export const cloud=(x,y,s=1,f=C.white)=>cut(p('M-70,14C-90,14 -92,-12 -68,-14C-66,-38 -30,-46 -16,-26C-4,-44 34,-40 36,-16C58,-22 76,10 52,14Z',f),at(x,y,s),'2');
export const pine=(x,y,s=1)=>g(cut(p('M-8,0C-4,-40 -18,-70 4,-120L16,-118C6,-70 14,-40 12,0Z',C.brown))+[[-34,-70,1],[34,-92,.95],[0,-132,1.1]].map(([a,b,k])=>cut(p('M-46,10C-54,-6 -38,-18 -28,-14C-22,-32 6,-34 12,-18C26,-28 50,-14 44,8C20,16 -24,16 -46,10Z',C.pine)+l('M-26,4l6,-10l6,10M-4,4l6,-12l6,12M18,4l6,-10l6,10','#6fae78',2.4),at(a,b,k))).join(''),at(x,y,s));
export const koban=(x,y,s=1,r=0)=>g(cut(o(0,0,20,C.gold,29))+o(0,0,15,'none',24,`stroke="#b97508" stroke-width="2"`)+l('M-8,-10h16M-8,-3h16M-8,4h16M-8,11h16','#b97508',2.2),at(x,y,s,r));
export const spark=(x,y,s=1,f=C.pale)=>cut(p('M0,-16C2,-4 4,-2 16,0C4,2 2,4 0,16C-2,4 -4,2 -16,0C-4,-2 -2,-4 0,-16Z',f),at(x,y,s),'2');

export const mound=(y,f,w=270,h=46,x=300)=>cut(blob([[x-w,y+h*.62],[x-w*.82,y+h*.16],[x-w*.4,y-h*.12],[x,y-h*.2],[x+w*.42,y-h*.1],[x+w*.84,y+h*.2],[x+w,y+h*.64],[x+w*.8,y+h*.98],[x,y+h*1.1],[x-w*.8,y+h*.98]],f));
export const flip=(s,x,y,k=1,r=0)=>g(s,at(x,y,k,r,-1));

export const fish=(s,{f=C.blue,b=C.white,fin=C.indigo,eye=1,smile=1,ln='#ffffff66'}={})=>g(cut(p('M66,0C88,-22 104,-40 126,-44C116,-20 114,-6 116,2C114,14 118,28 128,46C104,42 86,20 66,4Z',fin)+p('M-20,-38C0,-66 34,-66 48,-56C40,-44 36,-34 34,-26Z',fin))+cut(p('M-110,4C-90,-34 -40,-50 0,-44C40,-38 66,-16 84,0C60,24 24,42 -20,42C-60,42 -96,28 -110,4Z',f))+cut(p('M-108,8C-60,16 20,14 78,2C58,24 24,42 -20,42C-60,42 -94,30 -108,8Z',b),'','2')+cut(p('M-34,10C-24,26 -8,36 10,36C12,24 2,10 -14,4Z',fin),'','2')+l('M-52,-30C-40,-10 -42,14 -54,30M0,-30q10,10 0,20M22,-26q10,9 0,18M12,-8q10,9 0,18M36,-12q9,8 0,16',ln,3)+o(-78,-6,8,C.sumi,9.5)+o(-80.5,-9,3,'#fff')+o(-62,10,11,'url(#ck)')+(smile?l('M-100,10q9,9 18,3',C.sumi,3.4):''),`scale(${s})`);
export const heart=(x,y,s,f=C.verm,r=0)=>cut(p('M0,26C-36,0 -34,-26 -14,-26C-4,-26 0,-18 0,-12C0,-18 4,-26 14,-26C34,-26 36,0 0,26Z',f),at(x,y,s,r),'2');
export const spiral=(R,t,w,c)=>{let d='';for(let i=0;i<=t*24;i++){const a=i/24*6.283,q=R*(1-i/(t*24)*.92);d+=(i?'L':'M')+r1(Math.cos(a)*q)+','+r1(Math.sin(a)*q);}return l(d,c,w);};
