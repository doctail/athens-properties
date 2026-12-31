"""Toglie la grana ai fotogrammi del render con OIDN (compositor di bpy 5.x). Uso: python denoise.py cartella_in cartella_out"""
import bpy, glob, os, sys
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
t = bpy.data.node_groups.new('c', 'CompositorNodeTree'); sc.compositing_node_group = t
t.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
im = t.nodes.new('CompositorNodeImage'); dn = t.nodes.new('CompositorNodeDenoise'); out = t.nodes.new('NodeGroupOutput')
t.links.new(im.outputs['Image'], dn.inputs['Image']); t.links.new(dn.outputs['Image'], out.inputs['Image'])
sc.render.resolution_x, sc.render.resolution_y = 640, 720; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
for f in sorted(glob.glob(src + '/*.jpg')):
    o = f'{dst}/{os.path.basename(f)}'
    if os.path.exists(o): continue
    im.image = bpy.data.images.load(f); sc.render.filepath = o; bpy.ops.render.render(write_still=True)
