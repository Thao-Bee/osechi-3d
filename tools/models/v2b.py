"""Second version, tiers 2 and 3."""
import sys
from lib import *
import dishes2 as D2, dishes1 as D1
low = lambda v, t: (reset(), decimate(v, t))[1]
def ebi():
    vs = []; wk = []
    for k in range(3): m, w = D2.prawn(k); vs.append(m); wk.append(w)
    pl = []; ex = []
    for i in range(4):
        k = [0, 1, 2, 0][i]; M0 = R('x', [70, 66, 72, 64][i]); m = vs[k].xf(M0); c = (m.V.min(0)+m.V.max(0))/2; s = [1.0, 1.03, .99, 1.02][i]
        M = R('z', [-20, -15, -20, -18][i])@T(-c[0], -c[1], 0)@M0@S(s); m = vs[k].xf(M); c = (m.V.min(0)+m.V.max(0))/2; M = T([.12, -.12, .10, -.05][i]-c[0], (i-1.5)*2.18-c[1], .05-np.percentile(m.V[:, 2], .3)+.14*i)@M; pl.append((k, M)); ex.append(wk[k].xf(M))
    w = join(ex); soft = lambda x, l, r: np.sign(x)*np.where(np.abs(x) > l, l+r*np.tanh((np.abs(x)-l)/(r*2.2)), np.abs(x)); w.V[:, 0] = soft(w.V[:, 0], 5.3, .8); w.V[:, 1] = soft(w.V[:, 1], 4.6, .75); w.V[:, 2] = np.maximum(soft(w.V[:, 2], 3.4, .7), .06)
    return finish_dish('ebi', vs, pl, [11500]*3, 2048, cage=.035, extras=[('whisker', w)], maxlen=0)
def buri():
    src = open(D2.__file__).read(); body = src[src.index('def buri'):src.index('# ------------------------------------------------------------------ namasu')]
    body = body.replace("    from matplotlib.path import Path", "    shapes += [[(-4.0, -.6), (-3.0, 1.5), (-1.0, 2.35), (1.2, 2.3), (3.2, 1.4), (4.0, -.1), (3.3, -1.3), (1.0, -1.9), (-1.8, -2.0), (-3.6, -1.7)], [(-3.9, -1.2), (-3.5, .9), (-1.9, 2.25), (.5, 2.4), (2.6, 1.9), (3.9, .6), (3.7, -.8), (1.8, -1.7), (-.8, -2.1), (-3.0, -2.0)]]\n    from matplotlib.path import Path")
    a = body.index('    pl = [(0, T(-1.2'); body = body[:a]+"""    out = []
    for i in range(4):
        M = T([-.10, .12, -.08, .10][i], 3.45-i*2.45, 1.0)@R('z', [-4, 3, -2, 4][i])@R('x', [30, 33, 31, 33][i])@T(0, 0, -.8); z = vs[i].xf(M).V[:, 2].min(); out.append((i, T(0, 0, .02-z)@M))
    return finish_dish('buri', vs, out, [4000]*4, 2048)
"""
    ns = dict(D2.__dict__); exec(body, ns); return ns['buri']()
def roe(pos, seed, rad=.235):
    r = np.random.default_rng(seed); ms = []
    for p in pos:
        s = sphere(13, 20); q = s.V.copy(); s.V = q*rad*(1+.06*r.normal()); a = r.random()*6.28; ey = np.array([math.cos(a)*.6, math.sin(a)*.6, .5]); ey /= np.linalg.norm(ey); s.C = mix(srgb('#f2500c'), srgb('#ff8420'), np.clip(.4+.4*q[:, 2]+.2*r.random(), 0, 1)); s.C = mix(s.C, srgb('#c22a02'), smooth(.80, .97, q@ey)); s.V += p; ms.append(s)
    return join(ms)
