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
           '<radialGradient id="sun" cx=".42" cy=".38"><stop offset="0" stop-color="#fffbe0"/><stop offset=".35" stop-color="#fcd34d"/><stop offset=".75" stop-color="#f97316"/><stop offset="1" stop-color="#9a3412"/></radialGradient>'
           '<radialGradient id="corona"><stop offset=".35" stop-color="#fb923c" stop-opacity=".75"/><stop offset="1" stop-color="#f97316" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="limb"><stop offset=".6" stop-color="#7c2d12" stop-opacity="0"/><stop offset="1" stop-color="#7c2d12" stop-opacity=".85"/></radialGradient>'
           '<radialGradient id="shade" cx=".34" cy=".3" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset=".65" stop-color="#020418" stop-opacity=".25"/><stop offset="1" stop-color="#020418" stop-opacity=".88"/></radialGradient>'
           '<clipPath id="pc"><circle r="26"/></clipPath><filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>'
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
RX, RY, N, TILT = 322, 132, 96, math.radians(-6)
def orbit(q, m=1.0):
    x, y = RX * m * math.cos(q), RY * m * math.sin(q)
    return CX + x * math.cos(TILT) - y * math.sin(TILT), CY + x * math.sin(TILT) + y * math.cos(TILT)
def arc(a0, a1, m=1.0): return "M" + " L".join("%.1f,%.1f" % orbit(a0 + (a1 - a0) * t / 60, m) for t in range(61))
def ring(a0, a1, op, w): return f'<path d="{arc(a0,a1)}" fill="none" stroke="#fcd34d" stroke-opacity="{op}" stroke-width="{w}"/><path d="{arc(a0,a1)}" fill="none" stroke="#fff7d6" stroke-opacity="{op}" stroke-width="{w+1}" stroke-dasharray="2 26">{loop("stroke-dashoffset","0;-280",14)}</path>'
def belt(front):
    r = random.Random(5); out = ""
    for _ in range(170):
        q = r.uniform(0, 6.283); m = r.uniform(.56, .66)
        if (math.sin(q) >= 0) != front: continue
        path = ";".join("%.1f,%.1f" % orbit(q + 2 * math.pi * t / 48, m) for t in range(49))
        half = "" 
        out += f'<circle r="{r.uniform(.6,2.1):.1f}" fill="{r.choice(["#a8a29e","#d6d3d1","#b45309"])}"><animateTransform attributeName="transform" type="translate" values="{path}" dur="150s" repeatCount="indefinite"/></circle>'
    return out
def surface(i):
    r = random.Random(20 + i); blobs = ""
    for _ in range(9):
        x, y, rx, ry = r.uniform(-24, 24), r.uniform(-20, 20), r.uniform(5, 15), r.uniform(2, 6)
        col = r.choice(["#ffffff", "#000000", "#000000"]); op = r.uniform(.14, .34)
        blobs += "".join(f'<ellipse cx="{x+dx:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{op:.2f}"/>' for dx in (-52, 0, 52))
    return f'<circle r="26" fill="{COL[i]}"/><g clip-path="url(#pc)"><g>{blobs}<animateTransform attributeName="transform" type="translate" from="0 0" to="-52 0" dur="{9+i}s" repeatCount="indefinite"/></g></g><circle r="26" fill="url(#shade)"/>'
def moon(j, i, front):
    pts = [(46 * math.cos(2*math.pi*(t/48 + j/3)), 17 * math.sin(2*math.pi*(t/48 + j/3))) for t in range(49)]
    show = [int((y >= 0) == front) for _, y in pts]
    name = PLANETS[i][2][j]
    return (f'<g><g opacity="{show[0]}"><circle r="10.5" fill="{COL[i]}"/><circle r="10.5" fill="url(#shade)"/>' + T(0, 3, name, 8.5, "#fff", 'font-weight="700"') +
            f'<animate attributeName="opacity" values="{";".join(map(str,show))}" calcMode="discrete" dur="18s" repeatCount="indefinite"/></g>'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join("%.1f,%.1f" % p for p in pts)}" dur="18s" repeatCount="indefinite"/></g>')
