"""Tier 1 dishes."""
import sys
from lib import *

def kuromame():
    vs = []
    for k in range(4):
        s = sphere(260, 420); P = s.V.copy(); r = np.random.default_rng(k)
        a, b, c = 1.0+r.random()*.08, .86+r.random()*.06, .80+r.random()*.05
        V = P*[a*.56, b*.56, c*.56]
        # flattened hilum side
        V[:, 1] = np.where(P[:, 1] < 0, V[:, 1]*(1-.08*np.exp(-(P[:, 0]**2)*3)), V[:, 1])
        m = Mesh(V, s.F)
        h = .012*fbm(P, 1.3, 3, seed=k)
        if k in (1, 3):   # wrinkled skins
            w = ridged(P*[1, 1.6, 1.6], 2.2, 4, seed=k); h += .018*smooth(.55, .95, w)*smooth(-.2, .5, fbm(P, 1, 2, seed=k+9))
        hil = np.exp(-((P[:, 0]/.30)**2+(P[:, 2]/.10)**2)**2)*(P[:, 1] < 0)
        h -= .012*hil; h += .0025*fbm(P, 14, 3)
        m.displace(h)
        base = mix(srgb('#1a0d12'), srgb('#0b0608'), smooth(-.3, .3, fbm(P, 2, 3, seed=k)))
        base = mix(base, srgb('#3a1a1e'), .35*smooth(.1, .5, fbm(P, 3.2, 3, seed=k+3)))
        m.C = mix(base, srgb('#4a3530'), .7*hil); m.R = np.clip(.16+.10*fbm(P, 5, 3)+.25*hil, .08, .6)
        vs.append(m)
    # octagonal porcelain cup
    cup = octagon_cup(); lows = [decimate_plain(v, 160) for v in vs]
    r = np.random.default_rng(5); pl = []
    for i in range(62):
        a = r.random()*6.28; q = r.random()**.5*1.7
        pl.append((int(r.integers(4)), T(q*math.cos(a), q*math.sin(a), 2.4+i*.33)@R('z', r.random()*360)@R('x', r.random()*360)@R('y', r.random()*360)))
    st = [(i, M) for i, M in settle(lows, pl, cup, 200) if M[2, 3] > .3 and math.hypot(M[0, 3], M[1, 3]) < 3]
    print('beans kept', len(st))
    gold = gold_flakes(st, 5, r)
    return finish_dish('kuromame', vs, st, [620]*4, 1024, extras=[('porcelain', octagon_cup(64)), ('gold', gold)])

def decimate_plain(m, t):
    reset(); return decimate(m, t)
def octagon_cup(n=16):
    prof = np.array([(0, .22), (1.6, .22), (2.25, .45), (2.62, 1.2), (2.86, 2.25), (2.90, 2.34), (2.97, 2.36), (3.03, 2.30), (2.80, 1.15), (2.42, .28), (1.95, .06), (1.9, 0), (0, 0)])
    p = np.concatenate([np.linspace(prof[i], prof[i+1], 5, endpoint=False) for i in range(len(prof)-1)]+[prof[-1:]])
    def f(u, v):
        r = np.interp(u, np.linspace(0, 1, len(p)), p[:, 0]); z = np.interp(u, np.linspace(0, 1, len(p)), p[:, 1]); a = 2*np.pi*v
        s = np.pi/4; k = np.cos(s/2)/np.cos((a % s)-s/2); k = 1+(k-.955)*.85*smooth(.4, 1.6, r)
        return np.stack([r*k*np.cos(a), r*k*np.sin(a), z], 1)
    return surf(f, len(p), n*2 if n > 16 else 32, wrap_v=True)
def gold_flakes(st, n, r, size=.33):
    ms = []; top = sorted(st, key=lambda t: -t[1][2, 3])[:14]
    for k in r.choice(len(top), n, replace=False):
        M = top[k][1]; g = surf(lambda u, v: np.stack([(u-.5)*size*2, (v-.5)*size*1.5, 0*u], 1), 12, 12)
        g.V[:, 2] = -(g.V[:, 0]**2+g.V[:, 1]**2)*.9+.05*fbm(g.V+k, 6, 3)*1.5
        e = 1-.35*np.abs(fbm(g.V+k*3, 5, 2)); g.V[:, :2] *= e[:, None]
        g = g.xf(T(M[0, 3], M[1, 3], M[2, 3]+.50)@R('z', r.random()*360)@R('x', r.normal()*12)); g.C[:] = 1; ms.append(g)
    return join(ms)

