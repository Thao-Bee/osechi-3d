"""Own contact solver: every piece keeps its true, hollow shape (distance field), falls, rubs and comes to rest on its neighbours."""
from pipe import *
import numba as nb
def field(m, h=.07, pad=.35):
    import trimesh; lo = m.V.min(0)-pad; n = np.ceil((m.V.max(0)+pad-lo)/h).astype(int)+1; g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)*h+lo
    tm = trimesh.Trimesh(m.V, m.F, process=False); pts, _ = trimesh.sample.sample_surface(tm, 60000, seed=1); pts = np.r_[pts, m.V]; d, _ = cKDTree(pts).query(g, workers=-1)
    s = np.zeros(len(g), bool); near = d < 9
    for D in ([.31, .52, .795], [-.61, .33, .72], [.12, -.83, .55]):      # majority of three parity tests
        D = np.array(D)/np.linalg.norm(D); loc = tm.ray.intersects_location(g, np.tile(D, (len(g), 1)), multiple_hits=True); c = np.bincount(loc[1], minlength=len(g)); s = s.astype(int)+(c % 2)
    from scipy.ndimage import label
    s = (s >= 2).reshape(n); d = d.reshape(n); lab, k = label(d > h*1.05)       # each room away from the surface is wholly inside or wholly outside
    if k: v = np.bincount(lab.ravel(), s.ravel().astype(float), k+1)/np.bincount(lab.ravel(), minlength=k+1); s = np.where(lab > 0, v[lab] > .5, s)
    return lo, h, np.where(s, -d, d).astype(np.float32)
@nb.njit(cache=True)
def look_(p, lo, h, D):
    x = (p[0]-lo[0])/h; y = (p[1]-lo[1])/h; z = (p[2]-lo[2])/h; a, b, c = D.shape
    if x < 1 or y < 1 or z < 1 or x > a-3 or y > b-3 or z > c-3: return 1., 0., 0., 0.
    i, j, k = int(x), int(y), int(z); u, v, w = x-i, y-j, z-k; s = 0.; gx = gy = gz = 0.
    for di in range(2):
        for dj in range(2):
            for dk in range(2):
                q = D[i+di, j+dj, k+dk]; U = u if di else 1-u; V = v if dj else 1-v; W = w if dk else 1-w; s += q*U*V*W; gx += q*(1 if di else -1)*V*W; gy += q*(1 if dj else -1)*U*W; gz += q*(1 if dk else -1)*U*V
    n = math.sqrt(gx*gx+gy*gy+gz*gz)+1e-9; return s, gx/n, gy/n, gz/n
@nb.njit(cache=True)
def rotv(w):
    a = math.sqrt(w[0]**2+w[1]**2+w[2]**2)
    if a < 1e-12: return np.eye(3)
    k = w/a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
