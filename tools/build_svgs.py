"""Generates the animated SVGs used by README.md into ../assets.

Run:  python3 tools/build_svgs.py
Edit the CONTENT sections below, then re-run to regenerate.
"""
import html
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

E = html.escape
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

CYAN, VIOLET, PINK = "#22d3ee", "#a855f7", "#ec4899"
GREEN, YELLOW, ORANGE, RED = "#22c55e", "#facc15", "#fb923c", "#ef4444"
TEXT, MUTED, CARD, LINE = "#e6edf3", "#8b949e", "#0d1117", "#30363d"


def sans_w(s, size, bold=False):
    return len(s) * size * (0.6 if bold else 0.54)


def mono_w(s, size):
    return len(s) * size * 0.6


def save(name, w, h, body, label):
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}">'
        f"<title>{E(label)}</title>{body}</svg>\n"
    )
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(doc)


def fade(begin, dur=0.5):
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin}s" '
            f'dur="{dur}s" fill="freeze"/>')


def rise(begin, dy=14, dur=0.6):
    return (f'<animateTransform attributeName="transform" type="translate" '
            f'from="0 {dy}" to="0 0" begin="{begin}s" dur="{dur}s" fill="freeze" '
            f'calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>')


GRAD = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{PINK}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="0 0;1 0;0 0" dur="8s" repeatCount="indefinite"/></linearGradient>')


