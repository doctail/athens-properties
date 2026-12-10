"""Reel "DO NOT PRESS": the 3D world in Blender, rendered with a budget preset (reel_presets.py): Cycles (GPU OptiX ->
CUDA fallback, or CPU for local checks) or EEVEE (GPU through headless EGL; stops with ERRORE if it falls back to a
software renderer). Park at golden hour + pedestal with the red button and its DO NOT PRESS plaque, a flipping park board,
confetti cannons, falling leaves, camera depth of field. Nico is NOT in the 3D render: reel_post.py composites him per
frame (screen-sized sprite, depth-tested against this render), together with cheap screen-space god rays.
Everything is set per frame from reel_timeline.py (no keyframes): camera, focus, props, particles.
Output: DIR/w_####.exr (half float, layers Combined + Depth) = colour + planar depth for post and reprojection.

  python -u reel_scene.py --out DIR [--preset cy64] [--w 1080 --h 1920 --device GPU|CPU] [--frames 1-240 | 1,3,5]
                          [--timing timing.json]
  benchmark: --configs cy64v,cy64,cy32 (same engine): renders --frames with each preset into DIR/<preset>/, one warm-up
             render first; writes DIR/<preset>/timing.json
Log: [build] phases and device, [frame] n/240 secondi=x per frame."""
import bpy, math, sys, os, random, argparse, json, time, subprocess
import numpy as np
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_timeline as TL
from reel_presets import PRESETS

T_START = time.time()
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True); ap.add_argument('--preset', default='cy64'); ap.add_argument('--configs', default='')
ap.add_argument('--w', type=int, default=1080); ap.add_argument('--h', type=int, default=1920)
ap.add_argument('--samples', type=int, default=0); ap.add_argument('--device', default='GPU')
ap.add_argument('--frames', default=f'1-{TL.FRAMES}'); ap.add_argument('--timing', default='')
ap.add_argument('--font', default=os.path.join(TL.ASSETS, 'InterDisplay-Black.otf'))
ap.add_argument('--sprites', default='')   # ignored (Nico is composited in post); kept for old command lines
ap.add_argument('--world', default=os.environ.get('WORLD', 'q2'))   # world quality q1..q4 (reel_world.py)
ap.add_argument('--worlds', default='')    # benchmark: q1,q2,q3,q4 measured in one process (scene built at the highest)
ap.add_argument('--check', type=int, default=0)   # 1 = report objects under/over the terrain and exit
A = ap.parse_args(argv)
WORLDS = [int(w.strip().lstrip('q')) for w in (A.worlds or A.world).split(',') if w.strip()]
if any(w not in (1, 2, 3, 4) for w in WORLDS): print(f'ERRORE: livello mondo sconosciuto {A.worlds or A.world}', flush=True); sys.exit(2)
WMAX = max(WORLDS)
CONFIGS = [c for c in A.configs.split(',') if c] or [A.preset]
for c in CONFIGS:
    if c not in PRESETS: print(f'ERRORE: preset sconosciuto {c}', flush=True); sys.exit(2)
ENGINE = PRESETS[CONFIGS[0]]['engine']
if any(PRESETS[c]['engine'] != ENGINE for c in CONFIGS): print('ERRORE: --configs con motori diversi', flush=True); sys.exit(2)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES' if ENGINE == 'CYCLES' else 'BLENDER_EEVEE'
import reel_world as RWD
RWD.sc = sc


