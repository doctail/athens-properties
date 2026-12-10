"""Sets and props of an EPISODE (needs bpy), driven by ep_timeline / shots.json; imported by ep_scene.py.
  hallway(O)      school hallway with lockers, MATH door + sign, wall clock, vending machine (SNACKS), windows, ceiling panels,
                  bench with the FEEL-LINK gift box; every object tagged with a WORLD level (reel_world.tag) like the park
  BandRig         the 3D FEEL-LINK: strap + screen with one 3D word per feeling, sleeve + mitten (POV / Juno / hero)
  Clock, Puppy, Floaters (3D letters rising, e.g. ZZZ), Bursts (hearts / confetti meshes), Rattle (locker doors)
Everything is set per frame by apply(f) (no keyframes)."""
import bpy, math
import numpy as np
from mathutils import Vector, Quaternion, Matrix
import reel_world as RWD
import reel_timeline as TL

lin = RWD.lin
OBJS = []


def mat(name, col, rough=0.8, emit=0.0, metal=0.0, noise=0.0, scale=6.0, bump=0.0, bscale=30.0, coat=0.0, spec=0.5):
    return RWD.mat(name, lin(col) if isinstance(col, str) else col, rough, emit, noise, scale, bump, bscale, metal, coat, spec)


def assign(o, m): o.data.materials.clear(); o.data.materials.append(m)


