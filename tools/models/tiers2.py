"""Packs the three tiers: shallow lacquer box, gold paper dividers, dishes to the rim, garnish. Bakes light and writes the web models."""
import sys, pickle, os, json
import tiers as T1
from lib import *
from pack import *
import light, garnish as G_
O = OUT; HALF = 9.9; H = 5.2; FL = .5; TOPZ = 5.55; DH = 4.35
T1.H = H
GOLDP = srgb('#c6a066')
# dish: x, y, turn, scale, top height (None: stands on the floor of the box)
LAY = {
 1: dict(tazukuri=(-6.80, 6.80, 0, 1.0, None), kinton=(-.30, 6.80, 0, 1.0, None), kuromame=(6.55, 6.80, 0, 1.0, None),
         datemaki=(-3.85, .35, 0, 1.0, 5.75), konbumaki=(6.05, .35, 0, .95, 5.45), kamaboko=(-4.72, -7.05, 0, .99, 5.7), kazunoko=(5.12, -5.98, 0, .91, 5.6)),
 2: dict(buri=(-5.55, 3.45, 0, 1.03, 5.8), ebi=(4.25, 3.35, 90, 1.055, 5.95), namasu=(-6.70, -6.55, 0, 1.0, 5.55)),
 3: dict(renkon=(-4.35, 6.55, 0, .93, 5.9), satoimo=(4.60, 5.95, 0, 1.0, 5.6), kuwai=(-5.35, .45, 0, 1.04, 7.2), ninjin=(-4.60, -5.45, 0, .99, 5.6), shiitake=(4.75, -1.15, 0, 1.08, 5.75)),
}
ALSO = {'namasu': [(-.45, -6.55, 130, 1.0, 5.55)]}
def gold(m): m.C[:] = GOLDP; m.R[:] = .35; return m
def strip(x0, y0, x1, y1, h, t=.055, seed=0, z0=FL):
    """gold card divider, very slightly warped"""
    d = np.array([x1-x0, y1-y0], float); L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); nu = int(L/.4)+2; pr = [(-t, z) for z in np.linspace(0, h-.03, 9)]+[(-t*.4, h), (t*.4, h)]+[(t, z) for z in np.linspace(h-.03, 0, 9)]; s = np.linspace(0, L, nu); V = []
    for q, z in pr: w = .05*np.sin(s*.7+seed)*z/h; V.append(np.stack([x0+d[0]*s+n[0]*(q+w), y0+d[1]*s+n[1]*(q+w), 0*s+z+z0], 1))
    m = Mesh(np.concatenate(V), grid_faces(len(pr), nu)); 
    if (m.normals()[:nu]@np.r_[n, 0]).mean() > 0: m.F = m.F[:, ::-1]
    return gold(m)
def tray(h=DH-FL):
    """gold lining along the inner walls"""
    q = HALF-.09; ms = []
    prof = [(q, FL+z, .95) for z in np.linspace(h, 0, 10)]; m, _ = T1.ring_sweep(prof); m.F = m.F[:, ::-1]; r = m.V.copy(); c = r[:, :2].mean(0)
    if np.mean(np.einsum('ij,ij->i', m.normals()[:, :2], r[:, :2])) > 0: m.F = m.F[:, ::-1]
    ms.append(m); t, _ = T1.ring_sweep([(HALF-.005, FL+h, 1.0), (q, FL+h+.004, .95)]); 
    if t.normals()[:, 2].mean() < 0: t.F = t.F[:, ::-1]
    ms.append(t); return gold(join(ms))
def bed(x0, y0, x1, y1, z, col=GOLDP): 
    m = surf(lambda u, v: np.stack([x0+u*(x1-x0), y0+v*(y1-y0), 0*u+z], 1), int((x1-x0)/.45)+2, int((y1-y0)/.45)+2); m.C[:] = col; return m
