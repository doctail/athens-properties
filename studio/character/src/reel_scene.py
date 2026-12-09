"""Reel "DO NOT PRESS": the 3D world in Blender (Cycles, GPU OptiX -> CUDA fallback, or CPU for local checks).
Park at golden hour (from scene3d.py) + pedestal with the red button and its DO NOT PRESS plaque, a flipping park
board (SUNNY PARK / VISITOR #1,000,000), confetti cannons, falling leaves, volumetric god rays, depth of field.
Nico = camera-facing billboard (Z-locked) with the per-frame sprite from reel_frames.py.
Everything is set per frame from reel_timeline.py (no keyframes): camera, focus, props, particles.

  python -u reel_scene.py --sprites DIR --out DIR [--w 1080 --h 1920 --samples 512 --device GPU|CPU --volume 1
                          --frames 1-240 | --frames 1,21,41 --timing timing.json]
Log: [build] lines for the phases and the device, [frame] n/240 secondi=x per frame. Writes DIR/w_####.png."""
import bpy, math, sys, os, random, argparse, json, time, subprocess
import numpy as np
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL

T_START = time.time()
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('--sprites', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
ap.add_argument('--samples', type=int, default=512); ap.add_argument('--noise', type=float, default=0.01)
ap.add_argument('--device', default='GPU'); ap.add_argument('--volume', type=int, default=1)
ap.add_argument('--frames', default=f'1-{TL.FRAMES}'); ap.add_argument('--timing', default='')
ap.add_argument('--font', default=os.path.join(TL.ASSETS, 'InterDisplay-Black.otf'))
A = ap.parse_args()
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'


# ------------------------------------------------------------------ device: OptiX -> CUDA -> (CPU only if asked)
def setup_device():
    if A.device.upper() == 'CPU':
        sc.cycles.device = 'CPU'
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        print('[build] dispositivo: CPU (solo prova locale)', flush=True); return 'CPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = typ
        except TypeError:
            print(f'[build] {typ} non disponibile in questo bpy', flush=True); continue
        try: prefs.refresh_devices()
        except AttributeError: prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == typ]
        if not gpus:
            print(f'[build] nessun dispositivo {typ}', flush=True); continue
        for d in prefs.devices: d.use = (d.type == typ)
        sc.cycles.device = 'GPU'
        try: sc.cycles.denoiser = 'OPTIX' if typ == 'OPTIX' else 'OPENIMAGEDENOISE'
        except Exception: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        try: sc.cycles.denoising_use_gpu = True
        except Exception: pass
        print(f'[build] dispositivo: {typ} ' + ', '.join(d.name for d in gpus) + f' | denoiser {sc.cycles.denoiser}', flush=True)
        return typ
    print('ERRORE: GPU non usata (nessun dispositivo OPTIX o CUDA visto da Cycles). Controlla nvidia-smi e i driver.', flush=True)
    sys.exit(3)


DEVICE = setup_device()
sc.cycles.samples = A.samples
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = A.noise
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.volume_bounces = 0; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.sample_clamp_indirect = 8.0; sc.cycles.blur_glossy = 1.0
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = A.w, A.h
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 15
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.fps = TL.FPS; sc.frame_start = 1; sc.frame_end = TL.FRAMES
print('[build] costruzione scena: inizio', flush=True)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def mat(name, col, rough=0.9, emit=0.0, noise=0.0, scale=4.0, bump=0.0, bscale=30.0, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if coat:
        try: bs.inputs['Coat Weight'].default_value = coat
        except KeyError: pass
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


def box(loc, size, m, name='box', bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.name = name; assign(o, m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 3
    return o


FONT = bpy.data.fonts.load(A.font) if os.path.exists(A.font) else None


def text3d(body, loc, size, m, rot=(90, 0, 0), extrude=0.004, align='CENTER', parent=None):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    if FONT: cu.font = FONT
    o = bpy.data.objects.new('txt', cu); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(v) for v in rot); o.data.materials.append(m)
    if parent: o.parent = parent
    return o


SUN_DIR = Vector((-0.22, 1.0, 0.13)).normalized()   # toward the sun: low, behind-left (backlight)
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
    flat = max(0.0, 1 - max(abs(y - 0.6), 0) / 2.2) if abs(x) < 4 else max(0.0, 1 - abs(y) / 1.6)
    v.co.z = (0.18 * math.sin(x * 0.35 + 1.1) * math.sin(y * 0.4) + 0.10 * math.sin(x * 0.9 - y * 0.6)) * (1 - flat) * min(1, max(0, y + 2) / 3) + max(0, y - 10) * 0.03
assign(g, M_ground); bpy.ops.object.shade_smooth()
M_far = mat('farfield', lin('#86A24A'), 1.0, noise=0.15, scale=0.2)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 120, 0.3)); gf = bpy.context.object; gf.scale = (420, 170, 1); assign(gf, M_far)