def kazunoko():
    vs = []
    for k in range(3):
        L = 7.4+k*.4; n = 520; nv = 420
        sgn = 1 if k != 1 else -1
        C = spline([(-L/2, 0, 0), (-L*.25, .25*sgn, .05), (0, .42*sgn, .0), (L*.28, .28*sgn, -.03), (L/2, -.15*sgn, .05)], n)
        u = np.linspace(0, 1, n); w = np.clip(np.sin(np.pi*np.clip(u**.82*.96+.02, 0, 1)), 0, 1)**.58*(1.0-.34*u)*(1+.05*np.sin(u*11+k*2))
        w[0:6] *= np.linspace(.2, 1, 6)**.5; w[-8:] *= np.linspace(1, .15, 8)**.5
        m = tube(C, .50*w, 1.04*w, nv, 2.0); P = m.V.copy()
        ang = m.v; un = m.u
        crease = np.exp(-((np.angle(np.exp(1j*(ang-np.pi*.5-.25*np.sin(un*5+k)))))/.16)**2)
        env = smooth(0, .12, un)*smooth(1, .85, un)
        d, idx = worley(P+.02*fbm(P, 5, 2)[:, None], .118, 2, k)
        egg = np.clip(1-d[:, 0]*1.35, 0, 1)**.6
        low = fbm(P*[.5, 1.4, 1.4], 1.1, 4, seed=k)
        m.displace(-.12*crease*env+.045*low+.030*egg+.008*fbm(P, 5, 3))
        tone = np.random.default_rng(3).random(100000)[idx[:, 0] % 100000]
        c = mix(srgb('#e89a10'), srgb('#ffdf78'), np.clip(.35+.6*low+.65*egg-.1, 0, 1)); c = mix(c, srgb('#ffe08a'), .25*smooth(.05, .5, fbm(P*[.4, 1, 1], 2.2, 3, seed=k+5)))
        c = c*(.93+.12*tone)[:, None]; c = mix(c, srgb('#e08c10'), .5*crease*env)
        m.C = c; m.R = np.clip(.27-.08*egg+.10*fbm(P, 3, 3), .12, .5); vs.append(m)
    # bonito shavings
    pl = [(0, T(-.3, -1.75, .56)@R('z', 14)@R('x', 8)), (1, T(.25, .1, .57)@R('z', 4)@R('x', -6)), (2, T(-.1, 1.9, .56)@R('z', -7)@R('x', 5)),
          (1, T(.1, -.85, 1.42)@R('z', 24)@R('x', 14)@R('y', 3)), (0, T(.1, 1.0, 1.44)@R('z', -14)@R('x', -12)@R('y', -3)), (2, T(0, .1, 2.24)@R('z', 8)@R('x', 6))]
    r = np.random.default_rng(2); ms = []
    for i in range(34):
        L = .55+r.random()*.75; W = .22+r.random()*.28; rad = .28+r.random()*.5; tw = r.normal()*.7
        def fl(u, v):
            a_ = (u-.5)*L/rad; w = (v-.5)*W*(1-.55*np.abs(2*u-1)**2.2)*(1+.25*np.sin(u*9+i)); z = rad*(np.cos(a_)-1)
            return np.stack([rad*np.sin(a_), w*np.cos(tw*(u-.5)), z+w*np.sin(tw*(u-.5))+.03*np.sin(v*7+u*8+i)], 1)
        g = surf(fl, 22, 9); t = r.random()
        g.C = mix(srgb('#c08058'), srgb('#f0cdae'), np.clip(t+.7*fbm(g.V+i, 5, 2), 0, 1)); g.R[:] = .55
        a = r.random()*6.28; q = r.random()**.6
        ms.append(g.xf(T(q*1.15*math.cos(a), q*.72*math.sin(a)+.08, 3.0+.26*(1-q)*r.random()-.32*q*q)@R('z', r.random()*360)@R('x', r.normal()*30)@R('y', r.normal()*22)))
    return finish_dish('kazunoko', vs, pl, [2600]*3, 1536, extras=[('flake', join(ms))])

