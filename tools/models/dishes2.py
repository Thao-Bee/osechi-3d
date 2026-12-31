"""Tier 2 and tier 3 dishes."""
import sys
from lib import *

# ------------------------------------------------------------------ prawn
def prawn(k):
    r = np.random.default_rng(20+k); Lc = 3.9; segs = [1.12, 1.12, 1.10, 1.02, .95, 1.25]; La = sum(segs); curl = [3.55, 3.15][k]
    N0 = 1400; s = np.linspace(-.2, Lc+La+.2, N0); th = np.where(s < Lc-.6, -.10*np.clip(s/Lc, 0, 1), 0)
    kap = curl/La*smooth(Lc-.7, Lc+1.2, s)*(1-.35*smooth(Lc+La-1.6, Lc+La, s)); th = -np.cumsum(kap)*(s[1]-s[0])-.05
    dirx, dirz = np.cos(th), np.sin(th); cx = np.cumsum(dirx)*(s[1]-s[0]); cz = np.cumsum(dirz)*(s[1]-s[0])
    def ax(q):
        x = np.interp(q, s, cx); z = np.interp(q, s, cz); t = np.interp(q, s, th)
        c = np.stack([x, 0*x, z], 1); d = np.stack([np.cos(t), 0*t, np.sin(t)], 1); n = np.stack([-np.sin(t), 0*t, np.cos(t)], 1); return c, d, n
    def ring(q, phi, a, bu, bd):
        """phi=0 dorsal; a half width, bu height above axis, bd depth below"""
        c, d, n = ax(q); y = a*np.sin(phi); z = np.where(np.cos(phi) > 0, bu, bd)*np.cos(phi)
        return c+n*z[:, None]+np.outer(y, [0, 1, 0])
    Aw = lambda q: np.interp(q, [0, .5, 1.5, 3, Lc, Lc+1.5, Lc+4, Lc+La-1, Lc+La], [.28, .45, .66, .74, .74, .72, .60, .42, .34])
    Bu = lambda q: np.interp(q, [0, .5, 1.5, 3, Lc, Lc+1.5, Lc+4, Lc+La-1, Lc+La], [.25, .42, .66, .80, .80, .80, .66, .46, .34])
    Bd = lambda q: np.interp(q, [0, .5, 1.5, 3, Lc, Lc+1.5, Lc+4, Lc+La-1, Lc+La], [.25, .42, .70, .82, .78, .74, .62, .44, .32])
    red, org, crm, deep = srgb('#d8330c'), srgb('#f2682a'), srgb('#ffdcb4'), srgb('#a81a06')
    ms = []
    def skin(m, P, along, dorsal, seed=0, pale=0.):
        sp = smooth(.12, .42, fbm(P, 3.2, 4, seed=seed)); c = mix(org, red, np.clip(.25+.55*dorsal+.8*fbm(P, 1.3, 3, seed=seed), 0, 1))
        c = mix(c, deep, .45*sp*dorsal); c = mix(c, crm, np.clip(pale, 0, 1)*.9); d, _ = worley(P, .10, 1, seed); c = mix(c, deep, .35*smooth(.28, .1, d[:, 0])*smooth(0, .3, fbm(P, 1.5, 2, seed=seed+3)))
        m.C = c; m.R = np.clip(.27+.10*fbm(P, 6, 3, seed=seed), .12, .5)
    # abdomen plates
    q0 = Lc-.05
    for i, l in enumerate(segs):
        ov = .30 if i < 5 else .0; nu, nv = 150, 340; lim = 2.45 if i < 5 else np.pi
        def f(u, v):
            q = q0-.10+u*(l+ov); phi = (v*2-1)*lim; g = 1+.055*u+.05*np.exp(-((u-.93)/.05)**2)-.03*smooth(.15, 0, u)
            ple = 1+.16*smooth(1.7, 2.4, np.abs(phi))*np.sin(np.pi*np.clip(u, 0, 1)) if i < 5 else 1.
            return ring(q, phi, Aw(q)*g*(1.02), Bu(q)*g, Bd(q)*g*ple)
        m = surf(f, nu, nv); P = m.V.copy(); u, phi = m.u, (m.v*2-1)*lim; dors = np.clip(np.cos(phi)*.5+.5, 0, 1); rep = 1-ov/(l+ov)
        if np.mean(np.einsum('ij,ij->i', m.normals(), P-ax(q0-.10+u*(l+ov))[0])) < 0: m.F = m.F[:, ::-1]
        h = .010*fbm(P, 5, 4)-.03*np.exp(-((u-.30)/.02)**2)*smooth(-.6, .3, np.cos(phi))-.018*np.exp(-((np.abs(phi)-1.75)/.04)**2)
        m.displace(h); band = smooth(.50, .24, u+.16*fbm(P, 1.8, 3)); edge = np.exp(-((u-.985)/.016)**2)
        side = smooth(1.3, 2.3, np.abs(phi)); skin(m, P, u, dors, i, .95*band*(1-.20*dors)*(.75+.5*fbm(P, 1.7, 3, seed=i+40))+.55*side*smooth(-.3, .3, fbm(P, 1.6, 2, seed=i))+.6*edge)
        stripe = smooth(.52, .68, u)*smooth(.97, .82, u); m.C = mix(m.C, deep, .50*stripe*(.35+.65*dors)); ms.append(m)
        # inside of the plate rim
        if i < 5:
            g2 = Mesh(m.V-m.normals()*.035, m.F[:, ::-1], mix(m.C, crm, .5), m.R); ms.append(g2)
        q0 += l
    # flesh underneath
    qs = np.linspace(Lc-.4, Lc+La-.1, 420); g = surf(lambda u, v: ring(np.interp(u, np.linspace(0, 1, 420), qs), v*2*np.pi, Aw(np.interp(u, [0, 1], [qs[0], qs[-1]]))*.90, Bu(np.interp(u, [0, 1], [qs[0], qs[-1]]))*.90, Bd(np.interp(u, [0, 1], [qs[0], qs[-1]]))*.93), 420, 200, wrap_v=True); P = g.V.copy()
    if np.mean(np.einsum('ij,ij->i', g.normals(), P-ax(np.interp(g.u, [0, 1], [qs[0], qs[-1]]))[0])) < 0: g.F = g.F[:, ::-1]
    g.displace(.03*np.sin(g.u*La*6.28*1.9)*smooth(.2, -.6, np.cos(g.v*6.28))+.02*fbm(P, 3, 3)); g.C = mix(srgb('#ffe6d2'), srgb('#f79a6c'), np.clip(.35+fbm(P, 2, 3), 0, 1)); g.R[:] = .3; ms.append(g)
    # carapace with rostrum
    def car(u, v):
        q = u*(Lc+.18); phi = (v*2-1)*2.72; g = 1.06+.03*np.exp(-((u-.985)/.02)**2); fr = smooth(0, .10, u)**.6
        return ring(q, phi, Aw(q)*g*fr+.02, Bu(q)*g*fr+.02, Bd(q)*g*fr*(1+.06*np.sin(np.pi*u))+.02)
    m = surf(car, 420, 420); P = m.V.copy(); u, phi = m.u, (m.v*2-1)*2.72; dors = np.clip(np.cos(phi)*.5+.5, 0, 1)
    if np.mean(np.einsum('ij,ij->i', m.normals(), P-ax(u*(Lc+.18))[0])) < 0: m.F = m.F[:, ::-1]
    ap = np.abs(phi); gr = np.exp(-((u-(.40+.16*(ap-.6)))/.013)**2)*smooth(.25, .6, ap)*smooth(2.2, 1.8, ap)+np.exp(-((ap-(1.35+.5*(u-.4)))/.03)**2)*smooth(.25, .4, u)*smooth(.95, .8, u)
    ridge = np.exp(-(phi/.09)**2)*smooth(.75, .45, u); gro2 = np.exp(-((ap-.27)/.05)**2)*smooth(.8, .5, u)
    m.displace(.11*ridge-.05*gr-.045*gro2+.012*fbm(P, 5, 4)+.02*fbm(P, 1.6, 3)); skin(m, P, u, dors, 31, .55*smooth(1.5, 2.5, ap)*smooth(-.4, .3, fbm(P, 1.5, 3))+.62*smooth(.05, .40, fbm(P*[.8, 1.6, 1.6], .9, 3, seed=9)))
    m.C = mix(m.C, deep, .5*gr+.35*gro2); ms.append(m)
    # head filling
    g = sphere(90, 140); q = g.V.copy(); c, d, n = ax(np.array([1.7])); g.V = c+np.outer(q[:, 0]*1.75, d[0])+np.outer(q[:, 1]*.60, [0, 1, 0])+np.outer(q[:, 2]*.62, n[0]); g.C[:] = srgb('#f08a55'); g.R[:] = .35; ms.append(g)
    # rostrum: serrated blade
    C, D, Nn = ax(np.array([.55])); C, D, Nn = C[0], D[0], Nn[0]
    for sd in (1, -1):
        def ros(u, v):
            l = -u*2.35+.9; top = .44-.05*u+.20*u*u+.16*(1-u)*(np.abs(((u*8) % 1)-.75) < .25)*np.clip(1-np.abs(((u*8) % 1)-.8)*3, 0, 1)*(u < .92)+.02
            bot = .36-.02*u+.20*u*u; z = bot+(top-bot)*v; return C+np.outer(l, D)+np.outer(z, Nn)+np.outer(sd*(.05*(1-u)+.006)*(1-v*.8), [0, 1, 0])
        g = surf(ros, 420, 16, flip=sd > 0); g.C = mix(srgb('#e2481a'), srgb('#ff9a5a'), g.v*.5+.3*g.u); g.R[:] = .3; ms.append(g)
    # eyes
    for sd in (1, -1):
        st = tube(spline([C+D*-.35+Nn*.12+np.array([0, sd*.20, 0]), C-D*.62+Nn*.22+np.array([0, sd*.42, 0])], 20), np.linspace(.08, .11, 20), nv=24); st.C[:] = org; st.R[:] = .35; ms.append(st)
        e = sphere(70, 100); e.V = e.V*[.18, .17, .17]+C-D*.70+Nn*.25+np.array([0, sd*.50, 0]); e.C[:] = srgb('#070506'); e.R[:] = .10; ms.append(e)
    # antennal scales
    def blade(o, d, w, L, W, col, seed, bend=.0, th=.02, res=(90, 40)):
        d = d/np.linalg.norm(d); w = w-d*np.dot(w, d); w /= np.linalg.norm(w); n = np.cross(d, w)
        out = []
        for sg in (1, -1):
            def f(u, v):
                wd = W*np.sin(np.pi*np.clip(u*.90+.07, 0, 1))**.6*(v*2-1); return o+np.outer(u*L, d)+np.outer(wd, w)+np.outer(bend*u*u+sg*th*(1-(v*2-1)**2)*(1-u*.7)+.16*W*(v*2-1)**2, n)
            g = surf(f, *res); P = g.V.copy()
            if np.mean(g.normals()@n)*sg < 0: g.F = g.F[:, ::-1]
            vein = np.sin((g.v-.5)*70*(1-.2*g.u)); g.displace(.004*vein+.008*np.exp(-((g.v-.5)/.05)**2)); g.C = mix(col, crm, np.clip(.30*(1-g.u)+.35*fbm(P, 2.5, 3, seed=seed)+.08*vein, 0, 1)); g.C = mix(g.C, deep, .65*smooth(.62, .95, g.u)); g.R[:] = .28; out.append(g)
        return out
    Y = np.array([0, 1., 0])
    for sd in (1, -1):
        ms += blade(C-D*.25-Nn*.05+Y*sd*.26, -D+Nn*.12+Y*sd*.16, Y, 1.65, .27, org, 3+sd)
    # antennae + antennules
    def whisk(pts, r0, r1, n=160, col=red):
        w = tube(spline(pts, n), np.linspace(r0, r1, n), nv=10); w.displace(.008*np.sin(w.u*n*1.3)); w.C = mix(col, srgb('#ff8a50'), .3+.3*np.sin(w.u*40)); w.R[:] = .35; return w
    wh = []
    for sd in (1, -1):
        b = C-D*.45-Nn*.12+Y*sd*.30; j = r.normal(size=3)*.25
        wh.append(whisk([b, b-D*1.1+Nn*.30+Y*sd*.40, b-D*1.7+Nn*1.2+Y*sd*(.85+j[0]), b-D*.9+Nn*2.0+Y*sd*(1.2+j[1]), b+D*1.2+Nn*(2.35+j[2])+Y*sd*1.35, b+D*3.2+Nn*(2.0+j[2])+Y*sd*1.25], .075, .018, 90))
        wh.append(whisk([b+Nn*.12, b-D*1.0+Nn*.25+Y*sd*.02, b-D*1.9+Nn*(.55+j[0])+Y*sd*.15], .045, .012, 30)); wh.append(whisk([b+Nn*.10, b-D*.9+Nn*.02, b-D*1.6-Nn*(.35+j[1])+Y*sd*.12], .04, .012, 30))
    # walking legs
    for i in range(5):
        for sd in (1, -1):
            q = 1.35+i*.50; c, d, n = ax(np.array([q])); c, d, n = c[0], d[0], n[0]; j = r.normal(size=4)*.10
            a = c-n*(Bd(q)*.93)+Y*sd*.26; kn = a-n*(.55+j[0])-d*(.95-.10*i+j[1])+Y*sd*(.34+j[2]); e = kn-n*(.22+j[3])+d*(-1.15+.28*i)+Y*sd*(-.05+j[0]); e2 = e-d*.45-n*.12
            pt = spline([a, (a+kn)/2-n*.10, kn, (kn+e)/2, e, e2], 120); t = np.linspace(0, 1, 120); rr = np.interp(t, [0, .3, .45, .5, .75, .8, 1], [.12, .10, .075, .085, .055, .06, .015]); l = tube(pt, rr, nv=20); l.C = mix(red, srgb('#ff9560'), np.clip(.4+.9*fbm(l.V, 1.7, 3, seed=i), 0, 1)); l.R[:] = .3; ms.append(l)
    # swimmerets
    q0 = Lc
    for i, l in enumerate(segs[:5]):
        for sd in (1, -1):
            q = q0+l*.55; c, d, n = ax(np.array([q])); c, d, n = c[0], d[0], n[0]; ms += blade(c-n*Bd(q)*.88+Y*sd*.30, -n*.85-d*.55+Y*sd*.12, d+Y*sd*.4, .95-.06*i, .20, srgb('#f58a56'), i, .08, .03, (50, 20))
        q0 += l
    # tail fan
    c, d, n = ax(np.array([Lc+La-.12])); c, d, n = c[0], d[0], n[0]
    tl = tube(spline([c+n*.12, c+d*.7+n*.14, c+d*1.5+n*.05], 90), np.linspace(.24, .02, 90)*.75, np.linspace(.24, .03, 90), 40, 2.4, up=n); tl.C = mix(red, deep, tl.u*.7); tl.R[:] = .28; ms.append(tl)
    for sd in (1, -1):
        for an, L, W, dn in ((24, 1.75, .36, .00), (52, 1.70, .40, -.08)):
            a = math.radians(an); dd = d*math.cos(a)+Y*sd*math.sin(a); ww = np.cross(n, dd); ms += blade(c+Y*sd*.14+n*dn, dd-n*.05, ww, L, W, srgb('#ec5420'), an+sd, -.10, .035)
    return join(ms), join(wh)

