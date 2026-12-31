"""Photographic test render (Cycles) of dense food pieces, to judge shape and surface before anything goes to the web."""
import os; W_ = os.environ['OSECHI']
import sys, math; sys.path.insert(0, W_)
from lib import *
from mathutils import Vector
def mat(kind, sss=(.5, (1, .6, .3), .3), spec=.5, bump=None):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    r = nt.nodes.new('ShaderNodeAttribute'); r.attribute_name = 'Rgh'; nt.links.new(r.outputs['Fac'], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Subsurface Weight'].default_value = sss[0]; b.inputs['Subsurface Radius'].default_value = sss[1]; b.inputs['Subsurface Scale'].default_value = sss[2]; return m
def render(parts, path, views=((20, 40),), size=560, spp=48, floor=(.045, .04, .038), zoom=1., fov=22, at=None, clay=False, rig=False, view='AgX - Medium High Contrast', ex=.35):
    """parts: [(Mesh, sss, spec)]; views: (turn, height) in degrees; one strip picture"""
    from PIL import Image
    reset(); sc = bpy.context.scene; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = view; sc.view_settings.exposure = ex
    lo = np.full(3, 1e9); hi = -lo
    for i, (m, s, sp) in enumerate(parts):
        ob = to_bl(m if not clay else Mesh(m.V, m.F, (.5, .5, .5), .5), f'p{i}'); ob.data.materials.append(mat(f'm{i}', s if not clay else (0, (1, 1, 1), .1), sp)); lo = np.minimum(lo, m.V.min(0)); hi = np.maximum(hi, m.V.max(0))
    z = lo[2]; g = Mesh([[-80, -80, z], [80, -80, z], [80, 80, z], [-80, 80, z]], [[0, 1, 2], [0, 2, 3]], floor, .55); o = to_bl(g, 'floor'); o.data.materials.append(mat('floor', (0, (1, 1, 1), .1), .3))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
    c = (lo+hi)/2 if at is None else np.array(at); rad = np.linalg.norm(hi-lo)/2/zoom
    if rig: import light; smp = sc.cycles.samples; keep = dict(); light_rig(sc)
    for p, sz, e, col in () if rig else (((-26, 24, 26), 20, 9000, (1, .95, .88)), ((30, -8, 18), 16, 900, (.85, .92, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.size = sz; l.energy = e*3; l.color = col; lo_ = bpy.data.objects.new('l', l); sc.collection.objects.link(lo_); lo_.location = p; lo_.rotation_euler = (Vector(c)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(fov); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; d = rad/math.sin(math.radians(fov/2))*.93; cam.clip_start = .5
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.use_persistent_data = True; ims = []
    for a, el in views:
        a, el = math.radians(a), math.radians(el); p = Vector(c)+Vector((math.sin(a)*math.cos(el), -math.cos(a)*math.cos(el), math.sin(el)))*d; co.location = p; co.rotation_euler = (Vector(c)-p).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = '/tmp/_v.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open('/tmp/_v.png').convert('RGB'))
    W = Image.new('RGB', (size*len(ims), size))
    for i, m in enumerate(ims): W.paste(m, (i*size, 0))
    W.save(path, quality=92)
def closed(m, name=''):
    """every edge shared by exactly two faces"""
    m = weld(m); e = np.sort(np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]), 1); _, n = np.unique(e, axis=0, return_counts=True); bad = int((n % 2 != 0).sum())+(int((n > 2).sum()) if (n > 2).sum() > 24 else 0)
    if bad: print('NOT CLOSED', name, bad)
    return bad == 0
def ball(nu=200, nv=400):
    """sphere with proper closed poles"""
    t = np.linspace(0, np.pi, nu+2)[1:-1]; p = np.arange(nv)*2*np.pi/nv; Tt, Pp = np.meshgrid(t, p, indexing='ij'); Tt = Tt.ravel(); Pp = Pp.ravel()
    V = np.r_[np.stack([np.sin(Tt)*np.cos(Pp), np.sin(Tt)*np.sin(Pp), np.cos(Tt)], 1), [[0, 0, 1.], [0, 0, -1.]]]; F = grid_faces(nu, nv, False, True); j = np.arange(nv); k = (j+1) % nv; o = (nu-1)*nv; n = nu*nv
    F = np.r_[F, np.stack([np.full(nv, n), j, k], 1), np.stack([np.full(nv, n+1), o+k, o+j], 1)]; m = Mesh(V, F); c = m.V[m.F[len(m.F)//2]]
    if np.dot(c[0], np.cross(c[1]-c[0], c[2]-c[0])) < 0: m.F = m.F[:, ::-1]; 
    return m
def outward(m):
    c = m.V[m.F]
    if np.einsum('ij,ij->', c[:, 0], np.cross(c[:, 1], c[:, 2])) < 0: m.F = m.F[:, ::-1]
    return m

def light_rig(sc):
    """the same lights as the web page"""
    import json; RIG = json.load(open((W_+'/rig.json'))); w = sc.world; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements; s = RIG['sky']; e[0].position = .25; e[0].color = (*s['low'], 1); e[1].position = .97; e[1].color = (*s['high'], 1); x = e.new(.54); x.color = (*s['mid'], 1)
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1
    for i, (px, py, pz, w_, h_, I, col) in enumerate(RIG['panels']):
        k = 9.; p = Vector((px, -pz, py))*k; l = bpy.data.lights.new(f'p{i}', 'AREA'); l.shape = 'RECTANGLE'; l.size = w_*k; l.size_y = h_*k; l.color = srgb(col); l.energy = I*math.pi*w_*h_*k*k; o = bpy.data.objects.new(f'p{i}', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (-p).to_track_quat('-Z', 'Y').to_euler()
