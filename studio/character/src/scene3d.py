"""Small park at golden hour: 3D world in Blender (Cycles CPU); Nico is a camera-facing billboard with an
image-sequence texture (char_frames.py), keyed along x by the foot-locked walk (walk.json), casting a real shadow.

  python scene3d.py --chars DIR --out DIR [--w 720 --h 1280 --samples 12 --frames 1-264 --step 1] [--charpass]
Writes DIR/w_####.png (or c_####.png with --charpass: only Nico, alpha). Every value is a function of the frame."""
import bpy, math, sys, os, random, argparse, json, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('--chars', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=720); ap.add_argument('--h', type=int, default=1280)
ap.add_argument('--samples', type=int, default=12); ap.add_argument('--frames', default='1-264'); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--charpass', action='store_true'); ap.add_argument('--list', default='')
A = ap.parse_args(argv)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A.samples
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1
sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = A.w, A.h
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.fps = TL.FPS; sc.frame_start = 1; sc.frame_end = TL.FRAMES


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def mat(name, col, rough=0.9, emit=0.0, noise=0.0, scale=4.0, bump=0.0, bscale=30.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough
    if noise:
        tx = n.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 6
        cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); cr.color_ramp.elements[1].color = (*[min(1, c * (1 + noise)) for c in col], 1)
        l.new(tx.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], bs.inputs['Base Color'])
    else:
        bs.inputs['Base Color'].default_value = (*col, 1)
    if bump:
        tb = n.new('ShaderNodeTexNoise'); tb.inputs['Scale'].default_value = bscale; tb.inputs['Detail'].default_value = 8
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        l.new(tb.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], bs.inputs['Normal'])
    if emit:
        bs.inputs['Emission Color'].default_value = (*col, 1); bs.inputs['Emission Strength'].default_value = emit
    return m


def assign(o, m): o.data.materials.clear(); o.data.materials.append(m)


def limb(a, b, r, m, name='l', verts=12):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=verts)
    o = bpy.context.object; o.name = name; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); assign(o, m); return o


def blob(loc, scale, m, name='blob', sub=3, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, location=loc, subdivisions=sub); o = bpy.context.object
    o.scale = scale; o.name = name; assign(o, m)
    if smooth: bpy.ops.object.shade_smooth()
    return o


SUN_DIR = Vector((-0.22, 1.0, 0.13)).normalized()   # toward the sun: low, behind-left, in frame
HAZE = lin('#F7C99A')

# ------------------------------------------------------------------ park ground: grass with a sand path baked into one material
M_ground = bpy.data.materials.new('ground'); M_ground.use_nodes = True
nt = M_ground.node_tree; n = nt.nodes; L = nt.links; bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.95
tco = n.new('ShaderNodeTexCoord'); sxyz = n.new('ShaderNodeSeparateXYZ'); L.new(tco.outputs['Object'], sxyz.inputs[0])
ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sxyz.outputs['Y'], ab.inputs[0])
nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4; L.new(tco.outputs['Object'], nz.inputs['Vector'])
ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.25; ad.inputs[2].default_value = -0.12
L.new(nz.outputs['Fac'], ad.inputs[0])
sm = n.new('ShaderNodeMath'); sm.operation = 'ADD'; L.new(ab.outputs[0], sm.inputs[0]); L.new(ad.outputs[0], sm.inputs[1])
mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.50; mr.inputs['From Max'].default_value = 0.62
L.new(sm.outputs[0], mr.inputs['Value'])
ng = n.new('ShaderNodeTexNoise'); ng.inputs['Scale'].default_value = 7; ng.inputs['Detail'].default_value = 8; L.new(tco.outputs['Object'], ng.inputs['Vector'])
cg = n.new('ShaderNodeValToRGB'); cg.color_ramp.elements[0].color = (*lin('#5E8A3A'), 1); cg.color_ramp.elements[1].color = (*lin('#A7C25A'), 1)
L.new(ng.outputs['Fac'], cg.inputs['Fac'])
cs_ = n.new('ShaderNodeValToRGB'); cs_.color_ramp.elements[0].color = (*lin('#E3A877'), 1); cs_.color_ramp.elements[1].color = (*lin('#F4CB98'), 1)
L.new(ng.outputs['Fac'], cs_.inputs['Fac'])
mx_ = n.new('ShaderNodeMixRGB'); L.new(mr.outputs['Result'], mx_.inputs['Fac']); L.new(cs_.outputs['Color'], mx_.inputs['Color1']); L.new(cg.outputs['Color'], mx_.inputs['Color2'])
L.new(mx_.outputs['Color'], bs.inputs['Base Color'])
tb = n.new('ShaderNodeTexNoise'); tb.inputs['Scale'].default_value = 60; tb.inputs['Detail'].default_value = 6; L.new(tco.outputs['Object'], tb.inputs['Vector'])
bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(tb.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=140, y_subdivisions=90, size=1, location=(0, 0, 0)); g = bpy.context.object; g.name = 'ground'
g.scale = (60, 40, 1); g.location = (0, 14, 0); bpy.ops.object.transform_apply(scale=True, location=True)
for v in g.data.vertices:
    x, y = v.co.x, v.co.y
    flat = max(0.0, 1 - abs(y) / 1.6)
    v.co.z = (0.18 * math.sin(x * 0.35 + 1.1) * math.sin(y * 0.4) + 0.10 * math.sin(x * 0.9 - y * 0.6)) * (1 - flat) * min(1, max(0, y + 2) / 3) + max(0, y - 10) * 0.03
