from look import *
import dishes1 as D1
SSS = (.06, (1, .6, .3), .08); N = 7; TRIS = 1900; SOFT = 0; TUNE = (1.35, 1.27, 1.12)
def piece(k):
    """small dried sardine glazed with soy and sugar: shrunken flanks, silver skin torn in places, big dull eye"""
    r = np.random.default_rng(1200+k); L = 4.2+r.random()*.8; n = 600; nv = 200; b1, b2 = r.normal(size=2)*[.34, .20]; C = spline([(-L/2, 0, 0), (-L*.2, b1*.6, b2*.4), (L*.12, b1, b2), (L/2, -.05, -b2*.3)], n); u = np.linspace(0, 1, n); xs = [0, .015, .05, .12, .19, .26, .42, .6, .8, .9, .945, 1]; th = r.random()*.04
    h = np.interp(u, xs, [.03, .085, .17, .255+th, .285+th, .27, .255, .205, .125, .075, .085, .25]); w = np.interp(u, xs, [.025, .06, .10, .135, .140, .115, .098, .075, .050, .036, .030, .026])
    sm = lambda v: np.convolve(np.pad(v, 10, 'edge'), np.ones(21)/21, 'valid'); h, w = sm(h), sm(w); m = outward(tube(C, h, w, nv, 2.0)); un, a = m.u, m.v; tail = smooth(.935, .965, un); head = smooth(.205, .195, un+.02*np.cos(a)**2)
    up = np.cos(a); side = np.abs(np.sin(a)); P = np.stack([un*L, up*.28, np.sin(a)*.16], 1); Tn, Nn, Bn = frames(C); notch = tail*np.clip(1-np.abs(up)*1.5, 0, 1)*smooth(.95, 1, un); m.V = m.V-np.outer(notch*.09, Tn[-1]); body = (1-head)*(1-tail)
    w1 = ridged(P*[.75, 5.5, 5.5], 1.3, 5, seed=k); w2 = ridged(np.c_[un*L*2.6+1.2*np.abs(up), up*1.1, np.sin(a)*.4], 1.1, 3, seed=k+3); sunk = fbm(P*[.7, 1.6, 1.6], 1., 3, seed=k+5); fine = fbm(P, 11, 4, seed=k)
    ex, ey = .075, .16; rr_ = np.sqrt(((un-ex)*L)**2+((up-ey)*.215)**2); vis = side > .35; ball_ = np.clip(1-(rr_/.108)**2, 0, 1)*vis; ring = np.exp(-((rr_-.118)/.014)**2)*vis; pup = smooth(.078, .066, rr_)*vis
    gill = np.exp(-((un-.196+.028*(up-.1)**2)/.0042)**2)*(side > .2); g2 = np.exp(-((un-.150+.030*(up+.05)**2)/.004)**2)*(up < .45)*(side > .3); jaw = np.exp(-((up+.10+(un-.0)*5.5)/.085)**2)*(un < .075)*vis; plates = ridged(P*[1.2, 2.2, 2.2], 1.6, 3, seed=k+8)
    fin = np.exp(-(((un-.23)*L)/.10)**2-((up+.55)/.16)**2)*vis
    m.displace(body*(-.016*smooth(.6, .95, w1)-.020*smooth(.6, .95, w2)*side+.045*sunk)+head*(-.016*smooth(.6, .95, plates)+.012*fbm(P, 3, 3, seed=k))-.040*gill-.020*g2-.030*jaw-.024*ring+.034*np.sqrt(ball_)-.004*pup+.018*fin+.006*fine+tail*.010*np.sin(up*30+2*un*L))
    back = smooth(.05, .62, up+.28*fbm(P, 1.5, 4, seed=k)); c = mix(srgb('#8f8a82'), srgb('#cfc8ba'), np.clip(.5+1.0*fbm(P*[.6, 2.5, 2.5], 1.8, 4, seed=k+2), 0, 1)); c = mix(c, srgb('#1f2022'), .92*back); torn = smooth(.12, .42, fbm(P*[.8, 2, 2], 1.7, 4, seed=k+11)); c = mix(c, srgb('#8a5a30'), .70*torn*(1-.6*back)*body); c = mix(c, srgb('#3a1f12'), .22*smooth(.6, .95, w1)*body+.35*smooth(.6, .95, w2)*body)
    hd = mix(srgb('#a39a8a'), srgb('#3b332d'), np.clip(.45+.9*fbm(P, 2.4, 4, seed=k+15)+.45*up, 0, 1)); hd = mix(hd, srgb('#2c1c13'), .55*smooth(.6, .95, plates)); c = mix(c, hd, head); c = mix(c, mix(srgb('#a07a4c'), srgb('#5a3a20'), .5+.5*np.sin(up*30+2*un*L)), tail); c = mix(c, srgb('#1a0f0a'), np.clip(.85*gill+.6*g2+.8*jaw, 0, .9)); c = mix(c, srgb('#d8cfbe'), .9*smooth(.0, .4, ball_)); c = mix(c, srgb('#0a0808'), np.clip(pup+.8*ring, 0, 1)); glaze = smooth(-.45, .30, fbm(P, .9, 4, seed=k+9)-.4*sunk); c = c*mix(np.array([[.92, .80, .62]]), np.array([.66, .34, .13]), .92*glaze*(1-.55*ball_)); m.C = c*(1+.14*fine)[:, None]
    seed_ = np.zeros(len(un)); cr = np.zeros(len(un))
    for _ in range(9 if k % 2 else 5):
        x0 = r.uniform(.22, .88)*L; a0 = r.uniform(0, 2*np.pi); g = r.uniform(0, np.pi); W = np.interp(x0/L, u, h); dx = un*L-x0; dy = ((a-a0+np.pi) % (2*np.pi)-np.pi)*W*.8; p = dx*np.cos(g)+dy*np.sin(g); q = -dx*np.sin(g)+dy*np.cos(g); q = q*(1+.35*p/.12); e = np.sqrt(np.clip(1-(p/.115)**2-(q/.066)**2, 0, 1)); seed_ = np.maximum(seed_, e)
    m.displace(.042*seed_); on = smooth(.05, .30, seed_)[:, None]; m.C = m.C*(1-on)+on*np.array(srgb('#dcc08a'))*(.9+.15*seed_[:, None])
    m.R = np.clip(.38-.24*glaze+.05*smooth(.5, .95, w1)+.15*(seed_ > .1)+.05*fine-.15*ball_, .12, .65); return m
