"""Second version, tier 1: every piece is its own variant and fills its compartment to the rim."""
import sys
from lib import *
import dishes1 as D1
low = lambda v, t: (reset(), decimate(v, t))[1]
def rrect(a, hx, hy, rad):
    """radius of a rounded rectangle at angle a"""
    c, s = np.abs(np.cos(a)), np.abs(np.sin(a)); r = np.minimum(hx/np.maximum(c, 1e-6), hy/np.maximum(s, 1e-6)); x, y = r*c, r*s; kx, ky = hx-rad, hy-rad
    b = kx*c+ky*s; cc = kx*kx+ky*ky-rad*rad; q = b+np.sqrt(np.maximum(b*b-cc, 0)); return np.where((x > kx) & (y > ky), q, r)
def goldcup(hx, hy, H, seed=0, pleat=.05, n=560):
    """thin gold paper cup with folded walls"""
    ks = 64; nz = 22
    def f(u, v):
        a = 2*np.pi*v; fl = .90+.10*smooth(0, 1, u); per = a*ks; p = np.abs(((per/(2*np.pi)) % 1)*2-1)
        r = rrect(a, hx*fl, hy*fl, .9*1); r = r-pleat*(.35+.65*u)*p*1.6; z = H*u+.05*np.sin(a*3+seed)*u+.04*p*u; return np.stack([r*np.cos(a), r*np.sin(a), z], 1)
    m = surf(f, nz, n, wrap_v=True); bot = surf(lambda u, v: np.stack([u*.97*rrect(2*np.pi*v, hx*.9, hy*.9, .8)*np.cos(2*np.pi*v), u*.97*rrect(2*np.pi*v, hx*.9, hy*.9, .8)*np.sin(2*np.pi*v), 0*u+.02], 1), 6, 80, wrap_v=True)
    m = join([m, bot]); N = m.normals(); a = Mesh(m.V+N*.018, m.F); b = Mesh(m.V-N*.018, m.F[:, ::-1]); m = join([a, b]); m.C[:] = srgb('#cfa968'); m.R[:] = .35; return m
def walls(hx, hy, h=30): return D1.box_walls(hx, hy, h)
def flake(size, seed):
    r = np.random.default_rng(seed); g = surf(lambda u, v: np.stack([(u-.5)*size*2, (v-.5)*size*1.4, 0*u], 1), 10, 10); e = 1-.5*np.abs(fbm(g.V*3/size*.3+seed*3.1, 3, 2)); g.V[:, :2] *= e[:, None]; g.V[:, 2] = .10*size*fbm(g.V/size*2+seed, 1.5, 2)*2; g.C[:] = srgb('#ffcf5e'); return g