back, front = "", ""
for i, (name, sub, moons) in enumerate(PLANETS):
    a = [2 * math.pi * (t / N + i / 6) for t in range(N + 1)]
    pos = ";".join("%.1f,%.1f" % orbit(q) for q in a); sc = ";".join(f"{.94 + .24*math.sin(q):.3f}" for q in a)
    g = "".join(moon(j, i, False) for j in range(3)) + surface(i)
    if i in (3, 5): g += f'<path d="M-40,0 A40,11 0 0 0 40,0" transform="rotate(-16)" fill="none" stroke="#fde9c8" stroke-opacity=".8" stroke-width="5"/>'
    g += "".join(moon(j, i, True) for j in range(3))
    g += f'<rect x="-84" y="39" width="168" height="34" rx="9" fill="#0b0f2e" stroke="{COL[i]}"/>' + T(0, 53, name, 12, COL[i], 'font-weight="700"') + T(0, 66, sub, 9.2, "#e2e8f0")
    for layer in ("back", "front"):
        show = [int((math.sin(q) >= 0) == (layer == "front")) for q in a]
        node = (f'<g><animateTransform attributeName="transform" type="translate" values="{pos}" dur="{DUR}s" repeatCount="indefinite"/><g opacity="{show[0]}">'
                f'<animate attributeName="opacity" values="{";".join(map(str,show))}" calcMode="discrete" dur="{DUR}s" repeatCount="indefinite"/><g>{g}'
                f'<animateTransform attributeName="transform" type="scale" values="{sc}" dur="{DUR}s" repeatCount="indefinite"/></g></g></g>')
        if layer == "back": back += node
        else: front += node
r = random.Random(11)
gran = "".join(f'<circle cx="{CX+dx+r.uniform(-60,60):.1f}" cy="{CY+r.uniform(-60,60):.1f}" r="{r.uniform(3,9):.1f}" fill="{r.choice(["#fff3b0","#f97316","#c2410c"])}" opacity=".5"/>' for dx in (0, 130) for _ in range(70))
sun = (f'<circle cx="{CX}" cy="{CY}" r="125" fill="url(#corona)">{loop("r","118;134;118",6)}</circle>'
       + "<g>" + "".join(f'<path d="M{CX-3},{CY-60} L{CX},{CY-(96 if k%2 else 82)} L{CX+3},{CY-60}z" fill="#fbbf24" opacity=".35" transform="rotate({k*22.5} {CX} {CY})"/>' for k in range(16))
       + f'<animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="90s" repeatCount="indefinite"/></g>'
       + f'<circle cx="{CX}" cy="{CY}" r="62" fill="url(#sun)"/><clipPath id="sc"><circle cx="{CX}" cy="{CY}" r="62"/></clipPath><g clip-path="url(#sc)"><g filter="url(#soft)">{gran}<animateTransform attributeName="transform" type="translate" from="0 0" to="-130 0" dur="34s" repeatCount="indefinite"/></g><circle cx="{CX}" cy="{CY}" r="62" fill="url(#limb)"/></g>'
       + f'<rect x="{CX-62}" y="{CY-12}" width="124" height="24" rx="12" fill="#431407" fill-opacity=".72"/>' + T(CX, CY + 4.5, "PRIYANSHU", 12.5, "#fff7ed", 'font-weight="700" letter-spacing="2"'))
b = ring(math.pi, 2 * math.pi, .28, 1.2) + belt(False) + back + sun + belt(True) + ring(0, math.pi, .75, 2) + front
page("hero-illustration.svg", W, H, "Technology solar system: Languages, Frontend, Backend, Databases, Tools and Core CS orbiting a Sun", b, 3)

# ---------------- paths
def disc(x, y, rx, col):
    ry = rx * .36
    return (f'<ellipse cx="{x}" cy="{y+20}" rx="{rx*1.15}" ry="{ry}" fill="#000" opacity=".45"/>'
            f'<path d="M{x-rx},{y} v10 a{rx},{ry} 0 0 0 {2*rx},0 v-10z" fill="{col}" opacity=".45"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#1e1b4b" stroke="{col}" stroke-width="2"/>')
def floor(W, H, top):
    lines = "".join(f'<path d="M{W/2+q*34},{top} L{W/2+q*130},{H}"/>' for q in range(-12, 13))
    lines += "".join(f'<path d="M0,{top+(H-top)*(q/7)**1.8:.1f} H{W}"/>' for q in range(8))
    return f'<g stroke="#818cf8" stroke-opacity=".17" fill="none">{lines}</g>'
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
b = floor(880, 270, 105) + T(440, 40, "EVERY CONTRIBUTION IS ANOTHER STAR", 12, "#22d3ee", 'letter-spacing="4"') + T(440, 66, "My journey through code", 20, extra='font-weight="700"')
b += f'<path d="{d}" transform="translate(0,11)" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="9"/><path d="{d}" transform="translate(0,4)" fill="none" stroke="#3730a3" stroke-width="6"/>' + f'<path d="{d}" fill="none" stroke="#a78bfa" stroke-opacity=".3" stroke-width="2" stroke-dasharray="4 8">{loop("stroke-dashoffset","0;-120",10)}</path>'
b += f'<path d="{d}" transform="translate(0,11)" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="9"/><path d="{d}" transform="translate(0,4)" fill="none" stroke="#3730a3" stroke-width="6"/>' + f'<path d="{d}" fill="none" stroke="#22d3ee" stroke-width="3" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" values="{";".join(f"{1-x:.4f}" for x in kp)}" keyTimes="{";".join(f"{x:.4f}" for x in kt)}" dur="{total}s" repeatCount="indefinite"/></path>'
for i, s in enumerate(["&lt;/&gt;", "{ }", "( )", "=&gt;", "git", ";"]):
    x = 60 + i * 150; b += f'<g>{T(x, 252, s, 15, "#818cf8", "opacity=\".6\"")}<animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" dur="{5+i%3}s" repeatCount="indefinite"/></g>'
