"""Rooftop hammock at golden hour: 3D world in Blender (Cycles CPU), the flat pilot as a camera-facing billboard
with an animated texture (frames from char_frames.py) that casts a real shadow on the hammock cloth.

  python scene3d.py --chars DIR --out DIR [--w 540 --h 960 --samples 24 --frames 1-264 --step 1]
Writes DIR/w_####.png (frame numbers from 1). Every value is a function of the frame number (timeline.py)."""
import bpy, math, sys, os, random, argparse
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('--chars', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=540); ap.add_argument('--h', type=int, default=960)
ap.add_argument('--samples', type=int, default=24); ap.add_argument('--frames', default='1-264'); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--blend', default=''); ap.add_argument('--charpass', action='store_true')
A = ap.parse_args(argv)
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A.samples
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = A.w, A.h
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.fps = TL.FPS; sc.frame_start = 1; sc.frame_end = TL.FRAMES
sc.render.film_transparent = False


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def mat(name, col, rough=0.9, emit=0.0, noise=0.0, scale=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough
    if noise:  # colour variation so nothing is one clean fill
        tx = n.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 6
        cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); cr.color_ramp.elements[1].color = (*[min(1, c * (1 + noise)) for c in col], 1)
        l.new(tx.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], bs.inputs['Base Color'])
    else:
        bs.inputs['Base Color'].default_value = (*col, 1)
    if emit:
        bs.inputs['Emission Color'].default_value = (*col, 1); bs.inputs['Emission Strength'].default_value = emit
    return m


def assign(o, m): o.data.materials.clear(); o.data.materials.append(m)


def box(loc, size, m, rot=(0, 0, 0), name='b', bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = size; o.rotation_euler = rot; o.name = name; assign(o, m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True); md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2
    return o


def limb(a, b, r, m, name='l', verts=16):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=verts)
    o = bpy.context.object; o.name = name; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); assign(o, m); return o


SUN_DIR = Vector((-0.20, 1.0, 0.055)).normalized()   # toward the sun: low, behind-left
HAZE = lin('#F4B27A')
GZ = -14.0  # valley floor: the roof is a tall building

# ------------------------------------------------------------------ roof (foreground), parapet, chimney pots
M_roof = mat('roof', lin('#6A3E4C'), 0.32, noise=0.18, scale=9)   # tar sheet with a little sheen catches the sun
M_par = mat('par', lin('#4A2C3A'), 0.8, noise=0.12)
M_wall = mat('wallfront', lin('#5B4434'), 0.9, noise=0.15)
M_pot = mat('pot', lin('#2E2228'), 0.7)
box((0, 0, -0.5), (6, 4.2, 0.5), M_roof, name='roof')
box((0, 0, (GZ - 1.0) / 2), (5.9, 4.1, -(GZ + 1.0) / 2), M_wall, name='building')
box((0, -4.05, 0.18), (6.15, 0.15, 0.18), M_par, name='parapet_front', bevel=0.03)
box((-6.05, 0, 0.18), (0.15, 4.2, 0.18), M_par, name='parapet_l', bevel=0.03); box((6.05, 0, 0.18), (0.15, 4.2, 0.18), M_par, name='parapet_r', bevel=0.03)
for i in range(7):  # parapet coping panels (rhythm on the edge, like the reference)
    box((-5.2 + i * 1.75, -4.22, -0.35), (0.6, 0.03, 0.22), M_par, name='panel')
for x, y in ((-3.6, -2.4), (3.4, -3.0), (4.4, -0.9), (-4.6, 1.8)):
    bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.25, depth=0.42, location=(x, y, 0.21), vertices=24); assign(bpy.context.object, M_pot)

for i in range(9):  # tar-sheet seams and a skylight: the roof is a material, not a fill
    box((-5.4 + i * 1.35, 0, 0.004), (0.025, 4.1, 0.004), M_par, name='roofseam')
box((3.2, 1.6, 0.18), (0.7, 0.5, 0.18), M_par, name='roofskylight', bevel=0.03)
box((3.2, 1.6, 0.37), (0.6, 0.4, 0.02), mat('glassroof', lin('#E9B888'), 0.15), name='roofskyglass')
# group the building: turned so its front edge runs diagonally toward the camera on the right (as in the reference)
bld = bpy.data.objects.new('building_grp', None); sc.collection.objects.link(bld)
for o in list(sc.objects):
    if o.name.startswith(('roof', 'building', 'parapet', 'panel', 'Cone')) and o is not bld:
        o.parent = bld
