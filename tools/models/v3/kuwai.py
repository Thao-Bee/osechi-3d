from look import *
SSS = (.55, (1, .75, .38), .3); N = 4; TRIS = 11000
CURVE = [[(0, 0, 0), (.05, 0, .9), (.22, .05, 1.8), (.62, .1, 2.6), (1.15, .1, 3.15)], [(0, 0, 0), (-.05, .05, .9), (-.12, .15, 1.9), (-.05, .4, 2.8), (.15, .8, 3.5)], [(0, 0, 0), (.06, -.05, .9), (.2, -.12, 1.7), (.5, -.2, 2.4), (.95, -.2, 2.9)], [(0, 0, 0), (-.02, .02, .9), (-.15, -.05, 1.8), (-.42, -.1, 2.6), (-.8, -.1, 3.2)]]
def piece(k):
    """arrowhead bulb, peeled below, with its bent green shoot"""
    r = np.random.default_rng(920+k); C = spline(CURVE[k], 220)+[0, 0, 1.0]; tr = cKDTree(C); u = np.linspace(0, 1, 220); rad = np.interp(u, [0, .2, .5, .8, .93, 1], [.50, .43, .36, .24, .15, .05]); jr = r.normal(size=8)*.03; W = 1.72+.08*r.random()
    def f(P):
        q = P*[1/W, 1/W, 1/1.42]; n = np.linalg.norm(q, axis=1); d = (n-1)*1.55; Rz = W*.96*np.sqrt(np.clip(1.02-(P[:, 2]/1.62)**2, .02, 1))
        for j in range(8): a = j*np.pi/4+.1*k; d = smax(d, (P[:, 0]*math.cos(a)+P[:, 1]*math.sin(a)-Rz*(.965+jr[j]))*.9, .20)
        d = smax(d, -1.12-P[:, 2], .16); dd, ii = tr.query(P, workers=-1); s = u[ii]; return smin(d, dd-rad[ii]*(1-.06*np.exp(-((s-.38)/.03)**2)-.05*np.exp(-((s-.66)/.03)**2)), .10)
    m = sdf_mesh(f, (-2.2, -2.2, -1.5), (2.3, 2.2, 5.0), .015); P = m.V.copy(); dd, ii = tr.query(P); su = u[ii]; spr = smooth(.12, .02, dd-rad[ii]-.02)*smooth(1.25, 1.6, P[:, 2]); ang = np.arctan2(P[:, 1]-C[ii, 1], P[:, 0]-C[ii, 0])
    she = np.exp(-((su-.40-.06*np.sin(ang))/.012)**2)+np.exp(-((su-.68-.05*np.sin(ang+1))/.012)**2); lon = ridged(np.stack([np.cos(ang)*3, np.sin(ang)*3, su*1.2], 1), 1.8, 3, seed=k)
    m.displace(.028*fbm(P, 1.3, 3, seed=k)+.006*fbm(P, 7, 3, seed=k)+spr*(-.030*she+.012*lon)+(1-spr)*.004*np.sin(np.arctan2(P[:, 1], P[:, 0])*36+3*fbm(P, 1, 2)))
    c = mix(srgb('#cfae5e'), srgb('#e3ca86'), np.clip(.5+.8*fbm(P, 1.0, 4, seed=k), 0, 1)); c = mix(c, srgb('#b08a3e'), .40*smooth(.55, .95, ridged(P*[1, 1, .5], 1.5, 4, seed=k))+.30*smooth(.1, .5, fbm(P, 1.8, 4, seed=k+5)))
    sc = mix(srgb('#c9b25e'), srgb('#8b8a3e'), smooth(.2, .95, su+.12*fbm(P, 2, 2))); sc = mix(sc, srgb('#7a5f2a'), np.clip(.55*she+.30*smooth(.6, .95, lon)+.5*smooth(.94, 1, su), 0, 1)); m.C = mix(c, sc, spr)*(1+.10*fbm(P, 7, 4, seed=k+2))[:, None]; m.R = np.clip(.38+.16*fbm(P, 1.8, 3, seed=k+7), .22, .6); return m
