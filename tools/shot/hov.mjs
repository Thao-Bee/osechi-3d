// light under the pointer: node hov.mjs dir out hash x,y ...   (x,y in parts of the window)
const W=process.env.OSECHI;
import {open} from './serve.mjs';const [,,dir,out,hash,...pts]=process.argv;const S=await open(W);const c=await S.b.newContext({viewport:{width:1200,height:760}});const p=await c.newPage();const log=[];p.on('console',m=>m.type()==='error'&&log.push(m.text().slice(0,900)));p.on('pageerror',e=>log.push('ERR '+e.message));
await p.goto(S.url+dir+'?lang=vi#'+hash);await p.waitForFunction(()=>window.osechi?.ready&&!osechi.busyNow,null,{timeout:80000});await p.waitForTimeout(2500);let i=0;
for(const q of pts){const [x,y]=q.split(',').map(Number);await p.mouse.move(x*1200-3,y*760);await p.waitForTimeout(120);await p.mouse.move(x*1200,y*760);await p.waitForTimeout(1500);console.log(q,await p.evaluate(()=>{const t=document.getElementById('tag');return (t.hidden?'-':t.textContent)+' '+Object.keys(osechi.dishes).filter(k=>osechi.dishes[k].glow>.05).join()}));await p.screenshot({path:`${out}-${i++}.jpg`,type:'jpeg',quality:88})}
console.log(log.join('\n')||'clean');await S.close();
