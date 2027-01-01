// every dish, three languages: pictures of the bubble and a check for overlaps and cut text
const W=process.env.OSECHI;
import {open} from W+'/shot/serve.mjs';const [,,size,out,langs='vi,ja,en',every='']=process.argv;const [w,h]=size.split('x').map(Number);const S=await open(W);const c=await S.b.newContext({viewport:{width:w,height:h},hasTouch:w<900,isMobile:w<900,reducedMotion:'reduce'});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(S.url+'site/?lang=vi#tazukuri');await p.waitForFunction(()=>window.osechi?.ready&&!osechi.busyNow,null,{timeout:90000});await p.waitForTimeout(800);
const ids=await p.evaluate(async()=>(await import('./js/text.js')).DISHES.map(d=>d.id));let bad=0;
for(const lg of langs.split(',')){await p.evaluate(k=>document.querySelector(`#langs [lang=${k}]`).click(),lg);
 for(const id of ids){await p.evaluate(i=>{location.hash=i},id);await p.waitForTimeout(250);await p.waitForFunction(()=>!osechi.busyNow&&document.getElementById('say').classList.contains('on'));await p.evaluate(()=>Promise.all([...document.querySelectorAll('.pic i i')].map(e=>{const i=new Image();i.src=e.style.backgroundImage.slice(5,-2);return i.decode()})));await p.waitForTimeout(120);
  const r=await p.evaluate(()=>{const R=e=>e.getBoundingClientRect(),s=R(document.getElementById('say')),q=osechi.spot(),o=[],hit=(a,b)=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom;if(s.left<0||s.right>innerWidth||s.top<0||s.bottom>innerHeight)o.push('off screen');
   if(innerWidth>=900||innerHeight<=520?s.left<q.right-2:s.top<q.bottom-2)o.push('over the plate by '+Math.round(q.right-s.left)+'/'+Math.round(q.bottom-s.top));for(const k of ['bar','zoom'])for(const e of k==='bar'?document.getElementById(k).querySelectorAll('button'):[document.getElementById(k)])if(hit(s,R(e)))o.push('over '+(e.id));
   const wd=document.getElementById('words');if(wd.scrollWidth>wd.clientWidth+1)o.push('text wide');const m=R(document.getElementById('more')),c={left:m.left+8,right:m.right-8,top:m.top+8,bottom:m.bottom-8};for(const e of document.querySelectorAll('.who h2,.read,.wish,.line')){const g=document.createRange();g.selectNodeContents(e);for(const b of g.getClientRects())if(hit(b,c))o.push('button on text')}
   if(wd.scrollHeight>wd.clientHeight+1)o.push('text cut');return [o.join(', '),Math.round(s.height)]});
  if(r[0]){bad++;console.log(lg,id,r[0],r[1])}
  if(out!=='-'&&(lg===langs.split(',')[0]||every))await p.screenshot({path:`/tmp/${out}-${lg}-${id}.jpg`,type:'jpeg',quality:86});}}
console.log(size,'bad',bad);await S.close();
