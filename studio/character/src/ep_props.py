"""Sets and props of the ECONOMY reels (needs bpy), driven by ep_timeline / shots.json; imported by ep_scene.py next to ep_sets.py.
  market(O)   supermarket checkout: checker floor, shelves of products, belt, register, GROCERY sign, ceiling lights
  farm(O)     field with crop rows, red barn + silo, fence, crate table, pallet, tractor, hills
  road(O)     road with lane marks, FOOD PLANT, WAREHOUSE/WHOLESALE, GROCERY store, DINER with an outdoor table, trees
  Coins       N gold coins (one shared mesh) that stack, split, fly in arcs and ride the truck: shots.json 'coins'
  Panels      3D number signs IN the world (board + extruded text): pop in, count up ($0.00 -> $18.90) or type letter by letter
  Bars        3D bars that grow (comparison of two numbers)
  Truck       flatbed truck driving along keys (wheels turn), coins can ride it (group "rel": "truck")
Every set object is tagged with a WORLD level (reel_world.tag); dynamic props are not tagged (they hide themselves per frame).
Everything is set per frame by apply(f) (no keyframes)."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Euler
import reel_world as RWD
import reel_timeline as TL
import ep_sets as ES

lin = RWD.lin
mat = ES.mat
rnd = random.Random(11)


def _assign(o, m): o.data.materials.clear(); o.data.materials.append(m)


def box(loc, size, m, name='box', bevel=0.0, lvl=1, parent=None, tag=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = size; o.name = name; _assign(o, m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 2
    if parent: o.parent = parent
    if tag: RWD.tag(o, lvl)
    return o


def cyl(loc, r, depth, m, name='cyl', verts=24, rot=(0, 0, 0), lvl=1, tag=True, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, vertices=verts); o = bpy.context.object
    o.rotation_euler = tuple(math.radians(v) for v in rot); o.name = name; _assign(o, m)
    if parent: o.parent = parent
    if tag: RWD.tag(o, lvl)
    return o


def blob(loc, scale, m, name='blob', sub=2, lvl=1):
    o = ES.blob(loc, scale, m, name, sub); RWD.tag(o, lvl); return o


def text(body, loc, size, m, rot=(90, 0, 0), extrude=0.004, lvl=1, tag=True, parent=None, align='CENTER'):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    if ES.FONT[0]: cu.font = ES.FONT[0]
    o = bpy.data.objects.new('txt_' + body[:8], cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(v) for v in rot); o.data.materials.append(m)
    if parent: o.parent = parent
    if tag: RWD.tag(o, lvl)
    return o


def prism(P, w, d, h, m, name='roof', lvl=1):
    """gable roof: ridge along x, base w (x) by d (y) at P (centre of the base), height h"""
    hw, hd = w / 2, d / 2
    V = [(-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0), (-hw, 0, h), (hw, 0, h)]
    F = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = P; o.data.materials.append(m)
    RWD.tag(o, lvl); return o


def ground_plane(O, m, size=420.0, name='epground'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(O[0], O[1] + size * 0.3, O[2])); g = bpy.context.object
    g.name = name; g.scale = (size, size, 1); g.data.materials.append(m); RWD.tag(g, 1); return g


def grass_mat(name, c0='#6E9A3E', c1='#A9C45C', scale=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.95
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*lin(c0), 1); cr.color_ramp.elements[1].color = (*lin(c1), 1)
    l.new(nz.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], bs.inputs['Base Color'])
    return m


def stripe_mat(name, c0, c1, scale, axis='X', rough=0.9, emit=0.0):
    """bands along an axis (crop rows, awnings)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = scale; wv.bands_direction = axis
    wv.inputs['Distortion'].default_value = 0.0
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    mr = n.new('ShaderNodeMath'); mr.operation = 'GREATER_THAN'; mr.inputs[1].default_value = 0.5; l.new(wv.outputs['Fac'], mr.inputs[0])
    mx = n.new('ShaderNodeMixRGB'); mx.inputs['Color1'].default_value = (*lin(c0), 1); mx.inputs['Color2'].default_value = (*lin(c1), 1)
    l.new(mr.outputs[0], mx.inputs['Fac']); l.new(mx.outputs['Color'], bs.inputs['Base Color'])
    if emit:
        l.new(mx.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    return m


def tree(P, s=1.0, lvl=1):
    cyl((P[0], P[1], P[2] + 0.6 * s), 0.09 * s, 1.2 * s, mat('trunk', '#7A5236', 0.8), 'trunk', 8, lvl=lvl)
    blob((P[0], P[1], P[2] + 1.55 * s), (0.75 * s, 0.75 * s, 0.85 * s), mat('crown%d' % rnd.randint(0, 2), rnd.choice(['#5E8F3A', '#6FA044', '#4F7E33']), 0.85), 'crown', 2, lvl)


def sign(P, body, size, fg, bg, w=None, h=None, lvl=1, emit=0.6, rot=0):
    """flat sign facing -y (rot = yaw in degrees): board + extruded text"""
    w = w or size * 0.66 * len(body) + size * 0.8; h = h or size * 1.6
    yaw = math.radians(rot)
    b = box(P, (w, 0.05, h), mat('signbg_' + bg, bg, 0.5), 'signboard', bevel=0.01, lvl=lvl); b.rotation_euler = (0, 0, yaw)
    off = Vector((0, -0.035, 0)); off.rotate(b.rotation_euler)
    text(body, tuple(Vector(P) + off), size, mat('signfg_' + fg, fg, 0.4, emit=emit), rot=(90, 0, rot), extrude=0.006, lvl=lvl)
    return b


# ------------------------------------------------------------------ SUPERMARKET
MARKET = {}


def market(O):
    ox, oy, oz = O
    P = lambda x, y, z: (ox + x, oy + y, oz + z)
    mf = bpy.data.materials.new('mkfloor'); mf.use_nodes = True; n = mf.node_tree.nodes; l = mf.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.25
    ck = n.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0
    ck.inputs['Color1'].default_value = (*lin('#F3EBDD'), 1); ck.inputs['Color2'].default_value = (*lin('#D9D2C6'), 1)
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 2.0, 2.0)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], ck.inputs['Vector']); l.new(ck.outputs['Color'], bs.inputs['Base Color'])
    box(P(0, -1, -0.1), (18, 12, 0.2), mf, 'mk_floor')
    mw = mat('mkwall', '#EFE6D6', 0.85)
    box(P(0, 4.6, 1.8), (18, 0.2, 3.6), mw, 'mk_back'); box(P(0, -7, 1.8), (18, 0.2, 3.6), mw, 'mk_front')
    for sx in (-9, 9): box(P(sx, -1, 1.8), (0.2, 12, 3.6), mw, 'mk_side')
    box(P(0, -1, 3.6), (18, 12, 0.2), mat('mkceil', '#F7F2EA', 0.9), 'mk_ceiling')
    box(P(0, 4.48, 0.5), (18, 0.04, 1.0), mat('mkwainscot', '#2A9D8F', 0.6), 'mk_wainscot')
    # shelves: two aisles of product boxes (detail level 2 for the products)
    cols = ['#F2645A', '#FFD25A', '#7FB2F0', '#2A9D8F', '#F29CC2', '#FF9A4A', '#9BD36A', '#FBF7EE']
    mpr = [mat(f'prod{i}', c, 0.55, emit=0.05) for i, c in enumerate(cols)]
    mfr = mat('shelfframe', '#3F4660', 0.5, metal=0.3); msh = mat('shelfboard', '#D8CFD3', 0.5)
    for ay in (2.3, 3.7):
        box(P(0, ay + 0.2, 0.9), (13, 0.1, 1.8), mfr, 'shelfback')
        for lv in range(4):
            z = 0.12 + lv * 0.45
            box(P(0, ay, z), (13, 0.5, 0.04), msh, 'shelf')
            x = -6.4
            while x < 6.3:
                w = rnd.uniform(0.12, 0.26); h = rnd.uniform(0.18, 0.34)
                box(P(x + w / 2, ay - 0.05, z + 0.02 + h / 2), (w * 0.92, 0.28, h), mpr[rnd.randrange(len(mpr))], 'product', lvl=2 if ay > 3 else 1)
                x += w
    sign(P(0, 1.3, 2.75), 'GROCERY', 0.36, '#FBF7EE', '#F2645A', lvl=1, emit=0.8)
    sign(P(-4.2, 2.0, 2.45), 'PRODUCE', 0.16, '#2A1D17', '#9BD36A', lvl=2, emit=0.2)
    sign(P(4.2, 2.0, 2.45), 'BAKERY', 0.16, '#2A1D17', '#FFD25A', lvl=2, emit=0.2)
    # checkout: counter, belt, register, card reader, products waiting
    mc = mat('counter', '#2A9D8F', 0.45, coat=0.3); mtop = mat('countertop', '#FBF7EE', 0.3)
    box(P(0.1, 0.5, 0.31), (2.8, 0.7, 0.62), mc, 'counter', bevel=0.02)
    box(P(0.1, 0.5, 0.625), (2.9, 0.76, 0.03), mtop, 'countertop')
    box(P(-0.35, 0.5, 0.645), (1.7, 0.5, 0.02), mat('belt', '#2B3045', 0.7), 'belt')
    for k in range(9): box(P(-1.15 + 0.2 * k, 0.5, 0.657), (0.012, 0.5, 0.004), mat('beltline', '#3F4660', 0.6), 'beltline', lvl=2)
    box(P(-1.25, 0.5, 0.720), (0.04, 0.6, 0.16), mat('divider', '#F2645A', 0.5), 'divider')
    mr = mat('register', '#3F4660', 0.4, coat=0.4)
    box(P(0.95, 0.62, 0.720), (0.42, 0.36, 0.16), mr, 'register', bevel=0.01)
    box(P(0.95, 0.47, 0.690), (0.36, 0.04, 0.08), mat('drawer', '#2B3045', 0.4), 'drawer')
    box(P(0.95, 0.66, 0.890), (0.05, 0.05, 0.2), mr, 'regpost')
    box(P(0.95, 0.62, 1.020), (0.36, 0.06, 0.2), mr, 'regscreenbox', bevel=0.01)
    box(P(0.52, 0.30, 0.700), (0.1, 0.08, 0.12), mat('reader', '#2A1D17', 0.4), 'cardreader')
    box(P(0.52, 0.255, 0.730), (0.07, 0.01, 0.04), mat('readerscr', '#7CFFB2', 0.3, emit=2.0), 'readerscr')
    # products on the belt start (milk, cereal, apples)
    box(P(-1.05, 0.42, 0.750), (0.1, 0.1, 0.2), mat('milk', '#FBF7EE', 0.5), 'milk'); box(P(-1.05, 0.42, 0.870), (0.1, 0.1, 0.04), mat('milkcap', '#7FB2F0', 0.5), 'milkcap')
    box(P(-0.9, 0.6, 0.770), (0.18, 0.06, 0.26), mat('cereal', '#FFD25A', 0.5), 'cereal')
    for k in range(5): blob(P(-1.08 + 0.07 * k, 0.62, 0.69), (0.035, 0.035, 0.033), mat('apple', '#E8352B', 0.4), 'apple', 2)
    # lights
    mp_ = mat('mkpanel', '#FFFFFF', 0.5, emit=3.0)
    for lx in (-4.5, 0.0, 4.5):
        for ly in (-2.0, 1.5):
            box(P(lx, ly, 3.48), (1.4, 0.5, 0.02), mp_, 'mkpanel')
            bpy.ops.object.light_add(type='AREA', location=P(lx, ly, 3.45)); L = bpy.context.object
            L.data.shape = 'RECTANGLE'; L.data.size = 1.4; L.data.size_y = 0.5; L.data.energy = 140; L.data.color = lin('#FFF3E2')
    bpy.ops.object.light_add(type='AREA', location=P(0, -3.0, 2.0)); L = bpy.context.object   # soft front fill on the counter
    L.data.size = 4; L.data.energy = 90; L.data.color = lin('#FFE6C8'); L.rotation_euler = (math.radians(60), 0, 0)
    MARKET['ok'] = True


