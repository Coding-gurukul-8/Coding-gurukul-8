"""Renders assets/rocket-launch.gif — cartoon rocket launch (frames drawn with Pillow, 2x supersampled)."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 880, 400, 2            # output size, supersample factor
N_FRAMES = 98
OUT = sys.argv[1] if len(sys.argv) > 1 else "../assets/rocket-launch.gif"
random.seed(7)

def font(path, size): return ImageFont.truetype(path, int(size * S))
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# ---------- static background (2x) ----------
def make_background():
    h, w = H * S, W * S
    y = np.linspace(0, 1, h)[:, None]
    top = np.array([4, 5, 14]); mid = np.array([9, 12, 40]); bot = np.array([34, 18, 72])
    c = np.where(y < .65, top + (mid - top) * (y / .65)[..., None] if False else 0, 0)  # placeholder
    t1 = np.clip(y / .65, 0, 1); t2 = np.clip((y - .65) / .35, 0, 1)
    col = top + (mid - top) * t1[..., None] * (1 - t2[..., None]) + (mid + (bot - mid) * t2[..., None]) * t2[..., None]
    col = np.repeat(col, w, axis=1) if col.shape[1] == 1 else col
    img = Image.fromarray(np.broadcast_to(col, (h, w, 3)).astype("uint8"), "RGB").convert("RGBA")
    for (cx, cy, rx, ry, rgba) in [(.18, .30, .34, .26, (124, 58, 237, 70)), (.78, .22, .30, .22, (34, 211, 238, 46)),
                                   (.55, .62, .40, .20, (79, 70, 229, 50)), (.05, .85, .25, .20, (168, 85, 247, 40))]:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([(cx - rx) * w, (cy - ry) * h, (cx + rx) * w, (cy + ry) * h], fill=rgba)
        img = Image.alpha_composite(img, layer.filter(ImageFilter.GaussianBlur(70 * S / 2)))
    d = ImageDraw.Draw(img)
    # planet horizon at the bottom
    d.ellipse([-.35 * w, .90 * h, 1.35 * w, 2.2 * h], fill=(8, 8, 26, 255), outline=(103, 232, 249, 150), width=3 * S)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-.35 * w, .90 * h, 1.35 * w, 2.2 * h], outline=(124, 58, 237, 200), width=8 * S)
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(10 * S)))
    return img

BG = make_background()
STARS = [(random.uniform(0, W), random.uniform(0, H * .9), random.uniform(.6, 1.7), random.uniform(0, 6.28),
          random.choice([(255, 255, 255), (186, 230, 253), (221, 214, 254), (255, 255, 255)])) for _ in range(110)]
SPARKLES = [(random.uniform(40, W - 40), random.uniform(20, H * .7), random.uniform(0, 6.28)) for _ in range(7)]

def draw_stars(img, f):
    d = ImageDraw.Draw(img)
    for x, y, r, ph, col in STARS:
        a = .35 + .65 * (.5 + .5 * math.sin(f * .22 + ph))
        rr = r * S * (.8 + .5 * a)
        d.ellipse([x * S - rr, y * S - rr, x * S + rr, y * S + rr], fill=col + (int(255 * a),))
    for x, y, ph in SPARKLES:
        a = max(0, math.sin(f * .16 + ph)) ** 3
        if a > .05:
            L = 9 * S * a; cx, cy = x * S, y * S; col = (255, 255, 255, int(230 * a))
            d.line([cx - L, cy, cx + L, cy], fill=col, width=S); d.line([cx, cy - L, cx, cy + L], fill=col, width=S)

# ---------- rocket (local coords, nozzle at 0,0, y up = negative) ----------
def profile(t):
    if t < .45: return 27.0
    u = (t - .45) / .55
    return 27.0 * (1 - u ** 1.75) ** .62

def rocket_layer(flame_len, flame_w, flick):
    R = 1.0
    pad = 190
    size = (int(150 * S * 2), int((pad + 190) * S * 1.6))
    L = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ox, oy = size[0] // 2, int((pad + 160) * S)  # nozzle pixel
    P = lambda x, y: (ox + x * S * R, oy + y * S * R)
    # flame glow + body
    if flame_len > 2:
        g = Image.new("RGBA", size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([P(-34, 0)[0], P(0, -10)[1], P(34, 0)[0], P(0, flame_len * 1.5)[1]], fill=(255, 122, 24, 140))
        gd.ellipse([P(-52, 0)[0], P(0, -20)[1], P(52, 0)[0], P(0, flame_len * 1.9)[1]], fill=(124, 58, 237, 90))
        L = Image.alpha_composite(L, g.filter(ImageFilter.GaussianBlur(14 * S))); d = ImageDraw.Draw(L)
        def flame(scale, color):
            pts = []
            n = 24
            for i in range(n + 1):
                t = i / n; y = 4 + flame_len * scale * t
                hw = flame_w * scale * math.sin(math.pi * min(1, (1 - t) ** .85 * 1.0 + .0)) * (1 - t * .15) + 1.5 * (1 - t)
                pts.append((-hw, y))
            pts = pts + [(-x, y) for (x, y) in reversed(pts)]
            d.polygon([P(x if i < n + 1 else -pts[len(pts) - 1 - i][0] * -1, y) for i, (x, y) in enumerate(pts)], fill=color)
        # build symmetrical teardrop explicitly
        def drop(scale, color, wscale=1.0):
            n = 26; left = []; right = []
            for i in range(n + 1):
                t = i / n; y = 3 + flame_len * scale * t
                hw = (flame_w * wscale * scale) * (math.sin(math.pi * (t ** .55) * .98 + .0) if t < 1 else 0)
                hw = max(hw, 0) * (1 + .06 * math.sin(t * 9 + flick))
                left.append(P(-hw, y)); right.append(P(hw, y))
            d.polygon(left + right[::-1], fill=color)
        drop(1.0, (255, 107, 53, 255)); drop(.78, (255, 170, 45, 255)); drop(.55, (255, 226, 112, 255)); drop(.32, (255, 255, 235, 255), .8)
    # fins
    fin = (229, 72, 77, 255); fin_d = (150, 35, 60, 255)
    d.polygon([P(-24, -26), P(-52, 2), P(-52, -42), P(-24, -74)], fill=fin, outline=fin_d)
    d.polygon([P(24, -26), P(52, 2), P(52, -42), P(24, -74)], fill=fin, outline=fin_d)
    d.polygon([P(-24, -26), P(-52, 2), P(-52, -8), P(-24, -40)], fill=(190, 48, 70, 255))
    d.polygon([P(24, -26), P(52, 2), P(52, -8), P(24, -40)], fill=(190, 48, 70, 255))
    # center fin
    d.polygon([P(-6, -10), P(0, 14 if False else 8), P(6, -10)], fill=(150, 35, 60, 255))
    # nozzle
    d.polygon([P(-15, -8), P(15, -8), P(21, 6), P(-21, 6)], fill=(71, 85, 105, 255), outline=(30, 41, 59, 255))
    d.rectangle([P(-21, 3)[0], P(0, 3)[1], P(21, 6)[0], P(0, 7)[1]], fill=(30, 41, 59, 255))
    # body
    total = 134; n = 60
    left = []; right = []; shade = []
    for i in range(n + 1):
        t = i / n; y = -6 - t * total; hw = profile(t)
        left.append(P(-hw, y)); right.append(P(hw, y))
        shade.append(P(min(hw, max(11, hw)), y) if hw > 11 else None)
    d.polygon(left + right[::-1], fill=(232, 238, 252, 255), outline=(100, 116, 160, 255))
    # right shading
    sh = []; sh2 = []
    for i in range(n + 1):
        t = i / n; y = -6 - t * total; hw = profile(t)
        if hw > 12: sh.append(P(12, y)); sh2.append(P(hw, y))
    if sh: d.polygon(sh + sh2[::-1], fill=(190, 201, 232, 255))
    # nose cone (red) t>0.66
    nl = []; nr = []
    for i in range(int(.66 * n), n + 1):
        t = i / n; y = -6 - t * total; hw = profile(t); nl.append(P(-hw, y)); nr.append(P(hw, y))
    d.polygon(nl + nr[::-1], fill=(229, 72, 77, 255), outline=(150, 35, 60, 255))
    ns = []; ns2 = []
    for i in range(int(.66 * n), n + 1):
        t = i / n; y = -6 - t * total; hw = profile(t)
        if hw > 12: ns.append(P(12, y)); ns2.append(P(hw, y))
    if ns: d.polygon(ns + ns2[::-1], fill=(190, 48, 70, 255))
    # bands
    d.rectangle([P(-27, -6 - .30 * total)[0], P(0, -6 - .30 * total)[1], P(27, -6 - .24 * total)[0], P(0, -6 - .24 * total)[1]], fill=(34, 211, 238, 255))
    d.rectangle([P(-27, -6 - .10 * total)[0], P(0, -6 - .10 * total)[1], P(27, -6 - .05 * total)[0], P(0, -6 - .05 * total)[1]], fill=(124, 58, 237, 255))
    # window
    wc = P(0, -6 - .50 * total)
    r = 15 * S
    d.ellipse([wc[0] - r - 3 * S, wc[1] - r - 3 * S, wc[0] + r + 3 * S, wc[1] + r + 3 * S], fill=(71, 85, 130, 255), outline=(30, 41, 59, 255))
    d.ellipse([wc[0] - r, wc[1] - r, wc[0] + r, wc[1] + r], fill=(56, 189, 248, 255))
    d.ellipse([wc[0] - r * .75, wc[1] - r * .1, wc[0] + r * .8, wc[1] + r * .9], fill=(14, 116, 190, 255))
    d.ellipse([wc[0] - r * .6, wc[1] - r * .7, wc[0] - r * .1, wc[1] - r * .25], fill=(255, 255, 255, 230))
    return L, (ox, oy)

# ---------- text ----------
def gradient_text(img, xy, text, f, c1, c2):
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).text(xy, text, font=f, fill=255)
    bbox = mask.getbbox()
    if not bbox: return
    grad = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    x0, x1 = bbox[0], bbox[2]
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0)
        gd.line([x, bbox[1], x, bbox[3]], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    img.paste(grad, (0, 0), mask)

def fit_font(path, text, max_w, start):
    s = start
    while ImageFont.truetype(path, int(s * S)).getlength(text) > max_w * S and s > 8: s -= .5
    return ImageFont.truetype(path, int(s * S))

def draw_text(img, p):
    """p: 0..1 reveal progress"""
    if p <= 0: return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    x = 52 * S
    fh = ImageFont.truetype(MONO, int(15 * S))
    d.text((x, 108 * S), "> HEY, I'M", font=ImageFont.truetype(BOLD, int(26 * S)), fill=(165, 243, 252, 255))
    ft = fit_font(BOLD, "PRIYANSHU KUMAR GUPTA", 560, 44)
    gradient_text(layer, (x, 142 * S), "PRIYANSHU KUMAR GUPTA", ft, (255, 255, 255), (167, 139, 250))
    d.line([x, 214 * S, x + 150 * S, 214 * S], fill=(34, 211, 238, 255), width=3 * S)
    d.line([x + 156 * S, 214 * S, x + 176 * S, 214 * S], fill=(124, 58, 237, 255), width=3 * S)
    fs = fit_font(SANS, "Full-Stack Developer  |  Computer Science Undergraduate  |  Problem Solver", 600, 15)
    d.text((x, 232 * S), "Full-Stack Developer  |  Computer Science Undergraduate  |  Problem Solver", font=fs, fill=(226, 232, 240, 255))
    d.text((x, 266 * S), "Building ideas into digital experiences.", font=ImageFont.truetype(MONO, int(14 * S)), fill=(103, 232, 249, 255))
    a = layer.getchannel("A").point(lambda v: int(v * min(1, p)))
    layer.putalpha(a)
    # slight slide
    off = int((1 - min(1, p)) * 14 * S)
    img.alpha_composite(layer, (0, off) if off == 0 else (0, 0)) if off == 0 else img.alpha_composite(layer.crop((0, 0, img.size[0], img.size[1] - off)), (0, off))

# ---------- smoke ----------
class Puff:
    def __init__(s, x, y, vx, vy, r0, grow, life): s.x, s.y, s.vx, s.vy, s.r, s.grow, s.life, s.age = x, y, vx, vy, r0, grow, life, 0
puffs = []

def ease_out(t): return 1 - (1 - t) ** 3

def rocket_state(f):
    X0, YH = 700, 318          # hover position (nozzle)
    A, B, C, D = 14, 30, 82, 0   # enter / ignite / (launch end)
    if f < A:
        t = ease_out(f / A); return X0, YH + (1 - t) * 230, 0, 0, 0
    if f < B:
        k = (f - A) / (B - A); return X0 + math.sin(f * 2.6) * 1.2 * k, YH + math.sin(f * 3.1) * 1.0 * k, 0, k, 0
    t = (f - B) / (C - B)
    dist = YH + 330
    y = YH - dist * (t ** 2.0)
    x = X0 + 150 * (t ** 1.7)
    vx = 150 * 1.7 * t ** .7; vy = dist * 2 * t
    ang = math.degrees(math.atan2(vx, vy)) * .9
    return x, y, ang, 1.0, 1

def frame(f):
    img = BG.copy(); draw_stars(img, f)
    x, y, ang, power, launched = rocket_state(f)
    # spawn smoke
    if 14 <= f < 96:
        rate = 3 if f < 30 else 2
        for _ in range(rate):
            base_y = y + 8 if not launched else y + 10
            if not launched or f < 82:
                spread = (2.8 if not launched else 1.4)
                dirx = random.choice([-1, 1])
                puffs.append(Puff(x + random.uniform(-10, 10), min(base_y, 352) if not launched else base_y,
                                  dirx * random.uniform(.6, spread) * (1.0 if not launched else .6),
                                  random.uniform(-.3, .5) if not launched else random.uniform(1.0, 2.2),
                                  random.uniform(10, 16), random.uniform(.9, 1.7), random.uniform(26, 40)))
    smoke = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(smoke)
    for p in puffs:
        a = max(0, 1 - p.age / p.life) ** 1.3
        r = (p.r + p.age * p.grow) * S
        col = (205, 200, 232, int(150 * a)) if p.age < p.life * .5 else (150, 146, 190, int(120 * a))
        sd.ellipse([p.x * S - r, p.y * S - r, p.x * S + r, p.y * S + r], fill=col)
        p.x += p.vx; p.y += p.vy; p.vx *= .97; p.age += 1
    puffs[:] = [p for p in puffs if p.age < p.life]
    img = Image.alpha_composite(img, smoke.filter(ImageFilter.GaussianBlur(5 * S)))
    # rocket
    if y < H + 200:
        flame_len = 0 if power == 0 else (22 + 70 * min(1, power) + (80 * ((f - 30) / 52) if launched else 0)) * (1 + .12 * math.sin(f * 2.3) + random.uniform(-.05, .05))
        fw = 15 + 5 * min(1, power)
        L, (ox, oy) = rocket_layer(flame_len, fw, f * .9)
        L = L.rotate(-ang, resample=Image.BICUBIC, center=(ox, oy))
        img.alpha_composite(L, (int(x * S - ox), int(y * S - oy)))
    # text
    draw_text(img, (f - 46) / 22)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)

frames = []
for f in range(N_FRAMES):
    frames.append(frame(f))
    if f in (6, 22, 44, 62, 78, 97): frames[-1].save(f"/tmp/prev_{f:03d}.png")

pal = [im.quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in frames]
durations = [55] * N_FRAMES; durations[-1] = 3200
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True, disposal=1)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
