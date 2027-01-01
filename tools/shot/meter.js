// counts what the page really asks the graphics card and the picture decoder to hold (bytes), now and at the worst moment
(()=>{const M=window.__mem={tex:0,buf:0,rt:0,bmp:0,peak:0,parts:null,canvas:0,ntex:0};const note=()=>{const s=M.tex+M.buf+M.rt+M.bmp+M.canvas;if(s>M.peak){M.peak=s;M.parts={tex:M.tex,buf:M.buf,rt:M.rt,bmp:M.bmp,canvas:M.canvas}}};
const G=WebGL2RenderingContext.prototype,T=new WeakMap(),B=new WeakMap(),R=new WeakMap();let units={},unit=0,rb=null,bufs={};
const bpp=(g,f)=>({[g.RGBA8]:4,[g.SRGB8_ALPHA8]:4,[g.RGBA16F]:8,[g.RGBA32F]:16,[g.R8]:1,[g.RG8]:2,[g.DEPTH_COMPONENT24]:4,[g.DEPTH24_STENCIL8]:4,[g.DEPTH_COMPONENT16]:2,[g.R11F_G11F_B10F]:4,[g.RGBA]:4,[g.R16F]:2,[g.RG16F]:4,[g.R32F]:4,[g.DEPTH_COMPONENT32F]:4})[f]||4;
const w=(n,f)=>{const o=G[n];G[n]=function(...a){const r=o.apply(this,a);f(this,a,r);note();return r}};
w('activeTexture',(g,a)=>unit=a[0]);w('bindTexture',(g,a)=>units[unit+':'+(a[0]===g.TEXTURE_2D?'2':a[0]===g.TEXTURE_CUBE_MAP?'c':'x')]=a[1]);
const cur=(g,t)=>units[unit+':'+(t===g.TEXTURE_2D?'2':t===g.TEXTURE_2D_ARRAY||t===g.TEXTURE_3D?'x':'c')];const set=(t,s)=>{if(!t)return;const p=T.get(t)||0;if(!p&&s)M.ntex++;M.tex+=s-p;T.set(t,s)};
w('texStorage2D',(g,a)=>{let s=0,x=a[3],y=a[4];for(let i=0;i<a[1];i++){s+=x*y*bpp(g,a[2]);x=Math.max(1,x>>1);y=Math.max(1,y>>1)}set(cur(g,a[0]),s*(a[0]===g.TEXTURE_CUBE_MAP?6:1))});
w('texImage2D',(g,a)=>{if(a[1]!==0)return;const x=a.length>6?a[3]:a[5].width,y=a.length>6?a[4]:a[5].height;set(cur(g,a[0]),x*y*bpp(g,a[2]))});w('generateMipmap',(g,a)=>{const t=cur(g,a[0]);if(t&&!t.__m&&!t.__st){}});
w('deleteTexture',(g,a)=>{if(a[0]){const p=T.get(a[0])||0;M.tex-=p;if(p)M.ntex--;T.delete(a[0])}});
w('bindBuffer',(g,a)=>bufs[a[0]]=a[1]);w('bufferData',(g,a)=>{const b=bufs[a[0]];if(!b)return;const s=typeof a[1]==='number'?a[1]:a[1].byteLength;M.buf+=s-(B.get(b)||0);B.set(b,s)});w('deleteBuffer',(g,a)=>{if(a[0]){M.buf-=B.get(a[0])||0;B.delete(a[0])}});
w('bindRenderbuffer',(g,a)=>rb=a[1]);const rs=(s)=>{if(rb){M.rt+=s-(R.get(rb)||0);R.set(rb,s)}};w('renderbufferStorage',(g,a)=>rs(a[2]*a[3]*bpp(g,a[1])));w('renderbufferStorageMultisample',(g,a)=>rs(a[1]*a[3]*a[4]*bpp(g,a[2])));w('deleteRenderbuffer',(g,a)=>{if(a[0]){M.rt-=R.get(a[0])||0;R.delete(a[0])}});
// pictures: an ImageBitmap lives until it is closed
const c0=window.createImageBitmap,cl=ImageBitmap.prototype.close;window.createImageBitmap=async(...a)=>{const b=await c0(...a);b.__s=b.width*b.height*4;M.bmp+=b.__s;note();return b};ImageBitmap.prototype.close=function(){if(this.__s){M.bmp-=this.__s;this.__s=0}cl.call(this)};
// the picture on screen: colour and depth, 4 samples when smoothed, plus what is shown
const gc=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){const g=gc.call(this,t,o);if(t==='webgl2'&&this.id==='stage'){const c=this,aa=o?.antialias!==false;const up=()=>{M.canvas=c.width*c.height*((aa?4*8:8)+8);note()};new MutationObserver(up).observe(c,{attributes:true});up()}return g};
window.__mb=()=>{const f=o=>o&&Object.fromEntries(Object.entries(o).map(([k,v])=>[k,+(v/1048576).toFixed(1)]));const n={tex:M.tex,buf:M.buf,rt:M.rt,bmp:M.bmp,canvas:M.canvas};return{now:+((n.tex+n.buf+n.rt+n.bmp+n.canvas)/1048576).toFixed(0),peak:+(M.peak/1048576).toFixed(0),at:f(n),peakAt:f(M.parts),ntex:M.ntex}}})();
