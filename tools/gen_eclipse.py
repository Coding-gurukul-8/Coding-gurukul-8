"""Crimson Eclipse theme: opening scene, recoloured tech universe, theme buttons and second README page."""
import os, random, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); A = os.path.join(R, "assets")
F = "font-family=\"'Segoe UI',system-ui,Arial,sans-serif\""
r = random.Random(4)
def an(attr, vals, dur, extra=""): return f'<animate attributeName="{attr}" values="{vals}" dur="{dur}s" repeatCount="indefinite" {extra}/>'
def text(x, y, s, size, col, extra=""): return f'<text x="{x}" y="{y}" {F} font-size="{size}" fill="{col}" {extra}>{s}</text>'

# ---- opening scene
b = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 400" width="880" height="400" role="img" aria-label="Crimson eclipse over obsidian towers: Priyanshu Kumar Gupta, Full-Stack Developer">'
     '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050203"/><stop offset=".6" stop-color="#1d0509"/><stop offset="1" stop-color="#5c0d12"/></linearGradient>'
     '<radialGradient id="c"><stop offset=".3" stop-color="#ef4444" stop-opacity=".9"/><stop offset="1" stop-color="#7f1d1d" stop-opacity="0"/></radialGradient></defs><rect width="880" height="400" rx="16" fill="url(#s)"/>')
b += f'<circle cx="690" cy="125" r="140" fill="url(#c)">{an("r","132;150;132",6)}</circle><circle cx="690" cy="125" r="64" fill="#fca5a5"/><circle cx="696" cy="122" r="62" fill="#070203">{an("cx","693;699;693",12)}</circle>'
for _ in range(70):
    b += f'<circle cx="{r.randint(10,870)}" cy="{r.randint(8,230)}" r="{r.uniform(.5,1.3):.1f}" fill="#fecaca">{an("opacity",".8;.15;.8",f"{r.uniform(2,5):.1f}")}</circle>'
for i, d in enumerate(("M520,0 L505,52 L532,66 L508,128 L524,140 L500,196", "M838,0 L852,70 L828,88 L846,160")):
    b += f'<path d="{d}" fill="none" stroke="#fecaca" stroke-width="2" opacity="0">{an("opacity","0;0;1;0;.7;0;0",9+i*4,"keyTimes=\"0;.6;.62;.64;.66;.7;1\"")}</path>'
for x, w, h in [(500,44,120),(548,30,170),(590,58,95),(800,36,150),(842,38,110),(440,56,70)]:
    b += f'<path d="M{x},400 V{400-h} L{x+w/2},{400-h-34} L{x+w},{400-h} V400z" fill="#0b0406" stroke="#7f1d1d"/><rect x="{x+w/2-2}" y="{400-h+12}" width="4" height="10" fill="#f87171">{an("opacity","1;.3;1",f"{r.uniform(2,4):.1f}")}</rect>'
b += '<path d="M650,400 L668,262 L662,244 H718 L712,262 L730,400z" fill="#0d0507" stroke="#991b1b" stroke-width="1.5"/>'
# raven: breathing, turning its head now and then
b += ('<g transform="translate(690,244)" fill="#020102" stroke="#ef4444" stroke-opacity=".75" stroke-width="1.2">'
      '<path d="M-6,0 V-9 M7,0 V-9" stroke-width="2.5"/><g><path d="M-52,-2 L-20,-22 C-12,-44 8,-48 20,-38 C30,-28 22,-10 4,-8 C-10,-7 -20,-12 -26,-10z"/>'
      '<path d="M-22,-24 C-6,-30 10,-28 14,-20 C2,-14 -16,-14 -34,-9z" fill="#13080b"/>'
      '<g><path d="M8,-40 C8,-56 28,-60 34,-48 L52,-42 L33,-38 C30,-30 18,-30 10,-34z"/><circle cx="27" cy="-48" r="2.4" fill="#f87171" stroke="none"/>'
      '<animateTransform attributeName="transform" type="rotate" values="0 14 -38;0 14 -38;-16 14 -38;-16 14 -38;0 14 -38" keyTimes="0;.5;.56;.8;.86" dur="7s" repeatCount="indefinite"/></g>'
      '<animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="3.4s" repeatCount="indefinite"/></g></g>')
