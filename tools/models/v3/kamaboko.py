from look import *
SSS = (.8, (1, .8, .68), .4); N = 8; TRIS = 6000; TUNE = (1.13, 1.13, 1.12)
def piece(k):
    """slice of steamed fish cake; even = pink skin, odd = white"""
    red = k % 2 == 0; r = np.random.default_rng(1080+k); W = 2.38*(1+.03*r.normal()); Ht = 3.0+.10*r.normal(); D = 1.02+.12*r.random(); wob = r.normal(size=3)*.05; lean = r.normal()*.04
    def outline(P2): x, y = P2[:, 0]+lean*P2[:, 1], P2[:, 1]+.03*np.sin(P2[:, 0]*2+k); n = 2.2; q = (np.abs(x/W)**n+np.abs(np.clip(y+.35, 0, None)/(Ht+.35))**n)**(1/n)-1; return smax(q*W*.92, -y, .22)
    def f(P): o = outline(P[:, [0, 2]]); d = np.abs(P[:, 1]+wob[0]*P[:, 0]*.5+wob[1]*P[:, 2]*.4+.03*np.sin(P[:, 2]*1.6+k))-D/2; e = .06; a = np.maximum(o+e, 0); b = np.maximum(d+e, 0); return np.sqrt(a*a+b*b)+np.minimum(np.maximum(o+e, d+e), 0)-e
    m = sdf_mesh(f, (-2.75, -.95, -.2), (2.75, .95, 3.5), .016); P = m.V.copy(); o = outline(P[:, [0, 2]]); face = smooth(.5, .75, np.abs(m.normals()[:, 1])); gr = fbm(P, 10, 4, seed=k)
    por = smooth(.20, .06, worley(P, .17, 1, 3+k)[0][:, 0])*smooth(.0, .35, fbm(P, 1.6, 2, seed=k)); por2 = smooth(.12, .04, worley(P, .5, 1, 30+k)[0][:, 0]); cut = np.sin(P[:, 2]*6+1.5*P[:, 0]+3*fbm(P, .5, 2, seed=k))*.0035
    th = .26+.07*fbm(np.c_[P[:, 0], 0*o, P[:, 2]], 1.4, 3, seed=k); sk = smooth(-th-.05, -th+.03, o)*smooth(.10, .5, P[:, 2]+.35*(np.abs(P[:, 0])/W)**2)
    m.displace(face*(-.016*por-.030*por2+cut+.012*fbm(P, 1.6, 3, seed=k)+.0035*gr)+(1-face)*(.014*fbm(P*[1, 2, 1], 1.6, 3, seed=k)+.003*gr))
    w = mix(srgb('#e9e2d6'), srgb('#ddd3c3'), np.clip(.45+.8*fbm(P, .9, 4, seed=k), 0, 1))
    if red: s = mix(srgb('#dd7f8c'), srgb('#cf5f74'), np.clip(.4+.8*fbm(P, 1.2, 3, seed=k)+.35*smooth(-.12, .0, o), 0, 1)); s = mix(s, srgb('#e6aab0'), .60*smooth(-th+.12, -th, o)); c = mix(w, s, sk)
    else: c = mix(w, srgb('#ece6da'), sk)
    c = mix(c, srgb('#c9b48d'), .55*smooth(.12, .0, P[:, 2])*(1-face)+.2*smooth(.10, .0, P[:, 2])); m.C = c*(1+.04*gr)[:, None]; m.R = np.clip(.42+.10*fbm(P, 2, 3)-.10*sk*(1-face)+.05*gr, .25, .6); return m