assign(g, M_ground); bpy.ops.object.shade_smooth()
M_far = mat('farfield', lin('#86A24A'), 1.0, noise=0.15, scale=0.2)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 120, 0.3)); gf = bpy.context.object; gf.scale = (420, 170, 1); assign(gf, M_far)

# ------------------------------------------------------------------ round trees, bushes, flowers, grass tufts, bench, lamp post
M_leaf = mat('leaf', lin('#4E7F3A'), 0.9, noise=0.25, scale=3, bump=0.4, bscale=12)
M_leaf2 = mat('leaf2', lin('#6E9A3E'), 0.9, noise=0.25, scale=3, bump=0.4, bscale=12)
M_bark = mat('bark', lin('#6A4A3A'), 0.9, noise=0.2, scale=8)


def tree(x, y, s, m):
    limb((x, y, 0), (x, y, 1.5 * s), 0.10 * s, M_bark, 'trunk', 8)
    blob((x, y, 2.1 * s), (1.0 * s, 1.0 * s, 0.95 * s), m, 'crown', 2)
    blob((x + 0.55 * s, y + 0.2 * s, 1.75 * s), (0.62 * s, 0.6 * s, 0.58 * s), m, 'crown', 2)
    blob((x - 0.5 * s, y - 0.1 * s, 1.85 * s), (0.58 * s, 0.6 * s, 0.55 * s), m, 'crown', 2)


for (x, y, s) in ((-3.8, 3.2, 1.25), (3.6, 4.5, 1.4), (6.5, 2.6, 1.1), (-6.2, 6.5, 1.5), (0.9, 9.0, 1.6), (-1.8, 13, 1.7), (8.5, 10, 1.8)):
    tree(x, y, s, M_leaf if (x * 7 + y) % 2 < 1 else M_leaf2)
for i in range(26):
    x = random.uniform(-35, 35); y = random.uniform(16, 60)
    if abs(x) < 4 and y < 20: continue
    tree(x, y, random.uniform(1.4, 2.4), M_leaf if i % 2 else M_leaf2)
M_bush = mat('bush', lin('#5A8A3C'), 0.9, noise=0.3, scale=5, bump=0.3, bscale=15)
for (x, y, s) in ((-2.6, 1.5, 0.45), (2.4, 1.7, 0.5), (4.6, 1.2, 0.35), (-5.0, 2.0, 0.6), (1.2, -1.3, 0.22), (-0.2, 2.6, 0.4)):
    blob((x, y, 0.25 * s), (s * 1.4, s, s * 0.9), M_bush, 'bush', 2)
M_flw = mat('flower', lin('#F2645A'), 0.6, emit=0.15); M_flw2 = mat('flower2', lin('#FFE08A'), 0.6, emit=0.15)
for i in range(70):
    x = random.uniform(-6, 7); y = random.uniform(0.75, 4.5)
    blob((x, y, 0.07), (0.035, 0.035, 0.03), M_flw if i % 3 else M_flw2, 'flw', 1)
M_grass = mat('grassblade', lin('#7FA048'), 0.9, noise=0.3, scale=20)
bpy.ops.mesh.primitive_cone_add(radius1=0.008, depth=0.2, vertices=4); blade = bpy.context.object; blade.name = 'blade'; assign(blade, M_grass)
blade.location = (0, 0, -50)
for i in range(120):
    x = random.uniform(-6, 7); y = random.uniform(-1.6, 6)
    if abs(y) < 0.66: continue
    for k_ in range(random.randint(4, 7)):
        o = blade.copy(); sc.collection.objects.link(o)
        hgt = random.uniform(0.6, 1.4)
        o.location = (x + random.uniform(-0.05, 0.05), y + random.uniform(-0.05, 0.05), 0.1 * hgt)
        o.rotation_euler = (random.uniform(-0.45, 0.45), random.uniform(-0.4, 0.4), 0); o.scale = (1, 1, hgt)