def namasu():
    src = open(D2.__file__).read(); body = src[src.index('def namasu'):src.index('# ------------------------------------------------------------------ simmered')]
    body = body.replace("extras=[('zest', join(ms))])", "extras=[('zest', join(ms)), ('roe', EXTRA)])").replace('range(470)', 'range(560)').replace('w = .078+r.random()*.022', 'w = .066+r.random()*.022')
    r = np.random.default_rng(9); pos = []
    for lay, lim, n in ((0, 1.35, 400), (1, .95, 300), (2, .5, 200)):
        for _ in range(n):
            a = r.random()*6.28; q = lim*1.12*r.random()**.5; p = np.array([q*math.cos(a), q*math.sin(a), 4.13-.23*q*q+.30*lay])
            if all(np.linalg.norm(p-o) > .43 for o in pos): pos.append(p)
    ns = dict(D2.__dict__); ns['EXTRA'] = roe(pos, 1); exec(body, ns); return ns['namasu']()

def renkon():
    vs = []
    for k in range(6):
        r = np.random.default_rng(60+k); n = 9 if k % 3 else 8; hs = []; ph = r.random()*.3
        for j in range(n): a = 2*np.pi*j/n+ph; hs.append((1.52*math.cos(a), 1.52*math.sin(a), a, .33+.08*r.random(), .58+.12*r.random()))
        cx, cy = r.normal(size=2)*.05; sq = 1+.03*r.normal()
        def o2(P):
            x, y = P[:, 0]*sq, P[:, 1]; a = np.arctan2(y, x); q = np.hypot(x, y); d = q-2.72*(1+.055*np.cos(n*(a-ph)+.25*np.sin(a*2+k))+.018*np.sin(a*3+k*2)-.010*np.cos(2*n*(a-ph)))
            for hx, hy, ha, hw, hl in hs: u = (x-hx)*math.cos(ha)+(y-hy)*math.sin(ha); v = -(x-hx)*math.sin(ha)+(y-hy)*math.cos(ha); w = hw*(1+.40*u/hl); e = (np.sqrt((u/hl)**2+(v/w)**2)-1)*hw; d = smax(d, -e, .05)
            d = smax(d, -(np.hypot(x-cx, y-cy)-.17), .05)
            for j in range(3): aa = j*2.1+k; d = smax(d, -(np.hypot(x-.50*math.cos(aa), y-.50*math.sin(aa))-.055), .03)
            return d
        H = .74+.12*r.random(); tl = r.normal()*.05
        def f(P):
            o = o2(P+.03*fbm(P, .8, 2, seed=k)[:, None]); d = np.abs(P[:, 2]-H/2-tl*P[:, 0])-H/2; e = .085; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
        m = sdf_mesh(f, (-3.1, -3.1, -.35), (3.1, 3.1, H+.35), .028); P = m.V.copy(); o = o2(P); a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); face = np.abs(m.normals()[:, 2]) > .7
        fib = ridged(np.stack([np.cos(a)*7, np.sin(a)*7, q*.6], 1), 1.6, 3, seed=k); d = worley(P, .15, 1, k)[0][:, 0]; spk = smooth(.22, .06, d)*smooth(.1, .4, fbm(P, 1.6, 2, seed=k))
        m.displace(np.where(face, .010*fib+.030*fbm(P, 1.1, 3, seed=k)+.010*fbm(P, 5, 3, seed=k)-.016*spk, .016*fbm(P*[1, 1, 3], 2, 3)))
        c = mix(srgb('#dcb878'), srgb('#f4e2b8'), np.clip(.55+.8*fbm(P, .9, 4, seed=k), 0, 1)); c = mix(c, srgb('#cf9d58'), .42*smooth(-.11, .0, o)); c = mix(c, srgb('#c99a58'), .28*smooth(.5, .95, fib)*face); c = mix(c, srgb('#9a6a34'), .28*spk); c = mix(c, srgb('#d8a868'), .35*smooth(.1, .5, fbm(P, .7, 3, seed=k+5))); c = np.where(face[:, None], c, mix(c, srgb('#c4924c'), .40)); m.C = c; m.R = np.clip(.19+.09*fbm(P, 2.4, 3)+.04*fib, .08, .42); vs.append(m)
    pl = []; r = np.random.default_rng(1)
    for i in range(6):
        M = T(-3.55+i*1.46, r.normal()*.10, 0)@R('z', r.normal()*3)@R('y', 47+r.normal()*2.5)@R('z', r.random()*360)@T(0, 0, -.38); z = vs[i].xf(M).V[:, 2].min(); pl.append((i, T(0, 0, .02-z)@M))
    return finish_dish('renkon', vs, pl, [3300]*6, 2048)