# ------------------------------------------------------------------ trees, bushes, flowers, grass, bench, lamp
M_leaf = mat('leaf', lin('#4E7F3A'), 0.9, noise=0.25, scale=3, bump=0.4, bscale=12)
M_leaf2 = mat('leaf2', lin('#6E9A3E'), 0.9, noise=0.25, scale=3, bump=0.4, bscale=12)
M_bark = mat('bark', lin('#6A4A3A'), 0.9, noise=0.2, scale=8)


def tree(x, y, s, m):
    limb((x, y, 0), (x, y, 1.5 * s), 0.10 * s, M_bark, 'trunk', 8)
    blob((x, y, 2.1 * s), (1.0 * s, 1.0 * s, 0.95 * s), m, 'crown', 2)
    blob((x + 0.55 * s, y + 0.2 * s, 1.75 * s), (0.62 * s, 0.6 * s, 0.58 * s), m, 'crown', 2)
    blob((x - 0.5 * s, y - 0.1 * s, 1.85 * s), (0.58 * s, 0.6 * s, 0.55 * s), m, 'crown', 2)


for (x, y, s) in ((-3.8, 3.2, 1.25), (3.6, 4.5, 1.4), (6.5, 2.6, 1.1), (-6.2, 6.5, 1.5), (-1.2, 7.5, 1.6), (-1.8, 13, 1.7), (8.5, 10, 1.8), (2.6, 9.5, 1.5)):
    tree(x, y, s, M_leaf if (x * 7 + y) % 2 < 1 else M_leaf2)
for i in range(26):
    x = random.uniform(-35, 35); y = random.uniform(16, 60)
    if abs(x) < 4 and y < 20: continue
    tree(x, y, random.uniform(1.4, 2.4), M_leaf if i % 2 else M_leaf2)
M_bush = mat('bush', lin('#5A8A3C'), 0.9, noise=0.3, scale=5, bump=0.3, bscale=15)
for (x, y, s) in ((-2.6, 1.5, 0.45), (2.4, 1.7, 0.5), (4.6, 1.2, 0.35), (-5.0, 2.0, 0.6), (-1.2, -1.4, 0.25), (-0.9, 2.4, 0.4), (2.0, 3.0, 0.35)):
    blob((x, y, 0.25 * s), (s * 1.4, s, s * 0.9), M_bush, 'bush', 2)
M_flw = mat('flower', lin('#F2645A'), 0.6, emit=0.15); M_flw2 = mat('flower2', lin('#FFE08A'), 0.6, emit=0.15)
for i in range(110):
    x = random.uniform(-6, 7); y = random.uniform(0.75, 4.5)
    if abs(x - TL.PED[0]) < 0.4 and abs(y - TL.PED[1]) < 0.4: continue
    blob((x, y, 0.07), (0.035, 0.035, 0.03), M_flw if i % 3 else M_flw2, 'flw', 1)