M_wood = mat('wood', lin('#B0703C'), 0.7, noise=0.15, scale=12); M_iron = mat('iron', lin('#3F4660'), 0.5)
BX, BY = 1.45, 1.35   # bench behind the path
for k_ in range(3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, BY - 0.12 + 0.1 * k_, 0.45)); o = bpy.context.object; o.scale = (1.5, 0.08, 0.035); assign(o, M_wood)
for k_ in range(2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, BY + 0.2, 0.62 + 0.13 * k_)); o = bpy.context.object; o.scale = (1.5, 0.035, 0.08); assign(o, M_wood)
for sx in (-0.65, 0.65):
    limb((BX + sx, BY - 0.15, 0), (BX + sx, BY - 0.15, 0.45), 0.025, M_iron, 'bleg', 8)
    limb((BX + sx, BY + 0.2, 0), (BX + sx, BY + 0.2, 0.85), 0.025, M_iron, 'bleg', 8)
LX, LY = -2.9, 1.1   # lamp post
limb((LX, LY, 0), (LX, LY, 2.6), 0.04, M_iron, 'lamp', 10)
blob((LX, LY, 2.68), (0.13, 0.13, 0.16), mat('bulb', lin('#FFE3A8'), 0.3, emit=3.0), 'bulb', 2)
bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=0.14, location=(LX, LY, 2.85), vertices=12); assign(bpy.context.object, M_iron)

# ------------------------------------------------------------------ the paper plane (keyed along timeline.plane_at)
me = bpy.data.meshes.new('plane_m')
V = [(0.27, 0, 0), (-0.21, 0.17, 0.02), (-0.21, -0.17, 0.02), (-0.21, 0, 0), (-0.21, 0, -0.07)]
me.from_pydata(V, [], [(0, 1, 3), (0, 3, 2), (0, 3, 4)]); me.update()
paper = bpy.data.objects.new('paperplane', me); sc.collection.objects.link(paper)
M_paper = mat('paper', lin('#FFFFFF'), 0.6, emit=0.6)
pm = bpy.data.materials['paper']; pm.use_backface_culling = False; paper.data.materials.append(M_paper)
paper.visible_shadow = True

# ------------------------------------------------------------------ mountains: layered ridges with aerial perspective + haze cards
def ridge(y, zbase, amp, col, seed, w=260, emit=1.0, snowline=None):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=2, size=1); o = bpy.context.object
    for v in o.data.vertices:
        x = v.co.x * w; t = (v.co.y + 0.5); h = 0
        for k, (fq, a) in enumerate(((0.03, 1.0), (0.08, 0.45), (0.21, 0.18), (0.55, 0.05))):
            h += a * abs(math.sin(x * fq + seed * 3 + k * 1.7)) ** 0.9
        v.co = (x, y, zbase + amp * (0.25 + 0.55 * h) * t)
    m = mat('ridge%d' % seed, col, 1.0, emit); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c * 0.25 for c in col], 1)
    assign(o, m); bpy.ops.object.shade_smooth(); o.visible_shadow = False; return o


ridge(120, -2, 14, lin('#9FAF8A'), 1, emit=0.85)
ridge(170, -2, 24, lin('#B9BE98'), 2, emit=0.95)
ridge(240, -2, 34, lin('#DCC7A2'), 3, emit=1.03)
ridge(330, -2, 44, lin('#F2CFA8'), 4, emit=1.10)


