from look import *
SSS = (.08, (1, .6, .3), .12); N = 3; TRIS = 16000
def piece(k):
    """kelp rolled round herring, tied with a gourd strip; lies along y"""
    r = np.random.default_rng(1100+k); L = 5.0+.5*r.random(); Rr = 1.16+.05*r.random(); w = r.normal(size=6); sg = 1 if k % 2 else -1
    def Rad(a, z): return Rr*(1+.055*np.cos(2*a+w[0])+.03*np.cos(3*a+w[1]*2)+.02*np.sin(z*1.3+w[2]))*(1-.13*np.exp(-((z-.1*w[3])/.50)**2))
    def flap(a): t = np.mod(a*sg-1.1+.05*w[4], 2*np.pi)/(2*np.pi); return t       # the free end of the sheet leaves a step
    def f(P):
        x, z, y = P[:, 0], P[:, 1], P[:, 2]; a = np.arctan2(y, x); q = np.hypot(x, y); o = q-Rad(a, z)-.085*flap(a)+.05; endw = (.10*np.sin(a*2+w[5])+.05*np.sin(q*9+a))*smooth(.1, .6, q); d = np.abs(z)-L/2+endw; e = .05; A = np.maximum(o+e, 0); B = np.maximum(d+e, 0); return np.sqrt(A*A+B*B)+np.minimum(np.maximum(o+e, d+e), 0)-e
    m = sdf_mesh(f, (-1.6, -3.0, -1.6), (1.6, 3.0, 1.6), .017); P = m.V.copy(); x, z, y = P[:, 0], P[:, 1], P[:, 2]; a = np.arctan2(y, x); q = np.hypot(x, y); face = smooth(.5, .8, np.abs(m.normals()[:, 1])); lon = np.stack([np.cos(a)*2.6, np.sin(a)*2.6, z*.32], 1); gr = fbm(P, 9, 4, seed=k)
    pitch = .165; Q = np.c_[x, y, 0*x]; rs = q+.05*fbm(Q, 1.3, 3, seed=k)+.03*np.cos(2*a); ph = (rs-pitch*np.mod(a*sg, 2*np.pi)/(2*np.pi))/pitch; d = np.abs(ph-np.round(ph))*pitch; lay = np.round(ph); core = smooth(.50, .42, rs+.10*np.cos(3*a+k)); gro = np.exp(-(d/.022)**2)*(1-smooth(.60, .50, rs+.10*np.cos(3*a+k))); jag = .10*(np.random.default_rng(3+k).random(64)[lay.astype(int) % 64]-.5)*(1-core)
    wr = ridged(lon, 1.2, 4, seed=k); wr2 = ridged(np.stack([np.cos(a)*7, np.sin(a)*7, z*.9], 1), 1.2, 3, seed=k+4)
    m.displace(face*(-.10*gro+jag*np.exp(-0*d)+core*(.03+.03*fbm(P, 3.5, 4, seed=k))+.006*gr)+(1-face)*(-.022*smooth(.55, .95, wr)-.007*smooth(.6, .95, wr2)+.050*fbm(P*[1, .3, 1], 1.6, 3, seed=k)+.004*gr))
    kb = mix(srgb('#2b2f20'), srgb('#14160f'), np.clip(.5+fbm(P*[1, .3, 1], 1.6, 4, seed=k), 0, 1)); kb = mix(kb, srgb('#46422a'), .50*smooth(.05, .5, fbm(P*[1, .25, 1], 1.4, 4, seed=k+5))); kb = mix(kb, srgb('#0c0d09'), .5*smooth(.55, .95, wr)); cf = mix(srgb('#45452c'), srgb('#14150d'), np.exp(-(d/.045)**2)); fi = mix(srgb('#7d5038'), srgb('#b08a68'), np.clip(.5+1.1*fbm(P*[3, 1, 3], 1.7, 4, seed=k), 0, 1))
    m.C = mix(kb, mix(cf, fi, core), face)*(1+.16*gr)[:, None]; m.R = np.clip(np.where(face > .5, .55, .34)+.18*fbm(P, 1.8, 3, seed=k+8)+.06*gr, .2, .75); ms = [m]
    # gourd strip: band, knot, loose ends
    def kan(g, sd):
        Q = g.V.copy(); g.displace(.022*fbm(Q, 2.4, 4, seed=sd)-.018*smooth(.55, .95, ridged(Q*[1, 2.2, 1], 2.0, 3, seed=sd))); g.C = mix(srgb('#a87c48'), srgb('#c9a470'), np.clip(.5+fbm(Q, 1.6, 4, seed=sd), 0, 1))*(1+.15*fbm(Q, 9, 3, seed=sd))[:, None]; g.C = mix(g.C, srgb('#7a5428'), .4*smooth(.1, .5, fbm(Q, 1.2, 3, seed=sd+2))); g.R = np.clip(.45+.12*fbm(Q, 4, 3), .28, .7); return outward(g)
    def band(u, v):
        A_ = 2*np.pi*u; p = 2*np.pi*v; hw = .30+.05*np.sin(3*A_+w[1]); c, s = np.cos(p), np.sin(p); cs = np.sign(c)*np.abs(c)**.5; ss = np.sign(s)*np.abs(s)**.7; zz = hw*cs+.12*np.sin(A_+w[2])+.1*w[3]; rad = Rad(A_, zz)+.085*flap(A_)-.03+.055*ss+.01; return np.stack([rad*np.cos(A_), zz, rad*np.sin(A_)], 1)
    ms.append(kan(surf(band, 520, 110, True, True), k)); aa = 1.25+.25*w[0]*.3; R0 = Rr*.95+.11; c0 = np.array([math.cos(aa)*R0, .1*w[3], math.sin(aa)*R0]); nn = np.array([math.cos(aa), 0, math.sin(aa)]); tt = np.array([-math.sin(aa), 0, math.cos(aa)]); yy = np.array([0, 1., 0])
    kn = ball(120, 200); q_ = kn.V.copy(); kn.V = c0+nn*.13+np.outer(q_[:, 0]*.33, tt)+np.outer(q_[:, 1]*.27, yy)+np.outer(q_[:, 2]*.20, nn); kn = outward(kn); kn.displace(.06*fbm(q_, 1.6, 3, seed=k)-.05*smooth(.5, .9, ridged(q_, 1.5, 2, seed=k))); ms.append(kan(kn, k+3))
    def on(s, t, h): b = aa+s/R0; p = np.array([math.cos(b), 0, math.sin(b)])*(R0+h); return p+yy*(t+.1*w[3])
    for i, (s1, t1, s2, t2) in enumerate(((.55, .35, 1.15, .75), (-.5, -.35, -1.2, -.70), (.5, -.35, 1.0, -.9), (-.55, .3, -1.05, .85))[:3+(k % 2)]):
        pts = [on(0, 0, .10), on(s1*.6, t1*.6, .26), on(s1, t1, .19), on((s1+s2)/2, (t1+t2)/2, .11), on(s2, t2, .10)]; C = spline(pts, 170); C = C; up = nn; ms.append(kan(tube(C, np.linspace(.050, .030, 170), .19+.05*np.sin(np.linspace(0, 6, 170)+i), 60, 3.2, up=up), k*7+i))
    return join(ms)
