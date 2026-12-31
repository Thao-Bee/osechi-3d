import os; W_ = os.environ['OSECHI']
from look import *
import numba as nb
SSS = (.6, (1, .85, .7), .14); N = 1; TRIS = 90000; SOFT = 0; UVS = 3; PAD = 3; CAGE = .022; TUNE = (1.2, 1.17, 1.12); LIFT = .25
RIM = 2.25
def rin(z): return 2.42*np.sqrt(np.clip(1-((RIM-np.minimum(z, RIM))/1.98)**2, .0, 1))
@nb.njit(cache=True)
def ropes(X, rad, link, kink, own, steps, seed):
    """soft strands and roe fall into the citrus cup and tangle; nothing shares the same space"""
    n = len(X); V = np.zeros_like(X); dt = 1/90.; cell = .175; G = 66; head = np.empty((G, G, G), np.int64); nxt = np.empty(n, np.int64)
    for st in range(steps):
        X0 = X.copy()
        for i in range(n):
            if rad[i] > .1 and st < 330: V[i] = 0; continue
            V[i, 2] -= 25*dt; V[i] *= .93
            if rad[i] > .1: V[i, 0] *= .55; V[i, 1] *= .55
            X[i] += V[i]*dt
        for it in range(7):
            for c in range(len(link)):
                i, j = int(link[c, 0]), int(link[c, 1]); d = X[j]-X[i]; l = math.sqrt((d*d).sum())+1e-9; k = d*(.5*(l-link[c, 2])/l); X[i] += k; X[j] -= k
            for c in range(len(kink)):
                i, j = int(kink[c, 0]), int(kink[c, 1]); d = X[j]-X[i]; l = math.sqrt((d*d).sum())+1e-9; w = .5*kink[c, 3]*(l-kink[c, 2])/l; X[i] += d*w; X[j] -= d*w
            head[:] = -1
            for i in range(n):
                a, b, c = [min(G-1, max(0, int((X[i, q]+(5. if q < 2 else 1.))/cell))) for q in range(3)]; nxt[i] = head[a, b, c]; head[a, b, c] = i
            for i in range(n):
                a, b, c = [min(G-1, max(0, int((X[i, q]+(5. if q < 2 else 1.))/cell))) for q in range(3)]
                big = rad[i] > .1; K = 3 if big else 1
                for da in range(-K, K+1):
                    for db in range(-K, K+1):
                        for dc in range(-K, K+1):
                            if not (0 <= a+da < G and 0 <= b+db < G and 0 <= c+dc < G): continue
                            j = head[a+da, b+db, c+dc]
                            while j >= 0:
                                if (j > i or (big and rad[j] < .1)) and (big or rad[j] < .1) and not (own[i] == own[j] and own[i] >= 0 and abs(i-j) < 3):
                                    d = X[j]-X[i]; l2 = (d*d).sum(); m = rad[i]+rad[j]
                                    if l2 < m*m and l2 > 1e-12: l = math.sqrt(l2); wi = 1.; wj = 1.; k = d*((m-l)/l/(wi+wj)*.9); X[i] -= k*wi; X[j] += k*wj
                                j = nxt[j]
            for i in range(n):
                if rad[i] > .1 and st < 330: X[i] = X0[i]; continue
                z = X[i, 2]; q = math.sqrt(X[i, 0]**2+X[i, 1]**2)+1e-9
                if z < 2.25: t = (2.25-z)/1.98; lim = 2.42*math.sqrt(max(1-t*t, 0))-rad[i]
                else: lim = 2.36-rad[i]+.10*min(z-2.25, 2.)
                if z < 1.15+rad[i]: X[i, 2] = 1.15+rad[i]
                lid = max(3.45, 6.2-.014*st)-.15*q*q-.02*q
                if rad[i] < .1 and z > lid: X[i, 2] = lid
                lim = max(lim, .35)
                if q > lim: X[i, 0] *= lim/q; X[i, 1] *= lim/q
        for i in range(n):
            V[i] = (X[i]-X0[i])/dt; s = math.sqrt((V[i]**2).sum())
            if s > 8: V[i] *= 8/s
    return X
def sim():
    p = (W_+'/v3/out/namasu_sim.npz')
    if os.path.exists(p): d = np.load(p); return d['X'], d['own'], d['rad'], d['col'], d['w']
    r = np.random.default_rng(5); ns = 620; nn = 17; X = []; rad = []; link = []; kink = []; own = []; col = []; wd = []
    for i in range(ns):
        L = 2.3+1.5*r.random(); s = L/(nn-1); w = .050+.014*r.random(); an = r.random()*6.283; cur = r.normal()*.05; a = an+cur*np.arange(nn); p = np.stack([np.cumsum(np.cos(a)), np.cumsum(np.sin(a)), 0*a], 1)*s; p -= p.mean(0); p[:, :2] *= min(1, 2.1/np.hypot(p[:, 0], p[:, 1]).max()); p += [r.normal()*.45, r.normal()*.45, 1.3+i*.012+.05*r.normal()]; o = i*nn
        X.append(p); rad += [w]*nn; own += [i]*nn; col.append(r.random() < .28); wd.append(w); link += [(o+j, o+j+1, s) for j in range(nn-1)]; kink += [(o+j, o+j+q_, q_*s*.995, k_) for q_, k_ in ((2, .45), (4, .12)) for j in range(nn-q_)]
    o = ns*nn; pr = []
    while len(pr) < 26: a, q = r.random()*6.28, .75*r.random()**.6; pr.append((q*math.cos(a), q*math.sin(a), 4.1+.10*len(pr)))
    X.append(np.array(pr)); rad += [.205+.012*r.normal() for _ in pr]; own += [-1]*len(pr); rad = np.array(rad)
    X = ropes(np.concatenate(X), rad, np.array(link), np.array(kink), np.array(own), 560, 1); np.savez((W_+'/v3/out/namasu_sim.npz'), X=X, own=np.array(own), rad=rad, col=np.array(col), w=np.array(wd)); return X, np.array(own), rad, np.array(col), np.array(wd)
