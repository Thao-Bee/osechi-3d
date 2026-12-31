"""every dish: which pieces, where the cook puts them, then the solver lets them settle on a flat floor"""
from rest import *
D = {}
def add(n, it, w, **k): D[n] = dict(it=it, w=w, **k)
r = np.random.default_rng(4)
add('tazukuri', [(i % 7, T(r.normal()*.10, [-2.3, -1.55, -.8, -.05, .7, 1.45, 2.2][i % 7]*(1-.12*(i//7))+r.normal()*.06, .3+.5*(i//7))@R('z', 8+r.normal()*8+(180 if r.random() < .3 else 0))@R('x', 80+r.normal()*8)) for i in range(35)], (2.98, 2.95), gap=16, mu=.45, hold=.002, hold2=.0, relax=.4, ncon=3, iters=10, walls=True)
add('kinton', [(0, np.eye(4))], (3, 3), bowl=True)
add('kuromame', [(i % 7, T(*[(-1.5+.95*(i % 4)+.2*((i//4) % 2)), -1.4+.95*((i//4) % 4), 1.0+1.0*(i//16)])@R('z', r.random()*360)@R('x', r.normal()*30)) for i in range(52)], (3, 3), bowl=True, gap=8, mu=.25, hold=.0, iters=14, npts=220, tail=420, ncon=1, relax=.5, w0=(2.2, 2.2), z0=.345)
def lean(R_, H, th, x0, mid):
    """slices like fallen dominoes: the first lies flat, every next one has its lower edge on the table and leans on the one before"""
    out = [(x0, H/2 if mid else 0., 0.)]; e = x0+R_
    for i, t in enumerate(th): t_ = math.radians(t); e += H/math.tan(t_) if i == 0 else H/math.sin(t_); e += .04; o = H/2 if mid else 0; out.append((e-R_*math.cos(t_)+o*math.sin(t_), R_*math.sin(t_)+o*math.cos(t_)+.02, t))
    return out
add('datemaki', [(i, T(x, [.05, -.05, .08, -.04][i], z)@R('y', t)@R('z', [100, 205, 20, 290][i])) for i, (x, z, t) in enumerate(lean(2.68, 1.72, (42, 47, 50), -3.25, True))], (6.2, 3.25), mu=1.2, gap=70, first=True, hold2=.004)
add('konbumaki', [(i, T([-1.32, 1.32, .05][i], [.1, -.12, .06][i], [1.4, 1.4, 3.75][i])@R('z', [-2, 2, 4][i])) for i in range(3)], (3.75, 3.25))
add('kamaboko', [(i, T(-2.45+4.92*(i//4)+[.05, -.04, .03, 0][i % 4], 2.05-1.32*(i % 4)-.08*(i//4), .12)@R('z', [1.5, -1, 0, -2][i % 4])@R('x', [-6, -12, -15, -17][i % 4])) for i in [0, 1, 2, 3]]+[(4+(i+1) % 4, T(2.47+[.05, -.04, .03, 0][i % 4], 1.97-1.32*(i % 4), .12)@R('z', [-1.5, 1, 1, 2][i % 4])@R('x', [-6, -12, -15, -17][i % 4])) for i in range(4)], (5.0, 3.35))
add('kazunoko', [(0, T(-.1, 2.05, .75)@R('z', 7)@R('x', 10)), (1, T(.1, .0, .85)@R('z', -4)@R('x', 14)), (2, T(-.1, -2.05, .85)@R('z', 4)@R('x', 12)), (3, T(.25, .95, 1.95)@R('z', -6)@R('x', 10)), (4, T(-.2, -1.05, 1.95)@R('z', 9)@R('x', 8))], (4.6, 3.35), mu=.9)
add('buri', [(i, T([.1, -.15, .1, -.1][i], 3.1-i*2.3, 1.5+i*.75)@R('z', [-3, 4, -2, 3][i])@R('x', [14, 27, 30, 30][i])) for i in range(4)], (4.2, 6.2))
def eb(i):
    from pipe import src
    k = [0, 1, 2, 3, 1][i]; M0 = R('x', [82, 80, 84, 80, 86][i]); m = src('ebi', k); q = m.V[::9]@M0[:3, :3].T; c = (q.min(0)+q.max(0))/2
    return (k, T([.10, -.1, .08, 0, .15][i], (i-2)*2.3, .1+.45*i)@R('z', [-22, -13, -21, -16, -11][i])@T(-c[0], -c[1], -q[:, 2].min())@M0)
add('ebi', lambda: [eb(i) for i in range(5)], (5.62, 6.35), mu=1.1, iters=12, npts=900, tail=500)
add('namasu', [(0, np.eye(4))], (3, 3))
add('renkon', [(i, T(x, [.05, -.1, .08, -.05, .06, 0][i], z)@R('y', t)@R('z', [0, 30, 75, 10, 50, 95][i])) for i, (x, z, t) in enumerate(lean(2.72, .88, (34, 41, 45, 47), -2.7, False))], (6.6, 3.0), mu=1.2, first=True, hold2=.004)
add('satoimo', [(0, T(-1.9, 1.6, 1.3)@R('z', 10)), (1, T(1.7, 1.7, 1.3)@R('z', 40)), (2, T(-1.7, -1.7, 1.3)@R('z', 24)), (3, T(1.9, -1.6, 1.3)@R('z', 50)), (4, T(-1.3, .3, 3.35)@R('z', 12)@R('x', -8)), (5, T(1.7, .1, 3.4)@R('z', 44)@R('x', 10))], (4.1, 3.4))
add('kuwai', [(0, T(-1.65, 1.5, 1.25)@R('z', 150)), (1, T(1.6, 1.65, 1.25)@R('z', 20)), (2, T(-1.55, -1.7, 1.25)@R('z', -25)), (3, T(1.7, -1.55, 1.25)@R('z', 15))], (3.3, 3.18))
add('ninjin', [(0, T(-2.95, 1.42, .02)@R('z', 10)), (1, T(1.0, 1.42, .02)@R('z', 50)), (2, T(-.97, -1.5, .02)@R('z', 24)), (3, T(2.95, -1.5, .02)@R('z', 64)), (4, T(-1.0, .45, 1.45)@R('z', 80)@R('x', 4)), (5, T(2.2, .1, 1.5)@R('z', 5)@R('x', -4)), (6, T(-2.75, -1.35, 1.6)@R('z', 48)@R('y', 6)), (7, T(-3.3, 1.95, 1.62)@R('z', 33)@R('x', 8)), (0, T(1.2, -2.05, 2.2)@R('z', 75)@R('x', -6))], (5.0, 3.22), mu=.95, hold=.02, hold2=.06)
add('kinkan', [(0, T(-1.55, 1.25, 1.1)@R('z', 30)@R('x', 72)), (1, T(1.45, 1.35, 1.1)@R('z', -40)@R('x', 80)), (2, T(-1.35, -1.35, 1.1)@R('z', 70)@R('x', 60)), (3, T(1.6, -1.2, 1.1)@R('z', 10)@R('x', 35)), (4, T(.05, .05, 3.0)@R('z', 25)@R('x', 65))], (3.2, 3.0))
add('gobo', [(i % 7, T(-4.05+(i if i < 8 else i-8+.55)*1.15, r.normal()*.10, .55 if i < 8 else 1.6)@R('z', 90+4*r.normal()+(180 if r.random() < .5 else 0))@R('x', 360*r.random())) for i in range(14)], (4.55, 1.95), mu=.95, hold=.02, hold2=.06, gap=18)
add('kinusaya', [(0, T(-.72, .1, .25)@R('z', 84)@R('x', 6)), (1, T(.62, -.15, .3)@R('z', 98)@R('x', -4)), (2, T(-.15, .25, .75)@R('z', 78)@R('x', 10)), (3, T(.35, -.2, 1.15)@R('z', 104)@R('x', -8)), (4, T(-.2, .05, 1.6)@R('z', 90)@R('x', 4))], (1.35, 3.0), mu=.9, hold=.02, hold2=.05)
add('shiitake', [(0, T(-2.45, 1.75, .35)), (1, T(2.5, 1.7, .35)@R('z', 30)), (2, T(-2.35, -1.55, 1.3)@R('x', 20)@R('y', -4)@R('z', 40)), (3, T(2.45, -1.5, 1.3)@R('x', 19)@R('y', 5)@R('z', 20)), (4, T(.1, .3, 2.5)@R('x', 14)@R('z', 70))], (5.1, 4.2))
def items(n): it = D[n]['it']; return it() if callable(it) else it
def solid(m, h=.055, shell=.05, pad=.35):
    """distance field of an open or overlapping body: everything the outside cannot reach is inside"""
    from scipy.ndimage import label, distance_transform_edt; import trimesh
    lo = m.V.min(0)-pad; n = np.ceil((m.V.max(0)+pad-lo)/h).astype(int)+1; g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)*h+lo; p, _ = trimesh.sample.sample_surface(trimesh.Trimesh(m.V, m.F, process=False), 400000, seed=1)
    d = cKDTree(p).query(g, workers=-1)[0].reshape(n); lab, _ = label(d > shell); out = lab == lab[0, 0, 0]; e = distance_transform_edt(~out)*h; return lo, h, np.where(out, d-shell*.5, -np.maximum(e-h*.5, .0)-shell*.5).astype(np.float32)
def proxy(F):
    from skimage.measure import marching_cubes; lo, h, Dd = F; v, f, _, _ = marching_cubes(Dd, 0.); return outward(Mesh(v*h+lo, f))
def shell(m):
    """a prawn rests on its shell and tail; soft legs and feelers give way"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; n = len(m.V); l = connected_components(coo_matrix((np.ones(2*len(m.F)), (np.r_[m.F[:, 0], m.F[:, 1]], np.r_[m.F[:, 1], m.F[:, 2]])), shape=(n, n)), directed=False)[1]; keep = np.bincount(l)[l] >= 10000; f = m.F[keep[m.F[:, 0]]]; u, i = np.unique(f, return_inverse=True); return Mesh(m.V[u], i.reshape(-1, 3))
def body(n, k):
    """(closed light mesh for contact, its distance field), kept on disk"""
    p = f'{O3}/{n}_{k}_body.pkl'
    if not os.path.exists(p):
        mod = importlib.import_module(n)
        if getattr(mod, 'OPEN', 0) or n in ('namasu', 'kinton', 'konbumaki'): F = solid(src(n, k) if n != 'ebi' else shell(src(n, k))); m = proxy(F)
        else: m = lowmesh(n, k, mod.TRIS); F = field(m)
        pickle.dump((m, F), open(p, 'wb'))
    return pickle.load(open(p, 'rb'))
def bowl():
    """small white porcelain dish for the beans"""
    hx = 2.95; z = [(0, .32), (1.6, .34), (2.3, .55), (2.62, 1.2), (2.72, 2.2), (2.80, 2.95), (2.86, 3.02), (2.93, 3.02), (2.98, 2.94), (2.93, 2.1), (2.82, 1.1), (2.45, .30), (2.1, .16), (2.0, .0), (1.85, .0), (1.75, .10), (0, .12)]; from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d; z = np.array(z); t_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]; p = PchipInterpolator(t_, z)(np.linspace(0, t_[-1], 260)); p = gaussian_filter1d(p, 1.6, axis=0, mode='nearest'); p[0, 0] = p[-1, 0] = 0; nv = 420; nu = len(p)
    def f(u, v): a = 2*np.pi*v; q = np.interp(u, np.linspace(0, 1, nu), np.maximum(p[:, 0], 0)); c, s = np.abs(np.cos(a)), np.abs(np.sin(a)); n = 2+2.2*smooth(.6, 2.6, q); r_ = (c**n+s**n)**(-1/n); return np.stack([q*r_*np.cos(a), q*r_*np.sin(a), np.interp(u, np.linspace(0, 1, nu), p[:, 1])], 1)
    m = outward(surf(f, nu, nv, wrap_v=True)); P = m.V; m.displace(.02*fbm(P, .5, 2)*np.where((m.u < .01) | (m.u > .99), 0, 1)); m.C = mix(srgb('#ebe8e0'), srgb('#dfdbd0'), np.clip(.5+fbm(P, .7, 3), 0, 1)); m.R[:] = .12; return m
def go(n):
    t = time.time(); c = D[n]; it = items(n); B = [body(n, k) for k, _ in it]; ms = [b[0] for b in B]; F = [b[1] for b in B]; Ms = [M for _, M in it]; w = c['w']; w_ = c.get('w0', w); pl = boxplanes(-w_[0], -w_[1], w_[0], w_[1], c.get('z0', 0)); gap = c.get('gap', 50); mu = c.get('mu', .7); hold = c.get('hold', .03); N = len(ms); fixed = ()
    if N == 1: Ms = [np.eye(4) if c.get('bowl') else T(0, 0, -src(n, 0).V[:, 2].min())]; pickle.dump(dict(it=[(it[0][0], Ms[0])], bowl=c.get('bowl', False)), open(f'{O3}/{n}_set.pkl', 'wb')); print(n, 'one body'); return
    st = [i*gap for i in range(N)]
    if c.get('bowl'):
        bm = bowl(); p = f'{O3}/bowl.pkl'
        if not os.path.exists(p): reset(); lo = decimate(bm, 9000); pickle.dump((lo, field(lo, h=.05)), open(p, 'wb'))
        lo, bf = pickle.load(open(p, 'rb')); ms.append(lo); F.append(bf); Ms.append(np.eye(4)); fixed = (N,); st.append(0)
    if c.get('first'): fixed = (0,)
    kw = dict(mu=mu, F=F, fixed=fixed, npts=c.get('npts', 420 if N < 12 else 130), iters=c.get('iters', 6), ncon=c.get('ncon', 5), relax=c.get('relax', .6))
    M1 = rest(ms, Ms, pl, steps=N*gap+c.get('tail', 260), start=st, hold=hold, **kw)
    z = [[0, 0, 1, c.get('z0', 0)]] if not c.get('walls') else pl; M2 = rest(ms, M1, z, steps=260 if not c.get('bowl') else 420, start=[0]*len(ms), hold=c.get('hold2', .02), **({**kw, 'damp': .88, 'iters': 20} if c.get('bowl') else kw))     # without the walls it still has to stand
    M2 = rest(ms, M2, z, steps=60, start=[0]*len(ms), hold=0., **{**kw, 'mu': .1, 'g': 0., 'damp': 0., 'iters': 24, 'slack': .002})      # last touch: whatever still shares space is eased apart
    mv = max(np.linalg.norm(a[:3, 3]-b[:3, 3]) for a, b in zip(M1, M2)); W = np.concatenate([m.V@M[:3, :3].T+M[:3, 3] for m, M in zip(ms, M2)]); print(n, 'moved without walls %.2f' % mv, 'box', W.min(0).round(2), W.max(0).round(2), 'zone', w); q = cuts(ms, M2, F, tol=.03)
    pickle.dump(dict(it=[(k, M) for (k, _), M in zip(it, M2)], bowl=c.get('bowl', False), cut=q[:9]), open(f'{O3}/{n}_set.pkl', 'wb')); print(n, 'done %.0fs' % (time.time()-t), flush=True)
def picture(names, path):
    """plain clay look at the settled heaps"""
    for n in names:
        s = pickle.load(open(f'{O3}/{n}_set.pkl', 'rb')); mod = importlib.import_module(n); P = [(src(n, k).xf(M), mod.SSS, .5) for k, M in s['it']]
        if s.get('bowl'): P.append((bowl(), (.2, (1, .9, .8), .2), .5))
        render(P, f'{path}_{n}.jpg', ((8, 50), (100, 18), (190, 30)), 420, 24, rig=True, ex=.6, floor=(.05, .048, .045), zoom=1.05)
if __name__ == '__main__':
    if sys.argv[1] == 'pic': picture(sys.argv[2:], 'h')
    else: [go(n) for n in sys.argv[1:]]