def box(loc, size, m, name='box', bevel=0.0, lvl=1, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.name = name; assign(o, m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 2
    if parent: o.parent = parent
    RWD.tag(o, lvl); return o


def cyl(loc, r, depth, m, name='cyl', verts=24, rot=(0, 0, 0), lvl=1):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, vertices=verts); o = bpy.context.object
    o.rotation_euler = tuple(math.radians(v) for v in rot); o.name = name; assign(o, m); RWD.tag(o, lvl); return o


def blob(loc, scale, m, name='blob', sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, location=loc, subdivisions=sub); o = bpy.context.object
    o.scale = scale; o.name = name; assign(o, m); bpy.ops.object.shade_smooth(); return o


FONT = [None]


def text3d(body, loc, size, m, rot=(90, 0, 0), extrude=0.004, align='CENTER', parent=None, lvl=1):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    if FONT[0]: cu.font = FONT[0]
    o = bpy.data.objects.new('txt_' + body[:8], cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(v) for v in rot); o.data.materials.append(m)
    if parent: o.parent = parent
    RWD.tag(o, lvl); return o


# ------------------------------------------------------------------ the hallway
HALL = {}


def hallway(O, font):
    FONT[0] = font
    ox, oy, oz = O
    P = lambda x, y, z: (ox + x, oy + y, oz + z)
    # floor: checker tiles, glossy
    mf = bpy.data.materials.new('hallfloor'); mf.use_nodes = True; n = mf.node_tree.nodes; l = mf.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.28
    ck = n.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0
    ck.inputs['Color1'].default_value = (*lin('#EFE4CF'), 1); ck.inputs['Color2'].default_value = (*lin('#9FB7B2'), 1)
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.5, 2.5, 2.5)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], ck.inputs['Vector']); l.new(ck.outputs['Color'], bs.inputs['Base Color'])
    fl = box(P(0, -1.1, -0.1), (14.4, 5.0, 0.2), mf, 'hall_floor')
    mw = mat('hallwall', '#F3E6CF', 0.85, noise=0.05, scale=3)
    mw2 = mat('hallwall_low', '#E7D3B3', 0.8)
    box(P(0, 1.42, 1.15), (14.4, 0.24, 2.5), mw, 'hall_back')
    box(P(0, -3.72, 1.15), (14.4, 0.24, 2.5), mw, 'hall_front')
    for sx in (-7.32, 7.32): box(P(sx, -1.1, 1.15), (0.24, 5.4, 2.5), mw, 'hall_side')
    box(P(0, -1.1, 2.42), (14.4, 5.4, 0.24), mat('hallceil', '#F6EFE2', 0.9), 'hall_ceiling')
    box(P(0, 1.28, 0.06), (14.2, 0.06, 0.12), mat('skirting', '#7A5A44', 0.6), 'skirting')
    # lockers: three banks, one object per door (they rattle), dusty blue in two shades
    m_l = [mat('locker_a', '#5F7FB8', 0.45, metal=0.2), mat('locker_b', '#5677AF', 0.45, metal=0.2)]
    m_dark = mat('lockerdark', '#2B3045', 0.6); m_h = mat('lockerhandle', '#C9CED8', 0.3, metal=0.8)
    HALL['doors'] = []
    for (x0, x1) in ((-6.9, -3.0), (-1.75, 3.05), (4.25, 6.9)):
        nd = int(round((x1 - x0) / 0.38)); w = (x1 - x0) / nd
        box(P((x0 + x1) / 2, 1.14, 0.64), (x1 - x0, 0.30, 1.28), mat('lockerbody', '#4D6797', 0.5, metal=0.2), 'lockerbody')
        box(P((x0 + x1) / 2, 1.0, 1.30), (x1 - x0 + 0.04, 0.36, 0.05), m_dark, 'lockertop')
        for k in range(nd):
            cx = x0 + w * (k + 0.5)
            piv = bpy.data.objects.new('door_pivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = P(cx - w / 2 + 0.01, 0.985, 0.66)
            d = box((w / 2 - 0.01, 0, 0), (w - 0.025, 0.03, 1.18), m_l[k % 2], 'door', bevel=0.006, parent=piv)
            for j in range(3):
                box((w / 2 - 0.01, -0.017, 0.42 - 0.05 * j), (w * 0.55, 0.008, 0.018), m_dark, 'vent', parent=piv, lvl=2)
            box((w - 0.07, -0.025, 0.0), (0.025, 0.02, 0.12), m_h, 'handle', parent=piv)
            HALL['doors'].append((piv, k))
    # windows above the lockers: emissive panes (morning sky -> afternoon warm), white frames
    m_pane = mat('pane', '#CFE6F5', 1.0, emit=2.2); HALL['pane'] = m_pane
    m_fr = mat('wframe', '#FBF7EE', 0.5)
    for wx in (-5.4, -3.5, -1.2, 5.5):
        box(P(wx, 1.30, 1.82), (1.2, 0.02, 0.62), m_pane, 'pane')
        box(P(wx, 1.27, 1.82), (1.28, 0.05, 0.05), m_fr, 'wframe'); box(P(wx, 1.27, 1.51), (1.28, 0.05, 0.05), m_fr, 'wframe')
        box(P(wx, 1.27, 2.13), (1.28, 0.05, 0.05), m_fr, 'wframe')
        for sx in (-0.62, 0.0, 0.62): box(P(wx + sx, 1.27, 1.82), (0.05, 0.05, 0.66), m_fr, 'wframe')
    # the MATH door + its sign (text in the world)
    dx = 3.65
    box(P(dx, 1.30, 0.76), (0.82, 0.04, 1.56), mat('doorframe', '#7A5A44', 0.55), 'doorframe')
    box(P(dx, 1.27, 0.75), (0.70, 0.04, 1.48), mat('mathdoor', '#C9874A', 0.5, noise=0.12, scale=14), 'mathdoor')
    box(P(dx + 0.1, 1.245, 1.08), (0.30, 0.02, 0.40), mat('doorglass', '#FFE9C2', 0.2, emit=1.2), 'doorglass')
    box(P(dx - 0.25, 1.235, 0.72), (0.06, 0.03, 0.03), m_h, 'doorknob')
    m_sign = mat('signbg', '#2A9D8F', 0.5); m_wt = mat('signtxt', '#FBF7EE', 0.5, emit=0.3)
    box(P(dx, 1.26, 1.70), (0.78, 0.03, 0.22), m_sign, 'mathsign', bevel=0.01)
    text3d('MATH 12', P(dx, 1.235, 1.70), 0.14, m_wt, extrude=0.003)
    # wall clock (hands animated by Clock)
    HALL['clock'] = Clock(TL.ANCH['clock'])
    # vending machine: red body, glowing window with snack rows, SNACKS sign on top
    vx = -2.35
    mv = mat('vend', '#C93A33', 0.35, coat=0.4)
    vm = box(P(vx, 1.05, 0.74), (0.66, 0.46, 1.48), mv, 'vending', bevel=0.02)
    box(P(vx - 0.06, 0.815, 0.82), (0.44, 0.02, 0.86), mat('vendglass', '#DDEFF6', 0.15, emit=0.9), 'vendglass')
    cols = ['#FFD25A', '#F29CC2', '#7FB2F0', '#FF9A4A', '#9BD36A']
    msn = [mat(f'snack{i}', c, 0.6, emit=0.15) for i, c in enumerate(cols)]
    for row in range(4):
        for k in range(4):
            box(P(vx - 0.21 + 0.1 * k, 0.83, 0.48 + 0.2 * row), (0.07, 0.03, 0.12), msn[(row + k) % 5], 'snack', lvl=2)
    box(P(vx + 0.24, 0.815, 0.80), (0.10, 0.02, 0.30), m_dark, 'vendkeys')
    box(P(vx, 0.815, 1.36), (0.60, 0.02, 0.17), mat('vendsign', '#FFD25A', 0.4, emit=0.8), 'vendsign')
    text3d('SNACKS', P(vx, 0.80, 1.36), 0.12, mat('vendtxt', '#C93A33', 0.4), extrude=0.003)
    HALL['vending'] = vm
    # bench + the gift box with the FEEL-LINK (hero prop of the opening macro)
    bx = -4.05
    mwood = mat('benchwood', '#B0703C', 0.6, noise=0.15, scale=12)
    box(P(bx, 0.80, 0.36), (1.1, 0.34, 0.05), mwood, 'benchseat')
    for sx in (-0.48, 0.48): box(P(bx + sx, 0.80, 0.17), (0.05, 0.30, 0.34), m_dark, 'benchleg')
    mbox = mat('giftbox', '#F2645A', 0.5); mlid = mat('giftlid', '#FBF7EE', 0.5)
    gb = TL.ANCH['box']
    box((gb[0], gb[1], gb[2] - 0.035), (0.20, 0.14, 0.07), mbox, 'giftbox', bevel=0.004)
    box((gb[0] + 0.02, gb[1] + 0.085, gb[2] + 0.03), (0.21, 0.02, 0.15), mlid, 'giftlid', bevel=0.004).rotation_euler = (math.radians(-18), 0, 0)
    box((gb[0], gb[1] - 0.01, gb[2] - 0.004), (0.17, 0.10, 0.01), mat('tissue', '#F7D9E4', 0.9), 'tissue')
    text3d('FEEL-LINK', (gb[0], gb[1] - 0.073, gb[2] - 0.04), 0.026, mat('boxtxt', '#FBF7EE', 0.5, emit=0.2), extrude=0.001)
    # ceiling light panels + area lights (morning cool -> afternoon warm, set by apply)
    mp_ = mat('ceilpanel', '#FFFFFF', 0.5, emit=6.0); HALL['panel'] = mp_
    HALL['lights'] = []
    for lx in (-5.0, -2.0, 1.0, 4.0):
        box(P(lx, -0.6, 2.29), (1.2, 0.5, 0.02), mp_, 'panel')
        bpy.ops.object.light_add(type='AREA', location=P(lx, -0.6, 2.25)); L = bpy.context.object
        L.data.shape = 'RECTANGLE'; L.data.size = 1.2; L.data.size_y = 0.5; L.data.energy = 140
        L.rotation_euler = (0, 0, 0); HALL['lights'].append(L)
    bpy.ops.object.light_add(type='AREA', location=P(0, 1.0, 1.85)); L = bpy.context.object   # window glow on the floor
    L.data.size = 12; L.data.size_y = 0.6; L.data.shape = 'RECTANGLE'; L.data.energy = 120
    L.rotation_euler = (math.radians(-110), 0, 0); HALL['winlight'] = L
    return HALL


def hall_light(t):
    """0 = cool morning, 1 = warm afternoon, from shots.json 'hall_light' [[t, warm], ...] (linear between keys)"""
    ks = [(TL.T(k[0]), k[1]) for k in TL.SPEC.get('hall_light', [])]
    if not ks: return 0.0
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if a <= t < b: return va + (vb - va) * TL.inout((t - a) / max(1e-3, b - a))
    return ks[-1][1]


def apply_hall(t):
    if not HALL: return
    w = hall_light(t)
    cool, warm = np.array(lin('#EAF1FF')), np.array(lin('#FFC98A'))
    c = tuple(cool * (1 - w) + warm * w)
    for L in HALL['lights']: L.data.color = c; L.data.energy = 140 - 40 * w
    HALL['winlight'].data.color = tuple(np.array(lin('#CFE6F5')) * (1 - w) + np.array(lin('#FFB070')) * w)
    bs = HALL['pane'].node_tree.nodes['Principled BSDF']
    pc = tuple(np.array(lin('#CFE6F5')) * (1 - w) + np.array(lin('#FFB070')) * w)
    bs.inputs['Emission Color'].default_value = (*pc, 1); bs.inputs['Base Color'].default_value = (*pc, 1)
    bp = HALL['panel'].node_tree.nodes['Principled BSDF']; bp.inputs['Emission Color'].default_value = (*c, 1)
    # locker rattle (the stomach roar)
    amt = 0.0
    for k in TL.SPEC.get('rattles', []):
        u = t - TL.T(k['t'])
        if 0 <= u < k.get('dur', 1.0): amt = max(amt, (1 - u / k.get('dur', 1.0)) * k.get('amp', 1.0))
    for piv, k in HALL['doors']:
        piv.rotation_euler = (0, 0, math.radians(amt * 7 * math.sin(t * 47 + k * 1.7)))
    if 'clock' in HALL: HALL['clock'].apply(t)


# ------------------------------------------------------------------ wall clock
class Clock:
    def __init__(self, c):
        self.c = Vector(c)
        mw = mat('clockface', '#FBF7EE', 0.4, emit=0.25); mk = mat('clockink', '#2A1D17', 0.5); mr = mat('clockrim', '#2A9D8F', 0.35, metal=0.2)
        cyl(self.c + Vector((0, 0.03, 0)), 0.22, 0.04, mr, 'clockrim', 48, rot=(90, 0, 0))
        cyl(self.c + Vector((0, 0.005, 0)), 0.195, 0.02, mw, 'clockface', 48, rot=(90, 0, 0))
        for k in range(12):
            a = math.radians(k * 30); r = 0.165
            box((self.c.x + r * math.sin(a), self.c.y - 0.01, self.c.z + r * math.cos(a)), (0.012, 0.006, 0.035 if k % 3 == 0 else 0.02), mk, 'tick').rotation_euler = (0, a, 0)
        for k, s in ((0, '12'), (3, '3'), (6, '6'), (9, '9')):
            a = math.radians(k * 30); r = 0.125
            text3d(s, (self.c.x + r * math.sin(a), self.c.y - 0.012, self.c.z + r * math.cos(a)), 0.05, mk, extrude=0.001)
        self.hp = bpy.data.objects.new('hourpivot', None); bpy.context.scene.collection.objects.link(self.hp); self.hp.location = self.c + Vector((0, -0.02, 0))
        self.mp = bpy.data.objects.new('minpivot', None); bpy.context.scene.collection.objects.link(self.mp); self.mp.location = self.c + Vector((0, -0.026, 0))
        box((0, 0, 0.045), (0.022, 0.006, 0.11), mk, 'hourhand', parent=self.hp)
        box((0, 0, 0.065), (0.014, 0.006, 0.15), mat('minhand', '#F2645A', 0.4), 'minhand', parent=self.mp)
        blob(tuple(self.c + Vector((0, -0.03, 0))), (0.014, 0.006, 0.014), mk, 'clockpin', 1)

    @staticmethod
    def minutes(t):
        """clock time (minutes) at t from shots.json 'clock': [[t, 'H:MM', spin_s], ...] (hands spin to each new time)"""
        ks = TL.SPEC.get('clock', [])
        if not ks: return 480.0
        def mm(s): h, m = s.split(':'); return int(h) * 60 + int(m)
        cur = mm(ks[0][1])
        for k in ks[1:]:
            t0 = TL.T(k[0]); d = k[2] if len(k) > 2 else 0.8
            if t >= t0 + d: cur = mm(k[1])
            elif t >= t0: cur = cur + (mm(k[1]) - cur) * TL.inout((t - t0) / d); break
            else: break
        return cur + (t * 0.5)                      # the minute hand creeps even when no jump is running

    def apply(self, t):
        m = self.minutes(t)
        self.mp.rotation_euler = (0, math.radians((m % 60) * 6), 0)
        self.hp.rotation_euler = (0, math.radians(((m / 60) % 12) * 30), 0)


# ------------------------------------------------------------------ FEEL-LINK 3D band + sleeve + mitten
class BandRig:
    WORDS = ['24:00:00', 'JUNO', 'BORED', 'HUNGRY', 'JOY', 'PANIC', 'SAD', 'NICO', 'SAME']

    def __init__(self):
        sc = bpy.context.scene
        self.strap = bpy.data.objects.new('bandstrap_pivot', None); sc.collection.objects.link(self.strap)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.009, major_segments=40, minor_segments=12)
        o = bpy.context.object; o.name = 'strap'; o.scale = (1, 1, 1.6); assign(o, mat('strap', '#2B3045', 0.45, coat=0.3))
        bpy.ops.object.shade_smooth(); o.parent = self.strap; o.rotation_euler = (math.radians(90), 0, 0)
        self.scr = bpy.data.objects.new('bandscreen_pivot', None); sc.collection.objects.link(self.scr)
        b = box((0, 0, -0.004), (0.068, 0.040, 0.008), mat('bandcase', '#2B3045', 0.4, coat=0.5), 'bandcase', bevel=0.004, parent=self.scr)
        self.m_glass = mat('bandglass', '#10181F', 0.15, emit=0.0)
        box((0, 0, 0.0005), (0.060, 0.032, 0.002), self.m_glass, 'bandglass', parent=self.scr)
        self.m_rim = mat('bandrim', '#FFD25A', 0.3, emit=3.0)
        for (x, y, sx, sy) in ((0, 0.0175, 0.064, 0.003), (0, -0.0175, 0.064, 0.003), (0.0335, 0, 0.003, 0.038), (-0.0335, 0, 0.003, 0.038)):
            box((x, y, 0.001), (sx, sy, 0.003), self.m_rim, 'bandrimbar', parent=self.scr)
        self.m_txt = mat('bandtxt', '#FFD25A', 0.4, emit=5.0)
        self.txt = {}
        for w in self.WORDS:
            sz = 0.0105 if len(w) <= 5 else (0.0088 if len(w) <= 6 else 0.0072)
            o = text3d(w, (0, 0, 0.0025), sz, self.m_txt, rot=(0, 0, 0), extrude=0.0006, parent=self.scr); o.hide_render = True
            self.txt[w] = o
        bpy.ops.mesh.primitive_cylinder_add(radius=0.021, depth=1.0, vertices=24); self.sleeve = bpy.context.object; self.sleeve.name = 'sleeve'
        bpy.ops.object.shade_smooth()
        self.m_sleeve = mat('sleevecol', '#2A9D8F', 0.75); assign(self.sleeve, self.m_sleeve)
        self.cuff = cyl((0, 0, 0), 0.0245, 0.03, mat('cuff', '#1D7067', 0.7), 'cuff')
        self.m_cuff = self.cuff.data.materials[0]
        self.mit = blob((0, 0, 0), (0.030, 0.030, 0.026), mat('mittencol', '#FBF7EE', 0.6), 'mitten', 3)
        self.thumb = blob((0, 0, 0), (0.012, 0.012, 0.012), mat('mittencol2', '#FBF7EE', 0.6), 'thumb', 2)
        self.hide(True)

    def hide(self, h):
        for o in [self.sleeve, self.cuff, self.mit, self.thumb] + [c for c in self.strap.children] + [c for c in self.scr.children]:
            o.hide_render = h
        if not h:
            for o in self.txt.values(): o.hide_render = True

    def apply(self, f):
        rig = TL.band_rig(f - 1)
        if rig is None: self.hide(True); return
        self.hide(False)
        wr = Vector(rig['wrist']); ar = Vector(rig['arm']).normalized(); sh = Vector(rig['shoulder'])
        C, X, Y, Z = (Vector(v) for v in TL.screen_frame(f - 1, rig))
        M = Matrix((X, Y, Z)).transposed()
        self.scr.location = C; self.scr.rotation_mode = 'QUATERNION'; self.scr.rotation_quaternion = M.to_quaternion()
        self.strap.location = wr; self.strap.rotation_mode = 'QUATERNION'
        self.strap.rotation_quaternion = ar.to_track_quat('Y', 'Z')
        for w, o in self.txt.items(): o.hide_render = w != rig['screen']
        col = lin(rig['color']); g = rig['glow']
        for m, s in ((self.m_txt, 5.0), (self.m_rim, 3.0)):
            bs = m.node_tree.nodes['Principled BSDF']
            bs.inputs['Emission Color'].default_value = (*col, 1); bs.inputs['Base Color'].default_value = (*col, 1)
            bs.inputs['Emission Strength'].default_value = s * g
        gb = self.m_glass.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = (*col, 1)
        gb.inputs['Emission Strength'].default_value = 0.08 * g
        sl = rig['sleeve']
        for o in (self.sleeve, self.cuff, self.mit, self.thumb): o.hide_render = sl is None
        if sl is None: return
        sc_, cc_ = ('#2A9D8F', '#1D7067') if sl == 'nico' else ('#F2B630', '#C68A1E')
        self.m_sleeve.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(sc_), 1)
        self.m_cuff.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(cc_), 1)
        cover = (1 - rig['roll']) * 0.085                     # Juno's sleeve rolls back from over the band
        end = wr + ar * (cover - 0.042)
        d = end - sh
        self.sleeve.location = (sh + end) / 2; self.sleeve.scale = (1, 1, d.length)
        self.sleeve.rotation_mode = 'QUATERNION'; self.sleeve.rotation_quaternion = d.to_track_quat('Z', 'Y')
        self.cuff.location = end; self.cuff.rotation_mode = 'QUATERNION'; self.cuff.rotation_quaternion = d.to_track_quat('Z', 'Y')
        self.mit.location = wr + ar * 0.05
        self.mit.rotation_mode = 'QUATERNION'; self.mit.rotation_quaternion = ar.to_track_quat('Z', 'Y')
        self.thumb.location = wr + ar * 0.04 + X * 0.024 + Z * 0.008


