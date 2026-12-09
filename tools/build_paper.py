"""The Backend Times — generates every newspaper SVG used by README.md into ../assets.

Needs fontTools:   pip install fonttools
Run:               python3 tools/build_paper.py

Fonts (all SIL Open Font License, from Google Fonts) live in tools/fonts and are
subset + embedded into each SVG, so the page looks the same on every machine.
"""
import base64
import html
import io
import os

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
FONTS = os.path.join(HERE, "fonts")
os.makedirs(OUT, exist_ok=True)

PAPER, INK, MUTED, RULE, RED = "#f3eee3", "#1a1714", "#5e5648", "#c9bea6", "#b3261e"
SHADE = "#e9e2d2"

FONT_FILES = {
    "mast": "UnifrakturMaguntia-400.woff",
    "h9": "PlayfairDisplay-900.woff",
    "h7": "PlayfairDisplay-700.woff",
    "hi": "PlayfairDisplay-400i.woff",
    "body": "LibreCaslonText-400.woff",
    "bodyi": "LibreCaslonText-400i.woff",
    "bodyb": "LibreCaslonText-700.woff",
    "ar": "Amiri-700.woff",
    "mono": "IBMPlexMono-400.woff",
    "monob": "IBMPlexMono-600.woff",
}
FALLBACK = {"mast": "serif", "h9": "Georgia, serif", "h7": "Georgia, serif", "hi": "Georgia, serif",
            "body": "Georgia, serif", "bodyi": "Georgia, serif", "bodyb": "Georgia, serif",
            "ar": "serif", "mono": "Menlo, monospace", "monob": "Menlo, monospace"}

_metrics = {}


def metrics(key):
    if key not in _metrics:
        f = TTFont(os.path.join(FONTS, FONT_FILES[key]))
        _metrics[key] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    return _metrics[key]


def tw(s, key, size, spacing=0):
    cmap, hmtx, upm = metrics(key)
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += (hmtx[g][0] if g else upm * 0.5)
    return w * size / upm + spacing * max(len(s) - 1, 0)


def E(s):
    return html.escape(s, quote=True)


class Doc:
    """Collects SVG markup and remembers which glyphs each font needs."""

    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.parts, self.defs, self.used = [], [], {}

    def add(self, s):
        self.parts.append(s)

    def use(self, key, s):
        self.used.setdefault(key, set()).update(s)

    def text(self, x, y, s, key, size, fill=INK, anchor="start", extra=""):
        self.use(key, s)
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="tbt-{key}, {FALLBACK[key]}" font-size="{size}" '
                f'fill="{fill}" text-anchor="{anchor}" {extra}>{E(s)}</text>')

    def t(self, *a, **k):
        self.add(self.text(*a, **k))

    def para(self, lines, x, y, key, size, lh, width, fill=INK, justify=True, anchor="start"):
        """Draws wrapped lines. Justified lines place each word with its own x."""
        out = []
        for i, (words, ind, last) in enumerate(lines):
            yy = y + i * lh
            lx = x + ind
            if justify and not last and len(words) > 1:
                ws = [tw(w, key, size) for w in words]
                gap = (width - ind - sum(ws)) / (len(words) - 1)
                cx = lx
                spans = []
                for w, ww in zip(words, ws):
                    self.use(key, w)
                    spans.append(f'<tspan x="{cx:.1f}">{E(w)}</tspan>')
                    cx += ww + gap
                out.append(f'<text y="{yy:.1f}" font-family="tbt-{key}, {FALLBACK[key]}" font-size="{size}" '
                           f'fill="{fill}">{"".join(spans)}</text>')
            else:
                ax = lx if anchor == "start" else (x + width / 2 if anchor == "middle" else x + width)
                out.append(self.text(ax, yy, " ".join(words), key, size, fill, anchor))
        self.add("".join(out))
        return y + len(lines) * lh

    def save(self, name):
        faces = []
        for key, chars in self.used.items():
            f = TTFont(os.path.join(FONTS, FONT_FILES[key]))
            opts = subset.Options()
            opts.flavor = "woff"
            opts.layout_features = ["*"]
            opts.name_IDs = []
            opts.notdef_outline = True
            sub = subset.Subsetter(opts)
            sub.populate(text="".join(chars) + " ")
            sub.subset(f)
            buf = io.BytesIO()
            f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            faces.append(f"@font-face{{font-family:'tbt-{key}';src:url(data:font/woff;base64,{b64}) format('woff');}}")
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h:.0f}" '
               f'viewBox="0 0 {self.w} {self.h:.0f}" role="img" aria-label="{E(self.label)}">'
               f'<title>{E(self.label)}</title><defs><style>{"".join(faces)}</style>{"".join(self.defs)}</defs>'
               f'<rect width="{self.w}" height="{self.h:.0f}" fill="{PAPER}"/>{"".join(self.parts)}</svg>\n')
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(doc)
        print(f"  {name:32s} {len(doc)/1024:6.1f} KB")