bld.location = (-0.6, 2.0, 0); bld.rotation_euler = (0, 0, math.radians(-14))
# lower building in front-left: facade with arched windows, a step down
M_fac = mat('facade', lin('#5E6A3C'), 0.85, noise=0.15); M_arch = mat('arch', lin('#C46A32'), 0.6, 0.6)
box((-6.5, -7.5, -6.0), (4.0, 2.6, 3.4), M_fac, name='lowbld')
box((-6.5, -7.5, -2.55), (4.1, 2.7, 0.1), M_par, name='lowroof')
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.07, location=(-8.0 + i * 1.6, -10.12, -4.3)); r = bpy.context.object; r.rotation_euler = (math.radians(90), 0, 0); r.scale = (1, 1.3, 1); assign(r, M_arch)
# ------------------------------------------------------------------ poles + braces
M_wood = mat('wood', lin('#6E3B26'), 0.75, noise=0.25, scale=14)
for x in (-1.85, 1.85):
    limb((x, 0.0, 0.0), (x, 0.0, 2.05), 0.075, M_wood, 'pole')
    s = 1 if x < 0 else -1
    limb((x, 0.0, 0.0), (x - s * 0.55, -0.35, 0.0), 0.045, M_wood, 'foot')
    limb((x - s * 0.5, 0.25, 0.0), (x, 0.0, 0.85), 0.04, M_wood, 'brace')
    limb((x - s * 0.5, -0.3, 0.0), (x, 0.0, 0.85), 0.04, M_wood, 'brace2')

# ------------------------------------------------------------------ hammock: deep sling, stripes along its length, swings
RING = 1.70
swing = bpy.data.objects.new('swing', None); sc.collection.objects.link(swing); swing.location = (0, 0, RING)


def zh(x): return RING - 0.66 * (1 - (x / 1.62) ** 2)


bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=16, size=1); hm = bpy.context.object; hm.name = 'hammock'
for v in hm.data.vertices:
    u = v.co.x * 2; w = v.co.y * 2            # -1..1
    x = u * 1.62; open_ = max(0.0, 1 - u * u) ** 0.5
    y = w * 0.52 * (0.18 + 0.82 * open_)
    v.co = (x, y, zh(x) + 0.50 * (w * w) * open_ - RING)
hm.parent = swing
md = hm.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.025
md2 = hm.modifiers.new('sub', 'SUBSURF'); md2.levels = 1; md2.render_levels = 1
bpy.ops.object.shade_smooth()
mh = bpy.data.materials.new('hamm'); mh.use_nodes = True; nt = mh.node_tree; bs = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'FRACT'
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3.2
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
stripes = [('#E2492C', 0.0), ('#F29A33', 0.22), ('#2C3E7A', 0.42), ('#E2492C', 0.50), ('#F6C04A', 0.66), ('#2E7A5A', 0.78), ('#E86A8A', 0.86)]
cr.color_ramp.elements[0].color = (*lin(stripes[0][0]), 1); cr.color_ramp.elements[1].color = (*lin(stripes[1][0]), 1); cr.color_ramp.elements[1].position = stripes[1][1]
for c, p in stripes[2:]:
    e = cr.color_ramp.elements.new(p); e.color = (*lin(c), 1)
nt.links.new(tc.outputs['UV'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], mul.inputs[0]); nt.links.new(mul.outputs[0], mth.inputs[0]); nt.links.new(mth.outputs[0], cr.inputs['Fac'])
nt.links.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.95
bs.inputs['Sheen Weight'].default_value = 0.4
# light through the cloth: a little subsurface-like translucency via transmission-free trick: mix with translucent
tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.25
nt.links.new(cr.outputs['Color'], tr.inputs['Color'])
outn = nt.nodes['Material Output']; nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], outn.inputs['Surface'])
assign(hm, mh)
M_rope = mat('rope', lin('#D8B98A'), 0.9); M_ring = mat('ring', lin('#2A2228'), 0.4)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.014, location=(sx * 1.80, 0, RING))
    r = bpy.context.object; r.rotation_euler = (math.radians(90), 0, 0); assign(r, M_ring)
    for k in range(5):  # fan of cords from ring to the gathered cloth end
        yy = (k - 2) * 0.05
        o = limb((sx * 1.76, 0, 0), (sx * 1.58, yy, zh(1.58) - RING + 0.02 * abs(k - 2)), 0.008, M_rope, 'cord', 6); o.parent = swing