M_grass = mat('grassblade', lin('#7FA048'), 0.9, noise=0.3, scale=20)
bpy.ops.mesh.primitive_cone_add(radius1=0.008, depth=0.2, vertices=4); blade = bpy.context.object; blade.name = 'blade'; assign(blade, M_grass)
blade.location = (0, 0, -50)
for i in range(170):
    x = random.uniform(-6, 7); y = random.uniform(-1.8, 6)
    if abs(y) < 0.62: continue
    if abs(x - TL.PED[0]) < 0.3 and abs(y - TL.PED[1]) < 0.3: continue
    for k_ in range(random.randint(4, 7)):
        o = blade.copy(); sc.collection.objects.link(o)
        hgt = random.uniform(0.6, 1.4)
        o.location = (x + random.uniform(-0.05, 0.05), y + random.uniform(-0.05, 0.05), 0.1 * hgt)
        o.rotation_euler = (random.uniform(-0.45, 0.45), random.uniform(-0.4, 0.4), 0); o.scale = (1, 1, hgt)
M_wood = mat('wood', lin('#B0703C'), 0.7, noise=0.15, scale=12); M_iron = mat('iron', lin('#3F4660'), 0.5)
BX, BY = 2.2, 1.6
for k_ in range(3):
    box((BX, BY - 0.12 + 0.1 * k_, 0.45), (1.5, 0.08, 0.035), M_wood)
for k_ in range(2):
    box((BX, BY + 0.2, 0.62 + 0.13 * k_), (1.5, 0.035, 0.08), M_wood)
for sx in (-0.65, 0.65):
    limb((BX + sx, BY - 0.15, 0), (BX + sx, BY - 0.15, 0.45), 0.025, M_iron, 'bleg', 8)
    limb((BX + sx, BY + 0.2, 0), (BX + sx, BY + 0.2, 0.85), 0.025, M_iron, 'bleg', 8)
LX, LY = -2.0, 1.1
limb((LX, LY, 0), (LX, LY, 2.6), 0.04, M_iron, 'lamp', 10)
blob((LX, LY, 2.68), (0.13, 0.13, 0.16), mat('bulb', lin('#FFE3A8'), 0.3, emit=3.0), 'bulb', 2)
bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=0.14, location=(LX, LY, 2.85), vertices=12); assign(bpy.context.object, M_iron)

# ------------------------------------------------------------------ the pedestal, the red button, the plaque (text in the world)
M_stone = mat('stone', lin('#EDE3D3'), 0.6, noise=0.06, scale=9, bump=0.05, bscale=40)
M_red = mat('btnred', lin('#E8352B'), 0.18, coat=0.6)
M_ring = mat('ring', lin('#F2B630'), 0.35, metal=0.3)
M_plq = mat('plaque', lin('#C92A22'), 0.4)
M_white = mat('txtwhite', lin('#FFF8EC'), 0.5, emit=0.25)
M_ink = mat('txtink', lin('#2A1D17'), 0.6)
M_coral = mat('txtcoral', lin('#F2645A'), 0.5, emit=0.2)
px, py = TL.PED
box((px, py, TL.PED_H / 2), (0.30, 0.30, TL.PED_H), M_stone, 'pedestal', bevel=0.012)
box((px, py, TL.PED_H + 0.012), (0.36, 0.36, 0.024), M_stone, 'cap', bevel=0.008)
box((px, py, 0.02), (0.38, 0.38, 0.04), M_stone, 'foot', bevel=0.008)
bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.03, location=(px, py, TL.PED_H + 0.036), vertices=48)
ring = bpy.context.object; assign(ring, M_ring); bpy.ops.object.shade_smooth()
btn = blob((px, py, TL.PED_H + 0.05), (0.058, 0.058, 0.032), M_red, 'button', 4)
BTN_Z0 = btn.location.z
m_btn = bpy.data.materials['btnred']; btn_bs = m_btn.node_tree.nodes['Principled BSDF']
btn_bs.inputs['Emission Color'].default_value = (*lin('#FF3B2E'), 1)
plq = box((px, py - 0.152, 0.36), (0.25, 0.008, 0.15), M_plq, 'plaque', bevel=0.004)
box((px, py - 0.150, 0.36), (0.27, 0.006, 0.17), M_ring, 'plaqueframe')
text3d('DO NOT', (px, py - 0.158, 0.395), 0.062, M_white, extrude=0.002)
text3d('PRESS', (px, py - 0.158, 0.330), 0.062, M_white, extrude=0.002)