def ebi():
    vs = []; wk = []
    for k in range(2):
        m, w = prawn(k); vs.append(m); wk.append(w)
    # lie on their sides, nested like spoons
    base = lambda k: R('x', 72)
    pl = []; ex = []
    for i in range(3):
        k = i % 2; M0 = T(0, 0, 0)@R('z', 0)@base(k); m = vs[k].xf(M0); c = (m.V.min(0)+m.V.max(0))/2
        M = T(.15*(-1)**i, (i-1)*2.75, 0)@R('z', [2, -2, 1][i])@R('x', [0, 2, -3][i])@T(-c[0], -c[1], 0)@M0; m = vs[k].xf(M); M = T(0, 0, .05-np.percentile(m.V[:, 2], .3)+.20*i)@M
        pl.append((k, M)); ex.append(wk[k].xf(M))
    w = join(ex); w = clean_low(w); w.V[:, 2] = np.maximum(w.V[:, 2], .06)
    return finish_dish('ebi', vs, pl, [15000]*2, 2048, cage=.035, extras=[('whisker', w)])
def clean_low(m): return m

# ------------------------------------------------------------------ yellowtail
def buri():
    vs = []
    shapes = [[(-3.9, -.9), (-3.2, 1.2), (-1.6, 2.25), (.6, 2.45), (2.7, 1.75), (4.0, .3), (3.6, -1.0), (1.6, -1.75), (-1.2, -2.15), (-3.2, -1.95)],
              [(-3.8, -1.5), (-3.6, .7), (-2.1, 2.1), (.2, 2.5), (2.3, 2.1), (3.8, .9), (3.9, -.5), (2.2, -1.5), (-.4, -2.0), (-2.6, -2.2)]]
    from matplotlib.path import Path
    for k, sh in enumerate(shapes):
        p = np.array(sh+sh[:1], float); from scipy.interpolate import CubicSpline
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; cs = CubicSpline(t, p, bc_type='periodic'); poly = cs(np.linspace(0, t[-1], 700, endpoint=False)); tr = cKDTree(poly); pa = Path(poly)
        def o2(Q): d = tr.query(Q, workers=-1)[0]; return np.where(pa.contains_points(Q), -d, d)
        def f(P):
            Q = P[:, :2]+.10*np.stack([fbm(P, .7, 2, seed=k), fbm(P, .7, 2, seed=k+8)], 1); o = o2(Q); top = 1.75+.12*np.sin(P[:, 0]*.6+k)-.05*P[:, 1]+.16*fbm(P*[1, 1, .1], .55, 2, seed=k)
            d = smax(P[:, 2]-top, -P[:, 2], .1); e = .38; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
        m = sdf_mesh(f, (-4.7, -3, -.3), (4.7, 3.2, 2.3), .036); P = m.V.copy(); o = o2(P[:, :2]); N = m.normals()
        ang = np.arctan2(P[:, 1]+.3, P[:, 0]); skin = smooth(-.42, -.05, o+.10*fbm(P, 1.5, 3, seed=k))*smooth(.35, 1.0, P[:, 1]+.35*np.abs(P[:, 0])-.25)   # skin runs along the upper arc
        skin = np.maximum(skin*smooth(.75, .2, N[:, 2]), smooth(-.16, -.04, o)*smooth(.2, .9, P[:, 1]+.30*np.abs(P[:, 0])))
        # muscle flakes: nested arcs around the back bone point
        wx = P[:, 0]+.35*fbm(P, .6, 3, seed=k); wy = P[:, 1]+.35*fbm(P, .6, 3, seed=k+3)
        q1 = np.hypot((wx+1.55)*.70, (wy-.15)*1.10); q2 = np.hypot((wx-1.75)*.72, (wy+.25)*1.25)+.12; q = smin(q1, q2, .55); fr = 1.95; ph = q*fr+.28*fbm(P, 1.1, 3, seed=k+5); d = np.abs(ph-np.round(ph)); jit = np.sin(np.round(ph)*7.7+k)
        gap = np.exp(-(d/.070)**2)*(.15+.85*smooth(-.25, .3, fbm(P, .8, 3, seed=k+6))); fine = ridged(np.stack([ph*.6, np.arctan2(wy, wx)*3, P[:, 2]*.6], 1), 1.6, 3, seed=k)
        up = smooth(.1, .8, N[:, 2]); bl = 1-skin
        m.displace(bl*(-.055*gap*(.4+.6*up)+.022*jit*up+.010*fine+.045*fbm(P, 1.5, 4, seed=k)+.012*fbm(P, 7, 3))+skin*(.02*fbm(P, 2, 3)-.03*smooth(.6, .95, ridged(P*[1, 1, .6], 1.8, 4, seed=k))))
        am, lt, br, bk = srgb('#c4600f'), srgb('#eda044'), srgb('#7d330c'), srgb('#1a0d08')
        c = mix(am, lt, np.clip(.42+.95*fbm(P, .9, 4, seed=k), 0, 1)); c = mix(c, br, .30*gap); c = mix(c, br, .55*smooth(.05, .5, fbm(P, 1.4, 4, seed=k+11))); c = mix(c, br, .55*smooth(-.75, -.1, o)*up)
        ch = smooth(.18, .5, fbm(P, 1.9, 4, seed=k+13))*smooth(-1.2, -.1, o); c = mix(c, bk, .75*ch)
        dark = smooth(-1.05, -.45, o)*smooth(.3, 1.1, P[:, 1]+.30*np.abs(P[:, 0])); c = mix(c, srgb('#6b2c12'), .60*dark)
        sk = mix(srgb('#1b2124'), srgb('#3f4a4c'), np.clip(.4+fbm(P*[1, 1, 2], 1.6, 4, seed=k), 0, 1)); sk = mix(sk, srgb('#6b5a34'), .25*smooth(.1, .5, fbm(P, 2.3, 3, seed=k+2)))
        m.C = mix(c, sk, skin); m.R = np.clip(.24+.16*fbm(P, 2.5, 4)+.12*ch+.05*skin, .10, .6); vs.append(m)
    pl = [(0, T(-1.2, 2.45, .95)@R('z', -8)@R('x', 24)@T(0, 0, -.6)), (1, T(.7, .35, 1.15)@R('z', 4)@R('x', 27)@T(0, 0, -.6)), (0, T(-.8, -1.9, 1.15)@R('z', -4)@R('x', 26)@T(0, 0, -.6))]
    out = []
    for i, M in pl:
        z = vs[i].xf(M).V[:, 2].min(); out.append((i, T(0, 0, .02-z)@M))
    return finish_dish('buri', vs, out, [4200]*2, 1536)

