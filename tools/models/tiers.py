"""Lacquer boxes, lid, dividers, leaves; packs the dishes and computes in-box occlusion."""
import sys, pickle, math, os
from lib import *
from pack import *
import dish_glb
O = OUT; HALF = 9.9; WALL = .62; H = 5.6; FL = .55      # inside half-width, wall, outer height, floor thickness (cm)
def rr(a, hw, rad, p=4.):
    """rounded square radius at angle a"""
    c, s = np.abs(np.cos(a)), np.abs(np.sin(a)); lo = np.minimum(c, s); hi = np.maximum(c, s); r0 = hw/hi
    k = hw-rad; # corner arc
    b = k*(c+s); disc = b*b-(2*k*k-rad*rad); corner = (b+np.sqrt(np.maximum(disc, 0))); x = r0*c; y = r0*s; return np.where((x > k) & (y > k), corner, r0)
def ring_sweep(prof, na=8, corner=10):
    """prof: list of (half width, z, corner radius)"""
    an = []
    for q in range(4):
        base = q*np.pi/2; an += list(base+np.linspace(-np.pi/4, np.pi/4, 26, endpoint=False))
    an = np.array(an); extra = []
    for q in range(4): extra += list(np.pi/4+q*np.pi/2+np.linspace(-.13, .13, 21))
    an = np.unique(np.round(np.concatenate([an % (2*np.pi), np.array(extra) % (2*np.pi)]), 5))
    V = []; 
    for hw, z, rad in prof: r = rr(an, hw, rad); V.append(np.stack([r*np.cos(an), r*np.sin(an), 0*an+z], 1))
    V = np.concatenate(V); m = Mesh(V, grid_faces(len(prof), len(an), False, True)); return m, len(an)
def plate(hw, z, rad, n=60, up=True):
    x = np.linspace(-1, 1, n); X, Y = np.meshgrid(x, x, indexing='ij'); X = X.ravel(); Y = Y.ravel(); V = np.stack([X*hw, Y*hw, 0*X+z], 1); F = grid_faces(n, n); m = Mesh(V, F if up else F[:, ::-1]); return m
BLACK, VERM, GOLDL = srgb('#0b090a'), srgb('#b0190b'), srgb('#e2a53a')
def crisp(ms):
    return ms
def box(z0=0):
    o = HALF+WALL
    parts = []
    def seg(prof, col):
        m, _ = ring_sweep(prof); m.F = m.F[:, ::-1]
        parts.append((m, col))
    seg([(o-.55, 0, 1.2), (o-.5, .0, 1.25), (o-.42, .05, 1.3), (o-.40, .30, 1.3)], BLACK)       # foot
    seg([(o-.40, .30, 1.3), (o-.14, .32, 1.4), (o-.04, .38, 1.45), (o, .50, 1.5), (o, 1.6, 1.5), (o, 3.2, 1.5), (o, H-.42, 1.5)], BLACK)
    seg([(o, H-.42, 1.5), (o, H-.14, 1.5), (o-.03, H-.05, 1.48), (o-.10, H, 1.45)], GOLDL)
    seg([(o-.10, H, 1.45), (HALF+.12, H, 1.05), (HALF+.03, H-.04, 1.0), (HALF, H-.12, 1.0)], BLACK)
    zs = np.linspace(H-.12, FL+.35, 9); seg([(HALF, z, 1.0) for z in zs]+[(HALF-.03, FL+.18, 1.0), (HALF-.12, FL+.06, .95), (HALF-.30, FL, .85)], VERM)
    fl = plate(HALF-.02, FL, 1, 64); q = np.abs(fl.V[:, :2]).max(1) > HALF-.9; parts.append((fl, VERM)); parts.append((plate(o-.6, .30, 1, 6, False), BLACK))
    out = []
    for m, c in parts: m.C[:] = c; m.R[:] = 1; out.append(m)
    b = join(out); gold = join([m for (m, c) in parts if c is GOLDL]); return join([m for (m, c) in parts if c is BLACK]), gold, join([m for (m, c) in parts if c is VERM])
def divider(x0, y0, x1, y1, h=3.0):
    d = np.array([x1-x0, y1-y0]); L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); t = .11
    pr = [(-t, 0), (-t, h*.5), (-t, h-.07), (-t*.5, h), (t*.5, h), (t, h-.07), (t, h*.5), (t, 0)]; nl = 40; s = np.linspace(0, L, nl); V = []
    for q, z in pr: V.append(np.stack([x0+d[0]*s+n[0]*q, y0+d[1]*s+n[1]*q, 0*s+z+FL], 1))
    m = Mesh(np.concatenate(V), grid_faces(len(pr), nl)); 
    if (m.normals()[:nl]@np.r_[n, 0]).mean() > 0: m.F = m.F[:, ::-1]
    top = m.V[:, 2] > FL+h-.12; m.C[:] = BLACK; return m, top
