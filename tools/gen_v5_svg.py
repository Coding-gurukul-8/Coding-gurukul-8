"""Animated SVGs: technology solar system, code journey, flight-plan rocket. Run after the other generators."""
import math, os, random
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SANS = "font-family=\"'Segoe UI',system-ui,Arial,sans-serif\""
def T(x, y, s, size, col="#f1f5f9", extra=""): return f'<text x="{x}" y="{y}" text-anchor="middle" {SANS} font-size="{size}" fill="{col}" {extra}>{s}</text>'
def loop(attr, values, dur, extra=""): return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" repeatCount="indefinite" {extra}/>'
def page(name, W, H, title, body, seed):
    r = random.Random(seed)
    stars = "".join(f'<circle cx="{r.uniform(8,W-8):.1f}" cy="{r.uniform(8,H-8):.1f}" r="{r.uniform(.6,1.5):.1f}" fill="#dbeafe">{loop("opacity",".9;.2;.9",f"{r.uniform(2.4,5):.1f}")}</circle>' for _ in range(90))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">'
           '<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04050e"/><stop offset=".65" stop-color="#0a0e2c"/><stop offset="1" stop-color="#1c1048"/></linearGradient>'
           '<radialGradient id="glow"><stop offset="0" stop-color="#7c3aed" stop-opacity=".55"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="sea" cx=".35" cy=".3"><stop offset="0" stop-color="#38bdf8"/><stop offset=".6" stop-color="#2563eb"/><stop offset="1" stop-color="#172554"/></radialGradient>'
           + "".join(f'<radialGradient id="p{i}" cx=".35" cy=".3"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".35" stop-color="{c}"/><stop offset="1" stop-color="#10123a"/></radialGradient>' for i, c in enumerate(COL))
           + f'</defs><rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>{stars}{body}</svg>')
    open(os.path.join(A, name), "w").write(svg); print(name, len(svg) // 1024, "KB")
COL = ["#f59e0b", "#22d3ee", "#34d399", "#a78bfa", "#f472b6", "#60a5fa", "#f87171"]

# ---------------- technology solar system
W, H, CX, CY, DUR = 880, 540, 440, 262, 96
PLANETS = [("Languages", "Java · JS · TS · Python · SQL", ["Ja", "JS", "Py"]), ("Frontend", "React · Next.js · Tailwind", ["Re", "Nx", "Tw"]),
           ("Backend", "Node.js · Express · REST", ["No", "Ex", "API"]), ("Databases", "PostgreSQL · MySQL · MongoDB", ["PG", "My", "Mo"]),
           ("Tools", "Git · Prisma · Redis · Socket.IO", ["Git", "Pr", "Rd"]), ("Core CS", "DSA · OOP · DBMS · OS · CN", ["DSA", "OS", "CN"])]
ORBITS = [(230, 175), (325, 190)]
ell = lambda rx, ry: f"M{CX+rx},{CY} A{rx},{ry} 0 1 1 {CX-rx},{CY} A{rx},{ry} 0 1 1 {CX+rx},{CY}"
b = "".join(f'<path d="{ell(*o)}" fill="none" stroke="#67e8f9" stroke-opacity=".28" stroke-dasharray="3 8">{loop("stroke-dashoffset","0;-110",12)}</path>' for o in ORBITS)
# globe in the middle: drifting continents and turning meridians
land = "M8,20 q16,-14 30,-2 t22,14 q-6,16 -22,10 t-30,-22z M78,46 q20,-8 26,8 t-10,28 q-18,2 -16,-36z M38,84 q14,-6 22,6 t-12,18z"
b += f'<circle cx="{CX}" cy="{CY}" r="92" fill="url(#glow)">{loop("r","88;102;88",7)}</circle><clipPath id="gc"><circle cx="{CX}" cy="{CY}" r="56"/></clipPath><circle cx="{CX}" cy="{CY}" r="56" fill="url(#sea)"/><g clip-path="url(#gc)">'
b += f'<g><g transform="translate({CX-56},{CY-56})">' + "".join(f'<path d="{land}" transform="translate({x},0)" fill="#34d399" opacity=".85"/>' for x in (-120, 0, 120, 240)) + f'</g><animateTransform attributeName="transform" type="translate" from="0 0" to="-120 0" dur="18s" repeatCount="indefinite"/></g>'
for i in range(4):
    b += f'<ellipse cx="{CX}" cy="{CY}" rx="0" ry="56" fill="none" stroke="#e0f2fe" stroke-opacity=".35">{loop("rx","56;0;56",9,f"begin=\"-{i*1.125}s\"")}</ellipse>'
b += f'<path d="M{CX-52},{CY-20} H{CX+52} M{CX-56},{CY} H{CX+56} M{CX-52},{CY+20} H{CX+52}" stroke="#e0f2fe" stroke-opacity=".3" fill="none"/></g>'
b += f'<rect x="{CX-60}" y="{CY+62}" width="120" height="22" rx="11" fill="#0a0e2c" stroke="#22d3ee"/>' + T(CX, CY + 77, "PRIYANSHU", 12, extra='font-weight="700" letter-spacing="2"')
for i, (name, sub, moons) in enumerate(PLANETS):
    g = f'<circle r="34" fill="none" stroke="{COL[i]}" stroke-opacity=".35"/><circle r="20" fill="url(#p{i})"/>'
    for j, m in enumerate(moons):
        g += f'<g><circle r="10" fill="#0a0e2c" stroke="{COL[i]}"/>' + T(0, 3, m, 8.5) + f'<animateMotion path="M34,0 A34,34 0 1 1 -34,0 A34,34 0 1 1 34,0" dur="16s" begin="-{j*16/3+i:.2f}s" repeatCount="indefinite"/></g>'
    g += f'<rect x="-84" y="46" width="168" height="34" rx="9" fill="#0a0e2c" fill-opacity=".92" stroke="{COL[i]}" stroke-opacity=".6"/>' + T(0, 60, name, 12, COL[i], 'font-weight="700"') + T(0, 73, sub, 9.2, "#cbd5e1")
    b += f'<g>{g}<animateMotion path="{ell(*ORBITS[i % 2])}" dur="{DUR}s" begin="-{i*DUR/6:.1f}s" repeatCount="indefinite"/></g>'
page("hero-illustration.svg", W, H, "Technology solar system: Languages, Frontend, Backend, Databases, Tools and Core CS orbiting a globe", b, 3)

# ---------------- paths
def cubic(p, t): return tuple((1-t)**3*p[0][k] + 3*(1-t)**2*t*p[1][k] + 3*(1-t)*t*t*p[2][k] + t**3*p[3][k] for k in (0, 1))
def path_of(pts):
    segs = []
    for a, c in zip(pts, pts[1:]):
        if abs(a[1] - c[1]) > 80: segs.append((a, (a[0] + 90, a[1]), (c[0] + 90, c[1]), c))
        else:
            m = (a[0] + c[0]) / 2; segs.append((a, (m, a[1] - 34), (m, c[1] + 34), c))
    d = f"M{pts[0][0]},{pts[0][1]} " + " ".join(f"C{s[1][0]},{s[1][1]} {s[2][0]},{s[2][1]} {s[3][0]},{s[3][1]}" for s in segs)
    L = [0]
    for s in segs:
        q = [cubic(s, i / 200) for i in range(201)]; L.append(L[-1] + sum(math.dist(x, y) for x, y in zip(q, q[1:])))
    return d, [x / L[-1] for x in L]
def stops(fr, travel, dwell):
    times, points, arrive, t = [0], [0], [0], dwell
    times.append(t); points.append(0)
    for f in fr[1:]:
        t += travel; times.append(t); points.append(f); arrive.append(t); t += dwell; times.append(t); points.append(f)
    return t, [x / t for x in times], points, arrive
def flyer(shape, d, total, kt, kp):
    return (f'<g>{shape}<animateMotion path="{d}" dur="{total}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
            f'keyTimes="{";".join(f"{x:.4f}" for x in kt)}" keyPoints="{";".join(f"{x:.4f}" for x in kp)}"/></g>')
def lit(shape, at, total):
    f = max(.001, at / total)
    return f'<g opacity="0">{shape}<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{f*.999:.4f};{min(.97,f+.01):.4f};.98;1" dur="{total}s" repeatCount="indefinite"/></g>'

# ---------------- journey through code (only facts already in the README)
pts = [(90, 190), (310, 120), (550, 190), (790, 120)]
steps = [("2023", "First repository created"), ("July 2025", "First HTML page"), ("Today", "Building full-stack projects"), ("2027", "B.Tech graduation")]
d, fr = path_of(pts); total, kt, kp, arrive = stops(fr, 4, 2.5)
b = T(440, 40, "EVERY CONTRIBUTION IS ANOTHER STAR", 12, "#22d3ee", 'letter-spacing="4"') + T(440, 66, "My journey through code", 20, extra='font-weight="700"')
b += f'<path d="{d}" fill="none" stroke="#a78bfa" stroke-opacity=".3" stroke-width="2" stroke-dasharray="4 8">{loop("stroke-dashoffset","0;-120",10)}</path>'
b += f'<path d="{d}" fill="none" stroke="#22d3ee" stroke-width="3" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" values="{";".join(f"{1-x:.4f}" for x in kp)}" keyTimes="{";".join(f"{x:.4f}" for x in kt)}" dur="{total}s" repeatCount="indefinite"/></path>'
for i, s in enumerate(["&lt;/&gt;", "{ }", "( )", "=&gt;", "git", ";"]):
    x = 60 + i * 150; b += f'<g>{T(x, 252, s, 15, "#818cf8", "opacity=\".6\"")}<animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" dur="{5+i%3}s" repeatCount="indefinite"/></g>'
for i, ((x, y), (when, what)) in enumerate(zip(pts, steps)):
    b += f'<circle cx="{x}" cy="{y}" r="9" fill="#1e1b4b" stroke="#a78bfa" stroke-width="2"/>'
    b += lit(f'<circle cx="{x}" cy="{y}" r="24" fill="url(#glow)"/><path d="M{x},{y-11} l3,8 8,3 -8,3 -3,8 -3,-8 -8,-3 8,-3z" fill="#fde68a"/>', arrive[i], total)
    b += T(x, y + 32, when, 14, "#fde68a", 'font-weight="700"') + T(x, y + 48, what, 11.5, "#cbd5e1")
b += flyer('<circle r="6" fill="#fff"/><path d="M-4,-4 L-34,0 L-4,4z" fill="#22d3ee" opacity=".8"/>', d, total, kt, kp)
page("space-background.svg", 880, 270, "My journey through code: 2023 first repository, July 2025 first HTML page, today full-stack projects, 2027 graduation", b, 8)

# ---------------- next destinations: a slow rocket that stops at every checkpoint
pts = [(100, 120), (325, 120), (550, 120), (775, 120), (662, 270), (440, 270), (218, 270)]
names = [("Advanced", "Java"), ("Data Structures", "&amp; Algorithms"), ("Dynamic", "Programming"), ("Backend", "Architecture"), ("System", "Design"), ("Scalable", "Applications"), ("Machine Learning", "Fundamentals")]
d, fr = path_of(pts); total, kt, kp, arrive = stops(fr, 4, 2.5)
b = T(440, 40, "FLIGHT PLAN · IN PROGRESS", 12, "#22d3ee", 'letter-spacing="4"')
b += f'<path d="{d}" fill="none" stroke="#67e8f9" stroke-opacity=".45" stroke-width="2.5" stroke-dasharray="6 8">{loop("stroke-dashoffset","0;-140",9)}</path>'
for i, ((x, y), (l1, l2)) in enumerate(zip(pts, names)):
    b += f'<circle cx="{x}" cy="{y}" r="17" fill="url(#p{i})"/><circle cx="{x}" cy="{y}" r="27" fill="none" stroke="{COL[i]}" stroke-dasharray="4 6">{loop("stroke-dashoffset","0;40",8)}</circle>'
    b += lit(f'<circle cx="{x}" cy="{y}" r="33" fill="none" stroke="{COL[i]}" stroke-width="3">{loop("r","29;37;29",1.6)}</circle>', arrive[i], total)
    b += T(x, y + 4, f"{i+1:02d}", 11, "#fff", 'font-weight="700"') + T(x, y + 50, l1, 12.5, extra='font-weight="700"') + T(x, y + 65, l2, 12.5, extra='font-weight="700"')
rocket = (f'<g transform="scale(.9)"><path d="M-22,-5 L-42,0 L-22,5z" fill="#fbbf24">{loop("d","M-22,-5 L-42,0 L-22,5z;M-22,-5 L-32,0 L-22,5z;M-22,-5 L-42,0 L-22,5z",".35")}</path>'
          '<path d="M-22,-9 H6 Q24,-7 30,0 Q24,7 6,9 H-22z" fill="#eef2ff"/><path d="M-22,-9 L-30,-18 L-8,-9z M-22,9 L-30,18 L-8,9z M14,-6 Q26,-4 30,0 Q26,4 14,6z" fill="#ef4444"/><circle cx="2" r="5" fill="#38bdf8" stroke="#475569" stroke-width="2"/></g>')
b += flyer(rocket, path_of([(x, y - 34) for x, y in pts])[0], total, kt, kp)
b += T(440, 372, "dashed ring = still exploring, not yet mastered", 11, "#94a3b8")
page("next-destinations.svg", 880, 390, "Learning roadmap in progress: Advanced Java, Data Structures and Algorithms, Dynamic Programming, Backend Architecture, System Design, Scalable Applications, Machine Learning Fundamentals", b, 5)