# ------------------------------------------------------------------ namasu
def namasu():
    L = 1.0; nl = 130; vs = []; lows = []
    def bar(nu, nv, wob, k):
        C = np.stack([np.linspace(-.5, .5, nu), 0*np.zeros(nu), 0*np.zeros(nu)], 1); m = tube(C, .5, .40, nv, 4.5); m.V[:, 1:] *= 1; return m
    for k in range(8):
        m = bar(420, 90, 0, k); x = m.V[:, 0]; Q = np.c_[x*30, m.V[:, 1]*3, m.V[:, 2]*3]
        taper = 1-.25*smooth(.42, .5, np.abs(x)); m.V[:, 1:] *= taper[:, None]
        m.V[:, 1:] *= (1+.10*fbm(Q*[.3, 0, 0], 1, 2, seed=k))[:, None]; m.V[:, 1] += .06*ridged(Q*[.5, 1, 1], 1, 3, seed=k)*np.sign(m.V[:, 1]); 
        if k < 5: c = mix(srgb('#fffdf6'), srgb('#f4efdf'), np.clip(.5+fbm(Q*[.4, 1, 1], 1, 4, seed=k), 0, 1))
        else: c = mix(srgb('#f4570c'), srgb('#ff8f33'), np.clip(.5+fbm(Q*[.35, 1, 1], 1, 4, seed=k), 0, 1))
        m.C = c; m.R = np.clip(.24+.12*fbm(Q*[.4, 1, 1], 1, 3), .1, .5); vs.append(m); lows.append(bar(14, 5, 0, k))
    # thick bars bake at 8x scale then get bent
    r = np.random.default_rng(3); pl = []
    for i in range(470):
        lay = i/470; Ra = 2.55*(1-.55*lay**1.5); a = r.random()*6.283; q = r.random()**.6*Ra; cx, cy = q*math.cos(a), q*math.sin(a); dr = r.random()*6.283; Ls = 3.2+r.random()*2.2
        cur = r.normal()*.42; t = np.linspace(-.5, .5, 25); an = dr+cur*t*4; x = cx*.6+np.cumsum(np.cos(an))*Ls/25; y = cy*.6+np.cumsum(np.sin(an))*Ls/25; x += cx*.4-x[12]+cx*.6; y += cy*.4-y[12]+cy*.6
        rr = np.hypot(x, y); lim = 2.55; sc = np.where(rr > lim, (lim+(rr-lim)*.12)/np.maximum(rr, 1e-6), 1); x *= sc; y *= sc; rr = np.hypot(x, y)
        dome = 1.55+lay*2.35-(.26+.10*lay)*rr**2*.62; dome = np.where(rr > 2.3, np.maximum(dome, 1.7-.2*(1-lay)), dome); z = dome+.10*np.sin(t*9+r.random()*6)*r.random()+r.normal()*.05
        C = np.stack([x, y, np.maximum(z, .9)], 1); w = .078+r.random()*.022; Tn, Nn, Bn = frames(C); tq = r.random()*3
        def bend(v, C=C, Nn=Nn, Bn=Bn, w=w, tq=tq):
            s = (v[:, 0]+.5)*(len(C)-1); i0 = np.clip(s.astype(int), 0, len(C)-2); f = np.clip(s-i0, 0, 1)[:, None]; g = lambda A: A[i0]*(1-f)+A[i0+1]*f
            ct, st = np.cos(tq), np.sin(tq); yy = (v[:, 1]*ct-v[:, 2]*st)*2*w; zz = (v[:, 1]*st+v[:, 2]*ct)*2*w; return g(C)+g(Nn)*yy[:, None]+g(Bn)*zz[:, None]
        pl.append((int(r.integers(5)) if r.random() < .70 else 5+int(r.integers(3)), bend))
    big = [Mesh(v.V, v.F, v.C, v.R) for v in vs]
    # citrus cup, baked too
    def cup(nu, nv, det=True):
        prof = np.array([(0, .30), (1.4, .42), (2.2, .95), (2.52, 1.7), (2.58, 2.30), (2.62, 2.36), (2.90, 2.38), (2.99, 2.30), (3.02, 1.7), (2.72, .85), (2.05, .28), (1.2, .04), (0, 0)])
        p = spline(np.c_[prof, 0*prof[:, 0]], nu)[:, :2]
        m = surf(lambda u, v: np.stack([np.interp(u, np.linspace(0, 1, nu), p[:, 0])*np.cos(2*np.pi*v), np.interp(u, np.linspace(0, 1, nu), p[:, 0])*np.sin(2*np.pi*v), np.interp(u, np.linspace(0, 1, nu), p[:, 1])], 1), nu, nv, wrap_v=True); return m
    c = cup(620, 1000); P = c.V.copy(); rr = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); outer = smooth(2.80, 2.93, rr+.12*fbm(P, 2, 2))*(c.u > .3); outer = np.maximum(outer, smooth(.62, .66, c.u))
    d, _ = worley(P, .17, 1, 5); pore = smooth(.42, .12, d[:, 0]); lum = fbm(P, .55, 3)
    c.displace(outer*(-.035*pore+.10*lum+.02*fbm(P, 3, 3))+(1-outer)*(.03*fbm(P, 3, 4)))
    pith = mix(srgb('#fbf3d3'), srgb('#f1e2ae'), np.clip(.5+fbm(P, 3, 3), 0, 1)); rind = mix(srgb('#f7b500'), srgb('#ffd21f'), np.clip(.5+fbm(P, .8, 3)*1.2+.1, 0, 1)); rind = mix(rind, srgb('#d89200'), .5*pore); rind = mix(rind, srgb('#a8b020'), .35*smooth(.9, 0, P[:, 2]))
    c.C = mix(pith, rind, outer); c.R = np.where(outer > .5, .34, .6)
    vs2 = big+[c]; lows2 = lows+[cup(26, 60)]
    # texel share: strands are unit length, cup is large -> scale strands for the bake
    k = 3.2; vs2 = [Mesh(v.V*[k, .8, .8], v.F, v.C, v.R) for v in big]+[c]; lw = [Mesh(v.V*[k, .8, .8], v.F) for v in lows]+[lows2[-1]]
    unb = lambda fn: (lambda v: fn(v/np.array([k, .8, .8])))
    allp = [(8, np.eye(4))]+[(i, unb(b)) for i, b in pl]
    # zest curls on top
    ms = []
    for i in range(9):
        a = r.random()*6.28; q = r.random()*.9; L_ = 1.0+r.random()*.6; g = surf(lambda u, v: np.stack([(u-.5)*L_, (v-.5)*.10+.12*np.sin(u*5+i), .16*np.sin(u*4+i)], 1), 16, 4); g.C[:] = mix(srgb('#ffc400'), srgb('#ffdf55'), r.random()); g.R[:] = .4
        g2 = Mesh(g.V-[0, 0, .03], g.F[:, ::-1], np.broadcast_to(srgb('#fff2c0'), g.C.shape), g.R); g = join([g, g2]); ms.append(g.xf(T(q*math.cos(a), q*math.sin(a), 3.98-.30*q*q)@R('z', r.random()*360)@R('x', r.normal()*15)))
    return finish_dish('namasu', vs2, allp, 0, 1536, cage=.14, lows=lw, extras=[('zest', join(ms))])

