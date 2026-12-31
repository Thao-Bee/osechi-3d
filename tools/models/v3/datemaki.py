from look import *
SSS = (.4, (1, .74, .3), .18); N = 5; TRIS = 12000; TUNE = (1.36, 1.44, 1.12)
def piece(k):
    """slice of rolled omelette with fish paste: browned ridged skin, moist spongy spiral"""
    r = np.random.default_rng(1050+k); Rm = 2.62+.10*r.random(); H = 1.55+.25*r.random(); nr = 14; amp = .6+.6*r.random(nr); ph0 = r.random()*6.28; sq = .93+.06*r.random(); off = r.normal(size=2)*.15; tl = r.normal(size=2)*.035
    def out(a):
        t = (a*nr/(2*np.pi)+.12*np.sin(a*2+k)) % nr; i = np.floor(t).astype(int) % nr; f = t-np.floor(t); am = amp[i]*(1-f)+amp[(i+1) % nr]*f; b = 1-np.abs(2*f-1)**2.2; return Rm*(.955+.048*b*am)*(1+.022*np.cos(2*a+k)+.014*np.cos(3*a+k*2)), t
    def f(P):
        a = np.arctan2(P[:, 1]/sq, P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]/sq); o = (q-out(a)[0])*.95; z = P[:, 2]-tl[0]*P[:, 0]-tl[1]*P[:, 1]+.06*np.sin(P[:, 0]*1.1+k); d = np.abs(z)-H/2; e = .11; A = np.maximum(o+e, 0); B = np.maximum(d+e, 0); return np.sqrt(A*A+B*B)+np.minimum(np.maximum(o+e, d+e), 0)-e
    m = sdf_mesh(f, (-3.1, -3.1, -1.25), (3.1, 3.1, 1.25), .017); P = m.V.copy(); a = np.arctan2(P[:, 1]/sq, P[:, 0]); q = np.hypot(P[:, 0], P[:, 1]/sq); Ro, tt = out(a); nz = m.normals()[:, 2]; side = np.sign(P[:, 2]); face = smooth(.55, .8, np.abs(nz))
    x, y = P[:, 0]+off[0]*np.clip(1-q/Rm, 0, 1), P[:, 1]/sq+off[1]*np.clip(1-q/Rm, 0, 1); a2 = np.arctan2(y, x)*side; qh = np.hypot(x, y); qq = qh*(1+(Rm*.97/Ro-1)*smooth(1.4, 2.6, qh)); Q = np.c_[P[:, :2], 0*q]
    pitch = .86; rs = qq+.24*fbm(Q, .5, 2, seed=k)+.07*fbm(Q, 2.0, 3, seed=k+4); ph = (rs-pitch*((a2+ph0) % (2*np.pi))/(2*np.pi))/pitch; d = np.abs(ph-np.round(ph))*pitch; inner = smooth(.22, .42, rs)*smooth(Rm-.08, Rm-.28, qq); wv = np.clip(.45+1.5*fbm(Q, .8, 3, seed=k+7), .05, 1.2)
    line = np.exp(-(d/(.016+.020*wv))**2)*inner; b1 = worley(P, .075, 1, k)[0][:, 0]; b2 = worley(P, .17, 1, k+9)[0][:, 0]; b3 = worley(P, .40, 1, k+19)[0][:, 0]; dens = smooth(-.3, .3, fbm(P, 1.1, 3, seed=k+4))
    p1 = smooth(.40, .16, b1)*dens; p2 = smooth(.28, .10, b2)*smooth(-.1, .3, fbm(P, .9, 2, seed=k+6)); p3 = smooth(.17, .06, b3)*smooth(.0, .3, fbm(P, .7, 2, seed=k+16)); f_ = tt-np.floor(tt); val = np.exp(-(np.minimum(f_, 1-f_)/.09)**2); gr = fbm(P, 9, 4, seed=k)
    m.displace(face*(-.040*np.exp(-(d/.035)**2)*inner*wv-.020*p1-.040*p2-.055*p3+.030*fbm(P, 1.0, 3, seed=k+2)+.008*gr)+(1-face)*(.022*fbm(P, 3, 4, seed=k)-.018*val+.007*gr))
    c = mix(srgb('#dba02e'), srgb('#ecc25e'), np.clip(.5+.8*fbm(P, .9, 4, seed=k), 0, 1)); c = mix(c, srgb('#c98d34'), .35*np.exp(-(d/.15)**2)*inner*wv); c = mix(c, srgb('#9a5f26'), np.clip(line*(.10+.65*wv), 0, .8)); c = mix(c, srgb('#c08a34'), np.clip(.45*p1+.5*p2, 0, .7)); c = mix(c, srgb('#a9752a'), .6*p3); c = c*(1+.10*gr)[:, None]
    sk = mix(srgb('#a9692b'), srgb('#6b3a18'), smooth(-.3, .4, fbm(P*[1, 1, .6], 1.0, 4, seed=k+2))); sk = mix(sk, srgb('#cf9a44'), .55*val); sk = mix(sk, srgb('#4d2812'), .5*smooth(.15, .5, fbm(P, 2.4, 4, seed=k+12))); sk = sk*(1+.18*gr)[:, None]
    m.C = mix(sk, c, np.clip(face*(1-.8*smooth(Ro-.16, Ro-.02, q)), 0, 1)); m.R = np.clip(np.where(face > .5, .52, .40)+.16*fbm(P, 2, 3)-.08*line, .25, .75); return m