# ------------------------------------------------------------------ the park board: SUNNY PARK, flips to VISITOR #1,000,000
M_board = mat('board', lin('#FBF1DC'), 0.5); M_frame = mat('frame', lin('#2A9D8F'), 0.45)
bx, by, bz = TL.BOARD
for sx in (-1.45, 1.45):
    limb((bx + sx, by + 0.05, 0), (bx + sx, by + 0.05, bz + 0.45), 0.055, M_iron, 'pole', 12)
board = bpy.data.objects.new('board_pivot', None); sc.collection.objects.link(board); board.location = (bx, by, bz)
bo = box((0, 0, 0), (3.2, 0.08, 1.4), M_board, 'boardpanel', bevel=0.01); bo.parent = board
for (dz, h) in ((0.74, 0.09), (-0.74, 0.09)):
    f_ = box((0, 0, dz), (3.32, 0.10, h), M_frame, 'bframe'); f_.parent = board
for dx in (-1.64, 1.64):
    f_ = box((dx, 0, 0), (0.09, 0.10, 1.57), M_frame, 'bframe'); f_.parent = board
text3d('SUNNY', (0, -0.045, 0.26), 0.50, M_frame, extrude=0.012, parent=board)
text3d('PARK', (0, -0.045, -0.26), 0.50, M_ink, extrude=0.012, parent=board)
text3d('VISITOR', (0, 0.045, -0.28), 0.46, M_ink, rot=(-90, 0, 0), extrude=0.012, parent=board)
text3d('#1,000,000', (0, 0.045, 0.24), 0.44, M_coral, rot=(-90, 0, 0), extrude=0.014, parent=board)
bulbs = []
M_bulb = mat('bulbs', lin('#FFE6A0'), 0.3, emit=0.0)
bulb_bs = M_bulb.node_tree.nodes['Principled BSDF']
for i in range(16):
    xx = -1.5 + 3.0 * i / 15
    for zz in (0.81, -0.81):
        b_ = blob((xx, 0.0, zz), (0.03, 0.03, 0.03), M_bulb, 'bulb', 1); b_.parent = board

# ------------------------------------------------------------------ mountains + haze cards + sky (from scene3d.py)
def ridge(y, zbase, amp, col, seed, w=260, emit=1.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=2, size=1); o = bpy.context.object
    for v in o.data.vertices:
        x = v.co.x * w; t = (v.co.y + 0.5); h = 0
        for k, (fq, a) in enumerate(((0.03, 1.0), (0.08, 0.45), (0.21, 0.18), (0.55, 0.05))):
            h += a * abs(math.sin(x * fq + seed * 3 + k * 1.7)) ** 0.9
        v.co = (x, y, zbase + amp * (0.25 + 0.55 * h) * t)
    m = mat('ridge%d' % seed, col, 1.0, emit); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c * 0.25 for c in col], 1)
    assign(o, m); bpy.ops.object.shade_smooth(); o.visible_shadow = False; return o