# ------------------------------------------------------------------ the pilot: billboard with animated texture
CW, CH = 2.55, 2.55 * 730 / 1230
bpy.ops.mesh.primitive_plane_add(size=1); bb = bpy.context.object; bb.name = 'pilot'
bb.scale = (CW, CH, 1); bpy.ops.object.transform_apply(scale=True)
bb.rotation_euler = (0, 0, math.radians(9)); bpy.ops.object.transform_apply(rotation=True)   # roll: legs ride up the hammock's rising end
bb.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True)   # normal -> -Y (camera)
bb.location = (0.02, 0.14, 0.95 + CH / 2 - RING); bb.parent = swing
con = bb.constraints.new('DAMPED_TRACK'); con.track_axis = 'TRACK_NEGATIVE_Y'
mp = bpy.data.materials.new('pilot'); mp.use_nodes = True; nt = mp.node_tree; nt.nodes.clear()
img = bpy.data.images.load(os.path.join(os.path.abspath(A.chars), 'c_0001.png')); img.source = 'SEQUENCE'
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
tx.image_user.frame_duration = TL.FRAMES; tx.image_user.frame_start = 1; tx.image_user.frame_offset = 0; tx.image_user.use_auto_refresh = True
tint = nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs['Fac'].default_value = 1.0; tint.inputs['Color2'].default_value = (1.0, 0.87, 0.74, 1)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
trn = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tx.outputs['Color'], tint.inputs['Color1']); nt.links.new(tint.outputs['Color'], em.inputs['Color'])
nt.links.new(tx.outputs['Alpha'], mix.inputs['Fac']); nt.links.new(trn.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o_.inputs['Surface'])
assign(bb, mp)
bb.visible_diffuse = False; bb.visible_glossy = False
# phone light: small green point light that pulses with the buzz (lights the cloth around the phone)
bpy.ops.object.light_add(type='POINT', location=(0.28, -0.25, 1.95 - RING)); pl = bpy.context.object; pl.parent = swing
pl.data.color = lin('#57F59A'); pl.data.shadow_soft_size = 0.05

# ------------------------------------------------------------------ valley: layered ridges with aerial perspective, trees, houses
def ridge(y, zbase, amp, col, seed, w=180, emit=1.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=2, size=1); o = bpy.context.object
    for v in o.data.vertices:
        x = v.co.x * w; t = (v.co.y + 0.5); h = 0
        for k, (f, a) in enumerate(((0.035, 1.0), (0.09, 0.42), (0.23, 0.15), (0.6, 0.04))):
            h += a * math.sin(x * f + seed * 3 + k * 1.7)
        lift = 0.5 + 0.5 * math.tanh((x + 10) / 40)   # mountains rise to the right, low on the sun side (as in the reference)
        v.co = (x, y, zbase + (amp * (0.30 + 0.45 * h) * (0.35 + 0.9 * lift)) * t)
    m = mat('ridge%d' % seed, col, 1.0, emit); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c * 0.2 for c in col], 1)
    assign(o, m); bpy.ops.object.shade_smooth(); return o


ridge(110, GZ, 26, lin('#B05E48'), 1, emit=0.85)
ridge(160, GZ, 40, lin('#C97455'), 2, emit=0.95)
ridge(230, GZ, 56, lin('#E39460'), 3, emit=1.05)
ridge(320, GZ, 66, lin('#F3B06E'), 4, emit=1.12)
# haze cards between the layers (transparent emission): the air thickens with distance
def haze_card(y, z0, z1, alpha, col=HAZE, strength=1.15):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, (z0 + z1) / 2)); o = bpy.context.object
    o.scale = (400, (z1 - z0), 1); o.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new('haze%d' % int(y)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (alpha, alpha, alpha, 1); ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False
    return o


haze_card(95, GZ, 2, 0.55); haze_card(140, GZ, 6, 0.6); haze_card(200, GZ, 14, 0.65); haze_card(290, GZ, 20, 0.7)
haze_card(60, GZ, -6, 0.5); haze_card(30, GZ, -9, 0.3)
# valley floor
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 90, GZ)); g = bpy.context.object; g.scale = (400, 200, 1); assign(g, mat('ground', lin('#7A5634'), 1.0, noise=0.2, scale=0.05))
M_tree = mat('tree', lin('#6E5C30'), 1.0, 0.2, noise=0.15, scale=2); M_tree2 = mat('tree2', lin('#5A5030'), 1.0, 0.15)
for i in range(110):
    x = random.uniform(-55, 55); y = random.uniform(10, 85); s = random.uniform(0.8, 1.5) * (1 + y / 70)
    if abs(x) < 7 and y < 16: continue
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0 * s, location=(x, y, GZ + 1.9 * s), subdivisions=2)
    t = bpy.context.object; t.scale = (1, 1, 1.3); assign(t, M_tree); bpy.ops.object.shade_smooth()
    limb((x, y, GZ), (x, y, GZ + 1.2 * s), 0.12 * s, M_tree2, 'trunk', 6)
    if random.random() < 0.28:  # cypresses, as in the reference
        bpy.ops.mesh.primitive_cone_add(radius1=0.55 * s, depth=4.4 * s, location=(x + 1.6, y + 0.8, GZ + 2.2 * s), vertices=10); assign(bpy.context.object, M_tree2)