# ------------------------------------------------------------------ puppy (blobs, walks and wags)
class Puppy:
    def __init__(self):
        self.root = bpy.data.objects.new('puppy', None); bpy.context.scene.collection.objects.link(self.root)
        mc = mat('pupcream', '#F3DCB2', 0.8); mb = mat('pupbrown', '#9C6A3A', 0.8); mk = mat('pupink', '#2A1D17', 0.4)
        def B(loc, sc_, m, nm, sub=3):
            o = blob(loc, sc_, m, nm, sub); o.parent = self.root; return o
        B((0, 0, 0.15), (0.15, 0.085, 0.085), mc, 'pbody')
        B((-0.03, 0, 0.20), (0.07, 0.07, 0.04), mb, 'pspot')
        self.head = bpy.data.objects.new('phead', None); bpy.context.scene.collection.objects.link(self.head); self.head.parent = self.root
        self.head.location = (0.15, 0, 0.24)
        for loc, sc_, m, nm in (((0, 0, 0), (0.075, 0.07, 0.068), mc, 'pskull'), ((0.06, 0, -0.018), (0.045, 0.04, 0.032), mc, 'psnout'),
                                ((0.10, 0, -0.008), (0.014, 0.016, 0.012), mk, 'pnose'), ((0.045, -0.04, 0.02), (0.01, 0.006, 0.013), mk, 'peyeL'),
                                ((0.045, 0.04, 0.02), (0.01, 0.006, 0.013), mk, 'peyeR'), ((-0.01, -0.07, 0.0), (0.03, 0.012, 0.06), mb, 'pearL'),
                                ((-0.01, 0.07, 0.0), (0.03, 0.012, 0.06), mb, 'pearR')):
            o = blob(loc, sc_, m, nm, 2); o.parent = self.head
        self.legs = []
        for k, (lx, ly) in enumerate(((0.09, -0.05), (0.09, 0.05), (-0.09, -0.05), (-0.09, 0.05))):
            p = bpy.data.objects.new('pleg', None); bpy.context.scene.collection.objects.link(p); p.parent = self.root; p.location = (lx, ly, 0.12)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.12, location=(0, 0, -0.06), vertices=10); o = bpy.context.object
            assign(o, mc); o.parent = p
            o2 = blob((0.006, 0, -0.118), (0.026, 0.022, 0.012), mc, 'paw', 1); o2.parent = p
            self.legs.append(p)
        self.tail = bpy.data.objects.new('ptail', None); bpy.context.scene.collection.objects.link(self.tail); self.tail.parent = self.root
        self.tail.location = (-0.14, 0, 0.19)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.10, location=(-0.03, 0, 0.04), vertices=8); o = bpy.context.object
        o.rotation_euler = (0, math.radians(-35), 0); assign(o, mb); o.parent = self.tail
        self.root.location = (0, 0, -60)

    def apply(self, t):
        P = TL.SPEC.get('puppy')
        if not P: return
        t0, t1 = TL.T(P['t0']), TL.T(P['t1'])
        if not (t0 <= t < t1): self.root.location = (0, 0, -60); return
        k = TL.clamp((t - t0) / max(1e-3, TL.T(P.get('stop', P['t1'])) - t0))
        a, b = P['from'], P['to']
        x = a[0] + (b[0] - a[0]) * TL.out(k); y = a[1] + (b[1] - a[1]) * TL.out(k)
        walking = k < 1
        self.root.location = (x, y, 0.0); self.root.rotation_euler = (0, 0, math.atan2(b[1] - a[1], b[0] - a[0]))
        for j, L in enumerate(self.legs):
            L.rotation_euler = (0, math.radians(28 * math.sin(t * 16 + (0 if j in (0, 3) else math.pi)) if walking else 0), 0)
        self.tail.rotation_euler = (math.radians(40 * math.sin(t * 22)), 0, 0)
        self.head.rotation_euler = (0, math.radians(6 * math.sin(t * 9)), math.radians(10 * math.sin(t * 3)))
        self.head.location = (0.15, 0, 0.24 + (0.01 * abs(math.sin(t * 16)) if walking else 0.0))