ridge(120, -2, 14, lin('#9FAF8A'), 1, emit=0.85); ridge(170, -2, 24, lin('#B9BE98'), 2, emit=0.95)
ridge(240, -2, 34, lin('#DCC7A2'), 3, emit=1.03); ridge(330, -2, 44, lin('#F2CFA8'), 4, emit=1.10)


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
bpy.ops.object.light_add(type='SUN'); fill = bpy.context.object; fill.data.energy = 1.1; fill.data.color = lin('#C4B4E4'); fill.data.angle = math.radians(45)
fill.rotation_euler = Vector((0.3, -0.5, 1.0)).normalized().to_track_quat('Z', 'Y').to_euler()
# warm rim/key on the pedestal side so the macro reads (small area light)
bpy.ops.object.light_add(type='AREA', location=(px - 0.9, py - 1.0, 1.2)); key = bpy.context.object
key.data.energy = 25; key.data.size = 0.8; key.data.color = lin('#FFD2A0')
key.rotation_euler = (Vector((px, py, 0.4)) - key.location).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ god rays: a low-density volume around the action
if A.volume:
    vb = box((0, 4, 3.5), (26, 22, 7), None, 'godrays')
    mv = bpy.data.materials.new('vol'); mv.use_nodes = True; nt = mv.node_tree; nt.nodes.clear()
    pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.035
    pv.inputs['Anisotropy'].default_value = 0.6; pv.inputs['Color'].default_value = (*lin('#FFE2BC'), 1)
    on = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(pv.outputs[0], on.inputs['Volume'])
    vb.data.materials.clear(); vb.data.materials.append(mv); vb.visible_shadow = False
    sc.cycles.volume_step_rate = 2.0; sc.cycles.volume_max_steps = 256

# ------------------------------------------------------------------ particles: confetti (5 cannons + rain) and falling leaves, one mesh each
rng = np.random.default_rng(11)
CONF_COLS = ['#F2645A', '#FFD25A', '#2A9D8F', '#FBF7EE', '#7FB2F0', '#F29CC2']
srcs = [TL.BTN] + TL.CANNONS
NB = 140 * len(srcs); NR = 1100; NC = NB + NR
c_src = np.repeat(np.arange(len(srcs)), 140)
S0 = np.array([srcs[i] for i in c_src], float)
th = rng.uniform(0, 2 * np.pi, NB); el = np.radians(rng.uniform(60, 88, NB)); sp = rng.uniform(4.5, 8.5, NB)
V0 = np.stack([np.cos(th) * np.cos(el), np.sin(th) * np.cos(el), np.sin(el)], -1) * sp[:, None]
DEL = rng.uniform(0, 0.10, NB)
R0 = np.stack([rng.uniform(-2.0, 2.6, NR), rng.uniform(-1.7, 3.6, NR), rng.uniform(0.4, 5.5, NR)], -1)
FL = rng.uniform(0, 6.28, (NC, 4)); FW = rng.uniform(3, 8, (NC, 3)); FALL = rng.uniform(0.35, 0.7, NC)
SIZE = rng.uniform(0.7, 1.3, NC)