def wrap(text, key, size, width, indent=None):
    """Greedy word wrap. indent(i) -> left indent for line i. Returns [(words, indent, is_last)]."""
    indent = indent or (lambda i: 0)
    words = text.split()
    lines, cur = [], []
    space = tw(" ", key, size)
    for w in words:
        i = len(lines)
        avail = width - indent(i)
        trial = sum(tw(x, key, size) for x in cur + [w]) + space * len(cur)
        if cur and trial > avail:
            lines.append((cur, indent(i), False))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append((cur, indent(len(lines)), True))
    return lines


def rule(doc, x1, y, x2, sw=1, col=INK):
    doc.add(f'<line x1="{x1}" y1="{y:.1f}" x2="{x2}" y2="{y:.1f}" stroke="{col}" stroke-width="{sw}"/>')


def vrule(doc, x, y1, y2, sw=1, col=INK):
    doc.add(f'<line x1="{x}" y1="{y1:.1f}" x2="{x}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}"/>')


def appear(delay, dur=0.6, to=1):
    """Fade-in that starts at t=0 and holds invisible until `delay`. The element's own opacity stays
    visible, so if a viewer doesn't run animations nothing is hidden."""
    total = delay + dur
    return (f'<animate attributeName="opacity" values="0;0;{to}" keyTimes="0;{delay/total:.3f};1" '
            f'dur="{total:.2f}s" fill="freeze"/>')


def pulse_dot(cx, cy, r=5, col=RED):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"><animate attributeName="opacity" values="1;.2;1" '
            f'dur="1.4s" repeatCount="indefinite"/></circle>')


# ═════════════════════════════ FRONT PAGE ═════════════════════════════
LEAD_HEAD = "Local Engineer Ships Eight Production Systems in Two Years"
LEAD_DECK = ("From live classrooms to car dealerships in Saudi Arabia, Abdelrahman Gamgom builds "
             "the backends that keep real products running.")
LEAD_BODY = [
    "GIZA — Abdelrahman Gamgom has spent the past two years on the unglamorous work that keeps modern "
    "products alive: the APIs, the databases and the real-time pipes that users never see, but always "
    "notice the moment they break.",
    "At KLEX he owned the backend for four production apps, among them the Takween e-learning platform, "
    "where he built live classes on LiveKit with video, screen sharing and participant permissions. He "
    "also built an e-commerce backend serving more than a thousand users, wired to Shopify, Paymob and Bosta.",
    "Before that, at Menaverse, he designed three platforms from the schema up, including a logistics "
    "system with live driver tracking over WebSockets and MongoDB Change Streams, and a digital wallet "
    "kept consistent by database transactions.",
    "Today he works at BASS on an enterprise correspondence system built with Spring Boot and Hibernate, "
    "connected to Documentum and OpenText. Off the clock, he teaches competitive programming at ICPC-USC.",
]
GLANCE = [("2+", "years building backends in production"), ("8+", "production systems shipped"),
          ("1,000+", "users on a single e-commerce API"), ("10,000+", "invoices through a live POS and ERP")]
INSIDE = [("B", "The Portfolio", "six stories"), ("C", "Business & Sports", "career, ICPC"),
          ("D", "Classifieds", "the stack"), ("E", "Activity Report", "GitHub")]