# ───────────────────────────── HEADER ─────────────────────────────
def header():
    W, H = 1200, 340
    b = [f'''<defs>{GRAD}
<clipPath id="clip"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#060a14"/><stop offset="1" stop-color="#160b2e"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>
<filter id="blur" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="55"/></filter>
<filter id="glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="vig" cx=".5" cy=".5" r=".8"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".12"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#clip)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>''']
    for cx, cy, r, col, op, dx, dy, dur in [
        (180, 60, 150, CYAN, .38, 140, 70, 13), (1020, 280, 170, PINK, .32, -160, -60, 15),
        (640, -30, 150, VIOLET, .42, 120, 50, 11), (420, 360, 120, VIOLET, .25, -80, -40, 17)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity="{op}" filter="url(#blur)">'
                 f'<animate attributeName="cx" values="{cx};{cx+dx};{cx}" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cy" values="{cy};{cy+dy};{cy}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    # scan line sweeping down
    b.append(f'<rect x="0" y="-80" width="{W}" height="80" fill="url(#scan)">'
             f'<animate attributeName="y" values="-80;{H}" dur="5s" repeatCount="indefinite"/></rect>')
    # floating code tokens
    toks = [("async", 70, 110, CYAN, 7), ("{ }", 150, 230, VIOLET, 9), ("SELECT *", 60, 305, PINK, 11),
            ("</>", 1070, 80, PINK, 8), ("=>", 1120, 200, CYAN, 10), ("200 OK", 1030, 305, GREEN, 9),
            ("ws://", 990, 150, VIOLET, 12), ("@Injectable()", 40, 40, MUTED, 14)]
    for i, (t, x, y, col, dur) in enumerate(toks):
        b.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="17" fill="{col}" opacity=".32">{E(t)}'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0" '
                 f'dur="{dur}s" begin="-{i}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".18;.45;.18" dur="{dur}s" repeatCount="indefinite"/></text>')
    # name
    b.append(f'<g opacity="0">{fade(0.1, 0.9)}<g>{rise(0.1, 24, 0.9)}'
             f'<text x="600" y="148" text-anchor="middle" font-family="{SANS}" font-size="68" '
             f'font-weight="800" letter-spacing="1" fill="url(#g)" filter="url(#glow)">Abdelrahman Gamgom</text></g></g>')
    b.append(f'<g opacity="0">{fade(0.5)}<text x="600" y="194" text-anchor="middle" font-family="{SANS}" '
             f'font-size="19" font-weight="600" letter-spacing="9" fill="{TEXT}">BACKEND DEVELOPER · GIZA, EGYPT</text></g>')
    # pills
    pills = ["NestJS", "Spring Boot", "PostgreSQL", "Redis", "WebSockets", "WebRTC", "Docker"]
    widths = [sans_w(p, 15) + 34 for p in pills]
    gap = 12
    x = (W - (sum(widths) + gap * (len(pills) - 1))) / 2
    cols = [CYAN, VIOLET, PINK]
    for i, (p, w) in enumerate(zip(pills, widths)):
        c0 = cols[i % 3]
        b.append(f'<g opacity="0">{fade(0.8 + i * 0.1)}<g>{rise(0.8 + i * 0.1, 10)}'
                 f'<rect x="{x:.1f}" y="222" width="{w:.1f}" height="34" rx="17" fill="{c0}" fill-opacity=".08" '
                 f'stroke="{c0}" stroke-width="1.5">'
                 f'<animate attributeName="stroke" values="{CYAN};{VIOLET};{PINK};{CYAN}" dur="6s" begin="{i*0.4}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{x + w/2:.1f}" y="244" text-anchor="middle" font-family="{SANS}" font-size="15" '
                 f'font-weight="600" fill="{TEXT}">{E(p)}</text></g></g>')
        x += w + gap
    # typed line + cursor
    line = "> designing scalable, real-time backends"
    lw = mono_w(line, 16)
    lx = (W - lw) / 2
    b.append(f'<clipPath id="type"><rect x="{lx:.1f}" y="280" width="0" height="30">'
             f'<animate attributeName="width" from="0" to="{lw:.1f}" begin="1.6s" dur="1.8s" fill="freeze"/></rect></clipPath>'
             f'<text x="{lx:.1f}" y="300" font-family="{MONO}" font-size="16" fill="{MUTED}" clip-path="url(#type)">'
             f'<tspan fill="{GREEN}">&gt;</tspan>{E(line[1:])}</text>'
             f'<rect y="286" width="9" height="18" fill="{CYAN}" x="{lx:.1f}">'
             f'<animate attributeName="x" from="{lx:.1f}" to="{lx + lw + 4:.1f}" begin="1.6s" dur="1.8s" fill="freeze"/>'
             f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/></g>'
             f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="21" fill="none" stroke="url(#g)" stroke-opacity=".55" stroke-width="2"/>')
    save("header.svg", W, H, "".join(b), "Abdelrahman Gamgom — Backend Developer")


# ───────────────────────────── TERMINAL ─────────────────────────────
def terminal():
    W, LH, Y0, FS = 1200, 30, 96, 17
    P = [("gamgom", GREEN, 700), ("@", MUTED, 400), ("backend", CYAN, 700), (" ~ ", VIOLET, 700), ("$ ", MUTED, 400)]
    lines = [
        ("cmd", "whoami"),
        ("out", [("Abdelrahman Gamgom", TEXT, 700), (" — Backend Developer with ", MUTED, 400), ("2+ years", YELLOW, 700), (" of production experience", MUTED, 400)]),
        ("blank",),
        ("cmd", "cat focus.txt"),
        ("out", [("→ ", PINK, 700), ("REST APIs · real-time systems (WebSockets, WebRTC) · payments & 3rd-party integrations", TEXT, 400)]),
        ("out", [("→ ", PINK, 700), ("database design, transactions, indexing & query optimization", TEXT, 400)]),
        ("out", [("→ ", PINK, 700), ("Clean Architecture · Microservices · SOLID · CI/CD with Docker & GitHub Actions", TEXT, 400)]),
        ("blank",),
        ("cmd", "git log --oneline --career"),
        ("cols", [("a1f3c9e", YELLOW), ("BASS", CYAN), ("Backend Developer", TEXT), ("04/2026 → now", MUTED), ("Spring Boot · Documentum · OpenText", PINK)]),
        ("cols", [("7be20d4", YELLOW), ("KLEX", CYAN), ("Backend Developer", TEXT), ("11/2025 → 04/2026", MUTED), ("4 production apps · NestJS", PINK)]),
        ("cols", [("3c9d1aa", YELLOW), ("Menaverse", CYAN), ("Backend Developer", TEXT), ("05/2024 → 11/2025", MUTED), ("3 platforms · remote (KSA)", PINK)]),
        ("cols", [("0e7f5b2", YELLOW), ("Freelance", CYAN), ("Full-stack (part)", TEXT), ("10/2023 → now", MUTED), ("CRMs · WhatsApp CRM · ERP", PINK)]),
        ("blank",),
        ("cmd", "cat side-quests.md"),
        ("out", [("★ ", YELLOW, 700), ("ICPC-USC", CYAN, 700), (" — Technical Instructor (2022 → now) · ex Co-Leader", TEXT, 400)]),
        ("out", [("★ ", YELLOW, 700), ("B.Sc. Computer Science", CYAN, 700), (", University of Sadat City · GPA 3.29", TEXT, 400)]),
        ("out", [("★ ", YELLOW, 700), ("Motager", CYAN, 700), (" — microservices e-commerce in Go + NestJS (grad project, grade A)", TEXT, 400)]),
        ("blank",),
        ("prompt",),
    ]
    colx = [36, 140, 262, 456, 650]
    H = Y0 + (len(lines) - 1) * LH + 34
    b = [f'''<defs>{GRAD}
<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2230"/><stop offset="1" stop-color="#151a24"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{CARD}" stroke="{LINE}"/>
<path d="M1 17a16 16 0 0 1 16-16h{W-34}a16 16 0 0 1 16 16v31H1z" fill="url(#bar)"/>
<line x1="1" y1="48" x2="{W-1}" y2="48" stroke="{LINE}"/>
<circle cx="28" cy="24" r="7" fill="#ff5f56"/><circle cx="52" cy="24" r="7" fill="#ffbd2e"/><circle cx="76" cy="24" r="7" fill="#27c93f"/>
<text x="{W/2}" y="29" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{MUTED}">gamgom@backend: ~ — zsh</text>
<rect x="1" y="47" width="{W-2}" height="2" fill="url(#g)" opacity=".8"/>''']

    def spans(segs):
        return "".join(f'<tspan fill="{c}" font-weight="{w}">{E(t)}</tspan>' for t, c, w in segs)

    t = 0.4
    for i, ln in enumerate(lines):
        y = Y0 + i * LH
        kind = ln[0]
        if kind == "blank":
            t += 0.15
            continue
        if kind == "cmd":
            segs = P + [(ln[1], TEXT, 400)]
            full = sum(mono_w(s, FS) for s, _, _ in segs)
            dur = 0.25 + len(ln[1]) * 0.045
            b.append(f'<clipPath id="c{i}"><rect x="36" y="{y-22}" width="{mono_w("gamgom@backend ~ $ ", FS):.1f}" height="{LH}">'
                     f'<animate attributeName="width" to="{full + 6:.1f}" begin="{t + .15:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
                     f'<g opacity="0">{fade(t, .15)}<text x="36" y="{y}" font-family="{MONO}" font-size="{FS}" '
                     f'style="white-space:pre" clip-path="url(#c{i})">{spans(segs)}</text></g>')
            t += dur + 0.45
        elif kind == "out":
            b.append(f'<g opacity="0">{fade(t, .3)}<text x="36" y="{y}" font-family="{MONO}" font-size="{FS}" '
                     f'style="white-space:pre">{spans(ln[1])}</text></g>')
            t += 0.18
        elif kind == "cols":
            cells = "".join(f'<tspan x="{colx[j]}" fill="{c}" font-weight="{700 if j in (1,) else 400}">{E(s)}</tspan>'
                            for j, (s, c) in enumerate(ln[1]))
            b.append(f'<g opacity="0">{fade(t, .3)}<text y="{y}" font-family="{MONO}" font-size="{FS}" '
                     f'style="white-space:pre">{cells}</text></g>')
            t += 0.22
        elif kind == "prompt":
            px = 36 + sum(mono_w(s, FS) for s, _, _ in P)
            b.append(f'<g opacity="0">{fade(t, .2)}<text x="36" y="{y}" font-family="{MONO}" font-size="{FS}" '
                     f'style="white-space:pre">{spans(P)}</text>'
                     f'<rect x="{px:.1f}" y="{y-15}" width="10" height="20" fill="{CYAN}">'
                     f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect></g>')
    save("terminal.svg", W, H, "".join(b), "whoami — profile, focus, career log and side quests")


# ───────────────────────────── IMPACT ─────────────────────────────
def impact():
    W, H = 1200, 190
    stats = [("2+", "years in production"), ("8+", "production systems shipped"),
             ("1K+", "users on one e-commerce API"), ("10K+", "invoices through a live POS")]
    cw, gap, ch = 276, 32, 170
    per = 2 * (cw + ch)
    b = [f'<defs>{GRAD}</defs>']
    for i, (num, label) in enumerate(stats):
        x = i * (cw + gap)
        d = 0.15 * i
        b.append(f'<g opacity="0">{fade(d, .6)}<g>{rise(d, 18, .7)}'
                 f'<rect x="{x+1}" y="11" width="{cw-2}" height="{ch-2}" rx="18" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="{x+1}" y="11" width="{cw-2}" height="{ch-2}" rx="18" fill="none" stroke="url(#g)" stroke-width="2.5" '
                 f'stroke-linecap="round" stroke-dasharray="140 {per}">'
                 f'<animate attributeName="stroke-dashoffset" from="0" to="-{per + 140}" dur="4.5s" begin="{-i * 1.1}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{x + cw/2}" y="98" text-anchor="middle" font-family="{SANS}" font-size="56" font-weight="800" fill="url(#g)">{E(num)}'
                 f'<animate attributeName="opacity" values="1;.75;1" dur="3s" begin="{i*0.5}s" repeatCount="indefinite"/></text>'
                 f'<text x="{x + cw/2}" y="136" text-anchor="middle" font-family="{SANS}" font-size="16" fill="{MUTED}">{E(label)}</text>'
                 f'</g></g>')
    save("impact.svg", W, H, "".join(b), "Impact: 2+ years in production, 8+ production systems, 1K+ users, 10K+ invoices")


# ───────────────────────────── BUILDS ─────────────────────────────
def widget(kind, x, y):
    """Small animated badge in the card's top-right corner. (x, y) = top-right anchor."""
    if kind == "live":
        return (f'<g transform="translate({x-86},{y})"><rect width="86" height="28" rx="14" fill="{RED}" fill-opacity=".15" stroke="{RED}"/>'
                f'<circle cx="18" cy="14" r="5" fill="{RED}"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
                f'<circle cx="18" cy="14" r="5" fill="none" stroke="{RED}"><animate attributeName="r" values="5;12" dur="1.2s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values=".8;0" dur="1.2s" repeatCount="indefinite"/></circle>'
                f'<text x="52" y="19" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="800" fill="{RED}" letter-spacing="2">LIVE</text></g>')
    if kind == "route":
        p = "M0 30 C 30 -6, 60 50, 96 8"
        return (f'<g transform="translate({x-100},{y})"><path d="{p}" fill="none" stroke="{MUTED}" stroke-dasharray="4 5" stroke-opacity=".7"/>'
                f'<circle cx="0" cy="30" r="4" fill="{GREEN}"/><circle cx="96" cy="8" r="4" fill="{PINK}"/>'
                f'<circle r="5" fill="{CYAN}"><animateMotion dur="2.6s" repeatCount="indefinite" path="{p}"/></circle>'
                f'<circle r="10" fill="{CYAN}" opacity=".25"><animateMotion dur="2.6s" repeatCount="indefinite" path="{p}"/></circle></g>')
    if kind == "bars":
        out = [f'<g transform="translate({x-92},{y})">']
        for j, hs in enumerate(["10;30;18;10", "22;12;34;22", "16;34;24;16", "30;20;12;30", "12;26;36;12"]):
            v = hs.split(";")
            ys = ";".join(str(38 - int(h)) for h in v)
            col = [CYAN, VIOLET, PINK, VIOLET, CYAN][j]
            out.append(f'<rect x="{j*19}" width="12" rx="3" fill="{col}" y="{38-int(v[0])}" height="{v[0]}">'
                       f'<animate attributeName="height" values="{hs}" dur="2.4s" repeatCount="indefinite"/>'
                       f'<animate attributeName="y" values="{ys}" dur="2.4s" repeatCount="indefinite"/></rect>')
        return "".join(out) + "</g>"
    if kind == "flow":
        out = [f'<g transform="translate({x-130},{y+4})"><line x1="12" y1="12" x2="118" y2="12" stroke="{LINE}" stroke-width="2"/>']
        for j, (lbl, col) in enumerate([("C", CYAN), ("V", VIOLET), ("D", PINK)]):
            cx = 12 + j * 53
            out.append(f'<circle cx="{cx}" cy="12" r="12" fill="{CARD}" stroke="{col}" stroke-width="2"/>'
                       f'<text x="{cx}" y="17" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="800" fill="{col}">{lbl}</text>')
        out.append(f'<circle cy="12" r="4" fill="{YELLOW}"><animate attributeName="cx" values="24;53;65;106;24" keyTimes="0;.35;.5;.85;1" dur="2.4s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="1;1;1;1;0" keyTimes="0;.35;.5;.85;1" dur="2.4s" repeatCount="indefinite"/></circle></g>')
        return "".join(out)
    if kind == "lang":
        return (f'<g transform="translate({x-104},{y})"><rect width="104" height="30" rx="15" fill="{VIOLET}" fill-opacity=".12" stroke="{VIOLET}"/>'
                f'<text x="52" y="21" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="700" fill="{TEXT}">Hello'
                f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.4;.5;.9;1" dur="3s" repeatCount="indefinite"/></text>'
                f'<text x="52" y="21" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="700" fill="{TEXT}" opacity="0">مرحباً'
                f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.4;.5;.9;1" dur="3s" repeatCount="indefinite"/></text></g>')
    if kind == "sync":
        return (f'<g transform="translate({x-20},{y+18})"><circle r="16" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="20 9">'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4s" repeatCount="indefinite"/></circle>'
                f'<circle r="7" fill="none" stroke="{PINK}" stroke-width="3" stroke-dasharray="8 6">'
                f'<animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="2.5s" repeatCount="indefinite"/></circle></g>')
    return ""


def builds():
    cards = [
        ("Live Classes over WebRTC", "Takween e-learning · KLEX", "live",
         ["Video conferencing, screen sharing & participant permissions",
          "Media storage & delivery via Bunny.net",
          "API performance boosted with Redis · Dockerized CI/CD"],
         ["LiveKit", "WebRTC", "NestJS", "Redis"]),
        ("Logistics Platform + Digital Wallet", "Menaverse", "route",
         ["Shipment lifecycle, driver assignment & proof of delivery",
          "Live driver tracking: WebSockets + MongoDB Change Streams",
          "Wallet top-ups & transfers kept consistent with DB transactions"],
         ["NestJS", "MongoDB", "WebSockets", "Streams"]),
        ("Multi-Branch POS & ERP", "Private client · in production", "bars",
         ["6 branches · 1,000+ products · 10,000+ invoices",
          "Inventory, procurement, offers engine & subscriptions",
          "Per-branch stock isolation, RBAC & full audit logging"],
         ["NestJS", "PostgreSQL", "RBAC", "Reporting"]),
        ("E-commerce & Food Delivery", "KLEX", "flow",
         ["E-commerce backend serving 1,000+ users + Shopify sync",
          "Customer → vendor → driver ordering, real-time updates",
          "Paymob payments, Bosta shipping, SMS & webhooks"],
         ["NestJS", "PostgreSQL", "Paymob", "Bosta"]),
        ("Car Dealership Platform", "Alkhedr Autocars · Saudi Arabia", "lang",
         ["Normalized schema that assembles every car from its parts",
          "DB-level localization: all content in Arabic & English",
          "Payments, email & AI chatbot via webhooks · AWS EC2 + S3"],
         ["NestJS", "PostgreSQL", "AWS", "i18n"]),
        ("Enterprise Correspondence System", "BASS · current", "sync",
         ["Core modules on Spring Boot + Hibernate",
          "Documentum & OpenText ECM via REST + vendor Java SDKs",
          "CI/CD on self-hosted GitHub Actions runners, Windows Server"],
         ["Spring Boot", "SQL Server", "PostgreSQL", "ECM"]),
    ]
    W, cw, ch, gx, gy = 1200, 584, 214, 32, 28
    rows = (len(cards) + 1) // 2
    H = rows * ch + (rows - 1) * gy + 4
    accents = [CYAN, VIOLET, PINK, ORANGE, GREEN, YELLOW]
    b = [f'<defs>{GRAD}</defs>']
    for i, (title, ctx, wid, bullets, chips) in enumerate(cards):
        x = (i % 2) * (cw + gx)
        y = (i // 2) * (ch + gy) + 2
        ac = accents[i]
        d = 0.12 * i
        g = [f'<g opacity="0">{fade(d, .6)}<g>{rise(d, 20, .7)}',
             f'<rect x="{x+1}" y="{y}" width="{cw-2}" height="{ch}" rx="18" fill="{CARD}" stroke="{LINE}"/>',
             f'<rect x="{x+1}" y="{y}" width="{cw-2}" height="{ch}" rx="18" fill="none" stroke="{ac}" stroke-opacity="0">'
             f'<animate attributeName="stroke-opacity" values="0;.55;0" dur="4s" begin="{i*0.7}s" repeatCount="indefinite"/></rect>',
             f'<rect x="{x+1}" y="{y+26}" width="5" height="{ch-52}" rx="2.5" fill="{ac}">'
             f'<animate attributeName="opacity" values=".5;1;.5" dur="3s" begin="{i*0.4}s" repeatCount="indefinite"/></rect>',
             f'<text x="{x+30}" y="{y+44}" font-family="{SANS}" font-size="22" font-weight="800" fill="{TEXT}">{E(title)}</text>',
             f'<text x="{x+30}" y="{y+68}" font-family="{MONO}" font-size="14" fill="{ac}">// {E(ctx)}</text>']
        for k, bl in enumerate(bullets):
            g.append(f'<text x="{x+30}" y="{y+100+k*25}" font-family="{SANS}" font-size="15.5" fill="#c9d1d9">'
                     f'<tspan fill="{ac}" font-weight="700">▸ </tspan>{E(bl)}</text>')
        cx = x + 30
        for c in chips:
            w = sans_w(c, 13, True) + 20
            g.append(f'<rect x="{cx:.1f}" y="{y+ch-38}" width="{w:.1f}" height="24" rx="12" fill="{ac}" fill-opacity=".12" stroke="{ac}" stroke-opacity=".5"/>'
                     f'<text x="{cx + w/2:.1f}" y="{y+ch-21}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{ac}">{E(c)}</text>')
            cx += w + 8
        g.append(widget(wid, x + cw - 24, y + 22))
        g.append("</g></g>")
        b.append("".join(g))
    save("builds.svg", W, H, "".join(b), "Things I've built in production")


# ───────────────────────────── MARQUEE ─────────────────────────────
def marquee():
    items = ["Paymob", "Tap Payments", "Bosta", "Shopify", "Bunny.net", "LiveKit", "Documentum", "OpenText",
             "AWS EC2", "AWS S3", "Socket.IO", "gRPC", "Nginx", "PM2", "TypeORM", "Prisma", "Mongoose", "Webhooks"]
    cols = [CYAN, VIOLET, PINK, GREEN, YELLOW, ORANGE]
    W, H = 1200, 76
    widths = [sans_w(t, 16, True) + 40 for t in items]
    gap = 14
    total = sum(widths) + gap * len(items)
    chips = []
    for rep in range(3):
        x = rep * total
        for i, (t, w) in enumerate(zip(items, widths)):
            c = cols[i % len(cols)]
            chips.append(f'<rect x="{x:.1f}" y="19" width="{w:.1f}" height="38" rx="19" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".7"/>'
                         f'<circle cx="{x+18:.1f}" cy="38" r="4" fill="{c}"/>'
                         f'<text x="{x + 30:.1f}" y="44" font-family="{SANS}" font-size="16" font-weight="700" fill="{TEXT}">{E(t)}</text>')
            x += w + gap
    b = (f'<defs><linearGradient id="fadeg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         f'<stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#fadeg)"/></mask></defs>'
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{CARD}" stroke="{LINE}"/>'
         f'<g mask="url(#m)"><g>{"".join(chips)}'
         f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{total:.1f} 0" dur="{total/60:.1f}s" repeatCount="indefinite"/></g></g>')
    save("integrations.svg", W, H, b, "Integrations: " + ", ".join(items))


# ───────────────────────────── DIVIDER & TITLES ─────────────────────────────
def divider():
    W, H = 1200, 24
    b = (f'<defs><linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
         f'<stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient></defs>'
         f'<rect x="0" y="11" width="{W}" height="2" rx="1" fill="{MUTED}" opacity=".25"/>'
         f'<rect x="-360" y="10" width="360" height="4" rx="2" fill="url(#s)">'
         f'<animate attributeName="x" values="-360;{W}" dur="3.5s" repeatCount="indefinite"/></rect>'
         f'<circle cy="12" r="4" fill="{PINK}"><animate attributeName="cx" values="-20;{W+20}" dur="3.5s" begin="-1.75s" repeatCount="indefinite"/></circle>')
    save("divider.svg", W, H, b, "divider")


def title(slug, text, tag):
    W, H = 1200, 92
    tw = len(text) * 38 * 0.56
    px = mono_w(tag + " ", 22)
    b = (f'<defs>{GRAD}</defs>'
         f'<text x="2" y="56" font-family="{MONO}" font-size="22" fill="{MUTED}">{E(tag)}</text>'
         f'<text x="{px + 6:.1f}" y="58" font-family="{SANS}" font-size="38" font-weight="800" fill="url(#g)">{E(text)}</text>'
         f'<rect x="2" y="76" height="5" rx="2.5" width="0" fill="url(#g)">'
         f'<animate attributeName="width" from="0" to="{px + tw + 30:.1f}" dur="1.2s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect>')
    save(f"title-{slug}.svg", W, H, b, text)


# ───────────────────────────── LIVE PROJECT CARDS ─────────────────────────────
def icon(kind, c):
    """Animated 64x64 icon drawn in local coords (tile is 64x64)."""
    if kind == "car":
        wheel = lambda cx: (f'<g transform="translate({cx},44)"><circle r="7" fill="{CARD}" stroke="{c}" stroke-width="2.5"/>'
                            f'<path d="M-5 0H5M0 -5V5" stroke="{c}" stroke-width="2"><animateTransform attributeName="transform" '
                            f'type="rotate" from="0" to="360" dur="1s" repeatCount="indefinite"/></path></g>')
        return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur=".6s" repeatCount="indefinite"/>'
                f'<path d="M10 42V34l6-10c2-3 4-4 7-4h18c3 0 5 1 7 4l6 10v8z" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<path d="M19 33l4-7h18l4 7z" fill="{c}" fill-opacity=".45"/></g>'
                f'<path d="M2 52H62" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 6"><animate attributeName="stroke-dashoffset" from="0" to="12" dur=".5s" repeatCount="indefinite"/></path>'
                + wheel(20) + wheel(44))
    if kind == "play":
        return (f'<circle cx="32" cy="32" r="20" fill="{c}" fill-opacity=".15" stroke="{c}" stroke-width="2.5"/>'
                f'<circle cx="32" cy="32" r="20" fill="none" stroke="{c}"><animate attributeName="r" values="20;30" dur="1.6s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values=".8;0" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<path d="M27 23L42 32 27 41z" fill="{c}"/>')
    if kind == "cart":
        return (f'<g><animateTransform attributeName="transform" type="translate" values="-3 0;3 0;-3 0" dur="1.4s" repeatCount="indefinite"/>'
                f'<path d="M8 14h7l6 26h26l5-18H18" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<rect x="24" y="20" width="10" height="10" rx="2" fill="{c}" fill-opacity=".6"><animate attributeName="y" values="4;20;20;4" keyTimes="0;.3;.8;1" dur="2.8s" repeatCount="indefinite"/></rect>'
                f'<circle cx="24" cy="49" r="4" fill="{c}"/><circle cx="43" cy="49" r="4" fill="{c}"/></g>')
    if kind == "pin":
        return (f'<ellipse cx="32" cy="54" rx="10" ry="3" fill="{c}" opacity=".35"><animate attributeName="rx" values="10;6;10" dur="1.2s" repeatCount="indefinite"/></ellipse>'
                f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="1.2s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" keyTimes="0;.5;1"/>'
                f'<path d="M32 50C22 38 18 31 18 25a14 14 0 0 1 28 0c0 6-4 13-14 25z" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-width="2.5"/>'
                f'<circle cx="32" cy="25" r="5" fill="{c}"/></g>')
    if kind == "hanger":
        return (f'<g><animateTransform attributeName="transform" type="rotate" values="-9 32 12;9 32 12;-9 32 12" dur="2.4s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" keyTimes="0;.5;1"/>'
                f'<path d="M27 14a5 5 0 1 1 5 5v4L8 40h48L32 23" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M14 40h36l-4 14H18z" fill="{c}" fill-opacity=".3"/></g>')
    return ""


def project(slug, name, ar, domain, desc, chips, accent, ic, i):
    W, H = 584, 196
    per = 2 * (W + H)
    b = [f'<defs>{GRAD}</defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{CARD}" stroke="{LINE}"/>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="{accent}" stroke-width="2.5" '
         f'stroke-linecap="round" stroke-dasharray="160 {per}"><animate attributeName="stroke-dashoffset" from="0" '
         f'to="-{per + 160}" dur="5s" begin="{-i * 0.8}s" repeatCount="indefinite"/></rect>',
         f'<rect x="24" y="24" width="64" height="64" rx="16" fill="{accent}" fill-opacity=".08" stroke="{accent}" stroke-opacity=".4"/>',
         f'<g transform="translate(24,24)">{icon(ic, accent)}</g>',
         f'<text x="108" y="54" font-family="{SANS}" font-size="25" font-weight="800" fill="{TEXT}">{E(name)}</text>',
         f'<text x="108" y="80" font-family="{MONO}" font-size="14" fill="{accent}">{E(domain)}</text>']
    if ar:
        b.append(f'<text x="{W-26}" y="80" text-anchor="end" font-family="{SANS}" font-size="16" font-weight="700" fill="{MUTED}">{E(ar)}</text>')
    # live badge
    b.append(f'<g transform="translate({W-98},24)"><rect width="74" height="26" rx="13" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>'
             f'<circle cx="16" cy="13" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.3s" repeatCount="indefinite"/></circle>'
             f'<circle cx="16" cy="13" r="4.5" fill="none" stroke="{GREEN}"><animate attributeName="r" values="4.5;11" dur="1.3s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values=".8;0" dur="1.3s" repeatCount="indefinite"/></circle>'
             f'<text x="45" y="18" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="800" letter-spacing="1.5" fill="{GREEN}">LIVE</text></g>')
    b.append(f'<text x="26" y="124" font-family="{SANS}" font-size="16" fill="#c9d1d9">{E(desc)}</text>')
    cx = 26
    for c in chips:
        w = sans_w(c, 13, True) + 20
        b.append(f'<rect x="{cx:.1f}" y="146" width="{w:.1f}" height="26" rx="13" fill="{accent}" fill-opacity=".12" stroke="{accent}" stroke-opacity=".5"/>'
                 f'<text x="{cx + w/2:.1f}" y="163.5" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{accent}">{E(c)}</text>')
        cx += w + 8
    b.append(f'<text x="{W-26}" y="164" text-anchor="end" font-family="{MONO}" font-size="14" font-weight="700" fill="{TEXT}">visit '
             f'<tspan fill="{accent}">↗<animate attributeName="opacity" values="1;.3;1" dur="1.5s" repeatCount="indefinite"/></tspan></text>')
    save(f"project-{slug}.svg", W, H, "".join(b), f"{name} — {desc} ({domain})")


PROJECTS = [
    ("takween", "Takween", "تكوين", "takwenapp.com", "E-learning platform with live classes over WebRTC",
     ["NestJS", "LiveKit", "Redis", "Bunny.net"], CYAN, "play"),
    ("alkhedr-cars", "Alkhedr Autocars", "الخضر للسيارات", "alkhedrcars.com", "Authorized multi-brand car dealership in Saudi Arabia",
     ["NestJS", "PostgreSQL", "AWS", "AR / EN"], VIOLET, "car"),
    ("alkhedr-motors", "Alkhedr Motors", "الخضر موتورز", "alkhedrmotors.com", "Official ZX Auto agent in KSA · compare & test-drive",
     ["Automotive", "Saudi Arabia", "AR / EN"], PINK, "car"),
    ("bsohula", "Bsohula", "بسهولة", "bsohula.com", "City super-app: shops, services, food & events",
     ["Multi-vendor", "Mobile app", "Egypt"], ORANGE, "pin"),
    ("dukan", "Dukan Abdelaziz", "دكان عبدالعزيز", "dukanabdelaziz.com", "Home-appliances e-commerce shipping across Egypt",
     ["E-commerce", "Payments", "Egypt"], GREEN, "cart"),
    ("levoile", "Le Voile", "", "levoilestores.com", "Modest women's fashion store with delivery across Egypt",
     ["E-commerce", "Fashion", "Egypt"], YELLOW, "hanger"),
]


if __name__ == "__main__":
    header(); terminal(); impact(); builds(); marquee(); divider()
    for i, p in enumerate(PROJECTS):
        project(*p, i)
    for slug, text, tag in [
        ("whoami", "whoami", "~/"),
        ("impact", "Impact in numbers", "01"),
        ("live", "Live in production", "02"),
        ("builds", "Things I've built", "03"),
        ("stack", "Tech arsenal", "04"),
        ("github", "GitHub & Competitive Programming", "05"),
    ]:
        title(slug, text, tag)
    print("written to", os.path.normpath(OUT))