def quads_mesh(name, n, cols, emit=0.15):
    me = bpy.data.meshes.new(name)
    verts = np.zeros((n * 4, 3)); faces = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]
    me.from_pydata(verts.tolist(), [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for i, c in enumerate(cols):
        m = mat(f'{name}{i}', lin(c), 0.5, emit=emit); m.use_backface_culling = False
        try: m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.0
        except KeyError: pass
        o.data.materials.append(m)
    idx = rng.integers(0, len(cols), n)
    o.data.polygons.foreach_set('material_index', idx.astype(np.int32)); o.data.update()
    o.visible_shadow = True
    return o


conf = quads_mesh('confetti', NC, CONF_COLS)
LEAF_N = 40
leaves = quads_mesh('leaves', LEAF_N, ['#C9822F', '#E0A33A', '#9C6A2A', '#7FA048'], emit=0.05)
LF0 = np.stack([rng.uniform(-3.5, 3.5, LEAF_N), rng.uniform(-1.8, 3.0, LEAF_N), rng.uniform(0, 3.6, LEAF_N)], -1)
LFP = rng.uniform(0, 6.28, (LEAF_N, 4))


def orient(ph, w, t):
    a = ph[:, 0] + w[:, 0] * t; b = ph[:, 1] + w[:, 1] * t
    u = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1)
    v0 = np.stack([-np.sin(a), np.cos(a) * np.cos(b), np.cos(a) * np.sin(b)], -1)
    c2 = ph[:, 2] + w[:, 2] * t
    v = v0 * np.cos(c2)[:, None] + np.cross(u, v0) * np.sin(c2)[:, None]
    return u, v


def confetti_pos(t):
    tb = t - TL.T_BOOM
    P = np.full((NC, 3), -50.0)
    if tb < 0: return P, None
    # bursts: velocity relaxes (drag) toward a slow fall
    tt = np.maximum(0.0, tb - DEL); k = 2.6
    vt = np.array([0.15, 0.05, -0.55])
    Pb = S0 + vt * tt[:, None] + (V0 - vt) * ((1 - np.exp(-k * tt)) / k)[:, None]
    Pb[:, 0] += 0.06 * np.sin(FW[:NB, 0] * tt + FL[:NB, 0]) * (tt > 0.3)
    Pb[:, 1] += 0.06 * np.sin(FW[:NB, 1] * tt + FL[:NB, 1]) * (tt > 0.3)
    Pb[tb < DEL] = (-50, -50, -50)
    P[:NB] = Pb
    # rain: falls in the action area (hidden by the white flash when it appears)
    Pr = R0 + np.stack([0.05 * np.sin(FW[NB:, 0] * tb + FL[NB:, 0]), 0.05 * np.sin(FW[NB:, 1] * tb + FL[NB:, 1]), -FALL[NB:] * tb], -1)
    P[NB:] = Pr
    landed = P[:, 2] < 0.004
    P[landed, 2] = 0.004
    return P, landed


def update_quads(o, P, u, v, a, b, flat=None):
    if flat is not None and flat.any():
        u[flat] = (1, 0, 0); v[flat] = (0, 1, 0)
    A_ = u * a[:, None]; B_ = v * b[:, None]
    V = np.stack([P - A_ - B_, P + A_ - B_, P + A_ + B_, P - A_ + B_], 1).reshape(-1, 3)
    o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update()


def particles(t):
    P, landed = confetti_pos(t)
    u, v = orient(FL, FW, t)
    update_quads(conf, P, u, v, 0.014 * SIZE, 0.009 * SIZE, landed)
    z = (LF0[:, 2] - 0.32 * t) % 3.6
    LP = np.stack([LF0[:, 0] + 0.25 * np.sin(1.3 * t + LFP[:, 0]) + 0.08 * t, LF0[:, 1] + 0.12 * np.sin(1.1 * t + LFP[:, 1]), z + 0.02], -1)
    lu, lv = orient(LFP, np.full((LEAF_N, 3), 1.6), t)
    update_quads(leaves, LP, lu, lv, np.full(LEAF_N, 0.045), np.full(LEAF_N, 0.026))


# ------------------------------------------------------------------ POV arm (sleeve + mitten), only in Nico's POV shot
M_teal = mat('sleeve', lin('#2A9D8F'), 0.7); M_mit = mat('mitten', lin('#FBF7EE'), 0.6)
bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.0, vertices=24); arm = bpy.context.object; arm.name = 'povarm'; assign(arm, M_teal)
bpy.ops.object.shade_smooth()
mit = blob((0, 0, 0), (0.032, 0.032, 0.028), M_mit, 'mitten', 3)

