"""The pilot: flat vector character with a uniform ink line, drawn as SVG Bezier paths.

Style spec (Flat Vector, style 4, plus the uniform ink line of style 7 because the reference is outlined):
- shapes: big simple curves; head = circle, cap = dome, goggles = two rings, body = bean, limbs = round-capped tubes
- colour: one flat fill per shape, 7 inks total; at most ONE flat shadow per shape, cut to its outline,
  always on the side away from the light (light from the upper left = the low sun behind the pilot)
- line: one ink colour, one width everywhere (LW), round joins
- layers: back_leg, pack, body, front_leg, arm (+phone), head (cap, goggles, face) with pivots for animation

svg(**pose) returns a full SVG string. Units: a 1300 x 900 canvas, the size of the reference crop at 2x.
"""
import math

INK = '#24202B'
C = dict(
    skin='#FBF8F3', skin_sh='#D9D3E2',
    cap='#7B4A2B', cap_sh='#5C3520', cap_hi='#F3DDB4',
    glass='#8ED6CF', glass_sh='#5FB0AE', rim='#B98A55',
    suit='#3D7FC4', suit_sh='#2C5F9C',
    fleece='#F3E8CF', fleece_sh='#D9C7A2',
    pack='#E6B640', pack_sh='#BF8A26',
    boot='#7B4A2B', boot_sh='#5C3520',
    leg='#3A4F72',
    phone='#2B2E36', screen='#57F59A', screen_sh='#2FC874',
)
LW = 11  # the one line width


def _p(d, fill, stroke=True, extra=''):
    s = f' stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def _tube(d, fill, w):
    """a limb: ink stroke then a thinner fill stroke on the same path -> outlined tube that bends smoothly"""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 2 * LW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def _circle_d(cx, cy, r):
    k = 0.5523 * r
    return (f'M{cx - r},{cy} C{cx - r},{cy - k} {cx - k},{cy - r} {cx},{cy - r} C{cx + k},{cy - r} {cx + r},{cy - k} {cx + r},{cy} '
            f'C{cx + r},{cy + k} {cx + k},{cy + r} {cx},{cy + r} C{cx - k},{cy + r} {cx - r},{cy + k} {cx - r},{cy} Z')


# ---------------------------------------------------------------- parts (each in its own local frame)
HEAD_C = (330, 330)
HEAD_R = 200


