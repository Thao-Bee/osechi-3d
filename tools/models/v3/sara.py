"""the plate each dish is served on: thrown porcelain, warm white glaze, iron brown edge"""
from look import *
SSS = (.12, (1, .93, .82), .12); TUNE = (1.10, 1.065, 1.0); N = 1; TRIS = 26000; SOFT = 0; OPEN = True; PAD = 4; UVS = 0
RF, RR, HR, WELL = 6.0, 9.0, 1.25, .62      # flat part, edge, rise of the edge above the flat part, flat part above the table (same numbers in js/looks.js)
def prof(r): t = np.clip((r-RF)/(RR-RF), 0, 1.02); return HR*(1.6*t*t-.6*t**3)
def piece(k=0):
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    r = np.linspace(0, RR-.10, 260); top = np.stack([r, WELL+prof(r)], 1); th = .34+.10*smooth(8.8, 6., r)
    lip = np.array([[RR-.03, WELL+HR-.03], [RR+.01, WELL+HR-.13], [RR-.03, WELL+HR-.24]])
    a = np.linspace(RR-.16, 5.35, 120); under = np.stack([a, WELL+prof(a)-np.interp(a, [5.3, 6.2, 8.8], [.40, .36, .30])], 1)
    foot = np.array([[5.22, .10], [5.14, .0], [4.96, .0], [4.88, .08], [4.80, .22], [4.4, .25], [2., .25], [0, .25]]); z = np.concatenate([top, lip, under, foot])
    t_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]; n = 900; s = np.linspace(0, t_[-1], n); p = PchipInterpolator(t_, z)(s); q = gaussian_filter1d(p, 2.2, axis=0, mode='nearest'); i = p[:, 0] > 4; p[i] = q[i]; p[0, 0] = p[-1, 0] = 0; p[:, 1] = np.maximum(p[:, 1], 0)
    f = lambda u, v: np.stack([np.interp(u, np.linspace(0, 1, n), p[:, 0])*np.cos(2*np.pi*v), np.interp(u, np.linspace(0, 1, n), p[:, 0])*np.sin(2*np.pi*v), np.interp(u, np.linspace(0, 1, n), p[:, 1])], 1)
    m = outward(surf(f, n, 720, wrap_v=True)); P = m.V.copy(); r = np.linalg.norm(P[:, :2], axis=1); up = m.u < (t_[len(top)+1]/t_[-1]); an = np.arctan2(P[:, 1], P[:, 0]); rim = smooth(RR-.55, RR-.05, r)
    m.V[:, 2] += .035*rim*np.sin(2*an+.6)+.02*rim*np.sin(5*an)                                       # the edge is not quite level
    m.displace(up*(.0035*np.sin(r*9.5+an)*smooth(.4, 1.4, r)+.004*fbm(P, .8, 3))*(r > .05))               # marks of the potter's fingers under the glaze
    g = fbm(P, .45, 4); base = mix(srgb('#f1ece1'), srgb('#e2dccd'), np.clip(.45+.8*g, 0, 1)); pool = np.exp(-((r-6.5)/.9)**2)*up; base = mix(base, srgb('#d3d6cf'), .42*pool)
    sp = fbm(P, 9., 2, seed=4); base = mix(base, srgb('#9a7a58'), .55*smooth(.50, .62, sp)*up); w = fbm(np.stack([np.cos(an)*3, np.sin(an)*3, 0*an], 1), 1.3, 3, seed=7)
    e = smooth(RR-.20-.10*w, RR-.05-.05*w, r); iron = mix(srgb('#6b3d20'), srgb('#3a2215'), np.clip(.5+1.4*fbm(P, 3., 3, seed=2), 0, 1)); base = mix(base, iron, .92*e); halo = np.exp(-((r-(RR-.27-.1*w))/.14)**2); base = mix(base, srgb('#b98a5c'), .34*halo*up)
    m.C = base; m.R[:] = np.clip(.13+.05*g+.10*e+.25*(P[:, 2] < .03), .08, .6); return m
