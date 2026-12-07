"""Rooftop hammock at golden hour, 3D toon character with outline. Run: python scene.py out.png [w h samples] [sun_rot]"""
import bpy, bmesh, math, sys, random
from mathutils import Vector
out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 540; H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
SAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 32; SUNROT = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMP
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = out
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'

def mat(name, col, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough
    if emit:
        bs.inputs['Emission Color'].default_value = (*col, 1); bs.inputs['Emission Strength'].default_value = emit
    return m
def lin(h):  # hex -> linear
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple((v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4) for v in c)
def assign(o, m): o.data.materials.clear(); o.data.materials.append(m)
def sphere(loc, r, m, sc_=(1,1,1), name='s'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.object; o.scale = sc_; o.name = name; bpy.ops.object.shade_smooth(); assign(o, m); return o
def limb(a, b, r, m, name='l'):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a+b)/2, vertices=32)
    o = bpy.context.object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.ops.object.shade_smooth(); assign(o, m); return o
def box(loc, size, m, rot=(0,0,0), name='b'):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; o.name = name; assign(o, m); return o

# ---------- materials
M_roof = mat('roof', lin('#5A3548'), 0.8); M_roof2 = mat('roof2', lin('#3C2634'), 0.8)
M_wood = mat('wood', lin('#6B3A28'), 0.8)
M_blue = mat('blue', lin('#3E7FC1'), 0.9, 0.25); M_white = mat('white', lin('#FAF7F0'), 0.9, 0.45); M_brown = mat('brown', lin('#6E4A30'))
M_dbrown = mat('dbrown', lin('#54361F')); M_ink = mat('ink', lin('#1C1620')); M_glass = mat('glass', lin('#78C8C4'), 0.2, 0.6)
M_yel = mat('yel', lin('#ECBA34')); M_phone = mat('phone', lin('#5CFF9A'), 0.3, 3.0); M_dark = mat('dark', lin('#282830'))

# ---------- roof (foreground) with parapet and chimney pots
box((0, 0, -0.5), (6, 4.2, 0.5), M_roof, name='roof')
box((0, -3.9, 0.25), (6.1, 0.3, 0.25), M_roof2, name='parapet_front')
box((-6.1, 0, 0.25), (0.3, 4.4, 0.25), M_roof2, name='parapet_l'); box((6.1, 0, 0.25), (0.3, 4.4, 0.25), M_roof2, name='parapet_r')
for x in (-3.2, 2.6, 4.2):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.4, location=(x, -2.4 + (x % 1), 0.2)); assign(bpy.context.object, M_dark)
# poles
for x in (-1.75, 1.75):
    limb((x, 0.0, 0.0), (x, 0.0, 1.95), 0.09, M_wood, 'pole')
    limb((x, 0.0, 0.0), (x + (0.5 if x < 0 else -0.5), -0.5, 0.0), 0.05, M_wood, 'brace')

# ---------- hammock cloth (catenary) with stripes
def zh(x): return 1.65 - 0.62 * (1 - (x / 1.65) ** 2)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=8, size=1); hm = bpy.context.object; hm.name = 'hammock'
for v in hm.data.vertices:
    x = v.co.x * 3.3; y = v.co.y * 0.95
    v.co = (x, y, zh(x) + 0.22 * (y / 0.475) ** 2 * 0.28)
mod = hm.modifiers.new('s', 'SOLIDIFY'); mod.thickness = 0.03
bpy.ops.object.shade_smooth()
mh = bpy.data.materials.new('hamm'); mh.use_nodes = True; nt = mh.node_tree; bs = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); cr = nt.nodes.new('ShaderNodeValToRGB')
wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 7; wv.inputs['Distortion'].default_value = 0
cr.color_ramp.interpolation = 'CONSTANT'
cr.color_ramp.elements[0].color = (*lin('#E5482F'), 1); cr.color_ramp.elements[1].color = (*lin('#F2A33A'), 1); cr.color_ramp.elements[1].position = 0.5
nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.9; assign(hm, mh)
for x in (-1.65, 1.65): sphere((x, 0, 1.65), 0.09, M_ink, name='ring')

# ---------- character (3D toon, outlined) lying in the hammock
chars = []
hz = lambda x: zh(x) + 0.03
cx = -0.95; HZ = hz(cx) + 0.34
chars += [sphere((cx, -0.02, HZ + 0.04), 0.33, M_white, (1, 1, 1.02), 'head')]
# helmet: upper hemisphere shell
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.36, location=(cx, 0.02, HZ + 0.1), segments=48, ring_count=24)
cap = bpy.context.object; cap.name = 'cap'; bm = bmesh.new(); bm.from_mesh(cap.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02 or (v.co.y < -0.06 and v.co.z < 0.1)], context='VERTS'); bm.to_mesh(cap.data); bm.free()
cap.rotation_euler = (math.radians(-18), 0, 0); bpy.ops.object.shade_smooth(); assign(cap, M_brown); chars.append(cap)
for dx in (-0.355, 0.355):   # ear flaps
    chars.append(sphere((cx + dx, 0.0, HZ - 0.05), 0.11, M_brown, (0.5, 1, 1.5), 'flap'))