def satoimo():
    vs = []
    for k in range(5):
        r = np.random.default_rng(70+k); H = 1.32+.16*r.random(); W = 1.72+.14*r.random(); jit = r.normal(size=6)*.045; jt = r.normal(size=6)*.04; b0 = .30+.06*r.random(); tx = r.normal(size=2)*.05
        def f(P):
            z = P[:, 2]/H; Rz = W*(1-b0*z*z+.05*z); d = None
            for j in range(6): a = j*np.pi/3+jit[j]; q = (P[:, 0]*math.cos(a)+P[:, 1]*math.sin(a)-Rz*(1+jt[j]))*.93; d = q if d is None else smax(d, q, .17)
            return smax(d, np.abs(P[:, 2]+tx[0]*P[:, 0]+tx[1]*P[:, 1])-H, .11)
        m = sdf_mesh(f, (-2.4, -2.4, -1.8), (2.4, 2.4, 1.8), .030); P = m.V.copy(); a = np.arctan2(P[:, 1], P[:, 0]); capf = np.abs(m.normals()[:, 2]) > .8; q = np.hypot(P[:, 0], P[:, 1])
        kn = .050*fbm(P, .8, 3, seed=k)+.012*fbm(P, 3.2, 4, seed=k+1); ring = np.exp(-((q-W*.66-.05*fbm(P, 2, 2))/.05)**2)*capf; dots = smooth(.20, .07, worley(P, .23, 1, k)[0][:, 0])*capf*smooth(.0, .3, fbm(P, 1.3, 2, seed=k))
        m.displace(kn-.003*ring-.008*dots); c = mix(srgb('#d8b983'), srgb('#f1dfb8'), np.clip(.5+.6*fbm(P*[1, 1, .5], .9, 4, seed=k), 0, 1)); c = mix(c, srgb('#d8b98a'), .22*smooth(.05, .5, fbm(P*[1, 1, .3], 1.2, 4, seed=k+4))); c = mix(c, srgb('#b98a4c'), .45*smooth(.2, -1.2, P[:, 2])*smooth(-.4, .4, fbm(P, 1.1, 3, seed=k+20))); c = mix(c, srgb('#b89a78'), .18*ring); c = mix(c, srgb('#8c6a52'), .25*dots); c = mix(c, srgb('#d9b888'), .08*smooth(.55, .95, ridged(P*[1.2, 1.2, .25], 1.2, 3, seed=k))); m.C = c; m.R = np.clip(.17+.09*fbm(P, 2.2, 4), .07, .4); vs.append(m)
    pl = [(0, T(-3.0, 1.55, 1.40)@R('z', 8)@R('y', -7)), (1, T(.55, 1.85, 1.42)@R('z', 38)@R('x', 6)), (2, T(-1.15, -1.55, 1.42)@R('z', 22)@R('x', -9)), (3, T(3.35, .45, 1.40)@R('z', 50)@R('y', 9)), (4, T(2.25, -2.35, 1.35)@R('z', 12)@R('x', -10))]
    return finish_dish('satoimo', vs, pl, [1300]*5, 2048)