def haze_card(y, z0, z1, alpha, col=HAZE, strength=1.15):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, (z0 + z1) / 2)); o = bpy.context.object
    o.scale = (500, (z1 - z0), 1); o.rotation_euler = (math.radians(90), 0, 0)
    m = bpy.data.materials.new('haze%d' % int(y)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp_ = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (alpha, alpha, alpha, 1); ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    trn = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tc.outputs['Generated'], sp_.inputs[0]); nt.links.new(sp_.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mx.inputs['Fac']); nt.links.new(trn.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False
    return o


haze_card(100, -2, 6, 0.5); haze_card(150, -2, 12, 0.6); haze_card(210, -2, 20, 0.65); haze_card(300, -2, 28, 0.7)
haze_card(60, -2, 2.5, 0.45); haze_card(28, -2, 1.2, 0.30)

# ------------------------------------------------------------------ sky: warm gradient + sun halo
w = bpy.data.worlds.new('world'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); nv = nt.nodes.new('ShaderNodeVectorMath'); nv.operation = 'NORMALIZE'
dt = nt.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; dt.inputs[1].default_value = SUN_DIR
sp_ = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], nv.inputs[0]); nt.links.new(nv.outputs[0], dt.inputs[0]); nt.links.new(nv.outputs[0], sp_.inputs[0])
mp_ = nt.nodes.new('ShaderNodeMapRange'); mp_.inputs['From Min'].default_value = -0.02; mp_.inputs['From Max'].default_value = 0.7
nt.links.new(sp_.outputs['Z'], mp_.inputs['Value'])
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (*lin('#FFD8A0'), 1); cr.color_ramp.elements[1].color = (*lin('#7FA6CC'), 1)
e = cr.color_ramp.elements.new(0.22); e.color = (*lin('#FCC596'), 1)
e = cr.color_ramp.elements.new(0.55); e.color = (*lin('#C9B8B6'), 1)
nt.links.new(mp_.outputs['Result'], cr.inputs['Fac'])


def powr(src, p):
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MAXIMUM'; m1.inputs[1].default_value = 0.0; nt.links.new(src, m1.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'POWER'; m2.inputs[1].default_value = p; nt.links.new(m1.outputs[0], m2.inputs[0]); return m2.outputs[0]


def addc(col_in, fac, color, k):
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = k; nt.links.new(fac, mm.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'ADD'; mx.inputs['Color2'].default_value = (*color, 1)
    nt.links.new(mm.outputs[0], mx.inputs['Fac']); nt.links.new(col_in, mx.inputs['Color1']); return mx.outputs['Color']


c1 = addc(cr.outputs['Color'], powr(dt.outputs['Value'], 6.0), lin('#FFB476'), 0.55)
c2 = addc(c1, powr(dt.outputs['Value'], 60.0), lin('#FFE2AA'), 1.2)
c3 = addc(c2, powr(dt.outputs['Value'], 2500.0), (1.0, 0.97, 0.86), 14.0)
bgn = nt.nodes.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = 1.0; outn = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(c3, bgn.inputs['Color']); nt.links.new(bgn.outputs['Background'], outn.inputs['Surface']); sc.world = w
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.data.energy = 5.0; sun.data.color = lin('#FFA25C'); sun.data.angle = math.radians(1.5)
sun.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler()
bpy.ops.object.light_add(type='SUN'); fill = bpy.context.object; fill.data.energy = 1.0; fill.data.color = lin('#C4B4E4'); fill.data.angle = math.radians(45)
fill.rotation_euler = Vector((0.3, -0.5, 1.0)).normalized().to_track_quat('Z', 'Y').to_euler()

# ------------------------------------------------------------------ Dave: billboard, keyed along x by the foot-locked walk
J = json.load(open(os.path.join(os.path.abspath(A.chars), 'walk.json')))
X0 = -2.2
BW, BH = 1.5 * 700 / 900, 1.5
bpy.ops.mesh.primitive_plane_add(size=1); bb = bpy.context.object; bb.name = 'nico'
bb.scale = (BW, BH, 1); bpy.ops.object.transform_apply(scale=True)
bb.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True)
con = bb.constraints.new('DAMPED_TRACK'); con.track_axis = 'TRACK_NEGATIVE_Y'
mp = bpy.data.materials.new('dave'); mp.use_nodes = True; nt = mp.node_tree; nt.nodes.clear()
img = bpy.data.images.load(os.path.join(os.path.abspath(A.chars), 'c_0001.png')); img.source = 'SEQUENCE'
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
tx.image_user.frame_duration = TL.FRAMES; tx.image_user.frame_start = 1; tx.image_user.frame_offset = 0; tx.image_user.use_auto_refresh = True
tint = nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs['Fac'].default_value = 1.0; tint.inputs['Color2'].default_value = (1.0, 0.9, 0.8, 1)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
trn = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tx.outputs['Color'], tint.inputs['Color1']); nt.links.new(tint.outputs['Color'], em.inputs['Color'])
nt.links.new(tx.outputs['Alpha'], mix.inputs['Fac']); nt.links.new(trn.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o_.inputs['Surface'])
assign(bb, mp)
bb.visible_diffuse = False; bb.visible_glossy = False
bpy.ops.mesh.primitive_plane_add(size=1); cs = bpy.context.object; cs.name = 'contact'; cs.scale = (0.62, 0.30, 1)
mc = bpy.data.materials.new('contact'); mc.use_nodes = True; nt = mc.node_tree; nt.nodes.clear()
tcn = nt.nodes.new('ShaderNodeTexCoord'); grd = nt.nodes.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'
mpg = nt.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (2.0, 2.0, 2.0); mpg.inputs['Location'].default_value = (-1.0, -1.0, -1.0)
rmp = nt.nodes.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (0, 0, 0, 1); rmp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1); rmp.color_ramp.elements[1].position = 0.6
dk = nt.nodes.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = (*lin('#5B4A7A'), 1)
trn2 = nt.nodes.new('ShaderNodeBsdfTransparent'); mx2 = nt.nodes.new('ShaderNodeMixShader'); on2 = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tcn.outputs['Generated'], mpg.inputs['Vector']); nt.links.new(mpg.outputs['Vector'], grd.inputs['Vector']); nt.links.new(grd.outputs['Fac'], rmp.inputs['Fac'])
nt.links.new(rmp.outputs['Color'], mx2.inputs['Fac']); nt.links.new(trn2.outputs[0], mx2.inputs[1]); nt.links.new(dk.outputs[0], mx2.inputs[2]); nt.links.new(mx2.outputs[0], on2.inputs['Surface'])
assign(cs, mc); cs.visible_shadow = False
FEET = 0.683   # canvas feet at 860/900 -> 0.683 m below the plane centre
HEAD_DX, HEAD_Z = 0.06, 0.90   # top of the head (world m) relative to the feet, side view at the stop


