"""maps of every model at the sizes the page asks for: base maps for the glb files, sharp maps loaded for what is being looked at"""
import os; W_ = os.environ['OSECHI']
import json, struct, io, os, sys, glob
from PIL import Image; import numpy as np
W = W_; SRC = sys.argv[1] if len(sys.argv) > 1 else W+'/out/full'; OUT = W+'/out/maps'; SITE = W+'/site/models/maps'
os.makedirs(OUT, exist_ok=True); os.makedirs(SITE, exist_ok=True)
def size(im, n, kind):
    if im.width <= n: return im
    if kind != 'n': return im.resize((n, n), Image.LANCZOS)
    a = np.asarray(im.convert('RGB'), np.float32)/127.5-1; c = [np.asarray(Image.fromarray(a[..., i]).resize((n, n), Image.BOX if im.width % n == 0 else Image.LANCZOS)) for i in range(3)]
    v = np.stack(c, -1); v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6); return Image.fromarray(np.clip((v+1)*127.5+.5, 0, 255).astype(np.uint8))
# what lies between the islands of a picture is filled from the nearest food, so small maps don't pull dark edges in
def cover(name, n):
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt
    b = open(f'{W}/v3/out/raw/{name}.glb', 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+k]); B = b[28+k:]; im = Image.new('L', (n, n)); dr = ImageDraw.Draw(im)
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2}[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride')
        assert not st or st == c*np.dtype(t).itemsize; return np.frombuffer(B, t, a['count']*c, o).reshape(-1, c)
    for m in j['meshes']:
        for p in m['primitives']:
            if 'baseColorTexture' not in j['materials'][p['material']].get('pbrMetallicRoughness', {}): continue
            uv = acc(p['attributes']['TEXCOORD_0'])*n-.5; ix = acc(p['indices']).reshape(-1, 3)
            for t in uv[ix]: dr.polygon([tuple(q) for q in t], fill=255)
    m = np.asarray(im) > 0
    if name in BURIED:   # where one piece sinks into another the picture is black; that edge is filled too, a little way in
        a = np.asarray(Image.open(f'{SITE}/{name}-c.webp').convert('RGB').resize((n, n), Image.NEAREST)).max(-1); lit = m & (a > BURIED[name]); d = distance_transform_edt(~lit); m = lit | (m & (d > n/80))
    return distance_transform_edt(~m, return_distances=False, return_indices=True), m
BURIED = {'kinton': 70, 'ebi': 7}
FINE = ('kazunoko', 'ebi', 'namasu', 'tazukuri', 'renkon')   # fine grain: a little larger on phones
#        desktop base, phone base, phone sharp, desktop sharp (None: the map as it is)
SET = {'c': (1024, 512, 1536, None), 'n': (1024, 256, 1024, None), 'r': (512, 256, 512, None)}
only = sys.argv[2:]
for f in sorted(glob.glob(SRC+'/*.glb')):
    name = os.path.basename(f)[:-4]
    if only and name not in only: continue
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]
    fill = {}
    for m in j['materials']:
        p = m.get('pbrMetallicRoughness', {}); refs = {'c': p.get('baseColorTexture'), 'r': p.get('metallicRoughnessTexture'), 'n': m.get('normalTexture')}
        if not refs['c']: continue
        for k, r in refs.items():
            if not r: print(name, 'has no', k); continue
            t = j['textures'][r['index']]; i = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = j['bufferViews'][j['images'][i]['bufferView']]; d = B[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]
            im = Image.open(io.BytesIO(d)).convert('RGB'); raw = im
            if im.width not in fill: fill[im.width] = cover(name, im.width)
            (iy, ix), mask = fill[im.width]; im = Image.fromarray(np.asarray(im)[iy, ix]); q = {'c': 88, 'n': 90, 'r': 84}[k]
            for tag, s in zip(('base', 'lite'), SET[k][:2]): size(im, 768 if tag == 'lite' and k == 'c' and name in FINE else s, k).save(f'{OUT}/{name}-{k}-{tag}.webp', quality=q, method=6)
            size(im, SET[k][2], k).save(f'{SITE}/{name}-{k}-m.webp', quality=q-2, method=6)
            open(f'{SITE}/{name}-{k}.webp', 'wb').write(d)
            print(name, k, im.width, '%.0f%%' % (mask.mean()*100), end=' ')
    print()
