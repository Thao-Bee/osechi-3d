from look import *
SSS = (.55, (1, .76, .5), .28); N = 6; TRIS = 12000; TUNE = (1.12, 1.15, 1.22)
def piece(k):
    """slice of lotus root, simmered: flower edge, long holes, brownish rims"""
    r = np.random.default_rng(960+k); n = [9, 8, 9, 10, 8, 9][k % 6]; hs = []; ph = r.random()*.3
    for j in range(n): a = 2*np.pi*j/n+ph+.05*r.normal(); hs.append((1.50*math.cos(a), 1.50*math.sin(a), a, .30+.09*r.random(), .52+.16*r.random()))
    cx, cy = r.normal(size=2)*.07; sq = 1+.05*r.normal(); H = .78+.12*r.random(); tl = r.normal()*.05
    def o2(P):
        x, y = P[:, 0]*sq, P[:, 1]; a = np.arctan2(y, x); q = np.hypot(x, y); d = q-2.62*(1+.050*np.cos(n*(a-ph)+.25*np.sin(a*2+k))+.022*np.sin(a*3+k*2))
        for hx, hy, ha, hw, hl in hs: u = (x-hx)*math.cos(ha)+(y-hy)*math.sin(ha); v = -(x-hx)*math.sin(ha)+(y-hy)*math.cos(ha); w = hw*(1+.38*u/hl); d = smax(d, -(np.sqrt((u/hl)**2+(v/w)**2)-1)*hw, .06)
        d = smax(d, -(np.hypot(x-cx, y-cy)-.19), .05)
        for j in range(3): aa = j*2.1+k; d = smax(d, -(np.hypot(x-.52*math.cos(aa), y-.52*math.sin(aa))-.06), .03)
        return d
    def f(P):
        o = o2(P+.05*fbm(P, .8, 2, seed=k)[:, None]); d = np.abs(P[:, 2]-H/2-tl*P[:, 0])-H/2; e = .09; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
    m = sdf_mesh(f, (-3.1, -3.1, -.35), (3.1, 3.1, H+.35), .016); P = m.V.copy(); o = o2(P); a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); face = smooth(.5, .8, np.abs(m.normals()[:, 2])); out_ = smooth(2.2, 2.45, q)
    fib = ridged(np.stack([np.cos(a)*8, np.sin(a)*8, q*.6], 1), 1.6, 4, seed=k); spk = smooth(.24, .08, worley(P, .14, 1, k)[0][:, 0])*smooth(.0, .35, fbm(P, 1.6, 2, seed=k)); gr = fbm(P, 9, 4, seed=k)
    m.displace(face*(-.006*smooth(.6, .95, fib)+.030*fbm(P, 1.1, 3, seed=k)+.005*gr-.010*spk)+(1-face)*(.018*fbm(P*[1, 1, 3], 2, 3, seed=k)+.006*gr))
    c = mix(srgb('#c2a77c'), srgb('#d8c49d'), np.clip(.5+.8*fbm(P, .9, 4, seed=k), 0, 1)); c = mix(c, srgb('#a5804f'), .55*smooth(-.10, .0, o)*face+.35*(1-face)); c = mix(c, srgb('#b0905f'), .35*smooth(.55, .95, fib)*face); c = mix(c, srgb('#7d5a35'), .40*spk); c = mix(c, srgb('#a9875a'), .40*smooth(.05, .5, fbm(P, .8, 4, seed=k+5))); c = mix(c, srgb('#8f6a41'), .30*out_*(1-face)); c = c*(1+.14*gr)[:, None]; m.C = c
    m.R = np.clip(.40+.18*fbm(P, 1.6, 3, seed=k+6)+.06*gr, .22, .66); return m