def fish(k):
    """one candied dried sardine, ~4.6cm"""
    r = np.random.default_rng(k); L = 4.1+r.random()*.6; n = 420; nv = 220
    b1, b2 = [(.35, .12), (-.5, .2), (.1, -.35), (.65, -.1)][k]
    C = spline([(-L/2, 0, 0), (-L*.2, b1*.6, b2*.4), (L*.12, b1, b2), (L/2, -.05, -b2*.3)], n)
    u = np.linspace(0, 1, n)
    h = np.interp(u, [0, .02, .06, .14, .22, .4, .6, .8, .9, .94], [.02, .10, .20, .31, .34, .33, .27, .16, .10, .09])
    w = np.interp(u, [0, .02, .06, .14, .22, .4, .6, .8, .9, .94], [.02, .07, .13, .19, .19, .15, .11, .07, .04, .03])
    h = np.convolve(np.pad(h, 8, 'edge'), np.ones(17)/17, 'valid'); w = np.convolve(np.pad(w, 8, 'edge'), np.ones(17)/17, 'valid')
    m = tube(C, h, w, nv, 1.8, up=(0, 0, 1)); un, a = m.u, m.v
    up = np.cos(a); side = np.abs(np.sin(a)); P = np.stack([un*L, up*.33, np.sin(a)*.2], 1)
    wr = ridged(P*[1.1, 5, 5], 1.5, 4, seed=k); H = -.028*smooth(.6, .95, wr)*smooth(.2, .3, un)
    H += -.045*np.exp(-((un-.215-.03*(1-up**2))/.007)**2)*(side > .25)           # gill
    eye = np.exp(-(((un-.085)*L/.085)**2+((up-.28)*.30/.085)**2)**2)*(side > .3)
    ring = np.exp(-((np.sqrt(((un-.085)*L)**2+((up-.28)*.30)**2)-.10)/.022)**2)*(side > .3)
    H += .02*eye-.025*ring; H += -.03*np.exp(-((un-.02)/.012)**2)*np.exp(-((up+.35)/.15)**2)
    H += .012*fbm(P, 6, 3, seed=k)-.02*np.exp(-((un-.12)/.02)**2)*(up < 0)
    m.displace(H)
    c = mix(srgb('#c9a070'), srgb('#33201a'), smooth(-.05, .75, up+.35*fbm(P, 2, 3, seed=k)))
    c = mix(c, srgb('#e7cfa0'), .75*np.exp(-((up+.15)/.28)**2)*smooth(-.3, .4, fbm(P*[1, 3, 3], 2, 3, seed=k+2)))
    c = mix(c, srgb('#6b2f12'), .55*smooth(.0, .6, fbm(P, 1.7, 4, seed=k+7))); c = mix(c, srgb('#5a3216'), .4*(un < .2)*smooth(-.4, .5, fbm(P, 4, 3)))
    c = mix(c, srgb('#d9c9a8'), .8*ring); c = mix(c, srgb('#08060a'), np.clip(eye*1.3, 0, 1)); m.C = c
    m.R = np.clip(.26+.14*fbm(P, 4, 3)+.10*smooth(.6, .95, wr), .12, .6)
    # tail
    Tn, N, B = frames(C); e = C[int(n*.93)]; t = Tn[int(n*.93)]; nn = N[int(n*.93)]; bb = B[int(n*.93)]
    ms = [m]
    for s in (1, -1):
        def f(p, q):
            l = p*.62*(1-.25*q); hgt = s*(.06+q*(.06+.40*p))-s*.02
            return e+np.outer(l, t)+np.outer(hgt, nn)
        for side_ in (1, -1):
            g = surf(f, 70, 40, flip=(s*side_ < 0)); g.V += np.outer(side_*.012+.015*np.sin(g.v*22)*g.u, bb); g.C = mix(srgb('#8a5a2c'), srgb('#4a2a16'), .5+.5*np.sin(g.v*22)); g.R[:] = .35; ms.append(g)
    # dorsal fin
    d0 = int(n*.47)
    for side_ in (1, -1):
        g = surf(lambda p, q: C[d0]+np.outer(p*.55-.1, Tn[d0])+np.outer(.30+q*.24*(1-p*.7), N[d0]), 40, 24, flip=side_ < 0)
        g.V += np.outer(side_*.008+.008*np.sin(g.u*30), B[d0]); g.C[:] = srgb('#5a3519'); g.R[:] = .4; ms.append(g)
    return join(ms)

