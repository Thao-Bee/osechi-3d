from look import *
SSS = (.45, (1, .6, .18), .24); N = 1; TRIS = 30000; TUNE = (1.24, 1.19, 1.04)
def nut(k):
    """candied chestnut: dull triangular dome with a flat base and peeled facets"""
    s = ball(280, 440); P = s.V.copy(); r = np.random.default_rng(1180+k); a = np.arctan2(P[:, 1], P[:, 0]); V = P*[1.30, 1.18, .88]; V *= (1+.08*np.cos(3*a+.5)[:, None]*np.sqrt(np.clip(1-P[:, 2:]**2, 0, 1))); V[:, 2] = np.where(V[:, 2] < -.42, -.42+(V[:, 2]+.42)*.25, V[:, 2])
    for i in range(13): th = i*2.4+k; ph = .2+1.3*((i*.618) % 1); n = np.array([math.cos(th)*math.sin(ph), math.sin(th)*math.sin(ph), math.cos(ph)]); q = V@n; V = V-np.outer(np.clip(q-q.max()*.95, 0, None)*.8, n)
    m = outward(Mesh(V, s.F)); w = ridged(P*[1.4, 1.4, 3], 1.3, 4, seed=k); gr = fbm(P, 9, 4, seed=k); m.displace(-.030*smooth(.62, .97, w)+.045*fbm(P, 1.2, 3, seed=k)+.012*fbm(P, 4, 3, seed=k+5)+.006*gr)
    c = mix(srgb('#c98a1c'), srgb('#dda838'), np.clip(.5+.9*fbm(P, 1.1, 4, seed=k), 0, 1)); c = mix(c, srgb('#a06a1e'), .45*smooth(.70, .97, w)+.25*smooth(.1, .5, fbm(P, 1.7, 3, seed=k+6))); m.C = c*(1+.10*gr)[:, None]; m.R = np.clip(.36+.26*fbm(P, 1.8, 3, seed=k+2)+.05*gr, .16, .6); return m
def inner(P):
    """inside radius of the porcelain dish at each height"""
    a = np.arctan2(P[:, 1], P[:, 0]); q = np.interp(P[:, 2], [.33, .55, 1.2, 2.2, 2.95, 4.5], [1.9, 2.3, 2.62, 2.72, 2.80, 2.9]); n = 2+2.2*smooth(.6, 2.6, q); return q*(np.abs(np.cos(a))**n+np.abs(np.sin(a))**n)**(-1/n)
def piece(k):
    """mashed sweet potato heaped in a small dish, candied chestnuts pressed into it"""
    pos = [(0, T(-1.15, 1.05, 2.72)@R('z', 20)@R('x', 22)@R('y', -18)), (1, T(1.22, .85, 2.70)@R('z', 130)@R('x', 24)@R('y', 14)), (2, T(-1.05, -1.10, 2.66)@R('z', 250)@R('x', -26)@R('y', 8)), (3, T(1.10, -1.25, 2.60)@R('z', 40)@R('x', -24)@R('y', 16)), (4, T(.05, -.02, 3.45)@R('z', 75)@R('x', 12)@R('y', -10))]
    ns = [nut(i).xf(M@S(.86)) for i, M in pos]; tr = [cKDTree(n.V[::5]) for n in ns]
    def top(P):
        q = np.hypot(P[:, 0], P[:, 1]); Q = np.c_[P[:, :2], 0*q]; return 3.15-.10*q**1.8+.34*fbm(Q, .62, 3, seed=3)+.26*(1-np.abs(fbm(Q+.3*fbm(Q, .8, 2)[:, None], 1.15, 3, seed=8))*2.6)*.6
    def f(P):
        q = np.hypot(P[:, 0], P[:, 1]); dn = np.full(len(P), .7)
        for t in tr: dn = np.minimum(dn, t.query(P, workers=-1, distance_upper_bound=.7)[0])
        return smax((P[:, 2]-top(P)-.22*np.exp(-(dn/.28)**2))*.7, np.maximum((q-inner(P)-.05)*.9, .36-P[:, 2]), .03)
    m = sdf_mesh(f, (-3.1, -3.1, .1), (3.1, 3.1, 4.4), .020); P = m.V.copy(); W_ = P+.25*fbm(P, .8, 2)[:, None]; fib = ridged(W_*[1, .5, 1], 1.8, 5); w1 = worley(W_, .30, 2, 2)[0]; crumb = smooth(.0, .28, w1[:, 1]-w1[:, 0]); g1 = worley(P, .11, 1, 4)[0][:, 0]; g2 = fbm(P, 8, 4)
    m.displace(.022*(crumb-.7)*smooth(-.1, .35, fbm(P, 1.0, 3, seed=6))+.075*fbm(P, 1.9, 4)-.030*smooth(.55, .95, fib)+.006*smooth(.5, .1, g1)+.010*g2)
    c = mix(srgb('#c88a1c'), srgb('#dfae3c'), np.clip(.5+1.0*fbm(P, 1.3, 4), 0, 1)); c = mix(c, srgb('#a2690f'), .45*smooth(.6, .95, fib)+.12*(1-crumb)); m.C = c*(1+.12*g2)[:, None]; m.R = np.clip(.38+.22*fbm(P, 1.6, 4)+.05*g2, .20, .62); return join([m]+ns)
