"""v2 animated scenes: hero-wave.gif, coding-boy.gif, footer-flight.gif (Pillow, 2x supersampled)."""
import math, random, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F = lambda p, s: ImageFont.truetype(p, int(s * S))
HOOKS = {}
SKIN, HAIR, HOOD, HOOD_D = (244, 200, 168), (34, 24, 30), (96, 78, 156), (66, 52, 112)
CYAN = (34, 211, 238)

# ------------------------------------------------------------------ backgrounds / stars
def make_bg(W, H, seed=3, planet=True):
    h, w = H * S, W * S
    y = np.linspace(0, 1, h)[:, None, None]
    top, mid, bot = np.array([4, 5, 14.]), np.array([9, 12, 40.]), np.array([32, 18, 70.])
    t1, t2 = np.clip(y / .65, 0, 1), np.clip((y - .65) / .35, 0, 1)
    col = top + (mid - top) * t1 * (1 - t2) + (mid + (bot - mid) * t2) * t2
    img = Image.fromarray(np.broadcast_to(col, (h, w, 3)).astype("uint8")).convert("RGBA")
    for cx, cy, rx, ry, rgba in [(.18, .30, .34, .26, (124, 58, 237, 70)), (.80, .22, .30, .22, (34, 211, 238, 44)), (.55, .68, .40, .20, (79, 70, 229, 48))]:
        L = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(L).ellipse([(cx - rx) * w, (cy - ry) * h, (cx + rx) * w, (cy + ry) * h], fill=rgba)
        img = Image.alpha_composite(img, L.filter(ImageFilter.GaussianBlur(35 * S)))
    return img

def gen_stars(W, H, n, seed):
    r = random.Random(seed)
    return [(r.uniform(0, W), r.uniform(0, H * .92), r.uniform(.6, 1.7), r.uniform(0, 6.28), r.choice([(255, 255, 255), (186, 230, 253), (221, 214, 254)])) for _ in range(n)]

def draw_stars(img, stars, f, speed=.22, xoff=0, W=None):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for x, y, r, ph, col in stars:
        a = .35 + .65 * (.5 + .5 * math.sin(f * speed + ph)); rr = r * S * (.8 + .5 * a)
        xx = (x + xoff) % W if W else x
        d.ellipse([xx * S - rr, y * S - rr, xx * S + rr, y * S + rr], fill=col + (int(255 * a),))
    img.alpha_composite(layer)

def shooting_star(img, f, start, x0, y0, length=130, dur=14, dx=-1, dy=.55):
    if not (start <= f < start + dur): return
    p = (f - start) / dur; layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    hx, hy = x0 + dx * length * 1.6 * p * -1 * -1, y0 + dy * length * 1.6 * p
    hx = x0 + dx * length * 1.6 * p
    n = 14
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = int(255 * (1 - t0) * math.sin(math.pi * p))
        d.line([(hx - dx * length * t0) * S, (hy - dy * length * t0) * S, (hx - dx * length * t1) * S, (hy - dy * length * t1) * S], fill=(255, 255, 255, a), width=max(1, int(2.4 * S * (1 - t0))))
    img.alpha_composite(layer)