for i in range(9):  # hedgerows
    y = random.uniform(18, 70); x = random.uniform(-40, 30)
    box((x, y, GZ + 0.3), (random.uniform(3, 8), 0.5, 0.35), M_tree2, name='hedge')
M_walls = [mat('wall%d' % i, lin(c), 0.9, 0.15) for i, c in enumerate(('#C9553C', '#E6C48A', '#B8472E', '#D9A066'))]
M_rf = mat('rf', lin('#6B3350'), 0.9)
for i in range(22):
    x = random.uniform(-50, 50); y = random.uniform(16, 80); w_ = random.uniform(1.6, 2.8); h_ = random.uniform(1.4, 2.6)
    if abs(x) < 6 and y < 20: continue
    box((x, y, GZ + h_ / 2), (w_ / 2, w_ / 2, h_ / 2), random.choice(M_walls), name='house')
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w_ * 0.78, depth=1.1, location=(x, y, GZ + h_ + 0.55), rotation=(0, 0, math.radians(45))); assign(bpy.context.object, M_rf)
# near brick house on the right with windows (as in the reference)
M_brick = mat('brick', lin('#B5452F'), 0.85, noise=0.2, scale=6); M_win = mat('win', lin('#F1E2C8'), 0.5, 0.4)
box((8.6, 5.5, (GZ + 1.8) / 2), (1.6, 1.8, (1.8 - GZ) / 2), M_brick, name='nearhouse')
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.9, depth=1.5, location=(8.6, 5.5, 2.55), rotation=(0, 0, math.radians(45))); assign(bpy.context.object, M_rf)
for r in range(3):
    for c in range(3):
        box((7.4 + c * 0.75, 3.68, 0.9 - r * 1.0), (0.18, 0.02, 0.3), M_win, name='window')

