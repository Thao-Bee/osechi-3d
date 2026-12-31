"""Shared modelling + baking helpers (Blender-as-a-module, numpy, embree).

Every food is described as a very dense numpy mesh with per-vertex colour and
roughness. `finish_dish` then makes the light mesh for the web, bakes the dense
detail into textures and stores the placed pieces for assembly.
Units are centimetres, Z is up.
"""
import os, math, pickle
import numpy as np
import bpy
from scipy.spatial import cKDTree
from skimage import measure

OUT = os.environ.get('OSECHI_OUT', os.path.expanduser('~/work/out'))
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

# ------------------------------------------------------------------ noise
_perm = np.random.default_rng(1).permutation(256).astype(np.int64)
_perm = np.concatenate([_perm, _perm, _perm])
_g = np.random.default_rng(2).normal(size=(256, 3)); _g /= np.linalg.norm(_g, axis=1)[:, None]

import numba as _nb
@_nb.njit(parallel=True, cache=True, fastmath=True)
def _perlin(P, perm, G):
    out = np.empty(len(P))
    for q in _nb.prange(len(P)):
        x, y, z = P[q, 0], P[q, 1], P[q, 2]; ix, iy, iz = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); fx, fy, fz = x-ix, y-iy, z-iz; ix &= 255; iy &= 255; iz &= 255
        u = fx*fx*fx*(fx*(fx*6-15)+10); v = fy*fy*fy*(fy*(fy*6-15)+10); w = fz*fz*fz*(fz*(fz*6-15)+10); t = 0.
        for dx in range(2):
            for dy in range(2):
                for dz in range(2):
                    h = perm[perm[perm[(ix+dx) & 255]+((iy+dy) & 255)]+((iz+dz) & 255)]
                    t += (u if dx else 1-u)*(v if dy else 1-v)*(w if dz else 1-w)*(G[h, 0]*(fx-dx)+G[h, 1]*(fy-dy)+G[h, 2]*(fz-dz))
        out[q] = t*1.6
    return out
def perlin(P):
    P = np.asarray(P, float); return _perlin(np.ascontiguousarray(P.reshape(-1, 3)), _perm, _g).reshape(P.shape[:-1])

def fbm(P, scale=1., oct=4, gain=.5, seed=0.):
    P = np.asarray(P, float)*scale+seed*17.13; a = 1.; s = 0.; t = 0.
    for _ in range(oct):
        s = s+a*perlin(P); t += a; P = P*2.03+3.7; a *= gain
    return s/t

def ridged(P, scale=1., oct=4, seed=0.):
    P = np.asarray(P, float)*scale+seed*11.7; a = 1.; s = 0.; t = 0.
    for _ in range(oct):
        s = s+a*(1-np.abs(perlin(P))*2); t += a; P = P*2.1+1.9; a *= .5
    return s/t

def worley(P, cell, k=2, seed=0, jitter=1.):
    """distances to the k nearest jittered grid points, in units of `cell`"""
    P = np.asarray(P, float)/cell; r = np.random.default_rng(seed)
    lo = np.floor(P.min(0)).astype(int)-1; hi = np.ceil(P.max(0)).astype(int)+2
    g = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3).astype(float)
    g += .5+(r.random(g.shape)-.5)*jitter
    d, idx = cKDTree(g).query(P, k=k, workers=-1)
    return (d[:, None], idx[:, None]) if k == 1 else (d, idx)

def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t):
    a = np.asarray(a, float); b = np.asarray(b, float); t = np.asarray(t)
    if a.ndim == 1 and a.shape == (3,) and t.ndim: a = a[None]
    if b.ndim == 1 and b.shape == (3,) and t.ndim: b = b[None]
    if t.ndim and (a.ndim == 2 or b.ndim == 2): t = t[:, None]
    return a*(1-t)+b*t
def srgb(*c):
    """'#rrggbb' -> linear rgb"""
    h = c[0].lstrip('#'); v = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
def smin(a, b, k):
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)