# ------------------------------------------------------------------ simmered vegetables
def disc(Rout, prof, nu, nv, H, e=.10):
    """solid puck: Rout(a) outline, prof(r01,a,side)->height offset"""
    Rm = 2.0
    def f(u, v):
        a = 2*np.pi*v; Ro = Rout(a); s = u*(2+H/Rm); r = np.where(s < 1, s, np.where(s < 1+H/Rm, 1, 2+H/Rm-s)); dr = np.clip((1-r)*Rm/e, 0, 1); q = e*(1-np.sqrt(np.clip(1-(1-dr)**2, 0, 1)))
        bot = s < 1; top = s >= 1+H/Rm; tz = H+prof(r, a); bz = 0*r; z = np.where(bot, bz+q, np.where(top, tz-q, bz+e+(s-1)*Rm/H*(tz-bz-2*e))); return np.stack([r*Ro*np.cos(a), r*Ro*np.sin(a), z], 1)
    m = surf(f, nu, nv, wrap_v=True); s = m.u*(2+H/Rm); m.side = np.where(s < 1, -1, np.where(s >= 1+H/Rm, 1, 0)); m.r01 = np.where(s < 1, s, np.where(s < 1+H/Rm, 1, 2+H/Rm-s)); m.a = 2*np.pi*m.v
    if np.mean(m.normals()[:, 2]*m.side) < 0: m.F = m.F[:, ::-1]
    return m

