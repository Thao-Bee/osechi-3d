"""Things that dress the box: leaves, needles, balls, twigs."""
from lib import *
from tiers import leaf, nanten, berries, snowpea
from v2b import roe
def needles(n=16, L=4.2, seed=0, spread=26, tie=True):
    """tuft of pine needles bound with gold paper"""
    r = np.random.default_rng(seed); ms = []
    for i in range(n):
        a = r.random()*6.28; t = math.radians(spread*r.random()**.6); d = np.array([math.cos(t), math.sin(t)*math.cos(a), abs(math.sin(t)*math.sin(a))*.8+.05]); l = L*(.8+.25*r.random()); b = r.normal()*.12
        m = tube(spline([(0, 0, 0), d*l*.5+[0, b, .05], d*l], 10), np.linspace(.048, .016, 10), nv=5); m.C = mix(srgb('#1c5a16'), srgb('#5a9a2c'), np.clip(r.random()*.7+.3*m.u, 0, 1)); m.C = mix(m.C, srgb('#c8b060'), smooth(.93, 1, m.u)*.6); m.R[:] = .4; ms.append(m)
    g = []
    if tie: t = tube(np.stack([np.linspace(-.25, .55, 10), 0*np.zeros(10), .05+0*np.zeros(10)], 1), .17, nv=16); t.C[:] = srgb('#f0c25a'); g.append(t)
    return join(ms), (join(g) if g else None)
def ball(rad, c1, c2, seed, pore=.0, res=(40, 64)):
    s = sphere(*res); P = s.V.copy(); s.V = P*rad*[1, 1, .94]; h = .012*fbm(P, 1.5, 3, seed=seed)
    if pore: h = h-pore*smooth(.4, .12, worley(P, .16, 1, seed)[0][:, 0])
    s.displace(h*rad); s.C = mix(srgb(c1), srgb(c2), np.clip(.5+.8*fbm(P, 1.1, 3, seed=seed), 0, 1)); s.R[:] = .25; return s
def kumquat(seed):
    s = ball(.98, '#f27200', '#ff9d14', seed, .02, (70, 110)); s.V[:, 0] *= 1.13; P = s.V/.98; st = smooth(.975, 1.0, P[:, 0]/1.13); s.C = mix(s.C, srgb('#6d7a24'), st)
    cal = ball(.17, '#4c6a20', '#7a8f34', seed+1, 0, (8, 12)); cal.V *= [.4, 1, 1]; cal.V += [1.09, 0, 0]; return join([s, cal])
def mochitwig(seed=3, n=6):
    """twig with small pink and white rice balls"""
    r = np.random.default_rng(seed); pts = spline([(-4.6, -.9, .2), (-2, .1, .55), (.6, -.05, .65), (4.6, 1.2, .35)], 40); tw = tube(pts, np.linspace(.10, .045, 40)*(1+.12*np.sin(np.arange(40)*1.7)), nv=9); tw.C = mix(srgb('#5a3a22'), srgb('#8a6238'), np.clip(.5+fbm(tw.V, 2, 3), 0, 1)); tw.R[:] = .7; bl = []
    for i in range(n):
        p = pts[int(3+i*34/(n-1))]; b = ball(.50+.05*r.random(), *(('#f29ab0', '#f7b9c6') if i % 2 else ('#fffaf2', '#f6ecdf')), seed+i); b.V[:, 2] *= .92; bl.append(b.xf(T(*(p+[0, r.normal()*.08, .12]))))
    return join([tw]), join(bl)
def plumfu(seed, c='#f4a3b8'):
    """wheat-gluten flower"""
    Ro = lambda a: 1.25*(.80+.20*np.abs(np.cos(2.5*a))**.7)
    def f(u, v):
        a = 6.28318*v; s = u*2.6; r = np.where(s < 1, s, np.where(s < 1.6, 1, 2.6-s)); z = np.where(s < 1, 0, np.where(s < 1.6, (s-1)/.6*.62, .62)); e = np.clip((1-r)/.2, 0, 1); q = .13*(1-np.sqrt(1-(1-e)**2)); z = np.where(s < 1, q, np.where(s >= 1.6, .62-q-.10*np.exp(-(np.abs(np.sin(2.5*a))*r/.10)**2)*smooth(.2, .5, r), .13+z/.62*.36)); return np.stack([r*Ro(a)*np.cos(a), r*Ro(a)*np.sin(a), z], 1)
    m = surf(f, 60, 120, wrap_v=True); q = np.hypot(m.V[:, 0], m.V[:, 1])/Ro(np.arctan2(m.V[:, 1], m.V[:, 0])); 
    if np.mean(m.normals()[:, 2]*(m.V[:, 2]-.3)) < 0: m.F = m.F[:, ::-1]
    m.displace(.012*fbm(m.V, 4, 3)); m.C = mix(srgb('#fff4ea'), srgb(c), smooth(.55, 1.0, q)); m.C = mix(m.C, srgb('#f5c43a'), smooth(.22, .14, q)); m.R[:] = .5; return m