# ------------------------------------------------------------------ meshes
class Mesh:
    def __init__(s, V, F, C=None, R=None):
        s.V = np.asarray(V, float); s.F = np.asarray(F, np.int64)
        n = len(s.V)
        s.C = np.broadcast_to(np.asarray(C if C is not None else (.8, .8, .8), float), (n, 3)).copy()
        s.R = np.broadcast_to(np.asarray(R if R is not None else .5, float), (n,)).copy()
    def normals(s):
        a, b, c = (s.V[s.F[:, i]] for i in range(3)); fn = np.cross(b-a, c-a); N = np.zeros_like(s.V)
        for i in range(3):
            for k in range(3): N[:, k] += np.bincount(s.F[:, i], fn[:, k], len(s.V))
        return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    def displace(s, h):
        s.V = s.V+s.normals()*np.asarray(h)[:, None]; return s
    def xf(s, M):
        m = Mesh(s.V@M[:3, :3].T+M[:3, 3], s.F, s.C, s.R)
        if np.linalg.det(M[:3, :3]) < 0: m.F = m.F[:, ::-1]
        return m
    def copy(s): return Mesh(s.V.copy(), s.F.copy(), s.C, s.R)
def join(ms):
    V = []; F = []; C = []; R = []; o = 0
    for m in ms: V.append(m.V); F.append(m.F+o); C.append(m.C); R.append(m.R); o += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(F), np.concatenate(C), np.concatenate(R))

def grid_faces(nu, nv, wrap_u=False, wrap_v=False):
    U = nu if wrap_u else nu-1; W = nv if wrap_v else nv-1
    i, j = np.meshgrid(np.arange(U), np.arange(W), indexing='ij'); i = i.ravel(); j = j.ravel()
    a = i*nv+j; b = ((i+1) % nu)*nv+j; c = ((i+1) % nu)*nv+(j+1) % nv; d = i*nv+(j+1) % nv
    return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
def surf(fn, nu, nv, wrap_u=False, wrap_v=False, flip=False):
    """fn(u,v)->(n,3), u,v in 0..1"""
    u = np.arange(nu)/(nu if wrap_u else nu-1); v = np.arange(nv)/(nv if wrap_v else nv-1)
    U, W = np.meshgrid(u, v, indexing='ij'); P = fn(U.ravel(), W.ravel())
    F = grid_faces(nu, nv, wrap_u, wrap_v); m = Mesh(P, F[:, ::-1] if flip else F); m.u = U.ravel(); m.v = W.ravel(); return m
def sphere(nu=200, nv=400):
    def f(u, v):
        t = np.pi*(.0005+.999*u); p = 2*np.pi*v
        return np.stack([np.sin(t)*np.cos(p), np.sin(t)*np.sin(p), np.cos(t)], 1)
    return surf(f, nu, nv, wrap_v=True)

def sdf_mesh(fn, lo, hi, h):
    """marching cubes over fn(P)->signed distance; only blocks near the surface are sampled finely"""
    lo = np.array(lo, float); hi = np.array(hi, float); B = 6; n = (np.ceil((hi-lo)/h/B).astype(int)+1)*B+1; c = [lo[i]+np.arange(0, n[i], B)*h for i in range(3)]
    G = np.stack(np.meshgrid(*c, indexing='ij'), -1); cv = fn(G.reshape(-1, 3)).reshape(G.shape[:3]); from scipy.ndimage import zoom, minimum_filter
    vol = np.empty(n, np.float32); ax = [np.arange(k)/B for k in n]; from scipy.interpolate import RegularGridInterpolator as I_
    f0 = I_([np.arange(len(q)) for q in c], cv)
    near = minimum_filter(np.abs(cv), 3) < B*h*2.2; idx = np.stack(np.meshgrid(*[np.minimum(np.round(a).astype(int), len(q)-1) for a, q in zip(ax, c)], indexing='ij'), -1); use = near[idx[..., 0], idx[..., 1], idx[..., 2]]
    vol = np.sign(cv).astype(np.float32)[idx[..., 0], idx[..., 1], idx[..., 2]]*B*h; w = np.argwhere(use)
    for k in range(0, len(w), 400000): q = w[k:k+400000]; vol[q[:, 0], q[:, 1], q[:, 2]] = fn(lo+q*h)
    V, F, _, _ = measure.marching_cubes(vol, 0., spacing=(h, h, h)); m = Mesh(V+lo, F); q = m.V[m.F]
    if np.einsum('ij,ij->', q[:, 0], np.cross(q[:, 1], q[:, 2])) < 0: m.F = m.F[:, ::-1]
    import trimesh; t = trimesh.Trimesh(m.V, m.F, process=False); lab = trimesh.graph.connected_component_labels(t.face_adjacency, node_count=len(m.F)); big = np.argmax(np.bincount(lab)); f = m.F[lab == big]; u, inv = np.unique(f, return_inverse=True); return Mesh(m.V[u], inv.reshape(-1, 3))