def ninjin():
    vs = []
    for k in range(2):
        Ro = lambda a: 1.98*(.77+.23*np.abs(np.cos(2.5*a))**.60)
        def parts(P):
            a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); r = q/1.98; t = ((a*5/(2*np.pi))+.5) % 1
            top = 1.20-.50*t**1.2*smooth(.08, .70, r)*smooth(1., .955, t); return a, q, r, t, top
        def f(P):
            a, q, r, t, top = parts(P); o = (q-Ro(a))*.72; return smax(smax(o, (P[:, 2]-top)*.85, .07), -P[:, 2], .06)
        m = sdf_mesh(f, (-2.15, -2.15, -.1), (2.15, 2.15, 1.32), .027); P = m.V.copy(); a, q, r, t, top_ = parts(P); N = m.normals(); top = np.abs(N[:, 2]) > .6
        dcut = np.minimum(t, 1-t)*2*np.pi/5*q
        fib = ridged(np.stack([np.cos(a)*5, np.sin(a)*5, r*1.2], 1), 1.6, 3, seed=k); core = smooth(.42, .34, r+.05*np.cos(5*a)+.03*fbm(P, 2, 2))
        m.displace(.014*fbm(P, 3, 4)+.006*fib*top)
        c = mix(srgb('#d65806'), srgb('#ee7d16'), np.clip(.5+.9*fbm(P, 1.3, 4, seed=k), 0, 1)); c = mix(c, srgb('#f39a34'), .50*core*top); c = mix(c, srgb('#bf4404'), .35*smooth(.5, .95, fib)*top); c = mix(c, srgb('#f7a24c'), .22*np.exp(-((r-.38)/.03)**2)*top); m.C = c
        m.R = np.clip(.24+.12*fbm(P, 3, 3), .1, .5); vs.append(m)
    pl = [(0, T(-2.2, .9, .02)@R('z', 10)), (1, T(1.6, 1.5, .02)@R('z', 50)), (0, T(-.6, -2.3, .02)@R('z', 80)), (1, T(2.7, -1.75, .35)@R('z', 20)@R('x', -10)@R('y', 9)), (0, T(-.1, .05, 1.28)@R('z', 33)@R('x', 7)@R('y', -5))]
    return finish_dish('ninjin', vs, pl, [2600]*2, 1024)

