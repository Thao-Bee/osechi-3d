"""leaves, sprigs, berries, pods, roots and small fruit that dress the boxes"""
from look import *
def thick(V, nu, nv, t):
    """closed thin body around a grid of middle points; the rim is rounded"""
    F = grid_faces(nu, nv); m = Mesh(V, F); N = m.normals(); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); e = np.minimum.reduce([u*(nu-1), (1-u)*(nu-1), v*(nv-1), (1-v)*(nv-1)]).ravel(); h = (t*.5*np.sqrt(np.clip(1-(1-np.clip(e/2, 0, 1))**2, 0, 1)))[:, None]+.0015
    n = nu*nv; A = V+N*h; B = V-N*h; idx = np.arange(n).reshape(nu, nv); rim = np.r_[idx[:, 0], idx[-1, 1:], idx[::-1, -1][1:], idx[0, ::-1][1:-1]]; j = np.roll(rim, -1); S = np.r_[np.stack([rim, j, j+n], 1), np.stack([rim, j+n, rim+n], 1)]
    w = Mesh(np.r_[A, B], np.r_[F, F[:, ::-1]+n, S]); ed = F[0]
    if not closed(w): w.F = np.r_[F, F[:, ::-1]+n, S[:, ::-1]]
    return outward(w)
def blade(kind, seed, L):
    """flat outline as a grid: x along the leaf, y across, plus its colour and fine relief"""
    r = np.random.default_rng(seed); nu, nv = {'shiso': (300, 180), 'nanten': (110, 48), 'haran': (420, 150)}[kind]; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); u, v = u.ravel(), v.ravel(); av = np.abs(v)
    if kind == 'shiso': w = L*.40*np.sin(np.pi*u**.78)**.72*(1-.05*r.random()); ser = 1-.085*(1-np.abs(((u*17+.15*av) % 1)*2-1))*smooth(.02, .1, u)
    elif kind == 'nanten': w = L*.155*np.sin(np.pi*np.clip(u, 0, 1)**.80)**.85; ser = 1
    else: w = L*.17*np.sin(np.pi*np.clip(u*.96+.02, 0, 1)**.9)**.55; ser = 1+.012*np.sin(u*40+seed)
    w = np.maximum(w, .012); x = (u-.5)*L+(.16*w*av if kind == 'shiso' else 0); y = v*w*ser+.05*L*np.sin(u*2.2+seed)*u*.5; P = np.c_[x, y, 0*x]
    if kind == 'haran': rib = np.abs(((v*13) % 1)-.5)*2; side = smooth(.75, 1., rib); mid = np.exp(-(v/.035)**2); net = 0*u; rel = -.010*side+.03*mid
    else:
        nr = 8 if kind == 'shiso' else 6; q = (u-av*(.20 if kind == 'shiso' else .12))*nr; d = np.abs(q-np.round(q))/nr*L; side = np.exp(-(d/(.030*(1.2-av*.7)))**2)*smooth(1., .9, av)*(av > .02)*smooth(0, .1, u); mid = np.exp(-(y/(.045*(1.25-u)))**2); fw = worley(P, .13 if kind == 'shiso' else .09, 2, seed)[0]; net = smooth(.05, .0, fw[:, 1]-fw[:, 0]); rel = -.034*side-.045*mid-.007*net+(.030*np.sqrt(np.clip(1-side, 0, 1))*fbm(P, 1.6, 3, seed=seed) if kind == 'shiso' else 0)
    lo, hi = {'shiso': ('#31491f', '#5a7436'), 'nanten': ('#2c4420', '#4f6b33'), 'haran': ('#23441f', '#3d6a30')}[kind]; c = mix(srgb(lo), srgb(hi), np.clip(.5+.9*fbm(P, .9 if kind != 'haran' else .5, 4, seed=seed+1), 0, 1)); c = mix(c, srgb('#86965a'), .40*side*(kind != 'haran')+.55*mid); c = mix(c, srgb(lo)*.75, .30*net+(.35*side if kind == 'haran' else 0))
    if kind == 'nanten': c = mix(c, srgb('#7d3524'), .75*smooth(.62, 1.0, u+.25*fbm(P, 1.5, 3, seed=seed+5))*(r.random() < .6))
    c = mix(c, srgb('#7b6a35'), .30*smooth(.93, 1, av+.03*fbm(P, 3, 2))); c = c*(1+.10*fbm(P, 7, 3, seed=seed))[:, None]
    R_ = np.clip({'shiso': .58, 'nanten': .36, 'haran': .33}[kind]+.12*fbm(P, 2, 3, seed=seed+3), .2, .8); return P, nu, nv, c, R_, rel