# ------------------------------------------------------------------ sprites
def planet_sprite(r, base, light=(-.5, -.6), ring=None, bands=0, seed=1):
    D = int(r * 2 * S); yy, xx = np.mgrid[-1:1:complex(D), -1:1:complex(D)]
    rr = xx ** 2 + yy ** 2; m = rr <= 1
    z = np.sqrt(np.clip(1 - rr, 0, 1)); lx, ly = light; ln = math.sqrt(lx * lx + ly * ly + .6)
    lam = np.clip((xx * lx + yy * ly + z * .77) / ln, 0, 1)
    shade = .22 + .85 * lam
    img = np.zeros((D, D, 4), dtype="uint8")
    b = np.array(base, dtype=float)[None, None, :] * shade[..., None]
    if bands: b = b * (1 + .09 * np.sin(yy[..., None] * bands * 3.14))
    img[..., :3] = np.clip(b + 40 * np.clip(lam - .85, 0, 1)[..., None] * 4, 0, 255)
    img[..., 3] = (m * 255).astype("uint8")
    sp = Image.fromarray(img, "RGBA")
    # antialias the edge by blurring alpha slightly
    a = sp.getchannel("A").filter(ImageFilter.GaussianBlur(.8)); sp.putalpha(a)
    if not ring: return sp
    C = Image.new("RGBA", (int(D * 2.3), int(D * 2.3)), (0, 0, 0, 0)); cd = ImageDraw.Draw(C); cx = cy = C.size[0] // 2
    rx, ry = D * 1.08, D * .30
    box = [cx - rx, cy - ry, cx + rx, cy + ry]
    cd.arc(box, 180, 360, fill=ring + (255,), width=int(5 * S)); cd.arc([cx - rx * .88, cy - ry * .88, cx + rx * .88, cy + ry * .88], 180, 360, fill=ring + (150,), width=int(2.5 * S))
    C.alpha_composite(sp, (cx - D // 2, cy - D // 2))
    cd.arc(box, 0, 180, fill=ring + (255,), width=int(5 * S)); cd.arc([cx - rx * .88, cy - ry * .88, cx + rx * .88, cy + ry * .88], 0, 180, fill=ring + (150,), width=int(2.5 * S))
    return C.rotate(16, resample=Image.BICUBIC)

def paste_c(img, sp, cx, cy):
    img.alpha_composite(sp, (int(cx * S - sp.size[0] / 2), int(cy * S - sp.size[1] / 2)))

def rocket_sprite():
    """upright cartoon rocket, nozzle at bottom-centre; returns (sprite, nozzle_xy)"""
    k = S; Wd, Ht = 130 * k, 215 * k
    L = Image.new("RGBA", (Wd, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(L); ox, oy = Wd // 2, Ht - 24 * k
    P = lambda x, y: (ox + x * k, oy + y * k)
    fin, find = (229, 72, 77, 255), (150, 35, 60, 255)
    d.polygon([P(-24, -26), P(-52, 2), P(-52, -42), P(-24, -74)], fill=fin, outline=find); d.polygon([P(24, -26), P(52, 2), P(52, -42), P(24, -74)], fill=fin, outline=find)
    d.polygon([P(-15, -8), P(15, -8), P(21, 6), P(-21, 6)], fill=(71, 85, 105, 255))
    prof = lambda t: 27.0 if t < .45 else 27.0 * (1 - ((t - .45) / .55) ** 1.75) ** .62
    n = 50; total = 134
    pts = lambda f: [P(-prof(i / n), -6 - i / n * total) for i in range(f, n + 1)] + [P(prof(i / n), -6 - i / n * total) for i in range(n, f - 1, -1)]
    d.polygon(pts(0), fill=(232, 238, 252, 255), outline=(100, 116, 160, 255))
    d.polygon([P(12, -6), P(27, -6)] + [P(prof(i / n), -6 - i / n * total) for i in range(0, n + 1) if prof(i / n) > 12] + [P(12, -6 - total * .9)][:0], fill=(190, 201, 232, 255)) if False else None
    d.polygon(pts(int(.66 * n)), fill=(229, 72, 77, 255), outline=find)
    d.rectangle([P(-27, -6 - .30 * total), P(27, -6 - .24 * total)], fill=(34, 211, 238, 255)); d.rectangle([P(-27, -6 - .10 * total), P(27, -6 - .05 * total)], fill=(124, 58, 237, 255))
    wc = P(0, -6 - .5 * total); r = 15 * k
    d.ellipse([wc[0] - r - 3 * k, wc[1] - r - 3 * k, wc[0] + r + 3 * k, wc[1] + r + 3 * k], fill=(71, 85, 130, 255)); d.ellipse([wc[0] - r, wc[1] - r, wc[0] + r, wc[1] + r], fill=(56, 189, 248, 255))
    d.ellipse([wc[0] - r * .6, wc[1] - r * .7, wc[0] - r * .1, wc[1] - r * .25], fill=(255, 255, 255, 230))
    return L, (ox, oy)
ROCKET, ROCKET_N = rocket_sprite()

def draw_rocket(img, x, y, ang, scale, flame, f, smoke=None):
    """x,y = nozzle world pos (1x units). ang: degrees clockwise from 'up'."""
    sp = ROCKET.resize((int(ROCKET.size[0] * scale), int(ROCKET.size[1] * scale)), Image.LANCZOS) if scale != 1 else ROCKET
    nx, ny = ROCKET_N[0] * scale, ROCKET_N[1] * scale
    # flame (in world coords)
    if flame > 0:
        a = math.radians(ang); ux, uy = math.sin(a), -math.cos(a)  # heading
        def pt(lx, ly): return ((x + (lx * math.cos(a) - ly * math.sin(a)) * scale) * S, (y + (lx * math.sin(a) + ly * math.cos(a)) * scale) * S)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        c = pt(0, flame * .5); rr = flame * .8 * scale * S
        gd.ellipse([c[0] - rr * .8, c[1] - rr, c[0] + rr * .8, c[1] + rr], fill=(255, 122, 24, 120))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * S)))
        d = ImageDraw.Draw(img)
        for sc_, col, ws in [(1, (255, 107, 53, 255), 1), (.74, (255, 170, 45, 255), .8), (.5, (255, 226, 112, 255), .6), (.28, (255, 255, 235, 255), .4)]:
            L = flame * sc_ * (1 + .1 * math.sin(f * 2.1 + sc_ * 5)); pts = []
            for i in range(21):
                t = i / 20; pts.append((-15 * ws * math.sin(math.pi * t ** .55 * .98), 3 + L * t))
            pts = pts + [(-px, py) for px, py in reversed(pts)]
            d.polygon([pt(px, py) for px, py in pts], fill=col)
    pad = int(max(sp.size) + 4)
    cv = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0)); cv.alpha_composite(sp, (int(pad - nx), int(pad - ny)))
    rs = cv.rotate(-ang, resample=Image.BICUBIC, center=(pad, pad))
    img.alpha_composite(rs, (int(x * S - pad), int(y * S - pad))) if (x * S - pad > -rs.size[0] and y * S - pad > -rs.size[1] and x * S - pad < img.size[0] and y * S - pad < img.size[1]) else None