# ------------------------------------------------------------------ FARM
def farm(O):
    ox, oy, oz = O
    P = lambda x, y, z: (ox + x, oy + y, oz + z)
    ground_plane(O, grass_mat('farmgrass'), name='farmground')
    field = box(P(-2.0, 9.0, 0.02), (16, 12, 0.05), stripe_mat('rows', '#7A5236', '#6FA044', 1.6, 'X'), 'field')
    for k in range(14):                      # crop rows: low green ridges (detail level 2)
        box(P(-9.5 + k * 1.1 + 0.25, 9.0, 0.08), (0.28, 11.6, 0.1), mat('crop', '#5E8F3A', 0.85, noise=0.3, scale=8), 'croprow', lvl=2)
    box(P(0, 1.6, 0.012), (40, 1.4, 0.02), mat('dirtroad', '#D6B27C', 0.95, noise=0.2, scale=3), 'farmpath')
    # barn + silo
    bx, by = 4.2, 6.0
    mred = mat('barnred', '#B83A2E', 0.7, noise=0.1, scale=10); mwt = mat('trim', '#FBF7EE', 0.6)
    box(P(bx, by, 1.1), (3.4, 2.8, 2.2), mred, 'barn')
    prism(P(bx, by, 2.2), 3.7, 3.1, 1.3, mat('barnroof', '#5B4A44', 0.7), 'barnroof')
    box(P(bx, by - 1.42, 0.85), (1.3, 0.04, 1.7), mat('barndoor', '#93342A', 0.7), 'barndoor')
    for a in (40, -40): b = box(P(bx, by - 1.45, 0.85), (1.9, 0.03, 0.08), mwt, 'doorX'); b.rotation_euler = (0, math.radians(a), 0)
    box(P(bx, by - 1.45, 0.85), (1.34, 0.03, 1.74), mwt, 'doorframe').scale = (1.34, 0.01, 1.74)
    sign(P(bx, by - 1.47, 2.0), 'FARM', 0.28, '#FBF7EE', '#5B4A44', emit=0.5)
    cyl(P(bx + 2.4, by + 0.3, 1.7), 0.75, 3.4, mat('silo', '#C9CED8', 0.4, metal=0.5), 'silo', 32)
    blob(P(bx + 2.4, by + 0.3, 3.4), (0.78, 0.78, 0.45), mat('silotop', '#8A8F98', 0.4, metal=0.5), 'silotop', 3)
    # fence
    mwood = mat('fencewood', '#B0703C', 0.7, noise=0.15, scale=12)
    for k in range(16):
        box(P(-9 + k * 0.8, 2.6, 0.35), (0.07, 0.07, 0.7), mwood, 'fencepost', lvl=1 if k % 2 == 0 else 2)
    for z in (0.3, 0.55): box(P(-3, 2.6, z), (12.2, 0.04, 0.06), mwood, 'fencerail')
    # crate table (the farm's coins) and the pallet (the other dollars)
    box(P(0.6, 0.7, 0.225), (0.6, 0.42, 0.45), mat('crate', '#C98B4E', 0.7, noise=0.2, scale=14), 'crate', bevel=0.01)
    for z in (0.12, 0.3): box(P(0.6, 0.485, z), (0.62, 0.02, 0.04), mat('crateslat', '#8F5B2E', 0.7), 'crateslat', lvl=2)
    box(P(-1.25, 0.85, 0.06), (1.0, 0.8, 0.12), mat('pallet', '#D6B27C', 0.8, noise=0.2, scale=14), 'pallet', bevel=0.005)
    # tractor
    tx, ty = -4.0, 4.2; mg = mat('tractor', '#3F8F3A', 0.45, coat=0.3); mk = mat('tire', '#2A1D17', 0.8)
    box(P(tx, ty, 0.75), (1.4, 0.8, 0.6), mg, 'tractorbody', bevel=0.03)
    box(P(tx - 0.35, ty, 1.35), (0.7, 0.75, 0.7), mat('cabglass', '#CFE6F5', 0.15, emit=0.3), 'tractorcab')
    for wx, r_ in ((-0.45, 0.55), (0.55, 0.32)):
        for wy in (-0.48, 0.48): cyl(P(tx + wx, ty + wy, r_), r_, 0.22, mk, 'tractorwheel', 24, rot=(90, 0, 0))
    # hills + trees
    for k, (hx, hy, s) in enumerate(((-60, 90, 40), (-10, 120, 55), (50, 95, 38), (110, 130, 60), (-110, 140, 60))):
        blob(P(hx, hy, -s * 0.55), (s * 1.6, s * 0.7, s), mat(f'hill{k}', ['#7FA35A', '#8DAF64', '#6E9A4E'][k % 3], 0.95), 'hill', 3)
    for (x, y, s) in ((8.5, 9, 1.4), (10, 6, 1.2), (-7.5, 8, 1.3), (-11, 5, 1.1), (12, 12, 1.5), (-1, 18, 1.6)):
        tree(P(x, y, 0), s)