def twist(seed):
    """braided konnyaku"""
    r = np.random.default_rng(seed); L = 4.4
    def f(u, v):
        x = (u-.5)*L; a = 6.28318*v; th = 2.6*np.tanh(x*1.3); w = 1.05*(1-.42*np.exp(-(x/.55)**2)); c, s = np.cos(a), np.sin(a); y = np.sign(c)*np.abs(c)**.6*w; z = np.sign(s)*np.abs(s)**.6*.36*(1+.5*np.exp(-(x/.5)**2)); e = np.clip((L/2-np.abs(x))/.2, 0, 1)**.4; y, z = y*e, z*e; return np.stack([x, y*np.cos(th)-z*np.sin(th), y*np.sin(th)+z*np.cos(th)], 1)
    m = surf(f, 110, 60, wrap_v=True); 
    if np.mean(np.einsum('ij,ij->i', m.normals(), m.V*[0, 1, 1])) < 0: m.F = m.F[:, ::-1]
    P = m.V.copy(); m.displace(.02*fbm(P, 2, 3, seed=seed)); sp = smooth(.34, .16, worley(P, .16, 1, seed)[0][:, 0]); m.C = mix(srgb('#7d776c'), srgb('#5d574e'), np.clip(.5+fbm(P, 1.2, 3), 0, 1)); m.C = mix(m.C, srgb('#25211d'), .75*sp); m.R[:] = .2; return m
def baran(L, H, seed=0):
    """cut leaf used as a green divider"""
    def f(u, v): x = (u-.5)*L; t = np.abs(((u*L/.62) % 1)*2-1); return np.stack([x, .10*np.sin(x*1.3+seed), v*(H-.55*t)], 1)
    m = surf(f, int(L*16)+1, 12); m.C = mix(srgb('#1d6b1c'), srgb('#57ab33'), np.clip(.35+.5*m.v+.4*fbm(m.V*[3, 1, .5], 1.5, 2, seed=seed), 0, 1)); m.R[:] = .3; return m
def shiso(seed, L=4.6):
    """broad serrated leaf"""
    def f(u, v):
        t = v*2-1; ser = 1-.07*np.abs(((u*15) % 1)*2-1); w = 1.75*np.sin(np.pi*np.clip(u, 0, 1)**.8)**.8*ser; x = (u-.5)*L; return np.stack([x+.25*np.abs(t)*w*.3, t*w, .16*np.abs(t)**1.4*w+.05*np.sin(u*16)*np.abs(t)-.05*(x)**2*.5+.03*np.sin(np.abs(t)*9-u*20)], 1)
    m = surf(f, 91, 31); t = np.abs(m.v*2-1); vein = np.exp(-((((m.u*9-t*1.6) % 1)-.5)/.07)**2); m.C = mix(srgb('#1d4f1f'), srgb('#437c31'), np.clip(.5+.7*fbm(m.V, 1.1, 3, seed=seed), 0, 1)); m.C = mix(m.C, srgb('#7fa35a'), .45*vein+.6*np.exp(-(t/.04)**2)); m.R[:] = .42; return m
def ginkgo(seed):
    """two ginkgo nuts on a pick"""
    a = ball(.62, '#9aae3c', '#c6cf6e', seed); a.V[:, 0] *= 1.22; b = a.copy(); b.C = a.C; b = b.xf(T(1.35, .02, 0)); p = tube(np.stack([np.linspace(-1.6, 3.0, 8), np.zeros(8), np.zeros(8)], 1), .045, nv=7); p.C[:] = srgb('#d8b878'); return join([a, b, p])

def gobo(seed, L=3.6, rad=.58):
    """slanted piece of simmered burdock root"""
    r = np.random.default_rng(seed); sl = .55
    def f(u, v):
        a = 6.28318*v; s = u*3; R0 = rad*(1+.04*np.cos(2*a+seed)+.03*np.cos(5*a+seed)); q = np.where(s < 1, s, np.where(s < 2, 1, 3-s)); x = np.where(s < 1, -L/2, np.where(s < 2, -L/2+(s-1)*L, L/2)); y = q*R0*np.cos(a); z = q*R0*np.sin(a); return np.stack([x+sl*y*np.where(s < 1, 1, np.where(s < 2, 1-2*(s-1)*0, 1))*1.2, y, z], 1)
    m = surf(f, 90, 44, wrap_v=True); s = m.u*3; end = (s < .97) | (s > 2.03); P = m.V.copy(); q = np.where(s < 1, s, np.where(s < 2, 1, 3-s))
    if np.mean(np.einsum('ij,ij->i', m.normals(), P*[0, 1, 1])) < 0: m.F = m.F[:, ::-1]
    m.displace(np.where(end, 0, .025*fbm(P*[1, 3, 3], 1.5, 3, seed=seed)-.035*smooth(.55, .95, ridged(P*[2.6, .9, .9], 1.4, 3, seed=seed))))
    bark = mix(srgb('#4a2d18'), srgb('#7d5530'), np.clip(.5+fbm(P*[.6, 2, 2], 1.8, 4, seed=seed), 0, 1)); cut = mix(srgb('#dcc095'), srgb('#c49a66'), np.clip(.4+fbm(P*[1, 3, 3], 1.5, 3)+.4*np.exp(-((q-.62)/.07)**2), 0, 1)); m.C = np.where(end[:, None], cut, bark); m.C = np.where(end[:, None], m.C, mix(m.C, srgb('#2c190d'), .6*smooth(.55, .95, ridged(P*[2.6, .9, .9], 1.4, 3, seed=seed)))); m.R[:] = .3; return m
