"""One tier at a time: dishes stand on their beds, garnish falls and drapes on top of them, everything is checked for cuts, then the light is baked."""
import os; W_ = os.environ['OSECHI']
import os; os.environ['OSECHI_OUT'] = (W_+'/v3/out')
import web3
from web3 import *
import sets, greens as GR, tiers as T1, tiers2 as T2
from scipy.ndimage import maximum_filter, minimum_filter, gaussian_filter, map_coordinates
HALF, H, FL = T2.HALF, T2.H, T2.FL; FLOOR = {1: .5, 2: .5, 3: 1.4}; T1.H = H; Q = HALF-.10; DH = 4.35
# dish: x, y, height of the bed it stands on
POS = {
 1: dict(tazukuri=(-6.75, 6.72, 2.9), kinton=(-.26, 6.74, 2.05), kuromame=(6.47, 6.74, 2.05), datemaki=(-3.75, .38, 1.0), konbumaki=(6.0, .36, 1.0), kamaboko=(-4.68, -6.45, 2.45), kazunoko=(5.15, -6.40, 3.4)),
 2: dict(buri=(-5.66, 3.32, 2.0), ebi=(4.18, 3.35, 2.0), namasu=(-6.72, -6.50, 2.2), kinkan=(6.25, -6.50, 2.75)),
 3: dict(renkon=(-4.0, 7.0, 1.4), satoimo=(5.45, 6.1, 1.4), kuwai=(-6.35, .85, 1.4), kinusaya=(-1.75, 1.1, 1.4), ninjin=(-4.66, -6.25, 1.4), shiitake=(4.70, -1.75, 1.4), gobo=(5.12, -7.75, 1.4)),
}
ALSO = {'namasu': [(-.42, -6.50, 2.2, 130)]}
COMP = {1: [(-Q, 3.68, -3.60, Q, 2.9), (-3.60, 3.68, 3.10, Q, 2.05), (3.10, 3.68, Q, Q, 2.05), (-Q, -2.95, 2.25, 3.68, 1.0), (2.25, -2.95, Q, 3.68, 1.0), (-Q, -Q, .42, -2.95, 2.45), (.42, -Q, Q, -2.95, 3.4)],
        2: [(-Q, -3.15, -1.52, Q, 2.0), (-1.52, -3.15, Q, Q, 1.9), (-Q, -Q, 2.70, -3.15, 2.2), (2.70, -Q, Q, -3.15, 2.6)], 3: []}
WALL = {1: [(-Q, 3.68, Q, 3.68), (-Q, -2.95, Q, -2.95), (-3.60, 3.68, -3.60, Q), (3.10, 3.68, 3.10, Q), (2.25, -2.95, 2.25, 3.68), (.42, -Q, .42, -2.95)], 2: [(-1.52, -3.15, -1.52, Q), (-Q, -3.15, Q, -3.15), (2.70, -Q, 2.70, -3.15)], 3: []}
def dishes(t):
    """[(dish, copy, body kind, matrix in the box)]: the closed contact bodies, in place"""
    out = []; at = {}
    for n, (x, y, z) in POS[t].items():
        s = pickle.load(open(f'{O3}/{n}_set.pkl', 'rb')); W = np.concatenate([(lambda b: b[0].V@M[:3, :3].T+M[:3, 3])(sets.body(n, k)) for k, M in s['it']]+([pickle.load(open(f'{O3}/bowl.pkl', 'rb'))[0].V] if s.get('bowl') else [])); c = np.r_[(W[:, :2].min(0)+W[:, :2].max(0))/2, W[:, 2].min()]; at[n] = c
        for j, q in enumerate([(x, y, z, 0)]+ALSO.get(n, [])):
            B = T(q[0], q[1], q[2]+.045)@R('z', q[3])@T(*-c); L = [((n, k), B@M) for k, M in s['it']]+([(('bowl', 0), B)] if s.get('bowl') else []); out += [(n, j, w, M) for w, M in L]
    return out