for i, ((x, y), (when, what)) in enumerate(zip(pts, steps)):
    b += disc(x, y, 30, "#a78bfa")
    b += lit(f'<circle cx="{x}" cy="{y}" r="24" fill="url(#glow)"/><path d="M{x},{y-11} l3,8 8,3 -8,3 -3,8 -3,-8 -8,-3 8,-3z" fill="#fde68a"/>', arrive[i], total)
    b += T(x, y + 32, when, 14, "#fde68a", 'font-weight="700"') + T(x, y + 48, what, 11.5, "#cbd5e1")
b += flyer('<circle r="6" fill="#fff"/><path d="M-4,-4 L-34,0 L-4,4z" fill="#22d3ee" opacity=".8"/>', d, total, kt, kp)
page("space-background.svg", 880, 270, "My journey through code: 2023 first repository, July 2025 first HTML page, today full-stack projects, 2027 graduation", b, 8)

# ---------------- next destinations: a slow rocket that stops at every checkpoint
pts = [(100, 120), (325, 120), (550, 120), (775, 120), (662, 270), (440, 270), (218, 270)]
names = [("Advanced", "Java"), ("Data Structures", "&amp; Algorithms"), ("Dynamic", "Programming"), ("Backend", "Architecture"), ("System", "Design"), ("Scalable", "Applications"), ("Machine Learning", "Fundamentals")]
d, fr = path_of(pts); total, kt, kp, arrive = stops(fr, 4, 2.5)
b = floor(880, 390, 70) + T(440, 40, "FLIGHT PLAN · IN PROGRESS", 12, "#22d3ee", 'letter-spacing="4"')
b += f'<path d="{d}" transform="translate(0,11)" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="9"/><path d="{d}" transform="translate(0,4)" fill="none" stroke="#3730a3" stroke-width="6"/>' + f'<path d="{d}" fill="none" stroke="#67e8f9" stroke-opacity=".45" stroke-width="2.5" stroke-dasharray="6 8">{loop("stroke-dashoffset","0;-140",9)}</path>'
for i, ((x, y), (l1, l2)) in enumerate(zip(pts, names)):
    b += disc(x, y + 16, 40, COL[i]) + f'<circle cx="{x}" cy="{y}" r="19" fill="{COL[i]}"/><circle cx="{x}" cy="{y}" r="19" fill="url(#shade)"/><circle cx="{x}" cy="{y}" r="27" fill="none" stroke="{COL[i]}" stroke-dasharray="4 6">{loop("stroke-dashoffset","0;40",8)}</circle>'
    b += lit(f'<circle cx="{x}" cy="{y}" r="33" fill="none" stroke="{COL[i]}" stroke-width="3">{loop("r","29;37;29",1.6)}</circle>', arrive[i], total)
    b += T(x, y + 4, f"{i+1:02d}", 11, "#fff", 'font-weight="700"') + T(x, y + 50, l1, 12.5, extra='font-weight="700"') + T(x, y + 65, l2, 12.5, extra='font-weight="700"')
rocket = (f'<g transform="scale(.9)"><path d="M-22,-5 L-42,0 L-22,5z" fill="#fbbf24">{loop("d","M-22,-5 L-42,0 L-22,5z;M-22,-5 L-32,0 L-22,5z;M-22,-5 L-42,0 L-22,5z",".35")}</path>'
          '<path d="M-22,-9 H6 Q24,-7 30,0 Q24,7 6,9 H-22z" fill="#eef2ff"/><path d="M-22,-9 L-30,-18 L-8,-9z M-22,9 L-30,18 L-8,9z M14,-6 Q26,-4 30,0 Q26,4 14,6z" fill="#ef4444"/><circle cx="2" r="5" fill="#38bdf8" stroke="#475569" stroke-width="2"/></g>')
b += flyer(rocket, path_of([(x, y - 34) for x, y in pts])[0], total, kt, kp)
b += T(440, 372, "dashed ring = still exploring, not yet mastered", 11, "#94a3b8")
page("next-destinations.svg", 880, 390, "Learning roadmap in progress: Advanced Java, Data Structures and Algorithms, Dynamic Programming, Backend Architecture, System Design, Scalable Applications, Machine Learning Fundamentals", b, 5)