def tazukuri():
    vs = [fish(k) for k in range(4)]; lows = [decimate_plain(v, 120) for v in vs]; r = np.random.default_rng(11); pl = []
    walls = box_walls(3.0, 3.0, 30)
    for i in range(40):
        pl.append((int(r.integers(4)), T(r.normal()*.35, r.uniform(-1.9, 1.9), .4+i*.42)@R('z', r.normal()*24+(180 if r.random() < .5 else 0))@R('y', r.normal()*5)@R('x', 90+r.normal()*18)))
    st = settle(lows, pl, walls, 260, friction=.35); st = [(i, M) for i, M in st if M[2, 3] < 3.6 and M[2, 3] > 0 and np.abs(M[:2, 3]).max() < 2.7]
    print('fish', len(st), max(M[2, 3] for _, M in st))
    # sesame
    fm = join([lows[i].xf(M) for i, M in st]); hi = fm.V[fm.V[:, 2] > .8]; ms = []
    import trimesh; tm = trimesh.Trimesh(fm.V, fm.F, process=False)
    for i in range(46):
        x, y = r.uniform(-2.4, 2.4, 2); h = tm.ray.intersects_location([[x, y, 9]], [[0, 0, -1]])[0]
        if len(h) == 0: continue
        z = h[:, 2].max(); s = sphere(9, 12); q = s.V.copy(); s.V = q*[.15, .085, .05]; s.V[:, 1] *= 1-.45*np.clip(q[:, 0], 0, 1)
        s.C[:] = srgb('#f3dfae')*(.85+.25*r.random()); s.R[:] = .4; ms.append(s.xf(T(x, y, z+.03)@R('z', r.random()*360)@R('x', r.normal()*20)@R('y', r.normal()*20)))
    return finish_dish('tazukuri', vs, st, [900]*4, 1536, cage=.05, extras=[('sesame', join(ms))])
def box_walls(ax, ay, h):
    ms = []
    for (x0, y0, x1, y1) in ((-ax, -ay, ax, -ay), (ax, -ay, ax, ay), (ax, ay, -ax, ay), (-ax, ay, -ax, -ay)):
        ms.append(Mesh([[x0, y0, -.5], [x1, y1, -.5], [x1, y1, h], [x0, y0, h]], [[0, 1, 2], [0, 2, 3]]))
    return join(ms)

