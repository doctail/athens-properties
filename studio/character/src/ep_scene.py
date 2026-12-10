"""EPISODE world in Blender (EPISODE=<slug>, data in studio/episodes/<slug>/shots.json via reel_timeline -> ep_timeline):
the park of reel_world.py (q1..q4) at the origin + the sets/props of ep_sets.py (school hallway, FEEL-LINK band rig, wall
clock, puppy, floating letters, heart/confetti bursts), same budget presets, devices, EXR output, benchmark mode and log
lines as reel_scene.py (the DO NOT PRESS test reel). Characters are NOT rendered here: reel_post.py composites them.
  python -u ep_scene.py --out DIR [--preset ee] [--world q4] [--w 1080 --h 1920 --device GPU|CPU] [--frames 1-N | 1,3,5]
                        [--timing timing.json] | benchmark: --configs ee --worlds q1,q2,q3,q4 | --check 1"""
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
    return P


# ------------------------------------------------------------------ episode sets and props (ep_sets.py)
import ep_sets as ES
for name, st in TL.SETS.items():
    if st.get('kind') == 'hallway': ES.hallway(tuple(st['origin']), FONT)
import ep_props as GP                                    # economy sets (market, farm, road) + coins, panels, bars, truck
if any(st.get('kind') in ('market', 'farm', 'road') for st in TL.SETS.values()) or TL.SPEC.get('coins') or TL.SPEC.get('panels'):
    GP.build(FONT)
RIG = ES.BandRig(); PUP = ES.Puppy(); FLO = ES.Floaters(); BUR = ES.Bursts()
LEAF_LV = np.zeros(0)
print(f'[build] episodio {TL.EPISODE}: {len(TL.SHOTS)} inquadrature, {TL.FRAMES} fotogrammi, set {", ".join(TL.SETS)}', flush=True)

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
    RIG.apply(f); PUP.apply(t); FLO.apply(f); BUR.apply(f); ES.apply_hall(t); GP.apply(f)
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
