import json,sys,os
from PIL import Image
import numpy as np
m=json.load(open('meta.json'));out='../site/assets/story';os.makedirs(out,exist_ok=True);J={};tot=0
W,H=720,624
for k,v in m.items():
    L=[Image.open(f'/tmp/art/{k}-{i}.png').convert('RGBA') for i in range(len(v['a']))]
    # still layers that follow one another become one
    A=[];N=[]
    for im,a in zip(L,v['a']):
        if A and a=='' and N[-1]=='':A[-1]=Image.alpha_composite(A[-1],im)
        else:A.append(im);N.append(a)
    S=Image.new('RGBA',(W,H*len(A)));o=[]
    for i,im in enumerate(A):
        im=im.resize((W,H),Image.LANCZOS);S.paste(im,(0,H*i));b=im.split()[3].point(lambda x:255 if x>90 else 0).getbbox();o.append([N[i],round((b[0]+b[2])/2/W*100),round(b[3]/H*100),round((b[1]+b[3])/2/H*100)])
    S.save(f'{out}/{k}.webp',quality=80,method=6,alpha_quality=80);tot+=os.path.getsize(f'{out}/{k}.webp');J[k]={'c':v['bg'],'l':o}
open('../site/js/story.js','w').write('// The paper pictures: colour of the bubble, then for each layer how it moves and where it stands (centre x, foot, centre y, in %).\nexport const STORY = {\n'+',\n'.join(f'  {k}: {json.dumps(v)}' for k,v in J.items())+'\n};\n')
print(tot/1e6,max((os.path.getsize(f'{out}/{k}.webp'),k) for k in m))
# washi for the bubble, tiles without a seam
rng=np.random.default_rng(4);n=256
def noise(fx,fy):
    F=np.fft.fft2(rng.normal(size=(n,n)));y=np.fft.fftfreq(n)[:,None]*n;x=np.fft.fftfreq(n)[None]*n
    q=np.fft.ifft2(F*np.exp(-(x/fx)**2-(y/fy)**2)).real;return q/q.std()
q=noise(9,60)*.5+noise(60,12)*.4+noise(90,90)*.3
a=np.clip(-q*9+4,0,40);w=np.zeros((n,n,4),np.uint8);w[...,0]=90;w[...,1]=50;w[...,2]=20;w[...,3]=a
Image.fromarray(w).save('../site/assets/story/washi.webp',lossless=True)