def shiitake():
    vs = []
    for k in range(3):
        hexa = k == 2
        def Ro(a):
            R0 = 2.25*(1+.03*np.cos(2*a+k)+.02*np.cos(5*a+k)); return np.where(hexa, np.minimum(R0, 1.93/np.cos(((a+np.pi/6) % (np.pi/3))-np.pi/6)), R0)
        nu, nv = 560, 820
        def f(u, v):
            a = 2*np.pi*v; Rr = Ro(a); s = u
            x = np.interp(s, [0, .5, .56, .62, .92, .925, 1], [0, 1, 1.0, .90, .22, .20, 0]); z = np.where(s < .5, .55+1.05*np.sqrt(np.clip(1-(s*2)**2.4, 0, 1)), np.interp(s, [.5, .56, .62, .92, .925, 1], [.55, .30, .36, .55, .20, .18]))
            return np.stack([x*Rr*np.cos(a), x*Rr*np.sin(a), z], 1)
        m = surf(f, nu, nv, wrap_v=True); P = m.V.copy(); a = 2*np.pi*m.v; rr = np.hypot(P[:, 0], P[:, 1]); top = smooth(.515, .49, m.u)
        if np.mean((m.normals()[:, 2])[m.u < .4]) < 0: m.F = m.F[:, ::-1]
        cut = np.zeros(len(P))
        if not hexa:
            for j in range(3):
                th = j*np.pi/3+.2*k; dd = np.abs(P[:, 0]*np.sin(th)-P[:, 1]*np.cos(th)); al = np.abs(P[:, 0]*np.cos(th)+P[:, 1]*np.sin(th)); w = .34*smooth(1.95, .5, al)+.02; cut = np.maximum(cut, np.clip(1-dd/w, 0, 1)*smooth(1.95, 1.75, al))
        gills = np.sin(a*85)*smooth(.60, .64, m.u)*smooth(.92, .90, m.u); wr = ridged(P, 1.1, 4, seed=k); crk = smooth(.72, .95, ridged(P, .9, 3, seed=k+4))
        m.displace(top*(-.30*cut+.05*fbm(P, 1.1, 4, seed=k)-.03*smooth(.6, .95, wr)+.012*fbm(P, 7, 3))+.045*gills)
        dk, md = srgb('#24110a'), srgb('#5a2e16'); c = mix(dk, md, np.clip(.42+1.0*fbm(P, 1.0, 4, seed=k)+.18*smooth(1.4, 2.2, rr), 0, 1)); c = mix(c, srgb('#7d4a22'), .35*crk)
        fl = mix(srgb('#d8a568'), srgb('#b57a3c'), np.clip(.5+fbm(P, 2.6, 3), 0, 1)); c = mix(c, fl, smooth(.06, .2, cut)*top)
        un = mix(srgb('#8a5526'), srgb('#c08a4c'), .5+.5*np.sin(a*85)); c = mix(un, c, smooth(.575, .55, m.u))
        if hexa: ed = (Ro(a) < 2.18) & (m.u > .44) & (m.u < .575); c = np.where(ed[:, None], mix(fl, md, .25), c); 
        m.C = c; m.R = np.clip(.24+.16*fbm(P, 2.2, 4)+.18*smooth(.1, .4, cut)*top, .1, .7); vs.append(m)
    pl = [(0, T(-2.45, 1.7, .0)@R('x', 6)), (2, T(2.1, 2.0, .0)@R('z', 14)@R('y', -5)), (1, T(-1.9, -2.5, .05)@R('z', 30)@R('y', 7)), (0, T(2.6, -2.2, .05)@R('z', 65)@R('x', -8)), (1, T(.2, -.1, 1.15)@R('z', 8)@R('x', 14)@R('y', -6))]
    return finish_dish('shiitake', vs, pl, [2600]*3, 1536)

