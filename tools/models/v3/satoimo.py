from look import *
SSS = (.7, (1, .72, .40), .40); N = 6; TRIS = 8000
def piece(k):
    """taro peeled into a six-sided barrel, simmered in pale dashi"""
    r = np.random.default_rng(900+k); H = 1.22+.16*r.random(); W = 1.62+.16*r.random(); jit = r.normal(size=6)*.05; jt = r.normal(size=6)*.05; b0 = .30+.08*r.random(); tx = r.normal(size=2)*.07; ov = 1+.07*r.normal()
    def f(P):
        z = P[:, 2]/H; Rz = W*(1-b0*z*z+.05*z); d = None; q_ = P[:, 0]*ov
        for j in range(6): a = j*np.pi/3+jit[j]; q = (q_*math.cos(a)+P[:, 1]*math.sin(a)-Rz*(1+jt[j]))*.93; d = q if d is None else smax(d, q, .36)
        return smax(d, np.abs(P[:, 2]+tx[0]*P[:, 0]+tx[1]*P[:, 1])-H, .40)
    m = sdf_mesh(f, (-2.4, -2.4, -1.8), (2.4, 2.4, 1.8), .014); P = m.V.copy(); a = np.arctan2(P[:, 1], P[:, 0]); capf = smooth(.6, .85, np.abs(m.normals()[:, 2])); q = np.hypot(P[:, 0], P[:, 1])
    kn = .060*fbm(P, .8, 3, seed=k)+.010*fbm(P, 3.0, 3, seed=k+1); shave = np.sin(a*30+2*fbm(P, 1, 2, seed=k))*.0035*(1-capf); ring = np.exp(-((q-W*.70-.07*fbm(P, 1.6, 2, seed=k))/.035)**2)*capf
    fleck = smooth(.30, .10, worley(P, .21, 1, k)[0][:, 0])*smooth(.05, .35, fbm(P, 1.5, 2, seed=k+9)); slime = fbm(P, 11, 3, seed=k)
    m.displace(kn+shave-.004*ring-.006*fleck+.0035*slime)
    c = mix(srgb('#d3b37c'), srgb('#e6cd9c'), np.clip(.5+.8*fbm(P*[1, 1, .6], .9, 4, seed=k), 0, 1)); c = mix(c, srgb('#b07f45'), .50*smooth(.0, .5, fbm(P, 1.4, 4, seed=k+4))+.25*smooth(.2, -1.2, P[:, 2])); c = mix(c, srgb('#a5763f'), .22*ring); c = mix(c, srgb('#8a5a34'), .38*fleck); c = c*(1+.10*fbm(P, 8, 4, seed=k+2))[:, None]
    m.C = c; m.R = np.clip(.22+.10*fbm(P, 1.6, 3, seed=k+3)+.05*slime, .13, .42); return m
