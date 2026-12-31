"""settled pieces -> pictures + light on the closed light meshes -> raw GLB"""
import os; W_ = os.environ['OSECHI']
import os; os.environ['OSECHI_OUT'] = (W_+'/v3/out')
from rest import *
from pack import *
import light
GAIN = 1.25
def bake_photo(name, his, d, sss, spp, tex, floor=-.01, statics=(), cage=.03):
    """the light and the colour of the real, dense pieces, path traced straight into the picture of the light mesh"""
    light.setup(spp); sc = bpy.context.scene; sc.cycles.sample_clamp_indirect = 3; sc.cycles.sample_clamp_direct = 12; hob = []
    m_ = mat('hi', sss, .3) if isinstance(sss, tuple) else [mat(f'hi{i}', s_, .3) for i, s_ in enumerate(sss)]
    for i, h in enumerate(his): o = to_bl(h, f'h{i}'); o.data.materials.append(m_ if isinstance(sss, tuple) else m_[i]); hob.append(o)
    sm = light.material('floor')
    for i, s_ in enumerate(statics): o = to_bl(s_, f's{i}'); o.data.materials.append(sm)
    lo = to_bl(Mesh(d['V'], d['F']), 'lo', False); uv = lo.data.uv_layers.new(name='u'); vi = np.empty(len(lo.data.loops), np.int32); lo.data.loops.foreach_get('vertex_index', vi); uv.data.foreach_set('uv', d['U'][vi].astype(np.float32).ravel())
    im = bpy.data.images.new('photo', tex, tex, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; lo.data.materials.append(_m(im)); lo.visible_diffuse = lo.visible_glossy = lo.visible_shadow = lo.visible_transmission = lo.visible_volume_scatter = False
    g = Mesh([[-90, -90, floor-.02], [90, -90, floor-.02], [90, 90, floor-.02], [-90, 90, floor-.02]], [[0, 1, 2], [0, 2, 3]], (.42, .40, .37), .6); o = to_bl(g, 'floor'); o.data.materials.append(light.material('floor'))
    b = sc.render.bake; b.target = 'IMAGE_TEXTURES'; b.use_pass_direct = b.use_pass_indirect = b.use_pass_color = True; b.margin = 12; sel(lo, hob); t = time.time()
    bpy.ops.object.bake(type='DIFFUSE', use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage*3.3, margin=12, use_clear=True); px = np.empty(tex*tex*4, np.float32); im.pixels.foreach_get(px); px = px.reshape(tex, tex, 4)[::-1]
    print('  photo %.0fs' % (time.time()-t), 'top', np.percentile(px[..., :3], (50, 90, 99.5)).round(2), flush=True); return px[..., :3]
def _m(img): import lib; return lib._mat(img=img)
def denoise(px, name):
    """quiet single specks, then the picture denoiser guided by the plain colours"""
    from scipy.ndimage import median_filter; import oidn
    m = np.stack([median_filter(px[..., i], 3) for i in range(3)], -1); l = np.abs(px-m).max(-1, keepdims=True); px = np.where(l > 1.2*m.max(-1, keepdims=True)+.03, m, px)
    al = np.asarray(Image.open(f'{O3}/{name}_color.png').convert('RGB'), np.float32)/255; al = np.where(al <= .04045, al/12.92, ((al+.055)/1.055)**2.4); return np.clip(oidn.clean(px, al), 0, 9)
def paint(name, mod):
    """photo picture for the web; LIFT = light that comes through thin wet strands and fills the gaps between them"""
    px = denoise(np.load(f'{O3}/{name}_photo.npy').astype(np.float32), name); lift = getattr(mod, 'LIFT', 0)
    if lift: al = np.asarray(Image.open(f'{O3}/{name}_color.png').convert('RGB'), np.float32)/255; al = np.where(al <= .04045, al/12.92, ((al+.055)/1.055)**2.4); w = px.mean(-1, keepdims=True)/(al.mean(-1, keepdims=True)+.02); px = px+al*lift*np.exp(-w/lift)
    Image.fromarray((enc(np.clip(px*np.array(getattr(mod, 'TUNE', (1, 1, 1)), np.float32)/GAIN, 0, 1))*255+.5).astype(np.uint8)).save(f'{O3}/{name}_photo.png')
def cull(m, nd=60):
    """drop faces deep inside a tangle that no eye can reach"""
    import trimesh; tm = trimesh.Trimesh(m.V, m.F, process=False); c = m.V[m.F]; n = np.cross(c[:, 1]-c[:, 0], c[:, 2]-c[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; seen = np.zeros(len(m.F), bool); i = np.arange(nd)+.5; ph = np.arccos(1-1.25*i/nd); th = i*2.39996
    for d in np.stack([np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th), np.cos(ph)], 1):
        for w in ((1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            k = np.where(~seen & (n@d > .02))[0]
            if len(k): p = c[k, 0]*w[0]+c[k, 1]*w[1]+c[k, 2]*w[2]+n[k]*.004; seen[k[~tm.ray.intersects_any(p, np.tile(d, (len(k), 1)))]] = True
    print('  seen faces', seen.sum(), 'of', len(seen)); u, f = np.unique(m.F[seen], return_inverse=True); return Mesh(m.V[u], f.reshape(-1, 3))
def dish(name, spp=40, tex=2048, bakepics=True, tris=0, pspp=8):
    st = pickle.load(open(f'{O3}/{name}_set.pkl', 'rb')); it = st['it']; mod = importlib.import_module(name); tris = tris or mod.TRIS; lows = [lowmesh(name, k, tris) for k, _ in it]; his = [src(name, k) for k, _ in it]; n = len(his); lows = [cull(mod.piece(0, True))] if name == 'namasu' else lows; Ms = [M for _, M in it]
    if st.get('bowl'): import sets; his.append(sets.bowl()); lows.append(pickle.load(open(f'{O3}/bowl.pkl', 'rb'))[0]); Ms.append(np.eye(4))
    n = len(his); bend = getattr(mod, 'BEND', None)
    if bakepics or not os.path.exists(f'{O3}/{name}.pkl'): finish_dish(name, his, [(k, (lambda v, M=M: bend(v@M[:3, :3].T+M[:3, 3])) if bend else M) for k, M in enumerate(Ms)], 0, tex, cage=getattr(mod, 'CAGE', .05), lows=lows, maxlen=0, uvsmooth=getattr(mod, 'UVS', 60), pad=getattr(mod, 'PAD', 5))
    d = pickle.load(open(f'{O3}/{name}.pkl', 'rb')); z0 = d['V'][:, 2].min(); c = np.r_[(d['V'][:, :2].min(0)+d['V'][:, :2].max(0))/2, z0]; V = d['V'] = d['V']-c
    ph = f'{O3}/{name}_photo.npy'
    if bakepics or not os.path.exists(ph): px = bake_photo(name, [h.xf(T(*-c)@M) if not bend else (lambda q: Mesh(bend(q.V)-c, q.F, q.C, q.R))(h.xf(M)) for h, M in zip(his, Ms)], d, mod.SSS if not st.get('bowl') else [mod.SSS]*(n-1)+[(0., (1, .9, .8), .1)], pspp, tex, cage=getattr(mod, 'CAGE', .03)); np.save(ph, px.astype(np.float16))
    paint(name, mod)
    light.SSS[name] = (mod.SSS[0], mod.SSS[2]); light.TINT[name] = mod.SSS[1]
    e = 7.; hx, hy = np.abs(V[:, :2]).max(0)+e; sg = light.shade_grid(-hx, -hy, hx, hy, -.01); L, Ls = light.bake([(name, V, d['F'], d['N'], (.5, .5, .5), False), (sg[0], sg[1], sg[3], sg[2], sg[5], sg[6])], spp, -.01)
    g = 60.; GV = np.array([[-g, -g, -.01], [g, -g, -.01], [g, g, -.01], [-g, g, -.01]]); a = smooth_v(ao(V, d['N'], np.r_[V, GV], np.r_[d['F'], np.array([[0, 1, 2], [0, 2, 3]])+len(V)], rays=64), V, d['F'], 1)
    sa = light.shade_alpha(sg, Ls); V = mod.FIT(V).astype(np.float32) if hasattr(mod, 'FIT') else V; pickle.dump(dict(V=V, N=d['N'], F=d['F'], U=d['U'], L=L, a=a, sg=sg, sa=sa, c=c), open(f'{O3}/{name}_web.pkl', 'wb')); write(name)
def contact(sg, sa, V, F, n=133):
    """the thin dark line where a thing touches the table: finer than the baked shade, from the gap between them"""
    import trimesh; from scipy.ndimage import zoom, gaussian_filter
    m = int(round(len(sa)**.5)); P = sg[1]; lo, hi = P.min(0), P.max(0); z = P[0, 2]; v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing='ij'); flip = abs(P[1, 0]-P[0, 0]) < 1e-6
    if flip: u, v = v, u
    G = np.stack([lo[0]+u*(hi[0]-lo[0]), lo[1]+v*(hi[1]-lo[1]), 0*u+z], -1).reshape(-1, 3).astype(np.float32); g = np.full(n*n, 9.); i = np.where(((G[:, :2] > V[:, :2].min(0)-.1) & (G[:, :2] < V[:, :2].max(0)+.1)).all(1))[0]
    loc, ray, _ = trimesh.Trimesh(V, F, process=False).ray.intersects_location(np.c_[G[i, :2], np.full(len(i), -1.)], np.tile([0, 0, 1.], (len(i), 1)), multiple_hits=False); g[i[ray]] = loc[:, 2]-z
    c = (.80*np.exp(-np.maximum(g, 0)/.32)).reshape(n, n); c = np.maximum(gaussian_filter(c, .9), .75*gaussian_filter(c, 1.9)); a = 1-(1-np.clip(zoom(sa.reshape(m, m), n/m, order=1), 0, 1))*(1-c); s = surf(lambda p, q: np.stack([p, q, 0*p], 1), n, n); return (sg[0], G, np.tile([0., 0, 1], (n*n, 1)), s.F if not flip_(G, s.F) else s.F[:, ::-1], None, np.tile([.62, .60, .57], (n*n, 1)).astype(np.float32), False), a.ravel().astype(np.float32)
def flip_(G, F): t = G[F[:50]]; return np.median(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2]) < 0
def write(name, Lb=None, ab=None):
    d = pickle.load(open(f'{O3}/{name}_web.pkl', 'rb')); L, a, sg, sa = d['L'], d['a'], d['sg'], d['sa']; sg, sa = contact(sg, sa, d['V'], d['F']); Lb = L if Lb is None else Lb; ab = a if ab is None else ab
    G = Glb(); R_ = f'{O3}/{name}_'; os.makedirs(O3+'/raw', exist_ok=True); m = G.mat('food', pbrMetallicRoughness=dict(baseColorTexture=dict(index=G.tex(webp(R_+'photo.png', 80))), metallicRoughnessTexture=dict(index=G.tex(webp(R_+'rough.png', 60))), metallicFactor=0), normalTexture=dict(index=G.tex(webp(R_+'normal.png', 64))))
    G.prim('food', d['V'], d['N'], d['F'], np.stack([a, ab], 1), m, U=d['U'], LM=(L, Lb)); G.prim('shade', sg[1], sg[2], sg[3], np.stack([sa, sa], 1), G.mat('shade'), LM=(sg[5], sg[5])); G.save(f'{O3}/raw/{name}.glb'); print(name, os.path.getsize(f'{O3}/raw/{name}.glb')//1024, 'KB', 'light', np.percentile(L, (5, 50, 95)).round(2))
def U_(d): return d['U']
if __name__ == '__main__': t = time.time(); dish(sys.argv[1], bakepics='nopics' not in sys.argv); print('%.0fs' % (time.time()-t))