def front_page():
    W, M = 1200, 40
    d = Doc(W, 0, "The Backend Times — Local engineer ships eight production systems in two years")
    # ears
    d.add(f'<rect x="{M}" y="26" width="220" height="74" fill="none" stroke="{INK}"/>')
    d.t(M + 110, 57, "“All the code that’s", "bodyi", 16, anchor="middle")
    d.t(M + 110, 79, "fit to ship.”", "bodyi", 16, anchor="middle")
    d.add(f'<rect x="{W-M-220}" y="26" width="220" height="74" fill="none" stroke="{INK}"/>')
    d.t(W - M - 110, 64, "طبعة الجيزة", "ar", 28, anchor="middle")
    d.t(W - M - 110, 88, "GIZA EDITION", "monob", 12, MUTED, "middle", 'letter-spacing="3"')
    # masthead
    size = min(104, 640 / tw("The Backend Times", "mast", 1))
    d.t(W / 2, 96, "The Backend Times", "mast", round(size, 1), anchor="middle")
    rule(d, M, 122, W - M, 3)
    rule(d, M, 128, W - M, 1)
    d.t(M, 148, "VOL. II · NO. 8", "mono", 13)
    d.t(W / 2, 148, "GIZA, EGYPT — ESTABLISHED 2023", "mono", 13, anchor="middle")
    d.t(W - M, 148, "PRICE: ONE ★ ON GITHUB", "mono", 13, anchor="end")
    rule(d, M, 160, W - M, 1)
    # kicker + headline + deck
    d.add(pulse_dot(M + 6, 196))
    d.t(M + 20, 201, "EXCLUSIVE — BACKEND ENGINEERING", "monob", 13, RED, extra='letter-spacing="2.5"')
    y = 268
    hl = wrap(LEAD_HEAD, "h9", 64, W - 2 * M)
    for i, (words, _, _) in enumerate(hl):
        d.add(f'<g>{appear(0.15 + i * 0.25)}' + d.text(M, y + i * 70, " ".join(words), "h9", 64) + "</g>")
    y += (len(hl) - 1) * 70 + 50
    y = d.para(wrap(LEAD_DECK, "hi", 25, 980), M, y, "hi", 25, 34, 980, INK, justify=False)
    rule(d, M, y - 8, W - M, 1)
    d.t(M, y + 14, "BY OUR STAFF REPORTER", "monob", 12, extra='letter-spacing="2"')
    d.t(W - M, y + 14, "FILED FROM GIZA, EGYPT", "mono", 12, MUTED, "end", 'letter-spacing="2"')
    rule(d, M, y + 26, W - M, 1)
    top = y + 66

    # article: two justified columns with a drop cap
    cw, gut = 355, 30
    c1, c2, sx = M, M + cw + gut, M + 2 * (cw + gut)
    size, lh = 18, 27.5
    cap = LEAD_BODY[0][0]
    cap_size = 96
    cap_w = tw(cap, "h9", cap_size) + 10
    lines = []
    for pi, p in enumerate(LEAD_BODY):
        if pi == 0:
            lines += wrap(p[1:], "body", size, cw, lambda i: cap_w if i < 3 else 0)
        else:
            lines += wrap(p, "body", size, cw, lambda i: 22 if i == 0 else 0)
    lines.append((["— Continued on page B1, The Portfolio"], 0, True))
    half = (len(lines) + 1) // 2
    d.t(c1 - 2, top + 2 * lh + 4, cap, "h9", cap_size)
    d.para(lines[:half - 1] + [lines[half - 1]], c1, top, "body", size, lh, cw)
    col2 = lines[half:]
    d.para(col2[:-1], c2, top, "body", size, lh, cw)
    end_y = top + (len(col2) - 1) * lh
    d.t(c2, end_y, col2[-1][0][0], "bodyi", 16, MUTED)
    # pull quote under column 2
    pq = "“Four production apps. One backend owner.”"
    py = end_y + 44
    rule(d, c2, py - 20, c2 + cw, 2)
    py = d.para(wrap(pq, "hi", 26, cw), c2, py + 16, "hi", 26, 34, cw, INK, justify=False, anchor="middle")
    d.t(c2 + cw / 2, py - 6, "FROM THE KLEX YEARS", "mono", 11, MUTED, "middle", 'letter-spacing="2"')
    rule(d, c2, py + 8, c2 + cw, 2)
    col_bottom = max(top + half * lh, py + 8)

    # sidebar: at a glance
    sw = W - M - sx
    by = top - 22
    d.add(f'<rect x="{sx}" y="{by}" width="{sw}" height="38" fill="{INK}"/>')
    d.t(sx + sw / 2, by + 25, "AT A GLANCE", "monob", 14, PAPER, "middle", 'letter-spacing="4"')
    ry = by + 38
    for i, (num, label) in enumerate(GLANCE):
        d.add(f'<g>{appear(0.6 + i * 0.2, 0.5)}' + d.text(sx + 18, ry + 62, num, "h9", 52) + "</g>")
        ry = d.para(wrap(label, "body", 16, sw - 36), sx + 18, ry + 90, "body", 16, 21, sw - 36, MUTED, justify=False) - 2
        if i < len(GLANCE) - 1:
            rule(d, sx + 18, ry + 4, sx + sw - 18, 1, RULE)
    ry += 14
    d.add(f'<rect x="{sx}" y="{by}" width="{sw}" height="{ry - by:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
    # stamp
    d.add(f'<g transform="translate({sx + sw - 78},{by + 70}) rotate(-12)" opacity=".9">{appear(1.6, 0.12, 0.9)}'
          f'<animateTransform attributeName="transform" type="scale" additive="sum" values="1.8;1.8;0.92;1" keyTimes="0;.82;.94;1" dur="1.95s" fill="freeze"/>'
          f'<rect x="-66" y="-24" width="132" height="48" rx="4" fill="none" stroke="{RED}" stroke-width="3.5"/>'
          f'<rect x="-60" y="-18" width="120" height="36" rx="2" fill="none" stroke="{RED}" stroke-width="1.2"/>'
          + d.text(0, 9, "EXTRA!", "h9", 26, RED, "middle", 'letter-spacing="2"') + "</g>")
    # inside this edition
    iy = ry + 34
    d.t(sx, iy, "INSIDE THIS EDITION", "monob", 13, extra='letter-spacing="3"')
    rule(d, sx, iy + 10, sx + sw, 2)
    iy += 40
    for letter, name, note in INSIDE:
        d.add(f'<rect x="{sx}" y="{iy - 20}" width="26" height="26" fill="{INK}"/>')
        d.t(sx + 13, iy - 1, letter, "h9", 18, PAPER, "middle")
        d.t(sx + 38, iy, name, "bodyb", 17)
        d.t(sx + sw, iy, note, "bodyi", 15, MUTED, "end")
        nw = tw(name, "bodyb", 17)
        rule_x1 = sx + 44 + nw
        rule_x2 = sx + sw - tw(note, "bodyi", 15) - 8
        if rule_x2 > rule_x1:
            d.add(f'<line x1="{rule_x1:.1f}" y1="{iy - 4}" x2="{rule_x2:.1f}" y2="{iy - 4}" stroke="{MUTED}" stroke-dasharray="1 4"/>')
        iy += 38
    side_bottom = iy - 10

    vrule(d, c2 - gut / 2, top - 22, max(col_bottom, side_bottom))
    vrule(d, sx - gut / 2, top - 22, max(col_bottom, side_bottom))
    d.h = max(col_bottom, side_bottom) + 36
    d.save("front-page.svg")


# ═════════════════════════════ TICKER ═════════════════════════════
TICKER = ["Takween classrooms go live over WebRTC", "POS and ERP now runs six branches",
          "Alkhedr Autocars serves buyers across Saudi Arabia", "Drivers tracked live via MongoDB Change Streams",
          "BASS correspondence system connects to OpenText", "Wallet transfers settle inside database transactions",
          "Now teaching at ICPC-USC"]


def ticker():
    W, H = 1200, 58
    d = Doc(W, H, "Breaking: " + "; ".join(TICKER))
    d.add(f'<rect width="{W}" height="{H}" fill="{INK}"/>')
    items = "   ◆   ".join(s.upper() for s in TICKER) + "   ◆   "
    iw = tw(items, "monob", 17, 1)
    run = (d.text(0, 36, items, "monob", 17, PAPER, extra='letter-spacing="1"') +
           d.text(iw, 36, items, "monob", 17, PAPER, extra='letter-spacing="1"'))
    d.add(f'<g transform="translate(190,0)"><g>{run}<animateTransform attributeName="transform" type="translate" '
          f'from="0 0" to="-{iw:.1f} 0" dur="{iw/70:.1f}s" repeatCount="indefinite"/></g></g>')
    d.add(f'<rect x="0" y="0" width="190" height="{H}" fill="{RED}"/>')
    d.add(f'<circle cx="26" cy="29" r="6" fill="{PAPER}"><animate attributeName="opacity" values="1;.15;1" dur="1s" repeatCount="indefinite"/></circle>')
    d.t(42, 36, "BREAKING", "monob", 18, PAPER, extra='letter-spacing="3"')
    d.add(f'<path d="M190 0 l14 {H/2} l-14 {H/2}z" fill="{RED}"/>')
    d.save("ticker.svg")


# ═════════════════════════════ SECTION HEADERS & FOOTER ═════════════════════════════
def section(slug, letter, title, sub, page):
    W, M, H = 1200, 40, 118
    d = Doc(W, H, f"Section {letter}: {title}")
    rule(d, M, 14, W - M, 4)
    rule(d, M, 21, W - M, 1)
    d.add(f'<rect x="{M}" y="36" width="66" height="66" fill="{INK}"/>')
    d.t(M + 33, 87, letter, "h9", 50, PAPER, "middle")
    d.t(M + 90, 72, title, "h9", 44)
    d.t(M + 92, 99, sub, "bodyi", 18, MUTED)
    d.t(W - M, 62, f"SECTION {letter}", "monob", 13, extra='letter-spacing="3"', anchor="end")
    d.t(W - M, 84, page, "mono", 13, MUTED, "end", 'letter-spacing="2"')
    rule(d, M, H - 4, W - M, 1)
    d.save(f"section-{slug}.svg")


def footer():
    W, M, H = 1200, 40, 104
    d = Doc(W, H, "The Backend Times — printed in Giza")
    rule(d, M, 14, W - M, 1)
    rule(d, M, 20, W - M, 4)
    size = 34
    d.t(W / 2, 62, "The Backend Times", "mast", size, anchor="middle")
    d.t(M, 58, "© ABDELRAHMAN GAMGOM", "mono", 12, MUTED, extra='letter-spacing="2"')
    d.t(W - M, 58, "PRINTED IN GIZA, EGYPT", "mono", 12, MUTED, "end", 'letter-spacing="2"')
    d.t(W / 2, 90, "Set in Playfair Display, Libre Caslon and UnifrakturMaguntia. All the code that’s fit to ship.",
        "bodyi", 14, MUTED, "middle")
    d.save("footer.svg")


# ═════════════════════════════ PORTFOLIO STORIES ═════════════════════════════
def icon_path(kind):
    """Shapes drawn in a 180x120 box, filled with halftone dots."""
    if kind == "screen":
        return ('<path fill-rule="evenodd" d="M10 4h160v92H10zM22 16v68h136V16z"/><path d="M70 96h40l8 16H62z"/>'
                '<path d="M78 30l34 20-34 20z"/>')
    if kind == "car":
        return ('<path d="M6 82V66q2-12 18-14l26-4 22-24q5-5 14-5h46q9 0 14 7l18 22q16 3 16 18v16z"/>'
                '<circle cx="46" cy="84" r="17"/><circle cx="136" cy="84" r="17"/>')
    if kind == "key":
        return ('<path fill-rule="evenodd" d="M50 20a40 40 0 1 1 0 80a40 40 0 1 1 0-80zM50 46a14 14 0 1 0 0 28a14 14 0 1 0 0-28z"/>'
                '<path d="M86 52h88v16h-14v18h-16V68h-12v12h-16V68H86z"/>')
    if kind == "pin":
        return ('<path fill-rule="evenodd" d="M90 118C62 84 50 64 50 46a40 40 0 0 1 80 0c0 18-12 38-40 72zM90 30a16 16 0 1 0 0 32a16 16 0 1 0 0-32z"/>')
    if kind == "washer":
        return ('<path fill-rule="evenodd" d="M44 2h92q8 0 8 8v104q0 6-6 6H42q-6 0-6-6V10q0-8 8-8zM90 44a32 32 0 1 0 0 64a32 32 0 1 0 0-64zM48 12v14h40V12z"/>'
                '<circle cx="114" cy="19" r="6"/><circle cx="130" cy="19" r="6"/><path d="M68 80a22 22 0 0 0 44 0z"/>')
    if kind == "hanger":
        return ('<path fill="none" stroke="url(#ht)" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" '
                'd="M80 22a12 12 0 1 1 12 12v12L14 100h152L92 46"/>')
    return ""


STORIES = [
    ("takween", "https://www.takwenapp.com/", "takwenapp.com", "EDUCATION · KLEX", "screen",
     "Takween Takes the Classroom Live",
     "Live video classes with screen sharing and participant permissions, built on LiveKit, with media "
     "served through Bunny.net and APIs sped up by Redis caching."),
    ("alkhedr-cars", "https://www.alkhedrcars.com/ar", "alkhedrcars.com", "AUTOMOTIVE · SAUDI ARABIA", "car",
     "A Dealership Built Part by Part",
     "A normalized PostgreSQL schema assembles every car from its components, with all content stored "
     "in Arabic and English and the platform running on AWS."),
    ("alkhedr-motors", "https://www.alkhedrmotors.com/ar", "alkhedrmotors.com", "AUTOMOTIVE · SAUDI ARABIA", "key",
     "ZX Auto Arrives in the Kingdom",
     "The official ZX Auto agent’s platform lets buyers compare models and book a test drive online, "
     "in Arabic and English."),
    ("bsohula", "https://www.bsohula.com/", "bsohula.com", "LOCAL · SADAT CITY", "pin",
     "One App for an Entire City",
     "Shops, maintenance, food and events across Sadat City, gathered into a single app for the people "
     "who live there."),
    ("dukan", "https://dukanabdelaziz.com/", "dukanabdelaziz.com", "RETAIL · EGYPT", "washer",
     "Appliances, Delivered Nationwide",
     "An online store for home appliances, screens and air conditioners, shipping to every governorate "
     "in Egypt."),
    ("levoile", "https://levoilestores.com/", "levoilestores.com", "FASHION · EGYPT", "hanger",
     "Modest Fashion Moves Online",
     "Hijab scarves, inner caps and wool sets, sold online with fast delivery across Egypt."),
]


LOGOS = os.path.join(HERE, "logos")
DARK_LOGOS = {"alkhedr-motors"}  # white logos get printed on an ink clipping


def logo_data(slug):
    """Returns (data_uri, width, height) for tools/logos/<slug>.svg|.png."""
    import re
    import struct
    for ext, mime in (("svg", "image/svg+xml"), ("png", "image/png")):
        path = os.path.join(LOGOS, f"{slug}.{ext}")
        if os.path.exists(path):
            raw = open(path, "rb").read()
            if ext == "png":
                w, h = struct.unpack(">II", raw[16:24])
            else:
                vb = re.search(rb'viewBox="([-\d.\s,]+)"', raw)
                w, h = [float(v) for v in re.split(rb"[\s,]+", vb.group(1).strip())][2:4]
            return f"data:{mime};base64,{base64.b64encode(raw).decode()}", w, h
    raise FileNotFoundError(f"no logo for {slug} in {LOGOS}")


def clipping(slug, cx, cy, i):
    """The project's real logo, pasted into the paper like a clipping with tape on two corners."""
    uri, lw, lh = logo_data(slug)
    cw, ch = 330, 116
    pad = 18
    s = min((cw - 2 * pad) / lw, (ch - 2 * pad) / lh)
    iw, ih = lw * s, lh * s
    card = INK if slug in DARK_LOGOS else "#ffffff"
    rot = (-2.2, 1.8, -1.4, 2.4, -1.9, 1.5)[i % 6]
    tape = (f'<rect x="-24" y="-9" width="48" height="18" fill="#efe6c8" fill-opacity=".85" stroke="{RULE}" stroke-width=".6"/>')
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">'
            f'<rect x="{-cw/2 + 5}" y="{-ch/2 + 6}" width="{cw}" height="{ch}" fill="{INK}" opacity=".18"/>'
            f'<rect x="{-cw/2}" y="{-ch/2}" width="{cw}" height="{ch}" fill="{card}" stroke="{RULE}"/>'
            f'<image href="{uri}" x="{-iw/2:.1f}" y="{-ih/2:.1f}" width="{iw:.1f}" height="{ih:.1f}" '
            f'preserveAspectRatio="xMidYMid meet"/>'
            f'<g transform="translate({-cw/2 + 8},{-ch/2 + 2}) rotate(-28)">{tape}</g>'
            f'<g transform="translate({cw/2 - 8},{ch/2 - 2}) rotate(-28)">{tape}</g></g>')


