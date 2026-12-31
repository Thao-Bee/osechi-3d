from look import *
def clean(px, alb=None):
    """Intel denoiser through the compositor, guided by the colour picture"""
    reset(); sc = bpy.context.scene; h, w = px.shape[:2]
    sc.cycles.samples = 1; sc.render.compositor_device = 'CPU'; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    def img(a, n): im = bpy.data.images.new(n, w, h, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], -1).astype(np.float32).ravel()); im.update(); return im
    ng = bpy.data.node_groups.new('c', 'CompositorNodeTree'); sc.compositing_node_group = ng; sc.render.use_compositing = True
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); o = ng.nodes.new('NodeGroupOutput'); i = ng.nodes.new('CompositorNodeImage'); i.image = img(px, 'px'); d = ng.nodes.new('CompositorNodeDenoise')
    ng.links.new(i.outputs[0], d.inputs[0])
    if alb is not None: a = ng.nodes.new('CompositorNodeImage'); a.image = img(alb, 'al'); ng.links.new(a.outputs[0], d.inputs['Albedo'])
    ng.links.new(d.outputs[0], o.inputs[0]); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    s = sc.render.image_settings; s.file_format = 'OPEN_EXR'; s.color_mode = 'RGB'; s.color_depth = '32'; sc.render.filepath = '/tmp/_dn.exr'; bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load('/tmp/_dn.exr'); q = np.empty(w*h*4, np.float32); r.pixels.foreach_get(q); return q.reshape(h, w, 4)[::-1, :, :3]
if __name__ == '__main__':
    r = np.random.default_rng(0); y, x = np.mgrid[:256, :256]/256.; a = np.stack([x, y, .3+.2*np.sin(x*20)], -1); n = np.clip(a+r.normal(size=a.shape)*.2, 0, 9); c = clean(n); print(np.abs(n-a).mean(), np.abs(c-a).mean())
