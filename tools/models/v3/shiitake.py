from look import *
def piece(k):
    """a simmered shiitake cap: inrolled rim, gills below, six-pointed star cut into the top"""
    r = np.random.default_rng(700+k); Rm = 2.62*(1+.06*r.normal()); Ht = 1.42*(1+.06*r.normal()); ph0 = r.random()*3; w = r.normal(size=6)
    def rim(a): return Rm*(1+.035*np.cos(2*a+w[0]*3)+.022*np.cos(3*a+w[1]*3)+.012*np.cos(5*a+w[2]*3))
    cuts = [ph0+j*np.pi/3+.05*r.normal() for j in range(3)]; cof = r.normal(size=(3,))*.06; len_ = [.74+.10*r.random() for _ in range(3)]; wid = [.17+.05*r.random() for _ in range(3)]
    def top(q, a): return Ht*(1-np.clip(q, 0, 1.3)**2.5*.80)-.10*np.exp(-(q/.30)**2)*(.5+.5*w[3]*.5)
    def f(P):
        x, y, z = P.T; a = np.arctan2(y, x); q = np.hypot(x, y); R_ = rim(a); u = q/R_; wav = .07*np.sin(a*3+w[4]*3)+.05*np.sin(a*5+w[5]*3)
        zt = top(u, a)+wav*u**3; out_ = (q-R_)*.92; under = .10+.24*smooth(1., .55, u)+wav*u**3        # hollow below
        d = smax(z-zt, out_, .42); hol = smax(-(z-under), -(R_*.86-q)*1., .22); d = smax(d, -(-smax(-(under-z), -(R_*.84-q), .2))*-1, .1) if False else d
        inner = smax(z-under, q-R_*.80, .22); d = smax(d, -inner, .12); d = smax(d, -(z+.12+.1*wav), .10)
        d = smin(d, smax(np.hypot(x-.05, y)-.52, np.maximum(z-.5, -.02-z), .12), .16)      # cut stem
        for j, c in enumerate(cuts):          # V-shaped cuts
            s = x*np.cos(c)+y*np.sin(c); t = -x*np.sin(c)+y*np.cos(c)-cof[j]; L = R_*len_[j]; hw = wid[j]*np.clip(1-(np.abs(s)/L)**2.4, 0, 1)**.75; dep = .30*np.clip(1-(np.abs(s)/L)**2.4, 0, 1)**.6; v = (np.abs(t)-hw)*.56+(zt-z)*.80; v = np.maximum(v, z-zt-1); d = smax(d, -np.where((hw > .02)&(z > zt-.62), v, 9), .09)
        return d
    m = sdf_mesh(f, (-3.2, -3.2, -.5), (3.2, 3.2, 1.9), .012); P = m.V.copy(); N = m.normals(); a = np.arctan2(P[:, 1], P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]); u = q/rim(a)
    cut = np.zeros(len(P)); edge = np.zeros(len(P)); zt = top(u, a)
    for j, c in enumerate(cuts):
        s = P[:, 0]*np.cos(c)+P[:, 1]*np.sin(c); t = -P[:, 0]*np.sin(c)+P[:, 1]*np.cos(c)-cof[j]; L = rim(a)*len_[j]; hw = wid[j]*np.clip(1-(np.abs(s)/L)**2.4, 0, 1)**.75; dd = np.abs(t)-hw+.03*fbm(P, 5, 2); on = (hw > .02)&(P[:, 2] > .45); cut = np.maximum(cut, smooth(.03, -.03, dd)*on*(P[:, 2] > zt-.55)*(N[:, 2] > -.1)); edge = np.maximum(edge, np.exp(-((dd-.03)/.05)**2)*on)
    cap = smooth(-.25, .15, N[:, 2]+.6*smooth(.75, .95, u)*(P[:, 2] > .0)+.0)*(1-cut)*np.where((u < .84)&(P[:, 2] < zt-.42), 0, 1); un = (1-cap)*(1-cut)
    rad = ridged(np.stack([np.cos(a)*5, np.sin(a)*5, q*.35], 1), 1.5, 4, seed=k); wr = ridged(P*[1, 1, .8]+.2*fbm(P, 1, 2)[:, None], .95, 4, seed=k+2); fine = fbm(P, 9, 3, seed=k); gill = np.abs(((a*78/np.pi+1.5*fbm(P, .8, 2)) % 2)-1)
    m.displace(cap*(-.018*smooth(.72, .98, wr)+.007*fine-.012*smooth(.70, .98, rad)*smooth(.25, .8, u)+.075*fbm(P, .75, 2, seed=k)+.022*fbm(P, 2.2, 3, seed=k+4)+.006*fbm(np.c_[np.cos(a)*22, np.sin(a)*22, q*2.2], 1.3, 3, seed=k)+.004*fbm(P, 24, 2))+cut*(.012*fbm(P, 5, 4, seed=k)+.008*fbm(P, 14, 2))+un*(u < .82)*(-.085*smooth(.25, .95, gill)))
    low_ = fbm(P, .8, 4, seed=k+5); c0 = mix(srgb('#594431'), srgb('#3b2a1e'), np.clip(.5+1.0*low_, 0, 1)); c0 = mix(c0, srgb('#77603f'), .45*smooth(.0, .5, fbm(P, 1.7, 4, seed=k+9))+.25*smooth(.5, .2, u)); c0 = mix(c0, srgb('#2b190f'), .45*smooth(.72, .98, wr)+.35*smooth(.78, .98, rad)*smooth(.3, .8, u)); c0 = mix(c0, srgb('#806a4a'), .30*smooth(.2, .6, fine))
    st = np.clip(.45+1.1*fbm(P, 1.4, 4, seed=k+13)+.3*fbm(P, 5, 3, seed=k+14), 0, 1); fl = mix(srgb('#b8905c'), srgb('#7d5530'), st); fl = mix(fl, srgb('#4d2f18'), .80*edge); fl = mix(fl, srgb('#5a381d'), .55*smooth(.08, .26, zt-P[:, 2])+.35*smooth(.45, .8, u)); c0 = c0*(1+.22*fbm(np.c_[np.cos(a)*22, np.sin(a)*22, q*2.2], 1.3, 3, seed=k)+.12*fbm(P, 22, 2, seed=k))[:, None]; fl = fl*(1+.16*fbm(P*[1, 1, 3], 16, 3, seed=k))[:, None]; c1 = mix(srgb('#a08660'), srgb('#5a4229'), smooth(.2, .9, gill)); c1 = mix(c1, srgb('#86694a'), .5)
    m.C = mix(mix(c1, c0, cap), fl, cut); m.C = mix(m.C, srgb('#38220f'), .30*edge*cap); m.R = np.clip(cap*(.33+.22*fbm(P, 1.6, 4, seed=k+17)+.12*fine)+cut*(.36+.1*fine)+un*.55, .17, .75); return m
N = 5; TRIS = 12000; SSS = (.22, (1, .6, .35), .14)
if __name__ == '__main__':
    ms = [piece(k) for k in range(2)]; [closed(m, k) for k, m in enumerate(ms)]; pl = [T(-1.5, .9, .15)@R('x', 6), T(1.6, -1.2, .75)@R('x', 14)@R('y', -24)]
    ms = [ms[0].xf(pl[0]), ms[1].xf(pl[1])]
    render([(m, SSS, .5) for m in ms], 'sh.jpg', ((10, 52), (70, 18), (175, 40), (40, -30)), 420, 40)
