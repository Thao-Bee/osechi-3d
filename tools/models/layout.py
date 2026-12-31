import os; W=os.environ['OSECHI']
"""positions written by tiers2.py -> site/js/layout.js"""
import json
d = {}
for t in (1, 2, 3): d.update(json.load(open(f'{W}/out/lay{t}.json')))
open(W+'/site/js/layout.js', 'w').write('// where each dish sits in its box (cm, degrees); written by tools/models/layout.py\nexport const LAYOUT = '+json.dumps(d, indent=1)+';\n')