def bod(w): return pickle.load(open(f'{O3}/bowl.pkl', 'rb')) if w[0] == 'bowl' else sets.body(*w)
def furniture(t):
    """gold paper lining, dividers and raised beds"""
    if t == 3: return []
    h = DH-FL; ms = [T2.tray()]+[T2.strip(*w, h, seed=i+1) for i, w in enumerate(WALL[t])]+[T2.bed(a, b, c, d, z) for a, b, c, d, z in COMP[t]]; return [('goldpaper', T2.gold(join(ms)))]
G_ = .05; NG = int(2*HALF/G_)+1; ax = np.linspace(-HALF, HALF, NG)
def heights(ms, base):
    """what a thing coming down from above would touch first, and what one coming from below would"""
    import trimesh; X, Y = np.meshgrid(ax, ax, indexing='ij'); up = base.copy(); dn = np.full((NG, NG), 50.)
    for m in ms:
        lo, hi = m.V.min(0), m.V.max(0); i0, j0 = np.floor((lo[:2]+HALF)/G_).astype(int); i1, j1 = np.ceil((hi[:2]+HALF)/G_).astype(int); i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(i1, NG-1), min(j1, NG-1)
        if i1 <= i0 or j1 <= j0: continue
        g = np.stack([X[i0:i1+1, j0:j1+1].ravel(), Y[i0:i1+1, j0:j1+1].ravel()], 1); tm = trimesh.Trimesh(m.V, m.F, process=False); loc, ray, _ = tm.ray.intersects_location(np.c_[g, np.full(len(g), 30.)], np.tile([0, 0, -1.], (len(g), 1)), multiple_hits=True); sh = (i1-i0+1, j1-j0+1); a = np.full(len(g), -9.); b = np.full(len(g), 50.); np.maximum.at(a, ray, loc[:, 2]); np.minimum.at(b, ray, loc[:, 2])
        up[i0:i1+1, j0:j1+1] = np.maximum(up[i0:i1+1, j0:j1+1], a.reshape(sh)); dn[i0:i1+1, j0:j1+1] = np.minimum(dn[i0:i1+1, j0:j1+1], b.reshape(sh))
    return up, dn
def base(t):
    X, Y = np.meshgrid(ax, ax, indexing='ij'); z = np.full((NG, NG), FLOOR[t])
    for a, b, c, d, h in COMP[t]: z[(X >= a) & (X <= c) & (Y >= b) & (Y <= d)] = h
    for a, b, c, d in WALL[t]: z[(X >= min(a, c)-.08) & (X <= max(a, c)+.08) & (Y >= min(b, d)-.08) & (Y <= max(b, d)+.08)] = DH
    if t != 3: z[(np.abs(X) > Q-.03) | (np.abs(Y) > Q-.03)] = DH
    z[(np.abs(X) > HALF-.04) | (np.abs(Y) > HALF-.04)] = H+.02; return z
