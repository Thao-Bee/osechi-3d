"""the leaves and sprigs pictured in the otherwise empty box; the page darkens them under the dishes with the light kept in the corners"""
import sys; from box3 import *; import box3
def go(t, tex=2048, pspp=10):
    D_, Gs, _ = pickle.load(open(f'{O3}/tier{t}_set.pkl', 'rb')); T2.O = O3; keep = T1.FL; T1.FL = FLOOR[t]; box = T2.boxparts(); T1.FL = keep; st = [Mesh(p[1], p[3], np.clip(p[5], 0, .9)) for p in box]
    for k, m in furniture(t): m2, N = T1.shade_normals(m); st.append(Mesh(m2.V, m2.F, np.clip(m2.C, 0, .9)))
    g = f'gar{t}'; his = [m for _, m, *_ in Gs]; d = pickle.load(open(f'{O3}/{g}.pkl', 'rb')); SS = [GR.S.get(k.rstrip('0123456789'), (.05, (1, .6, .4), .05)) for k, *_ in Gs]
    px = bake_photo(g, his, d, SS, pspp, tex, 0., st); np.save(f'{O3}/{g}_photo.npy', px.astype(np.float16)); px = denoise(px.astype(np.float32), g); Image.fromarray((enc(np.clip(px/GAIN, 0, 1))*255+.5).astype(np.uint8)).save(f'{O3}/{g}_photo.png'); write_tier(t); print('done', t)
go(int(sys.argv[1]))