def kuromame():
    vs = []
    for k in range(5):
        s = sphere(240, 380); P = s.V.copy(); r = np.random.default_rng(k); a, b, c = 1.02+r.random()*.12, .88+r.random()*.06, .80+r.random()*.06
        V = P*[a*.66, b*.66, c*.66]; m = Mesh(V, s.F); h = .016*fbm(P, 1.2, 3, seed=k)
        w = ridged(P*[1, 1.6, 1.6], 2.0, 4, seed=k); h += [.0, .022, .006, .026, .012][k]*smooth(.55, .95, w)*smooth(-.2, .5, fbm(P, 1, 2, seed=k+9))
        hil = np.exp(-((P[:, 0]/.26)**2+(P[:, 2]/.085)**2)**2)*(P[:, 1] < 0); h -= .016*hil; m.displace(h+.002*fbm(P, 14, 3))
        c = mix(srgb('#160b10'), srgb('#0a0507'), smooth(-.3, .3, fbm(P, 2, 3, seed=k))); c = mix(c, srgb('#43181f'), .45*smooth(.05, .5, fbm(P, 2.4, 3, seed=k+3))); m.C = mix(c, srgb('#6a4b40'), .8*hil)
        m.R = np.clip(.13+.08*fbm(P, 4, 3)+.25*hil, .06, .5); vs.append(m)
    hx, hy = 2.72, 2.62; lows = [low(v, 140) for v in vs]; r = np.random.default_rng(5); pl = []
    for i in range(104): pl.append((int(r.integers(5)), T(r.uniform(-1.9, 1.9), r.uniform(-1.8, 1.8), 2.2+i*.42)@R('z', r.random()*360)@R('x', r.random()*360)@R('y', r.random()*360)))
    fl = Mesh([[-4, -4, 1.0], [4, -4, 1.0], [4, 4, 1.0], [-4, 4, 1.0]], [[0, 1, 2], [0, 2, 3]]); st = settle(lows, pl, join([walls(hx, hy), fl]), 220, friction=.45)
    st = [(i, M) for i, M in st if 1.0 < M[2, 3] < 4.75 and abs(M[0, 3]) < hx and abs(M[1, 3]) < hy]; print('beans', len(st), max(M[2, 3] for _, M in st))
    top = sorted(st, key=lambda t: -t[1][2, 3])[:26]; g = []
    for q in range(7): M = top[int(r.integers(len(top)))][1]; g.append(flake(.10+.13*r.random(), q).xf(T(M[0, 3]+r.normal()*.15, M[1, 3]+r.normal()*.15, M[2, 3]+.56)@R('z', r.random()*360)@R('x', r.normal()*22)))
    return finish_dish('kuromame', vs, st, [560]*5, 1024, extras=[('goldcup', goldcup(3.02, 2.92, 3.9, 1)), ('gold', join(g))])

def tazukuri():
    fs = [D1.fish(k) for k in range(4)]; lows = [low(v, 120) for v in fs]; r = np.random.default_rng(12); pl = []; hx, hy = 2.70, 2.62
    for i in range(62): pl.append((int(r.integers(4)), T(r.normal()*.25, r.uniform(-1.9, 1.9), 1.6+i*.42)@R('z', r.normal()*30+(180 if r.random() < .5 else 0))@R('y', r.normal()*7)@R('x', 90+r.normal()*25)))
    fl = Mesh([[-4, -4, 1.1], [4, -4, 1.1], [4, 4, 1.1], [-4, 4, 1.1]], [[0, 1, 2], [0, 2, 3]]); st = settle(lows, pl, join([walls(hx, hy), fl]), 260, friction=.35)
    st = [(i, M) for i, M in st if 1. < M[2, 3] < 4.9 and np.abs(M[:2, 3]).max() < 2.7]; st = [(i, M) for i, M in st if (lambda v: v[:, 2].max() < 5.75 and np.abs(v[:, :2]).max() < 3.15)(lows[i].xf(M).V)]; print('fish', len(st), max(M[2, 3] for _, M in st))
    fm = join([lows[i].xf(M) for i, M in st]); import trimesh; tm = trimesh.Trimesh(fm.V, fm.F, process=False); ms = []
    for i in range(70):
        x, y = r.uniform(-2.4, 2.4, 2); h = tm.ray.intersects_location([[x, y, 9]], [[0, 0, -1]])[0]
        if len(h) == 0: continue
        s = sphere(9, 12); q = s.V.copy(); s.V = q*[.15, .085, .05]; s.V[:, 1] *= 1-.45*np.clip(q[:, 0], 0, 1); s.C[:] = srgb('#f3dfae')*(.8+.3*r.random()); s.R[:] = .4; ms.append(s.xf(T(x, y, h[:, 2].max()+.03)@R('z', r.random()*360)@R('x', r.normal()*20)@R('y', r.normal()*20)))
    return finish_dish('tazukuri', fs, st, [760]*4, 1536, cage=.05, extras=[('goldcup', goldcup(3.02, 2.92, 3.9, 2)), ('sesame', join(ms))])

