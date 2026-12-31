// node site.mjs WxH@dpr out lang hash[,hash...]
const W=process.env.OSECHI;
import {open} from './serve.mjs';const [,,size,out,lang,...hs]=process.argv;const [,w,h,d]=/(\d+)x(\d+)@?([\d.]*)/.exec(size);
const S=await open(W+'/site');const c=await S.b.newContext({viewport:{width:+w,height:+h},deviceScaleFactor:+(d||1),hasTouch:+w<900,isMobile:+w<900,reducedMotion:'reduce'});const p=await c.newPage();const logs=[],T0=Date.now();p.on('console',m=>['error','warning'].includes(m.type())&&logs.push(m.type()+' '+m.text().slice(0,600)));p.on('console',m=>m.type()==='log'&&console.log(m.text()));p.on('pageerror',e=>logs.push('ERR '+e.message+(e.stack||'').slice(0,300)));p.on('requestfailed',r=>logs.push('FAIL '+r.url()));
await p.goto(S.url+'?time&lang='+lang+(hs[0]==='-'?'':'#'+hs[0]));await p.waitForFunction(()=>window.osechi?.ready||!document.getElementById('fail').hidden,null,{timeout:80000}).catch(()=>logs.push('TIMEOUT'));
console.log('ready',((Date.now()-T0)/1000).toFixed(1));for(const x of hs){await p.evaluate(x=>{location.hash=x==='-'?'':x},x);await p.waitForTimeout(400);await p.waitForFunction(()=>!window.osechi.moving,null,{timeout:30000}).catch(()=>logs.push('MOVING'));await p.waitForTimeout(300);await p.screenshot({path:`${out}-${x==='-'?'home':x}.jpg`,type:'jpeg',quality:88})}
console.log(logs.join('\n')||'clean');await S.close();