# ------------------------------------------------------------------ floating 3D letters (ZZZ)
class Floaters:
    def __init__(self):
        self.items = []
        for k_, F in enumerate(TL.SPEC.get('floaters', [])):
            m = mat(f'float{k_}', F.get('color', '#7FB2F0'), 0.4, emit=1.2)
            for j in range(F.get('n', 3)):
                o = text3d(F['text'], (0, 0, -60), F.get('size', 0.08), m, extrude=0.008)
                self.items.append((o, F, j))

    def apply(self, f):
        t = (f - 1) / TL.FPS
        for o, F, j in self.items:
            t0, t1 = TL.T(F['t0']), TL.T(F['t1'])
            per = F.get('period', 0.9); u = (t - t0 - j * per / F.get('n', 3))
            if not (t0 <= t < t1) or u < 0: o.location = (0, 0, -60); continue
            ph = (u % per) / per
            try: base = TL.anchor(F.get('rel', 'nico'), f - 1)
            except KeyError: o.location = (0, 0, -60); continue
            off = F.get('off', (0.15, 0, 0.95))
            o.location = (base[0] + off[0] + 0.08 * ph + 0.02 * math.sin(ph * 6), base[1] + off[1] - 0.05, base[2] + off[2] + 0.30 * ph)
            s = math.sin(math.pi * ph) * (1 + 0.5 * ph); o.scale = (s, s, s)
            c = TL.cam(f - 1); d = Vector(c['pos']) - o.location
            o.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y) if d.length > 0 else 0)


