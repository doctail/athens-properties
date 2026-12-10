"""NICO: an original, niche-neutral flat-vector character, drawn as SVG from a pose dict.

Technique (kept from studio/test-blender, design is new): big round white head, one thick dark ink line,
2-tone flat shading (one shadow per shape, lower right, light from upper left), colour accessories readable at 100 px.
Design: short slate hair with ONE tall sprout curl on the crown, teal zip jacket with collar, coral scarf whose
long tail flutters (signature + secondary motion), slate trousers, chunky white sneakers with a coral stripe.
No era, no job, no brand: usable in any niche.

Palette (5): INK #2A1D17 · WHITE #FBF7EE · TEAL #2A9D8F · CORAL #F2645A · SLATE #3F4660
Shadow tones are the same hues darker (not new colours).

Coordinates: SVG units, y down, feet on y = 0 at x = 0; the group is placed by svg().
pose keys: view ('front'|'q34'|'side', side and q34 face right), expr, legs/arms angles, lean, head_tilt,
scarf (tail swing, -1..1), squash, jump, ground (auto-ground on the lowest sole).
"""
import math

INK = '#2A1D17'
WHITE, WHITE_SH = '#FBF7EE', '#D8CFD3'
TEAL, TEAL_SH = '#2A9D8F', '#1D7067'
CORAL, CORAL_SH = '#F2645A', '#C2423B'
SLATE, SLATE_SH = '#3F4660', '#2B3045'
MUST, MUST_SH = TEAL, TEAL_SH          # jacket (kept names for the limb code)
DEN, DEN_SH = SLATE, SLATE_SH          # trousers
AUB, AUB_SH = CORAL, CORAL_SH          # accent
HAIR, HAIR_SH = SLATE, SLATE_SH
MOUTH = CORAL
CHAR = ['nico']
LW = 9                       # the one ink width
HEAD_R = 128
L1, L2 = 68, 66              # thigh, shin
A1, A2 = 60, 56              # upper arm, forearm
LEG_W, ARM_W = 46, 40


def f(v): return f'{v:.1f}'


def circ(cx, cy, r):
    k = 0.5523 * r
    return (f'M{f(cx - r)},{f(cy)} C{f(cx - r)},{f(cy - k)} {f(cx - k)},{f(cy - r)} {f(cx)},{f(cy - r)} '
            f'C{f(cx + k)},{f(cy - r)} {f(cx + r)},{f(cy - k)} {f(cx + r)},{f(cy)} '
            f'C{f(cx + r)},{f(cy + k)} {f(cx + k)},{f(cy + r)} {f(cx)},{f(cy + r)} '
            f'C{f(cx - k)},{f(cy + r)} {f(cx - r)},{f(cy + k)} {f(cx - r)},{f(cy)} Z')


class Ctx:
    n = 0

    def uid(self):
        Ctx.n += 1
        return f'u{Ctx.n}'


C = Ctx()
LAST = {}


def shape(d, fill, sh, off=(-16, -12), line=True, lw=LW):
    """flat fill + ONE flat shadow cut to the outline (shape minus itself shifted toward the light) + ink line"""
    u = C.uid()
    out = f'<clipPath id="{u}"><path d="{d}"/></clipPath><g clip-path="url(#{u})"><path d="{d}" fill="{sh}"/>'
    out += f'<path d="{d}" fill="{fill}" transform="translate({off[0]} {off[1]})"/></g>'
    if line:
        out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{lw}" stroke-linejoin="round"/>'
    return out


def tube(pts, fill, sh, w):
    """limb: ink stroke, shadow stroke, lit stroke shifted toward the light (crescent shadow inside the tube)"""
    d = 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in pts)
    o = -w * 0.16
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 2 * LW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{sh}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w * 0.62}" stroke-linecap="round" stroke-linejoin="round" transform="translate({f(o)} {f(o)})"/>')


def rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


# ------------------------------------------------------------------ head
def hair(cx, cy, r, view):
    if CHAR[0] == 'juno': return hair_juno(cx, cy, r, view)
    if CHAR[0] in HATS: return hair_cast(cx, cy, r, view)
    """short slate hair cap swept to the right in 3 soft waves + ONE tall sprout curl on the crown (the silhouette hook)"""
    if view == 'front':
        a0, a1, sx, sprx = 200, 340, 0.0, 0.08
    elif view == 'q34':
        a0, a1, sx, sprx = 188, 334, -0.08, 0.02
    else:
        a0, a1, sx, sprx = 168, 330, -0.10, -0.10
    ox = cx + r * sx
    n = 3
    pts = [(ox + 1.02 * r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + 1.03 * r * math.sin(math.radians(a0 + (a1 - a0) * i / n)) + 0.02 * r) for i in range(n + 1)]
    d = f'M{f(pts[0][0])},{f(pts[0][1])}'
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = mx - ox, my - cy; L = math.hypot(nx, ny); nx, ny = nx / L, ny / L
        b = 0.13 * r
        d += f' Q{f(mx + nx * b * 2)},{f(my + ny * b * 2)} {f(x1)},{f(y1)}'
    # fringe edge: choppy spikes from the right temple back to the left (reads as hair, not a cap)
    yb = cy - 0.42 * r
    if view == 'side':
        xs = [cx + 0.62 * r, cx + 0.42 * r, cx + 0.22 * r, cx + 0.02 * r]
        d += f' L{f(xs[0])},{f(yb - 0.04 * r)}'
        for j in range(len(xs) - 1):
            d += f' L{f((xs[j] + xs[j + 1]) / 2 + 0.03 * r)},{f(yb + 0.20 * r)} L{f(xs[j + 1])},{f(yb + 0.02 * r)}'
        d += f' C{f(cx - 0.25 * r)},{f(cy - 0.05 * r)} {f(pts[0][0] + 0.12 * r)},{f(pts[0][1] - 0.02 * r)} {f(pts[0][0])},{f(pts[0][1])} Z'
    else:
        x_r, x_l = pts[-1][0] - 0.06 * r, pts[0][0] + 0.06 * r
        k = 5
        xs = [x_r + (x_l - x_r) * j / k for j in range(k + 1)]
        deep = (0.16, 0.24, 0.20, 0.26, 0.15)
        d += f' L{f(xs[0])},{f(yb + 0.02 * r)}'
        for j in range(k):
            d += f' L{f((xs[j] + xs[j + 1]) / 2 - 0.03 * r)},{f(yb + deep[j] * r)} L{f(xs[j + 1])},{f(yb + 0.01 * r - 0.04 * r * (j == 2))}'
        d += ' Z'
    out = shape(d, HAIR, HAIR_SH, off=(-12, -12))
    # sprout: a tall teardrop curl rising from the crown, tip curling right
    bx, by = cx + sprx * r, cy - 0.98 * r
    sp = (f'M{f(bx - 0.10 * r)},{f(by + 0.06 * r)} C{f(bx - 0.20 * r)},{f(by - 0.30 * r)} {f(bx + 0.05 * r)},{f(by - 0.52 * r)} {f(bx + 0.26 * r)},{f(by - 0.46 * r)} '
          f'C{f(bx + 0.36 * r)},{f(by - 0.42 * r)} {f(bx + 0.30 * r)},{f(by - 0.30 * r)} {f(bx + 0.20 * r)},{f(by - 0.32 * r)} '
          f'C{f(bx + 0.06 * r)},{f(by - 0.30 * r)} {f(bx + 0.06 * r)},{f(by - 0.10 * r)} {f(bx + 0.10 * r)},{f(by + 0.06 * r)} Z')
    return shape(sp, HAIR, HAIR_SH, off=(-6, -6)) + out