def datemaki():
    vs = []
    Rm = 2.55; H = 1.65
    for k in range(2):
        r0 = np.random.default_rng(k)
        def out(a): return Rm*(1+.030*np.abs(np.cos(a*8+.2))**.7-.02)*(1+.02*np.cos(2*a+k)+.012*np.cos(3*a+1+k))
        prof_n = 620; nv = 840
        # profile: bottom centre -> edge -> top centre
        def f(u, v):
            a = 2*np.pi*v; Ro = out(a); s = u*(2+H/Rm); q = .14/Rm
            r = np.where(s < 1, s, np.where(s < 1+H/Rm, 1, 2+H/Rm-s)); z = np.where(s < 1, 0, np.where(s < 1+H/Rm, (s-1)*Rm, H))
            # round the rim
            e = .13; dr = (1-r)*Rm
            z = np.where(s < 1, e*(1-np.sqrt(np.clip(1-(1-np.clip(dr/e, 0, 1))**2, 0, 1))), np.where(s >= 1+H/Rm, H-e*(1-np.sqrt(np.clip(1-(1-np.clip(dr/e, 0, 1))**2, 0, 1))), np.clip(z, e, H-e)))
            return np.stack([r*Ro*np.cos(a), r*Ro*np.sin(a), z], 1)
        m = surf(f, prof_n, nv, wrap_v=True); P = m.V.copy(); a = np.arctan2(P[:, 1], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 1]); Ro = out(a)
        N = m.normals()
        if np.mean(N[:, 2]*(P[:, 2]-H/2)) < 0: m.F = m.F[:, ::-1]
        face = (np.abs(P[:, 2]-H/2) > H/2-.14) & (rr < Ro-.05)
        # spiral
        pitch = .82; rs = rr*Rm/Ro+.05*fbm(np.c_[P[:, :2], 0*rr], .8, 3, seed=k); mir = np.where(P[:, 2] > H/2, 1, 1)
        ph = (rs-pitch*(a/(2*np.pi)))/pitch; d = np.abs(ph-np.round(ph))*pitch
        inner = rs > .30
        line = np.exp(-(d/.040)**2)*inner; halo = np.exp(-(d/.13)**2)*inner
        bub, _ = worley(P, .11, 1, k); bub = bub[:, 0]; bubm = smooth(.30, .12, bub)*smooth(.0, .35, fbm(P, 1.6, 2, seed=k+4))
        bub2, _ = worley(P, .24, 1, k+9); bub2 = smooth(.22, .10, bub2[:, 0])*smooth(.1, .4, fbm(P, .9, 2, seed=k+6))
        h = np.where(face, -.055*np.exp(-(d/.05)**2)*inner-.018*bubm-.035*bub2+.012*fbm(P, 3, 4), 0)
        gz = ~face
        h = h+np.where(gz, .02*fbm(P, 2.5, 4)-.03*np.exp(-((np.abs(((a*16/(2*np.pi))+.4) % 1-.5)*2)/.14)**2), 0)
        m.displace(h*(np.ones_like(h)))
        y1, y2 = srgb('#f9c838'), srgb('#ffe07a')
        c = mix(y1, y2, np.clip(.5+.9*fbm(P, 1.4, 4, seed=k), 0, 1)); c = mix(c, srgb('#e8a51e'), .55*halo); c = mix(c, srgb('#a4550f'), .92*line); c = mix(c, srgb('#e9ac2c'), .5*bubm+.5*bub2)
        sk = mix(srgb('#d98a22'), srgb('#8a4510'), smooth(-.2, .5, fbm(P*[.5, .5, .5], 1.1, 4, seed=k+2))); sk = mix(sk, srgb('#eab53c'), .55*np.exp(-((np.abs(((a*16/(2*np.pi))+.4) % 1-.5)*2)/.2)**2))
        edge = smooth(Ro-.16, Ro-.05, rr); c = mix(c, sk, np.where(gz, 1., edge)); m.C = c
        m.R = np.clip(np.where(gz, .38, .52)+.12*fbm(P, 4, 3)-.15*line, .2, .8); vs.append(m)
    pl = []
    for i in range(4):
        M = T(-3.7+i*2.50, .05*(-1)**i, 0)@R('y', 42)@R('z', 40*i+(15 if i % 2 else 0))@T(0, 0, -H/2); z = vs[i % 2].xf(M).V[:, 2].min(); pl.append((i % 2, T(0, 0, .02-z)@M))
    return finish_dish('datemaki', vs, pl, [2600]*2, 1536)

def kamaboko():
    vs = []; W = 2.55; Ht = 3.1; D = 1.12
    for red in (1, 0):
        def outline(P2):
            x, y = P2[:, 0], P2[:, 1]
            q = np.sqrt((x/W)**2+(np.clip(y+.55, 0, None)/(Ht+.55))**2)-1
            return np.maximum(np.maximum(q*W*.95, -y), np.abs(x)-W+.02)
        def f(P):
            o = outline(P[:, [0, 2]]); o = smax(o, -P[:, 2], .12); d = np.abs(P[:, 1])-D/2; e = .09
            a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
        m = sdf_mesh(f, (-2.8, -.85, -.25), (2.8, .85, 3.35), .026); P = m.V.copy(); o = outline(P[:, [0, 2]])
        skin = smooth(-.25, -.20, o+.02*fbm(P, 3, 2))*smooth(.10, .30, P[:, 2])
        pores, _ = worley(P, .16, 1, 3); pores = smooth(.13, .05, pores[:, 0])*smooth(.1, .45, fbm(P, 2, 2)); face = np.abs(P[:, 1]) > D/2-.05
        cut = np.sin(P[:, 0]*1.2+P[:, 2]*9+2*fbm(P, .5, 2))*.0035
        m.displace(np.where(face, -.02*pores+cut+.006*fbm(P, 2, 3), .012*fbm(P*[1, 3, 1], 2, 3))-.035*np.exp(-((o+.225)/.03)**2)*face*(P[:, 2] > .2)*(.5 if red else .2))
        white = mix(srgb('#fbf6ec'), srgb('#f3ebdc'), np.clip(.5+fbm(P, 1.4, 3), 0, 1))
        if red: s = mix(srgb('#f0486a'), srgb('#e02d55'), np.clip(.5+fbm(P*[1, 2, 1], 2, 3), 0, 1)); s = mix(s, srgb('#f9a3b0'), .75*smooth(-.17, -.245, o))
        else: s = srgb('#fffaf2')*np.ones((len(P), 1))
        m.C = mix(white, s, skin); m.R = np.clip(.36+.06*fbm(P, 3, 3)-.08*skin, .2, .6); vs.append(m)
    pl = []
    r = np.random.default_rng(4)
    for row in range(2):
        for i in range(3):
            pl.append(((i+row) % 2, T(-2.65+row*5.3+r.normal()*.03, -2.9+i*1.86, .52)@R('z', r.normal()*1.6)@R('x', -46+r.normal()*1.5)))
    return finish_dish('kamaboko', vs, pl, [1500]*2, 1024)