# ------------------------------------------------------------------ the boy
def boy(img, x, y, t, k=1.0, mode="wave", legs=True, look=1.0):
    d = ImageDraw.Draw(img)
    X = lambda dx: (x + dx * k) * S; Y = lambda dy: (y + dy * k) * S
    def circ(cx, cy, r, fill, outline=None, w=0):
        d.ellipse([X(cx - r), Y(cy - r), X(cx + r), Y(cy + r)], fill=fill, outline=outline, width=int(w * k * S))
    def rr(x0, y0, x1, y1, r, fill, outline=None):
        d.rounded_rectangle([X(x0), Y(y0), X(x1), Y(y1)], radius=r * k * S, fill=fill, outline=outline)
    def poly(pts, fill): d.polygon([(X(a), Y(b)) for a, b in pts], fill=fill)
    def limb(a, b, c, e, w, fill):
        d.line([X(a), Y(b), X(c), Y(e)], fill=fill, width=int(w * k * S)); circ(a, b, w / 2, fill); circ(c, e, w / 2, fill)
    bob = 1.3 * math.sin(t * .18)
    if legs:
        rr(-17, -54, -3, -10, 4, (30, 41, 90)); rr(3, -54, 17, -10, 4, (30, 41, 90))
        d.ellipse([X(-22), Y(-12), X(-1), Y(3)], fill=(241, 245, 249)); d.ellipse([X(1), Y(-12), X(22), Y(3)], fill=(241, 245, 249))
        d.rectangle([X(-21), Y(-1.5), X(-2), Y(1.5)], fill=CYAN); d.rectangle([X(2), Y(-1.5), X(21), Y(1.5)], fill=CYAN)
    circ(0, -108 + bob, 22, HOOD_D)                                        # hood behind neck
    rr(-25, -110 + bob, 25, -46, 12, HOOD)                                   # torso
    rr(-14, -70 + bob, 14, -52, 6, HOOD_D)                                   # pocket
    d.text((X(0), Y(-90 + bob)), "</>", font=F(MONOB, 11 * k), fill=CYAN + (255,), anchor="mm")
    # left arm
    if mode == "typing":
        for sgn, ph in ((-1, 0), (1, 1.6)):
            dy = 3 * math.sin(t * .9 + ph)
            limb(sgn * 24, -100 + bob, sgn * 38, -72 + dy, 13, HOOD); circ(sgn * 38, -70 + dy, 7, SKIN)
    else:
        limb(-24, -100 + bob, -32, -64, 13, HOOD); circ(-33, -57, 7, SKIN)
    # head
    cy = -138 + bob
    circ(-31, cy + 2, 5.5, SKIN); circ(31, cy + 2, 5.5, SKIN); circ(0, cy, 30, SKIN)
    d.chord([X(-33), Y(cy - 33), X(33), Y(cy + 33)], 198, 342, fill=HAIR)
    poly([(-22, cy - 11), (-14, cy - 2), (-6, cy - 11)], HAIR); poly([(-4, cy - 11), (4, cy - 1), (12, cy - 11)], HAIR); poly([(10, cy - 11), (20, cy - 3), (26, cy - 13)], HAIR)
    poly([(-9, cy - 30), (1, cy - 44), (12, cy - 30)], HAIR)
    blink = (int(t) % 54) in (0, 1, 2)
    for ex in (-12, 12):
        if blink: d.line([X(ex - 6), Y(cy + 1), X(ex + 6), Y(cy + 1)], fill=HAIR, width=int(2.4 * k * S))
        else:
            circ(ex, cy, 7, (255, 255, 255)); circ(ex + 1.8 * look, cy + .5, 3.6, (30, 27, 75)); circ(ex + 3 * look, cy - 1.2, 1.2, (255, 255, 255))
        circ(ex, cy, 10.5, None, CYAN + (255,), 1.8)
    d.line([X(-2), Y(cy), X(2), Y(cy)], fill=CYAN, width=int(1.8 * k * S))
    circ(-19, cy + 12, 4.2, (255, 160, 170)); circ(19, cy + 12, 4.2, (255, 160, 170))
    if mode == "wave":
        d.chord([X(-9), Y(cy + 9), X(9), Y(cy + 25)], 0, 180, fill=(130, 30, 60)); circ(0, cy + 19, 3.4, (255, 120, 140)); d.rectangle([X(-7), Y(cy + 16), X(7), Y(cy + 17.5)], fill=(255, 255, 255))
    else:
        d.arc([X(-9), Y(cy + 7), X(9), Y(cy + 22)], 25, 155, fill=(130, 30, 60), width=int(2.2 * k * S))
    # waving arm (front)
    if mode == "wave":
        sx, sy = 24, -100 + bob; th1 = math.radians(-32); L1, L2 = 30, 31
        ex, ey = sx + L1 * math.cos(th1), sy + L1 * math.sin(th1)
        fa = math.radians(-72 + 30 * math.sin(t * .55)); hx, hy = ex + L2 * math.cos(fa), ey + L2 * math.sin(fa)
        limb(sx, sy, ex, ey, 13, HOOD); limb(ex, ey, hx, hy, 12, HOOD)
        circ(hx, hy, 8.5, SKIN)
        for i in range(-1, 3):   # fingers
            a = fa + math.radians(-.45 * 40 + i * 22 - 8); circ(hx + 8 * math.cos(a), hy + 8 * math.sin(a), 2.8, SKIN)
        circ(hx + 7 * math.cos(fa + 1.7), hy + 7 * math.sin(fa + 1.7), 3.2, SKIN)
    elif mode != "typing":
        pass

