"""Generates every SVG in ../assets (hand-authored vector art, deterministic)."""
import random, math, os
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
CY, VI, BL, PK = "#22d3ee", "#a78bfa", "#38bdf8", "#f472b6"

def write(name, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f: f.write(body)
    print(name, len(body.encode()) // 1024 or 1, "KB")

def svg(w, h, inner, title, desc, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc><defs>{defs}</defs>{inner}</svg>')

def bg_defs(prefix="b"):
    return (f'<linearGradient id="{prefix}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04050e"/><stop offset=".65" stop-color="#0a0e2c"/><stop offset="1" stop-color="#1c1048"/></linearGradient>'
            f'<radialGradient id="{prefix}n1"><stop offset="0" stop-color="#7c3aed" stop-opacity=".45"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{prefix}n2"><stop offset="0" stop-color="#22d3ee" stop-opacity=".30"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{prefix}n3"><stop offset="0" stop-color="#4f46e5" stop-opacity=".35"/><stop offset="1" stop-color="#4f46e5" stop-opacity="0"/></radialGradient>')

def sky(w, h, prefix="b", seed=1, n=90, twinkle=18, rx=0, nebula=True):
    r = random.Random(seed)
    s = f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#{prefix}sky)"/>'
    if nebula:
        s += (f'<ellipse cx="{w*.2:.0f}" cy="{h*.35:.0f}" rx="{w*.30:.0f}" ry="{h*.55:.0f}" fill="url(#{prefix}n1)"/>'
              f'<ellipse cx="{w*.82:.0f}" cy="{h*.25:.0f}" rx="{w*.28:.0f}" ry="{h*.5:.0f}" fill="url(#{prefix}n2)"/>'
              f'<ellipse cx="{w*.55:.0f}" cy="{h*.85:.0f}" rx="{w*.35:.0f}" ry="{h*.4:.0f}" fill="url(#{prefix}n3)"/>')
    for i in range(n):
        x, y, rr = r.uniform(4, w - 4), r.uniform(4, h - 4), r.choice([.6, .7, .8, 1, 1.2, 1.5])
        col = r.choice(["#ffffff", "#ffffff", "#bae6fd", "#ddd6fe"])
        op = r.uniform(.45, 1)
        if i < twinkle:
            d = r.uniform(2.2, 4.8); b = r.uniform(0, 3)
            s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="{col}" opacity="{op:.2f}"><animate attributeName="opacity" values="{op:.2f};.15;{op:.2f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
        else:
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="{col}" opacity="{op:.2f}"/>'
    return s

def rocket(uid, tx=0, ty=0, rot=0, sc=1.0, flame=True):
    """Vector cartoon rocket; nozzle at local (0,0). Returns (defs, group)."""
    defs = (f'<clipPath id="{uid}c"><path d="M-27,-6 L-27,-66 C-27,-102 -12,-128 0,-140 C12,-128 27,-102 27,-66 L27,-6 Z"/></clipPath>'
            f'<radialGradient id="{uid}g" cx=".4" cy=".35"><stop offset="0" stop-color="#bae6fd"/><stop offset=".5" stop-color="#38bdf8"/><stop offset="1" stop-color="#0369a1"/></radialGradient>'
            f'<radialGradient id="{uid}h"><stop offset="0" stop-color="#ff7a18" stop-opacity=".55"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>')
    g = f'<g transform="translate({tx} {ty}) rotate({rot}) scale({sc})">'
    if flame:
        g += (f'<ellipse cx="0" cy="40" rx="42" ry="70" fill="url(#{uid}h)"/>'
              '<path d="M-15,4 C-20,30 -8,66 0,96 C8,66 20,30 15,4 Z" fill="#ff6b35"/>'
              '<path d="M-11,4 C-14,26 -6,52 0,74 C6,52 14,26 11,4 Z" fill="#ffaa2d"/>'
              '<path d="M-7,4 C-8,18 -4,34 0,50 C4,34 8,18 7,4 Z" fill="#ffe270"/>'
              '<path d="M-3.5,4 C-4,12 -2,22 0,30 C2,22 4,12 3.5,4 Z" fill="#fffbe6"/>')
    g += ('<path d="M-24,-26 L-52,2 L-52,-42 L-24,-74 Z" fill="#e5484d" stroke="#962340" stroke-width="1.5"/>'
          '<path d="M24,-26 L52,2 L52,-42 L24,-74 Z" fill="#e5484d" stroke="#962340" stroke-width="1.5"/>'
          '<path d="M-24,-26 L-52,2 L-52,-8 L-24,-40 Z" fill="#be3046"/><path d="M24,-26 L52,2 L52,-8 L24,-40 Z" fill="#be3046"/>'
          '<path d="M-15,-8 H15 L21,6 H-21 Z" fill="#475569" stroke="#1e293b" stroke-width="1.5"/>'
          '<path d="M-27,-6 L-27,-66 C-27,-102 -12,-128 0,-140 C12,-128 27,-102 27,-66 L27,-6 Z" fill="#e8eefc" stroke="#6474a0" stroke-width="1.5"/>'
          f'<g clip-path="url(#{uid}c)"><rect x="12" y="-145" width="20" height="145" fill="#bec9e8"/>'
          '<rect x="-30" y="-145" width="60" height="50" fill="#e5484d"/><rect x="12" y="-145" width="20" height="50" fill="#be3046"/>'
          '<rect x="-30" y="-48" width="60" height="9" fill="#22d3ee"/><rect x="-30" y="-19" width="60" height="7" fill="#7c3aed"/></g>'
          '<circle cx="0" cy="-73" r="17.5" fill="#475582" stroke="#1e293b" stroke-width="1.5"/>'
          f'<circle cx="0" cy="-73" r="14.5" fill="url(#{uid}g)"/><ellipse cx="-5" cy="-79" rx="5" ry="3.2" fill="#fff" opacity=".85"/>')
    return defs, g + "</g>"

# ---------------------------------------------------------------- rocket-static.svg
def rocket_static():
    w, h = 880, 400
    d, g = rocket("rs", tx=742, ty=250, rot=14, sc=1.0)
    inner = (sky(w, h, "b", 3, 110, 0) +
             f'<path d="M-200,{h+30} Q{w/2},{h-60} {w+200},{h+30} Z" fill="#080818" stroke="#67e8f9" stroke-opacity=".55" stroke-width="2"/>'
             f'<path d="M742,258 C730,310 700,350 690,{h}" stroke="#c7c2e8" stroke-opacity=".28" stroke-width="22" stroke-linecap="round" fill="none"/>'
             + g +
             f'<text x="52" y="132" font-family="{MONO}" font-size="26" font-weight="700" fill="#a5f3fc">&gt; HEY, I\'M</text>'
             f'<text x="52" y="184" font-family="{SANS}" font-size="43" font-weight="800" fill="url(#tg)">PRIYANSHU KUMAR GUPTA</text>'
             f'<rect x="52" y="212" width="150" height="3" rx="1.5" fill="{CY}"/><rect x="208" y="212" width="20" height="3" rx="1.5" fill="#7c3aed"/>'
             f'<text x="52" y="247" font-family="{SANS}" font-size="15.5" fill="#e2e8f0">Full-Stack Developer  |  Computer Science Undergraduate  |  Problem Solver</text>'
             f'<text x="52" y="282" font-family="{MONO}" font-size="14" fill="#67e8f9">Building ideas into digital experiences.</text>')
    defs = bg_defs("b") + d + '<linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
    write("rocket-static.svg", svg(w, h, inner, "Hey, I'm Priyanshu Kumar Gupta",
          "Static hero illustration: a cartoon rocket lifting off a planet into a starry sky, beside the name Priyanshu Kumar Gupta, Full-Stack Developer, Computer Science Undergraduate, Problem Solver.", defs))

# ---------------------------------------------------------------- space-background.svg
def space_background():
    w, h = 880, 160
    inner = sky(w, h, "s", 11, 150, 30, rx=14)
    r = random.Random(5); pts = []
    for i in range(14):
        pts.append((60 + i * 56 + r.uniform(-8, 8), 128 - 18 * math.sin(i * .5) + r.uniform(-8, 8)))
    inner += '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + f'" fill="none" stroke="{VI}" stroke-opacity=".35" stroke-width="1" stroke-dasharray="3 5"/>'
    for i, (x, y) in enumerate(pts):
        inner += (f'<path d="M{x:.0f},{y-6:.0f} L{x+1.6:.0f},{y-1.6:.0f} L{x+6:.0f},{y:.0f} L{x+1.6:.0f},{y+1.6:.0f} L{x:.0f},{y+6:.0f} L{x-1.6:.0f},{y+1.6:.0f} L{x-6:.0f},{y:.0f} L{x-1.6:.0f},{y-1.6:.0f} Z" fill="#fff" opacity=".9">'
                  f'<animate attributeName="opacity" values=".95;.25;.95" dur="{2.5+ (i%4)*.7:.1f}s" begin="{i*.25:.2f}s" repeatCount="indefinite"/></path>')
    inner += (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="#312e81" />'
              f'<text x="{w/2}" y="46" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{CY}">EVERY CONTRIBUTION IS ANOTHER STAR</text>'
              f'<text x="{w/2}" y="70" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="700" fill="#f1f5f9">Mapping my developer universe, one commit at a time</text>')
    write("space-background.svg", svg(w, h, inner, "Constellation of contributions", "A starfield with a dashed constellation line; each star represents one contribution in the developer's journey.", bg_defs("s")))

# ---------------------------------------------------------------- hero-illustration.svg  (technology universe)
def hero_illustration():
    w, h = 880, 420; cx, cy = 440, 215
    inner = sky(w, h, "u", 21, 130, 26, rx=16)
    for rx_, ry_, op in [(120, 52, .5), (215, 92, .4), (320, 135, .3)]:
        inner += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx_}" ry="{ry_}" fill="none" stroke="{VI}" stroke-opacity="{op}" stroke-dasharray="2 6" transform="rotate(-8 {cx} {cy})"/>'
    inner += (f'<circle cx="{cx}" cy="{cy}" r="60" fill="url(#core)"/><circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{CY}" stroke-opacity=".6"/>'
              f'<ellipse cx="{cx}" cy="{cy+4}" rx="92" ry="17" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2" transform="rotate(-18 {cx} {cy})"/>'
              f'<text x="{cx}" y="{cy-4}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="#cffafe">DEVELOPER</text>'
              f'<text x="{cx}" y="{cy+16}" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="800" fill="#fff">PRIYANSHU</text>')
    planets = [("LANGUAGES", "Java · JS · TS · Python · SQL", -150, 20, 16, "#f97316"),
               ("FRONTEND", "React · Next.js · Tailwind", -258, -78, 14, "#38bdf8"),
               ("BACKEND", "Node.js · Express · REST", 150, -92, 15, "#34d399"),
               ("DATABASES", "PostgreSQL · MySQL · MongoDB", 262, 24, 17, "#a78bfa"),
               ("TOOLS", "Git · Prisma · Redis · Socket.IO", -118, 128, 13, "#f472b6"),
               ("CORE CS", "DSA · OOP · DBMS · OS · CN", 140, 128, 14, "#fbbf24")]
    for name, sub, dx, dy, r, col in planets:
        x, y = cx + dx, cy + dy
        inner += (f'<circle cx="{x}" cy="{y}" r="{r+9}" fill="{col}" opacity=".12"/><circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>'
                  f'<circle cx="{x-r*.3:.1f}" cy="{y-r*.3:.1f}" r="{r*.45:.1f}" fill="#fff" opacity=".28"/>')
        below = dy > 0 or dx > 200
        ty = y + r + 20 if dy > 60 else y - r - 24 if dy < -60 else y + r + 18
        anchor = "middle"
        inner += (f'<text x="{x}" y="{ty}" text-anchor="{anchor}" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="2" fill="{col}">{name}</text>'
                  f'<text x="{x}" y="{ty+16}" text-anchor="{anchor}" font-family="{SANS}" font-size="11.5" fill="#cbd5e1">{esc(sub)}</text>')
    # satellite
    inner += (f'<g transform="translate(722 70) rotate(-20)"><rect x="-6" y="-4" width="12" height="8" rx="2" fill="#e2e8f0"/><rect x="-22" y="-3" width="13" height="6" fill="#38bdf8"/><rect x="9" y="-3" width="13" height="6" fill="#38bdf8"/></g>')
    defs = bg_defs("u") + '<radialGradient id="core" cx=".35" cy=".3"><stop offset="0" stop-color="#6d28d9"/><stop offset=".6" stop-color="#312e81"/><stop offset="1" stop-color="#0f1236"/></radialGradient>'
    write("hero-illustration.svg", svg(w, h, inner, "Technology universe",
          "Orbit map: a central planet labelled Priyanshu surrounded by six planets: Languages, Frontend, Backend, Databases, Tools and Core CS.", defs))

# ---------------------------------------------------------------- terminal-illustration.svg
def terminal():
    w, h = 880, 288
    lines = [("priyanshu@space-station", ":~$ ", "./init_developer_profile.sh", None),
             (None, "> ", "Initializing developer profile...", "OK"),
             (None, "> ", "Loading engineering mindset...", "OK"),
             (None, "> ", "Exploring new technologies...", "OK"),
             (None, "> ", "Building something meaningful...", "RUNNING")]
    inner = (f'<rect width="{w}" height="{h}" rx="14" fill="#070a1c"/><rect width="{w}" height="38" rx="14" fill="#101540"/><rect y="24" width="{w}" height="14" fill="#101540"/>'
             f'<circle cx="26" cy="19" r="6" fill="#ff5f56"/><circle cx="48" cy="19" r="6" fill="#ffbd2e"/><circle cx="70" cy="19" r="6" fill="#27c93f"/>'
             f'<text x="{w/2}" y="24" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="#94a3b8">developer-profile — zsh — 80×24</text>'
             f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="#3b3f94"/>')
    y = 78
    for i, (user, sep, cmd, st) in enumerate(lines):
        if user:
            inner += (f'<text x="32" y="{y}" font-family="{MONO}" font-size="16"><tspan fill="{CY}" font-weight="700">{user}</tspan><tspan fill="#94a3b8">{sep}</tspan><tspan fill="#f8fafc">{esc(cmd)}</tspan></text>')
        else:
            col = "#34d399" if st == "OK" else "#fbbf24"
            inner += (f'<text x="32" y="{y}" font-family="{MONO}" font-size="16"><tspan fill="{VI}">{sep}</tspan><tspan fill="#e2e8f0">{esc(cmd)}</tspan></text>'
                      f'<text x="{w-34}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="14" font-weight="700" fill="{col}">[ {st} ]</text>')
        y += 38
    inner += (f'<text x="32" y="{y}" font-family="{MONO}" font-size="16" fill="{CY}">priyanshu@space-station:~$ </text>'
              f'<rect x="264" y="{y-15}" width="10" height="19" fill="{CY}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    write("terminal-illustration.svg", svg(w, h, inner, "Developer terminal",
          "A terminal window running init_developer_profile.sh: Initializing developer profile, Loading engineering mindset, Exploring new technologies, Building something meaningful."))

# ---------------------------------------------------------------- mission-divider.svg
def divider():
    w, h = 880, 36
    inner = (f'<line x1="20" y1="18" x2="{w-20}" y2="18" stroke="url(#dl)" stroke-width="1.5"/>')
    for i, x in enumerate([120, 250, 640, 760]):
        inner += f'<circle cx="{x}" cy="18" r="1.8" fill="#fff" opacity=".8"><animate attributeName="opacity" values=".9;.2;.9" dur="{2.4+i*.6:.1f}s" repeatCount="indefinite"/></circle>'
    inner += (f'<circle cx="{w/2}" cy="18" r="9" fill="{CY}" opacity=".15"><animate attributeName="r" values="7;13;7" dur="3s" repeatCount="indefinite"/></circle>'
              f'<path d="M{w/2},8 L{w/2+3},15 L{w/2+10},18 L{w/2+3},21 L{w/2},28 L{w/2-3},21 L{w/2-10},18 L{w/2-3},15 Z" fill="#fff"/>')
    defs = '<linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity="0"/><stop offset=".3" stop-color="#22d3ee"/><stop offset=".7" stop-color="#a78bfa"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></linearGradient>'
    write("mission-divider.svg", svg(w, h, inner, "Section divider", "A glowing horizontal line with a four-point star at its center.", defs))

# ---------------------------------------------------------------- section headers
def headers():
    items = [("header-about", "01", "DEVELOPER IDENTITY"), ("header-stack", "02", "TECHNOLOGY UNIVERSE"),
             ("header-missions", "03", "MISSION CONTROL — PROJECTS BUILT"), ("header-more", "04", "MORE EXPERIMENTS & REPOSITORIES"),
             ("header-stats", "05", "MISSION STATISTICS"), ("header-journey", "06", "MY JOURNEY THROUGH CODE"),
             ("header-next", "07", "NEXT DESTINATIONS"), ("header-contact", "08", "LET'S BUILD SOMETHING.")]
    for fn, num, title in items:
        w, h = 880, 64
        tw = len(title) * 12.3
        inner = (f'<rect x="16" y="14" width="44" height="36" rx="8" fill="#101540" stroke="#3b3f94"/>'
                 f'<text x="38" y="38" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="700" fill="{CY}">{num}</text>'
                 f'<text x="76" y="39" font-family="{SANS}" font-size="20" font-weight="800" letter-spacing="1.5" fill="url(#hg)">{esc(title)}</text>'
                 f'<line x1="{min(76+tw+18, 820):.0f}" y1="32" x2="{w-30}" y2="32" stroke="url(#hl)" stroke-width="1.5"/>'
                 f'<circle cx="{w-24}" cy="32" r="4" fill="{VI}"><animate attributeName="opacity" values="1;.3;1" dur="2.6s" repeatCount="indefinite"/></circle>')
        defs = ('<linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="#e0f2fe"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>'
                '<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".8"/><stop offset="1" stop-color="#a78bfa" stop-opacity=".1"/></linearGradient>')
        # dark pill background so headers read in light & dark GitHub themes
        inner = f'<rect width="{w}" height="{h}" rx="12" fill="#070a1c"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="none" stroke="#1e2a5a"/>' + inner
        write(fn + ".svg", svg(w, h, inner, f"{num} {title}", f"Section header: {title}", defs))

# ---------------------------------------------------------------- mission banners
STATUS = {"pub": ("VERIFIED · PUBLIC REPO · TEAM PROJECT", "#34d399"), "dev": ("DEVELOPER-SUPPLIED · SOURCE NOT PUBLIC", "#fbbf24"),
          "wip": ("DEVELOPER-SUPPLIED · IN DEVELOPMENT", "#fbbf24"), "plan": ("PLANNED · BLUEPRINT STAGE", "#a78bfa")}
def glyph(kind, col):
    if kind == "pencil":
        return (f'<g transform="rotate(40)"><rect x="-10" y="-38" width="20" height="62" rx="3" fill="{col}"/><rect x="-10" y="-38" width="20" height="9" rx="3" fill="#f472b6"/>'
                f'<polygon points="-10,24 10,24 0,40" fill="#fde68a"/><polygon points="-3.5,34 3.5,34 0,40" fill="#1e293b"/></g>')
    if kind == "cloche":
        return (f'<path d="M-36,12 A36,36 0 0 1 36,12 Z" fill="{col}"/><rect x="-42" y="12" width="84" height="7" rx="3.5" fill="#e2e8f0"/><circle cx="0" cy="-27" r="5" fill="#e2e8f0"/>'
                f'<path d="M-22,2 A24,24 0 0 1 -6,-14" stroke="#fff" stroke-opacity=".6" stroke-width="3" fill="none" stroke-linecap="round"/>')
    if kind == "gauge":
        return (f'<path d="M-34,14 A34,34 0 0 1 34,14" stroke="#1e293b" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M-34,14 A34,34 0 0 1 14,-31" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<line x1="0" y1="14" x2="18" y2="-14" stroke="#fff" stroke-width="4" stroke-linecap="round"/><circle cx="0" cy="14" r="6" fill="#fff"/>')
    if kind == "leaf":
        return (f'<path d="M0,-38 C34,-30 38,12 0,38 C-38,12 -34,-30 0,-38 Z" fill="{col}"/><path d="M0,-30 V34 M0,-6 L14,-18 M0,10 L-14,-2 M0,18 L12,8" stroke="#052e1b" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    if kind == "book":
        return (f'<path d="M-4,-24 C-18,-32 -34,-30 -40,-26 V26 C-34,22 -18,20 -4,28 Z" fill="{col}"/><path d="M4,-24 C18,-32 34,-30 40,-26 V26 C34,22 18,20 4,28 Z" fill="{col}" opacity=".7"/>'
                f'<path d="M-30,-14 H-12 M-30,-4 H-12 M30,-14 H12 M30,-4 H12" stroke="#fff" stroke-opacity=".7" stroke-width="2.5" stroke-linecap="round"/>')

def mission(fn, num, title, tagline, stack, status, kind, col):
    w, h = 880, 176
    st, scol = STATUS[status]
    cw = len(st) * 6.9 + 26
    inner = (f'<rect width="{w}" height="{h}" rx="16" fill="url(#mb)"/><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="16" fill="none" stroke="{col}" stroke-opacity=".55" stroke-dasharray="{"6 5" if status=="plan" else "0"}"/>'
             + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr}" fill="#fff" opacity=".6"/>' for x, y, rr in ((rs.uniform(480, 860), rs.uniform(8, 168), rs.choice([.7, 1, 1.3])) for rs in [random.Random(int(num))] for _ in range(34)))
             + f'<circle cx="780" cy="88" r="68" fill="{col}" opacity=".10"/><circle cx="780" cy="88" r="52" fill="none" stroke="{col}" stroke-opacity=".5" stroke-dasharray="3 6"/>'
             + f'<g transform="translate(780 88)">{glyph(kind, col)}</g>'
             + f'<text x="34" y="40" font-family="{MONO}" font-size="12.5" letter-spacing="3.5" fill="{col}">MISSION {num}</text>'
             + f'<text x="34" y="82" font-family="{SANS}" font-size="33" font-weight="800" fill="#f8fafc">{esc(title)}</text>'
             + f'<text x="34" y="108" font-family="{SANS}" font-size="14.5" fill="#cbd5e1">{esc(tagline)}</text>'
             + f'<rect x="34" y="124" width="{cw:.0f}" height="24" rx="12" fill="{scol}" fill-opacity=".12" stroke="{scol}" stroke-opacity=".7"/>'
             + f'<text x="{34+cw/2:.0f}" y="140" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing=".6" fill="{scol}">{esc(st)}</text>'
             + f'<text x="34" y="167" font-family="{MONO}" font-size="12" fill="#94a3b8">{esc(stack)}</text>')
    defs = '<linearGradient id="mb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0e2c"/><stop offset="1" stop-color="#17104a"/></linearGradient>'
    write(fn, svg(w, h, inner, f"Mission {num}: {title}", f"{title} — {tagline}. Status: {st}.", defs))

def missions():
    mission("mission-01-stationery-world.svg", "01", "Stationery World", "Educational stationery e-commerce with customer & admin workflows",
            "React · Vite · Node.js · Express · Prisma · PostgreSQL · Supabase", "dev", "pencil", "#38bdf8")
    mission("mission-02-dineluxe.svg", "02", "DineLuxe / RestaurantOS", "Multi-tenant, real-time restaurant operating system",
            "Next.js · TypeScript · Tailwind · Node.js · Express · Supabase/PostgreSQL · Redis · Socket.IO · Zod", "wip", "cloche", "#f59e0b")
    mission("mission-03-ipl-victory-predictor.svg", "03", "IPL Victory Predictor", "ML-powered second-innings win-probability predictor",
            "React · TypeScript · Node.js · Express · Python · FastAPI · scikit-learn (Logistic Regression)", "dev", "gauge", "#34d399")
    mission("mission-04-crop-disease-detection.svg", "04", "Crop Disease Detection", "Image-based crop disease detection — collaborative AI/ML project",
            "TensorFlow/Keras · FastAPI · PostgreSQL · React · TypeScript", "pub", "leaf", "#4ade80")
    mission("mission-05-edukul.svg", "05", "Edukul", "Digital educational library — accessible academic resources",
            "Next.js · TypeScript · Tailwind CSS · Prisma · PostgreSQL · Supabase", "plan", "book", "#a78bfa")

# ---------------------------------------------------------------- next-destinations.svg
def roadmap():
    w, h = 880, 270
    inner = sky(w, h, "r", 41, 90, 14, rx=16)
    labels = [("Advanced", "Java"), ("Data Structures", "& Algorithms"), ("Dynamic", "Programming"), ("Backend", "Architecture"),
              ("System", "Design"), ("Scalable", "Applications"), ("Machine Learning", "Fundamentals")]
    xs = [70 + i * 123 for i in range(7)]; ys = [170, 120, 170, 120, 170, 120, 170]
    path = f"M{xs[0]},{ys[0]} " + " ".join(f"C{(xs[i]+xs[i+1])/2:.0f},{ys[i]} {(xs[i]+xs[i+1])/2:.0f},{ys[i+1]} {xs[i+1]},{ys[i+1]}" for i in range(6))
    inner += (f'<text x="34" y="36" font-family="{MONO}" font-size="12" letter-spacing="3.5" fill="{CY}">FLIGHT PLAN · IN PROGRESS</text>'
              f'<text x="{w-34}" y="36" text-anchor="end" font-family="{MONO}" font-size="11" fill="#94a3b8">dashed ring = still exploring, not yet mastered</text>'
              f'<path d="{path}" fill="none" stroke="{VI}" stroke-opacity=".6" stroke-width="2" stroke-dasharray="7 7"><animate attributeName="stroke-dashoffset" from="28" to="0" dur="2.2s" repeatCount="indefinite"/></path>')
    for i, ((a, b), x, y) in enumerate(zip(labels, xs, ys)):
        up = i % 2 == 1
        inner += (f'<circle cx="{x}" cy="{y}" r="17" fill="#0a0e2c" stroke="{CY}" stroke-width="2" stroke-dasharray="4 4"/>'
                  f'<circle cx="{x}" cy="{y}" r="17" fill="none" stroke="{CY}" opacity=".5"><animate attributeName="r" values="17;27;17" dur="3.2s" begin="{i*.4:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".5;0;.5" dur="3.2s" begin="{i*.4:.1f}s" repeatCount="indefinite"/></circle>'
                  f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="700" fill="#e0f2fe">{i+1:02d}</text>')
        ty = y - 40 if up else y + 38
        inner += (f'<text x="{x}" y="{ty}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="#f1f5f9">{esc(a)}</text>'
                  f'<text x="{x}" y="{ty+16}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="#f1f5f9">{esc(b)}</text>')
    inner += (f'<path d="M{xs[-1]+58},{ys[-1]-6} l4,-9 l4,9 l9,4 l-9,4 l-4,9 l-4,-9 l-9,-4 Z" fill="#fff" opacity=".8"><animate attributeName="opacity" values=".9;.2;.9" dur="2.4s" repeatCount="indefinite"/></path>')
    write("next-destinations.svg", svg(w, h, inner, "Next destinations roadmap",
          "Roadmap of seven learning waypoints, all in progress: Advanced Java, Data Structures and Algorithms, Dynamic Programming, Backend Architecture, System Design, Scalable Applications, Machine Learning Fundamentals.", bg_defs("r")))

# ---------------------------------------------------------------- footer-illustration.svg
def footer():
    w, h = 880, 280
    d, g = rocket("fr", tx=700, ty=118, rot=38, sc=.42)
    inner = sky(w, h, "f", 61, 140, 28, rx=16)
    inner += (f'<path d="M-10,{h-6} Q{w/2},{h-86} {w+10},{h-6} V{h} H-10 Z" fill="#070716" stroke="#67e8f9" stroke-opacity=".5"/>'
              f'<path d="M180,110 C300,40 470,200 690,128" fill="none" stroke="{VI}" stroke-opacity=".55" stroke-dasharray="3 7" stroke-width="2"/>'
              + g +
              # space station
              f'<g transform="translate(150 118) rotate(-12)"><rect x="-70" y="-6" width="140" height="12" rx="6" fill="#cbd5e1"/><rect x="-30" y="-16" width="60" height="32" rx="9" fill="#e2e8f0" stroke="#64748b"/>'
              f'<rect x="-92" y="-30" width="32" height="60" fill="#1d4ed8" stroke="#93c5fd"/><rect x="60" y="-30" width="32" height="60" fill="#1d4ed8" stroke="#93c5fd"/>'
              f'<path d="M-92,-10 H-60 M-92,10 H-60 M60,-10 H92 M60,10 H92" stroke="#93c5fd" stroke-width="1"/><circle cx="0" cy="0" r="7" fill="{CY}"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle></g>'
              f'<text x="{w/2}" y="{h-62}" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="800" fill="#f8fafc">Always learning. Always building. Always exploring.</text>'
              f'<text x="{w/2}" y="{h-34}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{CY}">END OF TRANSMISSION · SEE YOU IN ORBIT</text>')
    write("footer-illustration.svg", svg(w, h, inner, "Space station footer", "A space station in orbit and a small rocket travelling into space above a planet, with the text Always learning. Always building. Always exploring.", bg_defs("f") + d))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rocket_static(); space_background(); hero_illustration(); terminal(); divider(); headers(); missions(); roadmap(); footer()