def garnish(t):
    e = []; A = lambda k, m: e.append((k, m)); q = HALF-.10; h = DH-FL
    if t == 1:
        A('goldpaper', join([tray(), strip(-q, 3.68, q, 3.68, h, seed=1), strip(-q, -2.95, q, -2.95, h, seed=2), strip(-3.60, 3.68, -3.60, q, h, seed=3), strip(3.10, 3.68, 3.10, q, h, seed=4), strip(2.25, -2.95, 2.25, 3.68, h, seed=5), strip(.42, -q, .42, -2.95, h, seed=6),
            bed(-q, -2.95, 2.25, 3.68, 1.55), bed(2.25, -2.95, q, 3.68, 2.3), bed(-q, -q, .42, -2.95, 1.7), bed(.42, -q, q, -2.95, 2.4)]))
        n1, g1 = G_.needles(18, 3.6, 1, 30); M = T(4.9, 5.0, 5.35)@R('z', 38)@R('y', -10); A('leaf', n1.xf(M)); A('gold', g1.xf(M))
        A('leaf', join([T1.nanten(4, .80).xf(T(-2.6, 3.4, 5.35)@R('z', 14)@R('y', -9)), G_.shiso(3, 4.4).xf(T(1.75, -8.9, 4.2)@R('z', 12)@R('y', -8)@R('x', -14)), G_.shiso(5, 4.2).xf(T(2.4, -4.4, 4.5)@R('z', 30)@R('y', 6)@R('x', 24))]))
        A('berry', T1.berries([(-2.75, 3.15, 5.65), (-2.15, 2.75, 5.45), (-3.25, 3.65, 5.5)], 1))
        tw, bl = G_.mochitwig(); M = T(4.9, -2.7, 5.55)@R('z', 24)@R('y', 0); A('twig', tw.xf(M)); A('mochi', bl.xf(M))
    if t == 2:
        A('goldpaper', join([tray(), strip(-1.20, -3.15, -1.20, q, h, seed=1), strip(-q, -3.15, q, -3.15, h, seed=2), strip(2.95, -q, 2.95, -3.15, h, seed=3), bed(-q, -3.15, -1.2, q, 1.4), bed(-1.2, -3.15, q, q, 1.6), bed(-q, -q, 2.95, -3.15, 1.7), bed(2.95, -q, q, -3.15, 1.9)]))
        k = [G_.kumquat(i) for i in range(4)]; kq = [k[0].xf(T(4.35, -5.15, 4.55)@R('z', 40)@R('y', -30)), k[1].xf(T(6.55, -4.75, 4.6)@R('z', 100)@R('y', -50)), k[2].xf(T(8.6, -5.2, 4.5)@R('z', 160)@R('y', -40)), k[3].xf(T(5.35, -7.0, 4.75)@R('z', 250)@R('y', -48))]
        A('kumquat', join(kq)); A('ginkgo', join([G_.ginkgo(1).xf(T(6.9, -7.35, 5.0)@R('z', 24)), G_.ginkgo(2).xf(T(6.2, -8.75, 4.7)@R('z', 14))]))
        A('fu', G_.plumfu(1).xf(T(4.35, -8.55, 4.55)@R('z', 20)@R('x', 14)))
        A('leaf', join([G_.shiso(1).xf(T(4.4, -6.4, 3.7)@R('z', 70)), G_.shiso(2).xf(T(8.3, -6.6, 3.7)@R('z', 95)@R('x', -10)), G_.shiso(4, 5).xf(T(-3.6, -8.6, 4.4)@R('z', 10)@R('x', -28)), G_.shiso(6, 5).xf(T(-3.6, -4.5, 4.5)@R('z', 185)@R('x', -26)), G_.shiso(7, 4.6).xf(T(-9.0, -4.2, 4.3)@R('z', 60)@R('x', -10)), G_.shiso(31, 6.6).xf(T(.75, 5.3, 3.3)@R('z', 74)@R('x', -8)), G_.shiso(32, 6.6).xf(T(1.0, 1.6, 3.4)@R('z', 96)@R('x', -6)), G_.shiso(33, 6.4).xf(T(4.6, -1.6, 3.2)@R('z', 12)), G_.shiso(34, 6.4).xf(T(7.8, -1.4, 3.1)@R('z', 150)), G_.shiso(21, 6.4).xf(T(1.2, 2.2, 2.6)@R('z', 80)), G_.shiso(22, 6.4).xf(T(3.6, -.2, 2.5)@R('z', 60)), G_.shiso(23, 6).xf(T(7.0, -1.2, 2.5)@R('z', 110)), G_.shiso(24, 6).xf(T(.6, -1.0, 2.4)@R('z', 20)), G_.shiso(8, 5.2).xf(T(-8.2, 8.7, 4.6)@R('z', 30)@R('x', 16)), T1.nanten(9, .95).xf(T(-4.4, -2.7, 5.5)@R('z', 10)@R('y', -7))]))
        A('berry', T1.berries([(-4.9, -3.1, 5.75), (-4.35, -3.5, 5.6), (-5.4, -3.45, 5.5), (-4.75, -3.75, 5.3)], 2))
        n1, g1 = G_.needles(18, 4.2, 5, 26); M = T(-.6, -2.6, 5.7)@R('z', -38)@R('y', -4); A('leaf', n1.xf(M)); A('gold', g1.xf(M))
    if t == 3:
        A('goldpaper', tray()); A('leaf', bed(-q, -q, q, q, 1.5, srgb('#2f6f22')))
        r = np.random.default_rng(6); gb = []
        for i in range(17): lay = i//8; gb.append(G_.gobo(i, 3.5+r.random()*1.0, .40+.07*r.random()).xf(T(1.85+(i % 8)*1.02+.3*lay+r.normal()*.08, -7.65+r.normal()*.25, 3.95+lay*.78 if i < 16 else 5.5)@R('z', 84+r.normal()*7+(180 if r.random() < .5 else 0))@R('y', r.normal()*3)@R('x', r.random()*360)))
        A('gobo', join(gb))
        sp = [T1.snowpea(i) for i in range(1, 9)]; A('leaf', join([sp[0].xf(T(-.55, -1.1, 5.0)@R('z', 62)@R('y', -10)@R('x', 25)), sp[1].xf(T(.55, -.5, 4.7)@R('z', 78)@R('y', -8)@R('x', -10)), sp[2].xf(T(-1.6, -1.7, 4.8)@R('z', 46)@R('y', -6)@R('x', 14)), sp[3].xf(T(-.3, -4.0, 4.6)@R('z', 100)@R('x', -12)), sp[4].xf(T(.8, 4.0, 4.9)@R('z', 80)@R('x', 18)), sp[5].xf(T(-7.0, 3.2, 4.7)@R('z', 14)@R('x', -10)), sp[6].xf(T(8.7, 2.0, 4.6)@R('z', 70)@R('x', 14)),
            T1.nanten(6, .95).xf(T(1.9, 2.6, 5.7)@R('z', 14)@R('y', -5)), G_.shiso(11, 5).xf(T(8.5, -4.4, 4.3)@R('z', 60)), G_.shiso(12, 5).xf(T(-8.6, -2.6, 4.2)@R('z', 70)), G_.shiso(14, 5.4).xf(T(.75, -7.9, 4.3)@R('z', 84)), G_.shiso(13, 5).xf(T(8.3, 8.4, 4.0)@R('z', 130))]))
        A('berry', T1.berries([(1.3, 2.4, 5.85), (1.85, 2.0, 5.7), (.95, 1.85, 5.6)], 3))
    return e