def frames(C, up=(0, 0, 1)):
    """parallel-transport frames along a polyline"""
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    n = np.cross(np.cross(T[0], up), T[0])
    if np.linalg.norm(n) < 1e-6: n = np.cross(T[0], (1, .3, 0))
    N = [n/np.linalg.norm(n)]
    for i in range(1, len(C)):
        m = N[-1]-T[i]*np.dot(N[-1], T[i]); N.append(m/np.linalg.norm(m))
    N = np.array(N); return T, N, np.cross(T, N)
def spline(pts, n=60):
    from scipy.interpolate import CubicSpline
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return CubicSpline(d/d[-1], pts, axis=0)(np.linspace(0, 1, n))
def tube(C, ra, rb=None, nv=24, power=2., up=(0, 0, 1), caps=True):
    """sweep a (super)ellipse along C; ra along frame normal, rb along binormal"""
    n = len(C); T, N, B = frames(C, up); ra = np.broadcast_to(ra, (n,)); rb = ra if rb is None else np.broadcast_to(rb, (n,))
    p = np.arange(nv)*2*np.pi/nv; c = np.sign(np.cos(p))*np.abs(np.cos(p))**(2/power); s = np.sign(np.sin(p))*np.abs(np.sin(p))**(2/power)
    V = (C[:, None]+N[:, None]*(ra[:, None]*c)[..., None]+B[:, None]*(rb[:, None]*s)[..., None]).reshape(-1, 3)
    F = grid_faces(n, nv, False, True)
    if caps:
        a = len(V); V = np.concatenate([V, C[:1], C[-1:]]); j = np.arange(nv); k = (j+1) % nv; o = (n-1)*nv
        F = np.concatenate([F, np.stack([np.full(nv, a), j, k], 1)[:, ::-1]*1, np.stack([np.full(nv, a+1), o+j, o+k], 1)])
        F[-2*nv:-nv] = np.stack([np.full(nv, a), k, j], 1)
    m = Mesh(V, F); u = np.repeat(np.linspace(0, 1, n), nv); v = np.tile(p, n)
    m.u = np.r_[u, 0, 1] if caps else u; m.v = np.r_[v, 0, 0] if caps else v
    c3 = m.V[m.F]
    if np.einsum('ij,ij->', c3[:, 0]-m.V.mean(0), np.cross(c3[:, 1]-m.V.mean(0), c3[:, 2]-m.V.mean(0))) < 0: m.F = m.F[:, ::-1]
    return m

def T(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = (x, y, z); return M
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); M = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M

# ------------------------------------------------------------------ Blender side
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
    sc.cycles.use_denoising = False; sc.render.bake.margin = 10
    try: sc.render.bake.margin_type = 'EXTEND'
    except Exception: pass
def to_bl(m, name, attrs=True):
    me = bpy.data.meshes.new(name); me.vertices.add(len(m.V)); me.vertices.foreach_set('co', m.V.astype(np.float32).ravel())
    n = len(m.F); me.loops.add(3*n); me.loops.foreach_set('vertex_index', m.F.astype(np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, 3*n, 3, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.update()
    if attrs:
        a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[m.C, np.ones(len(m.V))].astype(np.float32).ravel())
        a = me.attributes.new('Rgh', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[m.R, m.R, m.R, np.ones(len(m.V))].astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def sel(active, others=()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in others: o.select_set(True)
    active.select_set(True); bpy.context.view_layer.objects.active = active
def weld(m, eps=1e-4):
    _, f, inv = np.unique(np.round(m.V/eps).astype(np.int64), axis=0, return_index=True, return_inverse=True); F = inv.ravel()[m.F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return Mesh(m.V[f], F)
def decimate(m, tris):
    m = weld(m)
    if len(m.F) <= tris: return Mesh(m.V, m.F)
    ob = to_bl(m, 'd', False); mo = ob.modifiers.new('d', 'DECIMATE'); mo.ratio = tris/len(m.F); mo.use_collapse_triangulate = True
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); me.calc_loop_triangles()
    F = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', F)
    bpy.data.objects.remove(ob); return Mesh(V.reshape(-1, 3), F.reshape(-1, 3))
def refine(m, maxlen, it=4):
    import bmesh
    bm = bmesh.new(); me = bpy.data.meshes.new('r'); me.from_pydata(m.V.tolist(), [], m.F.tolist()); bm.from_mesh(me)
    for _ in range(it):
        es = [e for e in bm.edges if e.calc_length() > maxlen]
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.calc_loop_triangles()
    V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', F); bpy.data.meshes.remove(me)
    return Mesh(V.reshape(-1, 3), F.reshape(-1, 3))
def _mat(attr=None, img=None):
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0])
    if attr:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr; nt.links.new(a.outputs['Color'], e.inputs[0])
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t
    return mt
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*x**(1/2.4)-.055)

