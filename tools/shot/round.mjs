// eight directions of one thing on one sheet: node round.mjs name out [zoom] [w h]
import {execFileSync} from 'child_process';const [,,n,out,z='1.05',w='1600',h='1500']=process.argv;const a=/^tier/.test(n)?[[0,57],[-40,40],[40,40],[90,40],[180,40],[-90,40],[0,30],[0,85],[20,57]]:[[0,45],[45,25],[90,12],[135,25],[180,45],[225,12],[270,25],[315,12],[0,88]];
execFileSync('node',['v2.mjs',a.map(([x,y])=>`${n}:${x}:${y}:${z}:w`).join(','),out,w,h,'3','v3/out/raw','1.22'],{stdio:'inherit'});
