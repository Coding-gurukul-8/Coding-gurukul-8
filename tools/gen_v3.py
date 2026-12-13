"""v3: expressive boy + animated project banners (links.json) + hero/activity/footer scenes."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gen_v2 as G
from gen_v2 import S, F, BOLD, SANS, MONO, MONOB, CYAN, ASSETS, make_bg, gen_stars, draw_stars, save_gif, finish, bubble, paste_c, planet_sprite, shooting_star
from boy3 import boy3, sparkle, lightbulb
import boy3 as boy_mod

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LINKS = json.load(open(os.path.join(ROOT, "links.json")))
ease = lambda u: u * u * (3 - 2 * u)
lerp = lambda a, b, u: a + (b - a) * u
def clamp01(u): return max(0.0, min(1.0, u))

# ================================================================= project banners
STATUS = {"pub": ("VERIFIED · PUBLIC REPO · TEAM PROJECT", (52, 211, 153)), "dev": ("DEVELOPER-SUPPLIED · SOURCE NOT PUBLIC", (251, 191, 36)),
          "wip": ("DEVELOPER-SUPPLIED · IN DEVELOPMENT", (251, 191, 36)), "plan": ("PLANNED · BLUEPRINT STAGE", (167, 139, 250))}

def rrect(d, box, r, fill=None, outline=None, w=1): d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill, outline=outline, width=int(w * S))

def banner_base(W, H, accent, seed):
    h, w = H * S, W * S
    xs = np.linspace(0, 1, w)[None, :, None]; ys = np.linspace(0, 1, h)[:, None, None]
    c0, c1 = np.array([9, 13, 42.]), np.array([26, 17, 78.]); t = np.clip((xs * .6 + ys * .4), 0, 1)
    img = Image.fromarray((c0 + (c1 - c0) * t).astype("uint8").repeat(1, 0)[:h, :w] if False else np.broadcast_to(c0 + (c1 - c0) * t, (h, w, 3)).astype("uint8")).convert("RGBA")
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([(W * .58) * S, (-H * .3) * S, (W * 1.08) * S, (H * .95) * S], fill=accent + (70,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40 * S)))
    r = random.Random(seed); d = ImageDraw.Draw(img)
    for _ in range(50):
        x, y, rr = r.uniform(470, W - 6), r.uniform(6, H - 6), r.choice([.6, .8, 1.1, 1.4]); d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=(255, 255, 255, int(r.uniform(90, 200))))
    fl = Image.new("RGBA", img.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    for q in range(-8, 9): fd.line([(690 + q * 16) * S, 132 * S, (690 + q * 58) * S, H * S], fill=accent + (60,), width=S)
    for y in (134, 142, 153, 167, 184): fd.line([470 * S, y * S, W * S, y * S], fill=accent + (int(20 + (y - 130)),), width=S)
    img.alpha_composite(fl); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=accent + (130,), width=2 * S)
    for (cx, cy, sx, sy) in [(0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)]:
        d.line([cx * S, (cy + sy * 22) * S, cx * S, cy * S, (cx + sx * 22) * S, cy * S], fill=accent + (255,), width=4 * S)
    return img

def banner_text(img, num, title, tagline, status, stack, accent, link_key):
    d = ImageDraw.Draw(img); st, scol = STATUS[status]
    d.text((34 * S, 26 * S), f"MISSION {num}", font=F(MONO, 12), fill=accent + (255,), anchor="lm")
    for q in range(5, 0, -1): d.text(((34 + q * .7) * S, (62 + q * .7) * S), title, font=F(BOLD, 28), fill=tuple(int(v * .42) for v in accent) + (255,), anchor="lm")
    d.text((34 * S, 62 * S), title, font=F(BOLD, 28), fill=(248, 250, 252, 255), anchor="lm")
    d.text((34 * S, 90 * S), tagline, font=F(SANS, 13.5), fill=(203, 213, 225, 255), anchor="lm")
    cf = F(MONOB, 10.5); cw = cf.getlength(st) / S + 24
    ch = Image.new("RGBA", img.size, (0, 0, 0, 0)); rrect(ImageDraw.Draw(ch), (34, 106, 34 + cw, 128), 11, fill=scol + (40,), outline=scol + (210,), w=1.3)
    base_bg = img.crop((0, 0, 1, 1)); img.alpha_composite(ch); d = ImageDraw.Draw(img)
    d.text(((34 + cw / 2) * S, 117 * S), st, font=cf, fill=scol + (255,), anchor="mm")
    lk = LINKS.get(link_key, {}); y = 138
    for label, url in (("OPEN REPOSITORY  ↗", lk.get("repo")), ("LIVE DEMO  ↗", lk.get("demo"))):
        if url:
            pf = F(MONOB, 11); pw = pf.getlength(label) / S + 26
            rrect(d, (34, y, 34 + pw, y + 24), 12, fill=accent + (255,)); d.text(((34 + pw / 2) * S, (y + 12) * S), label, font=pf, fill=(8, 10, 30, 255), anchor="mm"); y += 30
    sf = F(MONO, 11.5)
    while sf.getlength(stack) > 430 * S: sf = G.ImageFont.truetype(MONO, sf.size - 1)
    d.text((34 * S, 182 * S), stack, font=sf, fill=(148, 163, 184, 255), anchor="lm")

def make_banner(fn, key, num, title, tagline, status, stack, accent, scene, seed, N=36):
    W, H = 880, 196; base = banner_base(W, H, accent, seed); banner_text(base, num, title, tagline, status, stack, accent, key); frames = []
    boy_mod.PERIOD[0] = N
    for i in range(N * 2):
        img = base.copy(); scene(img, i / 2, N, accent); frames.append(finish(img, W, H))
    save_gif(frames, fn, 255, 40)

def pen(d, x, y, ang, col, L=34):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    pts = [(x - ux * L / 2 + px * 3, y - uy * L / 2 + py * 3), (x + ux * L / 2 + px * 3, y + uy * L / 2 + py * 3), (x + ux * (L / 2 + 6), y + uy * (L / 2 + 6)), (x + ux * L / 2 - px * 3, y + uy * L / 2 - py * 3), (x - ux * L / 2 - px * 3, y - uy * L / 2 - py * 3)]
    d.polygon([(a_ * S, b_ * S) for a_, b_ in pts], fill=col + (255,))

# ---- scene 1: Stationery World
def scene_stationery(img, f, N, acc):
    d = ImageDraw.Draw(img); u0 = f / N; k = .88; bx, by = 800, 182
    cx0, cy0 = 640, 116 + 1.4 * math.sin(2 * math.pi * u0 * 2)
    items = [("pencil", (250, 204, 21)), ("book", (96, 165, 250)), ("ruler", (244, 114, 182))]
    for i, (kind, col) in enumerate(items):
        u = (u0 + i / 3) % 1
        if u < .62:
            e = ease(u / .62); x = 620 + i * 28 + 5 * math.sin(u * 9); y = lerp(16, cy0 + 4, e * e); ang = 40 * math.sin(u * 7 + i)
            if kind == "pencil": pen(d, x, y, ang - 50, col, 32)
            elif kind == "book":
                d.polygon([((x - 13) * S, (y - 15) * S), ((x + 13) * S, (y - 15) * S), ((x + 13) * S, (y + 15) * S), ((x - 13) * S, (y + 15) * S)], fill=col + (255,)); d.rectangle([(x - 13) * S, (y - 15) * S, (x - 9) * S, (y + 15) * S], fill=(30, 64, 175, 255))
            else:
                d.rounded_rectangle([(x - 20) * S, (y - 4) * S, (x + 20) * S, (y + 4) * S], radius=2 * S, fill=col + (255,))
                for tx in range(-16, 17, 8): d.line([(x + tx) * S, (y - 4) * S, (x + tx) * S, (y - 1) * S], fill=(120, 20, 70, 255), width=S)
        elif u < .85:
            e = (u - .62) / .23; sf = F(BOLD, 13); d.text(((636 + i * 26) * S, (cy0 - 22 - 22 * e) * S), "+1", font=sf, fill=acc + (int(255 * (1 - e)),), anchor="mm")
    # basket + wheels
    pts = [(cx0 - 52, cy0 - 6), (cx0 + 52, cy0 - 6), (cx0 + 40, cy0 + 40), (cx0 - 40, cy0 + 40)]
    d.polygon([(a * S, b * S) for a, b in pts], fill=(14, 22, 64, 235), outline=acc + (255,)); d.line([(a * S, b * S) for a, b in pts + [pts[0]]], fill=acc + (255,), width=3 * S)
    for gx in range(-36, 40, 18): d.line([(cx0 + gx) * S, (cy0 - 4) * S, (cx0 + gx * .78) * S, (cy0 + 38) * S], fill=acc + (110,), width=S)
    for wx in (-28, 28):
        wc = (cx0 + wx, cy0 + 56); d.ellipse([(wc[0] - 10) * S, (wc[1] - 10) * S, (wc[0] + 10) * S, (wc[1] + 10) * S], fill=(15, 23, 42, 255), outline=(226, 232, 240, 255), width=2 * S)
        a = 2 * math.pi * u0 * 2
        for q in range(3): aa = a + q * math.pi / 1.5; d.line([wc[0] * S, wc[1] * S, (wc[0] + 8 * math.cos(aa)) * S, (wc[1] + 8 * math.sin(aa)) * S], fill=(226, 232, 240, 255), width=S)
    d.line([(cx0 + 52) * S, (cy0 - 6) * S, (cx0 + 70) * S, (cy0 - 18) * S], fill=(226, 232, 240, 255), width=3 * S)
    handle = lambda im, hx, hy, ang, kk: ImageDraw.Draw(im).line([hx, hy, (cx0 + 70) * S, (cy0 - 18) * S], fill=(226, 232, 240, 255), width=3 * S)
    boy3(img, bx, by, f * 1.0, k, dict(arm_r=("ik", -44, -80, 1), arm_l=("follow", -2, 6, 1), mouth="grin", brow=(.6, -.2), look=(-1, .25), tilt=4 * math.sin(2 * math.pi * u0), lean=-2, hr=handle, foot_tap=True))

# ---- scene 2: DineLuxe
def scene_dine(img, f, N, acc):
    d = ImageDraw.Draw(img); u0 = f / N; k = .88; bx, by = 800, 182
    # real-time order flow line
    d.line([520 * S, 150 * S, 690 * S, 150 * S], fill=acc + (120,), width=2 * S)
    for (nx, lab) in ((510, "TABLE"), (700, "KITCHEN")):
        d.ellipse([(nx - 9) * S, 141 * S, (nx + 9) * S, 159 * S], fill=(10, 14, 44, 255), outline=acc + (255,), width=2 * S); d.text((nx * S, 174 * S), lab, font=F(MONOB, 9), fill=(203, 213, 225, 255), anchor="mm")
    for i in range(3):
        u = (u0 + i / 3) % 1; x = lerp(512, 698, u); a = int(255 * math.sin(math.pi * u) ** .6)
        rrect(d, (x - 11, 132, x + 11, 150 - 0), 3, fill=(253, 230, 138, a)); d.line([(x - 7) * S, 138 * S, (x + 7) * S, 138 * S], fill=(120, 80, 10, a), width=S); d.line([(x - 7) * S, 143 * S, (x + 3) * S, 143 * S], fill=(120, 80, 10, a), width=S)
    # tray + cloche follow the raised hand
    sway = 2 * math.sin(2 * math.pi * u0 * 2)
    def tray(im, hx, hy, ang, kk):
        dd = ImageDraw.Draw(im); ty = hy - 10 * S + sway * S
        dd.ellipse([hx - 44 * S, ty - 6 * S, hx + 44 * S, ty + 6 * S], fill=(226, 232, 240, 255), outline=(148, 163, 184, 255), width=S)
        dd.pieslice([hx - 28 * S, ty - 40 * S, hx + 28 * S, ty + 16 * S], 180, 360, fill=acc + (255,), outline=(255, 255, 255, 255), width=S)
        dd.ellipse([hx - 4 * S, ty - 46 * S, hx + 4 * S, ty - 38 * S], fill=(255, 255, 255, 255))
        dd.arc([hx - 20 * S, ty - 30 * S, hx + 4 * S, ty - 6 * S], 200, 280, fill=(255, 255, 255, 200), width=2 * S)
        for q in range(3):
            ph = (u0 * 2 + q / 3) % 1; sx = hx + (q - 1) * 14 * S + 4 * S * math.sin(ph * 6.28 * 2); sy = ty - 52 * S - ph * 30 * S
            dd.line([sx, sy, sx + 3 * S * math.sin(ph * 12), sy - 8 * S], fill=(226, 232, 240, int(200 * (1 - ph))), width=2 * S)
    pulse = 1 + .04 * math.sin(2 * math.pi * u0 * 4); show = .25 < u0 < .7
    boy3(img, bx, by, f, k, dict(arm_r=(20, -80), arm_l=(132, 48), mouth="open", brow=(.5, -.1), look=(-.8, -.3), tilt=-4 + 3 * math.sin(2 * math.pi * u0), hr=tray))
    if show: bubble(img, 640, 52, "ORDER UP!", 13, pulse)

# ---- scene 3: IPL
def scene_ipl(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 640, 182
    # bat angle timeline
    if u < .25: beta = -128 + 4 * math.sin(u * 30)
    elif u < .42: beta = lerp(-128, -8, ease((u - .25) / .17) ** 1.3)
    elif u < .56: beta = lerp(-8, 24, ease((u - .42) / .14))
    else: beta = lerp(24, -128, ease((u - .56) / .44))
    def bat(im, hx, hy, ang, kk):
        dd = ImageDraw.Draw(im); a = math.radians(beta); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        L = 62 * S
        pts = [(hx - ux * 6 * S + px * 2 * S, hy - uy * 6 * S + py * 2 * S), (hx + ux * 22 * S + px * 3 * S, hy + uy * 22 * S + py * 3 * S), (hx + ux * L + px * 8 * S, hy + uy * L + py * 8 * S), (hx + ux * L - px * 8 * S, hy + uy * L - py * 8 * S), (hx + ux * 22 * S - px * 3 * S, hy + uy * 22 * S - py * 3 * S), (hx - ux * 6 * S - px * 2 * S, hy - uy * 6 * S - py * 2 * S)]
        dd.polygon(pts, fill=(231, 190, 120, 255), outline=(150, 100, 40, 255)); dd.line([hx, hy, hx + ux * 20 * S, hy + uy * 20 * S], fill=(30, 41, 59, 255), width=4 * S)
    boy3(img, bx, by, f, k, dict(arm_r=("ik", 22, -82, -1), arm_l=("follow", -5, 3, -1), mouth="smirk" if u < .42 else "grin", brow=(.2, .5) if u < .42 else (.7, -.1), look=(1, -.2) if u < .42 else (1, -.6), tilt=3, hr=bat, foot_tap=False))
    d = ImageDraw.Draw(img)
    # ball
    if u < .42:
        e = u / .42; bxp, byp = lerp(870, 700, ease(e) ** .8), lerp(60, 112, e) + 6 * math.sin(e * 12)
        vis = True
    else:
        e = (u - .42) / .22; bxp, byp = lerp(700, 884, e), lerp(112, -10, e ** .7); vis = e < 1
    if vis:
        if u >= .42:
            for q in range(1, 6): d.ellipse([(bxp - q * 10 - 3) * S, (byp + q * 6 - 3) * S, (bxp - q * 10 + 3) * S, (byp + q * 6 + 3) * S], fill=(255, 255, 255, int(150 - q * 25)))
        d.ellipse([(bxp - 7) * S, (byp - 7) * S, (bxp + 7) * S, (byp + 7) * S], fill=(220, 38, 38, 255), outline=(254, 202, 202, 255), width=S); d.arc([(bxp - 5) * S, (byp - 5) * S, (bxp + 5) * S, (byp + 5) * S], 200, 340, fill=(255, 255, 255, 255), width=S)
    if .42 <= u < .52: sparkle(d, 704 * S, 112 * S, (20 - (u - .42) * 120) * S)
    # win-probability meter (no numbers)
    r = .5 + .2 * math.sin(2 * math.pi * u * 1); x0, x1, y = 700, 856, 16
    d.text((x0 * S, (y - 2) * S), "WIN PROBABILITY", font=F(MONOB, 9), fill=(203, 213, 225, 255), anchor="lb")
    rrect(d, (x0, y + 2, x1, y + 14), 6, fill=(15, 23, 42, 255)); rrect(d, (x0, y + 2, x0 + (x1 - x0) * r, y + 14), 6, fill=acc + (255,)); rrect(d, (x0 + (x1 - x0) * r, y + 2, x1, y + 14), 6, fill=(244, 114, 182, 255))

# ---- scene 4: Crop disease
def scene_crop(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 770, 182; lx, ly = 585, 104 + 3 * math.sin(2 * math.pi * u * 2)
    ang = math.radians(-32 + 4 * math.sin(2 * math.pi * u)); ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for s in np.linspace(-1, 1, 24): pts.append((s * 62, 38 * (1 - s * s) ** .9))
    for s in np.linspace(1, -1, 24): pts.append((s * 62, -38 * (1 - s * s) ** .9))
    rot = lambda p: (lx + p[0] * ca - p[1] * sa, ly + p[0] * sa + p[1] * ca)
    d.polygon([(rot(p)[0] * S, rot(p)[1] * S) for p in pts], fill=(34, 160, 90, 255), outline=(167, 243, 208, 255))
    d.line([(rot((-62, 0))[0] * S, rot((-62, 0))[1] * S), (rot((62, 0))[0] * S, rot((62, 0))[1] * S)], fill=(190, 242, 210, 255), width=2 * S)
    for vx in (-36, -12, 14, 38):
        for sg in (-1, 1): d.line([rot((vx, 0))[0] * S, rot((vx, 0))[1] * S, rot((vx + 14, sg * 22))[0] * S, rot((vx + 14, sg * 22))[1] * S], fill=(190, 242, 210, 200), width=S)
    spots = [(-26, -12), (6, 14), (34, -8)]
    scan = lerp(-70, 70, (u * 1.0) % 1)
    for i, sp in enumerate(spots):
        c = rot(sp); d.ellipse([(c[0] - 6) * S, (c[1] - 5) * S, (c[0] + 6) * S, (c[1] + 5) * S], fill=(120, 70, 30, 255))
        if scan > sp[0] + 4:
            bw = 13; d.rectangle([(c[0] - bw) * S, (c[1] - bw) * S, (c[0] + bw) * S, (c[1] + bw) * S], outline=(248, 113, 113, 255), width=2 * S)
    sx0 = rot((scan, -40)); sx1 = rot((scan, 40)); d.line([sx0[0] * S, sx0[1] * S, sx1[0] * S, sx1[1] * S], fill=(34, 211, 238, 255), width=3 * S)
    gl = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).line([sx0[0] * S, sx0[1] * S, sx1[0] * S, sx1[1] * S], fill=(34, 211, 238, 160), width=12 * S); img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(5 * S)))
    d = ImageDraw.Draw(img)
    dots = "." * (int(u * 12) % 4); d.text((540 * S, 172 * S), "SCANNING LEAF" + dots, font=F(MONOB, 11), fill=(103, 232, 249, 255), anchor="lm")
    # magnifier in hand
    mdir = math.radians(200)
    def mag(im, hx, hy, a_, kk):
        dd = ImageDraw.Draw(im); ux, uy = math.cos(mdir), math.sin(mdir)
        ex, ey = hx + ux * 26 * S, hy + uy * 26 * S; dd.line([hx, hy, ex, ey], fill=(120, 80, 40, 255), width=5 * S)
        cx, cy = ex + ux * 24 * S, ey + uy * 24 * S; gls = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gls).ellipse([cx - 25 * S, cy - 25 * S, cx + 25 * S, cy + 25 * S], fill=(186, 230, 253, 55), outline=(226, 232, 240, 255), width=4 * S); im.alpha_composite(gls); dd = ImageDraw.Draw(im)
        dd.arc([cx - 18 * S, cy - 18 * S, cx + 18 * S, cy + 18 * S], 200, 260, fill=(255, 255, 255, 220), width=2 * S)
    boy3(img, bx, by, f, k, dict(arm_r=("ik", -40, -78, 1), arm_l=(100, 92), mouth="o" if (u * 3) % 1 < .5 else "smile", brow=(.8, -.3), look=(-1, 0), tilt=-3, hr=mag))

# ---- scene 5: Edukul
def scene_edukul(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 770, 182
    # orbiting books
    for i, col in enumerate([(244, 114, 182), (56, 189, 248), (250, 204, 21), (52, 211, 153)]):
        a = 2 * math.pi * (u + i / 4); x = 610 + 120 * math.cos(a); y = 100 + 34 * math.sin(a) + 4 * math.sin(a * 3); sc = .8 + .25 * math.sin(a)
        w_, h_ = 22 * sc, 28 * sc
        d.rounded_rectangle([(x - w_ / 2) * S, (y - h_ / 2) * S, (x + w_ / 2) * S, (y + h_ / 2) * S], radius=3 * S, fill=col + (255,)); d.rectangle([(x - w_ / 2) * S, (y - h_ / 2) * S, (x - w_ / 2 + 4 * sc) * S, (y + h_ / 2) * S], fill=(15, 23, 42, 160)); d.line([(x - 3) * S, (y - 5 * sc) * S, (x + 7 * sc) * S, (y - 5 * sc) * S], fill=(255, 255, 255, 200), width=S)
    # open book in hands (flip animation)
    bkx, bky = bx + 0 * k, by - 84 * k
    def book(im, hx, hy, a_, kk):
        pass
    boy3(img, bx, by, f, k, dict(arm_r=("ik", 13, -66, 1), arm_l=("ik", -13, -66, -1), mouth="smile", brow=(.3, -.2), look=(0, .9), tilt=5 + 2 * math.sin(2 * math.pi * u), eyes="open"))
    d = ImageDraw.Draw(img); cx, cy = bx * S, (by - 84 * k) * S
    for sg in (-1, 1):
        d.polygon([(cx, cy - 16 * S), (cx + sg * 34 * S, cy - 22 * S), (cx + sg * 34 * S, cy + 12 * S), (cx, cy + 18 * S)], fill=(248, 250, 252, 255), outline=(148, 163, 184, 255))
        for q in range(3): d.line([cx + sg * 6 * S, cy - 8 * S + q * 7 * S, cx + sg * 28 * S, cy - 12 * S + q * 6.5 * S], fill=(148, 163, 184, 255), width=S)
    fl = math.cos(2 * math.pi * u * 2)  # page flip
    d.polygon([(cx, cy - 16 * S), (cx + fl * 34 * S, cy - 22 * S - 4 * S * (1 - abs(fl))), (cx + fl * 34 * S, cy + 12 * S), (cx, cy + 18 * S)], fill=(226, 232, 240, 255), outline=(148, 163, 184, 255))
    # lightbulb idea pops
    if .5 < u < .95:
        e = (u - .5) / .45; sc = (ease(clamp01(e / .25)) * 1.15 if e < .25 else 1.0) * (1 - clamp01((e - .85) / .15))
        lightbulb(img, bx * S + 8 * S, (by - 192 * k) * S, max(.05, sc) * .8, glow=sc)

SCENES = [("mission-01-stationery-world.gif", "stationery-world", "01", "Stationery World", "Educational stationery e-commerce with customer & admin workflows", "dev",
           "React · Vite · Node.js · Express · Prisma · PostgreSQL · Supabase", (56, 189, 248), scene_stationery),
          ("mission-02-dineluxe.gif", "dineluxe", "02", "DineLuxe / RestaurantOS", "Multi-tenant, real-time restaurant operating system", "wip",
           "Next.js · TypeScript · Tailwind · Node.js · Express · Supabase · Redis · Socket.IO · Zod", (245, 158, 11), scene_dine),
          ("mission-03-ipl-victory-predictor.gif", "ipl", "03", "IPL Victory Predictor", "ML-powered second-innings win-probability predictor", "dev",
           "React · TypeScript · Node.js · Express · Python · FastAPI · scikit-learn", (52, 211, 153), scene_ipl),
          ("mission-04-crop-disease-detection.gif", "crop", "04", "Crop Disease Detection", "Image-based crop disease detection — collaborative AI/ML project", "pub",
           "TensorFlow/Keras · FastAPI · PostgreSQL · React · TypeScript", (74, 222, 128), scene_crop),
          ("mission-05-edukul.gif", "edukul", "05", "Edukul", "Digital educational library — accessible academic resources", "plan",
           "Next.js · TypeScript · Tailwind CSS · Prisma · PostgreSQL · Supabase", (167, 139, 250), scene_edukul)]

def run_banners(only=None):
    for i, (fn, key, num, title, tag, st, stack, acc, sc) in enumerate(SCENES):
        if only and key not in only: continue
        make_banner(fn, key, num, title, tag, st, stack, acc, sc, seed=i + 1)

# ================================================================= hero (waving boy with personality)
def hero_boy(img, f):
    boy_mod.PERIOD[0] = 120; loop = boy_mod.loop
    wv = math.sin(f * loop(.55))
    looking_text = f < 46
    pose = dict(arm_r=(-38 + 7 * wv, -76 + 26 * math.sin(f * loop(.55) - .7)), arm_l=("ik", -20, -52, -1) if False else (112, 96), wave_fingers=True,
                mouth="open" if (f // 8) % 3 != 2 else "grin", brow=(.5 + .4 * (f % 40 < 6), -.15), look=(-1, .15) if looking_text else (0, -.1) if f < 80 else (-.5, 0),
                tilt=5 * math.sin(f * .1), eyes="happy" if (f // 30) % 4 == 3 and f % 30 < 8 else "open", foot_tap=True)
    boy3(img, 700, 334, f, 1.22, pose)

def run_hero():
    G.HOOKS["hero"] = hero_boy; G.scene_hero()

# ================================================================= activity day-in-the-life
def scene_activity():
    boy_mod.PERIOD[0] = 150
    W, H, N = 880, 330, 150
    BG = make_bg(W, H, 5); stars = gen_stars(W, H, 80, 11); code_font = F(MONO, 14); cw = code_font.getlength("M") / S
    px0, py0, px1, py1 = 440, 24, 836, 268
    panel = Image.new("RGBA", BG.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], radius=14 * S, fill=(7, 10, 30, 238), outline=(34, 211, 238, 200), width=2 * S)
    pd.rounded_rectangle([px0 * S, py0 * S, px1 * S, (py0 + 30) * S], radius=14 * S, fill=(16, 21, 64, 255)); pd.rectangle([px0 * S, (py0 + 16) * S, px1 * S, (py0 + 30) * S], fill=(16, 21, 64, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): pd.ellipse([(px0 + 14 + i * 18) * S, (py0 + 9) * S, (px0 + 26 + i * 18) * S, (py0 + 21) * S], fill=c)
    pd.text(((px0 + px1) / 2 * S, (py0 + 15) * S), "mission.js", font=F(MONO, 12), fill=(148, 163, 184, 255), anchor="mm")
    gl = Image.new("RGBA", BG.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], radius=14 * S, outline=(34, 211, 238, 160), width=6 * S)
    BG = Image.alpha_composite(BG, gl.filter(ImageFilter.GaussianBlur(8 * S))); BG = Image.alpha_composite(BG, panel)
    flat = "\n".join(a + c for a, _, c in G.CODE); total = len(flat)
    chips = [("JS", (250, 204, 21), (30, 30, 30), 412, 66), ("TS", (59, 130, 246), (255, 255, 255), 856, 36), ("PY", (52, 211, 153), (6, 40, 30), 856, 150), ("JAVA", (249, 115, 22), (255, 255, 255), 420, 188), ("SQL", (167, 139, 250), (255, 255, 255), 852, 262)]
    frames = []; conf = []; fx, fy = 215, 272
    for f in range(N):
        img = BG.copy(); draw_stars(img, stars, f); shooting_star(img, f, 56, 400, 20, length=100); d = ImageDraw.Draw(img)
        beat = 0 if f < 46 else 1 if f < 80 else 2 if f < 114 else 3
        u = lambda a, b: clamp01((f - a) / (b - a))
        sip = ease(u(46, 56)) - ease(u(70, 80)); mug_pos = lambda s: (lerp(333, 238, s), lerp(250, 150, s))
        pose = dict(foot_tap=False)
        if beat == 0:
            wob = 3 * math.sin(f * .9); pose.update(arm_r=("ik", 17, -46 + wob, 1), arm_l=("ik", -17, -46 - wob, -1), mouth="smile" if f % 30 > 4 else "o", brow=(0, .5), look=(0, .8), tilt=0)
        elif beat == 1:
            pose.update(arm_r=("ik", lerp(30, 8, sip), lerp(-46, -100, sip), 1), arm_l=("ik", -17, -46, -1), mouth="smile", eyes="happy" if sip > .8 else "open", brow=(.3 * sip, -.2), look=(0, .4), tilt=-6 * sip)
        elif beat == 2:
            e = u(86, 100)
            pose.update(arm_r=("ik", lerp(30, 7, ease(u(76, 86))), lerp(-46, -92, ease(u(76, 86))), 1), arm_l=(100, 95), mouth="o" if f < 92 else "smirk" if f < 100 else "grin", brow=(.6, -.3) if f < 92 else (1, -.2), look=(1, -.8), eyes="half" if f < 90 else "open", tilt=8 if f < 100 else 0)
        else:
            jp = abs(math.sin((f - 114) * .35)) * 14
            pose.update(arm_r=(-62 + 8 * math.sin(f * .6), -78), arm_l=(-118 - 8 * math.sin(f * .6 + 1), -102), mouth="grin", eyes="happy", brow=(1, -.4), look=(0, 0), jump=jp, tilt=4 * math.sin(f * .4), foot_tap=False)
        mug = lambda im, hx, hy, a_, kk: None
        if beat == 1 or (beat == 2 and f < 86 and sip > 0):
            def mug(im, hx, hy, a_, kk):
                dd = ImageDraw.Draw(im); dd.rounded_rectangle([hx - 13 * S, hy - 17 * S, hx + 9 * S, hy + 9 * S], radius=4 * S, fill=(244, 244, 250, 255)); dd.arc([hx + 4 * S, hy - 12 * S, hx + 20 * S, hy + 4 * S], 270, 90, fill=(244, 244, 250, 255), width=3 * S)
        pose["hr"] = mug
        boy3(img, 215, fx + 0, f, 1.0, pose, legs=False) if False else boy3(img, 215, 278, f, 1.0, pose, legs=False)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([20 * S, 262 * S, 410 * S, 330 * S], radius=10 * S, fill=(42, 26, 92, 255), outline=(103, 232, 249, 120)); d.rectangle([20 * S, 262 * S, 410 * S, 270 * S], fill=(88, 56, 168, 255))
        # laptop back (covers lower torso / typing hands)
        d.rounded_rectangle([160 * S, 212 * S, 272 * S, 266 * S], radius=8 * S, fill=(148, 163, 184, 255), outline=(100, 116, 139, 255)); d.rectangle([150 * S, 264 * S, 282 * S, 272 * S], fill=(100, 116, 139, 255))
        gl_ = .6 + .4 * math.sin(f * .12); d.ellipse([(216 - 8) * S, (239 - 8) * S, (216 + 8) * S, (239 + 8) * S], fill=(34, 211, 238, int(255 * gl_)))
        if beat == 0 or (beat == 1 and sip < .05) or (beat == 3):
            # mug rests on desk
            if beat != 1 or sip < .05:
                d.rounded_rectangle([320 * S, 240 * S, 346 * S, 266 * S], radius=5 * S, fill=(244, 244, 250, 255)); d.arc([340 * S, 244 * S, 358 * S, 260 * S], 270, 90, fill=(244, 244, 250, 255), width=3 * S)
                for i in range(3):
                    pts = [((333 + i * 6 - 5 + 4 * math.sin(f * .2 + j * .9 + i)) * S, (234 - j * 7) * S) for j in range(5)]; d.line(pts, fill=(226, 232, 240, int(150 - i * 20)), width=2 * S)
        d.rounded_rectangle([46 * S, 240 * S, 72 * S, 264 * S], radius=4 * S, fill=(236, 72, 153, 255))
        for a in (-40, -12, 15, 40):
            an = math.radians(a - 90 + 4 * math.sin(f * .1 + a)); d.line([59 * S, 242 * S, (59 + 26 * math.cos(an)) * S, (242 + 26 * math.sin(an)) * S], fill=(52, 211, 153, 255), width=4 * S)
        if beat == 2 and f >= 92:
            e = u(92, 106); sc = ease(clamp01(e / .3)) * 1.15 if e < .3 else 1.0
            lightbulb(img, 228 * S, 70 * S, max(.05, sc), glow=sc); d = ImageDraw.Draw(img)
        # code typing progress
        n = min(total, int(max(0, f - 6) * (total + 6) / 70)); shown = flat[:n]
        for li, row in enumerate(shown.split("\n")):
            kwlen = len(G.CODE[li][0]) if li < len(G.CODE) and G.CODE[li][1] == "kw" else 0
            for ci, ch in enumerate(row):
                c = (196, 160, 255) if ci < kwlen else (134, 239, 172) if (row[:ci].count('"') % 2 == 1 or ch == '"') else (226, 232, 240)
                d.text(((px0 + 18 + ci * cw) * S, (py0 + 44 + li * 22) * S), ch, font=code_font, fill=c + (255,), anchor="la")
            if li == len(shown.split("\n")) - 1 and n < total and (f // 4) % 2 == 0:
                d.rectangle([(px0 + 18 + len(row) * cw) * S, (py0 + 44 + li * 22) * S, (px0 + 18 + len(row) * cw + 8) * S, (py0 + 44 + li * 22 + 16) * S], fill=CYAN + (255,))
        if f >= 116:
            e = ease(u(116, 126)); rrect(d, (px0 + 18, 242 - 6 * (1 - e), px0 + 250, 262 - 6 * (1 - e)), 8, fill=(16, 185, 129, int(255 * e))); d.text(((px0 + 134) * S, (252 - 6 * (1 - e)) * S), "✓  BUILD PASSED", font=F(DJB if False else BOLD, 12), fill=(255, 255, 255, int(255 * e)), anchor="mm")
        if beat == 3:
            if (f - 114) % 1 == 0:
                for _ in range(3): conf.append([random.uniform(60, 380), random.uniform(-10, 30), random.uniform(-.5, .5), random.uniform(2, 4.5), random.choice([(250, 204, 21), (244, 114, 182), (56, 189, 248), (52, 211, 153), (167, 139, 250)])])
        for p in conf:
            d.rectangle([p[0] * S, p[1] * S, (p[0] + 5) * S, (p[1] + 3) * S], fill=p[4] + (255,)); p[0] += p[2]; p[1] += p[3]
        conf[:] = [p for p in conf if p[1] < 300]
        for i, (lab, bg, fg, cx, cy) in enumerate(chips):
            yy = cy + 5 * math.sin(f * .1 + i * 1.3); w_ = 18 + 5 * len(lab)
            d.rounded_rectangle([(cx - w_ / 2) * S, (yy - 14) * S, (cx + w_ / 2) * S, (yy + 14) * S], radius=8 * S, fill=bg + (255,), outline=(255, 255, 255, 120)); d.text((cx * S, yy * S), lab, font=F(BOLD, 12), fill=fg + (255,), anchor="mm")
        frames.append(finish(img, W, H))
        if f in (30, 62, 98, 130): frames[-1].save(f"/tmp/a_{f:03d}.png")
    save_gif(frames, "coding-boy.gif", 56, 80, hold=500)

def run_footer():
    def fb(img, bx, by, f):
        boy3(img, bx, by, f, .62, dict(arm_r=(-38 + 7 * math.sin(f * boy_mod.loop(.5)), -76 + 26 * math.sin(f * boy_mod.loop(.5) - .7)), arm_l=(112, 96), wave_fingers=True, mouth="open", brow=(.5, -.1), look=(-.3, 0), tilt=4 * math.sin(f * boy_mod.loop(.1)), foot_tap=True))
    G.HOOKS["footer"] = fb; G.scene_footer()


# ================================================================= v4 scenes
def seg(u, a, b): return ease(clamp01((u - a) / (b - a)))

def hero_boy(img, f):
    boy_mod.PERIOD[0] = 120; w = boy_mod.loop
    s = math.sin(f * w(.42)); lag = math.sin(f * w(.42) - .6)
    if 40 <= f <= 96: t = (f - 40) / 56; look = (-1 + .5 * t, .7 - 1.5 * t); tilt = -6 * math.sin(math.pi * t)
    else: look = (-.2, 0); tilt = 2.5 * math.sin(f * w(.1))
    talking = 6 <= f < 34
    boy3(img, 700, 334, f, 1.22, dict(arm_r=(-14 + 5 * s, -88 + 26 * lag), arm_l=(108, 94), wave_fingers=True,
         mouth=("open" if int(f / 3) % 2 else "o") if talking else "grin", brow=(.5, -.15), look=look, tilt=tilt))

def fist(img, x, y, k=.88):
    d = ImageDraw.Draw(img); r = 6 * k
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(247, 194, 150, 255), outline=(150, 90, 64, 255), width=S)
    for i in (-1, 0, 1): d.line([(x + i * 3 * k - 1) * S, (y - 2 * k) * S, (x + i * 3 * k - 1) * S, (y + 4 * k) * S], fill=(196, 130, 94, 255), width=S)

def box(d, x0, y0, x1, y1, r, fill, outline=None, w=1.5): rrect(d, (x0, y0, x1, y1), r, fill=fill, outline=outline, w=w)
def label(d, x, y, s, size, col, font=None, anchor="mm"): d.text((x * S, y * S), s, font=F(font or BOLD, size), fill=col, anchor=anchor)
def phone(d, cx, cy, w, h, screen=(14, 22, 58, 255)):
    box(d, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) * .18, (12, 14, 24, 255), (203, 213, 225, 255))
    box(d, cx - w / 2 + 3, cy - h / 2 + 4, cx + w / 2 - 3, cy + h / 2 - 4, min(w, h) * .1, screen)

def scene_stationery(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 790, 184
    hy = -72; lx, rx = -34, -8      # both hands on one push bar
    barx, bary = bx - 40, by + hy * k
    cx = bx - 118; top = bary + 4
    for i, col in enumerate([(250, 204, 21), (96, 165, 250), (244, 114, 182)]):
        v = (u + i / 3) % 1; ix = cx - 26 + i * 26; y = lerp(14, top + 14, seg(v, 0, .55) ** 2)
        if v < .9:
            if i == 0: pen(d, ix, y, -65 + 20 * v, col, 30)
            elif i == 1: box(d, ix - 11, y - 14, ix + 11, y + 14, 2, col + (255,), (30, 64, 175, 255))
            else: box(d, ix - 17, y - 5, ix + 17, y + 5, 2, col + (255,))
    pts = [(cx - 54, top), (cx + 50, top), (cx + 36, top + 44), (cx - 40, top + 44)]
    d.polygon([(a * S, c * S) for a, c in pts], fill=(14, 22, 64, 255))
    for a, c in zip(pts, pts[1:] + pts[:1]): d.line([a[0] * S, a[1] * S, c[0] * S, c[1] * S], fill=acc + (255,), width=3 * S)
    for gx in range(-36, 40, 18): d.line([(cx + gx) * S, (top + 2) * S, (cx + gx * .8) * S, (top + 42) * S], fill=acc + (150,), width=S)
    d.line([(cx + 36) * S, (top + 44) * S, (cx + 30) * S, (by - 16) * S, (cx - 34) * S, (by - 16) * S], fill=(226, 232, 240, 255), width=3 * S)
    for wx in (cx - 30, cx + 26):
        d.ellipse([(wx - 8) * S, (by - 16) * S, (wx + 8) * S, by * S], fill=(15, 23, 42, 255), outline=(226, 232, 240, 255), width=2 * S)
        a = -4 * math.pi * u
        for q in range(3): d.line([wx * S, (by - 8) * S, (wx + 7 * math.cos(a + q * 2.09)) * S, (by - 8 + 7 * math.sin(a + q * 2.09)) * S], fill=(226, 232, 240, 255), width=S)
    hx1, hx2 = bx + lx * k, bx + rx * k
    boy3(img, bx, by, f, k, dict(arm_r=("at", rx, hy), arm_l=("at", lx, hy), mouth="grin", look=(-.9, .3), walk=4 * math.pi * u * 2, tilt=2 * math.sin(2 * math.pi * u)))
    d = ImageDraw.Draw(img)
    d.line([(cx + 50) * S, top * S, (hx1 - 8) * S, bary * S, (hx2 + 8) * S, bary * S], fill=(226, 232, 240, 255), width=5 * S, joint="curve")
    for hx in (hx1, hx2): fist(img, hx, bary)

def scene_dine(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .84; by = 182; cream = (253, 230, 138, 255)
    # restaurant door and sign
    box(d, 506, 44, 566, 184, 6, (40, 24, 30, 255), acc + (255,), 2.5)
    opening = seg(u, .02, .1) - seg(u, .28, .36)
    box(d, 511, 50, 561, 183, 3, (255, 196, 110, 255))
    box(d, 511, 50, 561 - 40 * opening, 183, 3, (96, 52, 40, 255), acc + (255,))
    box(d, 500, 16, 572, 38, 6, (20, 16, 40, 255), acc + (255,)); label(d, 536, 27, "DineLuxe", 11, cream)
    walk = seg(u, .12, .42); seated = u >= .44 and u < .97
    bx = lerp(548, 746, walk)
    tx = 746
    if seated: box(d, tx - 34, 78, tx + 34, 184, 10, (92, 42, 58, 255), acc + (200,))
    if not seated:
        px, py = 30, -112
        boy3(img, bx, by, f, k, dict(arm_r=("at", px, py), arm_l=(106, 94), mouth="smile", look=(.9, -.1), walk=(u * N * .5) if .12 < u < .42 else None))
        d = ImageDraw.Draw(img); hx, hy = bx + px * k, by + py * k
        phone(d, hx + 3, hy - 12, 20, 34, (240, 253, 244, 255))
        for i in range(4):
            for j in range(4):
                if (i * 3 + j * 5 + i * j) % 3 != 1: box(d, hx - 3 + i * 3.2, hy - 19 + j * 3.2, hx - .5 + i * 3.2, hy - 16.5 + j * 3.2, 0, (15, 23, 42, 255))
        fist(img, hx + 3, hy + 1, k)
        if u < .42 and u > .06: bubble(img, bx + 80, 40, "Table booked ✓", 11)
    else:
        tap = math.sin(u * N * .9) if .52 < u < .66 else 0
        px, py = -12, -76
        boy3(img, tx, 196, f, k, dict(arm_r=("at", 14 + 2 * tap, py + 3 * abs(tap)), arm_l=("at", px, py), mouth="grin" if u > .8 else "smile", eyes="happy" if u > .86 else "open", look=(-.3, .8) if u < .72 else (-.6, .5), tilt=-3), legs=False)
        d = ImageDraw.Draw(img)
        box(d, tx - 66, 140, tx + 66, 150, 4, (226, 232, 240, 255)); box(d, tx - 6, 150, tx + 6, 184, 2, (148, 163, 184, 255))
        hx, hy = tx + px * k, 196 + py * k
        phone(d, hx + 6, hy - 6, 22, 36); 
        for i in range(3): box(d, hx - 1, hy - 18 + i * 8, hx + 13, hy - 12 + i * 8, 2, (acc if u > .55 + i * .03 else (71, 85, 105)) + (255,))
        fist(img, hx - 2, hy + 6, k)
        # phone order screen, enlarged
        if .5 < u < .72:
            box(d, 590, 30, 680, 122, 10, (12, 16, 40, 250), acc + (255,), 2)
            label(d, 635, 43, "MENU", 10, cream)
            for i, item in enumerate(["Paneer tikka", "Butter naan", "Lime soda"]):
                on = u > .55 + i * .04; y = 60 + i * 17
                label(d, 598, y, item, 9, (226, 232, 240, 255), SANS, "lm"); box(d, 662, y - 6, 674, y + 6, 3, (52, 211, 153, 255) if on else (51, 65, 85, 255))
            box(d, 602, 108, 668, 119, 5, acc + (255,)); label(d, 635, 113.5, "PLACE ORDER", 7.5, (20, 16, 40, 255))
        if .7 <= u < .82: bubble(img, 635, 62, "Order placed ✓", 11)
        if u >= .78:
            e = seg(u, .78, .86); fx = lerp(900, tx + 34, e)
            d = ImageDraw.Draw(img); d.ellipse([(fx - 26) * S, 134 * S, (fx + 26) * S, 143 * S], fill=(241, 245, 249, 255))
            if u < .89: d.pieslice([(fx - 20) * S, 112 * S, (fx + 20) * S, 164 * S], 180, 360, fill=(203, 213, 225, 255))
            else:
                d.pieslice([(fx - 17) * S, 124 * S, (fx + 17) * S, 152 * S], 180, 360, fill=(234, 120, 40, 255))
                for q in (-8, 0, 8): d.arc([(fx + q - 4) * S, 104 * S, (fx + q + 4) * S, 122 * S], 100, 260, fill=(226, 232, 240, 255), width=S)
    label(d, 640, 176 if u < .44 else 18, ["SCAN IN", "GET A SEAT", "ORDER ON PHONE", "FOOD SERVED"][0 if u < .2 else 1 if u < .5 else 2 if u < .8 else 3], 10, cream, MONOB)

def scene_ipl(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 640, 182
    keys = [(0, -10, -82, -112), (.22, -16, -90, -128), (.34, 2, -66, -30), (.42, 18, -72, 4), (.56, 10, -108, -62), (.72, 6, -108, -70), (1, -10, -82, -112)]
    for (t0, *a), (t1, *c) in zip(keys, keys[1:]):
        if t0 <= u <= t1: e = ease((u - t0) / (t1 - t0)); gx, gy, ang = (lerp(p, q, e) for p, q in zip(a, c)); break
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    low = (gx + ux * 11, gy + uy * 11)
    boy3(img, bx, by, f, k, dict(arm_r=("at", *low), arm_l=("at", gx, gy), mouth="smirk" if u < .42 else "grin", brow=(.2, .6) if u < .42 else (.7, -.1), look=(1, -.2) if u < .42 else (1, -.6), tilt=3))
    d = ImageDraw.Draw(img)
    hx, hy = bx + gx * k, by + gy * k
    P = lambda l, w: ((hx + ux * l - uy * w) * S, (hy + uy * l + ux * w) * S)
    d.line([P(-7, 0), P(20, 0)], fill=(30, 41, 59, 255), width=int(5 * S))
    for l in (-4, 2, 8, 14): d.line([P(l, -2.5), P(l + 2, 2.5)], fill=(100, 116, 139, 255), width=S)
    d.polygon([P(19, -3), P(27, -7), P(66, -7.5), P(69, -4), P(69, 4), P(66, 7.5), P(27, 7), P(19, 3)], fill=(232, 190, 118, 255), outline=(130, 84, 36, 255))
    d.line([P(28, 0), P(64, 0)], fill=(196, 148, 82, 255), width=2 * S)
    fist(img, hx, hy); fist(img, bx + low[0] * k, by + low[1] * k)
    d = ImageDraw.Draw(img)
    cx_, cy_ = bx + (18 + 52) * k, by - 72 * k
    if u < .42: e = u / .42; p = (lerp(874, cx_, e), lerp(64, cy_, e) + 22 * math.sin(math.pi * e) * e)
    else: e = (u - .42) / .25; p = (lerp(cx_, 890, e), lerp(cy_, -12, e)) if e < 1 else None
    if p:
        if u >= .42:
            for q in range(1, 6): d.ellipse([(p[0] - q * 10 - 2) * S, (p[1] + q * 5 - 2) * S, (p[0] - q * 10 + 2) * S, (p[1] + q * 5 + 2) * S], fill=(254, 202, 202, 255))
        d.ellipse([(p[0] - 6) * S, (p[1] - 6) * S, (p[0] + 6) * S, (p[1] + 6) * S], fill=(220, 38, 38, 255), outline=(254, 226, 226, 255), width=S)
    if .42 <= u < .5: sparkle(d, cx_ * S, cy_ * S, (20 - (u - .42) * 150) * S)
    r = .45 + .28 * seg(u, .42, .6) - .28 * seg(u, .9, 1)
    label(d, 724, 14, "WIN PROBABILITY", 9, (203, 213, 225, 255), MONOB, "lm")
    box(d, 724, 22, 864, 34, 6, (244, 114, 182, 255)); box(d, 724, 22, 724 + 140 * r, 34, 6, acc + (255,))

def leaf(d, cx, cy, sx, sy, ang, spots=True):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    R = lambda x, y: ((cx + x * ca - y * sa) * S, (cy + x * sa + y * ca) * S)
    q = [i / 12 - 1 for i in range(25)]
    d.polygon([R(t * sx, sy * (1 - t * t) ** .9) for t in q] + [R(-t * sx, -sy * (1 - t * t) ** .9) for t in q], fill=(34, 150, 84, 255), outline=(167, 243, 208, 255))
    d.line([R(-sx, 0), R(sx, 0)], fill=(190, 242, 210, 255), width=S)
    for vx in (-.5, -.1, .3):
        for sg in (-1, 1): d.line([R(vx * sx, 0), R((vx + .25) * sx, sg * sy * .6)], fill=(150, 220, 180, 255), width=S)
    if spots:
        for px, py in ((-.42, -.3), (.1, .34), (.52, -.2)):
            x, y = R(px * sx, py * sy); r = sy * .13 * S; d.ellipse([x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5], fill=(214, 180, 50, 255)); d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 62, 26, 255))

def scene_crop(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .88; bx, by = 800, 184
    d.polygon([(a * S, c * S) for a, c in [(520, 160), (580, 160), (572, 188), (528, 188)]], fill=(180, 90, 60, 255))
    d.line([550 * S, 160 * S, 552 * S, 100 * S], fill=(60, 130, 80, 255), width=4 * S)
    leaf(d, 526, 134, 24, 13, 25, False); leaf(d, 558, 90, 48, 28, -22)
    px, py = -52, -100; bob = 1.5 * math.sin(2 * math.pi * u * 2)
    hx, hy = bx + px * k, by + py * k + bob; phx, phy = hx - 22, hy - 4
    scanning = u < .6
    if scanning:
        beam = Image.new("RGBA", img.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
        bd.polygon([((phx - 27) * S, (phy - 4) * S), (590 * S, 56 * S), (590 * S, 128 * S)], fill=(34, 211, 238, 50))
        sy = 56 + 72 * (.5 - .5 * math.cos(2 * math.pi * u / .3))
        bd.line([526 * S, sy * S, 594 * S, sy * S], fill=(103, 232, 249, 255), width=2 * S); img.alpha_composite(beam)
    boy3(img, bx, by, f, k, dict(arm_r=("at", 22, -62), arm_l=("at", px, py + bob / k), mouth="smile" if scanning else "o" if u < .7 else "smile", brow=(.5, .2), look=(-1, .1), tilt=-4))
    d = ImageDraw.Draw(img)
    phone(d, phx, phy, 54, 90, (10, 30, 34, 255)); leaf(d, phx, phy - 6, 20, 12, -22)
    for i, (ox, oy) in enumerate([(-9, -2), (2, -4), (9, -13)]):
        if u > .18 + i * .12: box(d, phx + ox - 5, phy + oy - 5, phx + ox + 5, phy + oy + 5, 1, None, (248, 113, 113, 255), 1.3)
    label(d, phx, phy - 32, "SCAN", 7.5, (103, 232, 249, 255), MONOB)
    box(d, phx - 20, phy + 22, phx + 20, phy + 26, 2, (51, 65, 85, 255)); box(d, phx - 20, phy + 22, phx - 20 + 40 * clamp01(u / .6), phy + 26, 2, acc + (255,))
    fist(img, hx - 2, hy + 16)
    if u >= .62:
        box(d, 586, 14, 706, 52, 8, (12, 30, 30, 250), acc + (255,), 2)
        label(d, 646, 27, "Spots detected", 11, (248, 250, 252, 255)); label(d, 646, 42, "View guidance →", 9, acc + (255,), SANS)
    elif scanning: label(d, 632, 176, "SCANNING LEAF" + "." * (int(u * 20) % 4), 10, (103, 232, 249, 255), MONOB, "lm")

def scene_edukul(img, f, N, acc):
    d = ImageDraw.Draw(img); u = f / N; k = .9; bx, by = 790, 202
    reading = u < .42 or u >= .94
    # large view of the phone screen
    cx, cy = 560, 98; phone(d, cx, cy, 104, 172, (18, 20, 54, 255))
    label(d, cx, cy - 71, "EDUKUL", 12, (221, 214, 254, 255))
    cols = [(244, 114, 182), (56, 189, 248), (250, 204, 21), (52, 211, 153), (167, 139, 250), (249, 115, 22)]
    if u < .2:
        label(d, cx - 42, cy - 56, "Library", 9, (203, 213, 225, 255), SANS, "lm")
        for r in range(3):
            y = cy - 45 + r * 38
            for c in range(4):
                x = cx - 40 + c * 21; box(d, x, y, x + 17, y + 30, 2, cols[(r * 4 + c) % 6] + (255,)); box(d, x + 3, y + 5, x + 14, y + 8, 0, (255, 255, 255, 255))
            box(d, cx - 44, y + 31, cx + 44, y + 34, 0, (120, 90, 160, 255))
        if u > .11: box(d, cx - 21, cy - 9, cx, cy + 25, 3, None, (255, 255, 255, 255), 2.5)
    else:
        box(d, cx - 44, cy - 58, cx + 44, cy + 70, 4, (248, 247, 240, 255))
        label(d, cx, cy - 47, "Chapter 1", 10, (40, 30, 90, 255))
        hl = int(seg(u, .22, .9) * 9)
        for i in range(10):
            y = cy - 32 + i * 10
            if i == hl: box(d, cx - 40, y - 4, cx + 40, y + 4, 2, (253, 224, 71, 255))
            box(d, cx - 37, y - 1, cx + (37 if i % 3 else 18), y + 1, 0, (100, 100, 130, 255))
    # desk scene: phone in one hand, pen in the other
    write = 0 if reading else (u - .42) / .52; row = min(4, int(write * 5)); along = (write * 5) % 1
    pen_t = (16 + 2 * math.sin(u * 40), -62) if reading else (6 + 30 * along, -66 + row * 2.2 + 1.2 * math.sin(f * 2.4))
    boy3(img, bx, by, f, k, dict(arm_r=("at", *pen_t), arm_l=("at", -44, -84), mouth="smile", look=(-.9, .3) if reading else (.3, 1), tilt=-7 if reading else 6), legs=False)
    d = ImageDraw.Draw(img)
    box(d, 672, 152, 874, 164, 4, (126, 82, 190, 255)); box(d, 682, 164, 694, 194, 0, (80, 50, 130, 255)); box(d, 852, 164, 864, 194, 0, (80, 50, 130, 255))
    nx = bx + 2; box(d, nx - 6, 134, nx + 52, 154, 2, (250, 250, 245, 255), (148, 163, 184, 255)); box(d, nx - 46, 136, nx - 8, 154, 2, (236, 236, 228, 255), (148, 163, 184, 255))
    done = 5 if u < .42 and f > 0 and False else write * 5
    for i in range(5):
        e = clamp01(done - i)
        if e > 0: d.line([(nx - 1) * S, (138 + i * 3.4) * S, (nx - 1 + 46 * e) * S, (138 + i * 3.4) * S], fill=(40, 60, 160, 255), width=S)
    lhx, lhy = bx - 44 * k, by - 84 * k; phone(d, lhx - 4, lhy - 10, 22, 38, (248, 247, 240, 255))
    for i in range(5): box(d, lhx - 11, lhy - 22 + i * 5, lhx + 3, lhy - 20.5 + i * 5, 0, (100, 100, 130, 255))
    fist(img, lhx - 1, lhy + 4, k)
    rhx, rhy = bx + pen_t[0] * k, by + pen_t[1] * k
    pen(d, rhx - 3, rhy + 2, 118, (56, 189, 248), 24); fist(img, rhx, rhy - 3, k)
    label(d, 668, 24, "READ ON PHONE" if reading else "WRITE NOTES", 10, (221, 214, 254, 255), MONOB)

NEW = dict(zip(["stationery-world", "dineluxe", "ipl", "crop", "edukul"], [scene_stationery, scene_dine, scene_ipl, scene_crop, scene_edukul]))
SCENES = [s[:8] + (NEW[s[1]],) for s in SCENES]
LENGTH = {"stationery-world": 45, "dineluxe": 100, "ipl": 40, "crop": 60, "edukul": 80}

def run_banners(only=None):
    for i, (fn, key, num, title, tag, st, stack, acc, sc) in enumerate(SCENES):
        if only and key not in only: continue
        make_banner(fn, key, num, title, tag, st, stack, acc, sc, seed=i + 1, N=LENGTH[key])

if __name__ == "__main__":
    w = sys.argv[1:] or ["banners", "hero", "activity", "footer"]
    if "banners" in w: run_banners()
    if "b1" in w: run_banners(["stationery-world"])
    if "hero" in w: run_hero()
    if "activity" in w: scene_activity()
    if "footer" in w: run_footer()