# ------------------------------------------------------------------ device: OptiX -> CUDA -> (CPU only if asked)
def setup_device():
    if ENGINE == 'EEVEE':
        print('[build] motore: EEVEE (GPU via EGL, controllo del renderer dopo il primo fotogramma)', flush=True); return 'EEVEE'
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
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = A.w, A.h
sc.view_layers[0].use_pass_z = True
IS = sc.render.image_settings
IS.media_type = 'MULTI_LAYER_IMAGE'; IS.file_format = 'OPEN_EXR_MULTILAYER'; IS.color_depth = '16'; IS.exr_codec = 'PIZ'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.fps = TL.FPS; sc.frame_start = 1; sc.frame_end = TL.FRAMES
sc.render.film_transparent = False
print('[build] costruzione scena: inizio', flush=True)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def mat(name, col, rough=0.9, emit=0.0, noise=0.0, scale=4.0, bump=0.0, bscale=30.0, metal=0.0, coat=0.0):
    return RWD.mat(name, col, rough, emit, noise, scale, bump, bscale, metal, coat)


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
M_wood = mat('wood', lin('#B0703C'), 0.7, noise=0.15, scale=12); M_iron = mat('iron', lin('#3F4660'), 0.5)
M_wood_v = RWD.vcol_mat('woodv', rough=0.7, noise=0.15, nscale=12); M_iron_v = RWD.vcol_mat('ironv', rough=0.5, noise=0.0)
sun = RWD.build(WMAX, M_ground, M_wood_v, M_iron_v, SUN_DIR, ENGINE)
print(f'[build] mondo: livelli fino a q{WMAX}, {len(RWD.OBJS)} oggetti del parco', flush=True)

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
# warm rim/key on the pedestal side so the macro reads (small area light)
bpy.ops.object.light_add(type='AREA', location=(px - 0.9, py - 1.0, 1.2)); key = bpy.context.object
key.data.energy = 25; key.data.size = 0.8; key.data.color = lin('#FFD2A0')
key.rotation_euler = (Vector((px, py, 0.4)) - key.location).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ god rays: optional low-density volume (presets with volume>0)
vb = box((0, 4, 3.5), (26, 22, 7), None, 'godrays')
mv = bpy.data.materials.new('vol'); mv.use_nodes = True; nt = mv.node_tree; nt.nodes.clear()
pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = 0.035
pv.inputs['Anisotropy'].default_value = 0.6; pv.inputs['Color'].default_value = (*lin('#FFE2BC'), 1)
on = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(pv.outputs[0], on.inputs['Volume'])
vb.data.materials.clear(); vb.data.materials.append(mv); vb.visible_shadow = False


def apply_preset(name):
    """engine settings of one preset (reel_presets.py); returns the preset dict"""
    P = dict(PRESETS[name]); vol = P.get('volume', 0)
    if A.samples: P['samples'] = A.samples
    vb.hide_render = not vol
    pv.inputs['Density'].default_value = 0.035 if vol >= 2 else 0.018
    if ENGINE == 'CYCLES':
        c = sc.cycles; nb = P.get('bounces', 4)
        c.samples = P['samples']; c.use_adaptive_sampling = True; c.adaptive_threshold = P['noise']; c.adaptive_min_samples = 0
        c.use_denoising = True
        try: c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
        except Exception: pass
        c.max_bounces = nb; c.diffuse_bounces = min(3, max(1, nb - 1)); c.glossy_bounces = min(2, max(1, nb - 2)); c.transmission_bounces = 2
        c.volume_bounces = 0; c.transparent_max_bounces = 16 if vol >= 2 else 10
        c.caustics_reflective = False; c.caustics_refractive = False
        c.sample_clamp_indirect = 8.0; c.blur_glossy = 1.0
        c.volume_step_rate = 2.0 if vol >= 2 else 6.0; c.volume_max_steps = 256 if vol >= 2 else 48
        try: c.use_light_tree = True
        except Exception: pass
    return P


def apply_config(name, wl):
    """engine preset + world level: EEVEE takes samples/shadows/AO/ray tracing/volume from the world level"""
    P = apply_preset(name)
    WL = RWD.set_level(wl, vb if ENGINE == 'EEVEE' else None)
    if ENGINE == 'EEVEE':
        P['samples'] = A.samples or WL['taa']; sc.eevee.taa_render_samples = P['samples']; P['volume'] = int(WL['vol'])
    nl = int(np.sum(LEAF_LV <= wl)); P['leaves'] = nl
    return P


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
LEAF_LV = np.concatenate([np.full(RWD.LEAVES[L], L) for L in range(1, 5)]); LEAF_N = len(LEAF_LV)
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
    LP[LEAF_LV > RWD.LEVEL[0]] = (0, 0, -50)
    update_quads(leaves, LP, lu, lv, np.full(LEAF_N, 0.045), np.full(LEAF_N, 0.026))


# ------------------------------------------------------------------ POV arm (sleeve + mitten), only in Nico's POV shot
M_teal = mat('sleeve', lin('#2A9D8F'), 0.7); M_mit = mat('mitten', lin('#FBF7EE'), 0.6)
bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.0, vertices=24); arm = bpy.context.object; arm.name = 'povarm'; assign(arm, M_teal)
bpy.ops.object.shade_smooth()
mit = blob((0, 0, 0), (0.032, 0.032, 0.028), M_mit, 'mitten', 3)

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = 0.02; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_blades = 6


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
    RWD.animate(t, tuple(p))
    sc.frame_current = f


def parse_frames(s):
    if '-' in s and ',' not in s:
        a, b = [int(v) for v in s.split('-')]; return list(range(a, b + 1))
    return [int(v) for v in s.split(',') if v]


def read_exr(path):
    """Combined RGB + Depth of a multilayer EXR written by this script"""
    import OpenEXR
    rgb = z = None
    for pt in OpenEXR.File(path).parts:
        for k, v in pt.channels.items():
            if k.endswith('Combined'): rgb = np.asarray(v.pixels)[..., :3]
            elif k.endswith('Depth.Z') or k.endswith('.Z'): z = np.asarray(v.pixels)
    return rgb, z


