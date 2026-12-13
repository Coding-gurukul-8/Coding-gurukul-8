"""Expressive cartoon developer 'PKG boy' — poses, expressions, props. Draws onto an RGBA PIL image (2x supersampled)."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gen_v2 import S, F, MONOB, SKIN, HAIR, HOOD, HOOD_D, CYAN

JEANS, SHOE = (48, 72, 150), (244, 246, 252)
DARK = (46, 20, 52)

def _limb(d, pts, w, fill):
    d.line(pts, fill=fill, width=int(w), joint="curve")
    for (px, py) in (pts[0], pts[-1]):
        d.ellipse([px - w / 2, py - w / 2, px + w / 2, py + w / 2], fill=fill)

PERIOD = [120]
def loop(freq):
    """nearest angular speed giving a whole number of cycles per loop"""
    return 2 * math.pi * max(1, round(freq * PERIOD[0] / (2 * math.pi))) / PERIOD[0]

def boy3(img, x, y, t, k=1.0, pose=None, legs=True):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if legs:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); lift = (pose or {}).get("jump", 0); w = max(12, 30 - lift) * k * S
        ImageDraw.Draw(sh).ellipse([x * S - w, y * S - 4 * S * k, x * S + w, y * S + 7 * S * k], fill=(2, 3, 14, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S)))
    hands = _draw_boy(layer, x, y, t, k, pose, legs)
    box = layer.getbbox()
    if box:
        box = (max(0, box[0] - 8), max(0, box[1] - 8), min(img.size[0], box[2] + 8), min(img.size[1], box[3] + 8))
        c = layer.crop(box); a = c.getchannel("A")
        edge = Image.new("RGBA", c.size, (20, 10, 48, 255)); edge.putalpha(a.filter(ImageFilter.MaxFilter(5)))
        shade = Image.new("RGBA", c.size, (40, 16, 90, 255))
        moved = ImageChops.offset(a, -5, -3)
        shade.putalpha(ImageChops.subtract(a, moved).point(lambda p: p * 70 // 255))
        rim = Image.new("RGBA", c.size, (125, 240, 255, 255))
        rim.putalpha(ImageChops.subtract(a, ImageChops.offset(a, 3, 2)).point(lambda p: p * 90 // 255))
        edge.alpha_composite(c); edge.alpha_composite(shade); edge.alpha_composite(rim)
        img.alpha_composite(edge, box[:2])
    return hands

SKIN_S, SKIN_H, LIP, BROW = (214, 146, 106), (252, 210, 170), (178, 82, 84), (30, 20, 34)
HAIR_C, HAIR_L, FRAME = (34, 24, 40), (92, 66, 96), (28, 32, 58)
VS = 1.27   # vertical stretch from the old chibi skeleton, so scene hand targets still line up
Q = 3       # extra supersampling for the face

def _smooth(pts, n=8):
    out = []; L = len(pts)
    for i in range(L):
        p0, p1, p2, p3 = (pts[(i + j - 1) % L] for j in range(4))
        for s in range(n):
            u = s / n
            out.append(tuple(.5 * (2 * p1[c] + (p2[c] - p0[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u * u + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * u ** 3) for c in (0, 1)))
    return out

def _taper(d, a, b, wa, wb, fill):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2; cx, cy = math.cos(ang), math.sin(ang)
    d.polygon([(a[0] + cx * wa / 2, a[1] + cy * wa / 2), (b[0] + cx * wb / 2, b[1] + cy * wb / 2), (b[0] - cx * wb / 2, b[1] - cy * wb / 2), (a[0] - cx * wa / 2, a[1] - cy * wa / 2)], fill=fill)
    for p, w in ((a, wa), (b, wb)): d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)

def _head(P, t, k):
    u = k * S * Q; size = int(80 * u); c = size / 2
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = lambda x, y: (c + x * u, c + y * u)
    poly = lambda pts, fill, n=8: d.polygon(_smooth([p(*q) for q in pts], n), fill=fill)
    line = lambda pts, fill, w: d.line([p(*q) for q in pts], fill=fill, width=max(1, int(w * u)), joint="curve")
    oval = lambda x, y, rx, ry, fill: d.ellipse([*p(x - rx, y - ry), *p(x + rx, y + ry)], fill=fill)
    poly([(-19, -8), (-16, -23), (0, -28), (17, -23), (20, -8), (17, 3), (-17, 3)], HAIR_C)
    for sg in (-1, 1): oval(sg * 17.5, 2, 3.4, 5, SKIN); oval(sg * 17.8, 2, 1.5, 2.8, SKIN_S)
    face = [(-17, -8), (-12, -19), (0, -21), (12, -19), (17, -8), (16.4, 6), (12, 16), (5, 22), (0, 23), (-5, 22), (-12, 16), (-16.4, 6)]
    poly(face, SKIN)
    # soft side shading and cheek highlight, clipped to the face
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon(_smooth([p(*q) for q in face]), fill=255)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).ellipse([*p(9, -26), *p(34, 30)], fill=150)
    im.paste(Image.new("RGBA", im.size, SKIN_S + (255,)), (0, 0), ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(3 * u)), mask))
    hl = Image.new("L", im.size, 0); ImageDraw.Draw(hl).ellipse([*p(-14, 1), *p(-5, 10)], fill=170)
    im.paste(Image.new("RGBA", im.size, SKIN_H + (255,)), (0, 0), ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(2.5 * u)), mask))
    d = ImageDraw.Draw(im)
    lx, ly = P["look"]; eyes = P["eyes"]; br, bt = P["brow"]
    if eyes == "open":
        ph = (t % PERIOD[0]) - PERIOD[0] * .63
        if 0 <= ph < 3: eyes = "closed" if 1 <= ph < 2 else "half"
    for sg in (-1, 1):
        ex, ey = sg * 7.6, 0
        if eyes in ("open", "half"):
            open_ = 1.0 if eyes == "open" else .45
            top = [(ex - 4.6 + i * .92, ey - 3.1 * open_ * math.sin(math.pi * i / 10)) for i in range(11)]
            bot = [(ex + 4.6 - i * .92, ey + 2.2 * math.sin(math.pi * i / 10)) for i in range(11)]
            em = Image.new("L", im.size, 0); ImageDraw.Draw(em).polygon([p(*q) for q in top + bot], fill=255)
            eye = Image.new("RGBA", im.size, (250, 248, 246, 255)); ed = ImageDraw.Draw(eye)
            ix, iy = ex + lx * 1.5, ey + ly * 1.0
            for r, col in ((2.7, (44, 26, 20)), (2.2, (112, 66, 38)), (1.2, (18, 10, 14))): ed.ellipse([*p(ix - r, iy - r), *p(ix + r, iy + r)], fill=col)
            ed.ellipse([*p(ix + .5, iy - 1.6), *p(ix + 1.7, iy - .4)], fill=(255, 255, 255))
            im.paste(eye, (0, 0), em); d = ImageDraw.Draw(im)
            line(top, BROW, 1.1); line(bot, SKIN_S, .5)
            line([(ex - 4, -3.9 * open_ - .6), (ex, -4.8 * open_ - .6), (ex + 4, -3.9 * open_ - .6)], SKIN_S, .5)
        elif eyes == "happy": line([(ex - 4.2, 1), (ex - 2, -1.4), (ex, -2), (ex + 2, -1.4), (ex + 4.2, 1)], BROW, 1.3)
        else: line([(ex - 4.2, -.2), (ex, 1.2), (ex + 4.2, -.2)], BROW, 1.2)
        by = -8 - br * 2; inner, outer = ex - sg * 4.6, ex + sg * 5.4
        _taper(d, p(inner, by + bt * 1.6), p(ex + sg * 1, by - 1.1), 2.3 * u, 2.0 * u, BROW)
        _taper(d, p(ex + sg * 1, by - 1.1), p(outer, by - bt * 1.6 + .6), 2.0 * u, .7 * u, BROW)
    # nose
    line([(1.2, 0), (2.2, 6), (3.2, 8.6), (1.6, 10)], SKIN_S, .9); line([(-2.6, 9.4), (-1, 10.4), (1.6, 10)], SKIN_S, .9)
    oval(.4, 7.8, 1.2, 1, SKIN_H)
    # mouth
    m = P["mouth"]; inside = (112, 34, 52)
    if m in ("open", "grin"):
        w, h = (6.6, 7) if m == "grin" else (5.2, 5.6)
        poly([(-w, 13.6), (0, 14.2), (w, 13.6), (w * .6, 13.6 + h * .8), (0, 13.6 + h), (-w * .6, 13.6 + h * .8)], inside)
        poly([(-w * .82, 14.2), (0, 14.6), (w * .82, 14.2), (w * .6, 16.2), (0, 16.6), (-w * .6, 16.2)], (252, 250, 246), 5)
        oval(0, 13 + h * .78, w * .42, 1.2, (214, 104, 112))
        line([(-w, 13.6), (-w * .5, 13.4), (0, 14), (w * .5, 13.4), (w, 13.6)], LIP, 1)
        line([(-w * .6, 13.8 + h * .8), (0, 14.2 + h), (w * .6, 13.8 + h * .8)], LIP, 1.2)
    elif m == "o": oval(0, 16, 2.8, 3.4, LIP); oval(0, 16, 1.7, 2.3, inside)
    else:
        curve = {"smile": [(-6, 14.4), (-3, 16.2), (0, 16.7), (3, 16.2), (6, 14.4)], "smirk": [(-5, 16), (0, 16.6), (3, 15.8), (6.4, 13.6)], "flat": [(-5, 16), (0, 16), (5, 16)]}[m]
        line(curve, LIP, 1.3); line([(-3, 18.6), (0, 19.2), (3, 18.6)], SKIN_S, .8)
    # hair: side-swept fringe with strands
    poly([(-18.4, 1), (-19.6, -12), (-15, -23), (-5, -28.5), (8, -29), (17.5, -23), (20, -12), (18.2, 1), (16, -9), (13, -14.5), (6, -16), (-2, -12.5), (-10, -12), (-15, -9), (-17, -4)], HAIR_C)
    for pts in ([(-13, -16), (-6, -23), (4, -25), (13, -21)], [(-9, -14), (-1, -19), (7, -20)], [(-15, -18), (-9, -25), (0, -27)]):
        line(_smooth_open(pts), HAIR_L, .9)
    # glasses
    for sg in (-1, 1):
        d.rounded_rectangle([*p(sg * 7.8 - 6.4, -5), *p(sg * 7.8 + 6.4, 5.2)], radius=3.6 * u, outline=FRAME, width=int(1.15 * u))
        line([(sg * 14.2, -1.6), (sg * 17.6, -.2)], FRAME, 1.1)
        line([(sg * 7.8 - 4.4, -2), (sg * 7.8 - 1.8, -3.8)], (235, 250, 255), .7)
    line([(-1.5, -1.4), (0, -2.4), (1.5, -1.4)], FRAME, 1.1)
    return im

def _smooth_open(pts):
    return [((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * b[0] + s * s * c[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * b[1] + s * s * c[1])
            for a, b, c in [(pts[0], pts[1], pts[-1])] for s in [i / 12 for i in range(13)]]

def _draw_boy(img, x, y, t, k=1.0, pose=None, legs=True):
    P = dict(arm_r=(65, 80), arm_l=(115, 100), mouth="smile", brow=(0, 0), look=(1.0, 0.0), tilt=0.0, eyes="open",
             lean=0.0, jump=0.0, hr=None, hl=None, wave_fingers=False, foot_tap=False, behind=None)
    P.update(pose or {})
    d = ImageDraw.Draw(img); y0 = y - P["jump"] * k; ln = P["lean"]; u = k * S
    X = lambda dx: (x + dx * k) * S; Y = lambda dy: (y0 + dy * k) * S
    pt = lambda dx, dy: (X(dx), Y(dy))
    bob = .9 * math.sin(t * loop(.2))
    poly = lambda pts, fill: d.polygon(_smooth([pt(*q) for q in pts], 6), fill=fill)
    line = lambda pts, fill, w: d.line([pt(*q) for q in pts], fill=fill, width=max(1, int(w * u)), joint="curve")
    if legs:
        tap = 2.4 * max(0, math.sin(t * loop(.5))) if P["foot_tap"] else 0
        w = P.get("walk")
        for sg, lift in ((-1, 0), (1, tap)):
            if w is not None: lift = 7 * max(0, math.sin(w + (sg > 0) * math.pi))
            _taper(d, pt(sg * 8.5, -64), pt(sg * 10, -35), 16 * u, 12 * u, JEANS)
            _taper(d, pt(sg * 10, -35 - lift * .6), pt(sg * 10.5, -8 - lift), 12 * u, 9.5 * u, JEANS)
            line([(sg * 9, -58), (sg * 10, -36), (sg * 10, -12)], (74, 102, 182), 1)
            poly([(sg * 5, -9 - lift), (sg * 15, -9 - lift), (sg * 23, -4 - lift), (sg * 23, 1 - lift), (sg * 5, 1 - lift)], SHOE)
            line([(sg * 5, .6 - lift), (sg * 22.5, .6 - lift)], CYAN, 2.2)
            line([(sg * 11, -7 - lift), (sg * 16, -4.5 - lift)], (120, 132, 160), 1)
        poly([(-17, -70), (17, -70), (16, -58), (2, -55), (0, -50), (-2, -55), (-16, -58)], JEANS)
    b = bob
    # neck
    _taper(d, pt(ln, -122 + b), pt(ln, -108 + b), 12 * u, 13 * u, SKIN_S)
    # hoodie
    poly([(ln - 8, -117 + b), (ln - 24, -111 + b), (ln - 28, -101 + b), (ln - 20, -86), (ln - 18, -65), (ln, -62), (ln + 18, -65), (ln + 20, -86), (ln + 28, -101 + b), (ln + 24, -111 + b), (ln + 8, -117 + b), (ln, -115 + b)], HOOD)
    line([(ln - 17, -66), (ln, -63.5), (ln + 17, -66)], HOOD_D, 5)
    line([(ln - 12, -116 + b), (ln - 8, -108 + b), (ln, -105 + b), (ln + 8, -108 + b), (ln + 12, -116 + b)], HOOD_D, 5)
    line([(ln - 13, -68), (ln - 9, -80), (ln + 9, -80), (ln + 13, -68)], HOOD_D, 1.6)
    for sg in (-1, 1):
        line([(ln + sg * 4, -105 + b), (ln + sg * 5, -92 + b)], (226, 232, 240), 1.3)
        line([(ln + sg * 19, -104 + b), (ln + sg * 16, -90 + b)], HOOD_D, 1.2)
    d.text(pt(ln, -88 + b), "</>", font=F(MONOB, 8 * k), fill=CYAN + (255,), anchor="mm")
    # head, tilted around the base of the neck
    H = _head(P, t, k); c = H.size[0] / 2
    H = H.rotate(-P["tilt"], resample=Image.BICUBIC, center=(c, c + 22 * u * Q))
    H = H.resize((H.size[0] // Q, H.size[1] // Q), Image.LANCZOS)
    head_px = pt(ln, -141 + b); img.alpha_composite(H, (int(head_px[0] - H.size[0] / 2), int(head_px[1] - H.size[1] / 2)))
    d = ImageDraw.Draw(img)
    hands = {}; local = {}
    for side, key, prop in ((1, "arm_r", P["hr"]), (-1, "arm_l", P["hl"])):
        L = 25 * 1.24; sx, sy = side * 21 + ln, -105 + b; spec = P[key]
        if spec[0] in ("ik", "follow", "at"):
            if spec[0] == "at": tx, ty = spec[1], spec[2]
            elif spec[0] == "ik": tx, ty, bend = spec[1] * 1.05, spec[2] * VS, spec[3]
            else: ox, oy = local["arm_r"]; tx, ty, bend = ox + spec[1], oy + spec[2] * VS, spec[3]
            dist = min(max(math.hypot(tx - sx, ty - sy), 8), 2 * L - .5); base = math.atan2(ty - sy, tx - sx)
            A = math.acos(max(-1, min(1, dist / (2 * L)))); a1 = max((base - A, base + A), key=lambda q: side * math.cos(q))
            ex_, ey_ = sx + L * math.cos(a1), sy + L * math.sin(a1); a2 = math.atan2(ty - ey_, tx - ex_)
        else: a1, a2 = math.radians(spec[0]), math.radians(spec[1])
        ex_, ey_ = sx + L * math.cos(a1), sy + L * math.sin(a1); hx_, hy_ = ex_ + L * math.cos(a2), ey_ + L * math.sin(a2)
        local[key] = (hx_, hy_)
        wx, wy = hx_ - 6 * math.cos(a2), hy_ - 6 * math.sin(a2)
        _taper(d, pt((sx + ex_) / 2, (sy + ey_) / 2), pt(ex_, ey_), 13.6 * u, 12 * u, HOOD_D)
        _taper(d, pt(ex_, ey_), pt(wx, wy), 12 * u, 9.5 * u, HOOD_D)
        _taper(d, pt(sx, sy), pt(ex_, ey_), 13 * u, 10.5 * u, HOOD)
        _taper(d, pt(ex_, ey_), pt(wx, wy), 10.5 * u, 8 * u, HOOD)
        line([(ex_ - 3, ey_), (ex_ + 2, ey_ + 2)], HOOD_D, 1.2)
        _taper(d, pt(wx - 2.5 * math.cos(a2), wy - 2.5 * math.sin(a2)), pt(wx, wy), 8.6 * u, 8.6 * u, HOOD_D)
        _taper(d, pt(wx + 1.5 * math.cos(a2), wy + 1.5 * math.sin(a2)), pt(hx_, hy_), 6 * u, 9 * u, SKIN)
        spread = P["wave_fingers"] and side == 1
        for i, ln_f in enumerate((5.6, 6.8, 6.4, 5)):
            off = (i - 1.5) * 2.4; bx_, by_ = hx_ - off * math.sin(a2), hy_ + off * math.cos(a2)
            fa = a2 + math.radians((i - 1.5) * (15 if spread else 4)); L_f = ln_f if spread else ln_f * .6
            _taper(d, pt(bx_, by_), pt(bx_ + L_f * math.cos(fa), by_ + L_f * math.sin(fa)), 2.7 * u, 2.2 * u, SKIN)
        ta = a2 - side * math.radians(62)
        _taper(d, pt(hx_ - 2 * math.cos(a2), hy_ - 2 * math.sin(a2)), pt(hx_ + 6 * math.cos(ta), hy_ + 6 * math.sin(ta)), 3.6 * u, 2.5 * u, SKIN_H)
        hands[key] = (X(hx_), Y(hy_), math.degrees(a2))
        if prop: prop(img, X(hx_), Y(hy_), math.degrees(a2), k); d = ImageDraw.Draw(img)
    hands["head"] = head_px; hands["shoulder_l"] = pt(-21 + ln, -105 + b); hands["shoulder_r"] = pt(21 + ln, -105 + b)
    return hands

# ----------------------------------------------------------------- small shared props
def sparkle(d, x, y, r, col=(255, 255, 255, 255)):
    d.polygon([(x, y - r), (x + r * .28, y - r * .28), (x + r, y), (x + r * .28, y + r * .28), (x, y + r), (x - r * .28, y + r * .28), (x - r, y), (x - r * .28, y - r * .28)], fill=col)

def lightbulb(img, cx, cy, scale, glow=1.0):
    from PIL import ImageFilter
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); r = 22 * scale * S
    gd.ellipse([cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8], fill=(253, 224, 71, int(120 * glow)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * S)))
    d = ImageDraw.Draw(img); R = 11 * scale * S
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(254, 240, 138, 255), outline=(250, 204, 21, 255), width=int(1.6 * S))
    d.rectangle([cx - R * .5, cy + R * .8, cx + R * .5, cy + R * 1.5], fill=(148, 163, 184, 255))
    for a in range(-60, 61, 30):
        ar = math.radians(a - 90); d.line([cx + math.cos(ar) * R * 1.5, cy + math.sin(ar) * R * 1.5, cx + math.cos(ar) * R * 2.0, cy + math.sin(ar) * R * 2.0], fill=(253, 224, 71, 255), width=int(2 * S))