# ------------------------------------------------------------------ ROAD (food plant, warehouse, grocery store, diner)
def road(O):
    ox, oy, oz = O
    P = lambda x, y, z: (ox + x, oy + y, oz + z)
    ground_plane(O, grass_mat('roadgrass', '#7DA548', '#B4C866'), name='roadground')
    box(P(5, 2.0, 0.02), (140, 2.8, 0.04), mat('asphalt', '#4A4D57', 0.8, noise=0.2, scale=20), 'asphalt')
    for k in range(-30, 60):
        box(P(k * 1.6, 2.0, 0.043), (0.8, 0.08, 0.008), mat('lane', '#FFD25A', 0.5), 'lane')
    msw = mat('sidewalk', '#D8CFC2', 0.85)
    box(P(5, 0.15, 0.04), (140, 0.9, 0.08), msw, 'sidewalk_near'); box(P(5, 4.0, 0.04), (140, 1.2, 0.08), msw, 'sidewalk_far')
    # FOOD PLANT
    mpl = mat('plant', '#C9D4DC', 0.6); mdk = mat('plantdark', '#3F4660', 0.6)
    box(P(-4, 8.0, 1.6), (6, 3.6, 3.2), mpl, 'foodplant')
    box(P(-4, 8.0, 3.25), (6.2, 3.8, 0.12), mdk, 'plantroof')
    for cx in (-5.8, -4.9): cyl(P(cx, 8.8, 4.2), 0.22, 2.0, mat('chimney', '#8A8F98', 0.5, metal=0.4), 'chimney', 16)
    box(P(-3.0, 6.18, 0.75), (1.5, 0.06, 1.5), mdk, 'plantdoor')
    for k in range(4): box(P(-5.6 + k * 0.5, 6.18, 2.0), (0.35, 0.04, 0.5), mat('plantwin', '#CFE6F5', 0.2, emit=0.6), 'plantwin', lvl=2)
    sign(P(-4, 6.12, 2.75), 'FOOD PLANT', 0.32, '#FBF7EE', '#2A9D8F', emit=0.6)
    # WAREHOUSE / WHOLESALE
    mwh = stripe_mat('corrugated', '#D9C9A8', '#C8B892', 14, 'X', 0.7)
    box(P(5.5, 8.6, 1.5), (7, 4.6, 3.0), mwh, 'warehouse')
    prism(P(5.5, 8.6, 3.0), 7.2, 4.8, 0.7, mat('whroof', '#8A8F98', 0.6), 'whroof')
    for k in range(3): box(P(3.6 + k * 1.9, 6.28, 0.9), (1.4, 0.05, 1.8), mat('whdoor', '#8A8F98', 0.5, metal=0.4), 'whdoor')
    sign(P(5.5, 6.22, 2.3), 'WAREHOUSE', 0.42, '#2A1D17', '#FFD25A', emit=0.3)
    # GROCERY store with striped awning
    box(P(13.5, 8.0, 1.3), (5, 3.6, 2.6), mat('store', '#FBF7EE', 0.7), 'store')
    aw = box(P(13.5, 5.95, 2.0), (5.0, 0.8, 0.06), stripe_mat('awning', '#F2645A', '#FBF7EE', 9, 'X', 0.6), 'awning'); aw.rotation_euler = (math.radians(-18), 0, 0)
    box(P(13.5, 6.18, 0.9), (3.6, 0.05, 1.3), mat('storewin', '#CFE6F5', 0.15, emit=0.5), 'storewin')
    sign(P(13.5, 6.15, 2.4), 'GROCERY', 0.38, '#FBF7EE', '#F2645A', emit=0.6)
    # DINER + outdoor table
    box(P(22, 7.6, 1.2), (5, 3.4, 2.4), mat('diner', '#7FB2F0', 0.5, coat=0.4), 'diner', bevel=0.05)
    box(P(22, 7.6, 2.45), (5.2, 3.6, 0.12), mat('dinerroof', '#F2645A', 0.5), 'dinerroof')
    box(P(22, 5.88, 1.0), (3.6, 0.05, 0.9), mat('dinerwin', '#FFE9C2', 0.15, emit=1.2), 'dinerwin')
    box(P(19.9, 5.88, 0.95), (0.8, 0.05, 1.8), mat('dinerdoor', '#2A1D17', 0.5), 'dinerdoor')
    sign(P(22, 5.82, 2.05), 'DINER', 0.34, '#FF6FA8', '#2A1D17', emit=3.0)
    mtb = mat('tabletop', '#FBF7EE', 0.4); mlg = mat('tableleg', '#3F4660', 0.4, metal=0.5)
    box(P(21.3, 4.75, 0.55), (0.9, 0.6, 0.04), mtb, 'tabletop', bevel=0.01)
    cyl(P(21.3, 4.75, 0.27), 0.04, 0.54, mlg, 'tableleg', 12)
    cyl(P(21.0, 4.75, 0.578), 0.13, 0.015, mat('plate', '#FFFFFF', 0.3), 'plate', 32)
    blob(P(21.0, 4.75, 0.612), (0.08, 0.06, 0.035), mat('burger', '#C98B4E', 0.6), 'burger', 2)
    # street trees and lamps
    for x in (-10, 1.5, 9.8, 17.8, 26, 32): tree(P(x, 10.8 if x < 0 else 11.5, 0), 1.3)
    for x in (-8, 0, 8, 16, 24): cyl(P(x, 3.6, 1.4), 0.04, 2.8, mat('lamppost', '#3F4660', 0.4, metal=0.5), 'lamppost', 10, lvl=2)
    for k, (hx, hy, s) in enumerate(((-70, 100, 45), (0, 130, 60), (80, 110, 50))):
        blob(P(hx, hy, -s * 0.55), (s * 1.6, s * 0.7, s), mat(f'rhill{k}', ['#7FA35A', '#8DAF64', '#6E9A4E'][k], 0.95), 'hill', 3)


