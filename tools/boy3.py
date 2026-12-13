"""Expressive cartoon developer 'PKG boy' — poses, expressions, props. Draws onto an RGBA PIL image (2x supersampled)."""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gen_v2 import S, F, MONOB, SKIN, HAIR, HOOD, HOOD_D, CYAN

JEANS, SHOE = (46, 86, 148), (246, 244, 240)
DARK = (46, 20, 52)

def _limb(d, pts, w, fill):
    d.line(pts, fill=fill, width=int(w), joint="curve")
    for (px, py) in (pts[0], pts[-1]):
        d.ellipse([px - w / 2, py - w / 2, px + w / 2, py + w / 2], fill=fill)

import numpy as np
_rng = np.random.default_rng(7)
_weave = _rng.normal(0, 9, (256, 256))
_weave = (_weave + np.roll(_weave, 1, 0)) / 1.6 + 5 * ((np.indices((256, 256)).sum(0) // 3) % 2) - 2.5   # twill lines

def _fabric(c, ox, oy):
    """grain on cloth only (cool-toned pixels), anchored to the character so it never shimmers"""
    px = np.array(c).astype(float)
    ys = (np.arange(px.shape[0]) - oy) % 256; xs = (np.arange(px.shape[1]) - ox) % 256
    cloth = (px[..., 2] > px[..., 0] + 22) & (px[..., 2] < 225)
    px[..., :3] += 0 * (_weave[np.ix_(ys, xs)] * cloth)[..., None]
    return Image.fromarray(np.clip(px, 0, 255).astype("uint8"), "RGBA")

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
        c = _fabric(layer.crop(box), int(x * S) - box[0], int(y * S) - box[1]); a = c.getchannel("A")
        edge = Image.new("RGBA", c.size, (20, 10, 48, 255)); edge.putalpha(a.filter(ImageFilter.MaxFilter(5)))
        edge.putalpha(a.filter(ImageFilter.MaxFilter(3)).point(lambda v: v * 170 // 255)); edge.alpha_composite(c)
        img.alpha_composite(edge, box[:2])
    return hands

SKIN_S, SKIN_H, LIP, BROW = (178, 112, 82), (240, 190, 148), (156, 78, 76), (30, 20, 24)
HAIR_C, HAIR_L, FRAME = (32, 22, 26), (98, 70, 58), (38, 38, 48)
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

# ------------------------------------------------------------- volume renderer
from scipy.ndimage import distance_transform_edt, gaussian_filter
LIGHT = np.array([-.5, -.62, .6]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + (0, 0, 1); HALF /= np.linalg.norm(HALF)

def _dome(m, r):
    dist = distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
    t = np.minimum(dist / r, 1)
    return gaussian_filter(r * np.sqrt(t * (2 - t)), max(.8, r * .16))

def _light(h, base, spec=.08, shine=20, warm=False):
    gy, gx = np.gradient(h); n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = n @ LIGHT; wrap = np.clip((lam + .35) / 1.35, 0, 1)[..., None]
    shadow = np.array([.70, .52, .50] if warm else [.36, .32, .52])
    lit = np.array([1.14, 1.09, 1.03])
    col = np.array(base, float) * (shadow + (lit - shadow) * wrap ** 1.15)
    col += 255 * spec * (np.clip(n @ HALF, 0, 1) ** shine)[..., None]
    rim = np.clip(1 - n[..., 2], 0, 1) ** 2 * np.clip(n[..., 0], 0, 1)
    return col + rim[..., None] * np.array([40, 110, 150])

def _rgba(col, alpha): return Image.fromarray(np.dstack((np.clip(col, 0, 255), alpha)).astype("uint8"), "RGBA")

def vol(img, box, paint, color, r, grooves=(), spec=.07, shine=18, warm=False, cast=0):
    """paint(ImageDraw, offset) draws a silhouette mask; it is inflated into a rounded solid and lit"""
    x0, y0 = int(box[0]) - 4, int(box[1]) - 4; w, hh = int(box[2]) - x0 + 5, int(box[3]) - y0 + 5
    mk = Image.new("L", (w * 2, hh * 2), 0); paint(ImageDraw.Draw(mk), (x0, y0)); mk = mk.resize((w, hh), Image.LANCZOS)
    m = np.array(mk) / 255.0
    if m.max() == 0 or x0 + w <= 0 or y0 + hh <= 0 or x0 >= img.size[0] or y0 >= img.size[1]: return
    h = _dome(m > .5, r)
    if grooves:
        g = Image.new("L", (w, hh), 0); gd = ImageDraw.Draw(g)
        for pts, wd, depth in grooves: gd.line([(px - x0, py - y0) for px, py in pts], fill=int(depth), width=max(1, int(wd)), joint="curve")
        h = h - gaussian_filter(np.array(g, float), r * .12 + 1) / 255 * r * .9
    if cast:
        sh = Image.new("RGBA", (w, hh), (10, 4, 28, 0)); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(cast)).point(lambda p: p * 130 // 255))
        under = Image.new("RGBA", img.size, (0, 0, 0, 0)); under.paste(sh, (x0 + cast // 2, y0 + cast))
        under.putalpha(ImageChops.multiply(under.getchannel("A"), img.getchannel("A"))); img.alpha_composite(under)
    img.alpha_composite(_rgba(_light(h, color, spec, shine, warm), m * 255), (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))

def capsules(img, segs, color, **kw):
    """segs = [(a, b, width_a, width_b)] in pixels, merged into one rounded solid"""
    pts = [(p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2) for a, b, wa, wb in segs for p, w in ((a, wa), (b, wb))]
    box = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[2] for p in pts), max(p[3] for p in pts))
    def paint(d, o):
        for a, b, wa, wb in segs: _taper(d, ((a[0] - o[0]) * 2, (a[1] - o[1]) * 2), ((b[0] - o[0]) * 2, (b[1] - o[1]) * 2), wa * 2, wb * 2, 255)
    kw.setdefault("r", max(w for s in segs for w in s[2:]) / 2)
    vol(img, box, paint, color, **kw)

def shape(img, pts, color, r, **kw):
    q = _smooth(pts, 6); xs = [p[0] for p in q]; ys = [p[1] for p in q]
    vol(img, (min(xs), min(ys), max(xs), max(ys)), lambda d, o: d.polygon([((a - o[0]) * 2, (b - o[1]) * 2) for a, b in q], fill=255), color, r, **kw)

_HEADS = {}

def _head(P, t, k):
    eyes = P["eyes"]
    if eyes == "open":
        ph = (t % PERIOD[0]) - PERIOD[0] * .63
        if 0 <= ph < 3: eyes = "closed" if 1 <= ph < 2 else "half"
    lx, ly = [round(v * 4) / 4 for v in P["look"]]; br, bt = [round(v * 4) / 4 for v in P["brow"]]; m = P["mouth"]
    key = (eyes, lx, ly, br, bt, m, round(k, 2))
    if key in _HEADS: return _HEADS[key]
    u = k * S * Q; size = int(72 * u); c = size / 2
    p = lambda x, y: (c + x * u, c + y * u)
    yy, xx = (np.mgrid[0:size, 0:size] - c) / u
    g = lambda x, y, sx, sy: np.exp(-(((xx - x) / sx) ** 2 + ((yy - y) / sy) ** 2))
    def mask(pts, n=10):
        mk = Image.new("L", (size, size), 0); ImageDraw.Draw(mk).polygon(_smooth([p(*q) for q in pts], n), fill=255); return mk
    def solid(mk, base, r, extra=0, **kw):
        a = np.array(mk) / 255.0; h = (_dome(a > .5, r * u) / u + extra) * u
        return _rgba(_light(h, base, **kw), a * 255)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    def over(layer): im.alpha_composite(layer)
    def soft(x, y, rx, ry, col, alpha, clip):
        a = np.clip(g(x, y, rx, ry) * alpha, 0, 255) * (np.array(clip) / 255.0)
        over(_rgba(np.ones((size, size, 3)) * col, a))
    def strokes(seq, blur=0):
        lay = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for pts, col, w in seq: d.line([p(*q) for q in pts], fill=col, width=max(1, int(w * u)), joint="curve")
        over(lay.filter(ImageFilter.GaussianBlur(blur * u)) if blur else lay)
    bez = lambda a, b, cc: [((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * b[0] + s * s * cc[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * b[1] + s * s * cc[1]) for s in [i / 14 for i in range(15)]]
    rng = np.random.default_rng(3)
    # back hair and ears
    over(solid(mask([(-17.5, -6), (-17, -22), (0, -28), (17, -22), (17.5, -6), (15, 6), (-15, 6)]), (40, 27, 26), 9))
    for sg in (-1, 1):
        over(solid(mask([(sg * 15, -3), (sg * 19.4, -3.5), (sg * 19.6, 2), (sg * 17, 7), (sg * 15, 6)]), (242, 194, 160), 2.4, warm=True))
        strokes([(bez((sg * 16.2, -1.5), (sg * 19, -1), (sg * 16.4, 4)), (150, 84, 66, 170), .7)], .25)
    # face: one height field with brow ridge, sockets, nose, cheeks, lips and chin
    face = [(-16.2, -9), (-12, -19), (0, -21), (12, -19), (16.2, -9), (15.8, 3), (13.4, 12), (7.6, 19.6), (3, 22.4), (0, 22.8), (-3, 22.4), (-7.6, 19.6), (-13.4, 12), (-15.8, 3)]
    fm = mask(face)
    relief = (1.5 * g(-7.4, -5.6, 5.5, 1.9) + 1.5 * g(7.4, -5.6, 5.5, 1.9) - 2.1 * g(-7.2, .2, 4.6, 3) - 2.1 * g(7.2, .2, 4.6, 3)
              + 2.4 * g(0, 2.5, 1.7, 6.5) + 2.7 * g(0, 7.6, 2.3, 2.1) + 1.1 * g(-2.6, 8.4, 1.4, 1.3) + 1.1 * g(2.6, 8.4, 1.4, 1.3)
              + .9 * g(-10, 6, 4.5, 3.5) + .9 * g(10, 6, 4.5, 3.5) + .9 * g(0, 13.6, 3.8, 1.1) + 1.0 * g(0, 16.6, 3.4, 1.2) - .9 * g(0, 18.8, 4, 1) + 1.4 * g(0, 21, 3.6, 2.2))
    over(solid(fm, (246, 202, 170), 13, relief, spec=.10, shine=14, warm=True))
    for sg in (-1, 1): soft(sg * 9.6, 7.2, 4.2, 3, (232, 122, 116), 48, fm); soft(sg * 7.3, -1.6, 4.4, 2.6, (176, 112, 100), 26, fm)
    soft(0, 8.4, 2.4, 2, (210, 96, 80), 55, fm); soft(0, 19, 10, 5, (160, 128, 134), 16, fm); soft(0, 11.6, 5, 1.4, (170, 130, 130), 12, fm)
    # nostrils and nose base
    strokes([(bez((-3.4, 8), (-3.6, 10), (-1.8, 9.8)), (140, 74, 60, 190), .65), (bez((3.4, 8), (3.6, 10), (1.8, 9.8)), (140, 74, 60, 190), .65),
             (bez((-1.4, 10.2), (0, 11), (1.4, 10.2)), (150, 84, 66, 130), .7)], .18)
    # eyes
    for sg in (-1, 1):
        ex, ey = sg * 7.3, .1
        if eyes in ("open", "half"):
            o = 1 if eyes == "open" else .45
            top = bez((ex - 4.1, ey + .2), (ex - .4 * sg, ey - 4.6 * o), (ex + 4.1, ey)); bot = bez((ex + 4.1, ey), (ex, ey + 3), (ex - 4.1, ey + .2))
            em = Image.new("L", (size, size), 0); ImageDraw.Draw(em).polygon([p(*q) for q in top + bot], fill=255)
            top = [(ex + (a - ex) * 1.08, ey + (b_ - ey) * 1.12) for a, b_ in top]; bot = [(ex + (a - ex) * 1.08, ey + (b_ - ey) * 1.12) for a, b_ in bot]
            em = Image.new("L", (size, size), 0); ImageDraw.Draw(em).polygon([p(*q) for q in top + bot], fill=255)
            eye = Image.new("RGBA", (size, size), (236, 232, 230, 255)); ed = ImageDraw.Draw(eye)
            ix, iy = ex + lx * 1.3, ey - .1 + ly * .8
            for r, col in ((2.35, (38, 22, 18)), (2.0, (104, 62, 36)), (1.45, (138, 86, 46)), (.95, (16, 9, 10))): ed.ellipse([*p(ix - r, iy - r), *p(ix + r, iy + r)], fill=col + (255,))
            ed.ellipse([*p(ix - 1.35, iy - 1.45), *p(ix - .35, iy - .5)], fill=(255, 255, 255, 255)); ed.ellipse([*p(ix + .6, iy + .6), *p(ix + 1.1, iy + 1.1)], fill=(230, 214, 200, 255))
            lid = Image.new("L", (size, size), 0); ImageDraw.Draw(lid).line([p(*q) for q in top], fill=150, width=int(2.4 * u))
            eye.paste((80, 48, 52, 255), (0, 0), lid.filter(ImageFilter.GaussianBlur(.6 * u)))
            eye.putalpha(em.filter(ImageFilter.GaussianBlur(.08 * u))); over(eye)
            strokes([(top, (34, 18, 18, 255), .85), (bot, (158, 96, 78, 170), .4), (bez((ex - 4, ey - 2.6 * o - .9), (ex, ey - 6 * o - .6), (ex + 4, ey - 2.6 * o - .9)), (158, 94, 72, 190), .45)])
            strokes([([(ex + sg * 3.4, ey - 1 * o), (ex + sg * 4.9, ey - 1.8 * o)], (34, 18, 18, 230), .45)])
        else:
            arc = bez((ex - 4, ey + 1), (ex, ey - 3.4), (ex + 4, ey + 1)) if eyes == "happy" else bez((ex - 4, ey), (ex, ey + 2.2), (ex + 4, ey))
            strokes([(arc, (44, 22, 22, 255), .9)])
        # eyebrows made of individual hairs
        by = -7.2 - br * 1.8; inner, mid, outer = (ex - sg * 4.3, by + bt * 1.5 + .5), (ex + sg * .6, by - 1.6), (ex + sg * 5.2, by - bt * 1.4 + .6)
        upper = bez(inner, (mid[0], mid[1] - 1.1), outer); lower = bez(outer, (mid[0], mid[1] + .5), (inner[0], inner[1] + 1.7))
        lay = Image.new("RGBA", (size, size), (58, 36, 30, 255)); lay.putalpha(mask(upper + lower, 4).filter(ImageFilter.GaussianBlur(.18 * u))); over(lay)
    # mouth
    lip_u, lip_l, inside = (164, 82, 76, 255), (188, 102, 94, 255), (70, 24, 30, 255)
    def fill(pts, col): 
        lay = Image.new("RGBA", (size, size), col); lay.putalpha(mask(pts, 6)); over(lay)
    if m in ("grin", "open"):
        w, h = (6.2, 5.4) if m == "grin" else (4.6, 4.8)
        fill([(-w, 13.8), (-w * .5, 13.2), (0, 13.6), (w * .5, 13.2), (w, 13.8), (w * .6, 13.8 + h * .75), (0, 13.8 + h), (-w * .6, 13.8 + h * .75)], inside)
        fill([(-w * .86, 14.1), (0, 14.3), (w * .86, 14.1), (w * .66, 15.9), (0, 16.3), (-w * .66, 15.9)], (244, 238, 230, 255))
        fill([(-w * .45, 13.6 + h * .82), (0, 13.2 + h * .62), (w * .45, 13.6 + h * .82), (0, 13.8 + h * .96)], (188, 84, 92, 255))
        strokes([([(-w, 13.8), (-w * .5, 12.9), (0, 13.4), (w * .5, 12.9), (w, 13.8)], lip_u, 1.1), (bez((-w * .8, 14.6 + h * .66), (0, 15.6 + h * 1.12), (w * .8, 14.6 + h * .66)), lip_l, 1.5)], .1)
    elif m == "o":
        over(solid(mask([(0, 12.4), (3.2, 15.6), (0, 19.2), (-3.2, 15.6)]), (176, 90, 84), 2, warm=True)); fill([(0, 14), (1.8, 15.8), (0, 17.6), (-1.8, 15.8)], inside)
    else:
        lift = {"smile": 1.2, "smirk": .6, "flat": 0}[m]; tl = 14.9 - lift; tr = 14.9 - (lift * 2.4 if m == "smirk" else lift)
        fill([(-5.8, tl), (-2.4, 13.6), (-.9, 13.3), (0, 13.9), (.9, 13.3), (2.4, 13.6), (5.8, tr), (2, 15.4), (-2, 15.4)], lip_u)
        fill([(-5.4, tl + .2), (-2, 15.2), (2, 15.2), (5.4, tr + .2), (3, 17.2), (0, 17.8), (-3, 17.2)], lip_l)
        strokes([([(-6.1, tl - .2), (-3, 15), (0, 15.3), (3, 15), (6.1, tr - .2)], (112, 46, 48, 255), .6)])
    soft(0, 16.6, 2.2, .8, (255, 205, 190), 85, fm)
    # hair: lit volume plus hundreds of swept strands
    hair = [(-16.6, 1), (-18.6, -11), (-16.4, -21), (-10, -27.5), (-1, -31), (9, -31.5), (16, -26.5), (18.8, -16), (16.8, 1), (15.2, -8), (13.2, -13.5), (8, -15.8), (0, -13.4), (-8, -13.2), (-13.8, -10.6), (-15.2, -5)]
    hm = mask(hair)
    sh = Image.new("RGBA", (size, size), (150, 90, 80, 0)); sh.putalpha(ImageChops.multiply(ImageChops.offset(hm, 0, int(2 * u)).filter(ImageFilter.GaussianBlur(1.2 * u)), fm).point(lambda v: v * 95 // 255)); over(sh)
    over(solid(hm, (48, 31, 27), 9, 2.2 * g(3, -23, 11, 6), spec=.10, shine=10))
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def lock(a_, b_, c_, width, col):
        pts = bez(a_, b_, c_); side1, side2 = [], []
        for i, q in enumerate(pts):
            n0, n1 = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; dx, dy = n1[0] - n0[0], n1[1] - n0[1]; L = math.hypot(dx, dy) or 1
            w = width * math.sin(math.pi * (i + .6) / (len(pts) + .2)) / 2
            side1.append(p(q[0] - dy / L * w, q[1] + dx / L * w)); side2.append(p(q[0] + dy / L * w, q[1] - dx / L * w))
        d.polygon(side1 + side2[::-1], fill=col)
    dark, mid_, hi = (30, 19, 17, 235), (78, 50, 40, 235), (132, 90, 68, 215)
    for a_, b_, c_ in [((-13, -13), (-9, -26), (6, -29)), ((-8, -14), (0, -26), (14, -24)), ((-2, -14), (8, -22), (16.5, -17)), ((-15, -14), (-15, -24), (-5, -28.5)), ((5, -15), (13, -19), (17, -9))]:
        lock(a_, b_, c_, 3.6, dark); lock((a_[0] + .4, a_[1] - 1.6), (b_[0], b_[1] - 1.6), (c_[0] - .6, c_[1] - 1.4), 2.5, mid_)
    for a_, b_, c_ in [((-10, -19), (-5, -27), (5, -28)), ((-3, -20), (4, -25.5), (11, -23)), ((-13, -18), (-13, -23), (-8, -26))]:
        lock(a_, b_, c_, 1.3, hi)
    lay = lay.filter(ImageFilter.GaussianBlur(.22 * u)); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), hm)); over(lay)
    strokes([(bez((-15.8, -10 + i), (-17.5, -4 + i), (-15.6, 1 + i * .4)), (36, 22, 20, 190), .35) for i in range(3)] +
            [(bez((15.8, -10 + i), (17.5, -4 + i), (15.6, 1 + i * .4)), (36, 22, 20, 190), .35) for i in range(3)])
    # glasses: thin metal frame, soft shadow and lens glint
    def frames(col, w, dy=0):
        lay = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for sg in (-1, 1):
            d.rounded_rectangle([*p(sg * 7.4 - 5.9, -4.3 + dy), *p(sg * 7.4 + 5.9, 4.7 + dy)], radius=3.9 * u, outline=col, width=max(1, int(w * u)))
            d.line([p(sg * 13.2, -1.6 + dy), p(sg * 16.6, -.6 + dy)], fill=col, width=max(1, int(w * u)))
        d.line([p(-1.6, -1.2 + dy), p(0, -2 + dy), p(1.6, -1.2 + dy)], fill=col, width=max(1, int(w * u)), joint="curve"); return lay
    shd = frames((110, 56, 46, 100), .9, 1.1).filter(ImageFilter.GaussianBlur(.5 * u)); shd.putalpha(ImageChops.multiply(shd.getchannel("A"), fm)); over(shd)
    over(frames((34, 32, 40, 255), .72))
    strokes([([(sg * 7.4 - 4.2, -1.6), (sg * 7.4 - 2, -3.3)], (255, 255, 255, 120), .55) for sg in (-1, 1)])
    _HEADS[key] = im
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
    px = lambda pts: [pt(*q) for q in pts]
    if legs:
        tap = 2.4 * max(0, math.sin(t * loop(.5))) if P["foot_tap"] else 0
        w = P.get("walk")
        for sg, lift in ((-1, 0), (1, tap)):
            if w is not None: lift = 7 * max(0, math.sin(w + (sg > 0) * math.pi))
            knee = pt(sg * 9.6, -35 - lift * .6)
            capsules(img, [(pt(sg * 8, -64), knee, 16 * u, 12.6 * u), (knee, pt(sg * 10.4, -8 - lift), 12.4 * u, 9.6 * u)], JEANS, spec=.03,
                     grooves=[(px([(sg * 5, -38), (sg * 10, -34), (sg * 15, -37)]), 1.4 * u, 120), (px([(sg * 7, -13), (sg * 13, -11)]), 1.3 * u, 110), (px([(sg * 3, -58), (sg * 11, -52)]), 1.2 * u, 90)])
            shape(img, px([(sg * 5.6, -11 - lift), (sg * 14.6, -11 - lift), (sg * 18, -7 - lift), (sg * 23, -4.6 - lift), (sg * 23.4, .4 - lift), (sg * 14, 1.6 - lift), (sg * 5, .4 - lift)]), SHOE, 5 * u, spec=.16)
            line([(sg * 5.4, -.4 - lift), (sg * 23, -.6 - lift)], (150, 152, 166), 1.5)
            for i in range(3): line([(sg * (10 + i * 2.6), -9.4 - lift + i * 1.5), (sg * (13.4 + i * 2.6), -8 - lift + i * 1.5)], (92, 98, 122), .8)
        shape(img, px([(-17, -71), (17, -71), (16, -58), (3, -54), (0, -57), (-3, -54), (-16, -58)]), JEANS, 7 * u, spec=.03)
        d = ImageDraw.Draw(img)
    b = bob
    capsules(img, [(pt(ln, -123 + b), pt(ln, -108 + b), 11.6 * u, 13.4 * u)], (232, 182, 148), warm=True)
    torso = [(ln - 7, -117 + b), (ln - 19, -113 + b), (ln - 26.5, -105 + b), (ln - 22, -94 + b), (ln - 17.5, -84), (ln - 18.5, -66), (ln - 9, -63), (ln, -64), (ln + 9, -63), (ln + 18.5, -66), (ln + 17.5, -84), (ln + 22, -94 + b), (ln + 26.5, -105 + b), (ln + 19, -113 + b), (ln + 7, -117 + b), (ln, -112 + b)]
    fold = lambda pts, wd, dp: (px([(ln + a_, c_) for a_, c_ in pts]), wd * u, dp)
    shape(img, px(torso), HOOD, 17 * u, spec=.045, grooves=[fold([(-18, -96), (-11, -89), (-8, -84)], 1.6, 105), fold([(18, -96), (12, -88)], 1.6, 105), fold([(-16, -73), (-7, -76), (0, -73)], 1.5, 80),
          fold([(-13, -69), (-9, -81), (9, -81), (13, -69)], 1.1, 120), fold([(-17.5, -68.5), (0, -68), (17.5, -68.5)], 1.2, 140), fold([(4, -75), (16, -78)], 1.3, 70)])
    for i in range(-8, 9): line([(ln + i * 2.1, -67.6), (ln + i * 2.1, -63.8)], HOOD_D, .7)
    # folded hood collar
    capsules(img, [(pt(ln - 11, -116 + b), pt(ln - 6, -108.5 + b), 6 * u, 6.6 * u), (pt(ln - 6, -108.5 + b), pt(ln, -106.5 + b), 6.6 * u, 6 * u),
                   (pt(ln, -106.5 + b), pt(ln + 6, -108.5 + b), 6 * u, 6.6 * u), (pt(ln + 6, -108.5 + b), pt(ln + 11, -116 + b), 6.6 * u, 6 * u)], (108, 90, 170), r=3.4 * u, cast=int(2 * u))
    d = ImageDraw.Draw(img)
    for sg in (-1, 1):
        cord = [(ln + sg * 3.6, -105 + b), (ln + sg * 5, -98 + b), (ln + sg * 4.6, -90 + b)]
        d.line([pt(a_ + .9, c_ + .9) for a_, c_ in cord], fill=(30, 22, 62, 170), width=int(1.5 * u), joint="curve")
        line(cord, (232, 230, 238), 1.2); line([cord[-1], (cord[-1][0], cord[-1][1] + 3)], (160, 168, 186), 2)
    d.text(pt(ln, -88 + b), "</>", font=F(MONOB, 7.4 * k), fill=(125, 224, 240, 255), anchor="mm")
    # head, tilted around the base of the neck
    H = _head(P, t, k); c = H.size[0] / 2
    H = H.rotate(-P["tilt"], resample=Image.BICUBIC, center=(c, c + 22 * u * Q))
    H = H.resize((int(H.size[0] * 1.08 / Q), int(H.size[1] * 1.08 / Q)), Image.LANCZOS)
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
        capsules(img, [(pt(sx - side * 1.5, sy), pt(ex_, ey_), 13.4 * u, 10.8 * u), (pt(ex_, ey_), pt(wx, wy), 10.8 * u, 8.6 * u)], HOOD, spec=.045, cast=int(2.6 * u),
                 grooves=[([pt(ex_ - 4, ey_ - 1), pt(ex_ + 1, ey_ + 1.6), pt(ex_ + 4, ey_ - 1)], 1.2 * u, 120)])
        capsules(img, [(pt(wx - 3 * math.cos(a2), wy - 3 * math.sin(a2)), pt(wx + .4 * math.cos(a2), wy + .4 * math.sin(a2)), 8.8 * u, 8.4 * u)], HOOD_D)
        spread = P["wave_fingers"] and side == 1
        segs = [(pt(wx + math.cos(a2), wy + math.sin(a2)), pt(hx_, hy_), 5.8 * u, 8.6 * u)]
        for i, ln_f in enumerate((5.6, 6.8, 6.4, 5)):
            off = (i - 1.5) * 2.3; bx_, by_ = hx_ - off * math.sin(a2), hy_ + off * math.cos(a2)
            fa = a2 + math.radians((i - 1.5) * (15 if spread else 4)); L_f = ln_f if spread else ln_f * .6
            segs.append((pt(bx_, by_), pt(bx_ + L_f * math.cos(fa), by_ + L_f * math.sin(fa)), 2.8 * u, 2.3 * u))
        ta = a2 - side * math.radians(62)
        segs.append((pt(hx_ - 2 * math.cos(a2), hy_ - 2 * math.sin(a2)), pt(hx_ + 6 * math.cos(ta), hy_ + 6 * math.sin(ta)), 3.8 * u, 2.7 * u))
        capsules(img, segs, (244, 200, 168), r=3 * u, warm=True, spec=.08,
                 grooves=[([pt(hx_ - off * math.sin(a2), hy_ + off * math.cos(a2)), pt(hx_ - off * math.sin(a2) + 5 * math.cos(a2), hy_ + off * math.cos(a2) + 5 * math.sin(a2))], .55 * u, 90) for off in (-2.3, 0, 2.3)])
        d = ImageDraw.Draw(img)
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
