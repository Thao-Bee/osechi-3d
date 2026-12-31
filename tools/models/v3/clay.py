"""quick look at the settled heaps with the light contact bodies"""
from sets import *
from PIL import Image
ns = sys.argv[1:]; ims = []
for n in ns:
    s = pickle.load(open(f'{O3}/{n}_set.pkl', 'rb')); P = []
    for i, (k, M) in enumerate(s['it']): m, _ = body(n, k); m = m.xf(M); c = np.array(importlib.import_module('colorsys').hsv_to_rgb((i*.31) % 1, .45, .6)); P.append((Mesh(m.V, m.F, c, .5), (0, (1, 1, 1), .1), .3))
    if s.get('bowl'): b = pickle.load(open(f'{O3}/bowl.pkl', 'rb'))[0]; P.append((Mesh(b.V, b.F, (.8, .8, .8), .3), (0, (1, 1, 1), .1), .3))
    render(P, f'/tmp/c_{n}.jpg', ((8, 48), (95, 15), (185, 30)), 300, 6, rig=True, ex=.9, floor=(.2, .2, .2), zoom=1.05); ims.append(Image.open(f'/tmp/c_{n}.jpg'))
c = 2; W = Image.new('RGB', (900*c, 300*((len(ims)+c-1)//c)))
for i, m in enumerate(ims): W.paste(m, ((i % c)*900, (i//c)*300))
W.save('/tmp/clay.jpg', quality=90)