def leaf(kind, seed, L, z=None, t=.03, curl=.0):
    """z: height of every point; fine relief follows the normals"""
    P, nu, nv, c, r_, rel = blade(kind, seed, L); V = P.copy(); V[:, 2] = curl*np.abs(P[:, 1])**1.6 if z is None else z; N = Mesh(V, grid_faces(nu, nv)).normals(); m = thick(V+N*rel[:, None], nu, nv, t); n = len(c); under = mix(c*.95, srgb('#7f8f63'), .5); s = 1 if m.normals()[:n][:, 2].mean() > 0 else 0; m.C = np.r_[c, under] if s else np.r_[under, c]; m.R = np.r_[r_, np.clip(r_+.2, 0, .9)]; return m
def berry(seed, rad=.36):
    s = ball(70, 110); P = s.V.copy(); s.V = P*rad*[1, 1, .95]; s.displace(.010*fbm(P, 1.2, 3, seed=seed)-.035*np.exp(-((1-P[:, 2])/.012)**2)); s.C = mix(srgb('#b8240f'), srgb('#d1431c'), np.clip(.5+fbm(P, 1.1, 3, seed=seed), 0, 1)); s.C = mix(s.C, srgb('#3a1a0c'), np.exp(-((1-P[:, 2])/.010)**2)); s.R = np.clip(.22+.10*fbm(P, 2, 3, seed=seed), .14, .5); return s
def pod(seed, L=5.6):
    """snow pea, blanched: flat pod with the peas showing through, pointed calyx end"""
    r = np.random.default_rng(seed); nu, nv = 620, 170; s = ball(nu, nv); P = s.V; t = np.arccos(np.clip(P[:, 2], -1, 1))/np.pi; ph = np.arctan2(P[:, 1], P[:, 0]); x = (t-.5)*L; W = .66*np.sin(np.pi*np.clip(t, 0, 1)**.92)**.42; c, q = np.cos(ph), np.sin(ph); peas = sum(np.exp(-((x-(i-2.5)*.72*(L/5.6)-.08*r.normal())/.24)**2) for i in range(6)); th = .085+.085*peas*np.exp(-(c/.55)**2)
    y = np.sign(c)*np.abs(c)**.95*W; z = np.sign(q)*np.abs(q)**.75*th*np.minimum(W/.3, 1); bow = .16*(x/(L/2))**2*(1 if r.random() < .5 else -1); y = y+bow; m = outward(Mesh(np.stack([x, y, z], 1), s.F)); V = m.V.copy(); seam = np.exp(-((np.abs(c)-1)/.03)**2); vn = ridged(np.c_[V[:, 0]*.5+V[:, 1]*.6, V[:, 1]*2.6, V[:, 2]], 1.6, 3, seed=seed); m.displace(.012*seam-.007*smooth(.6, .95, vn)+.010*fbm(V, 2, 3, seed=seed))
    k = mix(srgb('#4e7a2a'), srgb('#7a9f45'), np.clip(.5+.8*fbm(V, 1.0, 4, seed=seed)+.25*peas-.1, 0, 1)); k = mix(k, srgb('#a5b86d'), .35*seam+.25*smooth(.6, .95, vn)); k = mix(k, srgb('#8d8a4a'), .7*smooth(.985, 1, t)+.6*smooth(.02, .0, t)); m.C = k*(1+.08*fbm(V, 8, 3, seed=seed))[:, None]; m.R = np.clip(.38+.14*fbm(V, 2, 3, seed=seed+4), .24, .65)
    st = tube(spline([(-L/2+.05, bow[0]*0+.16*(1 if bow.max() > 0 else -1), 0), (-L/2-.22, .13*(1 if bow.max() > 0 else -1), .02), (-L/2-.42, .03, .05)], 30), np.linspace(.10, .055, 30), nv=20); st.C = mix(srgb('#6f8c3a'), srgb('#93a55a'), st.u); st.R[:] = .5; return join([m, outward(st)])
