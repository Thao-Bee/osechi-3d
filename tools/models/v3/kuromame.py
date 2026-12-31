from look import *
SSS = (.0, (1, .3, .3), .1); N = 7; TRIS = 700; SOFT = 0
def piece(k):
    """sweet black bean: plump, thin wet skin, hardly wrinkled"""
    r = np.random.default_rng(1150+k); s = ball(150, 240); P = s.V.copy(); a, b, c = .70+.06*r.random(), .56+.05*r.random(), .53+.05*r.random(); m = outward(Mesh(P*[a, b, c], s.F))
    w = ridged(P*[1, 1.6, 1.6], 2.0, 4, seed=k); wrk = [.0, .016, .0, .022, .006, .0, .012][k % 7]; hil = np.exp(-((P[:, 0]/.24)**2+(P[:, 2]/.08)**2)**2)*(P[:, 1] < 0)
    m.displace(.016*fbm(P, 1.1, 3, seed=k)+wrk*smooth(.5, .95, w)*smooth(-.2, .5, fbm(P, 1, 2, seed=k+9))-.014*hil+.0015*fbm(P, 12, 3))
    c_ = mix(srgb('#1d1213'), srgb('#0d090a'), smooth(-.3, .3, fbm(P, 1.8, 3, seed=k))); c_ = mix(c_, srgb('#3c1d1e'), .5*smooth(.1, .5, fbm(P, 1.6, 3, seed=k+3))); m.C = mix(c_, srgb('#4b3a34'), .8*hil); m.R = np.clip(.17+.10*fbm(P, 2.2, 4, seed=k+5)+.03*fbm(P, 14, 2)+.25*hil, .09, .5); return m