def stories():
    W, P = 584, 18
    inner = W - 2 * P
    # first pass: tallest story decides the shared height
    layouts = []
    for s in STORIES:
        hl = wrap(s[5], "h7", 29, inner)
        bd = wrap(s[6], "body", 16.5, inner)
        layouts.append((hl, bd))
    img_h = 168
    body_top = P + img_h + 96
    H = max(body_top + len(hl) * 34 + 14 + len(bd) * 24 for hl, bd in layouts) + 58
    for i, (s, (hl, bd)) in enumerate(zip(STORIES, layouts)):
        slug, url, domain, kicker, icon, head, body = s
        d = Doc(W, H, f"{head} — {domain}")
        d.defs.append(f'<pattern id="ht" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                      f'<circle cx="3.5" cy="3.5" r="2.6" fill="{INK}"/></pattern>'
                      f'<pattern id="bg" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                      f'<circle cx="3" cy="3" r="1.1" fill="{RULE}"/></pattern>'
                      f'<clipPath id="press"><rect x="{P}" y="{P}" width="{inner}" height="{img_h}"/></clipPath>')
        d.add(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="none" stroke="{INK}"/>')
        d.add(f'<rect x="{P}" y="{P}" width="{inner}" height="{img_h}" fill="{SHADE}"/>')
        d.add(f'<g clip-path="url(#press)"><rect x="{P}" y="{P}" width="{inner}" height="{img_h}" fill="url(#bg)"/>'
              f'{clipping(slug, W / 2, P + img_h / 2 + 6, i)}</g>')
        d.add(f'<rect x="{P}" y="{P}" width="{inner}" height="{img_h}" fill="none" stroke="{INK}"/>')
        # "online now" tag
        d.add(f'<rect x="{P + 12}" y="{P + 12}" width="124" height="26" fill="{RED}"/>' + pulse_dot(P + 26, P + 25, 4, PAPER))
        d.t(P + 38, P + 30, "ONLINE NOW", "monob", 12, PAPER, extra='letter-spacing="1.5"')
        d.t(P, P + img_h + 22, f"Fig. {i + 1} — {domain}", "bodyi", 14, MUTED)
        d.t(W - P, P + img_h + 22, f"B{i + 1}", "monob", 13, MUTED, "end")
        d.t(P, P + img_h + 52, kicker, "monob", 12.5, RED, extra='letter-spacing="2"')
        y = d.para(hl, P, body_top, "h7", 29, 34, inner, justify=False)
        d.para(bd, P, y + 14, "body", 16.5, 24, inner)
        rule(d, P, H - 46, W - P, 1)
        d.add(f'<g>{d.text(P, H - 20, "READ IT LIVE AT " + domain.upper(), "monob", 13, INK, extra=chr(32) + "letter-spacing=" + chr(34) + "1.5" + chr(34))}</g>')
        d.add(f'<g>{d.text(W - P, H - 19, "→", "monob", 18, RED, "end")}'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="1.2s" repeatCount="indefinite"/></g>')
        d.save(f"story-{slug}.svg")


# ═════════════════════════════ BUSINESS & SPORTS ═════════════════════════════
CAREER = [
    ("BASS", "BASS", "Backend Developer", "04/2026 – now", True,
     "Correspondence management · Spring Boot, Hibernate, Documentum, OpenText"),
    ("KLEX", "KLEX", "Backend Developer", "11/2025 – 04/2026", False,
     "Four production apps incl. Takween · NestJS, PostgreSQL, Redis, LiveKit"),
    ("MNVS", "Menaverse (Riyadh)", "Backend Developer", "05/2024 – 11/2025", False,
     "Three platforms incl. logistics and a digital wallet · Node.js, NestJS"),
    ("FRLN", "Freelance", "Full-stack, part-time", "10/2023 – now", True,
     "Custom CRMs, a WhatsApp CRM and ERP integrations · NestJS, Angular, Next.js"),
]
SIDE = [
    ("SPORTS · ICPC", "Local Coach Trains the Next ICPC Generation",
     "Technical instructor at ICPC-USC since 2022, and its co-leader until 2024. Competes on Codeforces "
     "as GAM_GOM, with a peak rating of 1326 and more than 300 problems solved."),
    ("EDUCATION", "Class of 2025",
     "B.Sc. in Computer Science from the University of Sadat City. His graduation project, Motager, a "
     "microservices e-commerce platform in Go and NestJS, earned an A."),
]


def business():
    W, M = 1200, 40
    d = Doc(W, 0, "Career Exchange and sports pages")
    lw = 740
    sx = M + lw + 40
    sw = W - M - sx
    d.t(M, 52, "Career Exchange", "h9", 36)
    d.t(M + lw, 50, "LISTINGS AS OF THIS EDITION", "mono", 12, MUTED, "end", 'letter-spacing="2"')
    rule(d, M, 66, M + lw, 2)
    cols = [M, M + 92, M + 300, M + 500, M + 650]
    for x, h in zip(cols, ["SYMBOL", "COMPANY", "POSITION", "LISTED", "STATUS"]):
        d.t(x, 88, h, "monob", 11.5, MUTED, extra='letter-spacing="2"')
    rule(d, M, 98, M + lw, 1)
    y = 132
    for sym, co, pos, listed, active, note in CAREER:
        d.t(cols[0], y, sym, "monob", 18)
        d.t(cols[1], y, co, "bodyb", 17.5)
        d.t(cols[2], y, pos, "body", 17.5)
        d.t(cols[3], y, listed, "mono", 13.5)
        if active:
            d.add(f'<g>{d.text(cols[4], y, "▲ ACTIVE", "monob", 13.5, RED)}'
                  f'<animate attributeName="opacity" values="1;.35;1" dur="1.8s" repeatCount="indefinite"/></g>')
        else:
            d.t(cols[4], y, "■ CLOSED", "monob", 13.5, MUTED)
        d.t(cols[1], y + 26, note, "bodyi", 15, MUTED)
        rule(d, M, y + 44, M + lw, 1, RULE)
        y += 80
    left_bottom = y - 36
    # right column stories
    ry = 40
    for k, (kick, head, body) in enumerate(SIDE):
        d.t(sx, ry + 12, kick, "monob", 12.5, RED, extra='letter-spacing="2"')
        ry = d.para(wrap(head, "h7", 25, sw), sx, ry + 46, "h7", 25, 30, sw, justify=False)
        ry = d.para(wrap(body, "body", 16, sw), sx, ry + 6, "body", 16, 23, sw, justify=False)
        if k < len(SIDE) - 1:
            rule(d, sx, ry + 2, sx + sw, 2)
            ry += 24
    vrule(d, sx - 20, 30, max(left_bottom, ry))
    d.h = max(left_bottom, ry) + 30
    d.save("business.svg")


# ═════════════════════════════ CLASSIFIEDS ═════════════════════════════
ADS = [
    ("For Hire: Backend", "NestJS, Express, Spring Boot and Hibernate. REST, WebSockets and gRPC. Inquire within."),
    ("Databases Wanted", "PostgreSQL, SQL Server, MongoDB, Redis. Schema design, transactions and indexing."),
    ("Real-Time Services", "Socket.IO, WebSockets and WebRTC via LiveKit. Live tracking a specialty."),
    ("DevOps, All Hours", "Docker, GitHub Actions, Nginx, PM2, AWS EC2 and S3, Linux and Windows Server."),
    ("Integrations Done Right", "Paymob, Tap, Bosta, Shopify, Bunny.net, Documentum, OpenText. Webhooks handled."),
    ("Languages Spoken", "TypeScript, JavaScript, Java, Go and C++. Fluent in Arabic and English."),
    ("Architecture to Order", "Clean Architecture, microservices, SOLID and design patterns, delivered on schedule."),
    ("Contact the Newsroom", "gamgom298@gmail.com · LinkedIn: abdelrahman-gamgom · Giza, Egypt"),
]


def classifieds():
    W, M, gap = 1200, 40, 16
    cw = (W - 2 * M - 3 * gap) / 4
    pad = 14
    lay = [(wrap(h.upper(), "h9", 18, cw - 2 * pad), wrap(b, "body", 15, cw - 2 * pad)) for h, b in ADS]
    row_h = []
    for r in range(2):
        row_h.append(max(26 + len(hl) * 22 + 18 + len(bd) * 21 + 10 for hl, bd in lay[r * 4:(r + 1) * 4]))
    d = Doc(W, 24 + sum(row_h) + gap + 24, "Classifieds: " + "; ".join(h for h, _ in ADS))
    y0 = 20
    for i, ((head, _), (hl, bd)) in enumerate(zip(ADS, lay)):
        r, c = divmod(i, 4)
        x = M + c * (cw + gap)
        y = y0 + sum(row_h[:r]) + r * gap
        inv = i == len(ADS) - 1
        fg, bgc = (PAPER, INK) if inv else (INK, PAPER)
        d.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{row_h[r]:.1f}" fill="{bgc}" stroke="{INK}" stroke-width="1.5"/>')
        hy = d.para(hl, x + pad, y + 32, "h9", 18, 22, cw - 2 * pad, fg, justify=False, anchor="middle")
        rule(d, x + pad, hy - 8, x + cw - pad, 1, MUTED if not inv else PAPER)
        d.para(bd, x + pad, hy + 16, "body", 15, 21, cw - 2 * pad, fg, justify=False)
        if i == 0:
            d.add(f'<g transform="translate({x + cw - 30:.1f},{y - 6:.1f}) rotate(8)"><rect x="-26" y="-12" width="52" height="24" fill="{RED}"/>'
                  + d.text(0, 5, "NEW", "monob", 12, PAPER, "middle", 'letter-spacing="2"')
                  + '<animate attributeName="opacity" values="1;1;.2;1" keyTimes="0;.6;.8;1" dur="1.6s" repeatCount="indefinite"/></g>')
    d.save("classifieds.svg")


if __name__ == "__main__":
    print("The Backend Times — typesetting into", os.path.normpath(OUT))
    front_page()
    ticker()
    section("portfolio", "B", "The Portfolio", "Six stories live in production. Click any story to read it on the web.", "PAGES B1–B6")
    section("business", "C", "Business & Sports", "Career listings, the ICPC beat, and the class of 2025.", "PAGE C1")
    section("classifieds", "D", "Classifieds", "The stack, the services, and how to reach the newsroom.", "PAGE D1")
    section("activity", "E", "Activity Report", "Contributions, streaks, and a snake eating the graph.", "PAGE E1")
    stories()
    business()
    classifieds()
    footer()