def cup():
    prof = np.array([(0, .30), (1.3, .40), (2.0, .92), (2.40, 1.65), (2.48, 2.22), (2.55, 2.30), (2.78, 2.31), (2.88, 2.22), (2.92, 1.7), (2.68, .88), (2.05, .30), (1.2, .05), (0, 0)]); nu, nv = 620, 900; p = spline(np.c_[prof, 0*prof[:, 0]], nu)[:, :2]; p[0, 0] = p[-1, 0] = 0
    m = outward(surf(lambda u, v: np.stack([np.interp(u, np.linspace(0, 1, nu), np.maximum(p[:, 0], 0))*np.cos(2*np.pi*v), np.interp(u, np.linspace(0, 1, nu), np.maximum(p[:, 0], 0))*np.sin(2*np.pi*v), np.interp(u, np.linspace(0, 1, nu), p[:, 1])], 1), nu, nv, wrap_v=True)); u = m.u; P = m.V.copy(); q = np.hypot(P[:, 0], P[:, 1]); outer = smooth(2.70, 2.82, q+.10*fbm(P, 2, 2))*(u > .3); outer = np.maximum(outer, smooth(.60, .64, u)); pore = smooth(.44, .12, worley(P, .15, 1, 5)[0][:, 0]); lum = fbm(P, .6, 3); gr = fbm(P, 9, 4); a = np.arctan2(P[:, 1], P[:, 0])
    core = np.where((u < .02) | (u > .98), 0, 1); m.displace(core*(outer*(-.028*pore+.10*lum+.02*fbm(P, 3, 3))+(1-outer)*(.035*fbm(P, 2.6, 4)+.012*gr+.03*np.sin(a*10)*smooth(.8, 2, q)*(u < .3)))); pith = mix(srgb('#e8dcb4'), srgb('#d8c68c'), np.clip(.5+fbm(P, 2.4, 4), 0, 1)); rind = mix(srgb('#dba51c'), srgb('#e9c040'), np.clip(.5+fbm(P, .8, 4)*1.2, 0, 1)); rind = mix(rind, srgb('#b27f12'), .45*pore); rind = mix(rind, srgb('#8f9a34'), .35*smooth(1.0, .0, P[:, 2]+.6*fbm(P, .7, 3)))
    m.C = mix(pith, rind, outer)*(1+.08*gr)[:, None]; m.R = np.where(outer > .5, .38+.08*pore, .62); return m
def piece(k, lo=False):
    X, own, rad, col, w = sim(); ms = [cup()] if not lo else []; r = np.random.default_rng(8)
    for i in range(len(col)):
        p = X[own == i]; C = spline(p, 70); C = np.stack([np.convolve(np.pad(C[:, j], 2, 'edge'), np.ones(5)/5, 'valid') for j in range(3)], 1); sq = .80+.25*r.random()
        if lo: ii = np.round(np.linspace(0, 69, 20)).astype(int); t = np.linspace(-1, 1, 70)[ii]; e = (1-.35*np.clip((np.abs(t)-.94)/.06, 0, 1)**2); ms.append(outward(tube(C[ii], w[i]*e*(1+.08*np.sin(t*5+i)), w[i]*sq*e, 8, 4.5))); continue
        t = np.linspace(-1, 1, 70); e = (1-.35*np.clip((np.abs(t)-.94)/.06, 0, 1)**2); g = tube(C, w[i]*1.0*e*(1+.08*np.sin(t*5+i)), w[i]*sq*e, 28, 4.5); Q = np.c_[g.u*9+i*3.1, np.cos(g.v), np.sin(g.v)]; f = fbm(Q*[.5, 2, 2], 1, 3); g = outward(g); g.displace(.010*f+.006*ridged(Q*[.35, 3, 3], 1, 2))
        g.C = (mix(srgb('#bf5f26'), srgb('#d98645'), np.clip(.5+f, 0, 1)) if col[i] else mix(srgb('#f0ede4'), srgb('#e0dbcb'), np.clip(.5+1.2*f, 0, 1)))*(1+.10*fbm(Q*[2, 5, 5], 1, 3))[:, None]; g.R = np.clip(.32+.2*f, .18, .6); ms.append(g)
    roe = X[own < 0]
    for i, p in enumerate(roe):
        s = ball(*((40, 64) if not lo else (9, 16))); q = s.V.copy(); s.V = p+q*rad[own < 0][i]*.99*(1+.03*r.normal(size=3)); ey = r.normal(size=3); ey[2] = abs(ey[2])*.6; ey /= np.linalg.norm(ey); s.C = mix(srgb('#cf4a14'), srgb('#e2742a'), np.clip(.5+.5*q[:, 2]+.2*r.normal(), 0, 1)); s.C = mix(s.C, srgb('#a02c0a'), .8*smooth(.80, .96, q@ey)); s.R[:] = .10; ms.append(outward(s))
    if lo:
        reset(); c = decimate(cup(), 9000); return join([Mesh(m.V, m.F) for m in [c]+ms])
    return join(ms)
