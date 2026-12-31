from look import *
import greens as GR
SSS = (.15, (1, .7, .45), .12); N = 7; TRIS = 2200; TUNE = (1.18, 1.14, 1.08)
def piece(k):
    """simmered burdock root, cut on the slant"""
    r = np.random.default_rng(70+k); return GR.root(k, 3.0+.25*r.normal(), .50+.03*r.normal())
