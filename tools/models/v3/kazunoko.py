from look import *
def piece(k, L=7.2, cut=False):
    """a skein of herring roe: flat curved blade, rows of tiny eggs, a split along one side"""
    r = np.random.default_rng(300+k); nu, nv = 780, 540; L = L*(1+.08*r.normal()); W = 1.22*(1+.08*r.normal()); th = .50*(1+.08*r.normal()); bow = .55+.35*r.random(); sg = 1 if r.random() < .5 else -1; tw = r.normal()*.35
    s = ball(nu, nv); P = s.V; t = np.arccos(np.clip(P[:, 2], -1, 1))/np.pi; ph = np.arctan2(P[:, 1], P[:, 0])     # t runs along the blade
    x = (t-.5)*L; pk = .60+.06*r.random(); env = np.where(t < pk, np.sin(np.clip(t/pk, 0, 1)*np.pi/2)**.62, np.cos(np.clip((t-pk)/(1-pk), 0, 1)*np.pi/2)**.42)
    rag = 1+.07*fbm(np.c_[t*7, 0*t+k, np.cos(ph)*.8], 1, 3)          # uneven outline
    c, q = np.cos(ph), np.sin(ph); y = np.sign(c)*np.abs(c)**.92*W*env*rag; z = np.sign(q)*np.abs(q)**.88*th*env**.75*(1-.30*c)      # thicker on one edge
    z = z+.16*np.sin(c*1.5+.4)*env*sg; a = tw*(t-.5); y, z = y*np.cos(a)-z*np.sin(a), y*np.sin(a)+z*np.cos(a)
    y = y+bow*(4*(t-.5)**2-.4)*sg; z = z+.10*np.sin(t*5+k)
    m = outward(Mesh(np.stack([x, y, z], 1), s.F)); P = m.V.copy(); N = m.normals()
    d = np.abs(np.angle(np.exp(1j*(ph-(.12 if sg > 0 else np.pi-.12)-.22*np.sin(t*6+k)-.20*fbm(np.c_[t*9, 0*t+k, 0*t], 1, 3)))))*W*env; split = np.exp(-(d/(.05+.05*np.abs(fbm(np.c_[t*6, 0*t+k+3, 0*t], 1, 3))))**2)*smooth(-.35, .15, fbm(np.c_[t*5, 0*t+k+8, 0*t], 1, 3))*smooth(.06, .2, t)*smooth(.97, .80, t)    # the split
    d2 = np.abs(np.angle(np.exp(1j*(ph-(1.9+.5*np.sin(t*2.3+k))))))*W*env; vein = np.exp(-(d2/.05)**2)*smooth(.15, .35, t)*smooth(.9, .6, t)*.5
    e, idx = worley(P*[1, 1, 1]+.012*fbm(P, 6, 2)[:, None], .092, 2, k, .55); egg = np.clip(1-(e[:, 0]/.62)**2, 0, 1); gap = smooth(.02, .30, e[:, 1]-e[:, 0]); one = np.random.default_rng(5).random(1 << 20)[idx[:, 0] & ((1 << 20)-1)]
    big = fbm(P*[.5, 1.2, 1.2], 1, 4, seed=k); film = smooth(.12, .42, fbm(P*[.6, 1, 1], .9, 4, seed=k+7))        # thin skin that hides the eggs in places
    m.displace(-.13*split-.045*vein+.050*big+.020*egg*(1-.75*film)*(.7+.6*one)+.006*fbm(P, 7, 2))
    c0 = mix(srgb('#d79a3c'), srgb('#eec06a'), np.clip(.5+.75*big, 0, 1)); c0 = c0*(.86+.24*one*(1-.6*film))[:, None]; c0 = mix(c0, srgb('#b9741f'), (.42*(1-gap)*(1-.7*film)))
    c0 = mix(c0, srgb('#f3d79c'), .45*film); c0 = mix(c0, srgb('#c98a3a'), .45*split+.35*vein); c0 = mix(c0, srgb('#c98a34'), .35*smooth(.3, -.2, big)); m.C = c0
    m.R = np.clip(.34+.14*fbm(P, 2.2, 3, seed=k+3)-.10*film+.08*(1-gap), .20, .6); return m
SSS = (.7, (1, .68, .28), .32); N = 5; TRIS = 12000; SOFT = 40
CHROMA = 1.
if __name__ == '__main__':
    ms = [piece(k) for k in range(3)]; [closed(m, k) for k, m in enumerate(ms)]
    pl = [T(0, 1.6, .55)@R('z', 12), T(.2, -.9, .75)@R('z', -14)@R('x', 12), T(0, .2, 1.55)@R('z', 30)@R('x', -6)]
    render([(m.xf(M), SSS, .5) for m, M in zip(ms, pl)], 'kz.jpg', ((12, 48), (60, 15), (190, 35)), 520, 40)
