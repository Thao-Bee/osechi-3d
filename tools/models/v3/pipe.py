"""piece sources -> settled together -> light closed meshes, pictures, path traced light -> web model"""
import os; W_ = os.environ['OSECHI']
import sys, pickle, importlib, time; sys.path[:0] = [W_, (W_+'/v3')]
from look import *
from scipy.spatial import ConvexHull
O3 = (W_+'/v3/out')

def src(name, k):
    p = f'{O3}/{name}_{k}.npz'
    if not os.path.exists(p): mod_ = importlib.import_module(name); m = mod_.piece(k); assert hasattr(mod_, 'OPEN') or closed(m, f'{name}{k}'), name; np.savez(p, V=m.V.astype(np.float32), F=m.F.astype(np.int32), C=m.C.astype(np.float32), R=m.R.astype(np.float32))
    d = np.load(p); return Mesh(d['V'], d['F'], d['C'], d['R'])
def calm(m, it):
    """the same piece without its finest relief: keeps outlines smooth, the relief lives in the pictures"""
    if not it: return m
    V = m.V.astype(float).copy(); e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); n = len(V); dg = np.bincount(e.ravel(), minlength=n)[:, None]
    for w in [.6, -.61]*it: V = V+w*(np.stack([np.bincount(e[:, 0], V[e[:, 1], k], n)+np.bincount(e[:, 1], V[e[:, 0], k], n) for k in range(3)], 1)/dg-V)
    return Mesh(V, m.F, m.C, m.R)
def lowmesh(name, k, tris):
    p = f'{O3}/{name}_{k}_low{tris}.npz'
    if not os.path.exists(p):
        reset(); s_ = src(name, k); it = getattr(importlib.import_module(name), 'SOFT', 12); m = decimate(calm(s_, it), tris); assert hasattr(importlib.import_module(name), 'OPEN') or closed(m, f'low {name}{k}'); np.savez(p, V=m.V, F=m.F)
    d = np.load(p); return Mesh(d['V'], d['F'])
def hulls(m, nx=1, ny=1):
    """several convex bodies that follow the piece"""
    P = m.V; lo, hi = P.min(0), P.max(0); out = []
    for i in range(nx):
        for j in range(ny):
            a = lo[:2]+(hi-lo)[:2]*[i/nx-.02, j/ny-.02]; b = lo[:2]+(hi-lo)[:2]*[(i+1)/nx+.02, (j+1)/ny+.02]; q = P[(P[:, 0] >= a[0]) & (P[:, 0] <= b[0]) & (P[:, 1] >= a[1]) & (P[:, 1] <= b[1])]
            if len(q) > 8: h = ConvexHull(q); u, inv = np.unique(h.simplices, return_inverse=True); out.append(Mesh(q[u], inv.reshape(-1, 3)))
    return out
def drop(items, statics=(), frames=120, friction=.7, sub=30, hold=0):
    """items: [(list of hull meshes, 4x4 start)]; every piece falls and comes to rest on the others"""
    from mathutils import Matrix
    reset(); sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = sub; w.solver_iterations = 60; w.point_cache.frame_end = frames+2; sc.frame_end = frames+2; sc.gravity = (0, 0, -120)
    def add(ob, typ, shape): sel(ob); bpy.ops.rigidbody.object_add(); b = ob.rigid_body; b.type = typ; b.collision_shape = shape; b.friction = friction; b.restitution = 0; b.use_margin = True; b.collision_margin = .004; b.linear_damping = .5; b.angular_damping = .7; return b
    for s in statics: add(to_bl(s, 's', False), 'PASSIVE', 'MESH')
    obs = []
    for hs, M in items:
        c = np.concatenate([h.V for h in hs]).mean(0)
        if len(hs) == 1: ob = to_bl(Mesh(hs[0].V-c, hs[0].F), 'p', False); ob.matrix_world = Matrix((M@T(*c)).tolist()); add(ob, 'ACTIVE', 'CONVEX_HULL')
        else:
            ob = to_bl(Mesh(hs[0].V-c, hs[0].F), 'p', False); ob.matrix_world = Matrix((M@T(*c)).tolist()); bpy.context.view_layer.update(); kids = []
            for h in hs: ch = to_bl(Mesh(h.V-c, h.F), 'c', False); ch.parent = ob; kids.append(ch)
            bpy.context.view_layer.update(); add(ob, 'ACTIVE', 'COMPOUND')
            for ch in kids: add(ch, 'ACTIVE', 'CONVEX_HULL')
        obs.append((ob, c))
    for f in range(1, frames+1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); return [np.array(o.evaluated_get(dg).matrix_world)@T(*-c) for o, c in obs]