# ------------------------------------------------------------------ Nico billboard (Z-locked to the camera) + contact shadow
BW, BH = 1.5 * 700 / 900, 1.5
FEET = 0.683
bpy.ops.mesh.primitive_plane_add(size=1); bb = bpy.context.object; bb.name = 'nico'
bb.scale = (BW, BH, 1); bpy.ops.object.transform_apply(scale=True)
bb.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(rotation=True)
con = bb.constraints.new('LOCKED_TRACK'); con.track_axis = 'TRACK_NEGATIVE_Y'; con.lock_axis = 'LOCK_Z'
mp = bpy.data.materials.new('nico'); mp.use_nodes = True; nt = mp.node_tree; nt.nodes.clear()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.interpolation = 'Cubic'; tx.extension = 'CLIP'
tint = nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs['Fac'].default_value = 1.0; tint.inputs['Color2'].default_value = (1.0, 0.93, 0.86, 1)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
trn = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tx.outputs['Color'], tint.inputs['Color1']); nt.links.new(tint.outputs['Color'], em.inputs['Color'])
nt.links.new(tx.outputs['Alpha'], mix.inputs['Fac']); nt.links.new(trn.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o_.inputs['Surface'])
assign(bb, mp); bb.visible_diffuse = False; bb.visible_glossy = False
try: mp.surface_render_method = 'BLENDED'
except Exception: pass
bpy.ops.mesh.primitive_plane_add(size=1); cs = bpy.context.object; cs.name = 'contact'; cs.scale = (0.50, 0.24, 1)
mc = bpy.data.materials.new('contact'); mc.use_nodes = True; nt = mc.node_tree; nt.nodes.clear()
tcn = nt.nodes.new('ShaderNodeTexCoord'); grd = nt.nodes.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'
mpg = nt.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (2.0, 2.0, 2.0); mpg.inputs['Location'].default_value = (-1.0, -1.0, -1.0)
rmp = nt.nodes.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (0, 0, 0, 1); rmp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1); rmp.color_ramp.elements[1].position = 0.6
dk = nt.nodes.new('ShaderNodeBsdfDiffuse'); dk.inputs['Color'].default_value = (*lin('#5B4A7A'), 1)
trn2 = nt.nodes.new('ShaderNodeBsdfTransparent'); mx2 = nt.nodes.new('ShaderNodeMixShader'); on2 = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tcn.outputs['Generated'], mpg.inputs['Vector']); nt.links.new(mpg.outputs['Vector'], grd.inputs['Vector']); nt.links.new(grd.outputs['Fac'], rmp.inputs['Fac'])
nt.links.new(rmp.outputs['Color'], mx2.inputs['Fac']); nt.links.new(trn2.outputs[0], mx2.inputs[1]); nt.links.new(dk.outputs[0], mx2.inputs[2]); nt.links.new(mx2.outputs[0], on2.inputs['Surface'])
assign(cs, mc); cs.visible_shadow = False

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
con.target = cam      # the billboard turns (around Z only) to face the camera
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = 0.02; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_blades = 6
SPR = os.path.abspath(A.sprites)
_img = [None, None]


def set_sprite(f):
    path = os.path.join(SPR, f'c_{f:04d}.png')
    if _img[1] == path: return
    im = bpy.data.images.load(path); im.alpha_mode = 'STRAIGHT'
    old = _img[0]; tx.image = im; _img[0] = im; _img[1] = path
    if old is not None: bpy.data.images.remove(old)


def apply(f):
    """set the whole world for frame f (1-based)"""
    fr = f - 1; t = fr / TL.FPS
    c = TL.cam(fr)
    p = Vector(c['pos']); g = Vector(c['tgt'])
    q = (g - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(c['roll']))
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cam.data.lens = c['lens']; cam.data.dof.aperture_fstop = c['fstop']
    cam.data.dof.focus_distance = max(0.05, (Vector(c['focus']) - p).length)
    shot = TL.shot_of(t)
    vis = TL.nico_visible(t)
    nx = TL.nico_x(fr)
    bb.hide_render = not vis; cs.hide_render = not vis
    if vis:
        set_sprite(f); bb.location = (nx, 0.0, FEET); cs.location = (nx + 0.03, 0.02, 0.006)
    # button
    tr, glow = TL.button_press(t)
    btn.location.z = BTN_Z0 + tr
    btn_bs.inputs['Emission Strength'].default_value = glow
    # POV arm
    pov = shot == 3
    arm.hide_render = not pov; mit.hide_render = not pov
    if pov:
        fwd = (g - p).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
        sh = p + right * 0.13 - up * 0.22 - fwd * 0.02
        hd = Vector(TL.pov_hand(t))
        d = hd - sh
        arm.location = (sh + hd) / 2; arm.scale = (1, 1, d.length)
        arm.rotation_mode = 'QUATERNION'; arm.rotation_quaternion = d.to_track_quat('Z', 'Y')
        mit.location = hd
    # board flip + bulbs blink after the flip
    board.rotation_euler = (math.radians(TL.board_flip(t)), 0, 0)
    bulb_bs.inputs['Emission Color'].default_value = (*lin('#FFE6A0'), 1)
    bulb_bs.inputs['Emission Strength'].default_value = 0.0 if t < TL.T_FLIP + 0.3 else (6.0 if int(t * 6) % 2 else 2.0)
    particles(t)
    sc.frame_current = f


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