def bubble(img, cx, cy, text, size, pulse=1.0, tail=(0, 1)):
    f = F(BOLD, size * pulse); d = ImageDraw.Draw(img)
    tw = f.getlength(text); th = size * pulse * S
    w, h = tw + 30 * S * pulse, th + 22 * S * pulse
    x0, y0, x1, y1 = cx * S - w / 2, cy * S - h / 2, cx * S + w / 2, cy * S + h / 2
    d.rounded_rectangle([x0 + 3 * S, y0 + 4 * S, x1 + 3 * S, y1 + 4 * S], radius=14 * S, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x1, y1], radius=14 * S, fill=(255, 255, 255, 255))
    tx, ty = x0 + w * .72, y1
    d.polygon([(tx - 9 * S, ty - 2), (tx + 4 * S, ty - 2), (tx + 14 * S, ty + 16 * S)], fill=(255, 255, 255, 255))
    d.text((cx * S, cy * S), text, font=f, fill=(30, 27, 75, 255), anchor="mm")

# ------------------------------------------------------------------ text helpers
def gradient_layer(size, xy, text, font, c1, c2):
    mask = Image.new("L", size, 0); ImageDraw.Draw(mask).text(xy, text, font=font, fill=255)
    bb = mask.getbbox(); grad = Image.new("RGBA", size, (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for x in range(bb[0], bb[2] + 1):
        t = (x - bb[0]) / max(1, bb[2] - bb[0]); gd.line([x, bb[1], x, bb[3]], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    out = Image.new("RGBA", size, (0, 0, 0, 0)); out.paste(grad, (0, 0), mask); return out

def typed(img, full_layer, x0, text, font, nchars):
    if nchars <= 0: return 0
    wpx = int(font.getlength(text[:nchars])) + 2
    clip = full_layer.crop((0, 0, x0 + wpx, full_layer.size[1])); img.alpha_composite(clip, (0, 0)); return x0 + wpx

BAYER = (np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) / 15 - .5) * 0

def save_gif(frames, name, colors, dur, hold=0):
    rgb = [im.convert("RGB") for im in frames]; w, h = rgb[0].size
    picks = rgb[::max(1, len(rgb) // 12)]
    sheet = Image.new("RGB", (w, h * len(picks)))
    for i, im in enumerate(picks): sheet.paste(im, (0, h * i))
    keys = [SKIN, HAIR, HOOD, HOOD_D, CYAN, (255,255,255), (48,72,150), (250,204,21), (229,72,77), (52,211,153),
            (244,114,182), (56,189,248), (167,139,250), (245,158,11), (255,160,172), (70,46,34), (34,160,90), (220,38,38), (196,138,100), (178,112,82), (240,190,148), (46,86,148), (36,62,108), (84,120,180), (246,244,240)]
    keys += [tuple(min(255, int(v * s)) for v in base) for base in ((96, 78, 156), (46, 86, 148), (246, 202, 170), (60, 40, 34))
             for s in (.42, .54, .66, .76, .86, .96, 1.06, 1.16)]
    master = sheet.quantize(colors=256 - len(keys), method=Image.Quantize.MEDIANCUT, kmeans=2)
    master.putpalette((master.getpalette()[:(256 - len(keys)) * 3] + [c for k in keys for c in k])[:768])
    off = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    pal = [Image.fromarray(np.clip(np.asarray(im) + off, 0, 255).astype("uint8")).quantize(palette=master, dither=Image.Dither.NONE) for im in rgb]
    ds = [dur] * len(frames); ds[-1] += hold
    out = os.path.join(ASSETS, name); pal[0].save(out, save_all=True, append_images=pal[1:], duration=ds, loop=0, optimize=True, disposal=1)
    print(name, os.path.getsize(out) // 1024, "KB,", len(frames), "frames")

RES = [1.5]
def finish(img, W, H): return img.convert("RGB").resize((int(W * RES[0]), int(H * RES[0])), Image.LANCZOS)

# ================================================================== SCENE 1: hero-wave
def scene_hero():
    W, H, N = 880, 400, 120
    BG = make_bg(W, H); stars = gen_stars(W, H, 105, 7)
    # planet ground
    ground = Image.new("RGBA", BG.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(ground)
    R = 520; cx_, top_y = 700, 332
    gd.ellipse([(cx_ - R) * S, top_y * S, (cx_ + R) * S, (top_y + 2 * R) * S], fill=(22, 14, 58, 255), outline=(103, 232, 249, 190), width=3 * S)
    for (ax, ay, aw, ah) in [(-170, 22, 70, 9), (120, 34, 90, 11), (-40, 50, 50, 7), (230, 18, 60, 8)]:
        gd.ellipse([(cx_ + ax) * S, (top_y + ay) * S, (cx_ + ax + aw) * S, (top_y + ay + ah) * S], fill=(36, 24, 84, 255))
    BG = Image.alpha_composite(BG, ground.filter(ImageFilter.GaussianBlur(.6)))
    glow = Image.new("RGBA", BG.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([(cx_ - R) * S, top_y * S, (cx_ + R) * S, (top_y + 2 * R) * S], outline=(124, 58, 237, 210), width=9 * S)
    BG = Image.alpha_composite(BG, glow.filter(ImageFilter.GaussianBlur(9 * S)))
    ringed = planet_sprite(30, (232, 150, 70), ring=(253, 224, 171), bands=5)
    blue = planet_sprite(16, (80, 150, 230)); moon = planet_sprite(11, (190, 190, 215))
    # text layers (full)
    x0 = 52 * S
    f_hey, f_title = F(BOLD, 24), F(BOLD, 42)
    while f_title.getlength("PRIYANSHU KUMAR GUPTA") > 545 * S: f_title = ImageFont.truetype(BOLD, f_title.size - 1)
    hey = Image.new("RGBA", BG.size, (0, 0, 0, 0)); ImageDraw.Draw(hey).text((x0, 100 * S), "> HEY, I'M", font=f_hey, fill=(165, 243, 252, 255))
    title = gradient_layer(BG.size, (x0, 136 * S), "PRIYANSHU KUMAR GUPTA", f_title, (255, 255, 255), (167, 139, 250))
    sub_txt = "Full-Stack Developer  |  Computer Science Undergraduate  |  Problem Solver"
    f_sub = F(SANS, 14.5)
    while f_sub.getlength(sub_txt) > 590 * S: f_sub = ImageFont.truetype(SANS, f_sub.size - 1)
    f_tag = F(MONO, 14); tag = "Building ideas into digital experiences."
    smoke = []; frames = []
    for i_ in range(N * 2):
        f = i_ / 2
        img = BG.copy(); draw_stars(img, stars, f)
        shooting_star(img, f, 22, 560, 40); shooting_star(img, f, 78, 840, 120, length=110)
        # floating planets
        paste_c(img, ringed, 790, 78 + 6 * math.sin(f * .09)); paste_c(img, blue, 455, 52 + 4 * math.sin(f * .12 + 1)); paste_c(img, moon, 600, 22 + 3 * math.sin(f * .1 + 2))
        # orbiting satellite
        sa = f * .06; sx, sy = 300 + 230 * math.cos(sa), 46 + 12 * math.sin(sa)
        if math.sin(sa) < .0 or True:
            sd = ImageDraw.Draw(img); sd.rounded_rectangle([(sx - 5) * S, (sy - 3.5) * S, (sx + 5) * S, (sy + 3.5) * S], radius=2 * S, fill=(226, 232, 240, 255))
            sd.rectangle([(sx - 17) * S, (sy - 2.5) * S, (sx - 7) * S, (sy + 2.5) * S], fill=(56, 189, 248, 255)); sd.rectangle([(sx + 7) * S, (sy - 2.5) * S, (sx + 17) * S, (sy + 2.5) * S], fill=(56, 189, 248, 255))
        # rocket crossing frames 44..92
        if 40 <= f <= 96:
            t = (f - 40) / 56; rx, ry = 395 + 255 * t ** 1.3, 470 - 560 * t ** 1.5
            smoke.append([rx, ry + 6, random.uniform(-.2, .2), random.uniform(.15, .5), 4, 0])
            ang = math.degrees(math.atan2(255 * 1.3 * t ** .3, 560 * 1.5 * t ** .5))
            draw_rocket(img, rx, ry, ang, .42, 40 * (1 + .12 * math.sin(f * 2.2)), f)
        sm = Image.new("RGBA", img.size, (0, 0, 0, 0)); sdr = ImageDraw.Draw(sm)
        for p in smoke:
            a = max(0, 1 - p[5] / 34); r = (p[4] + p[5] * .9) * S; sdr.ellipse([p[0] * S - r, p[1] * S - r, p[0] * S + r, p[1] * S + r], fill=(205, 200, 232, int(120 * a))); p[0] += p[2]; p[1] += p[3]; p[5] += .5
        smoke[:] = [p for p in smoke if p[5] < 34]
        img = Image.alpha_composite(img, sm.filter(ImageFilter.GaussianBlur(4 * S)))
        # boy + bubble
        (HOOKS["hero"](img, f) if "hero" in HOOKS else boy(img, 700, 334, f, k=1.0, mode="wave"))
        if f >= 6:
            q = min(1, (f - 6) / 7); pulse = (1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2) * .5 + .5; bubble(img, 592, 92, "Hi, everyone!", 17, pulse)
        # typed text
        draw_hey = typed(img, hey, x0, "> HEY, I'M", f_hey, int((f - 2) * 1.6))
        n_ = max(0, int((f - 9) * 1.1))
        for q in range(6, 0, -1): ImageDraw.Draw(img).text((x0 + q * S, 136 * S + q * S), "PRIYANSHU KUMAR GUPTA"[:n_], font=f_title, fill=(62, 34, 130, 255))
        end = typed(img, title, x0, "PRIYANSHU KUMAR GUPTA", f_title, int((f - 9) * 1.1))
        if 9 <= f <= 40 and (f // 3) % 2 == 0 and end:
            ImageDraw.Draw(img).rectangle([end + 4 * S, 140 * S, end + 12 * S, 184 * S], fill=CYAN + (255,))
        d = ImageDraw.Draw(img)
        if f >= 34:
            p = min(1, (f - 34) / 10)
            d.line([x0, 210 * S, x0 + 150 * S * p, 210 * S], fill=CYAN + (255,), width=3 * S); d.line([x0 + 156 * S, 210 * S, x0 + 156 * S + 20 * S * p, 210 * S], fill=(124, 58, 237, 255), width=3 * S)
        if f >= 40:
            L = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((x0, 226 * S), sub_txt, font=f_sub, fill=(226, 232, 240, 255))
            L.putalpha(L.getchannel("A").point(lambda v: int(v * min(1, (f - 40) / 10)))); img.alpha_composite(L)
        if f >= 52:
            n = int((f - 52) * 1.5); d.text((x0, 262 * S), tag[:n], font=f_tag, fill=(103, 232, 249, 255))
            if (f // 4) % 2 == 0 and n < len(tag) + 14: d.rectangle([x0 + f_tag.getlength(tag[:n]) + 3 * S, 262 * S, x0 + f_tag.getlength(tag[:n]) + 11 * S, 278 * S], fill=CYAN + (255,))
        frames.append(finish(img, W, H))
        if f == 100: frames[-1].save(os.path.join(ASSETS, "hero-wave-static.png"), optimize=True)
        pass
    save_gif(frames, "hero-wave.gif", 255, 40, hold=800)

# ================================================================== SCENE 2: coding-boy
CODE = [("const", "kw", " developer = {"), ("  name:", "pl", ' "Priyanshu Kumar Gupta",'), ("  stack:", "pl", ' ["React", "Node.js", "Java"],'),
        ("  mission:", "pl", ' "build things that matter",'), ("};", "pl", ""), ("", "pl", ""), ("developer", "pl", ".learn();"), ("developer", "pl", ".build();")]
def scene_coding():
    W, H, N = 880, 330, 124
    BG = make_bg(W, H, 5); stars = gen_stars(W, H, 80, 11)
    f_code = F(MONO, 14.5); cw = f_code.getlength("M") / S
    # panel
    px0, py0, px1, py1 = 440, 24, 828, 268
    panel = Image.new("RGBA", BG.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], radius=14 * S, fill=(7, 10, 30, 235), outline=(34, 211, 238, 200), width=2 * S)
    pd.rounded_rectangle([px0 * S, py0 * S, px1 * S, (py0 + 30) * S], radius=14 * S, fill=(16, 21, 64, 255)); pd.rectangle([px0 * S, (py0 + 16) * S, px1 * S, (py0 + 30) * S], fill=(16, 21, 64, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): pd.ellipse([(px0 + 14 + i * 18) * S, (py0 + 9) * S, (px0 + 26 + i * 18) * S, (py0 + 21) * S], fill=c)
    pd.text(((px0 + px1) / 2 * S, (py0 + 15) * S), "mission.js", font=F(MONO, 12), fill=(148, 163, 184, 255), anchor="mm")
    glowp = Image.new("RGBA", BG.size, (0, 0, 0, 0)); ImageDraw.Draw(glowp).rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], radius=14 * S, outline=(34, 211, 238, 160), width=6 * S)
    BG = Image.alpha_composite(BG, glowp.filter(ImageFilter.GaussianBlur(8 * S))); BG = Image.alpha_composite(BG, panel)
    colors = {"kw": (196, 160, 255), "pl": (226, 232, 240)}
    flat = "\n".join(a + c for a, _, c in CODE); total = len(flat)
    chips = [("JS", (250, 204, 21), (30, 30, 30), 408, 70), ("TS", (59, 130, 246), (255, 255, 255), 856, 40), ("PY", (52, 211, 153), (6, 40, 30), 856, 150), ("JAVA", (249, 115, 22), (255, 255, 255), 420, 190), ("SQL", (167, 139, 250), (255, 255, 255), 852, 262)]
    frames = []
    for f in range(N):
        img = BG.copy(); draw_stars(img, stars, f); shooting_star(img, f, 50, 400, 20, length=100)
        d = ImageDraw.Draw(img)
        # desk
        d.rounded_rectangle([20 * S, 258 * S, 410 * S, 330 * S], radius=10 * S, fill=(42, 26, 92, 255), outline=(103, 232, 249, 120)); d.rectangle([20 * S, 258 * S, 410 * S, 266 * S], fill=(88, 56, 168, 255))
        # boy (drawn before desk items so lower body hidden)
        boy(img, 215, 322, f * 1.4, k=1.0, mode="typing", legs=False, look=1.0)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([20 * S, 258 * S, 410 * S, 330 * S], radius=10 * S, fill=(42, 26, 92, 255), outline=(103, 232, 249, 120)); d.rectangle([20 * S, 258 * S, 410 * S, 266 * S], fill=(88, 56, 168, 255))
        # laptop back
        d.rounded_rectangle([160 * S, 196 * S, 272 * S, 262 * S], radius=8 * S, fill=(148, 163, 184, 255), outline=(100, 116, 139, 255)); d.rectangle([150 * S, 260 * S, 282 * S, 268 * S], fill=(100, 116, 139, 255))
        gl = .6 + .4 * math.sin(f * .12); d.ellipse([(216 - 9) * S, (229 - 9) * S, (216 + 9) * S, (229 + 9) * S], fill=(34, 211, 238, int(255 * gl)))
        # mug + steam
        d.rounded_rectangle([320 * S, 236 * S, 346 * S, 262 * S], radius=5 * S, fill=(244, 244, 250, 255)); d.arc([340 * S, 240 * S, 358 * S, 256 * S], 270, 90, fill=(244, 244, 250, 255), width=3 * S)
        for i in range(3):
            pts = [((333 + i * 6 - 5 + 4 * math.sin(f * .2 + j * .9 + i)) * S, (230 - j * 7) * S) for j in range(5)]
            d.line(pts, fill=(226, 232, 240, int(150 - i * 20)), width=2 * S)
        # plant
        d.rounded_rectangle([46 * S, 236 * S, 72 * S, 260 * S], radius=4 * S, fill=(236, 72, 153, 255))
        for a in (-40, -12, 15, 40): 
            ang = math.radians(a - 90 + 4 * math.sin(f * .1 + a)); d.line([59 * S, 238 * S, (59 + 26 * math.cos(ang)) * S, (238 + 26 * math.sin(ang)) * S], fill=(52, 211, 153, 255), width=4 * S)
        # code typing
        n = int(max(0, f - 8) * (total + 8) / 86); n = min(n, total)
        d = ImageDraw.Draw(img); line, col = 0, 0; shown = flat[:n]
        for li, row in enumerate(shown.split("\n")):
            full_row = (CODE[li][0] + CODE[li][2]) if li < len(CODE) else row
            kwlen = len(CODE[li][0]) if li < len(CODE) and CODE[li][1] == "kw" else 0
            for ci, ch in enumerate(row):
                c = colors["kw"] if ci < kwlen else ((134, 239, 172) if (ci >= len(CODE[li][0]) and '"' in row and ch not in ' ,;:[]' and row[:ci].count('"') % 2 == 1) else colors["pl"])
                if ch == '"': c = (134, 239, 172)
                d.text(((px0 + 18 + ci * cw) * S, (py0 + 48 + li * 24) * S), ch, font=f_code, fill=c + (255,), anchor="la")
            if li == len(shown.split("\n")) - 1:
                if (f // 4) % 2 == 0: d.rectangle([(px0 + 18 + len(row) * cw) * S, (py0 + 48 + li * 24) * S, (px0 + 18 + len(row) * cw + 8) * S, (py0 + 48 + li * 24 + 17) * S], fill=CYAN + (255,))
        # floating chips
        for i, (lab, bg, fg, cx, cy) in enumerate(chips):
            yy = cy + 5 * math.sin(f * .1 + i * 1.3); w_ = 18 + 5 * len(lab)
            d.rounded_rectangle([(cx - w_ / 2) * S, (yy - 14) * S, (cx + w_ / 2) * S, (yy + 14) * S], radius=8 * S, fill=bg + (255,), outline=(255, 255, 255, 120))
            d.text((cx * S, yy * S), lab, font=F(BOLD, 12), fill=fg + (255,), anchor="mm")
        frames.append(finish(img, W, H))
        if f in (30, 80, 118): frames[-1].save(f"/tmp/c_{f:03d}.png")
    save_gif(frames, "coding-boy.gif", 56, 80, hold=600)

# ================================================================== SCENE 3: footer-flight
def scene_footer():
    RES[0] = 1
    W, H, N = 880, 280, 120
    BG = make_bg(W, H, 9); rs = [random.Random(i) for i in range(3)]
    layers = [(gen_stars(W, H, 60, 21), 1), (gen_stars(W, H, 45, 22), 2), (gen_stars(W, H, 30, 23), 3)]
    big = planet_sprite(52, (120, 80, 220), ring=(196, 181, 253), bands=4); mid = planet_sprite(26, (60, 190, 170)); small = planet_sprite(15, (240, 120, 130)); dust = planet_sprite(34, (92, 120, 200), bands=6)
    f_msg = F(BOLD, 22); f_end = F(MONO, 12)
    frames = []; smoke = []
    for f in range(-48, N):
        img = BG.copy()
        for stars, sp in layers: draw_stars(img, stars, f, speed=.20944, xoff=-sp * W * f / N, W=W)
        span = W + 400
        def sx(x0, mult): return (x0 - mult * span * f / N) % span - 200
        paste_c(img, big, sx(700, 1), 70 + 4 * math.sin(f * .05236)); paste_c(img, mid, sx(250, 1), 160); paste_c(img, small, sx(480, 2), 52); paste_c(img, dust, sx(900, 1), 150)
        shooting_star(img, f, 30, 760, 30, length=120)
        # waving boy on a small planet drifting through
        bx = (900 - 1.0 * (W + 460) * f / N) ; 
        if -140 < bx < W + 140:
            g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.ellipse([(bx - 120) * S, 214 * S, (bx + 120) * S, 454 * S], fill=(22, 14, 58, 255), outline=(103, 232, 249, 190), width=3 * S); img.alpha_composite(g)
            (HOOKS["footer"](img, bx, 220, f) if "footer" in HOOKS else boy(img, bx, 220, f, k=.6, mode="wave"))
            if bx < 700: bubble(img, bx - 58, 104, "See you in orbit!", 13, 1 + .03 * math.sin(f * .41888))
        # rocket (heading right), parked horizontally with bob
        ry = 120 + 7 * math.sin(f * .15708); rx = 420
        smoke.append([rx - 30, ry + random.uniform(-3, 3), random.uniform(-2.6, -1.6), random.uniform(-.2, .2), 5, 0])
        sm = Image.new("RGBA", img.size, (0, 0, 0, 0)); sdr = ImageDraw.Draw(sm)
        for p in smoke:
            a = max(0, 1 - p[5] / 40); r = (p[4] + p[5] * .7) * S; sdr.ellipse([p[0] * S - r, p[1] * S - r, p[0] * S + r, p[1] * S + r], fill=(205, 200, 232, int(110 * a))); p[0] += p[2]; p[1] += p[3]; p[5] += 1
        smoke[:] = [p for p in smoke if p[5] < 40]
        img = Image.alpha_composite(img, sm.filter(ImageFilter.GaussianBlur(3 * S)))
        # nozzle at left of the horizontally-flying rocket: heading 90deg (right)
        draw_rocket(img, rx - 24, ry, 90, .5, 34 * (1 + .12 * math.sin(f * 2.3)), f)
        d = ImageDraw.Draw(img)
        d.text((W / 2 * S, 243 * S), "Always learning. Always building. Always exploring.", font=f_msg, fill=(248, 250, 252, 255), anchor="mm")
        d.text((W / 2 * S, 266 * S), "END OF TRANSMISSION  ·  SEE YOU IN ORBIT", font=f_end, fill=CYAN + (255,), anchor="mm")
        if f >= 0: frames.append(finish(img, W, H))
        if f in (20, 70): frames[-1].save(f"/tmp/f_{f:03d}.png")
    save_gif(frames, "footer-flight.gif", 56, 75)

if __name__ == "__main__":
    which = sys.argv[1:] or ["hero", "coding", "footer"]
    if "hero" in which: scene_hero()
    if "coding" in which: scene_coding()
    if "footer" in which: scene_footer()