for _ in range(45):
    x, d = r.randint(10, 870), r.uniform(6, 13)
    b += f'<circle r="{r.uniform(1,2.4):.1f}" fill="#fb7185"><animateMotion path="M{x},410 q{r.randint(-40,40)},-130 {r.randint(-30,30)},-290" dur="{d:.1f}s" begin="-{r.uniform(0,d):.1f}s" repeatCount="indefinite"/>{an("opacity","0;1;0",f"{d:.1f}")}</circle>'
b += text(48, 130, "&gt; HEY, I&#8217;M", 22, "#fca5a5", 'font-weight="700"') + text(50, 176, "PRIYANSHU KUMAR GUPTA", 30, "#450a0a", 'font-weight="800"') + text(48, 173, "PRIYANSHU KUMAR GUPTA", 30, "#fff1f2", 'font-weight="800"')
b += f'<path d="M48,196 H300" stroke="#ef4444" stroke-width="3" stroke-dasharray="252">{an("stroke-dashoffset","252;0;0",7,"keyTimes=\"0;.3;1\"")}</path>'
b += text(48, 228, "Full-Stack Developer | Computer Science Undergraduate", 14, "#fecaca") + text(48, 252, "Problem Solver", 14, "#fecaca") + text(48, 286, "Building ideas into digital experiences.", 13, "#f87171", 'font-family="monospace"'.replace('font-family="monospace"', 'letter-spacing="1"'))
open(os.path.join(A, "eclipse-hero.svg"), "w").write(b + "</svg>")

# ---- tech universe: same motion, crimson palette, eclipsed sun
u = open(os.path.join(A, "hero-illustration.svg")).read()
swap = {"#04050e":"#050203","#0a0e2c":"#160508","#1c1048":"#3f0a10","#0b0f2e":"#14070a","#dbeafe":"#fecaca",
        "#fffbe0":"#1a0609","#fcd34d":"#2a080c","#f97316":"#7f1d1d","#9a3412":"#ef4444","#fb923c":"#ef4444","#fbbf24":"#dc2626","#431407":"#000000",
        "#f59e0b":"#ef4444","#22d3ee":"#fb7185","#34d399":"#f97316","#a78bfa":"#e11d48","#f472b6":"#fda4af","#60a5fa":"#d6d3d1",
        "#fff3b0":"#ef4444","#c2410c":"#450a0a","#7c2d12":"#991b1b"}
u = re.sub("|".join(swap), lambda m: swap[m.group(0)], u)
open(os.path.join(A, "eclipse-universe.svg"), "w").write(u)

# ---- buttons and second page
def button(name, label, fill):
    open(os.path.join(A, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="260" height="42" viewBox="0 0 260 42"><rect x="1" y="1" width="258" height="40" rx="20" fill="{fill}" stroke="#fff" stroke-opacity=".5"/>' + text(130, 27, label, 14, "#fff", 'text-anchor="middle" font-weight="700"') + "</svg>")
button("btn-eclipse.svg", "Switch to Crimson Eclipse", "#7f1d1d"); button("btn-space.svg", "Switch to Space theme", "#4c1d95")
btn = lambda href, img, alt: f'<p align="center"><a href="{href}"><img src="assets/{img}" alt="{alt}"></a></p>\n\n'
main = open(os.path.join(R, "README.md")).read()  # space page is the source
main = re.sub(r'<p align="center"><a href="[^"]*"><img src="assets/btn-[^>]*></a></p>\n\n', "", main)
dark = re.sub(r"<picture>(?:(?!</picture>).)*hero-wave(?:(?!</picture>).)*</picture>", '<img src="assets/eclipse-hero.svg" width="100%" alt="Crimson eclipse opening scene with a raven">', main, flags=re.S)
dark = dark.replace("assets/hero-illustration.svg", "assets/eclipse-universe.svg")
assert "eclipse-hero" in dark and "eclipse-universe" in dark
open(os.path.join(R, "README.md"), "w").write(btn("THEME-ECLIPSE.md", "btn-eclipse.svg", "Switch to Crimson Eclipse theme") + main)
open(os.path.join(R, "THEME-ECLIPSE.md"), "w").write(btn("README.md", "btn-space.svg", "Switch to Space theme") + dark)
print("ok")