def chestnut(k):
    s = sphere(300, 520); P = s.V.copy(); r = np.random.default_rng(k)
    # rounded triangular dome with a flat side
    a = np.arctan2(P[:, 1], P[:, 0]); V = P*[1.32, 1.18, .82]
    V *= (1+.07*np.cos(3*a+.5)[:, None]*np.sqrt(np.clip(1-P[:, 2:]**2, 0, 1)))
    V[:, 2] = np.where(V[:, 2] < -.42, -.42+(V[:, 2]+.42)*.25, V[:, 2])
    m = Mesh(V, s.F)
    # knife facets
    fac = np.zeros(len(V))
    for i in range(11):
        th = i*2.4+k; ph = .25+.9*((i*.618) % 1); n = np.array([math.cos(th)*math.sin(ph*1.5), math.sin(th)*math.sin(ph*1.5), math.cos(ph*1.5)])
        q = V@n; lim = q.max()*.93; ov = np.clip(q-lim, 0, None); V = V-np.outer(ov*.85, n)
    m.V = V; w = ridged(P*[1.5, 1.5, 4], 1.4, 4, seed=k); m.displace(-.016*smooth(.72, .97, w)+.045*fbm(P, 1.2, 3, seed=k)+.003*fbm(P, 9, 3))
    c = mix(srgb('#efa012'), srgb('#ffcb45'), np.clip(.5+.9*fbm(P, 1.6, 4, seed=k), 0, 1)); c = mix(c, srgb('#c87d10'), .35*smooth(.72, .97, w)); c = mix(c, srgb('#ffe08a'), .4*smooth(.1, .5, fbm(P, .9, 3, seed=k+8))); m.C = c
    m.R = np.clip(.20+.07*fbm(P, 3, 3), .1, .4); return m
def round_cup(n=72, R0=3.0, H=2.5):
    prof = np.array([(0, .26), (1.5, .26), (2.3, .62), (2.78, 1.45), (R0-.04, H-.06), (R0+.01, H), (R0+.09, H-.02), (R0+.10, H-.09), (2.92, 1.35), (2.45, .42), (1.75, .10), (1.62, 0), (1.45, 0), (1.35, .1), (0, .12)])
    p = np.concatenate([np.linspace(prof[i], prof[i+1], 4, endpoint=False) for i in range(len(prof)-1)]+[prof[-1:]])
    return surf(lambda u, v: np.stack([np.interp(u, np.linspace(0, 1, len(p)), p[:, 0])*np.cos(2*np.pi*v), np.interp(u, np.linspace(0, 1, len(p)), p[:, 0])*np.sin(2*np.pi*v), np.interp(u, np.linspace(0, 1, len(p)), p[:, 1])], 1), len(p), n, wrap_v=True)