def bvh(V, F):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(V.tolist(), F.tolist())
def depth(P, tree, N, F, far=.8):
    """how deep each point sits inside a closed mesh (0 outside), and the way out"""
    from mathutils import Vector
    d = np.zeros(len(P)); g = np.zeros((len(P), 3)); lim = far
    for i, p in enumerate(P):
        co, no, idx, dist = tree.find_nearest(Vector(p), lim)
        if co is None: continue
        v = np.array(co)-p; n = np.array(no)
        if np.dot(v, n) > 1e-6: d[i] = dist; g[i] = v/max(dist, 1e-9)
    return d, g
def touching(A, B, pad=.02): return bool((A.V.min(0)-pad < B.V.max(0)).all() and (B.V.min(0)-pad < A.V.max(0)).all())
def overlaps(ms, names=None, verbose=True):
    """largest depth of every touching pair"""
    out = []; trees = {}
    for i in range(len(ms)):
        for j in range(len(ms)):
            if i == j or not touching(ms[i], ms[j]): continue
            if j not in trees: trees[j] = bvh(ms[j].V, ms[j].F)
            A, B = ms[i], ms[j]; near = np.where(((A.V > B.V.min(0)-.01) & (A.V < B.V.max(0)+.01)).all(1))[0]
            if len(near) == 0: continue
            d, _ = depth(A.V[near], trees[j], None, None)
            if d.max() > .012: out.append((float(d.max()), int((d > .012).sum()), i, j))
    out.sort(reverse=True)
    if verbose: print('pairs that cut into each other', len(out), [(round(a, 3), n, i, j) for a, n, i, j in out[:8]])
    return out
def press(ms, soft=None, it=14, gap=.006):
    """soft contact: where two pieces meet they flatten against each other until neither is inside the other"""
    from scipy.sparse import coo_matrix
    soft = soft or [1.]*len(ms); L = []
    for m in ms: e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]; n = len(m.V); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); L.append((A, np.maximum(np.asarray(A.sum(1)).ravel(), 1)))
    for t in range(it):
        trees = [bvh(m.V, m.F) for m in ms]; mv = [np.zeros_like(m.V) for m in ms]; worst = 0
        for i in range(len(ms)):
            for j in range(len(ms)):
                if i == j or not touching(ms[i], ms[j]) or soft[i] == 0: continue
                A, B = ms[i], ms[j]; near = np.where(((A.V > B.V.min(0)-.01) & (A.V < B.V.max(0)+.01)).all(1))[0]
                if len(near) == 0: continue
                d, g = depth(A.V[near], trees[j], None, None); worst = max(worst, d.max()); s = soft[i]/(soft[i]+soft[j]); h = g*(d+gap*(d > 0))[:, None]*(s if t < it-3 else 1.); k = np.linalg.norm(h, axis=1) > np.linalg.norm(mv[i][near], axis=1); mv[i][near[k]] = h[k]
        if worst < .008: break
        for i, m in enumerate(ms):
            q = mv[i]; A, dg = L[i]
            if t < it-3:
                for _ in range(3): q = np.where(np.linalg.norm(mv[i], axis=1)[:, None] > 0, mv[i], .5*q+.5*(A@q)/dg[:, None])
            m.V = m.V+q
    print('  pressed', t+1, 'worst', round(float(worst), 3)); return ms
