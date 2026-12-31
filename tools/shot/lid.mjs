const W=process.env.OSECHI;
// draws the gold lacquer picture for the lid (original design) -> colour + metal mask
import chromium from '@sparticuz/chromium'; import {chromium as pw} from 'playwright'; import fs from 'fs';
const b=await pw.launch({executablePath:await chromium.executablePath(),headless:true,args:['--no-sandbox']});const p=await b.newPage();
const r=await p.evaluate(()=>{const N=1536,mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c.getContext('2d')};const g=mk(),m=mk();
let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;g.fillStyle='#0b090a';g.fillRect(0,0,N,N);m.fillStyle='#000';m.fillRect(0,0,N,N);
const both=(f,c)=>{g.save();g.fillStyle=g.strokeStyle=c;f(g);g.restore();m.save();m.fillStyle=m.strokeStyle='#fff';f(m);m.restore()};
const G=['#e9b44c','#f6cf6e','#c98f2e'];
// gold dust clouds along the diagonal
for(let i=0;i<52000;i++){const t=R(),x=t*N,y=N*(1.02-t*.95)+(R()+R()+R()-1.5)*N*.42,d=Math.abs(y-N*(1.02-t*.95))/N;if(R()>Math.exp(-d*d*42)*.9)continue;const q=.5+R()*1.5;both(c=>{c.globalAlpha=.35+.6*R();c.beginPath();c.arc(x,y,q,0,7);c.fill()},G[i%3])}
// waves, bottom left
both(c=>{c.save();c.beginPath();c.moveTo(0,N*.52);c.bezierCurveTo(N*.22,N*.46,N*.30,N*.74,N*.52,N*.80);c.bezierCurveTo(N*.66,N*.84,N*.72,N*.93,N*.78,N);c.lineTo(0,N);c.closePath();c.clip();const w=74;c.lineWidth=3.2;for(let y=0,k=0;y<N+w;y+=w*.5,k++)for(let x=-w+(k%2)*w;x<N+w;x+=2*w){c.save();c.globalCompositeOperation=c===g?'source-over':'source-over';const fs=c.fillStyle;c.fillStyle=c===m?'#000':'#0b090a';c.beginPath();c.arc(x,y,w,Math.PI,0);c.fill();c.fillStyle=fs;for(const q of[1,.76,.52,.28]){c.beginPath();c.arc(x,y,w*q-2,Math.PI,0);c.stroke()}c.restore()}c.restore();c.lineWidth=7;c.beginPath();c.moveTo(0,N*.52);c.bezierCurveTo(N*.22,N*.46,N*.30,N*.74,N*.52,N*.80);c.bezierCurveTo(N*.66,N*.84,N*.72,N*.93,N*.78,N);c.stroke()},G[0]);
// plum branch, top right
const line=(pts,w0,w1)=>both(c=>{for(let i=0;i<200;i++){const t=i/199,u=1-t,[a,b1,c1,d]=pts,x=u*u*u*a[0]+3*u*u*t*b1[0]+3*u*t*t*c1[0]+t*t*t*d[0],y=u*u*u*a[1]+3*u*u*t*b1[1]+3*u*t*t*c1[1]+t*t*t*d[1];c.beginPath();c.arc(x*N,y*N,(w0+(w1-w0)*t)*(1+.18*Math.sin(i*.35)),0,7);c.fill()}},G[2]);
line([[1.0,.10],[.86,.16],[.74,.14],[.60,.30]],17,8);line([[.60,.30],[.52,.40],[.46,.36],[.36,.44]],8,3);line([[.80,.15],[.72,.06],[.62,.10],[.52,.05]],9,3);line([[.70,.19],[.74,.30],[.80,.34],[.82,.47]],9,3);line([[.60,.30],[.60,.42],[.66,.48],[.64,.58]],6,2.5);
const plum=(x,y,q,a)=>{both(c=>{c.translate(x*N,y*N);c.rotate(a);for(let i=0;i<5;i++){c.save();c.rotate(i*Math.PI*.4);c.beginPath();c.arc(0,-q*.60,q*.46,0,7);c.fill();c.restore()}c.beginPath();c.arc(0,0,q*.5,0,7);c.fill()},G[1]);
for(const c of[g,m]){c.save();c.translate(x*N,y*N);c.rotate(a);c.strokeStyle=c.fillStyle=c===m?'#000':'#6b430c';c.lineWidth=q*.035;for(let i=0;i<5;i++){c.save();c.rotate(i*Math.PI*.4+Math.PI*.2);c.beginPath();c.moveTo(0,-q*.18);c.lineTo(0,-q*.62);c.stroke();c.restore();for(const d of[-.3,0,.3]){c.save();c.rotate(i*Math.PI*.4+d);c.beginPath();c.moveTo(0,0);c.lineTo(0,-q*(.42-.06*Math.abs(d)));c.stroke();c.beginPath();c.arc(0,-q*(.46-.06*Math.abs(d)),q*.045,0,7);c.fill();c.restore()}}c.restore()}};
[[.60,.30,92,.2],[.80,.15,78,.9],[.70,.21,62,1.6],[.40,.42,58,.4],[.82,.40,66,2.2],[.54,.07,54,1.1],[.64,.50,60,.7],[.92,.13,50,.1],[.49,.385,34,1.9]].forEach(a=>plum(...a));
[[.36,.45,17],[.83,.48,17],[.64,.585,16],[.50,.045,16],[.66,.09,15],[.76,.32,16],[.57,.41,15]].forEach(([x,y,q])=>both(c=>{c.beginPath();c.arc(x*N,y*N,q,0,7);c.fill()},G[1]));
return[g.canvas.toDataURL('image/png'),m.canvas.toDataURL('image/png')]});
['color','mask'].forEach((n,i)=>fs.writeFileSync(W+'/out/lid_'+n+'.png',Buffer.from(r[i].split(',')[1],'base64')));await b.close();
