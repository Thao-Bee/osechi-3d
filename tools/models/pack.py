"""Occlusion + GLB writing. AO.x = piece on its own, AO.y = piece packed in the box."""
import json, struct, io, pickle, numpy as np
from PIL import Image
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
_r = np.random.default_rng(0)
def ao(V, N, occV, occF, rays=96, maxd=6., off=.03):
    sc = rtcs.EmbreeScene(); TriangleMesh(sc, occV[occF].astype(np.float32))
    n = len(V); acc = np.zeros(n, np.float32); O = (V+N*off).astype(np.float32)
    t = np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); X = np.cross(N, t); X /= np.linalg.norm(X, axis=1)[:, None]+1e-9; Y = np.cross(N, X)
    for k in range(rays):
        u = (k+.5)/rays; p = _r.random(n)*6.2832; r = np.sqrt(u); z = np.sqrt(1-u)
        D = (X*(r*np.cos(p))[:, None]+Y*(r*np.sin(p))[:, None]+N*z).astype(np.float32)
        d = sc.run(O, D, query='DISTANCE'); acc += np.clip(d/maxd, 0, 1)**.7*(d < 1e8)+(d >= 1e8)
    return acc/rays
def smooth_v(a, V, F, it=2):
    # welded neighbour smoothing hides ray noise
    _, inv = np.unique(np.round(V*2000).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max()+1; f = inv[F]
    x = np.bincount(inv, a, n)/np.bincount(inv, minlength=n); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); dg = np.bincount(e.ravel(), minlength=n)
    for _ in range(it): x = .4*x+.6*(np.bincount(e[:, 0], x[e[:, 1]], n)+np.bincount(e[:, 1], x[e[:, 0]], n))/np.maximum(dg, 1)
    return x[inv]
def yup(a): return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
def webp(path, q, size=None, gray=False):
    im = Image.open(path).convert('RGB')
    if size: im = im.resize((size, size), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return b.getvalue()
class Glb:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='osechi-3d tools'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], accessors=[], bufferViews=[], buffers=[], extensionsUsed=['EXT_texture_webp'], samplers=[dict(magFilter=9729, minFilter=9987)])
    def view(s, data, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(data)); 
        if target: v['target'] = target
        s.b += data; s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s, a, typ, ct, target, norm=False, mm=False):
        d = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def tex(s, data):
        s.j['images'].append(dict(bufferView=s.view(data), mimeType='image/webp')); s.j['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(s.j['images'])-1)))); return len(s.j['textures'])-1
    def mat(s, name, **k): s.j['materials'].append(dict(name=name, **k)); return len(s.j['materials'])-1
    def prim(s, name, V, N, F, AO, mat, U=None, C=None, LM=None):
        a = dict(POSITION=s.acc(yup(V).astype(np.float32), 'VEC3', 5126, 34962, mm=True), NORMAL=s.acc(yup(N).astype(np.float32), 'VEC3', 5126, 34962))
        if U is not None: a['TEXCOORD_0'] = s.acc(np.stack([U[:, 0], 1-U[:, 1]], 1).astype(np.float32), 'VEC2', 5126, 34962)
        
        # AO: (n,2) occlusion alone/in the box; LM: two (n,3) lights. packed as rgb = sqrt(light/3), a = occlusion
        for nm, L, k in (('_LA', LM[0], 0), ('_LB', LM[1], 1)): o = np.zeros((len(V), 4), np.uint8); o[:, :3] = np.clip(np.sqrt(np.clip(L, 0, 3)/3)*255+.5, 0, 255); o[:, 3] = np.clip(AO[:, k]*255+.5, 0, 255); a[nm] = s.acc(o, 'VEC4', 5121, 34962, True)
        if C is not None: a['COLOR_0'] = s.acc(np.c_[C, np.ones(len(C))].astype(np.float32), 'VEC4', 5126, 34962)
        s.j['meshes'].append(dict(name=name, primitives=[dict(attributes=a, indices=s.acc(F.astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=mat)]))
        s.j['nodes'].append(dict(name=name, mesh=len(s.j['meshes'])-1)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def save(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        for k in ('textures', 'images', 'materials'):
            if not s.j[k]: del s.j[k]
        if 'images' not in s.j: s.j.pop('extensionsUsed')
        j = json.dumps(s.j, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
        open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 12+8+len(j)+8+len(s.b), len(j), 0x4e4f534a)+j+struct.pack('<II', len(s.b), 0x4e4942)+bytes(s.b))