def root(seed, L=3.8, rad=.50):
    """simmered burdock cut on the slant"""
    r = np.random.default_rng(seed); sl = .9+.2*r.random(); w = r.normal(size=4)
    def f(P):
        x, y, z = P.T; q = np.hypot(y-.06*np.sin(x*1.1+w[0]), z-.05*np.sin(x*.9+w[1])); a = np.arctan2(z, y); o = q-rad*(1+.04*np.cos(2*a+w[2])+.03*np.sin(x*1.7+w[3])); d = np.maximum((x-sl*y-L/2)*.74, (-x+sl*y-L/2)*.74); return smax(o, d, .06)
    e = L/2+.75; m = sdf_mesh(f, (-e, -.75, -.75), (e, .75, .75), .014); P = m.V.copy(); n = m.normals(); end = smooth(.45, .62, np.abs(n[:, 0])); q = np.hypot(P[:, 1], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 1]); wr = ridged(P*[.5, 2.6, 2.6], 1.2, 4, seed=seed); cr = ridged(P*[3.2, .8, .8], 1.1, 3, seed=seed+3); m.displace((1-end)*(-.020*smooth(.6, .95, wr)-.024*smooth(.72, .97, cr)+.02*fbm(P, 2, 3, seed=seed))+end*.010*fbm(P*[.3, 3, 3], 2, 4, seed=seed))
    bark = mix(srgb('#4b3422'), srgb('#7a5a3a'), np.clip(.5+fbm(P*[.6, 2, 2], 1.6, 4, seed=seed), 0, 1)); bark = mix(bark, srgb('#2f1e12'), .5*smooth(.72, .97, cr)+.3*smooth(.6, .95, wr)); fl = mix(srgb('#a98a60'), srgb('#c7ab7f'), np.clip(.5+fbm(P*[.5, 3, 3], 1.5, 4, seed=seed), 0, 1)); fl = mix(fl, srgb('#7f5f3a'), .6*np.exp(-((q-rad*.62)/.035)**2)+.35*smooth(.6, .95, ridged(np.c_[np.cos(a)*5, np.sin(a)*5, q*1.], 1.5, 3, seed=seed))); m.C = mix(bark, fl, end)*(1+.12*fbm(P, 8, 3, seed=seed))[:, None]; m.R = np.clip(.36+.18*fbm(P, 2, 3, seed=seed+2)+.1*end, .2, .7); return m
def kumquat(seed, rad=1.0):
    """candied kumquat with its scored skin"""
    s = ball(330, 480); P = s.V.copy(); r = np.random.default_rng(seed); s.V = P*rad*[.96, .96, 1.14]; a = np.arctan2(P[:, 1], P[:, 0]); pore = smooth(.42, .10, worley(P, .10, 1, seed)[0][:, 0]); cut = np.zeros(len(P))
    for j in range(7): d = np.angle(np.exp(1j*(a-j*2*np.pi/7-.05*r.normal())))*np.hypot(P[:, 0], P[:, 1]); cut = np.maximum(cut, np.exp(-(d/.035)**2)*smooth(.72, .5, np.abs(P[:, 2])))
    sag = fbm(P, .9, 3, seed=seed); m = outward(s); m.displace(-.022*pore*(1-cut)-.09*cut+.09*sag+.016*fbm(P, 4, 3, seed=seed)-.12*np.exp(-((1-P[:, 2])/.010)**2)); c = mix(srgb('#cf6a10'), srgb('#e48f24'), np.clip(.5+.9*fbm(P, 1.1, 4, seed=seed), 0, 1)); c = mix(c, srgb('#b8560c'), .35*pore); c = mix(c, srgb('#e9b45c'), .5*cut); c = mix(c, srgb('#5b4a22'), np.exp(-((1-P[:, 2])/.008)**2)); m.C = c*(1+.07*fbm(P, 9, 3, seed=seed))[:, None]; m.R = np.clip(.30+.16*fbm(P, 1.7, 3, seed=seed+2), .16, .6); return m
S = dict(shiso=(.15, (.6, 1, .25), .06), nanten=(.10, (.6, 1, .25), .05), haran=(.10, (.6, 1, .25), .05), berry=(.25, (1, .25, .1), .12), pod=(.35, (.65, 1, .3), .14), root=(.15, (1, .7, .45), .12), kumquat=(.4, (1, .5, .12), .22))
if __name__ == '__main__':
    P = [(leaf('shiso', 1, 5.2, curl=.05).xf(T(-3.2, 1.6, .3)@R('z', 30)), S['shiso'], .5), (leaf('haran', 2, 10, curl=.03).xf(T(0, -3.6, .3)), S['haran'], .5), (pod(1).xf(T(3.2, 1.8, .4)@R('z', 20)), S['pod'], .5), (pod(2).xf(T(3.0, 3.4, .4)@R('z', 15)), S['pod'], .5), (root(1).xf(T(3.4, -.6, .5)@R('z', 20)), S['root'], .5), (kumquat(1).xf(T(-.2, .8, 1.0)@R('x', 70)@R('y', 30)), S['kumquat'], .5), (berry(1).xf(T(.4, -1.2, .36)), S['berry'], .5), (berry(2).xf(T(-.4, -1.5, .36)@R('x', 60)), S['berry'], .5)]+[(leaf('nanten', 10+i, 2.4, curl=.1).xf(T(-3.5+i*1.0, -1.2, .3)@R('z', 60+i*15)), S['nanten'], .5) for i in range(4)]
    for i, (m, _, _) in enumerate(P): closed(m, f'green{i}')
    render(P, 'greens.jpg', ((5, 55), (60, 25)), 800, 40, rig=True, ex=.6, floor=(.05, .048, .045), zoom=1.1)
