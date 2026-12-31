"""quick photographic look at two or three loose pieces of a dish"""
from pipe import *
n = sys.argv[1]; mod = importlib.import_module(n); ks = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '01')]; ms = []; x = 0
for k in ks: m = mod.piece(k); 'OPEN' in dir(mod) or closed(m, n+str(k)); w = np.ptp(m.V[:, 0]); m = m.xf(T(x-m.V[:, 0].min(), 0, -m.V[:, 2].min())); x += w+.25; ms.append(m)
render([(m, mod.SSS, .5) for m in ms], f'v_{n}.jpg', ((8, 48), (150, 20)), 520, 40, rig=True, ex=.6, floor=(.05, .048, .045), zoom=1.15)