def at(M, x, y): return map_coordinates(M, [(np.clip(x, -HALF, HALF)+HALF)/G_, (np.clip(y, -HALF, HALF)+HALF)/G_], order=1, mode='nearest')
def drape(kind, seed, L, x, y, turn, up, dn=None, t=.03, g=.004, curl=.05, gap=.012, it=1500, under=False):
    """a leaf bends until it lies on whatever is below it; `under`: it was there first and the food sits on it"""
    P, nu, nv, *_ = GR.blade(kind, seed, L); a = math.radians(turn); X = P[:, 0]*math.cos(a)-P[:, 1]*math.sin(a)+x; Y = P[:, 0]*math.sin(a)+P[:, 1]*math.cos(a)+y; sh = (nu, nv); r_ = 2 if not under else 1
    lo = (at(maximum_filter(up, 2*r_+1), X, Y)+t*.5+gap).reshape(sh); hi = np.full(sh, 40.) if dn is None else (at(minimum_filter(dn, 3), X, Y)-t*.5-.004).reshape(sh); hi = np.maximum(hi, lo); rs = (22, 10) if kind == 'nanten' else (52, 28); s = max(1, nu//rs[0]), max(1, nv//rs[1]); I = np.unique(np.r_[np.arange(0, nu, s[0]), nu-1]); J = np.unique(np.r_[np.arange(0, nv, s[1]), nv-1])
    lm = maximum_filter(lo, (2*s[0]+1, 2*s[1]+1))[np.ix_(I, J)] if not under else lo[np.ix_(I, J)]; hm = minimum_filter(hi, (2*s[0]+1, 2*s[1]+1))[np.ix_(I, J)]; hm = np.maximum(hm, lm); C = (curl*np.abs(P[:, 1])**1.5).reshape(sh)[np.ix_(I, J)]; z = np.maximum(lm.max()+C, lm) if not under else np.clip(lm+C, lm, hm)
    for k in range(it):
        for _ in range(3): q = np.pad(z-C, 1, mode='reflect', reflect_type='odd'); z = .25*(q[2:, 1:-1]+q[:-2, 1:-1]+q[1:-1, 2:]+q[1:-1, :-2])*.8+.2*(z-C)+C
        z = np.clip(z-g, lm, hm)
    from scipy.interpolate import RectBivariateSpline; zz = RectBivariateSpline(I, J, z, kx=3, ky=3, s=.0)(np.arange(nu), np.arange(nv)); zz = np.clip(gaussian_filter(zz, 1.2), lo, hi); m = GR.leaf(kind, seed, L, z=zz.ravel(), t=t); n = len(m.V); V = m.V; c, s_ = math.cos(a), math.sin(a); W = np.c_[V[:, 0]*c-V[:, 1]*s_+x, V[:, 0]*s_+V[:, 1]*c+y, V[:, 2]]; return Mesh(W, m.F, m.C, m.R)
def stem(p, up, rad=.055, lift=.03, it=1200, g=.002):
    """a thin twig lying over the food"""
    C = spline(np.c_[np.array(p, float), np.zeros(len(p))], 120); lo = at(maximum_filter(up, 5), C[:, 0], C[:, 1])+rad+lift; z = np.full(120, lo.max())
    for _ in range(it):
        for _ in range(8): z = np.convolve(np.r_[2*z[0]-z[1], z, 2*z[-1]-z[-2]], [.25, .5, .25], 'valid')
        z = np.maximum(z-g*8, lo)
    from scipy.ndimage import gaussian_filter1d; C[:, 2] = np.maximum(gaussian_filter1d(z, 2), lo); m = outward(tube(C, np.linspace(rad, rad*.6, 120), nv=20)); m.displace(.008*fbm(m.V, 4, 3)); m.C = mix(srgb('#5a3b22'), srgb('#7d5a35'), np.clip(.5+fbm(m.V, 3, 3), 0, 1)); m.R[:] = .55; return m, C
def sprig(p, up, seed, n=4, L=1.9):
    """heavenly bamboo: a thin red-brown stem with paired leaflets, each resting on the food"""
    m, C = stem(p, up, rad=.045); out = [('stem', m)]; r = np.random.default_rng(seed); u2 = up
    for i in range(n):
        k = int(18+i*92/(n-1)); d = C[min(k+4, 119)]-C[k-4]; an = math.degrees(math.atan2(d[1], d[0]))
        for s in ((1, -1) if i < n-1 else (0,)):
            l = L*(1-.10*abs(i-1))*(.9+.2*r.random()); tn = an+s*(48+8*r.normal()); a = math.radians(tn); out.append(('nanten', drape('nanten', seed*10+i*2+(s > 0), l, C[k, 0]+math.cos(a)*(l*.5+.03), C[k, 1]+math.sin(a)*(l*.5+.03), tn, u2, g=.0015, curl=.10, it=900, gap=.03)))
    return out
def rigid(name, make, tris, h=.05):
    """dense piece, light closed body and its distance field"""
    p = f'{O3}/g_{name}.pkl'
    if not os.path.exists(p): m = make(); reset(); lo = decimate(calm(m, 6), tris); pickle.dump((m, lo, field(lo, h=h)), open(p, 'wb'))
    return pickle.load(open(p, 'rb'))
def settle(D_, items, planes, **kw):
    """loose garnish falls onto dishes that are already in place"""
    near = []; 
    for n, j, w, M in D_:
        m = bod(w)[0]; lo, hi = (m.V@M[:3, :3].T+M[:3, 3]).min(0), (m.V@M[:3, :3].T+M[:3, 3]).max(0)
        if any((np.abs(np.clip(I[1][:3, 3], lo, hi)-I[1][:3, 3])[:2] < 3.2).all() for I in items): near.append((w, M))
    ms = [bod(w)[0] for w, _ in near]+[i[0][1] for i in items]; F = [bod(w)[1] for w, _ in near]+[i[0][2] for i in items]; Ms = [M for _, M in near]+[i[1] for i in items]; k = len(near); st = [0]*k+[40*i for i in range(len(items))]
    out = rest(ms, Ms, planes, steps=40*len(items)+420, start=st, fixed=tuple(range(k)), F=F, hold=kw.pop('hold', .02), mu=.8, iters=10, npts=420, **kw); return out[k:]
def garnish(t, D_):
    """[(kind, dense mesh in place, light mesh in place, field or None, matrix)]"""
    B = base(t); up, dn = heights([bod(w)[0].xf(M) for _, _, w, M in D_], B); out = []; tag = lambda k, m: out.append((k, m, None, None, None)); wall = boxplanes(-Q+.02, -Q+.02, Q-.02, Q-.02, FLOOR[t])
    def drop(kind, its, planes=wall, **kw):
        nonlocal up
        Ms = settle(D_, [(i[0], i[1]) for i in its], planes, **kw)
        for (r_, _), M in zip(its, Ms): out.append((kind, r_[0].xf(M), r_[1], r_[2], M))
        up = np.maximum(up, heights([r_[1].xf(M) for (r_, _), M in zip(its, Ms)], np.full_like(up, -9))[0])
    def U(k, s, L, x, y, a, **kw):
        nonlocal B
        m = drape(k, s, L, x, y, a, B, dn, gap=.003, under=True, **kw); tag(k, m); B = np.maximum(B, heights([m], np.full_like(up, -9))[0])
    def over(kind, s, L, x, y, a, **kw): tag(kind, drape(kind, s, L, x, y, a, up, gap=.03, **kw))
    def twig(p, seed, n, bs, L=1.9):
        nonlocal up
        sp = sprig(p, up, seed, n, L); [tag(k, m) for k, m in sp]; up = np.maximum(up, heights([m for _, m in sp], np.full_like(up, -9))[0]); r = np.random.default_rng(seed)
        ex = [(('x', 0), np.eye(4))]*0; its = [(rigid(f'berry{i%3}', lambda i=i: GR.berry(i), 500, .04), T(x, y, at(up, np.array([x]), np.array([y]))[0]+.6+.5*i)@R('x', 30*r.normal())@R('y', 30*r.normal())) for i, (x, y) in enumerate(bs)]
        LF = [(f'l{i}', m) for i, (_, m) in enumerate(sp)]; ballrest(its, up, out)
    if t == 1:
        U('shiso', 3, 4.6, -7.2, -7.92, 6); U('shiso', 5, 4.6, -2.2, -7.92, 172); U('shiso', 7, 4.6, 3.0, -7.92, 8); U('shiso', 8, 4.6, 7.2, -7.92, 170)
        twig([(5.1, -1.2), (3.6, -2.2), (2.2, -3.2), (1.55, -4.6)], 1, 4, [(2.6, -3.3), (3.25, -3.15), (2.75, -2.65)])
    if t == 2:
        U('haran', 1, 12.4, -7.6, 3.3, 90); U('haran', 2, 12.4, -3.65, 3.3, 90.); U('haran', 3, 12.4, .45, 3.3, 90); U('haran', 4, 12.4, 8.0, 3.3, 90); U('haran', 5, 12.4, 3.0, 3.3, 90); U('haran', 6, 12.4, 5.55, 3.3, 90); U('shiso', 11, 5.0, 5.4, -5.35, 10); U('shiso', 12, 5.0, 7.0, -7.75, 188)
        twig([(-2.0, -2.0), (-2.9, -3.0), (-3.5, -4.1), (-3.6, -5.6)], 2, 4, [(-3.1, -3.55), (-3.75, -3.9), (-3.3, -4.4)])
    if t == 3:
        for i, (x, y, a) in enumerate([(-6.45, 1.3, 90), (-3.3, 1.0, 90), (0., .8, 90), (3.2, 1.0, 90), (6.35, 1.3, 90)]): U('haran', 20+i, 15.6, x, y, a)

        twig([(2.3, -5.4), (.9, -5.2), (-.5, -4.6), (-1.5, -3.3)], 3, 4, [(.35, -4.7), (.0, -5.3), (.9, -4.65)])
    return out
def ballrest(its, up, out):
    """berries roll into the nearest hollow of the surface below"""
    X, Y = np.meshgrid(ax, ax, indexing='ij'); rad = .35; k = int(rad/G_); g = np.arange(-k, k+1)*G_; gx, gy = np.meshgrid(g, g, indexing='ij'); cap = np.sqrt(np.maximum(rad*rad-gx**2-gy**2, 0)); foot = gx**2+gy**2 <= rad*rad; from scipy.ndimage import grey_dilation; Z = grey_dilation(up, footprint=foot, structure=np.where(foot, cap, 0)); done = []
    for (r_, M0) in its:
        i, j = [int(round((c+HALF)/G_)) for c in M0[:2, 3]]
        def cost(a, b): z = Z[a, b]; return z if not done else max(z, max([(q[2]+math.sqrt(max((2*rad+.01)**2-(ax[a]-q[0])**2-(ax[b]-q[1])**2, 0)) if (ax[a]-q[0])**2+(ax[b]-q[1])**2 < (2*rad+.01)**2 else -9) for q in done]))
        for _ in range(400):
            z, a, b = min((cost(i+u, j+v), i+u, j+v) for u in (-2, -1, 0, 1, 2) for v in (-2, -1, 0, 1, 2))
            if (a, b) == (i, j) or z > cost(i, j)-1e-4: break
            i, j = a, b
        c = np.array([ax[i], ax[j], cost(i, j)+.012]); done.append(c); M = M0.copy(); M[:3, 3] = c; out.append(('berry', r_[0].xf(M), r_[1], r_[2], M))
def check(t, D_, Gs, tol=.03):
    """every pair of the tier, leaves and walls too"""
    bad = []; items = [(f'{n}{j}:{w[1]}', bod(w)[0].xf(M), bod(w)[1], M, n+str(j)) for n, j, w, M in D_]+[(f'{k}{i}', lo.xf(M) if lo is not None else m, F, M, f'{k}{i}') for i, (k, m, lo, F, M) in enumerate(Gs)]
    for a, A in enumerate(items):
        P = A[1].V; w = max(np.abs(P[P[:, 2] < H][:, :2]).max()-HALF if (P[:, 2] < H).any() else 0, 0)
        if w > .01: bad.append((round(float(w), 3), A[0], 'wall'))
        for b, B_ in enumerate(items):
            if a == b or B_[2] is None or A[4] == B_[4] or not touching(A[1], B_[1]): continue
            lo, h, Df = B_[2]; M = B_[3]; q = (P-M[:3, 3])@np.linalg.inv(M[:3, :3]).T; s = map_coordinates(Df, ((q-lo)/h).T, order=1, mode='constant', cval=1.)
            if s.min() < -tol: bad.append((round(float(-s.min()), 3), A[0], B_[0], int((s < -tol).sum())))
    bad.sort(key=lambda x: -x[0]); print('tier', t, 'things', len(items), 'pairs that cut deeper than', tol, ':', len(bad)); [print('   ', b) for b in bad[:24]]; return bad
def layout_(t):
    D_ = dishes(t); Gs = garnish(t, D_); bad = check(t, D_, Gs); pickle.dump((D_, Gs, bad), open(f'{O3}/tier{t}_set.pkl', 'wb')); return D_, Gs
def boxmesh(t): T1.FL = FLOOR[t]; b = T1.box(); T1.FL = FL; return b
def clay_tier(t, spp=8):
    D_, Gs, _ = pickle.load(open(f'{O3}/tier{t}_set.pkl', 'rb')); P = []; hs = importlib.import_module('colorsys').hsv_to_rgb
    for i, (n, j, w, M) in enumerate(D_): m = bod(w)[0].xf(M); P.append((Mesh(m.V, m.F, np.array(hs((hash(n) % 97)/97, .4, .45+.25*((i*.37) % 1))), .4), (0, (1, 1, 1), .1), .3))
    for k, m, *_ in Gs: P.append((m, (0, (1, 1, 1), .1), .3))
    for k, m in furniture(t): P.append((m, (0, (1, 1, 1), .1), .3))
    for m in boxmesh(t): P.append((m, (0, (1, 1, 1), .1), .4))
    render(P, f'tier{t}.jpg', ((0, 62), (25, 32)), 900, spp, rig=True, ex=.7, floor=(.4, .38, .35), zoom=1.25)
TRI = dict(haran=2600, shiso=3400, nanten=620, stem=500)
def lows_(Gs):
    out = []
    for k, m, lo, F, M in Gs:
        if lo is None: reset(); out.append(decimate(m, TRI[k]))
        else: out.append(lo.xf(M))
    return out
def bake_tier(t, spp=24, tex=2048, pspp=8, only=None):
    t0 = time.time(); D_, Gs, _ = pickle.load(open(f'{O3}/tier{t}_set.pkl', 'rb')); T2.O = O3; keep = T1.FL; T1.FL = FLOOR[t]; box = T2.boxparts(); T1.FL = keep; gar = []
    for k, m in furniture(t): m2, N = T1.shade_normals(m); gar.append((k, m2.V, np.nan_to_num(N), m2.F, None, m2.C, True))
    lay = {}; scene = [('_box', p) for p in box+gar]
    for n, (x, y, z) in POS[t].items():
        w = pickle.load(open(f'{O3}/{n}_web.pkl', 'rb')); s = pickle.load(open(f'{O3}/{n}_set.pkl', 'rb')); k0, M0 = s['it'][0]; w0 = (n, k0); al = T2.albedo(n, w['U'])
        for j, q in enumerate([(x, y, z, 0)]+ALSO.get(n, [])):
            Mb = [M for n_, j_, w_, M in D_ if n_ == n and j_ == j and w_ == w0][0]; B = Mb@np.linalg.inv(M0)@T(*w['c']); lay.setdefault(n, []).append((B[:3, 3], q[3])); scene.append((n if j == 0 else '_also', (n, w['V']@B[:3, :3].T+B[:3, 3], w['N']@B[:3, :3].T, w['F'], w['U'], al, False)))
    # garnish: colours, relief and light of the dense pieces on light meshes
    g = f'gar{t}'; his = [m for _, m, *_ in Gs]; p = f'{O3}/{g}.pkl'
    if not os.path.exists(p) or only != 'light':
        finish_dish(g, his, [(k, np.eye(4)) for k in range(len(his))], 0, tex, cage=.03, lows=lows_(Gs), maxlen=0); d = pickle.load(open(p, 'rb')); st = [Mesh(q[1], q[3], np.clip(q[5], 0, .9)) for _, q in scene]
        SS = [GR.S.get(k.rstrip('0123456789'), (.05, (1, .6, .4), .05)) for k, *_ in Gs]; px = bake_photo(g, his, d, SS, pspp, tex, 0., st); np.save(f'{O3}/{g}_photo.npy', px.astype(np.float16))
    d = pickle.load(open(p, 'rb')); px = denoise(np.load(f'{O3}/{g}_photo.npy').astype(np.float32), g); Image.fromarray((enc(np.clip(px/GAIN, 0, 1))*255+.5).astype(np.uint8)).save(f'{O3}/{g}_photo.png'); scene.append(('_gar', ('leaf', d['V'], d['N'], d['F'], d['U'], T2.albedo(g, d['U']), False)))
    sg = light.shade_grid(-19, -23, 23, 17, 0.); scene.append(('_shade', sg)); occ = [q for w, q in scene if w != '_shade']; Vo = np.concatenate([q[1] for q in occ]); off = np.cumsum([0]+[len(q[1]) for q in occ]); Fo = np.concatenate([q[3]+o for q, o in zip(occ, off)])
    for n in POS[t]: mod = importlib.import_module(n); light.SSS[n] = (mod.SSS[0], mod.SSS[2]); light.TINT[n] = mod.SSS[1]
    res = light.bake([(q[0], q[1], q[3], q[2], q[5], q[6]) for _, q in scene], spp, 0., [i for i, (w, _) in enumerate(scene) if w != '_also']); aob = [None if w in ('_also', '_shade') else smooth_v(ao(q[1], q[2], Vo, Fo, rays=48), q[1], q[3]) for w, q in scene]
    # the same box with nothing in it: what the floor looks like while a dish is up in the air
    ei = [i for i, (w, _) in enumerate(scene) if w in ('_box', '_gar')]; r0 = light.bake([(q[0], q[1], q[3], q[2], q[5], q[6]) for q in (scene[i][1] for i in ei)], spp, 0.); Ve = np.concatenate([scene[i][1][1] for i in ei]); oe = np.cumsum([0]+[len(scene[i][1][1]) for i in ei]); Fe = np.concatenate([scene[i][1][3]+o for i, o in zip(ei, oe)])
    emp = [None]*len(scene)
    for i, l in zip(ei, r0): q = scene[i][1]; emp[i] = (l, smooth_v(ao(q[1], q[2], Ve, Fe, rays=48), q[1], q[3]))
    pickle.dump((scene, res, aob, lay, emp), open(f'{O3}/tier{t}_light.pkl', 'wb')); print('tier', t, 'baked %.0fs' % (time.time()-t0), flush=True); write_tier(t)
def kinds(t, V, F):
    """the sprig over the food and the leaves under it as two things, so the page can tell them apart"""
    from scipy.spatial import cKDTree; Gs = pickle.load(open(f'{O3}/tier{t}_set.pkl', 'rb'))[1]; P = np.concatenate([m.V[::5] for _, m, *_ in Gs]); K = np.concatenate([np.full(len(m.V[::5]), k.rstrip('0123456789') in ('nanten', 'stem', 'berry')) for k, m, *_ in Gs]); k = K[cKDTree(P).query(V[F].mean(1))[1]]; out = []
    for n, s_ in (('nanten', k), ('leaf', ~k)):
        if s_.any(): u, i = np.unique(F[s_], return_inverse=True); out.append((n, u, i.reshape(-1, 3)))
    return out
def write_tier(t):
    scene, res, aob, lay, emp = pickle.load(open(f'{O3}/tier{t}_light.pkl', 'rb')); G = Glb(); R_ = f'{O3}/gar{t}_'
    for (w, q), L, a, e_ in zip(scene, res, aob, emp):
        if w == '_shade': al_ = light.shade_alpha(q, L); G.prim('shade', q[1], q[2], q[3], np.stack([al_, al_], 1), G.mat('shade'), LM=(L, L))
        if w == '_box': G.prim(q[0], q[1], q[2], q[3], np.stack([e_[1], a], 1), G.mat(q[0]), C=q[5], LM=(e_[0], L))
        if w == '_gar': m = G.mat('garnish', pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex(webp(R_+'photo.png', 80))), metallicRoughnessTexture=dict(index=G.tex(webp(R_+'rough.png', 60))), metallicFactor=0), normalTexture=dict(index=G.tex(webp(R_+'normal.png', 64)))); [G.prim(n_, q[1][u_], q[2][u_], f_, np.stack([e_[1], a], 1)[u_], m, U=q[4][u_], LM=(e_[0][u_], L[u_])) for n_, u_, f_ in kinds(t, q[1], q[3])]
        if w in lay: web3.write(w, L, a)
    os.makedirs(O3+'/raw', exist_ok=True); G.save(f'{O3}/raw/tier{t}.glb'); print('tier', t, os.path.getsize(f'{O3}/raw/tier{t}.glb')//1024, 'KB')
    f = lambda p, r: dict(x=round(float(p[0]), 3), y=round(float(p[2]), 3), z=round(-float(p[1]), 3), r=r, s=1.0); json.dump({n: dict(tier=t, **f(*L[0]), **({'also': [f(*q) for q in L[1:]]} if len(L) > 1 else {})) for n, L in lay.items()}, open(f'{O3}/lay{t}.json', 'w'))
import json
if __name__ == '__main__':
    t = int(sys.argv[2]); t0 = time.time()
    if sys.argv[1] == 'lay': layout_(t)
    if sys.argv[1] == 'set': layout_(t); print('%.0fs' % (time.time()-t0)); clay_tier(t); print('%.0fs' % (time.time()-t0))
    if sys.argv[1] == 'bake': bake_tier(t, only=sys.argv[3] if len(sys.argv) > 3 else None)
    if sys.argv[1] == 'write': write_tier(t)
