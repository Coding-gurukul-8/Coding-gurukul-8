"""Expressive cartoon developer 'PKG boy' — poses, expressions, props. Draws onto an RGBA PIL image (2x supersampled)."""
import math
from PIL import Image, ImageDraw
from gen_v2 import S, F, MONOB, SKIN, HAIR, HOOD, HOOD_D, CYAN

JEANS, SHOE = (48, 72, 150), (244, 246, 252)
DARK = (46, 20, 52)

def _limb(d, pts, w, fill):
    d.line(pts, fill=fill, width=int(w), joint="curve")
    for (px, py) in (pts[0], pts[-1]):
        d.ellipse([px - w / 2, py - w / 2, px + w / 2, py + w / 2], fill=fill)

def boy3(img, x, y, t, k=1.0, pose=None, legs=True):
    P = dict(arm_r=(65, 80), arm_l=(115, 100), mouth="smile", brow=(0, 0), look=(1.0, 0.0), tilt=0.0, eyes="open",
             lean=0.0, jump=0.0, hr=None, hl=None, wave_fingers=False, foot_tap=False, behind=None)
    P.update(pose or {})
    d = ImageDraw.Draw(img); y0 = y - P["jump"] * k; ln = P["lean"]
    X = lambda dx: (x + dx * k) * S; Y = lambda dy: (y0 + dy * k) * S
    bob = 1.1 * math.sin(t * .2)
    def rr(a, b, c, e, r, fill): d.rounded_rectangle([X(a), Y(b), X(c), Y(e)], radius=r * k * S, fill=fill)
    # legs / shoes
    if legs:
        tap = 2.2 * max(0, math.sin(t * .5)) if P["foot_tap"] else 0
        rr(-16, -50, -2.5, -9, 4, JEANS); rr(2.5, -50, 16, -9, 4, JEANS)
        d.ellipse([X(-22), Y(-11), X(-1), Y(3)], fill=SHOE); d.ellipse([X(1), Y(-11 - tap), X(22), Y(3 - tap)], fill=SHOE)
        d.rectangle([X(-21), Y(-1.5), X(-2), Y(1.2)], fill=CYAN); d.rectangle([X(2), Y(-1.5 - tap), X(21), Y(1.2 - tap)], fill=CYAN)
    # headphones band + hood behind head
    d.ellipse([X(ln - 21), Y(-104 + bob), X(ln + 21), Y(-84 + bob)], fill=HOOD_D)
    # torso
    rr(ln - 23, -96 + bob, ln + 23, -42, 11, HOOD); rr(ln - 23, -52, ln + 23, -42, 6, HOOD_D)
    rr(ln - 12, -70 + bob, ln + 12, -54, 5, HOOD_D)
    d.text((X(ln), Y(-79 + bob)), "</>", font=F(MONOB, 10 * k), fill=CYAN + (255,), anchor="mm")
    for sx in (-6, 6):   # drawstrings
        d.line([X(ln + sx), Y(-90 + bob), X(ln + sx * 1.15), Y(-72 + bob)], fill=(226, 232, 240), width=int(1.6 * k * S))
        d.ellipse([X(ln + sx * 1.15 - 1.5), Y(-72 + bob), X(ln + sx * 1.15 + 1.5), Y(-69 + bob)], fill=(226, 232, 240))
    # headphones around neck
    d.arc([X(ln - 19), Y(-100 + bob), X(ln + 19), Y(-70 + bob)], 20, 160, fill=(30, 41, 59), width=int(3 * k * S))
    for sx in (-18, 18):
        d.ellipse([X(ln + sx - 6), Y(-92 + bob), X(ln + sx + 6), Y(-80 + bob)], fill=(30, 41, 59)); d.ellipse([X(ln + sx - 3.6), Y(-89.6 + bob), X(ln + sx + 3.6), Y(-82.4 + bob)], fill=CYAN)
    # ---- head (separate layer, so it can tilt)
    hs = int(110 * k * S); Hl = Image.new("RGBA", (hs, hs), (0, 0, 0, 0)); hd = ImageDraw.Draw(Hl); c = hs / 2
    hx = lambda dx: c + dx * k * S; hy = lambda dy: c + dy * k * S
    def hc(cx, cy, r, fill=None, outline=None, w=0): hd.ellipse([hx(cx - r), hy(cy - r), hx(cx + r), hy(cy + r)], fill=fill, outline=outline, width=int(w * k * S))
    hd.pieslice([hx(-35), hy(-35), hx(35), hy(35)], 180, 360, fill=HAIR)
    hc(-32, 3, 6, SKIN); hc(32, 3, 6, SKIN); hc(-32, 3, 3, (240, 160, 140)); hc(32, 3, 3, (240, 160, 140)); hc(0, 0, 32, SKIN)
    hd.polygon([(hx(a), hy(b)) for a, b in [(-33, -4), (-32, -20), (-20, -32), (4, -35), (26, -28), (33, -12), (33, -3), (25, -15), (11, -12), (-3, -21), (-17, -11), (-26, -2)]], fill=HAIR)
    for (a, b, cc, e) in [(-14, -31, 4, -33.5), (10, -32, 22, -27)]: hd.line([hx(a), hy(b), hx(cc), hy(e)], fill=(86, 72, 170), width=int(2 * k * S))
    w_ = 2.2 * math.sin(t * .3)
    hd.line([(hx(2), hy(-34)), (hx(5 + w_), hy(-42)), (hx(11 + w_), hy(-46)), (hx(15 + w_ * 1.5), hy(-43))], fill=HAIR, width=int(3.2 * k * S), joint="curve")
    lx, ly = P["look"]; eyes = P["eyes"]; br, bt = P["brow"]
    for sgn in (-1, 1):
        ex, ey = sgn * 12.5, 2
        if eyes == "happy":
            hd.arc([hx(ex - 7), hy(ey - 5), hx(ex + 7), hy(ey + 8)], 200, 340, fill=HAIR, width=int(2.6 * k * S))
        elif eyes == "closed":
            hd.line([hx(ex - 6), hy(ey + 1), hx(ex + 6), hy(ey + 1)], fill=HAIR, width=int(2.4 * k * S))
        else:
            hd.ellipse([hx(ex - 7.2), hy(ey - 8.4), hx(ex + 7.2), hy(ey + 8.4)], fill=(255, 255, 255))
            ix, iy = ex + lx * 2.4, ey + ly * 2.4
            hc(ix, iy, 4.8, (70, 46, 34)); hc(ix, iy, 2.4, (15, 10, 25)); hc(ix + 1.6, iy - 1.8, 1.5, (255, 255, 255))
            if eyes == "half": hd.rectangle([hx(ex - 8), hy(ey - 9), hx(ex + 8), hy(ey - 1.5)], fill=SKIN)
            if eyes == "half": hd.line([hx(ex - 7.2), hy(ey - 1.5), hx(ex + 7.2), hy(ey - 1.5)], fill=HAIR, width=int(1.8 * k * S))
        hc(ex, ey, 11.8, None, CYAN + (255,), 1.7)
        hd.line([hx(ex - 9), hy(ey - 7), hx(ex - 4), hy(ey - 10.5)], fill=(255, 255, 255, 190), width=int(1.4 * k * S))
        inner_x, outer_x = ex - sgn * 6.5, ex + sgn * 6.5
        by = -13 - br * 3.2
        hd.line([hx(outer_x), hy(by - bt * 2.6), hx(inner_x), hy(by + bt * 2.6)], fill=HAIR, width=int(2.6 * k * S))
        hc(sgn * 19, 13, 4.3, (255, 160, 172))
    hd.line([hx(-1.2), hy(2), hx(1.2), hy(2)], fill=CYAN, width=int(1.6 * k * S)); hd.arc([hx(-2.5), hy(8), hx(2.5), hy(12)], 20, 160, fill=(214, 150, 112), width=int(1.4 * k * S))
    m = P["mouth"]
    if m == "smile": hd.arc([hx(-8), hy(10), hx(8), hy(24)], 25, 155, fill=DARK, width=int(2.2 * k * S))
    elif m == "open":
        hd.chord([hx(-9), hy(11), hx(9), hy(27)], 0, 180, fill=(125, 28, 58)); hc(0, 22, 3.6, (255, 120, 140)); hd.rectangle([hx(-7), hy(17.5), hx(7), hy(19)], fill=(255, 255, 255))
    elif m == "grin":
        hd.chord([hx(-12), hy(9), hx(12), hy(28)], 0, 180, fill=(125, 28, 58)); hd.rectangle([hx(-10), hy(18.6), hx(10), hy(21.4)], fill=(255, 255, 255)); hc(0, 24.5, 3.4, (255, 120, 140))
    elif m == "o": hd.ellipse([hx(-3.6), hy(15), hx(3.6), hy(24)], fill=(125, 28, 58))
    elif m == "smirk": hd.arc([hx(-8), hy(11), hx(11), hy(25)], 10, 125, fill=DARK, width=int(2.2 * k * S)); hd.line([hx(10.5), hy(16), hx(12), hy(14.5)], fill=DARK, width=int(1.6 * k * S))
    elif m == "flat": hd.line([hx(-6), hy(19), hx(6), hy(19)], fill=DARK, width=int(2.2 * k * S))
    pivot = (c + ln * k * S, c + 30 * k * S)
    Hl2 = Hl.rotate(-P["tilt"], resample=Image.BICUBIC, center=(c, c + 30 * k * S))
    head_px = (X(ln), Y(-122 + bob)); img.alpha_composite(Hl2, (int(head_px[0] - c), int(head_px[1] - c)))
    # ---- arms (front) + props
    hands = {}; hands_local = {}
    for side, key, prop in ((1, "arm_r", P["hr"]), (-1, "arm_l", P["hl"])):
        L1 = L2 = 25; sx, sy = side * 21 + ln, -86 + bob; spec = P[key]
        if spec[0] in ("ik", "follow"):
            if spec[0] == "ik": tx, ty, bend = spec[1], spec[2], spec[3]
            else: ox, oy = hands_local["arm_r"]; tx, ty, bend = ox + spec[1], oy + spec[2], spec[3]
            dist = min(max(math.hypot(tx - sx, ty - sy), 8), L1 + L2 - .5); base = math.atan2(ty - sy, tx - sx)
            A = math.acos(max(-1, min(1, (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)))); a1 = base + bend * A
            ex_, ey_ = sx + L1 * math.cos(a1), sy + L1 * math.sin(a1); a2 = math.atan2(ty - ey_, tx - ex_)
        else: a1, a2 = math.radians(spec[0]), math.radians(spec[1])
        ex_, ey_ = sx + L1 * math.cos(a1), sy + L1 * math.sin(a1); hx_, hy_ = ex_ + L2 * math.cos(a2), ey_ + L2 * math.sin(a2)
        hands_local[key] = (hx_, hy_)
        if P["behind"] and P["behind"] == key: pass
        _limb(d, [(X(sx), Y(sy)), (X(ex_), Y(ey_)), (X(hx_), Y(hy_))], 12.5 * k * S, HOOD)
        d.ellipse([X(hx_) - 7.2 * k * S, Y(hy_) - 7.2 * k * S, X(hx_) + 7.2 * k * S, Y(hy_) + 7.2 * k * S], fill=SKIN)
        if P["wave_fingers"] and side == 1:
            for i in range(4):
                a = a2 + math.radians(-36 + i * 24); fx, fy = hx_ + 8.4 * math.cos(a), hy_ + 8.4 * math.sin(a)
                d.ellipse([X(fx) - 2.9 * k * S, Y(fy) - 2.9 * k * S, X(fx) + 2.9 * k * S, Y(fy) + 2.9 * k * S], fill=SKIN)
        hands[key] = (X(hx_), Y(hy_), math.degrees(a2))
        if prop: prop(img, X(hx_), Y(hy_), math.degrees(a2), k)
    hands["head"] = head_px; hands["shoulder_l"] = (X(-21 + ln), Y(-86 + bob)); hands["shoulder_r"] = (X(21 + ln), Y(-86 + bob))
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