def kuwai():
    src = open(D2.__file__).read(); body = src[src.index('def kuwai'):src.index('if __name__')]
    body = body.replace('range(2)', 'range(3)').replace("if k == 0 else [(0, 0, 0), (-.05, .05, .9), (-.15, .2, 1.95), (-.05, .55, 2.95), (.25, 1.05, 3.8)]", "if k == 0 else ([(0, 0, 0), (-.05, .05, .9), (-.15, .2, 1.95), (-.05, .55, 2.95), (.25, 1.05, 3.8)] if k == 1 else [(0, 0, 0), (.08, -.05, .9), (.30, -.1, 1.8), (.75, -.1, 2.6), (1.45, .05, 3.0)])")
    a = body.index('    pl = [(0'); body = body[:a]+"""    pl = [(0, T(-2.35, 1.25, 1.24)@R('z', 150)@R('y', 6)), (1, T(1.55, 1.45, 1.24)@R('z', 20)@R('x', 6)), (2, T(-.75, -1.75, 1.24)@R('z', -25)@R('x', -8)), (0, T(2.95, -1.75, 1.24)@R('z', 15)@R('x', -6))]
    return finish_dish('kuwai', vs, pl, [2600]*3, 1536)
"""
    ns = dict(D2.__dict__); exec(body, ns); return ns['kuwai']()
def ninjin():
    src = open(D2.__file__).read(); body = src[src.index('def ninjin'):src.index('def shiitake')]
    body = body.replace('range(2)', 'range(4)').replace("a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); r = q/1.98", "a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]*(1+.03*(k-1.5)))*(1+.02*np.cos(a+k*2)); r = q/1.98").replace("srgb('#d65806'), srgb('#ee7d16')", "srgb('#d85200'), srgb('#f58412')")
    a = body.index('    pl = [(0'); body = body[:a]+"""    pl = [(0, T(-3.1, 1.55, .02)@R('z', 10)@R('x', 12)), (1, T(.1, 1.75, .10)@R('z', 50)@R('x', 14)), (2, T(3.1, 1.45, .02)@R('z', 80)@R('x', 11)@R('y', 4)), (3, T(-1.75, -.55, .75)@R('z', 24)@R('x', 17)), (0, T(1.55, -.35, .80)@R('z', 64)@R('x', 16)@R('y', -4)), (1, T(-3.2, -2.3, .30)@R('z', 33)@R('x', 14)@R('y', 6)), (2, T(-.05, -2.5, .85)@R('z', 5)@R('x', 18)), (3, T(3.1, -2.1, .55)@R('z', 48)@R('x', 14)@R('y', -7))]
    return finish_dish('ninjin', vs, pl, [2300]*4, 2048)
"""
    ns = dict(D2.__dict__); exec(body, ns); return ns['ninjin']()
def shiitake():
    src = open(D2.__file__).read(); body = src[src.index('def shiitake'):src.index('def renkon')]
    body = body.replace('range(3):\n        hexa = k == 2', 'range(4):\n        hexa = k == 3'); a = body.index('    pl = [(0'); body = body[:a]+"""    pl = [(0, T(-2.35, 1.95, .35)@R('x', 14)@R('y', -6)), (1, T(1.95, 2.05, .35)@R('z', 24)@R('x', 14)@R('y', 7)), (2, T(-2.15, -1.55, .75)@R('z', 30)@R('x', 20)@R('y', -5)), (3, T(2.25, -1.65, .70)@R('z', 65)@R('x', 18)@R('y', 6)), (1, T(.05, .15, 1.55)@R('z', 8)@R('x', 16)@R('y', -4))]
    out = []
    return finish_dish('shiitake', vs, pl, [2600]*4, 2048)
"""
    ns = dict(D2.__dict__); exec(body, ns); return ns['shiitake']()
if __name__ == '__main__':
    import time
    for n in sys.argv[1:]:
        t = time.time(); globals()[n](); print(n, 'took %.0fs' % (time.time()-t), flush=True)