@nb.njit(cache=True)
def solve(X, Q, im, Ii, pts, off, los, hs, Ds, planes, steps, mu, g, start, iters, damp, slack, hold, ncon, relax):
    XS = X.copy(); QS = Q.copy(); n = len(X); Vv = np.zeros((n, 3)); Wv = np.zeros((n, 3)); dt = 1/120.; rad = np.zeros(n)
    for i in range(n):
        for p in range(off[i], off[i+1]): rad[i] = max(rad[i], math.sqrt((pts[p]**2).sum()))
    for st in range(steps):
        X0 = X.copy(); Q0 = Q.copy()
        for i in range(n):
            if st < start[i] or im[i] == 0: continue
            Vv[i, 2] -= g*dt; Vv[i] *= damp; Wv[i] *= damp; sp = math.sqrt((Vv[i]**2).sum()); 
            if sp > 12: Vv[i] *= 12/sp
            D = QS[i]@Q[i].T; tw = np.array([D[2, 1]-D[1, 2], D[0, 2]-D[2, 0], D[1, 0]-D[0, 1]])*.5*hold; X[i] += Vv[i]*dt; X[i, 0] += (XS[i, 0]-X[i, 0])*hold*.6; X[i, 1] += (XS[i, 1]-X[i, 1])*hold*.6; Q[i] = rotv(Wv[i]*dt+tw)@Q[i]
        for it in range(iters):
            for i in range(n):
                if st < start[i]: continue
                for j in range(-1, n):
                    if j == i: continue
                    if j >= 0:
                        if st < start[j]: continue
                        if ((X[i]-X[j])**2).sum() > (rad[i]+rad[j])**2: continue
                    if im[i] == 0 and (j < 0 or im[j] == 0): continue
                    # deepest points of i inside j, up to 5 well apart
                    A = Q[i]; m_ = off[i+1]-off[i]; done = np.zeros((5, 3)); nd = 0; dep = np.zeros(m_); nor = np.zeros((m_, 3))
                    if j >= 0: B = Q[j].T@A; tv = Q[j].T@(X[i]-X[j]); Dj = Ds[j]; lj_ = los[j]; hj = hs[j]; na, nb_, nc = Dj.shape
                    for p in range(m_):
                        a0, a1, a2 = pts[off[i]+p, 0], pts[off[i]+p, 1], pts[off[i]+p, 2]
                        if j < 0:
                            w0 = A[0, 0]*a0+A[0, 1]*a1+A[0, 2]*a2+X[i, 0]; w1 = A[1, 0]*a0+A[1, 1]*a1+A[1, 2]*a2+X[i, 1]; w2 = A[2, 0]*a0+A[2, 1]*a1+A[2, 2]*a2+X[i, 2]
                            for b in range(len(planes)):
                                s = planes[b, 0]*w0+planes[b, 1]*w1+planes[b, 2]*w2-planes[b, 3]
                                if -s > dep[p]: dep[p] = -s; nor[p, 0] = planes[b, 0]; nor[p, 1] = planes[b, 1]; nor[p, 2] = planes[b, 2]
                        else:
                            q0 = B[0, 0]*a0+B[0, 1]*a1+B[0, 2]*a2+tv[0]; q1 = B[1, 0]*a0+B[1, 1]*a1+B[1, 2]*a2+tv[1]; q2 = B[2, 0]*a0+B[2, 1]*a1+B[2, 2]*a2+tv[2]
                            ii = int((q0-lj_[0])/hj); jj = int((q1-lj_[1])/hj); kk = int((q2-lj_[2])/hj)
                            if ii < 1 or jj < 1 or kk < 1 or ii > na-3 or jj > nb_-3 or kk > nc-3 or Dj[ii, jj, kk] > 1.8*hj: continue
                            s, a, b_, c = look_((q0, q1, q2), lj_, hj, Dj)
                            if s < 0: dep[p] = -s; nor[p] = Q[j]@np.array([a, b_, c])
                    for c_ in range(ncon):
                        best = -1; bd = slack
                        for p in range(m_):
                            if dep[p] > bd:
                                ok = True; 
                                for d_ in range(nd):
                                    if ((pts[off[i]+p]-done[d_])**2).sum() < .16: ok = False; break
                                if ok: bd = dep[p]; best = p
                        if best < 0: break
                        done[nd] = pts[off[i]+best]; nd += 1; nn = nor[best]; lp = pts[off[i]+best]; r = Q[i]@lp; w = r+X[i]
                        for pas in range(2):
                            if pas == 0: d3 = nn; mag = bd*relax; lam_n = 0.
                            else:       # friction: undo sliding since the start of the step
                                disp = (Q[i]@lp+X[i])-(Q0[i]@lp+X0[i])
                                if j >= 0: lj = Q[j].T@(w-X[j]); disp = disp-((Q[j]@lj+X[j])-(Q0[j]@lj+X0[j]))
                                t = disp-nn*(disp*nn).sum(); mag = math.sqrt((t*t).sum())
                                if mag < 1e-9: break
                                d3 = -t/mag; mag = min(mag, mu*bd*2.)
                            ra = np.cross(r, d3); wa = im[i]+(ra*(Ii[i]*(Q[i].T@ra)@Q[i].T)).sum()*1. if im[i] > 0 else 0.; wb = 0.
                            if j >= 0 and im[j] > 0: rj = w-X[j]; rb = np.cross(rj, d3); wb = im[j]+(rb*(Ii[j]*(Q[j].T@rb)@Q[j].T)).sum()
                            L = mag/(wa+wb+1e-12)
                            if im[i] > 0: X[i] += d3*L*im[i]; Q[i] = rotv(Q[i]@(Ii[i]*(Q[i].T@ra))*L)@Q[i]
                            if j >= 0 and im[j] > 0: X[j] -= d3*L*im[j]; Q[j] = rotv(-(Q[j]@(Ii[j]*(Q[j].T@rb)))*L)@Q[j]
        for i in range(n):
            if st < start[i] or im[i] == 0: continue
            Vv[i] = (X[i]-X0[i])/dt; D = Q[i]@Q0[i].T; Wv[i] = np.array([D[2, 1]-D[1, 2], D[0, 2]-D[2, 0], D[1, 0]-D[0, 1]])*.5/dt; u, s_, v = np.linalg.svd(Q[i]); Q[i] = u@v
    return X, Q, Vv