def flat_faces(m):
    """split vertices by face direction so hard edges stay crisp"""
    fn = np.cross(m.V[m.F[:, 1]]-m.V[m.F[:, 0]], m.V[m.F[:, 2]]-m.V[m.F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]+1e-12
    return fn
def leaf(L, W, seed=0, bend=.15, cup=.18, kind='bamboo', nu=60, nv=17):
    r = np.random.default_rng(seed)
    def f(u, v):
        w = W*np.sin(np.pi*np.clip(u, 0, 1)**(.62 if kind == 'bamboo' else .8))**(.75)*(v*2-1)+0*u; x = (u-.5)*L
        return np.stack([x, w, cup*(np.abs(v*2-1)**1.5)*W-bend*L*(u-.45)**2*2+.02*np.sin(u*14+v*5+seed)], 1)
    m = surf(f, nu, nv); v = (m.v-.5)*2; vein = .5+.5*np.sin(v*(38 if kind == 'bamboo' else 9)+(0 if kind == 'bamboo' else m.u*60*np.sign(v)*0)); mid = np.exp(-(v/.06)**2)
    c = mix(srgb('#1c4a18'), srgb('#467f2b'), np.clip(.35+.25*vein+.7*fbm(m.V, .7, 3, seed=seed), 0, 1)); c = mix(c, srgb('#93b063'), .7*mid); m.C = c; m.R[:] = .4; return m
def nanten(seed, sc=1.):
    r = np.random.default_rng(seed); ms = []; st = tube(spline([(0, 0, 0), (1.4, .1, .35), (2.9, -.1, .4), (4.2, .1, .25)], 24), np.linspace(.055, .03, 24), nv=6); st.C[:] = srgb('#7a3b22'); ms.append(st)
    for i, (x, sd) in enumerate([(1.0, 1), (1.3, -1), (2.0, 1), (2.3, -1), (3.0, 1), (3.3, -1), (4.2, 0)]):
        l = leaf(2.0-.1*i, .42, seed+i, .10, .2, 'n', 22, 9); l = l.xf(T(x, .05*sd, .36)@R('z', sd*52+r.normal()*8)@R('y', -10+r.normal()*8)@T(1.0-.05*i, 0, 0)); ms.append(l)
    return join(ms).xf(S(sc))
def berries(pos, seed):
    r = np.random.default_rng(seed); ms = []
    for p in pos: s = sphere(16, 24); s.V *= .36+.03*r.random(); s.V += p; s.C[:] = mix(srgb('#e01a10'), srgb('#c40d0d'), r.random()); s.C = mix(s.C, srgb('#2a0a06'), smooth(.93, .99, (s.V-p)[:, 2]/.36)); ms.append(s)
    return join(ms)
def snowpea(seed):
    r = np.random.default_rng(seed); L = 5.2
    def f(u, v):
        a = 2*np.pi*v; w = .72*np.sin(np.pi*np.clip(u*.96+.02, 0, 1))**.55; x = (u-.5)*L; pod = sum(np.exp(-((x-c)/.33)**2) for c in np.linspace(-1.6, 1.6, 6)); t = .10+.10*pod*np.cos(a*.5-np.pi*.25)**0
        return np.stack([x, w*np.cos(a)+.10*x*x*.35, t*np.sin(a)*w/.72], 1)
    m = surf(f, 56, 22, wrap_v=True); 
    if np.mean(np.einsum('ij,ij->i', m.normals(), m.V*[0, 0, 1])) < 0: m.F = m.F[:, ::-1]
    m.C = mix(srgb('#477a24'), srgb('#79a63f'), np.clip(.5+.8*fbm(m.V, 1.1, 3, seed=seed), 0, 1)); m.R[:] = .35; return m

C6 = 6.6
LAYOUT = {
 1: {'tazukuri': (-C6, C6, -4, .95), 'datemaki': (C6/2, C6, 180, .98), 'konbumaki': (-C6, 0, 0, 1.08), 'kazunoko': (0, 0, 35, .78), 'kuromame': (C6, 0, 12, 1.0), 'kinton': (-C6, -C6, 0, .99), 'kamaboko': (C6/2, -C6, 0, 1.0)},
 2: {'ebi': (-3.5, 3.55, 0, 1.08), 'buri': (-4.2, -5.15, 0, 1.08), 'namasu': (6.35, -5.9, 0, 1.03)},
 3: {'renkon': (-4.4, 5.6, 90, 1.12), 'satoimo': (5.1, 5.0, 12, 1.12), 'kuwai': (.3, -.2, 20, 1.06), 'ninjin': (-4.75, -4.75, 10, 1.14), 'shiitake': (4.75, -4.95, 0, 1.08)},
}
ALSO = {'namasu': [(6.35, 5.9, 130, 1.0)]}      # second portion that stays in the box
def extras(t):
    """dividers + greenery for each tier: list of (material, mesh)"""
    e = []
    if t == 1:
        q = HALF-.02; g = 3.3
        ds = [(-q, g, q, g), (-q, -g, q, -g), (-g, g, -g, q), (-g, -g, -g, g), (g, -g, g, g), (-g, -q, -g, -g)]; e.append(('lacquer', join([divider(*d)[0] for d in ds])))
        nn = nanten(4, .62).xf(T(-1.6, -9.0, 3.0)@R('z', 25)@R('y', -12)); 
    if t == 2:
        ls = [leaf(12.5, 1.75, i, .10, .20) for i in range(5)]
        e.append(('leaf', join([ls[0].xf(T(-3.5, 7.4, 1.5)@R('z', 4)@S(.80)@R('x', -10)), ls[1].xf(T(2.0, 4.6, 1.3)@R('z', -82)@R('x', -12)@S(.74)), ls[2].xf(T(-3.0, -.9, 1.7)@R('z', 3)@R('x', 24)@S(.84)), ls[3].xf(T(2.0, -4.3, 1.3)@R('z', 86)@R('x', 10)@S(.70)), nanten(9, 1.0).xf(T(3.2, .1, 2.7)@R('z', 6)@R('y', -10))])))
        e.append(('berry', berries([(3.0, -.45, 2.75), (3.55, -.9, 2.6), (2.75, -1.1, 2.5), (3.3, -.35, 2.2), (2.3, -.6, 2.35)], 1)))
    if t == 3:
        e.append(('leaf', join([snowpea(1).xf(T(.9, 7.2, 3.3)@R('z', 66)@R('y', -14)@R('x', 25)), snowpea(2).xf(T(1.5, 5.6, 2.9)@R('z', 82)@R('y', -10)@R('x', -10)), snowpea(3).xf(T(-.1, -7.0, 2.7)@R('z', 82)@R('x', 24)), snowpea(4).xf(T(.7, -6.4, 3.0)@R('z', 98)@R('x', -12)), snowpea(5).xf(T(-6.6, .3, 2.6)@R('z', 12)@R('x', 20)), snowpea(6).xf(T(-5.4, .7, 2.9)@R('z', -8)@R('x', -10)), nanten(6, .95).xf(T(4.9, .1, 3.2)@R('z', 4)@R('y', -6))])))
    return e
def mat4(x, y, rot, s): return T(x, y, FL+.03)@R('z', rot)@S(s)
def apply(d, M):
    A = M[:3, :3]; s = np.cbrt(np.linalg.det(A)); f = lambda V: V@A.T+M[:3, 3]; d = dict(d); d['V'] = f(d['V']); d['N'] = d['N']@A.T/s; d['extras'] = [(n, m.xf(M)) for n, m in d['extras']]; return d
def tier(t, bake_dishes=True):
    b, gold, inner = box(); ex = extras(t); ds = {}
    for n, L in LAYOUT[t].items():
        if not os.path.exists(f'{O}/{n}.pkl'): continue
        d = pickle.load(open(f'{O}/{n}.pkl', 'rb')); v = d['V']; c = (v.min(0)+v.max(0))/2
        d = apply(d, T(-c[0], -c[1], -min([v[:, 2].min()]+[m.V[:, 2].min() for _, m in d['extras'] if _ in ('porcelain', 'celadon')])))     # centred, standing on z=0
        ds[n] = d
    occ = [b, gold, inner]+[m for _, m in ex]
    for n, d in ds.items():
        for L2 in [LAYOUT[t][n]]+ALSO.get(n, []): q = apply(d, mat4(*L2)); occ.append(Mesh(q['V'], q['F'])); occ += [m for _, m in q['extras']]
    Vo = np.concatenate([m.V for m in occ]); off = np.cumsum([0]+[len(m.V) for m in occ]); Fo = np.concatenate([m.F+o for m, o in zip(occ, off)])
    ext = []
    for n, d in ds.items():
        q = apply(d, mat4(*LAYOUT[t][n])); v = np.concatenate([q['V']]+[m.V for _, m in q['extras']]); e = np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1])).max(); print(f'  {n:10s} reach {e:.2f} top {v[:,2].max():.2f} x {v[:,0].min():.1f}..{v[:,0].max():.1f} y {v[:,1].min():.1f}..{v[:,1].max():.1f}')
    if bake_dishes:
        for n, d in ds.items(): dish_glb.write_in(n, d, Vo, Fo, mat4(*LAYOUT[t][n]))
    G = Glb()
    for name, m in [('lacquer', b), ('rim', gold), ('inner', inner)]+ex:
        N = shade_normals(m) if name in ('lacquer', 'rim', 'inner') else m.normals()
        if name in ('lacquer', 'rim', 'inner'): m, N = N
        N = np.nan_to_num(N); a = ao(m.V, N, Vo, Fo, rays=128 if name == 'inner' else 64); a = smooth_v(a, m.V, m.F, 1)
        # alone (box shown empty elsewhere): same value
        G.prim(name, m.V, N, m.F, np.stack([a, a], 1), G.mat(name), C=m.C)
    G.save(f'{O}/raw/tier{t}.glb'); print('tier', t, os.path.getsize(f'{O}/raw/tier{t}.glb')//1024, 'KB')
def shade_normals(m, ang=38):
    """smooth normals, split where faces meet at more than `ang` degrees"""
    fn = flat_faces(m); w = weld_ids(m.V); f = w[m.F]; cosA = math.cos(math.radians(ang)); area = np.linalg.norm(np.cross(m.V[m.F[:, 1]]-m.V[m.F[:, 0]], m.V[m.F[:, 2]]-m.V[m.F[:, 0]]), axis=1)
    from collections import defaultdict
    inc = defaultdict(list)
    for i, t in enumerate(f):
        for v in t: inc[v].append(i)
    V = []; N = []; C = []; F = np.empty_like(m.F); seen = {}
    for i in range(len(f)):
        for j in range(3):
            v = f[i, j]; nb = np.array(inc[v]); k = nb[fn[nb]@fn[i] > cosA]; n = (fn[k]*area[k][:, None]).sum(0); n /= np.linalg.norm(n)+1e-12; col = m.C[m.F[i, j]]; key = (v, *np.round(n, 2), *np.round(col, 3))
            if key not in seen: seen[key] = len(V); V.append(m.V[m.F[i, j]]); N.append(n); C.append(col)
            F[i, j] = seen[key]
    return Mesh(np.array(V), F, np.array(C)), np.array(N)
def weld_ids(V): return np.unique(np.round(V*1000).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
def lid():
    o = HALF+WALL; h = 1.9; prof = [(o-.02, -.02, 1.5), (o+.10, -.04, 1.55), (o+.16, .06, 1.6), (o+.16, h*.35, 1.6), (o+.10, h*.62, 1.6), (o-.12, h*.84, 1.6), (o-.55, h*.96, 1.7), (o-1.1, h, 1.8), (o-2.5, h+.10, 2.4), (o-5, h+.17, 3), (.004, h+.2, .001)]
    P = spline([(a, z, r) for a, z, r in prof], 46); m, n = ring_sweep([tuple(p) for p in P]); 
    if m.normals()[-n*3:, 2].mean() < 0: m.F = m.F[:, ::-1]
    m.C[:] = BLACK; U = np.stack([m.V[:, 0]/(2*(o+.2))+.5, m.V[:, 1]/(2*(o+.2))+.5], 1); N = m.normals()
    a = np.ones((len(m.V), 2)); G = Glb(); G.prim('lid', m.V, N, m.F, a, G.mat('lid'), U=U, C=m.C)
    q, _ = ring_sweep([(HALF+.55, .02, 1.45), (HALF, .02, 1.0), (HALF-.02, 1.0, 1.0), (HALF-.5, 1.45, 1.0), (5, 1.6, 1.), (.004, 1.6, .001)]); q.C[:] = VERM
    if q.normals()[:, 2].mean() > 0: q.F = q.F[:, ::-1]
    G.prim('inner', q.V, q.normals(), q.F, np.ones((len(q.V), 2))*.8, G.mat('inner'), C=q.C); G.save(f'{O}/raw/lid.glb')
if __name__ == '__main__':
    for a in sys.argv[1:]: lid() if a == 'lid' else tier(int(a))