def head(eyes='closed', mouth='o', look=(0, 0), uid='h'):
    """round white head, leather aviator cap to mid-forehead, goggles on the cap, long ear flaps; u = unit"""
    cx, cy = HEAD_C; r = HEAD_R; u = r / 100.0
    P = lambda x, y: f'{cx + x * u:.1f},{cy + y * u:.1f}'
    out = [f'<clipPath id="{uid}c"><path d="{_circle_d(cx, cy, r)}"/></clipPath>']
    # far ear flap (right, behind the head)
    out.append(_p(f'M{P(70, -30)} C{P(96, -34)} {P(112, 0)} {P(110, 40)} C{P(108, 64)} {P(90, 70)} {P(80, 58)} Z', C['cap']))
    # face disc + one flat shadow crescent (lower right, away from the sun)
    out.append(_p(_circle_d(cx, cy, r), C['skin']))
    sh = f'M{P(100, -10)} C{P(92, 50)} {P(50, 92)} {P(-20, 100)} C{P(-40, 99)} {P(-55, 92)} {P(-60, 90)} L{P(60, 140)} L{P(140, 60)} Z'
    out.append(f'<g clip-path="url(#{uid}c)"><path d="M{P(-60, 92)} C{P(10, 104)} {P(80, 70)} {P(98, 0)} L{P(150, 0)} L{P(150, 150)} L{P(-60, 150)} Z" fill="{C["skin_sh"]}"/></g>')
    out.append(f'<path d="{_circle_d(cx, cy, r)}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    # cap dome: wider than the head, down to the brim at y = -8
    dome = (f'M{P(-110, -2)} C{P(-118, -80)} {P(-60, -116)} {P(0, -116)} C{P(66, -116)} {P(116, -80)} {P(110, -6)} '
            f'C{P(60, -24)} {P(-50, -22)} {P(-110, -2)} Z')
    out.append(f'<clipPath id="{uid}d"><path d="{dome}"/></clipPath>')
    out.append(_p(dome, C['cap']))
    out.append(f'<g clip-path="url(#{uid}d)"><path d="M{P(30, -130)} C{P(90, -100)} {P(100, -50)} {P(80, -14)} L{P(140, -14)} L{P(140, -130)} Z" fill="{C["cap_sh"]}"/></g>')
    out.append(f'<path d="{dome}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>')
    # brim band
    band = (f'M{P(-112, -4)} C{P(-50, -24)} {P(60, -26)} {P(112, -8)} L{P(110, 12)} C{P(60, -6)} {P(-50, -4)} {P(-108, 18)} Z')
    out.append(_p(band, C['cap_sh']))
    out.append(f'<path d="M{P(-92, 2)} C{P(-40, -12)} {P(40, -14)} {P(92, -2)}" fill="none" stroke="{C["cap_hi"]}" stroke-width="{3 * u:.1f}" stroke-linecap="round" stroke-dasharray="{14 * u:.0f} {9 * u:.0f}"/>')
    # near ear flap (left, in front of the face edge) with sheepskin trim
    flap = f'M{P(-112, 2)} C{P(-128, 30)} {P(-126, 70)} {P(-112, 86)} C{P(-102, 96)} {P(-84, 92)} {P(-82, 76)} C{P(-84, 50)} {P(-86, 26)} {P(-80, 8)} Z'
    out.append(_p(flap, C['cap']))
    out.append(f'<path d="M{P(-90, 16)} C{P(-94, 40)} {P(-94, 62)} {P(-90, 80)}" fill="none" stroke="{C["cap_hi"]}" stroke-width="{5 * u:.1f}" stroke-linecap="round"/>')
    # goggles on the dome: strap then two rings
    out.append(f'<g clip-path="url(#{uid}d)">')
    out.append(f'<path d="M{P(-120, -40)} C{P(-50, -70)} {P(50, -72)} {P(120, -42)}" fill="none" stroke="{INK}" stroke-width="{9 * u + 2 * LW:.1f}" stroke-linecap="round"/>')
    out.append(f'<path d="M{P(-120, -40)} C{P(-50, -70)} {P(50, -72)} {P(120, -42)}" fill="none" stroke="{C["cap_sh"]}" stroke-width="{9 * u:.1f}" stroke-linecap="round"/>')
    out.append('</g>')
    for gx_, gy_ in ((-34, -62), (34, -64)):
        gx, gy = cx + gx_ * u, cy + gy_ * u
        out.append(_p(_circle_d(gx, gy, 25 * u), C['rim']))
        out.append(_p(_circle_d(gx, gy, 16 * u), C['glass']))
        out.append(f'<path d="M{gx - 4 * u},{gy + 15.5 * u} C{gx + 10 * u},{gy + 14 * u} {gx + 16 * u},{gy + 4 * u} {gx + 15.5 * u},{gy - 4 * u} C{gx + 10 * u},{gy + 7 * u} {gx + 3 * u},{gy + 11 * u} {gx - 4 * u},{gy + 15.5 * u} Z" fill="{C["glass_sh"]}"/>')
        out.append(f'<path d="M{gx - 9 * u},{gy - 3 * u} C{gx - 8 * u},{gy - 8 * u} {gx - 4 * u},{gy - 10 * u} {gx + 1 * u},{gy - 10 * u}" fill="none" stroke="#FFFFFF" stroke-width="{4.5 * u:.1f}" stroke-linecap="round"/>')
    # face
    lx, ly = look
    ey = cy + 30 * u + ly
    for ex in (cx - 40 * u + lx, cx + 34 * u + lx):
        if eyes == 'closed':
            out.append(f'<path d="M{ex - 15 * u},{ey + 3 * u} L{ex + 15 * u},{ey - 3 * u}" stroke="{INK}" stroke-width="{LW + 3}" stroke-linecap="round"/>')
        elif eyes == 'half':
            out.append(f'<path d="M{ex - 13 * u},{ey} C{ex - 8 * u},{ey + 9 * u} {ex + 8 * u},{ey + 9 * u} {ex + 13 * u},{ey} Z" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
            out.append(f'<path d="M{ex - 16 * u},{ey - 1} L{ex + 16 * u},{ey - 1}" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
        else:
            h = 18 * u if eyes == 'open' else 23 * u
            out.append(f'<ellipse cx="{ex}" cy="{ey}" rx="{9 * u}" ry="{h * 0.6}" fill="{INK}"/>')
            out.append(f'<circle cx="{ex - 3 * u}" cy="{ey - h * 0.25}" r="{3.2 * u}" fill="#FFFFFF"/>')
            if eyes == 'wide':
                out.append(f'<path d="M{ex - 10 * u},{ey - 19 * u} Q{ex},{ey - 25 * u} {ex + 10 * u},{ey - 20 * u}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    mx, my = cx - 4 * u + lx * 0.6, cy + 64 * u + ly * 0.6
    if mouth == 'o':
        out.append(f'<ellipse cx="{mx}" cy="{my}" rx="{8.5 * u}" ry="{6.5 * u}" fill="{INK}"/>')
    elif mouth == 'O':
        out.append(f'<ellipse cx="{mx}" cy="{my + 2 * u}" rx="{10 * u}" ry="{12.5 * u}" fill="{INK}"/><ellipse cx="{mx}" cy="{my + 8 * u}" rx="{5.5 * u}" ry="{3.5 * u}" fill="#E46A6A"/>')
    else:
        out.append(f'<path d="M{mx - 10 * u},{my - 1 * u} C{mx - 4 * u},{my + 6 * u} {mx + 4 * u},{my + 6 * u} {mx + 10 * u},{my - 1 * u}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linecap="round"/>')
    return ''.join(out)


def body(breath=0.0, uid='b'):
    """reclining egg torso (axis ~30 deg), fleece band down the chest, one flat shadow on the underside"""
    d = ('M455,452 C520,392 610,404 680,418 C740,428 790,410 840,440 C900,476 935,560 920,640 C905,740 800,790 680,786 '
         'C560,782 452,730 420,640 C398,576 410,494 455,452 Z')
    out = [f'<g transform="translate(660 600) scale({1 + 0.02 * breath} {1 + 0.035 * breath}) translate(-660 -600)">']
    out.append(f'<clipPath id="{uid}c"><path d="{d}"/></clipPath>')
    out.append(_p(d, C['suit']))
    out.append(f'<g clip-path="url(#{uid}c)"><path d="M400,690 C520,740 700,750 820,700 C890,670 925,610 940,560 L960,820 L380,820 Z" fill="{C["suit_sh"]}"/>'
               f'<path d="M700,520 C760,526 812,548 846,578" fill="none" stroke="{C["suit_sh"]}" stroke-width="8" stroke-linecap="round"/></g>')
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>')
    # fleece band: straight inner edge, scalloped outer edge (sheepskin), neck to below the hammock line
    import math as _m
    spine = [(540, 410), (580, 500), (610, 590), (630, 690), (640, 800)]
    def at(t):
        k = t * (len(spine) - 1); j = min(int(k), len(spine) - 2); f = k - j
        return (spine[j][0] * (1 - f) + spine[j + 1][0] * f, spine[j][1] * (1 - f) + spine[j + 1][1] * f)
    def nrm(t):
        a_, b_ = at(max(0, t - 0.01)), at(min(1, t + 0.01)); nx, ny = b_[1] - a_[1], -(b_[0] - a_[0]); L = _m.hypot(nx, ny); return -nx / L, -ny / L
    Wd = 50; n = 8
    o0 = at(0); n0 = nrm(0)
    dd = f'M{o0[0]:.1f},{o0[1]:.1f} L{o0[0] + n0[0] * Wd:.1f},{o0[1] + n0[1] * Wd:.1f}'
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; tm = (t0 + t1) / 2
        p1, nn1 = at(t1), nrm(t1); pm, nm = at(tm), nrm(tm)
        dd += f' Q{pm[0] + nm[0] * (Wd + 26):.1f},{pm[1] + nm[1] * (Wd + 26):.1f} {p1[0] + nn1[0] * Wd:.1f},{p1[1] + nn1[1] * Wd:.1f}'
    dd += ' ' + ' '.join(f'L{x},{y}' for x, y in reversed(spine)) + ' Z'
    shadow = 'M400,690 C520,740 700,750 820,700 C890,670 925,610 940,560 L960,820 L380,820 Z'
    # yellow vest: everything of the torso left of the fleece band
    vest = 'M' + ' L'.join(f'{x},{y}' for x, y in spine) + ' ' + ' '.join(f'L{x - 78 - 10 * i},{y + 6}' for i, (x, y) in reversed(list(enumerate(spine)))) + ' Z'
    out.append(f'<g clip-path="url(#{uid}c)"><path d="{vest}" fill="{C["pack"]}"/>'
               f'<clipPath id="{uid}v"><path d="{vest}"/></clipPath><g clip-path="url(#{uid}v)"><path d="{shadow}" fill="{C["pack_sh"]}"/></g>'
               + _p(dd, C['fleece']) +
               f'<clipPath id="{uid}f"><path d="{dd}"/></clipPath><g clip-path="url(#{uid}f)"><path d="{shadow}" fill="{C["fleece_sh"]}"/></g>'
               f'<path d="{dd}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/></g>')
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>')
    out.append('</g>')
    return ''.join(out)


def pack():
    """yellow vest/pack showing behind the shoulder, between head and torso"""
    d = 'M400,500 C400,410 500,360 600,388 C660,404 668,446 620,462 C560,480 490,510 440,560 Z'
    return _p(d, C['pack']) + f'<path d="M440,500 C490,470 540,456 592,446" fill="none" stroke="{C["pack_sh"]}" stroke-width="12" stroke-linecap="round"/>'


def legs(wag=0.0):
    """thin trouser tubes; back leg lies along the hammock, front leg bent at the knee; boots big"""
    out = []
    out.append(_tube('M870,700 C950,704 1020,690 1080,672', C['leg'], 24))
    out.append(boot(1096, 664, -52))
    out.append(_tube('M890,600 C940,560 990,520 1020,512 C1060,520 1090,548 1112,566', C['leg'], 24))
    out.append(boot(1128, 560, -34 + wag))
    return ''.join(out)


def boot(x, y, ang):
    d = ('M-26,-38 C-8,-52 20,-50 30,-34 L38,-8 C66,-8 86,6 84,24 C82,38 66,42 44,42 L-20,42 C-38,42 -42,24 -38,4 Z')
    sh = 'M-34,26 L82,26 C80,38 66,42 44,42 L-20,42 C-32,42 -38,36 -34,26 Z'
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale(1.18)">' + _p(d, C['boot']) +
            f'<path d="{sh}" fill="{C["boot_sh"]}" stroke="{INK}" stroke-width="{LW}" stroke-linejoin="round"/>'
            f'<path d="M-6,-30 L4,-2" stroke="{C["cap_hi"]}" stroke-width="6" stroke-linecap="round" opacity="0.8"/></g>')


def arm(buzz=0.0, glow=1.0):
    """near arm folded on the chest: sleeve from the shoulder, mitten glove holding the phone flat on the chest"""
    out = []
    out.append(_tube('M900,540 C880,510 862,488 842,470', C['suit'], 40))
    out.append(f'<g transform="translate({726 + buzz} {440}) rotate(-14)">')
    out.append(f'<rect x="-70" y="-26" width="140" height="52" rx="12" fill="{C["phone"]}" stroke="{INK}" stroke-width="{LW}"/>')
    out.append(f'<rect x="-58" y="-16" width="116" height="32" rx="6" fill="{C["screen"]}"/>')
    out.append(f'<path d="M-40,6 L-14,-4 L8,4 L36,-8" fill="none" stroke="{C["screen_sh"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
    if glow > 1.01:  # buzzing: three short vibration ticks each side
        for sx in (-1, 1):
            for k in range(2):
                ox = sx * (88 + 18 * k)
                out.append(f'<path d="M{ox},-18 Q{ox + sx * 10},0 {ox},18" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    out.append('</g>')
    gx, gy = 812, 452
    g = f'M{gx - 36},{gy - 34} C{gx - 14},{gy - 54} {gx + 20},{gy - 52} {gx + 34},{gy - 28} C{gx + 46},{gy - 6} {gx + 38},{gy + 22} {gx + 14},{gy + 32} C{gx - 6},{gy + 40} {gx - 28},{gy + 34} {gx - 40},{gy + 18} C{gx - 52},{gy + 4} {gx - 50},{gy - 20} {gx - 36},{gy - 34} Z'
    out.append(_p(g, C['boot']))
    out.append(f'<path d="M{gx - 12},{gy + 26} C{gx + 8},{gy + 26} {gx + 26},{gy + 14} {gx + 34},{gy - 4} C{gx + 40},{gy + 18} {gx + 28},{gy + 34} {gx + 8},{gy + 36} Z" fill="{C["boot_sh"]}"/>')
    out.append(_tube(f'M{gx - 18},{gy - 10} L{gx - 46},{gy - 26}', C['boot'], 24))
    out.append(f'<path d="M{gx - 40},{gy - 30} L{gx - 30},{gy - 24}" stroke="{C["cap_hi"]}" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')
    return ''.join(out)


def svg(eyes='closed', mouth='o', breath=0.0, buzz=0.0, glow=1.0, wag=0.0, head_rot=-22, look=(0, 0),
        width=1300, height=900, only=None, uid='p'):
    layers = {
        'legs': legs(wag),
        'pack': pack(),
        'body': body(breath, uid + 'b'),
        'arm': arm(buzz, glow),
        'head': f'<g transform="rotate({head_rot} {HEAD_C[0] + 80} {HEAD_C[1] + 190}) translate(0 {-6 * breath})">' + head(eyes, mouth, look, uid + 'h') + '</g>',
    }
    order = ['legs', 'pack', 'body', 'arm', 'head']
    if only: order = [o for o in order if o in only]
    inner = ''.join(f'<g id="{k}">{layers[k]}</g>' for k in order)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 1300 900">{inner}</svg>')


def png(path_or_none=None, scale=1.0, **kw):
    import cairosvg, io
    from PIL import Image
    data = cairosvg.svg2png(bytestring=svg(**kw).encode(), output_width=int(1300 * scale), output_height=int(900 * scale))
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    if path_or_none: im.save(path_or_none)
    return im


if __name__ == '__main__':
    import sys
    png(sys.argv[1] if len(sys.argv) > 1 else 'char.png')