def dish(n):
    d = pickle.load(open(f'{O}/{n}.pkl', 'rb')); d['zmin'] = min([d['V'][:, 2].min()]+[m.V[:, 2].min() for _, m in d['extras']]); d['zmax'] = np.percentile(np.concatenate([d['V']]+[m.V for k, m in d['extras'] if k not in ('whisker', 'flake', 'gold')])[:, 2], 99.7); return d
def matrix(d, L):
    x, y, r, s, top = L; z = FL+.03-d['zmin']*s if top is None else max(FL+.03-d['zmin']*s, top-d['zmax']*s); return T(x, y, z)@R('z', r)@S(s)
def albedo(name, U):
    im = np.asarray(Image.open(f'{O}/{name}_color.png').convert('RGB'), float)/255; h, w = im.shape[:2]; c = im[np.clip(((1-U[:, 1])*h).astype(int), 0, h-1), np.clip((U[:, 0]*w).astype(int), 0, w-1)]; return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def parts_of(n, d):
    P = [(n, d['V'], d['N'], d['F'], d['U'], None, False)]
    for k, m in d['extras']:
        if len(m.V): P.append((k, m.V, np.nan_to_num(m.normals()), m.F, None, m.C, False))
    return P
def move(P, M):
    A = M[:3, :3]; s = np.cbrt(np.linalg.det(A)); return [(k, V@A.T+M[:3, 3], N@A.T/s, F, U, C, h) for k, V, N, F, U, C, h in P]
SPLIT = {'lacquer', 'rim', 'inner', 'goldpaper'}
def boxparts():
    b, g, i = T1.box(); out = []
    for k, m in (('lacquer', b), ('rim', g), ('inner', i)):
        m2, N = T1.shade_normals(m); out.append((k, m2.V, np.nan_to_num(N), m2.F, None, m2.C, True))
    return out