# ------------------------------------------------------------------ truck (keys in shots.json 'truck')
class Truck:
    def __init__(self):
        S = TL.SPEC.get('truck')
        self.root = None
        if not S: return
        sc = bpy.context.scene
        self.root = bpy.data.objects.new('truck', None); sc.collection.objects.link(self.root)
        mcab = mat('cab', '#D94A3A', 0.35, coat=0.5); mbed = mat('flatbed', '#3F4660', 0.5); mk = mat('ttire', '#2A1D17', 0.8)
        R = self.root
        box((1.75, 0, 0.85), (0.9, 1.1, 1.1), mcab, 'cab', bevel=0.05, parent=R, tag=False)
        box((2.12, 0, 1.05), (0.12, 0.95, 0.45), mat('windshield', '#CFE6F5', 0.1, emit=0.4), 'windshield', parent=R, tag=False)
        box((1.75, -0.56, 0.75), (0.55, 0.02, 0.3), mat('cabdoor', '#FBF7EE', 0.5), 'cabdoor', parent=R, tag=False)
        box((0.0, 0, 0.5), (3.0, 1.1, 0.12), mbed, 'flatbed', parent=R, tag=False)
        for sy in (-0.53, 0.53): box((0.0, sy, 0.62), (3.0, 0.04, 0.14), mat('rail', '#FFD25A', 0.5), 'rail', parent=R, tag=False)
        box((0.0, 0, 0.28), (3.6, 0.5, 0.2), mbed, 'chassis', parent=R, tag=False)
        self.wheels = []
        for wx in (-1.0, -0.4, 1.75):
            for wy in (-0.52, 0.52):
                w = cyl((wx, wy, 0.26), 0.26, 0.18, mk, 'twheel', 20, rot=(90, 0, 0), tag=False, parent=R)
                cyl((0, 0, 0.0), 0.12, 0.19, mat('hub', '#C9CED8', 0.3, metal=0.7), 'hub', 12, tag=False, parent=w)
                self.wheels.append(w)
        self.keys = [(TL.T(k[0]), Vector(TL.add(TL.SETS[S['set']]['origin'], (k[1], k[2], 0))), k[3] if len(k) > 3 else 0.0) for k in S['keys']]
        self.root.location = (0, 0, -60)

    def state(self, t):
        """(location, yaw degrees, distance driven) at t"""
        ks = self.keys
        if t <= ks[0][0]: return ks[0][1], ks[0][2], 0.0
        dist = 0.0
        for (a, pa, ya), (b, pb, yb) in zip(ks, ks[1:]):
            if t < b:
                u = TL.inout((t - a) / max(1e-3, b - a))
                return pa.lerp(pb, u), ya + (yb - ya) * u, dist + (pb - pa).length * u
            dist += (pb - pa).length
        return ks[-1][1], ks[-1][2], dist

    def apply(self, t):
        if not self.root: return
        loc, yaw, d = self.state(t)
        self.root.location = loc; self.root.rotation_euler = (0, 0, math.radians(yaw))
        for w in self.wheels: w.rotation_euler = (math.radians(90), d / 0.26, 0)