def face(cx, cy, r, view, expr, look=(0, 0), blink=0.0):
    """eyes, brows, mouth; positions per view; expr names in EXPRS"""
    lx, ly = look
    if view == 'front':
        eyes = [(-0.33, 1.0), (0.33, 1.0)]; mx = 0.0
    elif view == 'q34':
        eyes = [(-0.05, 0.85), (0.50, 0.72)]; mx = 0.30
    else:
        eyes = [(0.52, 0.70)]; mx = 0.60
    ey = cy + 0.10 * r + ly
    out = []
    E = expr
    for i, (ex_, sxw) in enumerate(eyes):
        ex = cx + ex_ * r + lx
        rw, rh = 0.085 * r * sxw, 0.135 * r
        closed = E in ('freezing',) or blink >= 0.99
        if closed:
            # tight shut: > < marks
            sgn = 1 if i == 0 else -1
            if len(eyes) == 1: sgn = -1
            out.append(f'<path d="M{f(ex - 0.10 * r * sgn)},{f(ey - 0.08 * r)} L{f(ex + 0.06 * r * sgn)},{f(ey)} L{f(ex - 0.10 * r * sgn)},{f(ey + 0.08 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')
        elif E == 'disgusted':
            out.append(f'<path d="M{f(ex - 0.10 * r)},{f(ey + 0.01 * r)} Q{f(ex)},{f(ey - 0.07 * r)} {f(ex + 0.10 * r)},{f(ey + 0.01 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        elif E == 'confident':
            out.append(f'<ellipse cx="{f(ex)}" cy="{f(ey)}" rx="{f(rw)}" ry="{f(rh)}" fill="{INK}"/>')
            # heavy upper lid: half-closed smug
            out.append(f'<path d="M{f(ex - rw * 1.5)},{f(ey - 0.02 * r)} L{f(ex + rw * 1.5)},{f(ey - 0.02 * r)} L{f(ex + rw * 1.5)},{f(ey - rh * 1.4)} L{f(ex - rw * 1.5)},{f(ey - rh * 1.4)} Z" fill="{WHITE}"/>')
            out.append(f'<path d="M{f(ex - rw * 1.3)},{f(ey - 0.02 * r)} L{f(ex + rw * 1.3)},{f(ey - 0.02 * r)}" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        else:
            k = 1.0 - blink
            sc = 1.25 if E in ('scared', 'surprised') else 1.0
            if E in ('scared', 'surprised'):  # white eye with small pupil = terror
                out.append(f'<ellipse cx="{f(ex)}" cy="{f(ey)}" rx="{f(rw * 1.9)}" ry="{f(rh * 1.25 * k)}" fill="#FFFFFF" stroke="{INK}" stroke-width="{LW - 2}"/>')
                out.append(f'<circle cx="{f(ex + 0.02 * r)}" cy="{f(ey)}" r="{f(0.045 * r)}" fill="{INK}"/>')
            else:
                out.append(f'<ellipse cx="{f(ex)}" cy="{f(ey)}" rx="{f(rw * sc)}" ry="{f(rh * sc * max(k, 0.08))}" fill="{INK}"/>')
                if k > 0.5:
                    out.append(f'<circle cx="{f(ex - rw * 0.35)}" cy="{f(ey - rh * 0.45)}" r="{f(0.032 * r)}" fill="#FFFFFF"/>')
        # brows
        by = ey - 0.27 * r
        bw = 0.12 * r * sxw
        if E in ('worried', 'freezing', 'sad'):
            tilt = 0.07 * r * (1 if (i == 0 and len(eyes) > 1) else -1)
            out.append(f'<path d="M{f(ex - bw)},{f(by)} L{f(ex + bw)},{f(by - tilt)}" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        elif E == 'angry':
            tilt = 0.09 * r * (-1 if (i == 0 and len(eyes) > 1) else 1)
            out.append(f'<path d="M{f(ex - bw)},{f(by + 0.02 * r - tilt)} L{f(ex + bw)},{f(by + 0.02 * r + tilt)}" stroke="{INK}" stroke-width="{LW + 2}" stroke-linecap="round"/>')
        elif E in ('scared', 'surprised'):
            out.append(f'<path d="M{f(ex - bw)},{f(by - 0.06 * r)} Q{f(ex)},{f(by - 0.13 * r)} {f(ex + bw)},{f(by - 0.06 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        elif E == 'confident':
            up = 0.08 * r if i == len(eyes) - 1 else 0.0
            out.append(f'<path d="M{f(ex - bw)},{f(by - up)} Q{f(ex)},{f(by - 0.05 * r - up)} {f(ex + bw)},{f(by - up + 0.02 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        elif E == 'disgusted':
            tilt = 0.06 * r * (-1 if (i == 0 and len(eyes) > 1) else 1)
            out.append(f'<path d="M{f(ex - bw)},{f(by + 0.04 * r)} L{f(ex + bw)},{f(by + 0.04 * r - tilt)}" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    # mouth
    mxp = cx + mx * r + lx * 0.6
    myp = cy + 0.48 * r + ly * 0.6
    side = view == 'side'
    if E == 'neutral':
        out.append(f'<path d="M{f(mxp - 0.10 * r)},{f(myp)} Q{f(mxp)},{f(myp + 0.07 * r)} {f(mxp + 0.10 * r)},{f(myp - 0.01 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    elif E == 'confident':
        out.append(f'<path d="M{f(mxp - 0.16 * r)},{f(myp - 0.02 * r)} C{f(mxp - 0.06 * r)},{f(myp + 0.10 * r)} {f(mxp + 0.10 * r)},{f(myp + 0.08 * r)} {f(mxp + 0.18 * r)},{f(myp - 0.08 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    elif E == 'happy':
        d = f'M{f(mxp - 0.20 * r)},{f(myp - 0.04 * r)} Q{f(mxp)},{f(myp - 0.06 * r)} {f(mxp + 0.20 * r)},{f(myp - 0.04 * r)} Q{f(mxp + 0.16 * r)},{f(myp + 0.24 * r)} {f(mxp)},{f(myp + 0.24 * r)} Q{f(mxp - 0.16 * r)},{f(myp + 0.24 * r)} {f(mxp - 0.20 * r)},{f(myp - 0.04 * r)} Z'
        out.append(f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        out.append(f'<ellipse cx="{f(mxp + 0.02 * r)}" cy="{f(myp + 0.16 * r)}" rx="{f(0.09 * r)}" ry="{f(0.05 * r)}" fill="{MOUTH}"/>')
    elif E == 'worried':
        w = 0.14 * r
        out.append(f'<path d="M{f(mxp - w)},{f(myp + 0.03 * r)} q{f(w / 2)},{f(-0.07 * r)} {f(w)},0 t{f(w)},0" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    elif E == 'sad':
        out.append(f'<path d="M{f(mxp - 0.13 * r)},{f(myp + 0.07 * r)} Q{f(mxp)},{f(myp - 0.06 * r)} {f(mxp + 0.13 * r)},{f(myp + 0.07 * r)}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    elif E == 'angry':   # gritted teeth
        w = 0.15 * r * (0.7 if side else 1)
        out.append(f'<rect x="{f(mxp - w)}" y="{f(myp - 0.03 * r)}" width="{f(2 * w)}" height="{f(0.12 * r)}" rx="6" fill="#FFFFFF" stroke="{INK}" stroke-width="{LW - 2}"/>')
        out.append(f'<path d="M{f(mxp - w)},{f(myp + 0.03 * r)} L{f(mxp + w)},{f(myp + 0.03 * r)}" stroke="{INK}" stroke-width="4"/>')
        for j in (1, 2, 3):
            xx = mxp - w + 2 * w * j / 4
            out.append(f'<path d="M{f(xx)},{f(myp - 0.03 * r)} L{f(xx)},{f(myp + 0.09 * r)}" stroke="{INK}" stroke-width="4"/>')
    elif E in ('scared', 'surprised'):
        out.append(f'<ellipse cx="{f(mxp)}" cy="{f(myp + 0.06 * r)}" rx="{f(0.11 * r * (0.7 if side else 1))}" ry="{f(0.15 * r)}" fill="{INK}"/>')
        out.append(f'<ellipse cx="{f(mxp)}" cy="{f(myp + 0.14 * r)}" rx="{f(0.06 * r * (0.7 if side else 1))}" ry="{f(0.04 * r)}" fill="{MOUTH}"/>')
    elif E == 'disgusted':
        w = 0.17 * r
        out.append(f'<path d="M{f(mxp - w)},{f(myp + 0.04 * r)} q{f(w / 2)},{f(-0.08 * r)} {f(w)},0 t{f(w)},0" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        out.append(f'<path d="M{f(mxp + 0.02 * r)},{f(myp + 0.05 * r)} q0,{f(0.14 * r)} {f(0.07 * r)},{f(0.12 * r)} q{f(0.05 * r)},{f(-0.02 * r)} {f(0.03 * r)},{f(-0.12 * r)} Z" fill="{AUB}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    elif E == 'freezing':
        w = 0.15 * r * (0.7 if side else 1)
        out.append(f'<rect x="{f(mxp - w)}" y="{f(myp - 0.05 * r)}" width="{f(2 * w)}" height="{f(0.12 * r)}" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="{LW - 2}"/>')
        for j in range(1, 4):
            xx = mxp - w + 2 * w * j / 4
            out.append(f'<path d="M{f(xx)},{f(myp - 0.05 * r)} L{f(xx)},{f(myp + 0.07 * r)}" stroke="{INK}" stroke-width="4"/>')
        out.append(f'<path d="M{f(mxp - w)},{f(myp + 0.01 * r)} L{f(mxp + w)},{f(myp + 0.01 * r)}" stroke="{INK}" stroke-width="4"/>')
    if E == 'sad':  # one tear
        tx_, ty_ = cx + (eyes[-1][0] * r) + lx + 0.02 * r, ey + 0.18 * r
        out.append(f'<path d="M{f(tx_)},{f(ty_)} q-12,22 0,28 q12,-6 0,-28 Z" fill="#9FD8D0" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    if E == 'angry':  # anger vein mark
        out.append(f'<path d="M{f(cx + 0.55 * r)},{f(cy - 0.55 * r)} l14,0 m-7,-7 l0,14" stroke="{CORAL}" stroke-width="8" stroke-linecap="round"/>')
    if E == 'scared':  # sweat drop
        sx_, sy_ = cx + (0.72 if not side else -0.35) * r, cy - 0.30 * r
        out.append(f'<path d="M{f(sx_)},{f(sy_)} q-14,26 0,32 q14,-6 0,-32 Z" fill="#9FD8D0" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    if E == 'freezing':  # cold blush in denim + shiver marks
        for bx in ((-0.55, 0.55) if not side else (0.45,)):
            out.append(f'<ellipse cx="{f(cx + bx * r)}" cy="{f(cy + 0.32 * r)}" rx="{f(0.10 * r)}" ry="{f(0.05 * r)}" fill="#9BB6DA" opacity="0.9"/>')
    return ''.join(out)


def head(cx, cy, view, expr, tilt=0.0, look=(0, 0), blink=0.0):
    r = HEAD_R
    g = [f'<g transform="rotate({f(tilt)} {f(cx)} {f(cy + r * 0.8)})">']
    g.append(shape(circ(cx, cy, r), WHITE, WHITE_SH, off=(-20, -16)))
    u = C.uid()
    g.append(f'<clipPath id="{u}"><path d="{circ(cx, cy, r - 4)}"/></clipPath><g clip-path="url(#{u})">' + face(cx, cy, r, view, expr, look, blink) + '</g>')
    g.append(hair(cx, cy, r, view))
    g.append('</g>')
    return ''.join(g)


# ------------------------------------------------------------------ body parts
def leg_pts(hip, a, k):
    a_, k_ = math.radians(a), math.radians(k)
    kn = (hip[0] + L1 * math.sin(a_), hip[1] + L1 * math.cos(a_))
    an = (kn[0] + L2 * math.sin(a_ - k_), kn[1] + L2 * math.cos(a_ - k_))
    return [hip, kn, an]


def arm_pts(sh, a, e, view, reach=1.0):
    """a: swing from straight down (+ = forward/out), e: elbow bend (+ = forearm forward/up); reach = rubber-hose stretch"""
    a_, e_ = math.radians(a), math.radians(a + e)
    el = (sh[0] + A1 * reach * math.sin(a_), sh[1] + A1 * reach * math.cos(a_))
    ha = (el[0] + A2 * reach * math.sin(e_), el[1] + A2 * reach * math.cos(e_))
    return [sh, el, ha]


SOLE = [(-29, 37), (63, 37)]   # heel / toe bottom in ankle frame (side view)


def sneaker(ank, ang, view, far=False, mirror=False):
    """ang: toe up positive (side view). front view: shoe seen from the front"""
    x, y = ank
    fill, sh = (WHITE, WHITE_SH) if not far else (WHITE_SH, '#B9AEB4')
    if view == 'front':
        s0 = f'<g transform="translate({f(x)} {f(y)}) scale(1.2) translate({f(-x)} {f(-y)})">'
        d = (f'M{f(x - 30)},{f(y + 6)} C{f(x - 34)},{f(y - 10)} {f(x + 34)},{f(y - 10)} {f(x + 30)},{f(y + 6)} '
             f'C{f(x + 40)},{f(y + 10)} {f(x + 40)},{f(y + 30)} {f(x + 28)},{f(y + 30)} L{f(x - 28)},{f(y + 30)} '
             f'C{f(x - 40)},{f(y + 30)} {f(x - 40)},{f(y + 10)} {f(x - 30)},{f(y + 6)} Z')
        s = shape(d, fill, sh, off=(-8, -6))
        s += f'<path d="M{f(x - 33)},{f(y + 21)} L{f(x + 33)},{f(y + 21)}" stroke="{INK}" stroke-width="5"/>'
        s += f'<path d="M{f(x - 10)},{f(y + 4)} L{f(x + 10)},{f(y + 4)}" stroke="{AUB}" stroke-width="7" stroke-linecap="round"/>'
        return s0 + s + '</g>'
    sgn = -1 if mirror else 1
    d = ('M-22,-6 C-22,-22 4,-24 14,-14 C26,-6 44,-2 54,8 C62,16 60,30 50,30 L-20,30 C-30,30 -32,14 -22,-6 Z')
    stripe = 'M0,6 C14,2 28,8 40,16'
    tr = f'translate({f(x)} {f(y)}) scale({sgn * 1.22} 1.22) rotate({f(-ang)})'
    s = f'<g transform="{tr}">' + shape(d, fill, sh, off=(-8, -7))
    s += f'<path d="M-26,20 L57,20" stroke="{INK}" stroke-width="5"/>'
    s += f'<path d="{stripe}" fill="none" stroke="{AUB if not far else AUB_SH}" stroke-width="8" stroke-linecap="round"/></g>'
    return s


def sole_low(ank, ang, view, mirror=False):
    if view == 'front':
        return ank[1] + 36
    a = math.radians(-ang); sgn = -1 if mirror else 1
    return max(ank[1] + rot(sgn * px, py, a)[1] * 1 for px, py in SOLE) if False else max(
        ank[1] + (math.sin(a) * px * sgn + math.cos(a) * py) for px, py in SOLE)


def torso(hip, view, lean=0.0):
    """mustard hoodie: rounded bell, hem band, pocket, hood bunched at the neck, drawstrings"""
    hx, hy = hip
    top = hy - 140
    if view == 'front':
        wt, wb, ox = 78, 108, 0
    elif view == 'q34':
        wt, wb, ox = 72, 98, 4
    else:
        wt, wb, ox = 62, 82, 2
    bot = hy + 12
    d = (f'M{f(hx - wt + ox)},{f(top + 14)} C{f(hx - wt - 6)},{f(top - 6)} {f(hx + wt + 6)},{f(top - 6)} {f(hx + wt + ox)},{f(top + 14)} '
         f'C{f(hx + wb + 2)},{f(top + 70)} {f(hx + wb + 6)},{f(bot - 30)} {f(hx + wb)},{f(bot - 6)} '
         f'C{f(hx + wb - 2)},{f(bot + 6)} {f(hx - wb + 2)},{f(bot + 6)} {f(hx - wb)},{f(bot - 6)} '
         f'C{f(hx - wb - 6)},{f(bot - 30)} {f(hx - wb - 2)},{f(top + 70)} {f(hx - wt + ox)},{f(top + 14)} Z')
    out = [f'<g transform="rotate({f(lean)} {f(hx)} {f(hy)})">']
    out.append(shape(d, MUST, MUST_SH, off=(-18, -10)))
    # hem band
    out.append(f'<path d="M{f(hx - wb + 4)},{f(bot - 22)} C{f(hx - wb / 2)},{f(bot - 16)} {f(hx + wb / 2)},{f(bot - 16)} {f(hx + wb - 4)},{f(bot - 22)}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    # zip jacket: zipper line, two pocket slits
    if view in ('front', 'q34'):
        zx = hx + (0 if view == 'front' else 26)
        out.append(f'<path d="M{f(zx)},{f(top + 8)} L{f(zx + (0 if view == "front" else 4))},{f(bot - 4)}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
        for sx_ in ((-1, 1) if view == 'front' else (-1, 0.6)):
            px = zx + sx_ * 48
            out.append(f'<path d="M{f(px - 14)},{f(bot - 62)} L{f(px + 10)},{f(bot - 40)}" stroke="{MUST_SH}" stroke-width="7" stroke-linecap="round"/>')
    else:
        out.append(f'<path d="M{f(hx + 8)},{f(bot - 62)} L{f(hx + 32)},{f(bot - 40)}" stroke="{MUST_SH}" stroke-width="7" stroke-linecap="round"/>')
        out.append(f'<path d="M{f(hx + wb - 6)},{f(top + 30)} L{f(hx + wb + 2)},{f(bot - 6)}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    out.append('</g>')
    return ''.join(out), top


def scarf_back(hip, view, wave=0.0, lift=0.0):
    """coral scarf tail behind (side/q34): trails back and flutters with `wave` when moving (lift=1),
    hangs down the back at rest (lift=0); blending lift gives the follow-through when he stops"""
    hx, hy = hip; top = hy - 140
    if view == 'front' or CHAR[0] != 'nico':
        return ''
    bx, by = hx - 30, top + 6
    tw = 24 * wave * (0.3 + 0.7 * lift)
    L = 0.4 + 0.6 * max(0.0, min(1.0, lift))   # at rest a light breeze keeps the tail readable

    def P(trail, hang):
        return (hang[0] + (trail[0] - hang[0]) * L, hang[1] + (trail[1] - hang[1]) * L)
    pts = [P((bx - 50, by - 10 + tw), (bx - 32, by + 16)), P((bx - 90, by + 10 + tw * 1.6), (bx - 52 + tw * 0.3, by + 58)),
           P((bx - 128, by + 6 + tw * 2.2), (bx - 66 + tw * 0.6, by + 104)), P((bx - 122, by + 40 + tw * 2.2), (bx - 38 + tw * 0.6, by + 112)),
           P((bx - 86, by + 40 + tw * 1.6), (bx - 26 + tw * 0.3, by + 62)), P((bx - 46, by + 28 + tw), (bx - 10, by + 30))]
    q = ' '.join
    d = (f'M{f(bx)},{f(by - 12)} C{f(pts[0][0])},{f(pts[0][1])} {f(pts[1][0])},{f(pts[1][1])} {f(pts[2][0])},{f(pts[2][1])} '
         f'L{f(pts[3][0])},{f(pts[3][1])} C{f(pts[4][0])},{f(pts[4][1])} {f(pts[5][0])},{f(pts[5][1])} {f(bx + 4)},{f(by + 24)} Z')
    s = shape(d, CORAL, CORAL_SH, off=(-6, -8))
    e0 = (pts[2][0] + (pts[3][0] - pts[2][0]) * 0.2, pts[2][1] + (pts[3][1] - pts[2][1]) * 0.2)
    m0 = (e0[0] + (pts[1][0] - e0[0]) * 0.25 + 10 * L, e0[1] + (pts[1][1] - e0[1]) * 0.25)
    s += f'<path d="M{f(m0[0])},{f(m0[1])} L{f(m0[0] + (pts[3][0] - pts[2][0]) * 0.75)},{f(m0[1] + (pts[3][1] - pts[2][1]) * 0.75)}" stroke="{CORAL_SH}" stroke-width="6" stroke-linecap="round"/>'
    return s


def scarf_front(hip, view, wave=0.0):
    """the wrap around the neck (over the jacket collar) and, in front view, a tail hanging down the chest"""
    if CHAR[0] in HATS: return cast_collar(hip, view)
    if CHAR[0] != 'nico': return hood_collar(hip, view)
    hx, hy = hip; top = hy - 140
    w = {'front': 82, 'q34': 76, 'side': 60}[view]
    ox = {'front': 0, 'q34': 8, 'side': 6}[view]
    d = (f'M{f(hx + ox - w)},{f(top - 6)} C{f(hx + ox - w)},{f(top - 34)} {f(hx + ox + w)},{f(top - 34)} {f(hx + ox + w)},{f(top - 6)} '
         f'C{f(hx + ox + w)},{f(top + 22)} {f(hx + ox - w)},{f(top + 22)} {f(hx + ox - w)},{f(top - 6)} Z')
    s = ''
    if view in ('front', 'q34'):
        tx = hx + ox + (30 if view == 'front' else 44); tw = 6 * wave
        t = (f'M{f(tx - 18)},{f(top + 4)} L{f(tx + 18)},{f(top + 4)} L{f(tx + 22 + tw)},{f(top + 84)} L{f(tx - 14 + tw)},{f(top + 88)} Z')
        s += shape(t, CORAL, CORAL_SH, off=(-6, -6))
        s += f'<path d="M{f(tx - 12 + tw)},{f(top + 76)} L{f(tx + 18 + tw)},{f(top + 73)}" stroke="{CORAL_SH}" stroke-width="6" stroke-linecap="round"/>'
    s = shape(d, CORAL, CORAL_SH, off=(-10, -8)) + s
    s += f'<path d="M{f(hx + ox - w * 0.6)},{f(top - 2)} C{f(hx + ox - w * 0.2)},{f(top + 8)} {f(hx + ox + w * 0.3)},{f(top + 8)} {f(hx + ox + w * 0.7)},{f(top - 4)}" fill="none" stroke="{CORAL_SH}" stroke-width="6" stroke-linecap="round"/>'
    return s


def hand(p, far=False, fist=False, toward=(0, -1)):
    """mitten: round palm + a thumb bump on the side toward `toward` (unit-ish vector)"""
    fill, sh = (WHITE, WHITE_SH) if not far else (WHITE_SH, '#B9AEB4')
    tx, ty = toward; L = math.hypot(tx, ty) or 1; tx, ty = tx / L, ty / L
    th = shape(circ(p[0] + tx * 17, p[1] + ty * 17, 10), fill, sh, off=(-3, -3), lw=LW - 2)
    return th + shape(circ(p[0], p[1], 21), fill, sh, off=(-7, -6))


def phone(p, mode, view, ang=0.0, glow=0.0):
    """generic prop: coral case, white screen with a message bubble"""
    x, y = p
    w, h = 46, 78
    s = f'<g transform="translate({f(x)} {f(y)}) rotate({f(ang)}) scale(1.3)">'
    if mode in ('up', 'low', 'look') and view != 'back':
        s += f'<rect x="{-w / 2}" y="{-h + 10}" width="{w}" height="{h}" rx="9" fill="{AUB}" stroke="{INK}" stroke-width="{LW - 1}"/>'
        s += f'<rect x="{-w / 2 + 7}" y="{-h + 18}" width="{w - 14}" height="{h - 22}" rx="4" fill="#FFFFFF"/>'
        s += f'<rect x="-14" y="-52" width="28" height="18" rx="6" fill="{TEAL}"/><path d="M-8,-34 l0,8 l8,-8 Z" fill="{TEAL}"/>'
        if glow > 0:
            s += f'<rect x="{-w / 2 - 6}" y="{-h + 4}" width="{w + 12}" height="{h + 12}" rx="14" fill="none" stroke="#FFFFFF" stroke-width="5" opacity="{glow:.2f}"/>'
    s += '</g>'
    return s


# ------------------------------------------------------------------ the whole figure
DEFAULT = dict(view='front', expr='neutral', look=(0, 0), blink=0.0,
               legL=(0, 0), legR=(0, 0), footL=0, footR=0,          # (thigh, knee), foot angle
               armL=(12, 14), armR=(12, 14),                          # (swing, elbow)
               lean=0.0, head_tilt=0.0, head_dy=0.0, phone='none', phone_hand='R', phone_ang=0.0, glow=0.0,
               squash=1.0, ground=True, stance=34, shiver=0.0, item='none', jump=0.0, reachR=1.0, reachL=1.0, scarf=0.0, scarf_lift=0.0,
               char='nico', band=None, band_glow=0.0, belly=0.0)


def figure(**kw):
    P = dict(DEFAULT); P.update(kw)
    use_char(P['char'])
    v = P['view']
    hip = (0.0, -(L1 + L2 + 30))
    out_back, out_mid, out_front = [], [], []
    if v == 'front':
        hipL, hipR = (hip[0] - P['stance'] * 0.0 - 26, hip[1]), (hip[0] + 26, hip[1])
    elif v == 'q34':
        hipL, hipR = (hip[0] - 16, hip[1]), (hip[0] + 24, hip[1])
    else:
        hipL, hipR = (hip[0] - 4, hip[1]), (hip[0] + 4, hip[1])
    # legs: in front view the angle opens outward (L to the left)
    def legs_for(h, ang, foot, sideL):
        a, k = ang
        if v == 'front':
            a = -a if sideL else a
            pts = leg_pts(h, a, k if not sideL else -k)
        else:
            pts = leg_pts(h, a, k)
        return pts
    pL = legs_for(hipL, P['legL'], P['footL'], True)
    pR = legs_for(hipR, P['legR'], P['footR'], False)
    # auto-ground: lowest sole on y = 0
    dy = 0.0
    if P['ground']:
        lows = [sole_low(pL[2], P['footL'], v), sole_low(pR[2], P['footR'], v)]
        dy = -max(lows)
    def sh_(pts): return [(x, y + dy) for x, y in pts]
    pL, pR = sh_(pL), sh_(pR)
    LAST.update(L=pL[2], R=pR[2], dy=dy)
    hip = (hip[0], hip[1] + dy)
    # in side/q34 the L limbs are the FAR ones (character faces right, his left side is toward camera? no: we show his right side)
    farL = v in ('side', 'q34')
    legs_svg = {}
    for name, pts, foot, far in (('L', pL, P['footL'], farL), ('R', pR, P['footR'], False)):
        fill, sh = (DEN, DEN_SH) if not far else (DEN_SH, '#162A47')
        s = tube(pts, fill, sh, LEG_W)
        s += sneaker(pts[2], foot, v, far=far)
        legs_svg[name] = s
    # arms
    shy = hip[1] - 122
    if v == 'front':
        shL, shR = (hip[0] - 66, shy), (hip[0] + 66, shy)
    elif v == 'q34':
        shL, shR = (hip[0] - 40, shy), (hip[0] + 58, shy)
    else:
        shL, shR = (hip[0] - 10, shy), (hip[0] + 6, shy)
    def arm_for(s, ang, sideL):
        a, e = ang
        rc = P['reachL'] if sideL else P['reachR']
        if v == 'front':
            return arm_pts(s, -a if sideL else a, -e if sideL else e, v, rc)
        return arm_pts(s, a, e, v, rc)
    # rotate shoulders with the torso lean
    def lean_pt(p):
        a = math.radians(P['lean']); x, y = p[0] - hip[0], p[1] - hip[1]
        x2, y2 = rot(x, y, a); return (hip[0] + x2, hip[1] + y2)
    aL = arm_for(lean_pt(shL), P['armL'], True)
    aR = arm_for(lean_pt(shR), P['armR'], False)
    arms_svg = {}
    for name, pts, far in (('L', aL, farL), ('R', aR, False)):
        fill, sh = (MUST, MUST_SH) if not far else (MUST_SH, '#94600F')
        s = tube(pts[:2] + [pts[2]], fill, sh, ARM_W)
        if P['phone'] != 'none' and P['phone_hand'] == name:
            s += phone((pts[2][0] + 24, pts[2][1] + 14), P['phone'], v, P['phone_ang'], P['glow'])
        if name == 'R' and P['band']:
            s += band(pts[1], pts[2], P['band'], P['band_glow'], far)
        ex, ey = pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]
        s += hand(pts[2], far, toward=(ex - ey * 0.8, ey + ex * 0.8) if name == 'R' else (ex + ey * 0.8, ey - ex * 0.8))
        arms_svg[name] = s
    tor, top = torso(hip, v, P['lean'])
    neck = lean_pt((hip[0] + (8 if v == 'side' else 4 if v == 'q34' else 0), top))
    hc = (neck[0] + (14 if v == 'side' else 6 if v == 'q34' else 0), neck[1] - HEAD_R * 0.92 + P['head_dy'])
    hood = f'<g transform="rotate({f(P["lean"])} {f(hip[0])} {f(hip[1])})">' + scarf_back(hip, v, P['scarf'], P['scarf_lift']) + '</g>'
    strs = f'<g transform="rotate({f(P["lean"])} {f(hip[0])} {f(hip[1])})">' + scarf_front(hip, v, P['scarf']) + '</g>'
    hd = head(hc[0], hc[1], v, P['expr'], P['head_tilt'], P['look'], P['blink'])
    if v == 'front':
        order = [legs_svg['L'], legs_svg['R'], hood, tor, hd, strs, arms_svg['L'], arms_svg['R']]
    else:
        order = [arms_svg['L'], legs_svg['L'], hood, legs_svg['R'], tor, hd, strs, arms_svg['R']]
    body = ''.join(order)
    sq = P['squash']
    shv = P['shiver']
    return f'<g transform="translate({f(shv)} {f(-P["jump"])}) scale({f(1 / math.sqrt(sq))} {f(sq)})">{body}</g>'


def svg(w=700, h=900, scale=1.0, bg=None, flip=False, **kw):
    """full SVG: feet centred at (w/2, h-40); flip = mirrored (side/q34 views then face LEFT)"""
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}'
            f'<g transform="translate({w / 2} {h - 40}) scale({-scale if flip else scale} {scale})">{figure(**kw)}</g></svg>')


def png(path=None, w=700, h=900, px_w=None, **kw):
    import cairosvg, io
    from PIL import Image
    pw = px_w or w
    data = cairosvg.svg2png(bytestring=svg(w, h, **kw).encode(), output_width=pw, output_height=int(pw * h / w))
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    if path: im.save(path)
    return im


# ------------------------------------------------------------------ library of poses
EXPRS = ['neutral', 'happy', 'surprised', 'sad', 'angry', 'worried', 'confident']
EXPR6 = ['happy', 'surprised', 'sad', 'angry', 'worried', 'confident']


def walk_pose(p):
    """side walk cycle, phase p in [0,1): contact 0, down .125, passing .25, up .375 (near leg R leads at 0)"""
    K = [  # p, thigh, knee, foot(toe up +)
        (0.000, 26, 4, 16), (0.125, 15, 30, 0), (0.250, 2, 10, 0), (0.375, -16, 0, -14),
        (0.500, -24, 12, -18), (0.625, -18, 46, -30), (0.750, 6, 68, -14), (0.875, 26, 28, 6), (1.0, 26, 4, 16)]

    def at(q):
        q = q % 1.0
        for i in range(len(K) - 1):
            if K[i][0] <= q <= K[i + 1][0]:
                t = (q - K[i][0]) / (K[i + 1][0] - K[i][0]); t = t * t * (3 - 2 * t)
                return tuple(K[i][j] + (K[i + 1][j] - K[i][j]) * t for j in (1, 2, 3))
    r = at(p); l = at(p + 0.5)
    c = math.cos(2 * math.pi * (p - 0.04))   # arms lag the legs a touch (overlap)
    sw = 38 * c
    return dict(view='side', legR=(r[0], r[1]), footR=r[2], legL=(l[0], l[1]), footL=l[2],
                armR=(-sw, 26 + 22 * max(0, -c)), armL=(sw, 26 + 22 * max(0, c)),
                lean=4.0, head_dy=3 * math.cos(4 * math.pi * (p - 0.06)), head_tilt=1.5 * math.sin(2 * math.pi * p),
                scarf=math.sin(2 * math.pi * (p - 0.15)) * 0.8, scarf_lift=1.0)


ACTIONS = {
    'wave': dict(view='front', expr='happy', armR=(112, 52), reachR=1.35, armL=(14, 16), head_tilt=6, legL=(4, 0), legR=(4, 0)),
    'point': dict(view='q34', expr='confident', armR=(96, -4), reachR=1.25, armL=(10, 30), lean=-3, head_tilt=-4, look=(10, 0)),
    'cheer': dict(view='front', expr='happy', armR=(145, 10), armL=(145, 10), reachR=1.4, reachL=1.4, legL=(14, 10), legR=(14, 10), jump=40, squash=1.05),
    'think': dict(view='q34', expr='worried', armR=(65, 125), reachR=1.35, armL=(10, 95), head_tilt=10, look=(12, -14)),
}


# ------------------------------------------------------------------ JUNO (Nico's crush): same construction, own silhouette and palette
# Palette (5): INK #2A1D17 · WHITE #FBF7EE · MUSTARD #F2B630 (hoodie) · PLUM #6B3E75 (bob + bun, trousers) · SKY #7FB2F0 (star clip,
# drawstrings, laces). Silhouette hook at 100 px: a big round bun on the crown (Nico: a sprout) + a bob that frames the face; no scarf.
MUSTARD, MUSTARD_SH = '#F2B630', '#C68A1E'
PLUM, PLUM_SH = '#6B3E75', '#4A2A52'
SKY, SKY_SH = '#7FB2F0', '#4F86C6'
CHARS = {
    'nico': dict(MUST=TEAL, MUST_SH=TEAL_SH, DEN=SLATE, DEN_SH=SLATE_SH, AUB=CORAL, AUB_SH=CORAL_SH, HAIR=SLATE, HAIR_SH=SLATE_SH, MOUTH=CORAL),
    'juno': dict(MUST=MUSTARD, MUST_SH=MUSTARD_SH, DEN=PLUM, DEN_SH=PLUM_SH, AUB=SKY, AUB_SH=SKY_SH, HAIR=PLUM, HAIR_SH=PLUM_SH, MOUTH='#F07F86'),
}


def use_char(name):
    if name not in CHARS: raise ValueError(f'personaggio sconosciuto {name}')
    CHAR[0] = name; globals().update(CHARS[name])


def star(cx, cy, r, fill, sh):
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k); rr = r if k % 2 == 0 else r * 0.45
        pts.append(f'{f(cx + rr * math.cos(a))},{f(cy + rr * math.sin(a))}')
    return shape('M' + ' L'.join(pts) + ' Z', fill, sh, off=(-3, -3), lw=LW - 3)


def hair_juno(cx, cy, r, view):
    """plum bob framing the face (straight bangs with 3 soft scallops) + a big round bun on the crown + a sky star clip"""
    def P(a, k=1.07): return (cx + k * r * math.cos(math.radians(a)), cy + k * r * math.sin(math.radians(a)))
    if view == 'side':      # faces right: the bob covers the back of the head, the bun sits back on the crown
        a0, a1 = 125, 318
        p0, p1 = P(a0), P(a1)
        d = f'M{f(p0[0])},{f(p0[1])} A{f(1.07 * r)},{f(1.07 * r)} 0 1 1 {f(p1[0])},{f(p1[1])}'
        d += (f' Q{f(cx + 0.55 * r)},{f(cy - 0.30 * r)} {f(cx + 0.20 * r)},{f(cy - 0.36 * r)}'
              f' Q{f(cx - 0.02 * r)},{f(cy - 0.10 * r)} {f(cx - 0.12 * r)},{f(cy + 0.36 * r)}'
              f' Q{f(cx - 0.30 * r)},{f(cy + 0.55 * r)} {f(p0[0])},{f(p0[1])} Z')
        bun = (cx - 0.42 * r, cy - 0.92 * r); clip = (cx + 0.05 * r, cy - 0.62 * r)
    else:
        sh = 0.0 if view == 'front' else 0.10
        a0, a1 = 158, 382
        p0, p1 = P(a0), P(a1)
        p0 = (p0[0] + sh * r * 0.5, p0[1]); p1 = (p1[0] + sh * r, p1[1])
        d = f'M{f(p0[0])},{f(p0[1])} A{f(1.07 * r)},{f(1.07 * r)} 0 1 1 {f(p1[0])},{f(p1[1])}'
        xr, xl = cx + (0.74 + sh) * r, cx - (0.74 - sh * 0.6) * r
        yb = cy - 0.30 * r
        d += f' Q{f(xr + 0.06 * r)},{f(cy + 0.10 * r)} {f(xr)},{f(yb)}'
        for j in range(3):          # bangs: three soft scallops from right to left
            xa = xr + (xl - xr) * j / 3; xb = xr + (xl - xr) * (j + 1) / 3
            d += f' Q{f((xa + xb) / 2)},{f(yb + 0.13 * r)} {f(xb)},{f(yb)}'
        d += f' Q{f(xl - 0.06 * r)},{f(cy + 0.10 * r)} {f(p0[0])},{f(p0[1])} Z'
        bun = (cx + sh * 0.6 * r, cy - 1.10 * r); clip = (cx + (0.62 + sh * 0.5) * r, cy - 0.66 * r)
    out = shape(circ(bun[0], bun[1], 0.42 * r), HAIR, HAIR_SH, off=(-10, -10))
    out += f'<path d="M{f(bun[0] - 0.28 * r)},{f(bun[1] + 0.05 * r)} Q{f(bun[0])},{f(bun[1] - 0.22 * r)} {f(bun[0] + 0.26 * r)},{f(bun[1] - 0.02 * r)}" fill="none" stroke="{HAIR_SH}" stroke-width="6" stroke-linecap="round"/>'
    out += shape(d, HAIR, HAIR_SH, off=(-12, -12))
    out += star(clip[0], clip[1], 0.17 * r, SKY, SKY_SH)
    return out


def hood_collar(hip, view):
    """Juno: hood bunched at the neck (mustard, darker) + two sky drawstrings in front"""
    hx, hy = hip; top = hy - 140
    w = {'front': 80, 'q34': 74, 'side': 58}[view]; ox = {'front': 0, 'q34': 8, 'side': 6}[view]
    d = (f'M{f(hx + ox - w)},{f(top - 2)} C{f(hx + ox - w)},{f(top - 30)} {f(hx + ox + w)},{f(top - 30)} {f(hx + ox + w)},{f(top - 2)} '
         f'C{f(hx + ox + w)},{f(top + 20)} {f(hx + ox - w)},{f(top + 20)} {f(hx + ox - w)},{f(top - 2)} Z')
    s = shape(d, MUST_SH, '#9C6A12', off=(-10, -8))
    if view in ('front', 'q34'):
        for dx in (-22, 22):
            x0 = hx + ox + dx + (10 if view == 'q34' else 0)
            s += f'<path d="M{f(x0)},{f(top + 8)} L{f(x0 + dx * 0.15)},{f(top + 62)}" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
            s += f'<path d="M{f(x0)},{f(top + 8)} L{f(x0 + dx * 0.15)},{f(top + 62)}" stroke="{SKY}" stroke-width="6" stroke-linecap="round"/>'
    return s


def band(el, ha, col, glow=0.0, far=False):
    """FEEL-LINK on the wrist: dark strap across the forearm + round screen in the feeling colour (glow 0..1 = halo)"""
    x0 = el[0] + (ha[0] - el[0]) * 0.55; y0 = el[1] + (ha[1] - el[1]) * 0.55
    x1 = el[0] + (ha[0] - el[0]) * 0.80; y1 = el[1] + (ha[1] - el[1]) * 0.80
    s = f'<path d="M{f(x0)},{f(y0)} L{f(x1)},{f(y1)}" stroke="{INK}" stroke-width="{ARM_W + 10}" stroke-linecap="round"/>'
    s += f'<path d="M{f(x0)},{f(y0)} L{f(x1)},{f(y1)}" stroke="#2B3045" stroke-width="{ARM_W - 2}" stroke-linecap="round"/>'
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if glow > 0:
        s += f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(30 + 22 * glow)}" fill="{col}" opacity="{0.25 + 0.35 * glow:.2f}"/>'
    s += f'<circle cx="{f(mx)}" cy="{f(my)}" r="17" fill="{col}" stroke="{INK}" stroke-width="6"/>'
    s += f'<circle cx="{f(mx - 5)}" cy="{f(my - 5)}" r="5" fill="#FFFFFF" opacity="0.8"/>'
    return s


# ------------------------------------------------------------------ SMALL CAST (economy reels): same construction as Nico, own palette + ONE
# headwear hook readable at 100 px (no scarf). Rosa the cashier (green visor + ponytail), Walt the farmer (straw hat, denim),
# Dee the trucker (red cap, hi-vis orange vest). Sheet: sheets/grocery_cast_sheet.png (src/cast_sheet.py).
CHARS.update({
    'rosa': dict(MUST='#3FA34D', MUST_SH='#2C7A37', DEN='#3F4660', DEN_SH='#2B3045', AUB='#FFD25A', AUB_SH='#C9A12E', HAIR='#5A3A2A', HAIR_SH='#3E271B', MOUTH='#F07F86'),
    'walt': dict(MUST='#C84B3C', MUST_SH='#93342A', DEN='#3D6FA8', DEN_SH='#2A4F7A', AUB='#E8C46A', AUB_SH='#B8923A', HAIR='#8A8F98', HAIR_SH='#62666E', MOUTH='#F2645A'),
    'dee': dict(MUST='#F28C28', MUST_SH='#C0661A', DEN='#3B4A5E', DEN_SH='#283342', AUB='#D94A3A', AUB_SH='#A3342A', HAIR='#2A1D17', HAIR_SH='#120C09', MOUTH='#F2645A'),
})
HATS = {'rosa': 'visor', 'walt': 'straw', 'dee': 'cap'}


def hair_cast(cx, cy, r, view):
    """short hair cap (Nico's waves, no sprout) + the character's headwear"""
    a0, a1, sx = {'front': (200, 340, 0.0), 'q34': (188, 334, -0.08), 'side': (168, 330, -0.10)}[view]
    ox = cx + r * sx
    pts = [(ox + 1.03 * r * math.cos(math.radians(a0 + (a1 - a0) * i / 4)), cy + 1.03 * r * math.sin(math.radians(a0 + (a1 - a0) * i / 4))) for i in range(5)]
    d = f'M{f(pts[0][0])},{f(pts[0][1])}'
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = mx - ox, my - cy; L = math.hypot(nx, ny) or 1
        d += f' Q{f(mx + nx / L * 0.2 * r)},{f(my + ny / L * 0.2 * r)} {f(x1)},{f(y1)}'
    d += f' Q{f(cx)},{f(cy - 0.30 * r)} {f(pts[0][0])},{f(pts[0][1])} Z'
    out = ''
    hat = HATS[CHAR[0]]
    if hat == 'visor':          # ponytail behind (drawn first), hair, green visor band + brim toward the view direction
        px = cx - (0.95 if view != 'front' else 0.0) * r
        if view != 'front':
            pt = (f'M{f(px + 0.1 * r)},{f(cy - 0.5 * r)} C{f(px - 0.45 * r)},{f(cy - 0.45 * r)} {f(px - 0.55 * r)},{f(cy + 0.25 * r)} {f(px - 0.25 * r)},{f(cy + 0.55 * r)} '
                  f'C{f(px - 0.15 * r)},{f(cy + 0.15 * r)} {f(px)},{f(cy - 0.15 * r)} {f(px + 0.2 * r)},{f(cy - 0.25 * r)} Z')
            out += shape(pt, HAIR, HAIR_SH, off=(-6, -6))
        out += shape(d, HAIR, HAIR_SH, off=(-12, -12))
        bd = f'M{f(cx - 1.0 * r)},{f(cy - 0.42 * r)} Q{f(cx)},{f(cy - 0.62 * r)} {f(cx + 1.0 * r)},{f(cy - 0.42 * r)} L{f(cx + 0.98 * r)},{f(cy - 0.26 * r)} Q{f(cx)},{f(cy - 0.46 * r)} {f(cx - 0.98 * r)},{f(cy - 0.26 * r)} Z'
        out += shape(bd, MUST, MUST_SH, off=(-4, -4))
        bx = {'front': 0.0, 'q34': 0.45, 'side': 0.75}[view] * r
        br = f'M{f(cx + bx - 0.55 * r)},{f(cy - 0.36 * r)} Q{f(cx + bx)},{f(cy - 0.10 * r)} {f(cx + bx + 0.62 * r)},{f(cy - 0.34 * r)} Z'
        out += shape(br, MUST_SH, '#1E5A27', off=(-4, -4))
        return out
    out += shape(d, HAIR, HAIR_SH, off=(-12, -12))
    if hat == 'straw':          # wide straw brim + round crown + coral band
        crown = f'M{f(cx - 0.78 * r)},{f(cy - 0.62 * r)} C{f(cx - 0.80 * r)},{f(cy - 1.45 * r)} {f(cx + 0.80 * r)},{f(cy - 1.45 * r)} {f(cx + 0.78 * r)},{f(cy - 0.62 * r)} Z'
        brim = f'M{f(cx - 1.55 * r)},{f(cy - 0.52 * r)} Q{f(cx)},{f(cy - 0.95 * r)} {f(cx + 1.55 * r)},{f(cy - 0.52 * r)} Q{f(cx)},{f(cy - 0.30 * r)} {f(cx - 1.55 * r)},{f(cy - 0.52 * r)} Z'
        out += shape(crown, AUB, AUB_SH, off=(-10, -8))
        out += f'<path d="M{f(cx - 0.79 * r)},{f(cy - 0.74 * r)} Q{f(cx)},{f(cy - 0.92 * r)} {f(cx + 0.79 * r)},{f(cy - 0.74 * r)}" fill="none" stroke="#F2645A" stroke-width="16"/>'
        out += shape(brim, AUB, AUB_SH, off=(-8, -6))
        return out
    # cap: red dome + bill toward the view direction + white button
    dome = f'M{f(cx - 1.0 * r)},{f(cy - 0.38 * r)} C{f(cx - 1.0 * r)},{f(cy - 1.35 * r)} {f(cx + 1.0 * r)},{f(cy - 1.35 * r)} {f(cx + 1.0 * r)},{f(cy - 0.38 * r)} Q{f(cx)},{f(cy - 0.52 * r)} {f(cx - 1.0 * r)},{f(cy - 0.38 * r)} Z'
    out += shape(dome, AUB, AUB_SH, off=(-10, -8))
    bx = {'front': 0.0, 'q34': 0.55, 'side': 0.95}[view] * r
    bill = f'M{f(cx + bx - 0.6 * r)},{f(cy - 0.42 * r)} Q{f(cx + bx + 0.2 * r)},{f(cy - 0.30 * r)} {f(cx + bx + 0.85 * r)},{f(cy - 0.40 * r)} Q{f(cx + bx + 0.2 * r)},{f(cy - 0.56 * r)} {f(cx + bx - 0.6 * r)},{f(cy - 0.42 * r)} Z'
    out += shape(bill, AUB_SH, '#7A241C', off=(-4, -4))
    out += shape(circ(cx, cy - 1.08 * r, 0.09 * r), WHITE, WHITE_SH, off=(-2, -2), lw=LW - 3)
    return out


def cast_collar(hip, view):
    """plain shirt collar (darker jacket tone) + a detail: Rosa name tag, Walt overall straps, Dee reflective stripe"""
    hx, hy = hip; top = hy - 140
    w = {'front': 74, 'q34': 68, 'side': 52}[view]; ox = {'front': 0, 'q34': 8, 'side': 6}[view]
    d = (f'M{f(hx + ox - w)},{f(top - 2)} C{f(hx + ox - w)},{f(top - 26)} {f(hx + ox + w)},{f(top - 26)} {f(hx + ox + w)},{f(top - 2)} '
         f'C{f(hx + ox + w)},{f(top + 16)} {f(hx + ox - w)},{f(top + 16)} {f(hx + ox - w)},{f(top - 2)} Z')
    s = shape(d, MUST_SH, MUST_SH, off=(-6, -6))
    if view == 'side': return s
    c = CHAR[0]
    if c == 'rosa':
        s += f'<rect x="{f(hx + ox + 14)}" y="{f(top + 34)}" width="40" height="22" rx="4" fill="{WHITE}" stroke="{INK}" stroke-width="5"/>'
    elif c == 'walt':
        for dx in (-30, 30):
            s += f'<path d="M{f(hx + ox + dx)},{f(top + 6)} L{f(hx + ox + dx * 0.8)},{f(top + 110)}" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            s += f'<path d="M{f(hx + ox + dx)},{f(top + 6)} L{f(hx + ox + dx * 0.8)},{f(top + 110)}" stroke="{DEN}" stroke-width="12" stroke-linecap="round"/>'
    elif c == 'dee':
        s += f'<path d="M{f(hx + ox - 60)},{f(top + 70)} L{f(hx + ox + 60)},{f(top + 70)}" stroke="#E8ECEF" stroke-width="12" stroke-linecap="round"/>'
    return s