def render_to(path):
    """render and write atomically (post follows the render and must never read a half-written file)"""
    tmp = path[:-4] + '_tmp.exr'
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    if os.path.exists(tmp): os.replace(tmp, path)


def device_test():
    """tiny render of a real frame: a failed GPU kernel load gives an empty image -> OptiX falls back to CUDA, else ERRORE"""
    global DEVICE
    if DEVICE in ('CPU', 'EEVEE'): return
    rx, ry, ns, dn = sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.use_denoising
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.use_denoising = 108, 192, 4, False
    path = os.path.join(os.path.abspath(A.out), '_devtest.exr')
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for attempt in range(2):
        apply(min(120, TL.FRAMES))
        t0 = time.time(); render_to(path)
        ok = False
        if os.path.exists(path):
            rgb, _ = read_exr(path); ok = rgb is not None and float(np.mean(rgb)) > 0.02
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


def eevee_check():
    """EEVEE must draw on the NVIDIA GPU: a software renderer (llvmpipe) means no EGL from the driver -> ERRORE (exit 4)"""
    try:
        import gpu
        rn = gpu.platform.renderer_get(); vd = gpu.platform.vendor_get(); be = gpu.platform.backend_type_get()
    except Exception as ex:
        rn, vd, be = f'? ({ex})', '?', '?'
    print(f'[build] EEVEE renderer: {rn} | {vd} | {be}', flush=True)
    soft = any(k in rn.lower() for k in ('llvmpipe', 'softpipe', 'swrast', 'lavapipe'))
    if soft and A.device.upper() != 'CPU':
        print('ERRORE: EEVEE gira su renderer software (niente EGL NVIDIA): usare Cycles', flush=True); sys.exit(4)


os.makedirs(A.out, exist_ok=True)
if A.check:
    bad = RWD.ground_check()
    print(f'[build] controllo terreno: {len(bad)} oggetti fuori posto' + ''.join('\n  ' + b for b in bad), flush=True); sys.exit(1 if bad else 0)
apply_config(CONFIGS[0], WMAX)
apply(1)
T_BUILD = time.time() - T_START
print(f'[build] costruzione scena: {T_BUILD:.1f} s ({len(sc.objects)} oggetti, motore {ENGINE}, {A.w}x{A.h})', flush=True)
device_test()
frames = parse_frames(A.frames)
BENCH = bool(A.configs or A.worlds)
RUNS = [(c, w) for c in CONFIGS for w in WORLDS]
for ci, (name, wl) in enumerate(RUNS):
    tag_ = f'{name}_q{wl}'
    out = os.path.join(os.path.abspath(A.out), tag_) if BENCH else os.path.abspath(A.out)
    os.makedirs(out, exist_ok=True)
    warm = 0.0
    if ci == 0 and (BENCH or ENGINE == 'EEVEE'):   # first render at the highest level: every shader compiled, timed apart
        apply_config(name, WMAX); apply(frames[0]); t0 = time.time(); render_to(os.path.join(out, '_warm.exr')); warm = time.time() - t0
        print(f'[build] {tag_}: primo render (compilazione, livello q{WMAX}) {warm:.1f} s', flush=True)
        if ENGINE == 'EEVEE': eevee_check()
    P = apply_config(name, wl)
    times = []; t_apply = []; t_wall = []
    print(f'[build] render {tag_} ({P["label"]}, mondo q{wl}, {P["samples"]} campioni): inizio {len(frames)} fotogrammi', flush=True)
    for n_, f in enumerate(frames, 1):
        ta = time.time(); apply(f); t_apply.append(time.time() - ta)
        t0 = time.time(); render_to(os.path.join(out, f'w_{f:04d}.exr')); dt_ = time.time() - t0
        times.append(dt_); t_wall.append((t0, t0 + dt_))
        print(f'[frame] {f}/{TL.FRAMES} secondi={dt_:.2f} preset={name} mondo=q{wl} ({n_}/{len(frames)})', flush=True)
    tj = os.path.join(out, 'timing.json') if BENCH else A.timing
    if tj:
        json.dump(dict(preset=name, world=wl, engine=ENGINE, device=DEVICE, build_s=T_BUILD, warm_s=warm, frame_s=times, apply_s=t_apply, wall=t_wall,
                       frames=frames, w=A.w, h=A.h, samples=P['samples'], volume=P.get('volume', 0)), open(tj, 'w'))
    print(f'[build] render {tag_}: fine, {sum(times):.1f} s', flush=True)