for dx in (-0.13, 0.13):     # goggles on the front of the helmet
    gy = -0.30
    o = limb((cx + dx, gy, HZ + 0.26), (cx + dx, gy - 0.07, HZ + 0.30), 0.105, M_dbrown, 'gframe'); chars.append(o)
    o = limb((cx + dx, gy - 0.06, HZ + 0.295), (cx + dx, gy - 0.095, HZ + 0.31), 0.075, M_glass, 'glass'); chars.append(o)
for dx in (-0.12, 0.12):     # closed eyes (sleeping lines) and open mouth
    chars.append(box((cx + dx, -0.345, HZ - 0.02), (0.065, 0.012, 0.011), M_ink, rot=(0, 0, 0), name='eye'))
chars.append(sphere((cx + 0.03, -0.335, HZ - 0.15), 0.035, M_ink, (1, 0.5, 1.2), 'mouth'))
# torso (capsule) + vest
chars.append(limb((cx + 0.55, 0.0, hz(cx + 0.55) + 0.30), (cx + 1.05, 0.0, hz(cx + 1.05) + 0.30), 0.3, M_blue, 'torso'))
chars.append(sphere((cx + 0.55, 0.0, hz(cx + 0.55) + 0.30), 0.3, M_blue, name='chest'))
chars.append(sphere((cx + 1.05, 0.0, hz(cx + 1.05) + 0.30), 0.3, M_blue, name='hip'))
chars.append(sphere((cx + 0.28, 0.12, hz(cx + 0.28) + 0.22), 0.22, M_yel, (1.1, 0.6, 1), 'collar'))
# legs: right leg stretched, left leg knee up, crossed
chars.append(limb((cx + 1.1, 0.07, hz(cx + 1.1) + 0.22), (cx + 1.85, 0.07, hz(cx + 1.85) + 0.32), 0.14, M_blue, 'leg1'))
chars.append(sphere((cx + 1.97, 0.07, hz(cx + 1.9) + 0.34), 0.17, M_brown, (1.4, 0.8, 0.9), 'shoe1'))
chars.append(limb((cx + 1.1, -0.1, hz(cx + 1.1) + 0.28), (cx + 1.5, -0.12, hz(cx + 1.5) + 0.72), 0.14, M_blue, 'leg2a'))
chars.append(sphere((cx + 1.5, -0.12, hz(cx + 1.5) + 0.72), 0.14, M_blue, name='knee'))
chars.append(limb((cx + 1.5, -0.12, hz(cx + 1.5) + 0.72), (cx + 1.95, -0.12, hz(cx + 1.9) + 0.52), 0.13, M_blue, 'leg2b'))
chars.append(sphere((cx + 2.07, -0.12, hz(cx + 1.9) + 0.50), 0.16, M_brown, (1.4, 0.8, 0.9), 'shoe2'))
# arm holding the phone at the chest
chars.append(limb((cx + 0.55, -0.22, hz(cx + 0.55) + 0.50), (cx + 0.78, -0.50, hz(cx + 0.78) + 0.55), 0.1, M_blue, 'arm_a'))
chars.append(limb((cx + 0.78, -0.50, hz(cx + 0.78) + 0.55), (cx + 0.46, -0.58, hz(cx + 0.46) + 0.80), 0.09, M_blue, 'arm_b'))
chars.append(sphere((cx + 0.43, -0.60, hz(cx + 0.43) + 0.86), 0.09, M_white, name='hand'))
ph = box((cx + 0.40, -0.67, hz(cx + 0.40) + 0.95), (0.075, 0.012, 0.125), M_phone, rot=(0, 0, math.radians(-12)), name='phone')
chars.append(ph)
coll = bpy.data.collections.new('char'); sc.collection.children.link(coll)
for o in chars:
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o)

# ---------- valley: layered emission hills (aerial perspective), trees, houses
def hills(y, zbase, amp, col, seed, w=140, emit=1.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=2, size=1); o = bpy.context.object
    for v in o.data.vertices:
        x = v.co.x * w; t = (v.co.y + 0.5)
        h = 0
        for k, (f, a) in enumerate(((0.05, 1.0), (0.13, 0.45), (0.31, 0.18))):
            h += a * math.sin(x * f + seed * 3 + k * 1.7)
        v.co = (x, y, zbase + (amp * (0.55 + 0.45 * h)) * t)
    o.rotation_euler = (0, 0, 0); assign(o, mat('hill%d' % seed, col, 1.0, emit)); bpy.ops.object.shade_smooth()
    return o