def kinton():
    nuts = [chestnut(k) for k in range(3)]
    pos = [(0, T(-1.05, -.75, 2.55)@R('z', 20)@R('x', 14)@R('y', -10)), (1, T(1.05, -.55, 2.60)@R('z', 130)@R('x', -10)@R('y', 14)), (2, T(-.05, 1.05, 2.62)@R('z', 250)@R('x', -16)), (0, T(.05, -.05, 3.32)@R('z', 75)@R('x', -6)@R('y', 8))]
    trees = [cKDTree(nuts[i].V[::6]@M[:3, :3].T+M[:3, 3]) for i, M in pos]
    def f(P):
        q = np.hypot(P[:, 0], P[:, 1]); top = 2.55-.10*q**1.5*.3+.17*fbm(P*[1, 1, .3], .75, 4)+.09*ridged(P*[1, 1, .4], .7, 3)
        d = (P[:, 2]-top)*.8; lim = 2.76+.10*np.clip(P[:, 2]-1.5, 0, 1); d = smax(d, q-lim, .22); d = np.maximum(d, 1.6-P[:, 2])
        for t in trees:
            dn = t.query(P, workers=-1)[0]-.10; d = smin(d, np.where(P[:, 2] < 3.6, dn+.07+.16*np.clip(P[:, 2]-2.5, 0, 2), 1), .34)
        return d
    m = sdf_mesh(f, (-3.1, -3.1, 1.5), (3.1, 3.1, 4.4), .045); P = m.V.copy()
    fib = ridged(P*[1, 1, 1], 3.0, 4); m.displace(.030*fbm(P, 3.5, 4)-.018*smooth(.6, .95, fib)); 
    c = mix(srgb('#f9b200'), srgb('#ffd63a'), np.clip(.5+1.0*fbm(P, 1.7, 4), 0, 1)); c = mix(c, srgb('#e89a0c'), .5*smooth(.6, .95, fib)); m.C = c; m.R = np.clip(.36+.18*fbm(P, 3, 4), .16, .65)
    return finish_dish('kinton', nuts+[m], pos+[(3, np.eye(4))], [1500, 1500, 1500, 7000], 1536, extras=[('celadon', round_cup())])