def renkon():
    vs = []
    for k in range(2):
        n = 8+k; r = np.random.default_rng(k); hs = []
        for j in range(n):
            a = 2*np.pi*j/n+.1*k; hs.append((1.47*math.cos(a), 1.47*math.sin(a), a, .36+.05*r.random(), .60+.07*r.random()))
        def o2(P):
            x, y = P[:, 0], P[:, 1]; a = np.arctan2(y, x); q = np.hypot(x, y); d = q-2.55*(1+.075*np.cos(n*(a-.1*k)))
            for hx, hy, ha, hw, hl in hs:
                u = (x-hx)*math.cos(ha)+(y-hy)*math.sin(ha); v = -(x-hx)*math.sin(ha)+(y-hy)*math.cos(ha); w = hw*(1+.35*u/hl); e = (np.sqrt((u/hl)**2+(v/w)**2)-1)*hw; d = smax(d, -e, .06)
            d = smax(d, -(np.hypot(x-.05, y+.03)-.20), .05)
            for j in range(3): aa = j*2.1+k; d = smax(d, -(np.hypot(x-.52*math.cos(aa), y-.52*math.sin(aa))-.07), .03)
            return d
        H = .95
        def f(P):
            Q = P+.05*fbm(P, .8, 2, seed=k)[:, None]; o = o2(Q); d = np.abs(P[:, 2]-H/2)-H/2; e = .07; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
        m = sdf_mesh(f, (-3, -3, -.12), (3, 3, H+.12), .030); P = m.V.copy(); o = o2(P); a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); face = np.abs(P[:, 2]-H/2) > H/2-.06
        fib = ridged(np.stack([np.cos(a)*6, np.sin(a)*6, q*.7], 1), 1.5, 3, seed=k); d, _ = worley(P, .13, 1, k); spk = smooth(.25, .08, d[:, 0])*smooth(.05, .35, fbm(P, 2, 2, seed=k))
        m.displace(np.where(face, .010*fib+.012*fbm(P, 3, 4)-.02*spk, .03*fbm(P*[1, 1, 3], 2, 3)))
        c = mix(srgb('#f4e0b4'), srgb('#fff5dc'), np.clip(.5+.9*fbm(P, 1.3, 4, seed=k), 0, 1)); c = mix(c, srgb('#d3a35c'), .45*smooth(-.14, -.01, o)); c = mix(c, srgb('#d4a968'), .40*smooth(.55, .95, fib)*face); c = mix(c, srgb('#b98a4e'), .30*spk); c = np.where(face[:, None], c, mix(c, srgb('#b98a4a'), .45))
        m.C = c; m.R = np.clip(.26+.12*fbm(P, 3, 3)+.05*fib, .12, .5); vs.append(m)
    pl = []
    for i in range(5):
        M = T(0, 3.0-i*1.38, 0)@R('z', [3, -5, 4, -2, 5][i])@R('x', 52)@R('z', 23*i)@T(0, 0, -.47); z = vs[i % 2].xf(M).V[:, 2].min(); pl.append((i % 2, T([-.35, .4, -.2, .35, -.1][i], 0, .02-z)@M))
    return finish_dish('renkon', vs, pl, [4200]*2, 1536)