def tier(t, alone=True, spp=20, rays=48):
    ds = {n: dish(n) for n in LAY[t] if os.path.exists(f'{O}/{n}.pkl')}; box = boxparts(); gar = []
    for k, m in garnish(t):
        if k == 'goldpaper': m2, N = T1.shade_normals(m); gar.append((k, m2.V, np.nan_to_num(N), m2.F, None, m2.C, True))
        else: gar.append((k, m.V, np.nan_to_num(m.normals()), m.F, None, m.C, False))
    # nothing passes through the walls of the box
    for i, g in enumerate(gar):
        if g[0] != 'goldpaper': v = g[1]; q = np.where(v[:, 2] < H+.25, HALF-.16, HALF+.5)[:, None]; r = q-.7; a_ = np.abs(v[:, :2]); v[:, :2] = np.sign(v[:, :2])*np.where(a_ > r, r+(q-r)*np.tanh((a_-r)/(q-r)), a_); gar[i] = (g[0], v, np.nan_to_num(Mesh(v, g[3]).normals()))+g[3:]
    # merge garnish of the same kind
    kinds = {}; 
    for g in gar: kinds.setdefault(g[0], []).append(g)
    gar = []
    for k, L in kinds.items(): o = np.cumsum([0]+[len(g[1]) for g in L]); gar.append((k, np.concatenate([g[1] for g in L]), np.concatenate([g[2] for g in L]), np.concatenate([g[3]+q for g, q in zip(L, o)]), None, np.concatenate([g[5] for g in L]), L[0][6]))
    sg = light.shade_grid(-19, -23, 23, 17, 0.); scene = [('_box', p) for p in box+gar]+[('_shade', sg)]; lay = {}
    for n, d in ds.items():
        M = matrix(d, LAY[t][n]); lay[n] = [M]+[matrix(d, q) for q in ALSO.get(n, [])]; P0 = parts_of(n, d); al = albedo(n, d['U']); v = np.concatenate([p[1] for p in move(P0, M)]); print(f'  {n:10s} x {v[:,0].min():.1f}..{v[:,0].max():.1f} y {v[:,1].min():.1f}..{v[:,1].max():.1f} z {v[:,2].min():.1f}..{v[:,2].max():.1f}')
        for j, M_ in enumerate(lay[n]):
            for p in move(P0, M_): scene.append((n if j == 0 else '_also', p[:5]+(al if p[5] is None else p[5],)+p[6:]))
    occ_ = [(w, p) for w, p in scene if w != '_shade']; Vo = np.concatenate([p[1] for _, p in occ_]); off = np.cumsum([0]+[len(p[1]) for _, p in occ_]); Fo = np.concatenate([p[3]+o for (_, p), o in zip(occ_, off)])
    res = light.bake([(p[0], p[1], p[3], p[2], p[5], p[6]) for _, p in scene], spp, 0., [i for i, (w, _) in enumerate(scene) if w != '_also'])
    aob = [None if w in ('_also', '_shade') else smooth_v(ao(p[1], p[2], Vo, Fo, rays=rays), p[1], p[3]) for w, p in scene]
    G = Glb()
    for (w, p), L, a in zip(scene, res, aob):
        if w == '_shade': al_ = light.shade_alpha(p, L); G.prim('shade', p[1], p[2], p[3], np.stack([al_, al_], 1), G.mat('shade'), LM=(L, L))
        if w == '_box': G.prim(p[0], p[1], p[2], p[3], np.stack([a, a], 1), G.mat(p[0]), C=p[5], LM=(L, L))
    G.save(f'{O}/raw/tier{t}.glb'); print('tier', t, os.path.getsize(f'{O}/raw/tier{t}.glb')//1024, 'KB', flush=True)
    for n, d in ds.items():
        P = parts_of(n, d); al = albedo(n, d['U']); inb = [(L, a) for (w, p), L, a in zip(scene, res, aob) if w == n]
        cache = f'{O}/{n}_alone.pkl'
        old = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else None
        if alone or old is None or len(old) < 3 or [len(x) for x in old[1]] != [len(p[1]) for p in P]:
            v = d['V']; lo, hi = v.min(0), v.max(0); e = max(hi[0]-lo[0], hi[1]-lo[1])*.62+2; cx, cy = (lo[0]+hi[0])/2+e*.12, (lo[1]+hi[1])/2-e*.12; hx, hy = (hi[0]-lo[0])/2+e, (hi[1]-lo[1])/2+e; sg = light.shade_grid(cx-hx, cy-hy, cx+hx, cy+hy, d['zmin']-.01); La = light.bake([(p[0], p[1], p[3], p[2], al if p[5] is None else p[5], p[6]) for p in P+[sg]], spp, d['zmin']-.01); sh = (sg, light.shade_alpha(sg, La.pop())); Va = np.concatenate([p[1] for p in P]); of = np.cumsum([0]+[len(p[1]) for p in P]); Fa = np.concatenate([p[3]+o for p, o in zip(P, of)]); g = 60.; z0 = d['zmin']-.01; GV = np.array([[-g, -g, z0], [g, -g, z0], [g, g, z0], [-g, g, z0]]); Va2 = np.concatenate([Va, GV]); Fa2 = np.concatenate([Fa, np.array([[0, 1, 2], [0, 2, 3]])+len(Va)])
            Aa = [smooth_v(ao(p[1], p[2], Va2, Fa2, rays=rays), p[1], p[3]) for p in P]; pickle.dump((La, Aa, sh), open(cache, 'wb'))
        La, Aa, sh = pickle.load(open(cache, 'rb')); G = Glb(); R_ = f'{O}/{n}_'
        m = G.mat('food', pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex(webp(R_+'color.png', 80))), metallicRoughnessTexture=dict(index=G.tex(webp(R_+'rough.png', 62))), metallicFactor=0), normalTexture=dict(index=G.tex(webp(R_+'normal.png', 78))))
        for i, p in enumerate(P): G.prim('food' if i == 0 else p[0], p[1], p[2], p[3], np.stack([Aa[i], inb[i][1]], 1), m if i == 0 else G.mat(p[0]), U=p[4], C=p[5], LM=(La[i], inb[i][0]))
        sg, a_ = sh; G.prim('shade', sg[1], sg[2], sg[3], np.stack([a_, a_], 1), G.mat('shade'), LM=(sg[5], sg[5]))
        G.save(f'{O}/raw/{n}.glb'); print('  wrote', n, os.path.getsize(f'{O}/raw/{n}.glb')//1024, 'KB', flush=True)
    f = lambda M, L: dict(x=round(L[0], 3), y=round(float(M[2, 3]), 3), z=round(-L[1], 3), r=L[2], s=L[3]); json.dump({n: dict(tier=t, **f(Ms[0], LAY[t][n]), **({'also': [f(M, q) for M, q in zip(Ms[1:], ALSO[n])]} if n in ALSO else {})) for n, Ms in lay.items()}, open(f'{O}/lay{t}.json', 'w'))
def lid(spp=24):
    keep = {}
    class Cap(Glb):
        def prim(self, name, V, N, F, AO, mat, U=None, C=None, LM=None): keep[name] = (name, V, np.nan_to_num(N), F, U, C, False)
        def mat(self, *a, **k): return 0
        def save(self, p): pass
    old = T1.Glb; T1.Glb = Cap; T1.lid(); T1.Glb = old; P = list(keep.values()); P = [(k, V+[0, 0, .05], N, F, U, C, h) for k, V, N, F, U, C, h in P]; sg = light.shade_grid(-17, -20, 20, 17, 0.); L = light.bake([(p[0], p[1], p[3], p[2], p[5], p[6]) for p in P+[sg]], spp, 0.); q = np.hypot(P[0][1][:, 0], P[0][1][:, 1]) < 2.5; L[0][q] = np.median(L[0][q], 0); G = Glb()
    for p, l in zip(P, L): G.prim(p[0], p[1], p[2], p[3], np.ones((len(p[1]), 2)), G.mat(p[0]), U=p[4], C=p[5], LM=(l, l))
    a = light.shade_alpha(sg, L[-1]); G.prim('shade', sg[1], sg[2], sg[3], np.stack([a, a], 1), G.mat('shade'), LM=(sg[5], sg[5])); G.save(f'{O}/raw/lid.glb'); print('lid', os.path.getsize(f'{O}/raw/lid.glb')//1024)
if __name__ == '__main__':
    if 'lid' in sys.argv: lid()
    fast = 'fast' in sys.argv
    for a in sys.argv[1:]:
        if a.isdigit(): tier(int(a), not fast and 'keep' not in sys.argv, 5 if fast else 20, 16 if fast else 48)
