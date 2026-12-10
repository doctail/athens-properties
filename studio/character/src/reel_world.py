"""The park of the reel "DO NOT PRESS" at four WORLD quality levels (q1..q4), imported by reel_scene.py (needs bpy).
Every object carries o['lvl'] (1..4): build(maxlvl) creates the objects up to maxlvl, set_level(L) hides those above L
and sets the EEVEE quality of L (TAA samples, shadow resolution / rays / steps / soft-shadow jitter, horizon-scan AO,
screen-space ray tracing, light volume), so the benchmark measures q1..q4 in ONE process after ONE shader compile.
Big batches are merged meshes built with numpy (grass tufts, flowers, rocks, cobbles, crowns): few objects, fast depsgraph.
Wind: grass, crowns and bunting sway by material displacement driven by one value node 'T' per material (EEVEE: a uniform,
no recompile; Cycles: kept static, a changing displacement would re-tessellate every frame).
Levels (cumulative; numbers in LEVELS below):
  q1 tufted grass with root-to-tip colour, trees with clustered crowns + trunks, bushes, flowers with stems, rocks, bench,
     lamp, mountains in layers, haze cards, 3D clouds, warm low sun + cool sky fill + warm bounce, 16 TAA, coarse shadows
  q2 x2.5 grass, flower beds, path border stones, fence, bunting, extra lamps/bench, near hills with trees, birds, 3D pollen,
     horizon-scan AO, finer shadows, 24 TAA
  q3 x5 grass, cobbles on the path, pond with lily pads, second hill line, more trees/clouds, soft (jittered) sun shadows, 32 TAA
  q4 x9 grass, densest flowers/trees/pollen, screen-space ray tracing (glossy button/pond), very light EEVEE light volume, 48 TAA
"""
import bpy, math, random
import numpy as np
from mathutils import Vector

LEVELS = {
    1: dict(taa=16, shadow_scale=0.5, shadow_res=0.004, rays=1, steps=4, jitter=False, ao=False, rt=False, vol=False),
    2: dict(taa=24, shadow_scale=1.0, shadow_res=0.002, rays=1, steps=6, jitter=False, ao=True, rt=False, vol=False),
    3: dict(taa=32, shadow_scale=1.0, shadow_res=0.001, rays=2, steps=8, jitter=True, ao=True, rt=False, vol=False),
    4: dict(taa=48, shadow_scale=1.0, shadow_res=0.0006, rays=2, steps=10, jitter=True, ao=True, rt=True, vol=True),
}
GRASS = {1: 9000, 2: 14000, 3: 22000, 4: 36000}          # blades added at each level (cumulative 9k, 23k, 45k, 81k)
FLOWERS = {1: 160, 2: 260, 3: 420, 4: 600}
ROCKS = {1: 12, 2: 16, 3: 26, 4: 30}
BGTREES = {1: 22, 2: 18, 3: 24, 4: 30}
CLOUDS = {1: 5, 2: 4, 3: 5, 4: 6}
BIRDS = {2: 5, 3: 4, 4: 5}
POLLEN = {2: 60, 3: 50, 4: 60}
LEAVES = {1: 40, 2: 20, 3: 30, 4: 30}

sc = bpy.context.scene
import reel_timeline as TL
LOWCAM = sorted({(round(c['pos'][0], 1), round(c['pos'][1], 1)) for c in (TL.cam(f) for f in range(TL.FRAMES)) if c['pos'][2] < 0.6})
OBJS = []                 # (object, level)
WIND = []                 # value nodes 'T' of the wind materials
LVL_LIGHTS = {}           # extra handles set by build()
ENGINE = 'EEVEE'
rnd = random.Random(7)
rng = np.random.default_rng(5)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def tag(o, L):
    o['lvl'] = L; OBJS.append((o, L)); return o


# ------------------------------------------------------------------ terrain (same formula the ground grid uses)
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    flat = np.where(np.abs(x) < 4, np.maximum(0.0, 1 - np.maximum(np.abs(y - 0.6), 0) / 2.2), np.maximum(0.0, 1 - np.abs(y) / 1.6))
    return ((0.18 * np.sin(x * 0.35 + 1.1) * np.sin(y * 0.4) + 0.10 * np.sin(x * 0.9 - y * 0.6)) * (1 - flat)
            * np.minimum(1, np.maximum(0, y + 2) / 3) + np.maximum(0, y - 10) * 0.03)


def on_path(x, y, margin=0.0):
    return np.abs(np.asarray(y)) < 0.64 + margin