TRUCK = [None]


def truck_point(t, off):
    """world point of an offset on the truck bed at time t"""
    tr = TRUCK[0]
    loc, yaw, _ = tr.state(t)
    v = Vector(off); v.rotate(Euler((0, 0, math.radians(yaw))))
    return loc + v


# ------------------------------------------------------------------ coins: 'coins' {n, r, keys: [{t, dur, stagger, arc, groups: [...]}]}
class Coins:
    """group: {ids: [a, b], at: [x,y,z] (world) | rel: 'truck' + at: offset on the bed, layout: stacks|row|pile|sink, cols, per, dx,
    from: [x,y,z] (where new coins fly in from), last: scale of the last coin (e.g. 0.9 for $18.90)}"""

    def __init__(self):
        S = TL.SPEC.get('coins')
        self.objs = []
        if not S: return
        self.S = S; n = S.get('n', 100); r = S.get('r', 0.032); th = S.get('thick', 0.009)
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=th, vertices=32, location=(0, 0, -60)); base = bpy.context.object
        base.name = 'coin'; bv = base.modifiers.new('bv', 'BEVEL'); bv.width = th * 0.3; bv.segments = 2
        m = mat('gold', '#F5C443', 0.28, metal=0.85, emit=0.08); _assign(base, m)
        me = base.data
        self.objs.append(base)
        for k in range(n - 1):
            o = base.copy(); bpy.context.scene.collection.objects.link(o); self.objs.append(o)
        self.th = th; self.r = r
        rng = np.random.default_rng(3)
        self.yaw = rng.uniform(0, 360, n); self.jit = rng.uniform(-1, 1, (n, 2)); self.spin = rng.uniform(1.0, 2.0, n)
        self.keys = sorted(S['keys'], key=lambda k: TL.T(k['t']))
        self.kt = [TL.T(k['t']) for k in self.keys]
        self.cache = {}

    def target(self, key_i, j, t):
        """(world position, scale, group) of coin j in key key_i at time t, or None if the coin is not in that key"""
        K = self.keys[key_i]
        for g in K['groups']:
            a, b = g['ids']
            if not a <= j < b: continue
            q = j - a; lay = g.get('layout', 'stacks')
            per = g.get('per', 10); cols = g.get('cols', 5); dx = g.get('dx', self.r * 2.3)
            if lay == 'stacks':
                s_, lv = divmod(q, per); off = ((s_ % cols) * dx - (min(cols, math.ceil((b - a) / per)) - 1) * dx / 2, (s_ // cols) * dx, lv * self.th * 1.02 + self.th / 2)
            elif lay == 'row':
                off = ((q - (b - a - 1) / 2) * dx, 0.0, self.th / 2)
            elif lay == 'pile':
                ang = q * 2.399; rr = dx * 0.55 * math.sqrt(q); lv = int(math.sqrt(q) * 0.8)
                off = (rr * math.cos(ang), rr * math.sin(ang) * 0.7, self.th / 2 + max(0.0, 0.06 - rr * 0.35) * 2.2 + lv * 0.0)
            else:   # sink: every coin to the same point (then hidden)
                off = (0.0, 0.0, 0.0)
            off = (off[0] + self.jit[j, 0] * 0.002, off[1] + self.jit[j, 1] * 0.002, off[2])
            if g.get('rel') == 'truck': p = truck_point(t, TL.add(tuple(g['at']), off))
            else: p = Vector(TL.add(tuple(g['at']), off))
            sc_ = g.get('last', 1.0) if (q == b - a - 1) else 1.0
            return p, sc_, g
        return None

    def apply(self, f):
        if not self.objs: return
        t = (f - 1) / TL.FPS
        ki = -1
        for i, kt in enumerate(self.kt):
            if kt <= t: ki = i
        for j, o in enumerate(self.objs):
            if ki < 0: o.location = (0, 0, -60); continue
            K = self.keys[ki]; cur = self.target(ki, j, t)
            if cur is None: o.location = (0, 0, -60); continue
            p1, s1, g = cur
            n_g = g['ids'][1] - g['ids'][0]; q = j - g['ids'][0]
            ts = self.kt[ki] + K.get('stagger', 0.5) * (q / max(1, n_g - 1)) if n_g > 1 else self.kt[ki]
            dur = K.get('dur', 0.6)
            u = (t - ts) / max(1e-3, dur)
            prev = self.target(ki - 1, j, self.kt[ki]) if ki > 0 else None
            if prev is not None and prev[2].get('layout') == 'sink': prev = None
            if prev is None and 'from' in g: prev = (Vector(tuple(g['from'])), 1.0, None)
            if K.get('snap') or (prev is not None and (prev[0] - p1).length > 40): prev = None
            rot = (0.0, 0.0, math.radians(self.yaw[j]))
            if u >= 1 or prev is None:
                if g.get('layout') == 'sink' and u >= 1: o.location = (0, 0, -60); continue
                pop = 1.0 if prev is not None or u >= 1 or K.get('snap') else TL.outback(max(0.0, u))
                if prev is None and u < 0 and not K.get('snap'): o.location = (0, 0, -60); continue
                o.location = p1; o.rotation_euler = rot; sc_ = s1 * (pop if prev is None and not K.get('snap') else 1.0)
                o.scale = (sc_, sc_, 1.0)
                continue
            if u < 0: p, sc_ = prev[0], prev[1]; o.location = p; o.rotation_euler = rot; o.scale = (sc_, sc_, 1.0); continue
            e = TL.inout(u); p0 = prev[0]
            arc = K.get('arc', 0.25) * math.sin(math.pi * u)
            o.location = p0.lerp(p1, e) + Vector((0, 0, arc))
            sp = self.spin[j] * 2 * math.pi * e * K.get('spins', 1.0)
            o.rotation_euler = (sp, 0.0, math.radians(self.yaw[j])); sc_ = prev[1] + (s1 - prev[1]) * e
            o.scale = (sc_, sc_, 1.0)


# ------------------------------------------------------------------ number panels IN the world
def _num(s):
    """'$18.90' -> (prefix '$', 18.90, decimals 2, suffix '')"""
    import re
    m = re.search(r'(\d[\d,]*\.?\d*)', s)
    if not m: return None
    v = m.group(1).replace(',', ''); dec = len(v.split('.')[1]) if '.' in v else 0
    return s[:m.start()], float(v), dec, s[m.end():]


class Panels:
    """'panels': [{id, text, sub, at (world), yaw (0 = facing -y, 90 = facing +x), size, t0, t1, fg, bg, count: [t, dur], type: [t, dur]}]"""

    def __init__(self):
        self.items = []
        for k_, Pn in enumerate(TL.SPEC.get('panels', [])):
            sc = bpy.context.scene
            root = bpy.data.objects.new('panel_' + Pn['id'], None); sc.collection.objects.link(root)
            root.location = tuple(Pn['at']); root.rotation_euler = (0, 0, math.radians(Pn.get('yaw', 0)))
            sz = Pn.get('size', 0.2); w, h = panel_size(Pn)
            mbg = mat(f'pbg{k_}', Pn.get('bg', '#2A1D17'), 0.45, emit=Pn.get('bg_emit', 0.15))
            mfg = mat(f'pfg{k_}', Pn.get('fg', '#FFD25A'), 0.35, emit=Pn.get('emit', 1.1))
            box((0, 0.012, 0), (w, 0.024, h), mbg, 'pboard', bevel=min(0.02, sz * 0.12), parent=root, tag=False)
            box((0, 0.022, 0), (w + sz * 0.12, 0.018, h + sz * 0.12), mat(f'prim{k_}', Pn.get('rim', '#FBF7EE'), 0.4, emit=0.3), 'prim', parent=root, tag=False)
            if Pn.get('post'):
                L = Pn['at'][2] - h / 2
                box((0, 0.04, -h / 2 - L / 2), (0.06, 0.06, L), mat(f'ppost{k_}', '#3F4660', 0.5, metal=0.3), 'ppost', parent=root, tag=False)
            zt = (sz * 0.38) if Pn.get('sub') else 0.0
            tx = text(Pn['text'], (0, -0.004, zt), sz, mfg, rot=(90, 0, 0), extrude=sz * 0.06, tag=False, parent=root)
            sub = None
            if Pn.get('sub'):
                sub = text(Pn['sub'], (0, -0.004, -sz * 0.52), sz * 0.42, mat(f'psub{k_}', Pn.get('subc', '#FBF7EE'), 0.4, emit=0.9),
                           rot=(90, 0, 0), extrude=sz * 0.03, tag=False, parent=root)
            kids = [c for c in root.children]
            self.items.append(dict(P=Pn, root=root, tx=tx, sub=sub, kids=kids, num=_num(Pn['text'])))

    def apply(self, f):
        t = (f - 1) / TL.FPS
        for it in self.items:
            Pn = it['P']; t0, t1 = TL.T(Pn['t0']), TL.T(Pn['t1'])
            on = t0 <= t < t1
            for o in it['kids']: o.hide_render = not on
            if not on: continue
            k = TL.outback(min(1.0, (t - t0) / 0.35)) if Pn.get('pop', True) else 1.0
            k *= TL.clamp((t1 - t) / 0.15) if Pn.get('pop', True) and t1 < TL.FRAMES / TL.FPS - 0.1 else 1.0
            k = max(0.001, k); it['root'].scale = (k, k, k)
            body = Pn['text']
            if Pn.get('count') and it['num']:
                ca, cd = TL.T(Pn['count'][0]), Pn['count'][1]; pre, v, dec, suf = it['num']
                u = TL.out((t - ca) / max(1e-3, cd)) if t >= ca else 0.0
                body = f'{pre}{v * u:,.{dec}f}{suf}'
            if Pn.get('type'):
                ta, td = TL.T(Pn['type'][0]), Pn['type'][1]
                n = int(round(len(body) * TL.clamp((t - ta) / max(1e-3, td))))
                body = body[:n] + ('|' if n < len(Pn['text']) and int(t * 4) % 2 == 0 else '')
                body = body or ' '
            if it['tx'].data.body != body: it['tx'].data.body = body


def panel_size(Pn):
    """board (w, h) in metres from the text length (Inter Display Black ~0.66 em per glyph)"""
    sz = Pn.get('size', 0.2)
    w = max(len(Pn['text']) * 0.66 * sz, len(Pn.get('sub', '')) * 0.66 * 0.42 * sz) + sz * 0.7
    h = sz * (1.25 + (0.75 if Pn.get('sub') else 0.0))
    return w, h


# ------------------------------------------------------------------ growing bars
class Bars:
    """'bars': [{at (world, base centre), w, d, h, color, t0, grow: [t, dur], t1}]"""

    def __init__(self):
        self.items = []
        for k_, B in enumerate(TL.SPEC.get('bars', [])):
            root = bpy.data.objects.new('bar', None); bpy.context.scene.collection.objects.link(root); root.location = tuple(B['at'])
            box((0, 0, 0.5), (B.get('w', 0.3), B.get('d', 0.3), 1.0), mat(f'bar{k_}', B.get('color', '#FFD25A'), 0.4, emit=0.4, coat=0.4),
                'barbody', bevel=0.01, parent=root, tag=False)
            self.items.append((B, root))

    def apply(self, f):
        t = (f - 1) / TL.FPS
        for B, root in self.items:
            on = TL.T(B['t0']) <= t < TL.T(B['t1'])
            for c in root.children: c.hide_render = not on
            ga, gd = TL.T(B['grow'][0]), B['grow'][1]
            u = TL.outback(TL.clamp((t - ga) / gd), 1.2) if t >= ga else 0.0
            root.scale = (1, 1, max(0.002, B['h'] * u))


# ------------------------------------------------------------------ build + per-frame apply
PROPS = {}


def build(font):
    ES.FONT[0] = font
    for name, st in TL.SETS.items():
        k = st.get('kind'); O = tuple(st['origin'])
        if k == 'market': market(O)
        elif k == 'farm': farm(O)
        elif k == 'road': road(O)
    TRUCK[0] = Truck()
    PROPS.update(coins=Coins(), panels=Panels(), bars=Bars())


def apply(f):
    if not PROPS: return
    t = (f - 1) / TL.FPS
    if TRUCK[0]: TRUCK[0].apply(t)
    PROPS['coins'].apply(f); PROPS['panels'].apply(f); PROPS['bars'].apply(f)