def satoimo():
    vs = []
    for k in range(3):
        r = np.random.default_rng(k+3); H = 1.22+.12*r.random(); W = 1.66+.12*r.random(); jit = r.normal(size=6)*.05
        def f(P):
            z = P[:, 2]/H; Rz = W*(1-.33*z*z-.03*z); d = None
            for j in range(6):
                a = j*np.pi/3+jit[j]; q = (P[:, 0]*math.cos(a)+P[:, 1]*math.sin(a)-Rz*(1+jit[j]))*.95; d = q if d is None else smax(d, q, .24)
            d = smax(d, np.abs(P[:, 2]+.05*P[:, 0]*jit[0]*8)-H, .30); return d
        m = sdf_mesh(f, (-2.2, -2.2, -1.7), (2.2, 2.2, 1.7), .030); P = m.V.copy(); w = ridged(P*[1, 1, .5], 1.5, 4, seed=k)
        vn = smooth(.70, .97, w); m.displace(.022*fbm(P, 1.6, 4, seed=k)+.006*fbm(P, 9, 3)-.012*vn)
        c = mix(srgb('#eedab2'), srgb('#fdf2da'), np.clip(.5+.9*fbm(P, 1.0, 4, seed=k), 0, 1)); c = mix(c, srgb('#c9a470'), .30*vn); c = mix(c, srgb('#dcb988'), .28*smooth(.1, .5, fbm(P, 1.4, 3, seed=k+4))); m.C = c; m.R = np.clip(.24+.12*fbm(P, 2.6, 4), .1, .45); vs.append(m)
    lows = [decimate(v, 150) for v in vs] if not reset() else None
    r = np.random.default_rng(8); pl = [(0, T(-1.9, 1.7, 1.45)@R('z', 10)), (1, T(1.7, 1.85, 1.45)@R('z', 40)), (2, T(-1.75, -1.85, 1.45)@R('z', 25)), (0, T(1.85, -1.75, 1.45)@R('z', 50)), (1, T(.05, .05, 4.3)@R('z', 18)@R('x', 8))]
    st = settle(lows, pl, None, 120, friction=.9)
    return finish_dish('satoimo', vs, st, [1300]*3, 1024)

def kuwai():
    vs = []
    for k in range(2):
        r = np.random.default_rng(k); bend = [(.0, 0, 0), (.05, 0, .9), (.30, .05, 1.9), (.95, .1, 2.8), (1.75, .1, 3.35)] if k == 0 else [(0, 0, 0), (-.05, .05, .9), (-.15, .2, 1.95), (-.05, .55, 2.95), (.25, 1.05, 3.8)]
        C = spline(bend, 220)+[0, 0, 1.05]; tr = cKDTree(C); u = np.linspace(0, 1, 220); rad = np.interp(u, [0, .25, .6, .9, 1], [.52, .42, .31, .17, .06])
        def f(P):
            q = P*[1/1.85, 1/1.85, 1/1.55]; n = np.linalg.norm(q, axis=1); d = (n-1)*1.65; Rz = 1.72*np.sqrt(np.clip(1.02-(P[:, 2]/1.72)**2, .02, 1))
            for j in range(8): a = j*np.pi/4+.1*k; d = smax(d, (P[:, 0]*math.cos(a)+P[:, 1]*math.sin(a)-Rz*.965)*.9, .05)
            d = smax(d, -1.22-P[:, 2], .08); dd, ii = tr.query(P, workers=-1); return smin(d, dd-rad[ii], .16)
        m = sdf_mesh(f, (-2.2, -2.2, -1.6), (2.3, 2.2, 5.3), .036); P = m.V.copy(); dd, ii = tr.query(P); su = u[ii]; spr = smooth(.10, .02, dd-rad[ii]-.02)*smooth(1.35, 1.75, P[:, 2])
        she = np.exp(-((su-.42-.05*np.sin(np.arctan2(P[:, 1], P[:, 0])*1.5))/.012)**2)+np.exp(-((su-.70)/.010)**2); lon = ridged(np.stack([np.arctan2(P[:, 1]-C[ii, 1], P[:, 0]-C[ii, 0])*2, su*1.5, 0*su], 1), 1.6, 3, seed=k)
        rg = np.exp(-((P[:, 2]-.55-.06*fbm(P, 1, 2))/.035)**2)*(1-spr)
        m.displace(.02*fbm(P, 1.6, 4, seed=k)+.006*fbm(P, 9, 3)+spr*(-.05*she+.014*lon)-.0*rg)
        c = mix(srgb('#e9bd45'), srgb('#f8dc83'), np.clip(.5+.9*fbm(P, 1.0, 4, seed=k), 0, 1)); c = mix(c, srgb('#c9962c'), .35*smooth(.65, .95, ridged(P*[1, 1, .5], 1.6, 4, seed=k)))
        sc = mix(srgb('#e6c75c'), srgb('#a9a63e'), smooth(.25, .95, su)); sc = mix(sc, srgb('#8f7a24'), .55*she+.25*smooth(.6, .95, lon)); m.C = mix(c, sc, spr); m.R = np.clip(.25+.13*fbm(P, 2.6, 4), .1, .5); vs.append(m)
    pl = [(0, T(-1.95, 1.3, 1.24)@R('z', 150)), (1, T(1.9, 1.5, 1.24)@R('z', 20)), (0, T(.1, -1.9, 1.24)@R('z', -15))]
    return finish_dish('kuwai', vs, pl, [2600]*2, 1024)

if __name__ == '__main__':
    import time
    for n in sys.argv[1:]:
        t = time.time(); globals()[n](); print(n, 'took %.0fs' % (time.time()-t), flush=True)