# ------------------------------------------------------------------ bursts (hearts, confetti): one mesh per kind, vertices moved per frame
HEART = [(math.sin(a) ** 3 * 16, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
HEART = [(x / 17.0, (y + 2.5) / 17.0) for x, y in HEART]
QUAD = [(-1, -0.6), (1, -0.6), (1, 0.6), (-1, 0.6)]


class Bursts:
    def __init__(self):
        rng = np.random.default_rng(21)
        self.kinds = {}
        for kind, shape_ in (('hearts', HEART), ('confetti', QUAD)):
            bs = [b for b in TL.SPEC.get('bursts', []) if b.get('kind', 'confetti') == kind]
            if not bs: continue
            n = sum(b.get('n', 60) for b in bs); nv = len(shape_)
            me = bpy.data.meshes.new(kind)
            me.from_pydata(np.zeros((n * nv, 3)).tolist(), [], [tuple(range(i * nv, i * nv + nv)) for i in range(n)]); me.update()
            o = bpy.data.objects.new(kind, me); bpy.context.scene.collection.objects.link(o)
            cols = sorted({c for b in bs for c in b.get('colors', ['#F29CC2', '#F2645A', '#FFD25A'])})
            for c in cols:
                m = mat(f'{kind}_{c}', c, 0.5, emit=0.35); m.use_backface_culling = False; o.data.materials.append(m)
            src = []; idx = []
            for b in bs:
                k = b.get('n', 60); cl = b.get('colors', ['#F29CC2', '#F2645A', '#FFD25A'])
                src += [b] * k; idx += [cols.index(cl[j % len(cl)]) for j in range(k)]
            o.data.polygons.foreach_set('material_index', np.array(idx, np.int32)); o.data.update()
            th = rng.uniform(0, 2 * np.pi, n); el = np.radians(rng.uniform(35, 85, n)); sp = rng.uniform(0.6, 1.0, n)
            self.kinds[kind] = dict(o=o, n=n, shape=np.array(shape_, float), src=src, dirv=np.stack([np.cos(th) * np.cos(el), np.sin(th) * np.cos(el) * 0.6, np.sin(el)], -1),
                                    sp=sp, ph=rng.uniform(0, 6.28, (n, 3)), w=rng.uniform(2, 6, (n, 3)), size=rng.uniform(0.7, 1.3, n), dl=rng.uniform(0, 0.15, n))

    def apply(self, f):
        t = (f - 1) / TL.FPS; c = TL.cam(f - 1); cp = np.array(c['pos'])
        for kind, K in self.kinds.items():
            n = K['n']; P = np.full((n, 3), -60.0); act = np.zeros(n, bool)
            for j, b in enumerate(K['src']):
                u = t - TL.T(b['t']) - K['dl'][j]
                if u < 0 or u > b.get('life', 2.5): continue
                try: base = np.array(TL.anchor(b.get('rel'), f - 1)) + np.array(b.get('off', (0, 0, 0.6)))
                except KeyError: continue
                v0 = K['dirv'][j] * b.get('speed', 1.6) * K['sp'][j]; kk = 2.2; vt = np.array([0, 0, -0.35 if kind == 'confetti' else 0.12])
                p = base + vt * u + (v0 - vt) * (1 - np.exp(-kk * u)) / kk
                p[0] += 0.03 * np.sin(K['w'][j, 0] * u + K['ph'][j, 0]); P[j] = p; act[j] = True
            sz = np.where(kind == 'hearts', 0.035, 0.012) * K['size']
            if kind == 'hearts':          # camera-facing, gentle sway
                d = cp - P; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                u_ = np.cross(d, [0, 0, 1.0]); u_ /= np.maximum(np.linalg.norm(u_, axis=1, keepdims=True), 1e-6); v_ = np.cross(u_, d)
                a = 0.3 * np.sin(t * 3 + K['ph'][:, 1])[:, None]
                u2 = u_ * np.cos(a) + v_ * np.sin(a); v2 = -u_ * np.sin(a) + v_ * np.cos(a)
            else:
                a = K['ph'][:, 0] + K['w'][:, 0] * t; b2 = K['ph'][:, 1] + K['w'][:, 1] * t
                u2 = np.stack([np.cos(a), np.sin(a) * np.cos(b2), np.sin(a) * np.sin(b2)], -1)
                v2 = np.cross(u2, [0.3, 0.2, 0.9]); v2 /= np.maximum(np.linalg.norm(v2, axis=1, keepdims=True), 1e-6)
            sh = K['shape']
            V = P[:, None, :] + (u2[:, None, :] * sh[None, :, 0:1] + v2[:, None, :] * sh[None, :, 1:2]) * sz[:, None, None]
            V[~act] = (0, 0, -60)
            K['o'].data.vertices.foreach_set('co', V.reshape(-1, 3).astype(np.float32).ravel()); K['o'].data.update()
