import os; W=os.environ['OSECHI']
import json
src=open(W+'/tiers.py').read(); C6=6.6
ns={'C6':6.6};exec(src[src.index('LAYOUT = {'):src.index('def extras')],ns);L=ns['LAYOUT'];A=ns['ALSO'];f=lambda v:dict(x=round(v[0],3),y=.58,z=round(-v[1],3),r=v[2],s=v[3])
json.dump({n:dict(tier=t,**f(v),**({'also':[f(a) for a in A[n]]} if n in A else {})) for t,d in L.items() for n,v in d.items()},open(W+'/site/js/layout.json','w'))
d=json.load(open(W+'/site/js/layout.json')); open(W+'/site/js/layout.js','w').write('// where each dish sits in its tier (cm, degrees); written by tools/models/layout.py\nexport const LAYOUT = '+json.dumps(d,indent=1)+';\n')
