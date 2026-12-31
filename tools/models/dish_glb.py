"""dish pkl -> raw GLB in OUT/raw (self occlusion only, or with the tier when given)"""
import sys, os, pickle, numpy as np
from pack import *
from PIL import Image
O = os.environ.get('OSECHI_OUT', os.path.expanduser('~/work/out')); os.makedirs(O+'/raw', exist_ok=True)
def parts(d):
    P = [('food', d['V'], d['N'], d['F'], d['U'], None)]
    for n, m in d['extras']: P.append((n, m.V, m.normals(), m.F, None, m.C))
    return P
def write(name, d, box=None, texsize=None):
    P = parts(d); off = np.cumsum([0]+[len(p[1]) for p in P]); V = np.concatenate([p[1] for p in P]); F = np.concatenate([p[3]+o for p, o in zip(P, off)])
    N = np.concatenate([p[2] for p in P]); N = np.nan_to_num(N, nan=0.); N[np.linalg.norm(N, axis=1) < .5] = (0, 0, 1)
    z0 = V[:, 2].min(); g = 60.; GV = np.array([[-g, -g, z0-.01], [g, -g, z0-.01], [g, g, z0-.01], [-g, g, z0-.01]]); GF = np.array([[0, 1, 2], [0, 2, 3]])
    a = smooth_v(ao(V, N, np.concatenate([V, GV]), np.concatenate([F, GF+len(V)])), V, F)
    b = a if box is None else smooth_v(np.minimum(ao(V+box[2], N, box[0], box[1]), a), V, F)
    A = np.stack([a, b], 1); G = Glb(); R = f'{O}/{name}_'; sz = Image.open(R+'color.png').size[0]
    q = 86
    m = G.mat('food', pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex(webp(R+'color.png', q))), metallicRoughnessTexture=dict(index=G.tex(webp(R+'rough.png', 80))), metallicFactor=0), normalTexture=dict(index=G.tex(webp(R+'normal.png', 88))))
    for i, p in enumerate(P):
        s = slice(off[i], off[i+1]); G.prim(p[0], p[1], N[s], p[3], A[s], m if i == 0 else G.mat(p[0]), U=p[4], C=p[5])
    G.save(f'{O}/raw/{name}.glb')
def write_in(name, d, Vo, Fo, M):
    """dish centred at the origin; occlusion computed alone and at its place M in the packed tier"""
    P = parts(d); off = np.cumsum([0]+[len(p[1]) for p in P]); V = np.concatenate([p[1] for p in P]); F = np.concatenate([p[3]+o for p, o in zip(P, off)])
    N = np.concatenate([p[2] for p in P]); N = np.nan_to_num(N, nan=0.); N[np.linalg.norm(N, axis=1) < .5] = (0, 0, 1)
    z0 = V[:, 2].min(); g = 60.; GV = np.array([[-g, -g, z0-.01], [g, -g, z0-.01], [g, g, z0-.01], [-g, g, z0-.01]]); GF = np.array([[0, 1, 2], [0, 2, 3]])
    a = smooth_v(ao(V, N, np.concatenate([V, GV]), np.concatenate([F, GF+len(V)])), V, F)
    A = M[:3, :3]; s = np.cbrt(np.linalg.det(A)); b = smooth_v(ao(V@A.T+M[:3, 3], N@A.T/s, Vo, Fo), V, F)
    AO = np.stack([a, b], 1); G = Glb(); R = f'{O}/{name}_'
    m = G.mat('food', pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex(webp(R+'color.png', 86))), metallicRoughnessTexture=dict(index=G.tex(webp(R+'rough.png', 80))), metallicFactor=0), normalTexture=dict(index=G.tex(webp(R+'normal.png', 88))))
    for i, p in enumerate(P):
        q = slice(off[i], off[i+1]); G.prim(p[0], p[1], N[q], p[3], AO[q], m if i == 0 else G.mat(p[0]), U=p[4], C=p[5])
    G.save(f'{O}/raw/{name}.glb'); print('  wrote', name, os.path.getsize(f'{O}/raw/{name}.glb')//1024, 'KB', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]:
        write(n, pickle.load(open(f'{O}/{n}.pkl', 'rb'))); print(n, os.path.getsize(f'{O}/raw/{n}.glb')//1024, 'KB')