def unwrap(lo, los, tex, pad=5, smooth_it=60):
    """few large charts, tightly packed, so the picture stays sharp"""
    import xatlas
    c = xatlas.ChartOptions(); c.max_cost = 20.; c.normal_deviation_weight = .9; c.max_iterations = 1; c.normal_seam_weight = 0.; c.roundness_weight = .02; c.straightness_weight = 3.; sm = []; area = 0
    for l in los:        # charts are cut on a smoothed copy, so fine relief does not shatter them
        e = np.concatenate([l.F[:, [0, 1]], l.F[:, [1, 2]], l.F[:, [2, 0]]]); n = len(l.V); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; v = l.V.copy()
        for _ in range(smooth_it): v = .3*v+.7*np.stack([np.bincount(e[:, 0], v[e[:, 1], k], n)+np.bincount(e[:, 1], v[e[:, 0], k], n) for k in range(3)], 1)/dg
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; _, inv = np.unique(np.round(l.V*2000), axis=0, return_inverse=True); inv = inv.ravel(); part = connected_components(sp.coo_matrix((np.ones(len(e)), (inv[e[:, 0]], inv[e[:, 1]])), shape=(inv.max()+1,)*2), directed=False)[1][inv]
        v = v*(np.ptp(l.V, 0)/np.maximum(np.ptp(v, 0), 1e-6)); tiny = np.bincount(part)[part] < min(600, .5*n); v[tiny] = l.V[tiny]; sm.append(v); t = v[l.F]; area += np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum()/2
    tpu = tex*np.sqrt(.64/area)
    for _ in range(30):
        at = xatlas.Atlas(); [at.add_mesh(v.astype(np.float32), l.F.astype(np.uint32)) for v, l in zip(sm, los)]; p = xatlas.PackOptions(); p.resolution = tex; p.texels_per_unit = tpu; p.padding = pad; p.bilinear = True; p.create_image = False; at.generate(c, p)
        if at.atlas_count == 1 and max(at.width, at.height) <= tex: break
        tpu *= .95
    uv = []
    for i in range(len(los)): _, idx, u = at[i]; uv.append(u[idx.ravel()]*[at.width/tex, at.height/tex])
    uv = np.concatenate(uv); lay = lo.data.uv_layers.new(name='u'); lay.data.foreach_set('uv', uv.astype(np.float32).ravel()); print('  charts', at.chart_count, 'atlas', at.width, at.height, at.atlas_count, 'per cm %.0f' % tpu, 'used', np.round(at.utilization, 2), flush=True)