def device_test():
    """tiny render of a real frame: a failed GPU kernel load gives an empty image -> OptiX falls back to CUDA, else ERRORE"""
    global DEVICE
    if DEVICE == 'CPU': return
    rx, ry, ns, dn = sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.use_denoising
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.use_denoising = 108, 192, 4, False
    path = os.path.join(os.path.abspath(A.out), '_devtest.png')
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for attempt in range(2):
        apply(min(120, TL.FRAMES)); sc.render.filepath = path
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        ok = False
        if os.path.exists(path):
            im = bpy.data.images.load(path); px_ = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im)
            ok = float(px_.mean()) > 0.02
        print(f'[build] prova dispositivo {DEVICE}: {"ok" if ok else "immagine vuota"} in {time.time() - t0:.1f} s', flush=True)
        if ok: break
        if DEVICE == 'OPTIX':
            prefs.compute_device_type = 'CUDA'
            try: prefs.refresh_devices()
            except AttributeError: prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == 'CUDA']
            for d in prefs.devices: d.use = (d.type == 'CUDA')
            if gpus:
                DEVICE = 'CUDA'; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
                print('[build] dispositivo: ripiego su CUDA ' + ', '.join(d.name for d in gpus), flush=True); continue
        print('ERRORE: GPU non usata (la prova di render su GPU e\' fallita)', flush=True); sys.exit(3)
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.use_denoising = rx, ry, ns, dn
    if os.path.exists(path): os.remove(path)


os.makedirs(A.out, exist_ok=True)
apply(1)
T_BUILD = time.time() - T_START
print(f'[build] costruzione scena: {T_BUILD:.1f} s ({len(sc.objects)} oggetti, volume={A.volume}, {A.w}x{A.h}, samples={A.samples})', flush=True)
device_test()
os.makedirs(A.out, exist_ok=True)
frames = parse_frames(A.frames)
times = []
print(f'[build] render: inizio {len(frames)} fotogrammi', flush=True)
for n_, f in enumerate(frames, 1):
    apply(f)
    sc.render.filepath = os.path.join(os.path.abspath(A.out), f'w_{f:04d}.png')
    t0 = time.time(); bpy.ops.render.render(write_still=True); dt_ = time.time() - t0
    times.append(dt_)
    print(f'[frame] {f}/{TL.FRAMES} secondi={dt_:.2f} ({n_}/{len(frames)})', flush=True)
    if n_ == 2 and DEVICE != 'CPU':
        try:
            q = subprocess.run(['nvidia-smi', '--query-gpu=name,utilization.gpu,memory.used', '--format=csv,noheader'],
                               capture_output=True, text=True, timeout=10).stdout.strip()
            print(f'[build] gpu in uso: {q}', flush=True)
        except Exception as ex:
            print(f'[build] nvidia-smi non leggibile: {ex}', flush=True)
if A.timing:
    json.dump(dict(device=DEVICE, build_s=T_BUILD, frame_s=times, frames=frames, w=A.w, h=A.h, samples=A.samples, volume=A.volume),
              open(A.timing, 'w'))
print(f'[build] render: fine, {sum(times):.1f} s', flush=True)