# ------------------------------------------------------------------ materials
def mat(name, col, rough=0.9, emit=0.0, noise=0.0, scale=4.0, bump=0.0, bscale=30.0, metal=0.0, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    try: bs.inputs['Specular IOR Level'].default_value = spec
    except KeyError: pass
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


def vcol_mat(name, rough=0.85, noise=0.12, nscale=6.0, emit=0.0, bump=0.0, bscale=20.0, sss_tint=None):
    """base colour from the vertex colour 'Col' times a little noise variation"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    bs = n['Principled BSDF']; bs.inputs['Roughness'].default_value = rough
    at = n.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    col = at.outputs['Color']
    if noise:
        tx = n.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = nscale; tx.inputs['Detail'].default_value = 3
        mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - noise; mr.inputs['To Max'].default_value = 1 + noise
        l.new(tx.outputs['Fac'], mr.inputs['Value'])
        mu = n.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; l.new(col, mu.inputs[0]); l.new(mr.outputs['Result'], mu.inputs['Scale'])
        col = mu.outputs['Vector']
    l.new(col, bs.inputs['Base Color'])
    if emit:
        l.new(at.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = emit
    if bump:
        tb = n.new('ShaderNodeTexNoise'); tb.inputs['Scale'].default_value = bscale; tb.inputs['Detail'].default_value = 6
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        l.new(tb.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], bs.inputs['Normal'])
    return m


def add_wind(m, amp, freq=1.6, kx=0.55, ky=0.35, use_attr=True, zref=None):
    """lateral sway by displacement: offset = amp * w * (sin(f t + kx x + ky y), 0.4 cos(...), 0); w = attribute 'wind'
    (0 at the root, 1 at the tip) or (z - zref) for crowns. One value node 'T' per material, set every frame."""
    nt = m.node_tree; n = nt.nodes; l = nt.links
    T = n.new('ShaderNodeValue'); T.name = 'T'; T.outputs[0].default_value = 0.0
    geo = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sp.inputs[0])

    def M(op, a, b=None, v=None):
        x = n.new('ShaderNodeMath'); x.operation = op
        l.new(a, x.inputs[0]) if not isinstance(a, (int, float)) else x.inputs.__getitem__(0).__setattr__('default_value', a)
        if b is not None:
            l.new(b, x.inputs[1]) if not isinstance(b, (int, float)) else x.inputs.__getitem__(1).__setattr__('default_value', b)
        return x.outputs[0]
    ph = M('ADD', M('MULTIPLY', T.outputs[0], freq), M('ADD', M('MULTIPLY', sp.outputs['X'], kx), M('MULTIPLY', sp.outputs['Y'], ky)))
    gust = M('ADD', 0.75, M('MULTIPLY', M('SINE', M('ADD', M('MULTIPLY', T.outputs[0], 0.7), M('MULTIPLY', sp.outputs['X'], 0.13))), 0.25))
    if use_attr:
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'wind'; w = at.outputs['Fac']
    else:
        w = M('MAXIMUM', M('SUBTRACT', sp.outputs['Z'], zref), 0.0)
    a = M('MULTIPLY', M('MULTIPLY', w, gust), amp)
    cx = n.new('ShaderNodeCombineXYZ')
    l.new(M('MULTIPLY', M('SINE', ph), a), cx.inputs['X']); l.new(M('MULTIPLY', M('COSINE', M('MULTIPLY', ph, 1.3)), M('MULTIPLY', a, 0.4)), cx.inputs['Y'])
    vd = n.new('ShaderNodeVectorDisplacement'); vd.space = 'WORLD'; vd.inputs['Midlevel'].default_value = 0.0; vd.inputs['Scale'].default_value = 1.0
    l.new(cx.outputs['Vector'], vd.inputs['Vector'])
    out = n['Material Output']; l.new(vd.outputs['Displacement'], out.inputs['Displacement'])
    m.displacement_method = 'DISPLACEMENT'
    try: m.max_vertex_displacement = amp * 1.5 + 0.05
    except AttributeError: pass
    WIND.append(T)
    return m


# ------------------------------------------------------------------ fast merged meshes (triangles, optional per-vertex colour / wind / normals)
class Batch:
    def __init__(self):
        self.V = []; self.F = []; self.C = []; self.W = []; self.N = []; self.n = 0

    def add(self, v, f, col, wind=None, nrm=None):
        v = np.asarray(v, np.float32); f = np.asarray(f, np.int64)
        self.V.append(v); self.F.append(f + self.n); self.n += len(v)
        c = np.asarray(col, np.float32)
        self.C.append(np.broadcast_to(c if c.ndim == 2 else c[None, :], (len(v), 4)) if c.shape[-1] == 4 else
                      np.broadcast_to(np.r_[c, 1.0][None, :] if c.ndim == 1 else np.c_[c, np.ones(len(c))], (len(v), 4)))
        self.W.append(np.zeros(len(v), np.float32) if wind is None else np.asarray(wind, np.float32))
        self.N.append(None if nrm is None else np.asarray(nrm, np.float32))

    def make(self, name, m, L, smooth=True, shadow=True):
        if not self.V: return None
        V = np.concatenate(self.V); F = np.concatenate(self.F); C = np.concatenate(self.C); Wn = np.concatenate(self.W)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
        me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
        me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', (np.arange(len(F)) * 3).astype(np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth', np.full(len(F), smooth, bool))
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', C.ravel())
        if Wn.any():
            wa = me.attributes.new('wind', 'FLOAT', 'POINT'); wa.data.foreach_set('value', Wn)
        if all(x is not None for x in self.N):
            try: me.normals_split_custom_set_from_vertices(np.concatenate(self.N).tolist())
            except Exception: pass
        me.validate(); me.update()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
        o.visible_shadow = shadow
        return tag(o, L)


_ICO = {}


def ico(sub):
    """unit icosphere (verts, tri faces) for subdivision sub, cached"""
    if sub not in _ICO:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=sub, location=(0, 0, -500)); o = bpy.context.object
        me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
        me.calc_loop_triangles(); f = np.zeros(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', f)
        _ICO[sub] = (v.reshape(-1, 3), f.reshape(-1, 3)); bpy.data.objects.remove(o)
    return _ICO[sub]


def blobv(sub, c, s, jitter=0.0, seed=0):
    v, f = ico(sub); v = v.copy()
    if jitter:
        r = np.random.default_rng(abs(int(seed))); n = 1 + jitter * (r.random(len(v)) - 0.5) * 2
        v *= n[:, None]
    return v * np.asarray(s, np.float32) + np.asarray(c, np.float32), f


def boxv(c, s):
    x, y, z = [a / 2 for a in s]
    v = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], np.float32) + np.asarray(c, np.float32)
    f = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
    return v, f


def cylv(a, b, r0, r1, n=8):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32); d = b - a; L = np.linalg.norm(d); z = d / L
    x = np.cross(z, [0, 0, 1] if abs(z[2]) < 0.9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.cos(th)[:, None] * x + np.sin(th)[:, None] * y
    v = np.concatenate([a + r0 * ring, b + r1 * ring, [b]])
    f = [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
    return v, np.array(f)


# ------------------------------------------------------------------ builders
def ground(M_ground):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=180, y_subdivisions=120, size=1, location=(0, 0, 0)); g = bpy.context.object; g.name = 'ground'
    g.scale = (60, 40, 1); g.location = (0, 14, 0); bpy.ops.object.transform_apply(scale=True, location=True)
    co = np.zeros(len(g.data.vertices) * 3); g.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co[:, 2] = height(co[:, 0], co[:, 1]); g.data.vertices.foreach_set('co', co.ravel()); g.data.update()
    g.data.materials.append(M_ground); bpy.ops.object.shade_smooth()
    return tag(g, 1)


def grass(maxlvl):
    """tufts of curved blades, colour from dark root to sunny tip, normals bent up (soft stylised shading), wind weights"""
    m = add_wind(vcol_mat('grass', rough=0.75, noise=0.18, nscale=1.6, emit=0.12), 0.035)
    m.use_backface_culling = False
    roots = [np.array(lin(h)) for h in ('#4B7A32', '#56843A', '#5E8436')]
    tips = [np.array(lin(h)) for h in ('#C2D874', '#A8CA62', '#DCDC82', '#CFC872')]
    for L in range(1, maxlvl + 1):
        nb = GRASS[L]; nt = nb // 6
        r = np.random.default_rng(100 + L)
        near = int(nt * 0.72)
        cx = np.r_[r.uniform(-7, 8, near), r.uniform(-16, 16, nt - near)]
        cy = np.r_[r.uniform(-3.2, 6.5, near), r.uniform(5, 16, nt - near)]
        keep = ~on_path(cx, cy)
        keep &= np.hypot(cx - 0.45, cy - 0.25) > 0.32                 # pedestal
        keep &= np.hypot(cx + 5.2, (cy - 4.2) / 0.75) > 1.35          # pond
        keep &= np.hypot(cx - 1.05, cy - 0.62) > 0.42                 # S7 low camera
        for sx in (-1.45, 1.45): keep &= np.hypot(cx - (-0.95 + sx), cy - 3.45) > 0.12
        lowc = np.zeros(len(cx), bool)
        for (qx, qy) in LOWCAM:
            dq = np.hypot(cx - qx, cy - qy); keep &= dq > 0.3; lowc |= dq < 0.8   # nothing tall right in front of a low lens
        cx, cy, lowc = cx[keep], cy[keep], lowc[keep]; n = len(cx)
        far = cy > 6.5
        front = (cy < -0.64) & (cy > -2.6) & (np.abs(cx - 0.1) < 1.9)   # short grass where low cameras look at Nico
        hmul = np.where(front | lowc, 0.4, np.where(far, 1.5, 1.0))
        B = Batch()
        k = 6
        bx = np.repeat(cx, k) + r.normal(0, 0.035, n * k) * np.repeat(np.where(far, 2.0, 1.0), k)
        by = np.repeat(cy, k) + r.normal(0, 0.035, n * k) * np.repeat(np.where(far, 2.0, 1.0), k)
        hh = r.uniform(0.07, 0.21, n * k) * np.repeat(hmul, k)
        ww = r.uniform(0.010, 0.016, n * k) * np.repeat(np.where(far, 1.8, 1.0), k)
        ang = r.uniform(0, 2 * np.pi, n * k); lean = r.uniform(0.15, 0.6, n * k) * hh
        bz = height(bx, by) - 0.012
        d = np.stack([np.cos(ang), np.sin(ang), np.zeros_like(ang)], -1); s = np.stack([-np.sin(ang), np.cos(ang), np.zeros_like(ang)], -1)
        base = np.stack([bx, by, bz], -1)
        p0 = base - s * ww[:, None]; p1 = base + s * ww[:, None]
        mid = base + d * (lean * 0.35)[:, None] + np.array([0, 0, 1.0]) * (hh * 0.55)[:, None]
        p2 = mid - s * (ww * 0.7)[:, None]; p3 = mid + s * (ww * 0.7)[:, None]
        p4 = base + d * lean[:, None] + np.array([0, 0, 1.0]) * hh[:, None]
        V = np.stack([p0, p1, p2, p3, p4], 1).reshape(-1, 3)
        F = (np.arange(n * k)[:, None, None] * 5 + np.array([[0, 1, 3], [0, 3, 2], [2, 3, 4]])[None]).reshape(-1, 3)
        ci = r.integers(0, 3, n * k); ti = r.integers(0, 4, n * k); sun = r.uniform(0.85, 1.12, n * k)[:, None]
        root = np.array(roots)[ci] * sun; tip = np.array(tips)[ti] * sun
        Cc = np.stack([root, root, 0.5 * (root + tip), 0.5 * (root + tip), tip], 1).reshape(-1, 3)
        Wv = np.tile(np.array([0, 0, 0.35, 0.35, 1.0], np.float32), n * k) * np.repeat(hh / 0.15, 5)
        up = np.array([0, 0, 1.0])
        sd = np.array([-0.22, 1.0, 0.13]); sd /= np.linalg.norm(sd)      # toward the sun (reel_scene.SUN_DIR): backlit golden blades
        nv = 0.62 * up[None, :] + 0.38 * sd[None, :] - 0.12 * d
        Nn = np.repeat(nv / np.linalg.norm(nv, axis=1, keepdims=True), 5, 0)
        B.add(V, F, np.c_[Cc, np.ones(len(Cc))], Wv, Nn)
        B.make(f'grass_q{L}', m, L, smooth=True)


def flowers(maxlvl):
    """stems + 5-petal heads (octahedra) with a yellow heart; colours from the confetti palette; flower beds from q2"""
    m = add_wind(vcol_mat('flowers', rough=0.55, noise=0.06, emit=0.05), 0.02)
    m.use_backface_culling = False
    pal = [lin(h) for h in ('#F2645A', '#FFD25A', '#F29CC2', '#FBF7EE', '#B58CF0', '#FF9A4A')]
    stem = np.array(lin('#4F7A30'))
    for L in range(1, maxlvl + 1):
        r = np.random.default_rng(200 + L); n = FLOWERS[L]
        xs = r.uniform(-6.5, 7.5, n * 2); ys = r.uniform(-2.5, 5.5, n * 2)
        ok = ~on_path(xs, ys, 0.05) & (np.hypot(xs - 0.45, ys - 0.25) > 0.35) & (np.hypot(xs + 5.2, (ys - 4.2) / 0.75) > 1.35)
        ok &= ~((ys < -0.64) & (ys > -2.6) & (np.abs(xs - 0.1) < 1.9))
        for (qx, qy) in LOWCAM: ok &= np.hypot(xs - qx, ys - qy) > 0.5
        xs, ys = xs[ok][:n], ys[ok][:n]
        if L >= 2:      # flower beds: two flanking the board, one round bed
            bed = [(-0.95 + sx, 2.85, 0.55, 0.25) for sx in (-1.0, 1.0)] + [(3.3, 2.7, 0.6, 0.6), (-3.1, 2.4, 0.5, 0.5)]
            for (bx, by, rx, ry) in {2: bed[:2], 3: bed[2:3], 4: bed[3:]}[L]:
                a = r.uniform(0, 2 * np.pi, 140); rr = np.sqrt(r.uniform(0, 1, 140))
                xs = np.r_[xs, bx + rx * rr * np.cos(a)]; ys = np.r_[ys, by + ry * rr * np.sin(a)]
        B = Batch()
        for x, y in zip(xs, ys):
            hgt = r.uniform(0.10, 0.26); z0 = float(height(x, y)) - 0.01; lx, ly = r.normal(0, 0.03, 2)
            top = (x + lx, y + ly, z0 + hgt)
            v, f = cylv((x, y, z0), top, 0.004, 0.003, 4); B.add(v, f, stem, np.r_[np.zeros(4), np.ones(5) * hgt / 0.15])
            c = pal[r.integers(0, len(pal))]; s = r.uniform(0.022, 0.036)
            for k in range(5):
                a = 2 * np.pi * k / 5 + r.uniform(0, 1)
                pc = (top[0] + 0.6 * s * np.cos(a), top[1] + 0.6 * s * np.sin(a), top[2])
                v, f = blobv(1, pc, (s * 0.55, s * 0.55, s * 0.18)); B.add(v, f, c, np.full(len(v), hgt / 0.15))
            v, f = blobv(1, (top[0], top[1], top[2] + 0.004), (s * 0.35, s * 0.35, s * 0.2)); B.add(v, f, lin('#FFC23A'), np.full(len(v), hgt / 0.15))
            if L >= 2 and r.random() < 0.5:   # a leaf on the stem
                v, f = blobv(1, (x + 0.02, y, z0 + hgt * 0.4), (0.03, 0.012, 0.006)); B.add(v, f, lin('#5E8E36'), np.full(len(v), hgt / 0.3))
        B.make(f'flowers_q{L}', m, L)


def tree_crowns(maxlvl):
    """near trees (same positions as before) + background trees; crowns = 7-12 overlapping icospheres in 3 greens,
    lighter at the top/sun side; trunks with two branches; a few conifers from q2"""
    leaf = add_wind(vcol_mat('leaf', rough=0.8, noise=0.22, nscale=3.5, bump=0.35, bscale=9), 0.018, freq=1.2, use_attr=False, zref=1.0)
    bark = vcol_mat('bark', rough=0.9, noise=0.25, nscale=9, bump=0.5, bscale=25)
    greens = [np.array(lin(h)) for h in ('#3E6E30', '#4E7F3A', '#6E9A3E', '#88AE48')]
    near = [(-3.8, 3.2, 1.25), (3.6, 4.5, 1.4), (6.5, 2.6, 1.1), (-6.2, 6.5, 1.5), (-1.2, 7.5, 1.6), (-1.8, 13, 1.7), (8.5, 10, 1.8), (2.6, 9.5, 1.5),
            (-5.6, -2.4, 1.3), (5.4, -2.0, 1.2)]
    for L in range(1, maxlvl + 1):
        r = np.random.default_rng(300 + L)
        trees = near if L == 1 else []
        n = BGTREES[L]; xs = r.uniform(-38, 38, n * 3); ys = r.uniform(14 if L < 3 else 18, 62, n * 3)
        ok = ~((np.abs(xs) < 4.5) & (ys < 20)); trees = trees + [(x, y, r.uniform(1.3, 2.4)) for x, y in zip(xs[ok][:n], ys[ok][:n])]
        if L == 2: trees += [(-9.5, 5.0, 1.5), (10.5, 4.0, 1.6), (-12.0, 9.0, 1.9), (12.5, 8.5, 1.7)]
        CB, TB = Batch(), Batch()
        for ti, (x, y, s) in enumerate(trees):
            z0 = float(height(x, y)) - 0.03; seed = int(abs(x * 131 + y * 71))
            conifer = L >= 2 and ti % 4 == 3
            v, f = cylv((x, y, z0), (x, y, z0 + (1.2 if conifer else 1.55) * s), 0.13 * s, 0.07 * s, 9)
            TB.add(v, f, lin('#6A4A3A'))
            if not conifer:
                for bsx in (-1, 1):
                    v, f = cylv((x, y, z0 + 1.0 * s), (x + bsx * 0.42 * s, y + 0.1 * s, z0 + 1.65 * s), 0.05 * s, 0.025 * s, 6); TB.add(v, f, lin('#5E4032'))
            if conifer:
                for k in range(4):
                    zc = z0 + (0.7 + 0.55 * k) * s; rr = (0.95 - 0.2 * k) * s
                    v, f = cylv((x, y, zc), (x, y, zc + 0.85 * s), rr, 0.02, 12)
                    CB.add(v, f, greens[0] * (0.85 + 0.1 * k))
                continue
            rr_ = np.random.default_rng(seed)
            nc = 7 if L > 1 else 10
            sub = 2
            v, f = blobv(sub, (x, y, z0 + 2.1 * s), (1.0 * s, 1.0 * s, 0.9 * s), 0.08, seed)
            CB.add(v, f, greens[1])
            for k in range(nc):
                a = rr_.uniform(0, 2 * np.pi); el = rr_.uniform(-0.2, 0.9)
                cc = (x + 0.85 * s * np.cos(a) * np.cos(el), y + 0.85 * s * np.sin(a) * np.cos(el), z0 + 2.1 * s + 0.75 * s * np.sin(el))
                rad = rr_.uniform(0.42, 0.65) * s
                gi = min(3, int((el + 0.2) / 1.1 * 3 + (0.6 if np.sin(a) > 0.3 else 0)))
                v, f = blobv(sub, cc, (rad, rad, rad * 0.88), 0.1, seed + k); CB.add(v, f, greens[gi] * rr_.uniform(0.9, 1.08))
        CB.make(f'crowns_q{L}', leaf, L); TB.make(f'trunks_q{L}', bark, L)


def bushes(maxlvl):
    m = add_wind(vcol_mat('bush', rough=0.85, noise=0.25, nscale=5, bump=0.3, bscale=14), 0.012, freq=1.4, use_attr=False, zref=0.0)
    g = [np.array(lin(h)) for h in ('#4A7A34', '#5A8A3C', '#78A448')]
    base = [(-2.6, 1.5, 0.45), (2.4, 1.7, 0.5), (4.6, 1.2, 0.35), (-5.0, 2.0, 0.6), (-1.2, -1.4, 0.25), (-0.9, 2.4, 0.4), (2.0, 3.0, 0.35)]
    extra = {2: [(-7.0, 1.4, 0.5), (7.0, 1.6, 0.45), (5.2, 3.6, 0.4), (-4.4, 5.0, 0.5), (1.2, 5.4, 0.45)],
             3: [(-8.4, 3.0, 0.55), (8.6, 3.4, 0.5), (-2.4, 5.6, 0.4), (3.9, -1.6, 0.35), (-3.6, -1.5, 0.35)], 4: [(6.0, 5.6, 0.5), (-6.8, 4.0, 0.45)]}
    for L in range(1, maxlvl + 1):
        B = Batch(); r = np.random.default_rng(400 + L)
        for (x, y, s) in (base if L == 1 else extra.get(L, [])):
            z0 = float(height(x, y))
            for k in range(5):
                dx, dy = r.normal(0, 0.45 * s, 2); rad = r.uniform(0.55, 0.85) * s
                v, f = blobv(2, (x + dx, y + dy * 0.6, z0 + rad * 0.55), (rad * 1.2, rad, rad * 0.85), 0.12, k + L * 10)
                B.add(v, f, g[k % 3] * r.uniform(0.9, 1.1))
            if L >= 2:
                for k in range(8):
                    a = r.uniform(0, 2 * np.pi)
                    v, f = blobv(1, (x + 0.9 * s * np.cos(a), y + 0.6 * s * np.sin(a), z0 + r.uniform(0.3, 0.8) * s), (0.03, 0.03, 0.03))
                    B.add(v, f, lin('#F7B6C9') if k % 2 else lin('#FFF3D6'))
        B.make(f'bushes_q{L}', m, L)


def rocks(maxlvl):
    m = vcol_mat('rock', rough=0.8, noise=0.25, nscale=12, bump=0.6, bscale=30)
    for L in range(1, maxlvl + 1):
        B = Batch(); r = np.random.default_rng(500 + L); n = ROCKS[L]
        xs = r.uniform(-8, 9, n * 3); ys = r.uniform(-2.8, 8, n * 3)
        ok = ~on_path(xs, ys, 0.15) & (np.hypot(xs - 0.45, ys - 0.25) > 0.6) & ~((ys < -0.64) & (ys > -2.6) & (np.abs(xs - 0.1) < 1.9))
        for x, y in zip(xs[ok][:n], ys[ok][:n]):
            s = r.uniform(0.06, 0.22); z0 = float(height(x, y))
            v, f = blobv(2, (x, y, z0 + 0.15 * s), (s * r.uniform(1, 1.6), s, s * 0.6), 0.25, int(x * 100))
            g = r.uniform(0.75, 0.95); B.add(v, f, np.array(lin('#B9AE9C')) * g)
        if L == 2:      # path border stones
            for side in (-1, 1):
                for x in np.arange(-9, 9.5, 0.2):
                    y = side * (0.66 + r.normal(0, 0.015)); s = r.uniform(0.05, 0.075)
                    v, f = blobv(1, (x + r.normal(0, 0.02), y, float(height(x, y)) + 0.005), (s * 1.3, s * 0.8, s * 0.45), 0.2, int(x * 50 + side))
                    B.add(v, f, np.array(lin('#CFC2AE')) * r.uniform(0.8, 1.0))
        if L == 3:      # cobbles on the path (flat), away from Nico's feet line is not needed: they are flush with the ground
            nx_ = 4200
            xs = r.uniform(-9, 9, nx_); ys = r.uniform(-0.58, 0.58, nx_)
            for x, y in zip(xs, ys):
                s = r.uniform(0.022, 0.04)
                v, f = blobv(1, (x, y, float(height(x, y)) - 0.002), (s, s * r.uniform(0.7, 1.0), 0.005), 0.15, int(abs(x * 300 + y * 7)))
                B.add(v, f, np.array(lin('#EDC79A')) * r.uniform(0.9, 1.06))
        B.make(f'rocks_q{L}', m, L)


def furniture(maxlvl, M_wood, M_iron):
    """bench + lamp (q1), extra lamps/bench, fence and bunting (q2), pond with lily pads (q3)"""
    BL = {L: (Batch(), Batch()) for L in range(1, maxlvl + 1)}

    def bench(BX, BY, L):
        w, ir = BL[L]
        for k in range(3): w.add(*boxv((BX, BY - 0.12 + 0.1 * k, 0.45), (1.5, 0.08, 0.035)), lin('#B0703C'))
        for k in range(2): w.add(*boxv((BX, BY + 0.2, 0.62 + 0.13 * k), (1.5, 0.035, 0.08)), lin('#A9683A'))
        for sx in (-0.65, 0.65):
            ir.add(*cylv((BX + sx, BY - 0.15, 0), (BX + sx, BY - 0.15, 0.45), 0.025, 0.025, 8), lin('#3F4660'))
            ir.add(*cylv((BX + sx, BY + 0.2, 0), (BX + sx, BY + 0.2, 0.85), 0.025, 0.025, 8), lin('#3F4660'))

    lamps = []

    def lamp(LX, LY, L):
        w, ir = BL[L]; z0 = float(height(LX, LY))
        ir.add(*cylv((LX, LY, z0), (LX, LY, z0 + 2.6), 0.045, 0.035, 10), lin('#3F4660'))
        ir.add(*cylv((LX, LY, z0), (LX, LY, z0 + 0.25), 0.08, 0.06, 10), lin('#3F4660'))
        ir.add(*cylv((LX, LY, z0 + 2.78), (LX, LY, z0 + 2.92), 0.2, 0.02, 12), lin('#3F4660'))
        lamps.append((LX, LY, z0 + 2.68, L))

    bench(2.2, 1.6, 1); lamp(-2.0, 1.1, 1)
    if maxlvl >= 2:
        bench(-4.0, 1.05, 2); lamp(-6.2, 0.95, 2); lamp(4.9, 0.95, 2)
        w, ir = BL[2]
        for x in np.arange(-9.5, 9.6, 0.42):                       # picket fence behind the park
            y = 6.3; z0 = float(height(x, y))
            w.add(*boxv((x, y, z0 + 0.32), (0.07, 0.04, 0.64)), lin('#F3E6CF'))
            w.add(*boxv((x, y, z0 + 0.67), (0.05, 0.04, 0.06)), lin('#F3E6CF'))
        for zz in (0.22, 0.48):
            for x in np.arange(-9.5, 9.5, 2.0):
                z0 = float(height(x + 1, 6.33))
                w.add(*boxv((x + 1.0, 6.33, z0 + zz), (2.0, 0.03, 0.07)), lin('#E9D8BC'))
    for L, (w, ir) in BL.items():
        w.make(f'wood_q{L}', M_wood, L); ir.make(f'iron_q{L}', M_iron, L)
    M_bulb = mat('lampbulb', lin('#FFE3A8'), 0.3, emit=3.0)
    for (x, y, z, L) in lamps:
        B = Batch(); B.add(*blobv(2, (x, y, z), (0.13, 0.13, 0.16)), (1, 1, 1)); B.make('bulb', M_bulb, L, shadow=False)
    if maxlvl >= 2:     # bunting: lamp -> left board pole, right board pole -> tree
        mb = add_wind(vcol_mat('bunting', rough=0.6, noise=0.0, emit=0.08), 0.05, freq=2.6)
        mb.use_backface_culling = False
        cols = [lin(h) for h in ('#F2645A', '#FFD25A', '#2A9D8F', '#FBF7EE', '#7FB2F0', '#F29CC2')]
        B = Batch(); S = Batch()
        for (a, b) in (((-2.0, 1.1, 2.45), (-2.4, 3.45, 2.42)), ((0.5, 3.45, 2.42), (3.3, 4.3, 2.6))):
            a = np.array(a); b = np.array(b); n = 12
            pts = [a + (b - a) * t - np.array([0, 0, 0.35 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, n + 1)]
            for i in range(n):
                p, q = pts[i], pts[i + 1]
                S.add(*cylv(p, q, 0.006, 0.006, 4), lin('#3A3030'))
                mid = (p + q) / 2 - np.array([0, 0, 0.22])
                B.add(np.array([p + (q - p) * 0.1, p + (q - p) * 0.9, mid]), np.array([[0, 1, 2]]), cols[i % len(cols)], np.array([0.1, 0.1, 1.0]))
        B.make('bunting', mb, 2); S.make('bunting_string', M_iron, 2)
    if maxlvl >= 3:     # pond with stone rim and lily pads
        cx, cy = -5.2, 4.2; z = float(np.min(height(cx + np.cos(np.linspace(0, 6.28, 24)) * 1.2, cy + np.sin(np.linspace(0, 6.28, 24)) * 0.9))) + 0.012
        mw = mat('water', lin('#5FA8B8'), 0.05, spec=0.8); bsw = mw.node_tree.nodes['Principled BSDF']
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='TRIFAN', location=(cx, cy, z)); o = bpy.context.object; o.name = 'pond'
        o.scale = (1.25, 0.95, 1); o.data.materials.append(mw); tag(o, 3)
        B = Batch(); r = np.random.default_rng(77)
        for a in np.linspace(0, 2 * np.pi, 34, endpoint=False):
            x, y = cx + 1.27 * np.cos(a), cy + 0.97 * np.sin(a); s = r.uniform(0.09, 0.14)
            B.add(*blobv(1, (x, y, float(height(x, y)) + 0.02), (s * 1.4, s, s * 0.6), 0.2, int(a * 100)), np.array(lin('#C9BDA8')) * r.uniform(0.8, 1))
        for k in range(7):
            a = r.uniform(0, 6.28); rr = r.uniform(0.2, 0.8)
            B.add(*blobv(1, (cx + rr * np.cos(a), cy + 0.7 * rr * np.sin(a), z + 0.005), (0.11, 0.11, 0.006)), lin('#5E9A3E'))
            if k % 3 == 0: B.add(*blobv(1, (cx + rr * np.cos(a), cy + 0.7 * rr * np.sin(a), z + 0.03), (0.03, 0.03, 0.025)), lin('#F7B6C9'))
        B.make('pond_rim', vcol_mat('pondrim', rough=0.8, noise=0.2, nscale=10, bump=0.4), 3)


def far_layers(maxlvl):
    """mountains (4 ridges, emissive, no shadow), near hills with tree blobs (q2, q3), haze cards, 3D clouds"""
    def ridge(y, zbase, amp, col, seed, w=260, emit=1.0, L=1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=260, y_subdivisions=2, size=1); o = bpy.context.object
        co = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        x = co[:, 0] * w; t = co[:, 1] + 0.5; h = np.zeros_like(x)
        for k, (fq, a) in enumerate(((0.03, 1.0), (0.08, 0.45), (0.21, 0.18), (0.55, 0.05))):
            h += a * np.abs(np.sin(x * fq + seed * 3 + k * 1.7)) ** 0.9
        co = np.stack([x, np.full_like(x, y), zbase + amp * (0.25 + 0.55 * h) * t], -1)
        o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
        m = mat('ridge%d' % seed, col, 1.0, emit); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[c * 0.25 for c in col], 1)
        o.name = f'ridge{seed}'; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.visible_shadow = False; return tag(o, L)
    ridge(120, -2, 14, lin('#9FAF8A'), 1, emit=0.85); ridge(170, -2, 24, lin('#B9BE98'), 2, emit=0.95)
    ridge(240, -2, 34, lin('#DCC7A2'), 3, emit=1.03); ridge(330, -2, 44, lin('#F2CFA8'), 4, emit=1.10)
    if maxlvl >= 2:     # rolling hill with tree blobs in front of the mountains
        for (L, y, amp, col, tcol, seed) in ((2, 75, 7, '#7E9A4E', '#5E7E3E', 11), (3, 95, 10, '#90A65E', '#728C4C', 12)):
            if L > maxlvl: continue
            o = ridge(y, -1, amp, lin(col), seed, w=300, emit=0.55, L=L)
            B = Batch(); r = np.random.default_rng(seed)
            for x in r.uniform(-140, 140, 120 if L == 2 else 90):
                hz = 0.0
                for k, (fq, a) in enumerate(((0.03, 1.0), (0.08, 0.45), (0.21, 0.18), (0.55, 0.05))):
                    hz += a * abs(math.sin(x * fq + seed * 3 + k * 1.7)) ** 0.9
                zt = -1 + amp * (0.25 + 0.55 * hz); s = r.uniform(1.2, 2.4)
                B.add(*blobv(1, (x, y - 1.5, zt + s * 0.4), (s, s * 0.8, s * 1.1)), np.array(lin(tcol)) * r.uniform(0.85, 1.1))
            mt = vcol_mat(f'hilltrees{L}', rough=1.0, noise=0.1, emit=0.35); B.make(f'hilltrees_q{L}', mt, L, shadow=False)
    HAZE = lin('#F7C99A')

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
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        o.name = f'haze{int(y)}'; o.data.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False
        return tag(o, 1)
    haze_card(100, -2, 6, 0.5); haze_card(150, -2, 12, 0.6); haze_card(210, -2, 20, 0.65); haze_card(300, -2, 28, 0.7)
    haze_card(60, -2, 2.5, 0.45); haze_card(28, -2, 1.2, 0.30)
    if maxlvl >= 2: haze_card(85, -1, 4.0, 0.35)
    # clouds: clusters of flattened spheres, warm top, lilac bottom (vertex colour by height), emissive enough to read
    mc = vcol_mat('cloud', rough=1.0, noise=0.05, emit=0.9)
    for L in range(1, maxlvl + 1):
        B = Batch(); r = np.random.default_rng(600 + L)
        for c in range(CLOUDS[L]):
            if c % 2:   # odd clouds overhead (seen when the camera whips up to the sun in S7)
                cx_, cy_, cz_ = r.uniform(-50, 40), r.uniform(15, 70), r.uniform(45, 75); s = r.uniform(5, 9)
            else:
                cx_, cy_, cz_ = r.uniform(-170, 170), r.uniform(110, 260), r.uniform(26, 62); s = r.uniform(7, 14)
            for k in range(9):
                p = (cx_ + r.normal(0, 1.4 * s), cy_ + r.normal(0, 0.4 * s), cz_ + abs(r.normal(0, 0.35 * s)))
                rad = s * r.uniform(0.55, 1.0)
                v, f = blobv(2, p, (rad * 1.3, rad * 0.8, rad * 0.7), 0.06, c * 20 + k)
                t = np.clip((v[:, 2] - (cz_ - 0.3 * s)) / (1.6 * s), 0, 1)[:, None]
                col = (1 - t) * np.array(lin('#E6C9D6')) + t * np.array(lin('#FFF1DE'))
                B.add(v, f, np.c_[col, np.ones(len(v))])
        B.make(f'clouds_q{L}', mc, L, shadow=False)


def birds_mesh(maxlvl):
    """small dark V shapes far away, flapping (vertex update per frame); levels by count"""
    n = sum(BIRDS.get(L, 0) for L in range(1, maxlvl + 1))
    if not n: return None
    me = bpy.data.meshes.new('birds'); me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2) for i in range(n)] + [(4 * i, 4 * i + 2, 4 * i + 3) for i in range(n)])
    o = bpy.data.objects.new('birds', me); sc.collection.objects.link(o)
    m = mat('bird', lin('#4A3A44'), 0.8); m.use_backface_culling = False; me.materials.append(m); o.visible_shadow = False
    r = np.random.default_rng(9)
    BIRD = dict(o=o, n=n, c=np.stack([r.uniform(-25, 25, n), r.uniform(40, 80, n), r.uniform(10, 20, n)], -1), ph=r.uniform(0, 6.28, n),
                v=r.uniform(1.5, 3.0, n), lvl=np.concatenate([np.full(BIRDS.get(L, 0), L) for L in range(1, maxlvl + 1)]))
    return tag(o, 2), BIRD


POLL = {}


def pollen_mesh(maxlvl):
    n = sum(POLLEN.get(L, 0) for L in range(1, maxlvl + 1))
    if not n: return None
    me = bpy.data.meshes.new('pollen')
    me.from_pydata(np.zeros((n * 4, 3)).tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); me.update()
    o = bpy.data.objects.new('pollen', me); sc.collection.objects.link(o)
    m = mat('pollen', lin('#FFD98A'), 0.5, emit=0.9); m.use_backface_culling = False; me.materials.append(m); o.visible_shadow = False
    r = np.random.default_rng(13)
    POLL.update(o=o, n=n, p0=np.stack([r.uniform(-3.5, 4.0, n), r.uniform(-2.0, 4.0, n), r.uniform(0.05, 2.6, n)], -1), ph=r.uniform(0, 6.28, (n, 3)),
                s=r.uniform(0.003, 0.006, n), lvl=np.concatenate([np.full(POLLEN.get(L, 0), L) for L in range(1, maxlvl + 1)]))
    return tag(o, 2)


BIRD = {}
LEVEL = [4]


def animate(t, cam_pos=None):
    """per-frame world motion: wind uniforms (EEVEE only), birds flapping across, pollen drifting"""
    if ENGINE == 'EEVEE':
        for T in WIND: T.outputs[0].default_value = t
    L = LEVEL[0]
    if BIRD:
        b = BIRD; n = b['n']; on = b['lvl'] <= L
        c = b['c'] + np.stack([b['v'] * t, np.zeros(n), 0.3 * np.sin(t * 0.8 + b['ph'])], -1)
        fl = np.sin(t * 9 + b['ph']) * 0.5; s = 0.45
        V = np.stack([c, c + np.stack([-s * np.ones(n), np.zeros(n), s * fl], -1), c + np.stack([np.zeros(n), 0.2 * s * np.ones(n), np.zeros(n)], -1),
                      c + np.stack([s * np.ones(n), np.zeros(n), s * fl], -1)], 1)
        V[~on] = (0, 0, -60)
        b['o'].data.vertices.foreach_set('co', V.astype(np.float32).ravel()); b['o'].data.update()
    if POLL:
        p = POLL; n = p['n']; on = p['lvl'] <= L
        P = p['p0'] + np.stack([0.18 * t + 0.12 * np.sin(0.7 * t + p['ph'][:, 0]), 0.10 * np.sin(0.5 * t + p['ph'][:, 1]),
                                0.08 * np.sin(0.9 * t + p['ph'][:, 2]) + 0.03 * t], -1)
        P[:, 0] = (P[:, 0] + 3.5) % 7.5 - 3.5
        a = p['s'][:, None]
        if cam_pos is not None:   # camera-facing quads
            d = np.asarray(cam_pos) - P; d /= np.linalg.norm(d, axis=1, keepdims=True)
            u = np.cross(d, [0, 0, 1.0]); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6); v = np.cross(u, d)
        else:
            u = np.tile([1.0, 0, 0], (n, 1)); v = np.tile([0, 0, 1.0], (n, 1))
        V = np.stack([P - u * a - v * a, P + u * a - v * a, P + u * a + v * a, P - u * a + v * a], 1)
        V[~on] = (0, 0, -60)
        p['o'].data.vertices.foreach_set('co', V.astype(np.float32).ravel()); p['o'].data.update()


def lights(sun_dir):
    """warm low sun (soft long shadows), cool sky fill, warm bounce from the camera side, all suns (cheap in EEVEE)"""
    bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.name = 'sun'
    sun.data.energy = 5.2; sun.data.color = lin('#FFA25C'); sun.data.angle = math.radians(2.5)
    sun.rotation_euler = sun_dir.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='SUN'); fill = bpy.context.object; fill.name = 'skyfill'
    fill.data.energy = 1.0; fill.data.color = lin('#AFC3EC'); fill.data.angle = math.radians(60)
    fill.rotation_euler = Vector((0.3, -0.5, 1.0)).normalized().to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='SUN'); bounce = bpy.context.object; bounce.name = 'bounce'
    bounce.data.energy = 0.55; bounce.data.color = lin('#FFD7B0'); bounce.data.angle = math.radians(30)
    bounce.rotation_euler = Vector((0.35, -1.0, 0.35)).normalized().to_track_quat('Z', 'Y').to_euler()
    try: bounce.data.use_shadow = False; fill.data.use_shadow = False
    except AttributeError: pass
    LVL_LIGHTS.update(sun=sun, fill=fill, bounce=bounce)
    return sun


def build(maxlvl, M_ground, M_wood, M_iron, sun_dir, engine):
    global ENGINE
    ENGINE = engine
    ground(M_ground)
    M_far = mat('farfield', lin('#86A24A'), 1.0, noise=0.15, scale=0.2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 120, 0.3)); gf = bpy.context.object; gf.name = 'farfield'; gf.scale = (420, 170, 1); gf.data.materials.append(M_far); tag(gf, 1)
    grass(maxlvl); flowers(maxlvl); tree_crowns(maxlvl); bushes(maxlvl); rocks(maxlvl); furniture(maxlvl, M_wood, M_iron); far_layers(maxlvl)
    if maxlvl >= 2:
        r = birds_mesh(maxlvl)
        if r: BIRD.update(r[1])
        pollen_mesh(maxlvl)
    return lights(sun_dir)


def set_level(L, vol_box=None):
    """show objects up to level L and set the EEVEE / light quality of L"""
    LEVEL[0] = L; P = LEVELS[L]
    for o, lv in OBJS: o.hide_render = lv > L
    sun = LVL_LIGHTS.get('sun')
    if sun:
        try:
            sun.data.shadow_maximum_resolution = P['shadow_res']; sun.data.use_shadow_jitter = P['jitter']
            sun.data.shadow_filter_radius = 1.0 if P['jitter'] else 3.0
        except AttributeError: pass
    if ENGINE == 'EEVEE':
        e = sc.eevee
        e.taa_render_samples = P['taa']; e.use_shadows = True; e.shadow_ray_count = P['rays']; e.shadow_step_count = P['steps']
        try: e.shadow_resolution_scale = P['shadow_scale']
        except AttributeError: pass
        e.use_fast_gi = P['ao']
        try:
            e.fast_gi_method = 'GLOBAL_ILLUMINATION' if P['ao'] else 'AMBIENT_OCCLUSION_ONLY'
            e.fast_gi_distance = 2.0; e.fast_gi_resolution = '2' if L >= 4 else '4'; e.fast_gi_step_count = 8 if L >= 3 else 4
        except (AttributeError, TypeError): pass
        e.use_raytracing = P['rt']
        if P['rt']:
            try: e.ray_tracing_method = 'SCREEN'; e.ray_tracing_options.resolution_scale = '2'
            except (AttributeError, TypeError): pass
        if vol_box is not None:
            vol_box.hide_render = not P['vol']
            e.volumetric_tile_size = '8'; e.volumetric_samples = 32; e.use_volumetric_shadows = P['vol']; e.volumetric_end = 40
    return P


def ground_check(extra=()):
    """objects whose lowest vertex floats > 4 cm above, or whose top is under, the terrain at their footprint"""
    bad = []
    for o, lv in OBJS:
        if o.type != 'MESH' or o.name.startswith(('ridge', 'haze', 'clouds', 'hilltrees', 'birds', 'pollen', 'farfield', 'ground', 'bunting', 'bulb', 'pond')): continue
        co = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        if not len(co): continue
        mw = np.array(o.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]
        if co[:, 0].mean() < -100 or co[:, 0].mean() > 300: continue   # episode sets far from the park (hallway, farm, road): own floor
        top = co[:, 2].max(); h = height(co[:, 0], co[:, 1])
        under = (co[:, 2] < h - 0.25).mean()
        if top < float(np.max(h)) - 0.01 or under > 0.02: bad.append(f'{o.name}: {under * 100:.1f}% vertici > 25 cm sotto il terreno')
    return bad