def finish_dish(name, variants, placements, tris, tex=1024, cage=.12, angle=60, extras=None, lows=None, maxlen=.45, uvsmooth=60, pad=5):
    """variants: dense Mesh list; placements: [(variant index, 4x4)]; tris: int or list.
    Writes OUT/<name>.pkl with the placed light mesh + textures as PNG."""
    from PIL import Image
    reset(); tris = [tris]*len(variants) if np.isscalar(tris) else tris
    his = []; los = []; off = []; x = 0
    for k, (m, t) in enumerate(zip(variants, tris)):
        w = m.V.max(0)-m.V.min(0); M = T(x-m.V[:, 0].min(), 0, 0); x += w[0]+1.; off.append(M)
        his.append(m.xf(M)); los.append((lows[k] if lows else (refine(decimate(m, t), maxlen) if maxlen else decimate(m, t))).xf(M))
    hi = to_bl(join(his), 'hi'); lo = to_bl(join(los), 'lo', False)
    unwrap(lo, los, tex, pad, uvsmooth); assert uvsmooth >= 0
    sc = bpy.context.scene; imgs = {}
    for kind, attr, sz in (('color', 'Col', tex), ('rough', 'Rgh', tex//2), ('normal', None, tex)):
        im = bpy.data.images.new(kind, sz, sz, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
        lo.data.materials.clear(); lo.data.materials.append(_mat(img=im)); hi.data.materials.clear(); hi.data.materials.append(_mat(attr or 'Col'))
        sel(lo, [hi]); sc.cycles.samples = 4 if kind != 'normal' else 8
        bpy.ops.object.bake(type='EMIT' if attr else 'NORMAL', use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage*2.5, margin=10)
        px = np.empty(sz*sz*4, np.float32); im.pixels.foreach_get(px); px = px.reshape(sz, sz, 4)[::-1, :, :3]
        a = enc(px) if kind == 'color' else np.clip(px, 0, 1)
        Image.fromarray((a*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_{kind}.png')
    me = lo.data; nl = len(me.loops); uv = np.empty(nl*2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    N = Mesh(V, vi.reshape(-1, 3)).normals()
    key = np.c_[vi, np.round(uv*8192).astype(np.int64)]; _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    PV = V[vi[first]]; PN = N[vi[first]]; PU = uv[first]; PF = inv.reshape(-1, 3)
    # split back into variants
    bounds = np.cumsum([0]+[len(l.V) for l in los]); src = vi[first]; pcs = []
    for k in range(len(los)):
        mk = (src >= bounds[k]) & (src < bounds[k+1]); mp = np.cumsum(mk)-1; f = PF[mk[PF[:, 0]]]
        pcs.append((PV[mk]-off[k][:3, 3], PN[mk], PU[mk], mp[f]))
    oV = []; oN = []; oU = []; oF = []; o = 0
    for k, M in placements:
        v, n, u, f = pcs[k]
        if callable(M):   # bent piece: new positions, normals recomputed across UV seams
            v2 = M(v); _, iv = np.unique(np.round(v*2000).astype(np.int64), axis=0, return_inverse=True); iv = iv.ravel(); w = np.zeros((iv.max()+1, 3)); w[iv] = v2
            nn = Mesh(w, iv[f]).normals()[iv]; oV.append(v2); oN.append(nn); oU.append(u); oF.append(f+o); o += len(v); continue
        A = M[:3, :3]; nn = n@np.linalg.inv(A); nn /= np.linalg.norm(nn, axis=1)[:, None]
        oV.append(v@A.T+M[:3, 3]); oN.append(nn); oU.append(u); oF.append((f if np.linalg.det(A) > 0 else f[:, ::-1])+o); o += len(v)
    d = dict(name=name, V=np.concatenate(oV), N=np.concatenate(oN), U=np.concatenate(oU), F=np.concatenate(oF), extras=extras or [])
    pickle.dump(d, open(f'{OUT}/{name}.pkl', 'wb')); print(name, 'verts', len(d['V']), 'tris', len(d['F']), flush=True); return d

def settle(pieces, placements, container=None, frames=140, friction=.6, bounce=.02, margin=.01, floor=True, substeps=20):
    """drop pieces with rigid-body physics; pieces: light Mesh list, placements [(i,M)] -> settled placements"""
    from mathutils import Matrix
    reset(); sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = substeps; w.solver_iterations = 30
    w.point_cache.frame_end = frames+2; sc.frame_end = frames+2; sc.gravity = (0, 0, -98)
    def add(ob, typ, shape):
        sel(ob); bpy.ops.rigidbody.object_add(); b = ob.rigid_body; b.type = typ; b.collision_shape = shape; b.friction = friction; b.restitution = bounce
        b.use_margin = True; b.collision_margin = margin; b.linear_damping = .3; b.angular_damping = .5
    if floor:
        g = Mesh([[-40, -40, 0], [40, -40, 0], [40, 40, 0], [-40, 40, 0]], [[0, 1, 2], [0, 2, 3]]); add(to_bl(g, 'floor', False), 'PASSIVE', 'MESH')
    if container is not None: add(to_bl(container, 'cont', False), 'PASSIVE', 'MESH')
    obs = []
    meshes = {}
    for i, M in placements:
        ob = to_bl(pieces[i], 'p', False); ob.matrix_world = Matrix(M.tolist()); add(ob, 'ACTIVE', 'CONVEX_HULL'); obs.append(ob)
    for f in range(1, frames+1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    return [(i, np.array(ob.evaluated_get(dg).matrix_world)) for (i, _), ob in zip(placements, obs)]
