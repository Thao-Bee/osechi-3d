from look import *
from matplotlib.path import Path
OUTL = [[(-3.6, -1.5), (-3.75, .2), (-3.0, 1.45), (-1.2, 2.0), (1.0, 2.05), (2.9, 1.55), (3.7, .5), (3.55, -.9), (2.6, -1.75), (.2, -1.95), (-2.2, -1.95)],
        [(-3.7, -1.2), (-3.5, .8), (-2.2, 1.85), (.2, 2.1), (2.5, 1.75), (3.6, .8), (3.75, -.5), (3.0, -1.6), (1.0, -1.85), (-1.5, -2.0), (-3.1, -1.9)],
        [(-3.5, -1.7), (-3.8, -.2), (-3.3, 1.2), (-1.8, 1.9), (.6, 2.15), (2.6, 1.8), (3.65, .75), (3.7, -.6), (2.9, -1.5), (.8, -1.75), (-1.8, -2.0)],
        [(-3.75, -1.0), (-3.4, 1.0), (-2.0, 1.95), (.4, 2.0), (2.7, 1.5), (3.8, .3), (3.4, -1.1), (2.2, -1.8), (-.3, -2.05), (-2.6, -1.85)]]
def piece(k):
    """a grilled slice of yellowtail: lamellae that lift and part, dark muscle by the skin, browned edges, uneven soy glaze"""
    from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
    r = np.random.default_rng(500+k); c = np.array(OUTL[k % 4], float); c = np.r_[c, c[:1]]; from scipy.interpolate import CubicSpline
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; cs = CubicSpline(d/d[-1], c, bc_type='periodic'); q = cs(np.linspace(0, 1, 400)[:-1])
    g = .02; X, Y = np.meshgrid(np.arange(-4.4, 4.4, g), np.arange(-2.8, 2.8, g), indexing='ij'); ins = Path(q).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape); sd = gaussian_filter((distance_transform_edt(~ins)-distance_transform_edt(ins))*g, 2.)
    sdf = lambda x, y: map_coordinates(sd, [(x+4.4)/g, (y+2.8)/g], order=1, mode='nearest')
    H = .92+.05*r.random(); wx = r.normal(size=4)
    def phase(P):      # muscle segments: nested W curves, about 5 mm apart
        x = P[:, 0]+.42*fbm(P, .55, 3, seed=k)+.16*fbm(P, 2.0, 3, seed=k+1); y = P[:, 1]+.35*fbm(P, .6, 3, seed=k+3); w = .95*np.abs(((y+.35*wx[0]+4.2)/2.3) % 2-1)**1.5+.25*np.sin(y*1.7+wx[1])
        return (x*.92+w+.25*P[:, 2]+.18*np.sin(y*1.1+wx[1]))/(.60+.05*np.sin(x*.7+wx[2]))
    def f(P):
        z = P[:, 2]; o = sdf(P[:, 0]+.05*fbm(P, 1.6, 2, seed=k), P[:, 1]+.05*fbm(P+5, 1.6, 2, seed=k)); top = H*(1+.10*np.sin(P[:, 0]*.55+wx[3]))*(1-.30*smooth(.2, -2.2, P[:, 1]))+.10*fbm(np.c_[P[:, :2], 0*z], .55, 3, seed=k+1); dd = np.maximum(z-top, -z-H*.55*(1-.1*np.cos(P[:, 0])))
        e = .26; a = np.maximum(o+e, 0); b = np.maximum(dd+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, dd+e), 0)-e
    m = sdf_mesh(f, (-4.2, -2.6, -1.1), (4.2, 2.6, 1.6), .013); P = m.V.copy(); N = m.normals(); o = sdf(P[:, 0], P[:, 1]); up = N[:, 2]
    skin = smooth(.25, .65, N[:, 1])*smooth(.9, .5, np.abs(up))*(P[:, 1] > .2)        # the skin runs along the back edge
    ph = phase(P); fr = ph-np.floor(ph); seg = np.random.default_rng(9+k).random(4096)[np.floor(ph).astype(int) % 4096]
    gap_w = np.clip(.18+2.3*fbm(P, .8, 4, seed=k+11), .0, 1.3)*(1-skin); near = np.minimum(fr, 1-fr); crack = np.exp(-(near/(.045+.075*gap_w))**2)*gap_w; saw = (fr**1.6)*(.5+.7*seg)
    cross = ridged(np.c_[ph*.45, P[:, 1]*3.6+.4*fbm(P, 1.4, 2), P[:, 2]*3.6], 1.0, 4, seed=k)            # fine fibre bundles across each flake
    fib = fbm(np.c_[ph*.9, P[:, 1]*8, P[:, 2]*8], 1., 4, seed=k+2); low_ = fbm(P, .55, 3, seed=k+6); dark = np.exp(-(((P[:, 1]-1.05-.18*np.sin(P[:, 0]*.9+k)-.1*low_)/.38)**2))*smooth(3.4, 2.2, np.abs(P[:, 0]))*(1-skin)
    m.displace((1-skin)*(-.060*crack+.024*(saw-.4)-.007*smooth(.72, .97, cross)+.012*fib+.10*low_+.020*fbm(P, 3.2, 4, seed=k+60)+.003*fbm(np.c_[ph*2, P[:, 1]*22, P[:, 2]*22], 1., 3, seed=k))+skin*(.030*ridged(P*[1.2, 1, 1.5], 1.3, 3, seed=k)-.02+.05*fbm(P, .8, 3)))
    # colour: cooked flesh, browned where it touched the pan, almost black on the rims
    br = smooth(-.04, .46, fbm(P, .85, 5, seed=k+20)*1.2+.45*smooth(-.6, -.02, o)+.10*saw+.10*fib-.02); ch = smooth(.28, .70, fbm(P, 1.7, 5, seed=k+30)*1.0+.75*smooth(-.22, .06, o)+.10*low_)
    c0 = mix(srgb('#9c6231'), srgb('#c4925a'), np.clip(.5+.9*low_+.15*fib, 0, 1)); c0 = mix(c0, srgb('#7c4418'), .70*br); c0 = mix(c0, srgb('#4a2510'), .55*smooth(.35, .9, br)*smooth(-.1, .4, fbm(P, 2.6, 3, seed=k+8)))
    c0 = mix(c0, srgb('#42201a'), .88*dark); c0 = mix(c0, srgb('#2a150c'), .70*ch); c0 = mix(c0, srgb('#d9b27a'), np.clip(.45*crack*(1-.6*br)*smooth(.2, .9, gap_w), 0, .5)); c0 = c0*(1-.07*smooth(.72, .97, cross))[:, None]*(1+.13*fib+.10*fbm(np.c_[ph*1.5, P[:, 1]*20, P[:, 2]*20], 1., 3, seed=k+4))[:, None]*(.92+.16*seg)[:, None]
    sk = mix(srgb('#2b2f31'), srgb('#4a4f4e'), np.clip(.45+.5*fbm(P*[.5, 2, 2], .9, 3, seed=k+40), 0, 1)); sk = mix(sk, srgb('#8d8468'), .75*smooth(.25, -.35, P[:, 2]+.10*fbm(P, 1., 3, seed=k))*smooth(.0, 2.4, P[:, 0]+.5*fbm(P, .8, 3, seed=k))); sk = mix(sk, srgb('#2a170d'), .45*smooth(.0, .5, fbm(P, .8, 3, seed=k+41))); m.C = mix(c0, sk, skin)
    hol = -(.10*low_+.024*(saw-.4)-.060*crack)/.05; pool = smooth(-.55, .55, fbm(P, .9, 4, seed=k+50)*1.2+.55*hol+.25*(up > .5)); gl = mix(np.ones(3)[None]*1., np.array([.62, .42, .24]), .75*pool*(1-.5*skin)+.12)      # soy glaze: clear brown syrup, darker where it stands deeper
    m.C = m.C*gl; m.R = np.clip(.40-.26*pool+.05*fbm(P, 6, 2)+.08*ch*(1-pool), .11, .6); return m
N = 4; TRIS = 12000; SSS = (.30, (1, .40, .16), .16)
if __name__ == '__main__':
    n = 2; ms = [piece(k) for k in range(n)]; [closed(m, k) for k, m in enumerate(ms)]; pl = [T(0, 1.5, .9)@R('x', 24)@R('z', 3), T(.2, -1.1, .9)@R('x', 26)@R('z', -4)]
    render([(m.xf(M), SSS, .5) for m, M in zip(ms, pl)], 'bu.jpg', ((10, 52), (70, 25), (175, 35)), 520, 40)
