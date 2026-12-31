from look import *
SSS = (.6, (1, .38, .12), .3); N = 8; TRIS = 8000
def piece(k):
    """carrot cut as a twisted plum flower"""
    r = np.random.default_rng(940+k); R0 = 1.92*(1+.05*r.normal()); sx = 1+.04*r.normal(); pj = r.normal(size=5)*.05; tk = 1.12+.10*r.normal()
    def Ro(a): n = np.round(a*5/(2*np.pi)).astype(int) % 5; return R0*(1+pj[n]*np.abs(np.cos(2.5*a)))*(.80+.20*np.abs(np.cos(2.5*a))**.62)
    def parts(P): a = np.arctan2(P[:, 1], P[:, 0]*sx); q = np.hypot(P[:, 0]*sx, P[:, 1]); rr_ = q/R0; t = ((a*5/(2*np.pi))+.5) % 1; top = tk-.42*t**1.25*smooth(.08, .70, rr_)*smooth(1., .94, t); return a, q, rr_, t, top
    def f(P): a, q, rr_, t, top = parts(P); return smax(smax((q-Ro(a))*.72, (P[:, 2]-top)*.85, .11), -P[:, 2], .10)
    m = sdf_mesh(f, (-2.3, -2.3, -.12), (2.3, 2.3, 1.5), .014); P = m.V.copy(); a, q, rr_, t, top_ = parts(P); N_ = m.normals(); top = smooth(.45, .75, np.abs(N_[:, 2]))
    fib = ridged(np.stack([np.cos(a)*6, np.sin(a)*6, rr_*1.2], 1), 1.7, 4, seed=k); wob = .05*np.cos(5*a+1)+.05*fbm(P, 1.6, 2, seed=k); core = smooth(.43, .37, rr_+wob); rim_ = np.exp(-((rr_+wob-.40)/.028)**2)
    m.displace(.030*fbm(P, 1.1, 3, seed=k)+.008*fbm(P, 5, 3, seed=k)-.007*smooth(.6, .95, fib)*top+.012*core*top-.008*rim_*top)
    c = mix(srgb('#c4571c'), srgb('#d8752f'), np.clip(.5+.8*fbm(P, 1.1, 4, seed=k), 0, 1)); c = mix(c, srgb('#dc9048'), .50*core*top); c = mix(c, srgb('#e3a765'), .38*rim_*top); c = mix(c, srgb('#a8420f'), .38*smooth(.55, .95, fib)*top); c = mix(c, srgb('#b24a14'), .35*(1-top)); c = c*(1+.12*fbm(P, 9, 4, seed=k+3))[:, None]; m.C = c
    m.R = np.clip(.36+.18*fbm(P, 1.5, 3, seed=k+4)+.08*smooth(.55, .95, fib), .2, .62); return m
