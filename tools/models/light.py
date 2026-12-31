"""Path-traced light for every point of a scene (Cycles), stored next to each vertex."""
import json, bpy, time, numpy as np
from lib import *
RIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rig.json')))
SSS = dict(kuromame=(0, .1), kazunoko=(.45, .5), tazukuri=(.05, .1), datemaki=(.25, .35), kamaboko=(.45, .5), kinton=(.45, .5), konbumaki=(0, .1), ebi=(.35, .35), buri=(.25, .35), namasu=(.45, .35), renkon=(.45, .45), satoimo=(.45, .5), kuwai=(.35, .4), ninjin=(.35, .35), shiitake=(.08, .2), leaf=(.25, .1), roe=(.5, .3), berry=(.2, .2), whisker=(.2, .1), flake=(.3, .1), sesame=(.2, .1), zest=(.2, .1), mochi=(.4, .4), kumquat=(.3, .3), fu=(.4, .4), gobo=(.1, .2))
TINT = dict(kazunoko=(1, .75, .35), datemaki=(1, .7, .3), kamaboko=(1, .75, .6), kinton=(1, .6, .2), ebi=(1, .4, .2), buri=(1, .5, .25), renkon=(1, .8, .55), satoimo=(1, .85, .65), kuwai=(1, .8, .4), ninjin=(1, .45, .15), leaf=(.6, 1, .3), roe=(1, .4, .1), kumquat=(1, .5, .1))
def setup(samples):
    reset(); sc = bpy.context.scene; sc.cycles.samples = samples; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 5; sc.cycles.glossy_bounces = 1; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4
    b = sc.render.bake; b.target = 'VERTEX_COLORS'; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements; s = RIG['sky']; e[0].position = .25; e[0].color = (*s['low'], 1); e[1].position = .97; e[1].color = (*s['high'], 1); x = e.new(.54); x.color = (*s['mid'], 1)
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1
    from mathutils import Vector
    for i, (px, py, pz, w_, h_, I, col) in enumerate(RIG['panels']):
        k = 9.; p = Vector((px, -pz, py))*k; l = bpy.data.lights.new(f'p{i}', 'AREA'); l.shape = 'RECTANGLE'; l.size = w_*k; l.size_y = h_*k; c = srgb(col); l.color = c; l.energy = I*math.pi*w_*h_*k*k    # radiance I one side
        o = bpy.data.objects.new(f'p{i}', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (-p).to_track_quat('-Z', 'Y').to_euler()
def material(kind, base=None):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .4; b.inputs['Specular IOR Level'].default_value = .3
    w, r = SSS.get(kind, (0, .1)); b.inputs['Subsurface Weight'].default_value = w; b.inputs['Subsurface Radius'].default_value = TINT.get(kind, (1, .9, .8)); b.inputs['Subsurface Scale'].default_value = r; return m
def bake(parts, samples=20, floor=None, only=None):
    """parts: [(kind, V, F, N, C, hard)] -> list of (len(V),3) light; floor: z of the table"""
    setup(samples); sc = bpy.context.scene; obs = []; inv_ = []; mats = {}
    for i, (kind, V, F, N, C, hard) in enumerate(parts):
        key = np.round(V*2000).astype(np.int64); key = np.c_[key, np.round(N*4).astype(np.int64)] if hard else key; _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        m = Mesh(V[first], f, np.clip(C, 0, .92)[first] if np.ndim(C) == 2 else C); ob = to_bl(m, f'o{i}'); 
        if kind not in mats: mats[kind] = material(kind)
        ob.data.materials.append(mats[kind]); at = ob.data.color_attributes.new('L', 'FLOAT_COLOR', 'CORNER'); ob.data.color_attributes.active_color = at; obs.append(ob); inv_.append((inv, len(first), f))
    if floor is not None:
        g = Mesh([[-90, -90, floor-.02], [90, -90, floor-.02], [90, 90, floor-.02], [-90, 90, floor-.02]], [[0, 1, 2], [0, 2, 3]], (.62, .60, .57)); o = to_bl(g, 'floor'); o.data.materials.append(material('floor'))
    t = time.time(); idx = [i for i in range(len(parts)) if only is None or i in only]; sel(obs[idx[0]], [obs[i] for i in idx]); bpy.ops.object.bake(type='DIFFUSE'); out = []
    for i, (inv, n, f) in enumerate(inv_):
        if i not in idx: out.append(None); continue
        me = obs[i].data; nl = len(me.loops); x = np.empty(nl*4, np.float32); me.color_attributes['L'].data.foreach_get('color', x); x = x.reshape(-1, 4)[:, :3]; vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
        x = np.minimum(x, 6); c = np.stack([np.bincount(vi, x[:, j], n)/np.maximum(np.bincount(vi, minlength=n), 1) for j in range(3)], 1)
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
        W = np.array([.2126, .7152, .0722]); L0 = c@W; h = c/np.maximum(L0, 1e-4)[:, None]
        for _ in range(2): L0 = .5*L0+.5*(np.bincount(e[:, 0], L0[e[:, 1]], n)+np.bincount(e[:, 1], L0[e[:, 0]], n))/dg[:, 0]
        c = h
        for _ in range(10):      # colour of the light varies slowly: smooth it harder than its strength
            s = np.stack([np.bincount(e[:, 0], c[e[:, 1], j], n)+np.bincount(e[:, 1], c[e[:, 0], j], n) for j in range(3)], 1)/dg; c = .5*c+.5*s
        c = c/np.maximum(c@W, 1e-4)[:, None]*L0[:, None]; out.append(c[inv])
    print('  light %.0fs' % (time.time()-t), sum(len(p[1]) for i, p in enumerate(parts) if i in idx), 'points', flush=True); return out

def shade_grid(x0, y0, x1, y1, z, n=78):
    m = surf(lambda u, v: np.stack([x0+u*(x1-x0), y0+v*(y1-y0), 0*u+z], 1), n, n); m.C[:] = (.62, .60, .57); return ('shade', m.V, np.tile([0., 0, 1], (len(m.V), 1)), m.F, None, m.C, False)
def shade_alpha(part, L, n=78):
    """how much darker each point of the table is than the open table, fading to nothing at the edge"""
    l = (L@np.array([.2126, .7152, .0722])).reshape(n, n); ref = np.median(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); a = np.clip((1-l/ref-.07)/.93, 0, 1); t = np.linspace(0, 1, n); w = np.minimum(t, 1-t); e = smooth(0, .16, w); g_ = np.clip(a*4, 0, 1)
    from scipy.ndimage import gaussian_filter
    a = (a*g_+gaussian_filter(a, 3)*(1-g_))*e[:, None]*e[None]
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, 1.1).ravel()