def konbumaki():
    vs = []
    Rr = 1.18; L = 4.6
    for k in range(2):
        def f(u, v):
            a = 2*np.pi*v; H = L/Rr; s = u*(2+H); r = np.where(s < 1, s, np.where(s < 1+H, 1, 2+H-s)); z = np.where(s < 1, 0, np.where(s < 1+H, (s-1)*Rr, L)); e = .10
            dr = (1-r)*Rr; q = e*(1-np.sqrt(np.clip(1-(1-np.clip(dr/e, 0, 1))**2, 0, 1))); z = np.where(s < 1, q, np.where(s >= 1+H, L-q, np.clip(z, e, L-e)))
            waist = 1-.10*np.exp(-((z-L/2)/.55)**2)
            Ro = Rr*(1+.05*np.cos(2*a+k)+.02*np.cos(3*a+2*k))*waist
            return np.stack([r*Ro*np.cos(a), r*Ro*np.sin(a), z-L/2], 1)
        m = surf(f, 700, 620, wrap_v=True); P = m.V.copy(); a = np.arctan2(P[:, 1], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 1])
        if np.mean(m.normals()[:, 2]*P[:, 2]) < 0: m.F = m.F[:, ::-1]
        face = (np.abs(P[:, 2]) > L/2-.12) & (rr < Rr*.97)
        pitch = .20; rs = rr+.035*fbm(np.c_[P[:, :2], 0*rr], 1.5, 3, seed=k); ph = (rs-pitch*a/(2*np.pi))/pitch; d = np.abs(ph-np.round(ph))*pitch; lay = np.round(ph)
        core = smooth(.52, .44, rs+.06*np.cos(3*a))
        gro = np.exp(-(d/.028)**2)*(1-core)
        jag = np.sin(lay*12.9+k)*.05*(1-core)
        wr = ridged(np.stack([np.cos(a)*2.2, np.sin(a)*2.2, P[:, 2]*.35], 1), 1.3, 4, seed=k)
        flap = smooth(.0, .02, np.angle(np.exp(1j*(a-1.2)))/6.28)*(np.angle(np.exp(1j*(a-1.2))) > 0)*np.exp(-np.angle(np.exp(1j*(a-1.2)))/2.5)
        h = np.where(face, -.10*gro+jag+core*(.05+.05*fbm(P, 4, 4)), .06*flap-.035*smooth(.6, .95, wr)+.03*fbm(P*[1, 1, .3], 2, 3, seed=k))
        m.displace(h)
        kb = mix(srgb('#20230f'), srgb('#0f1209'), np.clip(.5+fbm(P*[1, 1, .3], 2, 4, seed=k), 0, 1)); kb = mix(kb, srgb('#4a4418'), .35*smooth(.15, .5, fbm(P*[1, 1, .25], 1.4, 3, seed=k+5)))
        cf = mix(srgb('#4c4a22'), srgb('#1a1c0c'), np.exp(-(d/.05)**2)); fishc = mix(srgb('#b0623c'), srgb('#d99a72'), np.clip(.5+1.1*fbm(P*[3, 3, 1], 1.6, 4), 0, 1))
        m.C = np.where(face[:, None], mix(cf, fishc, core), kb); m.R = np.clip(np.where(face, .42, .20)+.14*fbm(P, 3, 3), .1, .7); vs.append(m)
    # gourd strip tie
    band_r = Rr*.93
    def rib(C, w, t, seed):
        g = tube(C, t, w, 90, 5., up=(0, 0, 1)); Q = g.V.copy(); g.displace(.018*fbm(Q*[1, 1, 1], 3, 4, seed=seed)-.02*smooth(.6, .95, ridged(Q, 2.4, 3, seed=seed)))
        g.C = mix(srgb('#c98d45'), srgb('#e6b873'), np.clip(.5+fbm(Q, 1.8, 4, seed=seed), 0, 1)); g.R = np.clip(.30+.12*fbm(Q, 4, 3), .15, .6); return g
    A = np.linspace(0, 2*np.pi, 180); loop = np.stack([(band_r+.09)*np.cos(A), (band_r+.09)*np.sin(A), .08*np.sin(2*A)], 1)
    n = 180; TT = np.gradient(loop, axis=0); 
    tie = []
    # band: explicit flat ribbon
    def bandf(u, v):
        a = 2*np.pi*u; p = 2*np.pi*v; w = .36+.05*np.sin(3*a); c, s = np.cos(p), np.sin(p); cs = np.sign(c)*np.abs(c)**.45; ss = np.sign(s)*np.abs(s)**.7
        rad = band_r*(1+.05*np.cos(2*a)+.02*np.cos(3*a))+.07+.055*ss; return np.stack([rad*np.cos(a), rad*np.sin(a), w*cs+.08*np.sin(2*a)], 1)
    g = surf(bandf, 420, 90, True, True); Q = g.V.copy(); g.F = g.F if np.mean(np.einsum('ij,ij->i', g.normals(), Q*[1, 1, 0])*np.sign(np.sin(2*np.pi*g.v))) > 0 else g.F[:, ::-1]
    g.displace(.02*fbm(Q, 3, 4)-.022*smooth(.55, .95, ridged(Q*[1, 1, 2.5], 2.2, 3))); g.C = mix(srgb('#c98d45'), srgb('#e6b873'), np.clip(.5+fbm(Q, 1.8, 4), 0, 1)); g.R = np.clip(.30+.12*fbm(Q, 4, 3), .15, .6); tie.append(g)
    y = band_r+.22
    kn = sphere(120, 160); q = kn.V.copy(); kn.V = q*[.34, .24, .32]; kn.displace(.07*fbm(q, 2, 3)-.05*smooth(.5, .9, ridged(q, 1.6, 2))); kn = kn.xf(T(0, y+.02, 0)); kn.C[:] = srgb('#cf9650'); kn.R[:] = .3; tie.append(kn)
    tie.append(rib(spline([(0, y, 0), (.45, y+.22, .28), (.95, y+.02, .72), (1.25, y-.55, 1.0)], 140), .24, .05, 1))
    tie.append(rib(spline([(0, y, 0), (-.45, y+.24, -.22), (-.9, y+.06, -.6), (-1.22, y-.45, -1.05)], 140), .26, .05, 2))
    tie.append(rib(spline([(0, y, 0), (.5, y+.18, -.25), (.95, y-.12, -.62)], 140), .22, .05, 3))
    tie.append(rib(spline([(0, y, 0), (-.42, y+.2, .3), (-.85, y-.05, .75)], 140), .22, .05, 4))
    vt = [join([v]+tie) for v in vs]
    lay = lambda x, z, ry, k, roll: (k, T(x, 0, z)@R('z', ry)@R('y', roll)@R('x', 90)@R('z', 0))
    up = lambda k: R('z', 0)
    pl = [lay(-1.36, 1.2, 3, 0, -12), lay(1.36, 1.2, -4, 1, 14), lay(.0, 3.2, 8, 0, 4)]
    return finish_dish('konbumaki', vt, pl, [6500]*2, 1536, cage=.06)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:]:
        t = time.time(); globals()[n](); print(n, 'took %.0fs' % (time.time()-t), flush=True)