# ------------------------------------------------------------------ sky: warm gradient + soft sun halo burnt toward the sun
w = bpy.data.worlds.new('world'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); nv = nt.nodes.new('ShaderNodeVectorMath'); nv.operation = 'NORMALIZE'
dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = SUN_DIR
sp = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], nv.inputs[0]); nt.links.new(nv.outputs[0], dt.inputs[0]); nt.links.new(nv.outputs[0], sp.inputs[0])
# vertical gradient
mp_ = nt.nodes.new('ShaderNodeMapRange'); mp_.inputs['From Min'].default_value = -0.05; mp_.inputs['From Max'].default_value = 0.8
nt.links.new(sp.outputs['Z'], mp_.inputs['Value'])
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (*lin('#FFC88A'), 1); cr.color_ramp.elements[1].color = (*lin('#E8906E'), 1)
e = cr.color_ramp.elements.new(0.25); e.color = (*lin('#F8B27C'), 1)
nt.links.new(mp_.outputs['Result'], cr.inputs['Fac'])
# halo: wide soft glow + tight core
def powr(src, p):
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MAXIMUM'; m1.inputs[1].default_value = 0.0; nt.links.new(src, m1.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'POWER'; m2.inputs[1].default_value = p; nt.links.new(m1.outputs[0], m2.inputs[0]); return m2.outputs[0]
wide = powr(dt.outputs['Value'], 6.0); mid = powr(dt.outputs['Value'], 60.0); core = powr(dt.outputs['Value'], 2500.0)
def addc(col_in, fac, color, k):
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = k; nt.links.new(fac, mm.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'ADD'; mx.inputs['Color2'].default_value = (*color, 1)
    nt.links.new(mm.outputs[0], mx.inputs['Fac']); nt.links.new(col_in, mx.inputs['Color1']); return mx.outputs['Color']
c1 = addc(cr.outputs['Color'], wide, lin('#FFB070'), 0.55)
c2 = addc(c1, mid, lin('#FFE0A8'), 1.2)
c3 = addc(c2, core, (1.0, 0.97, 0.85), 14.0)
bgn = nt.nodes.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = 1.0; outn = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(c3, bgn.inputs['Color']); nt.links.new(bgn.outputs['Background'], outn.inputs['Surface']); sc.world = w
# sun lamp: from behind-left, very low -> long shadows toward the camera, warm
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 4.2; sun.data.color = lin('#FF9C55'); sun.data.angle = math.radians(1.5)
sun.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler()
# cool sky fill from above (shadow side reads violet, as in the reference)
bpy.ops.object.light_add(type='SUN'); fill = bpy.context.object; fill.data.energy = 0.55; fill.data.color = lin('#8E8CD8'); fill.data.angle = math.radians(40)
fill.rotation_euler = Vector((0.3, -0.4, 1.0)).normalized().to_track_quat('Z', 'Y').to_euler()

# ------------------------------------------------------------------ camera: one move, crane down + push, eased, never reverses
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 30; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
SUBJ = Vector((0.1, 0.0, 1.62))
P0, T0 = Vector((1.5, -9.0, 7.4)), Vector((-5.0, 80.0, 12.0))     # high, looking at the sun and the valley
P1, T1 = Vector((1.5, -5.0, 3.3)), Vector((-0.15, 0.6, 1.10))      # down at the roof, medium-wide on the hammock
P2 = Vector((0.80, -3.45, 2.62))                                   # slow push in to a medium shot of the pilot


def cam_at(f):
    t = (f - 1) / TL.FPS
    a = 1 - (1 - TL.clamp(t / 4.6)) ** 2.4   # crane 0-4.6 s: already moving on frame 1 (hook), lands softly
    b = TL.inout((t - 3.6) / 7.4)            # push 3.6-11 s, overlaps the crane so the camera never stops
    arc = math.sin(math.pi * a) * Vector((0.5, 0.0, 0.4))   # arc, not a straight line
    pos = P0.lerp(P1, a) + (P2 - P1) * b + arc
    tgt = T0.lerp(T1, 1 - (1 - TL.clamp(t / 4.0)) ** 2.2) + Vector((0.04, -0.25, 0.12)) * b
    return pos, tgt


fr = [int(v) for v in A.frames.split('-')]
for f in range(1, TL.FRAMES + 1):
    p, tg = cam_at(f)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.dof.focus_distance = (SUBJ - p).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
    t = (f - 1) / TL.FPS
    # hammock swing: gentle sine + a kick when the pilot startles (reaction), damped
    ang = 3.2 * math.sin(2 * math.pi * t / TL.SWING_PERIOD) + 6.0 * TL.settle(t - TL.T_WIDE, 0.9, 1.6) * (t >= TL.T_WIDE)
    swing.rotation_euler = (math.radians(ang), 0, 0); swing.keyframe_insert('rotation_euler', frame=f)
    pl.data.energy = 6.0 if TL.buzzing(t) else 0.0; pl.data.keyframe_insert('energy', frame=f)
for o in (cam, swing):
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        except AttributeError:
            pass

# soft front key from the upper left: casts the pilot's shadow onto the far side of the sling (contact with the cloth)
bpy.ops.object.light_add(type='AREA', location=(-2.2, -3.6, 4.6)); key = bpy.context.object
key.data.energy = 420; key.data.size = 0.9; key.data.color = lin('#FFC9A0')
key.rotation_euler = (Vector((0.1, 0.2, 1.4)) - key.location).to_track_quat('-Z', 'Y').to_euler()

if A.charpass:  # crisp pilot layer at full size: only the billboard, the hammock cuts it (holdout), alpha out
    keep = {'pilot', 'swing', 'hammock', sc.camera.name}
    for o in sc.objects:
        if o.name not in keep and o.type != 'CAMERA':
            o.hide_render = True
    hold = bpy.data.materials.new('hold'); hold.use_nodes = True; nt = hold.node_tree; nt.nodes.clear()
    hn = nt.nodes.new('ShaderNodeHoldout'); on = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(hn.outputs[0], on.inputs['Surface'])
    assign(hm, hold)
    sc.render.film_transparent = True; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    sc.cycles.samples = A.samples; sc.render.image_settings.color_mode = 'RGBA'
    cam.data.dof.use_dof = False

if A.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend))
os.makedirs(A.out, exist_ok=True)
import time
for f in range(fr[0], fr[-1] + 1, A.step):
    sc.frame_set(f); sc.render.filepath = os.path.join(os.path.abspath(A.out), ('c_' if A.charpass else 'w_') + f'{f:04d}.png')
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)