def dm(k):
    """one slice of rolled omelette: ridged browned skin, open spongy spiral"""
    r = np.random.default_rng(50+k); Rm = 2.78+.08*r.random(); H = 1.55+.25*r.random(); nr = 13; amp = .75+.5*r.random(nr); ph0 = r.random()*6.28; sq = .94+.05*r.random(); off = r.normal(size=2)*.12
    def out(a):
        t = (a*nr/(2*np.pi)) % nr; i = np.floor(t).astype(int) % nr; f = t-np.floor(t); b = 1-np.abs(2*f-1)**2.6; return Rm*(.945+.062*b*amp[i])*(1+.018*np.cos(2*a+k)+.012*np.cos(3*a+k*2))
    pn, nv = 700, 900
    def f(u, v, warp=None):
        if warp is not None: u = np.interp(u, np.linspace(0, 1, len(warp)), warp)
        a = 2*np.pi*v; Ro = out(a); s = u*(2+H/Rm); rr = np.where(s < 1, s, np.where(s < 1+H/Rm, 1, 2+H/Rm-s)); z = np.where(s < 1, 0, np.where(s < 1+H/Rm, (s-1)*Rm, H)); e = .16; dr = np.clip((1-rr)*Rm/e, 0, 1); q = e*(1-np.sqrt(np.clip(1-(1-dr)**2, 0, 1)))
        z = np.where(s < 1, q, np.where(s >= 1+H/Rm, H-q, np.clip(z, e, H-e))); x, y = rr*Ro*np.cos(a), rr*Ro*np.sin(a)*sq; return np.stack([x, y, z+.10*(x/Rm)*(y/Rm)*np.sin(k*2)+.05*np.sin(x*1.1+k)], 1)
    m = surf(f, pn, nv, wrap_v=True); P = m.V.copy(); s = m.u*(2+H/Rm); side = np.where(s < 1, -1, np.where(s >= 1+H/Rm, 1, 0)); 
    if np.mean(m.normals()[:, 2]*side) < 0: m.F = m.F[:, ::-1]
    a = np.arctan2(P[:, 1]/sq, P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]/sq); Ro = out(a); face = (side != 0) & (q < Ro-.04)
    x, y = P[:, 0]+off[0]*np.clip(1-q/Rm, 0, 1), P[:, 1]+off[1]*np.clip(1-q/Rm, 0, 1); a2 = np.arctan2(y, x)*side; qh = np.hypot(x, y); qq = qh*mix(np.ones((1,)), Rm/Ro, smooth(1.4, 2.6, qh)) if False else qh*(1+(Rm*.97/Ro-1)*smooth(1.5, 2.7, qh))
    Q = np.c_[P[:, :2], 0*q]; pitch = .92; rs = qq+.20*fbm(Q, .55, 2, seed=k)+.055*fbm(Q, 2.2, 3, seed=k+4); ph = (rs-pitch*((a2+ph0) % (2*np.pi))/(2*np.pi))/pitch; d = np.abs(ph-np.round(ph))*pitch; lay = np.round(ph); inner = smooth(.22, .42, rs)*smooth(Rm-.10, Rm-.30, qq)
    wv = np.clip(.55+1.2*fbm(Q, .8, 3, seed=k+7), .12, 1.2); line = np.exp(-(d/(.020+.022*wv))**2)*inner; halo = np.exp(-(d/.16)**2)*inner
    b1 = worley(P, .085, 1, k)[0][:, 0]; b2 = worley(P, .19, 1, k+9)[0][:, 0]; b3 = worley(P, .42, 1, k+19)[0][:, 0]; dens = smooth(-.25, .35, fbm(P, 1.1, 3, seed=k+4))
    p1 = smooth(.36, .14, b1)*dens; p2 = smooth(.27, .10, b2)*smooth(-.05, .35, fbm(P, .9, 2, seed=k+6)); p3 = smooth(.17, .06, b3)*smooth(.0, .3, fbm(P, .7, 2, seed=k+16))
    fib = fbm(np.stack([a2*qq*.5, ph*7, 0*q], 1), 1.0, 4, seed=k)
    skin = ~face; edge = smooth(Ro-.20, Ro-.03, q)
    val = np.exp(-((np.abs(((a*nr/(2*np.pi)) % 1))*2-0)/.16)**2)+np.exp(-((((a*nr/(2*np.pi)) % 1)*2-2)/.16)**2)
    h = np.where(face, -.045*np.exp(-(d/.040)**2)*inner*wv-.018*p1-.045*p2-.06*p3+.012*fib+.03*fbm(P, 1.0, 3, seed=k+2), .022*fbm(P, 3, 4, seed=k)-.02*val)
    m.displace(h)
    c = mix(srgb('#f6c23a'), srgb('#ffe28a'), np.clip(.52+.75*fbm(P, .9, 4, seed=k)+.35*fib, 0, 1)); c = mix(c, srgb('#e8a42a'), .38*halo*wv); c = mix(c, srgb('#a9611a'), np.clip(line*(.15+.70*wv), 0, .85)); c = mix(c, srgb('#dd9a24'), .55*p1+.6*p2); c = mix(c, srgb('#c98118'), .7*p3)
    sk = mix(srgb('#c67a1e'), srgb('#7d3e0e'), smooth(-.3, .45, fbm(P*[1, 1, .6], 1.0, 4, seed=k+2))); sk = mix(sk, srgb('#e8b13c'), .6*np.clip(val, 0, 1)); sk = mix(sk, srgb('#5d2b0b'), .5*smooth(.2, .6, fbm(P, 2.4, 3, seed=k+12)))
    m.C = mix(c, sk, np.where(skin, 1., .85*edge)); m.R = np.clip(np.where(skin, .30, .44)+.14*fbm(P, 3, 3)-.1*line, .16, .75)
    b = 1/(2+H/Rm); g = 1-1/(2+H/Rm); wp = np.unique(np.r_[np.linspace(.0, b*.93, 9), np.linspace(b*.93, b*1.03, 5), np.linspace(b*1.03, 1-b*1.03, 5), np.linspace(1-b*1.03, 1-b*.93, 5), np.linspace(1-b*.93, 1, 9)]); lo = surf(lambda u, v: f(u, v, wp), len(wp), nr*8, wrap_v=True); lo.F = lo.F if np.mean(lo.normals()[len(lo.V)//2+nr*8*6:, 2]) > 0 else lo.F[:, ::-1]; return m, weld(lo, 2e-3)
def datemaki():
    both = [dm(k) for k in range(5)]; vs = [b[0] for b in both]; pl = []; r = np.random.default_rng(2)
    for i in range(5):
        M = T(-3.62+i*1.80, r.normal()*.08, 0)@R('z', r.normal()*2.5)@R('y', 44+r.normal()*2)@R('z', r.random()*360)@T(0, 0, -.8); z = vs[i].xf(M).V[:, 2].min(); pl.append((i, T(0, 0, -z+.02)@M))
    return finish_dish('datemaki', vs, pl, 0, 2048, lows=[b[1] for b in both])

def km(k):
    """one slice of fish cake; even k = red skin"""
    red = k % 2 == 0; r = np.random.default_rng(80+k); W = 2.50; Ht = 3.15+.05*r.random(); D = 1.10+.10*r.random(); wob = r.normal(size=3)*.03
    def outline(P2):
        x, y = P2[:, 0], P2[:, 1]+.02*np.sin(P2[:, 0]*2+k); n = 2.25; q = (np.abs(x/W)**n+np.abs(np.clip(y+.35, 0, None)/(Ht+.35))**n)**(1/n)-1; return smax(q*W*.92, -y, .20)
    def f(P):
        o = outline(P[:, [0, 2]]); d = np.abs(P[:, 1]+wob[0]*P[:, 0]*.5+wob[1]*P[:, 2]*.4)-D/2; e = .065; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
    m = sdf_mesh(f, (-2.75, -.95, -.2), (2.75, .95, 3.45), .024); P = m.V.copy(); o = outline(P[:, [0, 2]]); face = np.abs(m.normals()[:, 1]) > .7
    por = smooth(.15, .05, worley(P, .20, 1, 3+k)[0][:, 0])*smooth(.05, .4, fbm(P, 1.6, 2, seed=k)); cut = np.sin(P[:, 2]*7+1.2*P[:, 0]+3*fbm(P, .5, 2, seed=k))*.0045
    th = .30+.05*fbm(np.c_[P[:, 0], 0*o, P[:, 2]], 1.6, 3, seed=k); sk = smooth(-th-.035, -th+.03, o)*smooth(.12, .5, P[:, 2]+.35*(np.abs(P[:, 0])/W)**2)
    m.displace(np.where(face, -.025*por+cut+.010*fbm(P, 1.6, 3, seed=k), .012*fbm(P*[1, 2, 1], 1.6, 3, seed=k))-.012*np.exp(-((o+th)/.03)**2)*face*red)
    w = mix(srgb('#fdf8ee'), srgb('#f3e9da'), np.clip(.45+.9*fbm(P, .9, 4, seed=k), 0, 1))
    if red: s = mix(srgb('#f2627f'), srgb('#e03a5e'), np.clip(.45+.8*fbm(P, 1.2, 3, seed=k)+.35*smooth(-.12, .0, o), 0, 1)); s = mix(s, srgb('#f7a9b6'), .55*smooth(-th+.10, -th, o)); c = mix(w, s, sk)
    else: c = mix(w, srgb('#fffdf7'), sk)
    c = mix(c, srgb('#e6cfa4'), .55*smooth(.10, .0, P[:, 2])); m.C = c; m.R = np.clip(.30+.07*fbm(P, 2, 3)-.08*sk*(~face), .16, .5); return m
def kamaboko():
    vs = [km(k) for k in range(4)]; pl = []; r = np.random.default_rng(4)
    for col in range(2):
        for i in range(4):
            k = ((i+col) % 2)+2*((i//2+col) % 2); pl.append((k, T(-2.53+col*5.06+r.normal()*.03, 1.95-i*1.28, 0)@R('z', r.normal()*1.5)@R('x', -50+r.normal()*2)))
    out = []
    for k, M in pl: out.append((k, T(0, 0, .02-vs[k].xf(M).V[:, 2].min())@M))
    return finish_dish('kamaboko', vs, out, [1500]*4, 2048, maxlen=.40)

def nut(k):
    m = D1.chestnut(k); r = np.random.default_rng(k); P = m.V.copy(); m.V = m.V*[1.04, 1.04, 1.12]
    c = mix(srgb('#e98f08'), srgb('#ffc02c'), np.clip(.5+.8*fbm(P, 1.1, 4, seed=k), 0, 1)); c = mix(c, srgb('#c4730a'), .35*smooth(.72, .97, ridged(P*[1.5, 1.5, 4], 1.4, 4, seed=k))); c = mix(c, srgb('#ffdd78'), .5*smooth(.05, .5, fbm(P, .8, 3, seed=k+8))); m.C = c; m.R = np.clip(.15+.06*fbm(P, 3, 3), .07, .35); return m
def kinton():
    nuts = [nut(k) for k in range(4)]; hx, hy = 2.80, 2.70; r = np.random.default_rng(3)
    pos = [(0, T(-1.45, 1.25, 3.60)@R('z', 20)@R('x', 12)@R('y', -10)), (1, T(1.30, 1.35, 3.55)@R('z', 130)@R('x', 14)@R('y', 8)), (2, T(-1.40, -1.20, 3.62)@R('z', 250)@R('x', -10)), (3, T(1.35, -1.25, 3.60)@R('z', 40)@R('x', -14)@R('y', 6)), (1, T(.0, .05, 4.35)@R('z', 75)@R('x', -5)@R('y', 7))]
    tr = [cKDTree(nuts[i].V[::5]@M[:3, :3].T+M[:3, 3]) for i, M in pos]
    def f(P):
        a = np.arctan2(P[:, 1], P[:, 0]); lim = rrect(a, hx, hy, .8); q = np.hypot(P[:, 0], P[:, 1]); top = 3.55-.05*q+.15*fbm(P*[1, 1, .3], .8, 4)+.10*ridged(P*[1, .5, .4], .9, 3)-.05; d = (P[:, 2]-top)*.8; d = smax(d, (q-lim)*.8, .25); d = np.maximum(d, 2.2-P[:, 2])
        for t in tr:   # paste creeps up the sides of each nut
            dn = t.query(P, workers=-1)[0]; d = smin(d, np.maximum(dn-.13, P[:, 2]-3.78-.18*fbm(P, 1.1, 3)), .26)
        return d
    m = sdf_mesh(f, (-3.1, -3.1, 2.1), (3.1, 3.1, 4.9), .042); P = m.V.copy(); fib = ridged(P*[1, .6, 1], 2.6, 4); gr = worley(P, .16, 1, 2)[0][:, 0]; m.displace(.035*fbm(P, 3.2, 4)-.02*smooth(.6, .95, fib)+.018*smooth(.5, .1, gr))
    c = mix(srgb('#efa205'), srgb('#ffcf3a'), np.clip(.5+1.0*fbm(P, 1.4, 4), 0, 1)); c = mix(c, srgb('#d88906'), .5*smooth(.6, .95, fib)); m.C = c; m.R = np.clip(.27+.16*fbm(P, 2.6, 4), .10, .55)
    return finish_dish('kinton', nuts+[m], pos+[(4, np.eye(4))], [1400]*4+[7000], 2048, extras=[('goldcup', goldcup(3.02, 2.92, 3.9, 3))])

def kazunoko():
    vs = []
    for k in range(5):
        r = np.random.default_rng(30+k); L = 6.9+.9*r.random(); n = 620; nv = 460; sg = 1 if k % 2 else -1; b = .25+.35*r.random(); C = spline([(-L/2, 0, 0), (-L*.25, b*.7*sg, .08), (0, b*sg, .1), (L*.28, b*.6*sg, .02), (L/2, -.2*sg, .0)], n); u = np.linspace(0, 1, n)
        w = np.clip(np.sin(np.pi*np.clip(u**(.72+.2*r.random())*.96+.02, 0, 1)), 0, 1)**.40*(1.0-.46*u**1.3)*(1+.07*np.sin(u*(7+3*r.random())+k*2)); w[:7] *= np.linspace(.2, 1, 7)**.5; w[-9:] *= np.linspace(1, .15, 9)**.5
        m = tube(C, .62*w, 1.52*w, nv, 2.25); P = m.V.copy(); an, un = m.v, m.u; cr = np.exp(-((np.angle(np.exp(1j*(an-np.pi*.42-.35*np.sin(un*4+k)))))/.13)**2); cr2 = np.exp(-((np.angle(np.exp(1j*(an+np.pi*.40+.3*np.sin(un*5+k*2)))))/.10)**2)*.5; env = smooth(.03, .15, un)*smooth(.98, .8, un)
        d, idx = worley(P+.02*fbm(P, 5, 2)[:, None], .112, 2, k); egg = np.clip(1-d[:, 0]*1.3, 0, 1)**.55; low_ = fbm(P*[.45, 1.4, 1.4], 1.0, 4, seed=k); lon = ridged(P*[.18, 1, 1], 1.5, 3, seed=k)
        m.displace(-(.15*cr+.09*cr2)*env+.045*low_-.035*smooth(.6, .95, lon)*env+.027*egg+.006*fbm(P, 5, 3)); tone = np.random.default_rng(3).random(100000)[idx[:, 0] % 100000]
        c = mix(srgb('#d5841c'), srgb('#f6bf5c'), np.clip(.42+.55*low_+.40*egg, 0, 1)); c = mix(c, srgb('#ffe0a0'), .38*smooth(.05, .5, fbm(P*[.4, 1, 1], 1.8, 3, seed=k+5))); c = c*(.90+.18*tone)[:, None]; c = mix(c, srgb('#c87a10'), .5*(cr+cr2)*env); m.C = c; m.R = np.clip(.21-.07*egg+.09*fbm(P, 3, 3), .08, .45); vs.append(m)
    pl = [(0, T(-.6, 1.75, .66)@R('z', 24)@R('x', 24)), (1, T(.95, 1.35, 1.05)@R('z', 192)@R('x', -22)), (2, T(-.75, -.20, 1.10)@R('z', 17)@R('x', 24)), (3, T(.75, -1.15, 1.08)@R('z', 203)@R('x', -24)), (4, T(-.35, -2.30, .92)@R('z', 14)@R('x', 20))]
    r = np.random.default_rng(2); ms = []
    for i in range(46):
        L = .7+r.random()*.9; W = .25+r.random()*.34; rad = .3+r.random()*.6; tw = r.normal()*.8
        def fl(u, v):
            a_ = (u-.5)*L/rad; w = (v-.5)*W*(1-.55*np.abs(2*u-1)**2.2)*(1+.25*np.sin(u*9+i)); z = rad*(np.cos(a_)-1); return np.stack([rad*np.sin(a_), w*np.cos(tw*(u-.5)), z+w*np.sin(tw*(u-.5))+.03*np.sin(v*7+u*8+i)], 1)
        g = surf(fl, 20, 8); t = r.random(); g.C = mix(srgb('#b5724c'), srgb('#eec9aa'), np.clip(t+.7*fbm(g.V+i, 5, 2), 0, 1)); g.R[:] = .55; a = r.random()*6.28; q = r.random()**.6; ms.append(g.xf(T(q*1.5*math.cos(a)+.2, q*1.0*math.sin(a)-.1, 2.25+.34*(1-q)*r.random()-.22*q*q)@R('z', r.random()*360)@R('x', r.normal()*32)@R('y', r.normal()*24)))
    return finish_dish('kazunoko', vs, pl, [2600]*5, 2048, extras=[('flake', join(ms))])

def konbumaki():
    src = open(D1.__file__).read(); body = src[src.index('def konbumaki'):src.index("if __name__")]
    body = body.replace('L = 4.6', 'L = 5.9').replace('Rr = 1.18', 'Rr = 1.22').replace('range(2)', 'range(3)')
    a = body.index('    lay = lambda'); body = body[:a]+"""    pl = []
    for i, (x, rz, roll) in enumerate([(-2.52, 3, -20), (.02, -3, 12), (2.55, 2, -4)]): pl.append((i, T(x, [.05, -.15, .1][i], 0)@R('z', rz)@R('x', -20)@R('y', roll)@R('x', 90)))
    pl = [(i, T(0, 0, .02-vt[i].xf(M).V[:, 2].min())@M) for i, M in pl]
    return finish_dish('konbumaki', vt, pl, [6500]*3, 2048, cage=.06)
"""
    body = body.replace("srgb('#20230f'), srgb('#0f1209')", "srgb('#33361a'), srgb('#13170b')").replace("srgb('#4a4418'), .35", "srgb('#5b5520'), .45"); ns = dict(D1.__dict__); exec(body, ns); return ns['konbumaki']()
if __name__ == '__main__':
    import time
    for n in sys.argv[1:]:
        t = time.time(); globals()[n](); print(n, 'took %.0fs' % (time.time()-t), flush=True)