def rest(ms, Ms, planes, steps=600, gapstart=45, mu=.7, npts=420, iters=6, damp=.985, start=None, fixed=(), g=60., slack=.004, F=None, hold=.03, ncon=5, relax=.6):
    """ms: closed low meshes in their own frame, Ms: starts -> settled matrices"""
    import trimesh; F = F or [field(m) for m in ms]; X = []; Q = []; im = []; Ii = []; P = []; off = [0]; C = []
    for i, (m, M) in enumerate(zip(ms, Ms)):
        tm = trimesh.Trimesh(m.V, m.F, process=False); c = tm.center_mass; vol = abs(tm.volume); I = np.linalg.eigvalsh if 0 else np.maximum(np.abs(np.diag(tm.moment_inertia)), 1e-3); p, _ = trimesh.sample.sample_surface_even(tm, npts, seed=2); hullv = m.V[np.unique(ConvexHull(m.V).simplices)]; hullv = hullv[::max(1, len(hullv)//80)]; p = np.r_[p, hullv]
        P.append(p-c); off.append(off[-1]+len(p)); C.append(c); X.append(M[:3, :3]@c+M[:3, 3]); Q.append(M[:3, :3].copy()); im.append(0. if i in fixed else 1/vol); Ii.append(np.zeros(3) if i in fixed else 1/np.abs(I))
    los = [f[0]-c for f, c in zip(F, C)]; st = np.array(start if start is not None else [i*gapstart for i in range(len(ms))])
    X, Q, V = solve(np.array(X), np.array(Q), np.array(im), np.array(Ii), np.concatenate(P), np.array(off), nb.typed.List(los), np.array([f[1] for f in F]), nb.typed.List([f[2] for f in F]), np.array(planes, float), steps, mu, g, st, iters, damp, slack, hold, ncon, relax)
    out = []
    for x, q, c in zip(X, Q, C): M = np.eye(4); M[:3, :3] = q; M[:3, 3] = x-q@c; out.append(M)
    print('  at rest, fastest', round(float(np.linalg.norm(V, axis=1).max()), 2)); return out
def boxplanes(x0, y0, x1, y1, z=0): return [[0, 0, 1, z], [1, 0, 0, x0], [-1, 0, 0, -x1], [0, 1, 0, y0], [0, -1, 0, -y1]]
def cuts(ms, Ms, F, tol=.02, n=6000, verbose=True):
    """depth of every pair, from many surface points against the distance field"""
    import trimesh; out = []; W = [m.xf(M) for m, M in zip(ms, Ms)]
    for i in range(len(ms)):
        for j in range(len(ms)):
            if i == j or not touching(W[i], W[j]): continue
            p = W[i].V; q = (p-Ms[j][:3, 3])@np.linalg.inv(Ms[j][:3, :3]).T; lo, h, D = F[j]; from scipy.ndimage import map_coordinates; s = map_coordinates(D, ((q-lo)/h).T, order=1, mode='constant', cval=1.)
            if s.min() < -tol: out.append((round(float(-s.min()), 3), int((s < -tol).sum()), i, j))
    out.sort(reverse=True)
    if verbose: print('  pairs deeper than', tol, 'cm:', len(out), out[:6])
    return out