hills(90, -4, 18, lin('#8E4B42'), 1)
hills(130, -4, 26, lin('#B2634A'), 2)
hills(190, -4, 36, lin('#D98A55'), 3)
hills(270, -4, 44, lin('#F1A861'), 4)
# mid valley ground (lit)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 70, -1.2)); g = bpy.context.object; g.scale = (200, 160, 1); assign(g, mat('ground', lin('#55402C'), 1.0))
M_tree = mat('tree', lin('#6A5A34'), 1.0, 0.35); M_trunk = mat('trunk', lin('#4B3020'), 1.0)
for i in range(55):
    x = random.uniform(-30, 30); y = random.uniform(16, 70); s = random.uniform(0.8, 1.6) * (1 + y / 60)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.1 * s, location=(x, y, -1.2 + 1.7 * s), segments=16, ring_count=8)
    t = bpy.context.object; t.scale = (1, 1, 1.35); assign(t, M_tree); bpy.ops.object.shade_smooth()
    if random.random() < 0.3:
        bpy.ops.mesh.primitive_cone_add(radius1=0.7 * s, depth=3.6 * s, location=(x + 1.4, y + 0.6, -1.2 + 1.8 * s)); assign(bpy.context.object, M_tree)
M_wall = [mat('wall%d' % i, lin(c), 0.9, 0.3) for i, c in enumerate(('#C9553C', '#E6C48A', '#B8472E', '#D9A066'))]
M_rf = mat('rf', lin('#6B3350'), 0.9)
for i in range(16):
    x = random.uniform(-40, 40); y = random.uniform(18, 70); w_ = random.uniform(1.6, 2.6); h_ = random.uniform(1.4, 2.4)
    if abs(x) < 4 and y < 14: continue
    box((x, y, -1.2 + h_ / 2), (w_ / 2, w_ / 2, h_ / 2), random.choice(M_wall), name='house')
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w_ * 0.78, depth=1.1, location=(x, y, -1.2 + h_ + 0.55), rotation=(0, 0, math.radians(45))); assign(bpy.context.object, M_rf)
# near house on the right (as in the reference)
box((9.0, 6, 0.6), (1.4, 1.6, 1.6), M_wall[0], name='nearhouse')
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.6, depth=1.3, location=(9.0, 6, 2.85), rotation=(0, 0, math.radians(45))); assign(bpy.context.object, M_rf)

# ---------- sky + sun (backlit, low), haze via volume-free fog in world
w = bpy.data.worlds.new('world'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mp = nt.nodes.new('ShaderNodeMapRange'); cr = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs['Value'])
mp.inputs['From Min'].default_value = 0.5; mp.inputs['From Max'].default_value = 1.0
nt.links.new(mp.outputs['Result'], cr.inputs['Fac'])
cr.color_ramp.elements[0].color = (*lin('#FFC27A'), 1); cr.color_ramp.elements[0].position = 0.0
cr.color_ramp.elements[1].color = (*lin('#F29A6E'), 1); cr.color_ramp.elements[1].position = 1.0
e = cr.color_ramp.elements.new(0.45); e.color = (*lin('#F7B07A'), 1)
bgn = nt.nodes.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = 1.1; outn = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(cr.outputs['Color'], bgn.inputs['Color']); nt.links.new(bgn.outputs['Background'], outn.inputs['Surface']); sc.world = w
# sun lamp from behind (long shadows toward the camera) + big soft glow disc
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 5.5; sun.data.color = lin('#FF9A4A'); sun.data.angle = math.radians(4)
sun.rotation_euler = Vector((0.12, -1, -0.16)).normalized().to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(0, -3, 6)); fill = bpy.context.object; fill.data.energy = 220; fill.data.size = 8; fill.data.color = lin('#9DB4FF')
fill.rotation_euler = (0, 0, 0)
bpy.ops.object.light_add(type='SPOT', location=(-3.5, 4.0, 3.2)); rim = bpy.context.object; rim.data.energy = 900; rim.data.color = lin('#FFB070'); rim.data.spot_size = math.radians(60)
rim.rotation_euler = (Vector((0.0,0.0,1.1)) - rim.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_uv_sphere_add(radius=24, location=(-14, 330, 12), segments=32, ring_count=16); disc = bpy.context.object
disc.data.materials.append(mat('sunglow', lin('#FFF1C8'), 1.0, 6.0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=80, location=(-14, 340, 6), segments=32, ring_count=16); glow = bpy.context.object
gm = mat('glow2', lin('#FFC27A'), 1.0, 3.0); glow.data.materials.append(gm); glow.visible_shadow = False

# ---------- camera with depth of field
bpy.ops.object.camera_add(location=(0.9, -6.4, 1.75)); cam = bpy.context.object; sc.camera = cam
tgt = Vector((0.0, 0.0, 1.75)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 34; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length; cam.data.dof.aperture_fstop = 2.8

# ---------- outline (Freestyle) only on the character collection
sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 1.5 * (W / 540)
vl = sc.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings; ls = fs.linesets.new('ink')
ls.select_by_collection = True; ls.collection = coll; ls.select_by_visibility = True
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
ls.linestyle.color = (0.07, 0.05, 0.08); ls.linestyle.thickness = 1.7; ls.linestyle.color = (0.03, 0.02, 0.04)
bpy.ops.render.render(write_still=True)
