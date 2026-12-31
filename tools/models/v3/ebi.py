from look import *
import dishes2 as D2
SSS = (.35, (1, .5, .3), .22); N = 4; TRIS = 12000; SOFT = 0; OPEN = True; PAD = 2
_s = srgb; MAP = {'#d8330c': '#c54a26', '#f2682a': '#d9784a', '#ffdcb4': '#ecd6bd', '#a81a06': '#9c3217', '#ffe6d2': '#e9d5c2', '#f79a6c': '#dc9a76', '#f08a55': '#d58860', '#d8401a': '#b8482a', '#ff9a5a': '#dd9468', '#ff8a50': '#d5845c', '#ff9560': '#dd9672', '#f58a56': '#d98a64', '#ec5420': '#c65630', '#070506': '#0c0a0a'}
def piece(k, whisk=True):
    D2.srgb = lambda c: _s(MAP.get(c, c)); D2.FAN = {1: ((30, 1.72, .34, .0, .12), (56, 1.66, .38, -.08, .14)), -1: ((-9, 1.62, .33, -.13, .03), (-20, 1.5, .33, -.24, .02))}      # it lies on its side: the lower half of the tail is folded in, its edge on the table
    try: m, w = D2.prawn(k % 3)
    finally: D2.srgb = _s
    P = m.V; g = fbm(P, 9, 4, seed=k); m.C = m.C*(1+.14*g+.10*fbm(P, 1.4, 3, seed=k+3))[:, None]; m.R = np.clip(m.R+.06+.12*fbm(P, 1.5, 3, seed=k+5)+.04*g, .16, .6); m.V = m.V*.9; w.V = w.V*.9; return join([m, w]) if whisk else m

def BEND(V):
    """feelers that would dip below the table lie down on it instead"""
    k = .05; V = V.copy(); z = V[:, 2]-.03; V[:, 2] = .03+np.where(z > 1., z, k*np.logaddexp(0, z/k)); return V
def FIT(V):
    """feelers bend along the compartment walls (x, y limits of the finished group) instead of going through them"""
    k = .06; V = V.copy(); V[:, 0] = -5.12+k*np.logaddexp(0, (V[:, 0]+5.12)/k); V[:, 0] = 5.5-k*np.logaddexp(0, (5.5-V[:, 0])/k); V[:, 1] = -6.42+k*np.logaddexp(0, (V[:, 1]+6.42)/k); V[:, 1] = 6.06-k*np.logaddexp(0, (6.06-V[:, 1])/k); return V