def dave_x(f):
    return X0 + J['x_units'][min(f - 1, TL.FRAMES - 1)] * J['unit_m']


# ------------------------------------------------------------------ camera: lateral follow with lag, then push in; shake on the trumpet
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 35; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8


def cam_at(f):
    t = (f - 1) / TL.FPS
    dx = dave_x(f)
    a = TL.inout(t / 5.6)
    cx = (-1.25) + (dave_x(TL.FRAMES) - 0.15 - (-1.25)) * a          # starts with Dave entering at the left edge
    b = TL.inout((t - 5.2) / 5.8)                                    # push in, never stops
    pos = Vector((cx + 0.05 * b, -3.35 + 1.25 * b, 0.78 - 0.12 * b))
    tgt = Vector((cx + 0.02, 6.0, 1.30 - 0.15 * b))
    if t >= TL.T_HIT:   # tiny decaying shake on the bonk
        k = math.exp(-(t - TL.T_HIT) * 7.0) * (t < TL.T_HIT + 0.7)
        pos += Vector((0.010 * math.sin(t * 61), 0, 0.008 * math.sin(t * 47 + 1))) * k
    return pos, tgt, dx


fr = [int(v) for v in A.frames.split('-')]
for f in range(1, TL.FRAMES + 1):
    p, tg, dx = cam_at(f)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.dof.focus_distance = (Vector((dx, 0, 0.7)) - p).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
    bb.location = (dx, 0.0, FEET); bb.keyframe_insert('location', frame=f)
    cs.location = (dx + 0.04, 0.02, 0.02); cs.keyframe_insert('location', frame=f)
    t = (f - 1) / TL.FPS
    hx = dave_x(f) + HEAD_DX
    pp = TL.plane_at(t, (hx, HEAD_Z))
    if pp is None:
        paper.location = (0, 0, -40); paper.rotation_euler = (0, 0, 0)
    else:
        paper.location = pp[:3]; paper.rotation_euler = (math.radians(pp[4]), math.radians(-14 if t < TL.T_HIT else 0), math.radians(pp[3]))
    paper.keyframe_insert('location', frame=f); paper.keyframe_insert('rotation_euler', frame=f)


def linear(o):
    ad = o.animation_data
    if not (ad and ad.action): return
    try:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    except AttributeError:
        try:
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        except Exception:
            pass


for o in (cam, bb, paper, cam.data, cs):
    linear(o)

if A.charpass:  # crisp Dave layer at full size: only the billboard, alpha out
    for o in sc.objects:
        if o.name not in ('nico',) and o.type != 'CAMERA':
            o.hide_render = True
    paper.hide_render = False; paper.is_holdout = True   # the plane in front of his head cuts the crisp layer
    sc.render.film_transparent = True; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    sc.cycles.samples = A.samples; sc.render.image_settings.color_mode = 'RGBA'
    cam.data.dof.use_dof = False
    tint.inputs['Color2'].default_value = (1.0, 0.95, 0.9, 1)

os.makedirs(A.out, exist_ok=True)
frames = [int(v) for v in A.list.split(',')] if A.list else list(range(fr[0], fr[-1] + 1, A.step))
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(os.path.abspath(A.out), ('c_' if A.charpass else 'w_') + f'{f:04d}.png')
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)
