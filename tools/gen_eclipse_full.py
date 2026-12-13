"""Turn every remaining section into the Crimson Eclipse theme. Run after gen_eclipse.py."""
import colorsys, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
import gen_v2 as G, gen_v3 as V
S = G.S; A = G.ASSETS; R = os.path.join(A, "..")

def raven(img, x, y, t, k=1.0, pose=None, legs=True):
    """the dark theme's mascot stands wherever the developer stood"""
    d = ImageDraw.Draw(img); turn = 4 if int(t / 14) % 4 == 3 else 0; bob = 2 * np.sin(t * .18)
    P = lambda a, b: ((x + a * k * 1.5) * S, (y + (b - (0 if legs else 14)) * k * 1.5) * S)
    red, black = (220, 38, 38, 255), (6, 2, 4, 255)
    for a in (-6, 8): d.line([P(a, -2), P(a, -20)], fill=red, width=int(3 * k * S))
    d.polygon([P(a, b + bob) for a, b in [(46, -12), (20, -40), (14, -58), (-4, -64), (-14, -54), (-22, -36), (-14, -20), (6, -16), (24, -22)]], fill=black, outline=red)
    d.polygon([P(a, b + bob) for a, b in [(36, -18), (16, -44), (-6, -42), (-2, -28), (16, -22)]], fill=(34, 10, 16, 255), outline=(153, 27, 27, 255))
    hx, hy = -10 - turn, -66 + bob
    d.ellipse([*P(hx - 13, hy - 13), *P(hx + 13, hy + 13)], fill=black, outline=red)
    d.polygon([P(hx - 11, hy - 5), P(hx - 33, hy + 3), P(hx - 10, hy + 7)], fill=(60, 14, 18, 255), outline=red)
    d.ellipse([*P(hx - 7, hy - 6), *P(hx - 1, hy)], fill=(255, 120, 110, 255))
    h = (x * S, (y - 90 * k) * S)
    return dict(head=h, arm_r=(h[0], h[1], 0), arm_l=(h[0], h[1], 0), shoulder_l=h, shoulder_r=h)

def crimson(im):
    hsv = np.array(im.convert("RGB").convert("HSV")).astype(float)
    hsv[..., 0] = (hsv[..., 0] * .11 - 9) % 256; hsv[..., 2] = 255 * (hsv[..., 2] / 255) ** 1.4; hsv[..., 1] = np.minimum(hsv[..., 1] * 1.12, 255)
    return Image.fromarray(hsv.astype("uint8"), "HSV").convert("RGB")

original = G.save_gif
def save(frames, name, colors, dur, hold=0):
    original([crimson(f) for f in frames], "eclipse-" + name, colors, dur, hold)
G.save_gif = V.save_gif = save
V.boy3 = V.boy_mod.boy3 = raven
V.fist = lambda *a, **k: None
if "nobanners" not in sys.argv: V.run_banners()
V.scene_activity(); V.run_footer()

def shift(m):
    h, l, s = colorsys.rgb_to_hls(*(int(m.group(1)[i:i+2], 16) / 255 for i in (0, 2, 4)))
    return "#%02x%02x%02x" % tuple(int(v * 255) for v in colorsys.hls_to_rgb((h * .11 - .035) % 1, l * .93, s))
page = open(os.path.join(R, "THEME-ECLIPSE.md")).read()
for name in sorted(set(re.findall(r'assets/([\w-]+\.(?:svg|gif|png))', page))):
    if name.startswith(("eclipse-", "btn-")): continue
    path = os.path.join(A, name); new = "eclipse-" + name
    if name.endswith(".svg"): open(os.path.join(A, new), "w").write(re.sub(r"#([0-9a-fA-F]{6})\b", shift, open(path).read()))
    elif name.endswith(".png"): crimson(Image.open(path)).save(os.path.join(A, new))
    assert os.path.exists(os.path.join(A, new)), new
    page = page.replace("assets/" + name, "assets/" + new)
page = re.sub(r"cartoon developer boy|developer boy|cartoon boy|\bboy\b", "raven", page, flags=re.I)
open(os.path.join(R, "THEME-ECLIPSE.md"), "w").write(page)
left = [n for n in re.findall(r'assets/([\w-]+\.\w+)', page) if not n.startswith(("eclipse-", "btn-"))]
print("untransformed:", left)
