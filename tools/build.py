"""Builds every SVG used by README.md into ../assets.

    pip install fonttools pillow
    python tools/build.py

Same look as the portfolio site: grey grid, corner ticks, hatching, one green.
Change GREEN to recolour everything (also in .github/workflows and README.md).
Fonts are SIL OFL (Google Fonts), subset and embedded so Arabic shapes correctly.
"""
import base64, html, io, math, os, re
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
GREEN, TINT, BG, LINE, TICK, INK, MUTE = "#00823b", "#d3e8db", "#f0f0f0", "#d6d6d6", "#8f8f8f", "#0a0a0a", "#454545"
FONTS = {"k": "Kufam500.ttf", "b": "Plex400.ttf", "m": "Plex500.ttf", "r": "Ruqaa700.ttf"}
M = 28  # outer margin of the framed column


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.out, self.used, self.css = w, h, title, [], {}, ""

    def add(self, s):
        self.out.append(s)

    def line(self, x1, y1, x2, y2, c=LINE):
        self.add(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}"/>')

    def text(self, x, y, s, font="b", size=24, fill=INK, anchor="middle", ltr=False):
        # with direction=rtl, anchor "start" is the right edge
        self.used.setdefault(font, set()).update(s)
        d = "ltr" if ltr else "rtl"
        self.add(f'<text x="{x}" y="{y}" direction="{d}" text-anchor="{anchor}" class="{font}" '
                 f'font-size="{size}" fill="{fill}">{html.escape(s)}</text>')

    def ticks(self, x, y, w, h, c=TICK, n=14):
        for cx, dx in ((x, 1), (x + w, -1)):
            for cy, dy in ((y, 1), (y + h, -1)):
                self.add(f'<path d="M{cx + dx * n} {cy}H{cx}V{cy + dy * n}" fill="none" stroke="{c}"/>')

    def sides(self, l=True, r=True):
        if l: self.line(M + .5, 0, M + .5, self.h)
        if r: self.line(self.w - M - .5, 0, self.w - M - .5, self.h)

    def hatch(self, y, h):
        i = f"h{y}"
        self.add(f'<clipPath id="{i}"><path d="M{M} {y}H{self.w - M}V{y + h}H{M}z"/></clipPath><g clip-path="url(#{i})">')
        x = -h
        while x < self.w + h:
            self.line(x, y + h, x + h * .62, y)
            self.add(f'<path d="M{x + 13} {y + h}L{x + 13 + h * .62} {y}" stroke="#cbcbcb" stroke-width="2"/>')
            x += 27
        self.add("</g>")
        self.line(0, y + .5, self.w, y + .5)
        self.line(0, y + h - .5, self.w, y + h - .5)

    def icon(self, name, x, y, size, fill=INK):
        p = re.search(r'd="([^"]+)"', open(os.path.join(HERE, "icons", name + ".svg")).read())[1]
        self.add(f'<path transform="translate({x} {y}) scale({size / 24})" fill="{fill}" d="{p}"/>')

    def tag(self, cx, y, s, w, dot=False):
        self.add(f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="46" fill="none" stroke="{LINE}"/>')
        bx = cx + w / 2 - 30
        self.add(f'<rect x="{bx}" y="{y + 17}" width="12" height="12" rx="{6 if dot else 0}" fill="{GREEN}"/>')
        self.text(bx - 14, y + 31, s, "b", 21, anchor="start")

    def save(self, name):
        faces = ""
        for f, chars in self.used.items():
            o = subset.Options(); o.layout_features = ["*"]; o.flavor = "woff"
            ft = TTFont(os.path.join(HERE, "fonts", FONTS[f]))
            s = subset.Subsetter(o); s.populate(text="".join(sorted(chars)) + " "); s.subset(ft)
            ft.flavor = "woff"; b = io.BytesIO(); ft.save(b)
            faces += (f"@font-face{{font-family:{f};src:url(data:font/woff;base64,{base64.b64encode(b.getvalue()).decode()})}}"
                      f".{f}{{font-family:{f},sans-serif}}")
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf8", newline="\n") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img">'
                     f'<title>{html.escape(self.title)}</title><style>{faces}{self.css}</style>'
                     f'<rect width="{self.w}" height="{self.h}" fill="{BG}"/>{"".join(self.out)}</svg>')


def hero():
    s = Svg(1200, 640, "عبدالرحمن جمجوم، مطوّر Full-stack")
    s.sides(); s.ticks(M, 0, 1200 - 2 * M, 104)
    s.text(1144, 76, "عبدالرحمن جمجوم", "r", 38, GREEN, "start")
    s.text(64, 63, "gamgom29", "m", 24, MUTE, "start", ltr=True)
    s.hatch(104, 44); s.ticks(M, 148, 1200 - 2 * M, 491)
    s.tag(600, 214, "مطوّر Full-stack من الجيزة، مصر", 322, True)
    s.text(600, 348, "ببني المنتج كله، من", "k", 72)
    s.text(600, 448, "الواجهة لحد السيرفر", "k", 72)
    s.text(600, 524, "أنظمة تجارة وتوصيل وتعليم، واجهتها بـ Next.js و Angular،", "b", 27, MUTE)
    s.text(600, 566, "ووراها NestJS و Spring Boot.", "b", 27, MUTE)
    s.line(0, 639.5, 1200, 639.5)
    s.save("hero")


def links():
    items = [("gmail", "الإيميل"), ("linkedin", "LinkedIn"), ("x", "X"), ("codeforces", "Codeforces")]
    for i, (ic, label) in enumerate(items):
        s = Svg(300, 96, label)
        first, last = i == 0, i == 3
        x0, x1 = (M if first else 0), (300 - M if last else 300)
        s.line(x0 + .5, 0, x0 + .5, 96)
        if last: s.line(x1 - .5, 0, x1 - .5, 96)
        s.ticks(x0, 0, x1 - x0, 95.5)
        cx = (x0 + x1) / 2
        w = 13 * len(label)
        s.icon(ic, cx - w / 2 - 32, 34, 28, GREEN)
        s.text(cx + 22, 57, label, "m", 25)
        s.line(0, 95.5, 300, 95.5)
        s.save("link-" + ic)


def stack():
    tech = [("nextdotjs", "Next.js"), ("nestjs", "NestJS"), ("react", "React"), ("angular", "Angular"),
            ("springboot", "Spring Boot"), ("postgresql", "PostgreSQL"), ("nodedotjs", "Node.js"), ("redis", "Redis"),
            ("docker", "Docker"), ("typescript", "TypeScript"), ("mongodb", "MongoDB"), ("go", "Go")]
    s = Svg(1200, 120, "أدوات بشتغل بيها: " + "، ".join(n for _, n in tech))
    cw, total = 220, 220 * len(tech)
    s.css = (f".t{{animation:m 48s linear infinite}}@keyframes m{{to{{transform:translateX(-{total}px)}}}}"
             "@media(prefers-reduced-motion:reduce){.t{animation:none}}")
    s.add(f'<clipPath id="c"><path d="M{M} 0H968V120H{M}z"/></clipPath><g clip-path="url(#c)"><g class="t">')
    for i, (ic, n) in enumerate(tech * 2):
        x = M + i * cw
        s.line(x + cw, 0, x + cw, 120)
        s.icon(ic, x + 24, 43, 34)
        s.text(x + 70, 69, n, "m", 24, anchor="start", ltr=True)
    s.add("</g></g>")
    s.sides(); s.line(968.5, 0, 968.5, 120); s.ticks(968.5, 0, 203, 119.5)
    s.text(1070, 68, "أدوات بشتغل بيها", "k", 22, MUTE)
    s.line(0, 119.5, 1200, 119.5)
    s.save("stack")


def head(name, tag, tw, title, lead=None, hatch=True):
    top = 92 if hatch else 0
    h = top + (300 if lead else 240)
    s = Svg(1200, h, title)
    s.sides()
    if hatch: s.hatch(0, 92)
    s.ticks(M, top, 1200 - 2 * M, h - top - .5)
    s.tag(600, top + 50, tag, tw)
    s.text(600, top + 172, title, "k", 56)
    if lead: s.text(600, top + 236, lead, "b", 26, MUTE)
    s.line(0, h - .5, 1200, h - .5)
    s.save(name)


PROJECTS = [
    ("takween", "تكوين", "منصة تعليمية بحصص مباشرة ومشاركة شاشة", "takwenapp.com", "#5b2bbd"),
    ("cars", "الخضر للسيارات", "معرض سيارات سعودي بالعربي والإنجليزي", "alkhedrcars.com", "#b3151d"),
    ("motors", "الخضر موتورز", "مقارنة الموديلات وحجز تجربة القيادة", "alkhedrmotors.com", "#27343b"),
    ("bsohula", "بسهولة", "خدمات مدينة السادات في تطبيق واحد", "bsohula.com", "#0a4da2"),
    ("dukan", "دكان عبدالعزيز", "أجهزة منزلية بتتشحن لكل المحافظات", "dukanabdelaziz.com", "#dd6a14"),
    ("levoile", "Le Voile", "متجر أزياء محتشمة بتوصيل لكل مصر", "levoilestores.com", "#8a1673"),
]


def projects():
    for i, (key, name, desc, url, color) in enumerate(PROJECTS):
        s = Svg(600, 536, f"{name}: {desc}")
        right = i % 2  # first card of each pair sits on the left in the README
        x0, x1 = (0, 600 - M) if right else (M, 600)
        s.line(x0 + .5, 0, x0 + .5, 536)
        if right: s.line(x1 - .5, 0, x1 - .5, 536)
        fx, fw = x0 + 20, x1 - x0 - 40
        s.add(f'<rect x="{fx}" y="20" width="{fw}" height="382" fill="{color}"/>')
        wx, ww = fx + 28, fw - 56
        ih = ww * 640 / 1152
        wy = 20 + (382 - ih - 26) / 2
        im = Image.open(os.path.join(HERE, "shots", key + ".webp")).resize((960, 533), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "WEBP", quality=80)
        s.add(f'<rect x="{wx}" y="{wy}" width="{ww}" height="30" rx="4" fill="#fff"/>')
        for k, c in enumerate(("#ec6a5e", "#f4bf4f", "#61c554")):
            s.add(f'<circle cx="{wx + 15 + k * 13}" cy="{wy + 13}" r="4" fill="{c}"/>')
        s.add(f'<rect x="{wx + ww / 2 - 105}" y="{wy + 5}" width="210" height="17" rx="3" fill="#ececec"/>')
        s.text(wx + ww / 2, wy + 18, url, "b", 13, "#555", ltr=True)
        s.add(f'<image x="{wx}" y="{wy + 26}" width="{ww}" height="{ih}" '
              f'href="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"/>')
        s.line(x0, 422.5, x1, 422.5)
        s.text(x1 - 20, 470, name, "k", 32, anchor="start")
        s.text(x1 - 20, 510, desc, "b", 22, MUTE, "start")
        s.line(0, 535.5, 600, 535.5)
        s.ticks(x0, 0, x1 - x0, 535.5)
        s.save("project-" + key)


def more():
    data = [("gezira", "جزيرة", ["تطبيق مفتوح المصدر للماك بـ Swift:", "الصلاة والمهام والموسيقى حوالين", "النوتش."]),
            ("motager", "Motager", ["منصة لإنشاء المتاجر الإلكترونية", "بـ Go و NestJS. مشروع التخرج،", "بتقدير A."]),
            ("erp", "نظام كاشير و ERP", ["لعميل خاص: مبيعات ومخازن وخزنة", "على 6 فروع، وأكتر من 10,000", "فاتورة."])]
    for i, (key, name, lines) in enumerate(data):
        s = Svg(400, 236, name + ": " + " ".join(lines))
        x0, x1 = (M if i == 0 else 0), (400 - M if i == 2 else 400)
        s.line(x0 + .5, 0, x0 + .5, 236)
        if i == 2: s.line(x1 - .5, 0, x1 - .5, 236)
        s.ticks(x0, 0, x1 - x0, 235.5)
        s.text(x1 - 26, 66, name, "k", 30, anchor="start")
        for k, l in enumerate(lines):
            s.text(x1 - 26, 114 + k * 36, l, "b", 21, MUTE, "start")
        s.line(0, 235.5, 400, 235.5)
        s.save("more-" + key)


def stats():
    """Dark strip, matching the services section of the site."""
    s = Svg(1200, 190, "أكتر من سنتين خبرة، 8 أنظمة شغّالة، 10,000 فاتورة على نظام كاشير واحد")
    s.add('<rect width="1200" height="190" fill="#0e1411"/>')
    w = (1200 - 2 * M) / 3
    for i, (n, l) in enumerate([("+10,000", "فاتورة على نظام كاشير واحد"), ("+8", "أنظمة شغّالة فعلاً"), ("+2", "سنين خبرة")]):
        x = M + i * w
        s.ticks(x, 0, w, 190, "#6b7a72")
        s.line(x, 0, x, 190, "#27302b")
        s.text(x + w / 2, 92, n, "k", 58, "#2fc274", ltr=True)
        s.text(x + w / 2, 144, l, "b", 24, "#b3beb8")
    s.line(1200 - M, 0, 1200 - M, 190, "#27302b")
    s.save("stats")


def experience():
    jobs = [("BASS", "Backend، من أبريل 2026 لحد دلوقتي", ["نظام مراسلات مؤسسي بـ Spring Boot", "متوصّل بـ Documentum و OpenText."]),
            ("عمل حر", "Full-stack، من أكتوبر 2023 لحد دلوقتي", ["أنظمة CRM وربط ERP", "بـ NestJS و Angular و Next.js."]),
            ("KLEX", "Backend، من نوفمبر 2025 لأبريل 2026", ["أربع تطبيقات، منها تكوين ومتجر", "بيخدم أكتر من 1,000 مستخدم."]),
            ("Menaverse", "Backend عن بُعد، من مايو 2024 لنوفمبر 2025", ["تلات منصات، منها نظام لوجستي", "بتتبّع لحظي ومحفظة رقمية."])]
    s = Svg(1200, 520, "الخبرات: " + "؛ ".join(f"{a}، {b}" for a, b, _ in jobs))
    s.sides(); s.line(600.5, 0, 600.5, 520)
    for i, (co, role, lines) in enumerate(jobs):
        x0 = 600 if i % 2 == 0 else M
        y = (i // 2) * 260
        s.ticks(x0, y, 600 - M, 259.5)
        r = x0 + 600 - M - 36
        s.text(r, y + 68, co, "k", 32, anchor="start")
        s.text(r, y + 108, role, "b", 21, GREEN, "start")
        for k, l in enumerate(lines):
            s.text(r, y + 164 + k * 40, l, "b", 25, MUTE, "start")
        s.line(0, y + 259.5, 1200, y + 259.5)
    s.save("experience")


def bayer(x, y):
    v = 0
    for b in range(3):
        xb, yb = x >> b & 1, y >> b & 1
        v = v * 4 + ((xb ^ yb) * 2 + yb)
    return (v + .5) / 64


def footer():
    s = Svg(1200, 700, "عندك فكرة؟ خلينا نبنيها من أولها لآخرها")
    s.sides(); s.hatch(0, 92); s.ticks(M, 92, 1200 - 2 * M, 607.5)
    s.text(600, 208, "عندك فكرة؟ خلينا", "k", 60)
    s.text(600, 294, "نبنيها من أولها لآخرها", "k", 60)
    s.add(f'<rect x="488" y="338" width="224" height="66" fill="{GREEN}"/>')
    s.ticks(482, 332, 236, 78, GREEN, 12)
    s.text(600, 380, "ابعتلي إيميل", "m", 25, "#fff")
    px, w, h, top0 = 4, (1200 - 2 * M) // 4, 64, 443
    d = ""
    for y in range(h):
        run = None
        for x in range(w + 1):
            t = x / (w / 1.45) * math.tau
            top = h * (.3 - .17 * math.cos(t * 2 + .5) - .11 * math.sin(t + .3))
            on = x < w and (y - top) / (h * .5) > bayer(x, y)
            if on and run is None: run = x
            if not on and run is not None:
                d += f"M{run} {y}h{x - run}v1h-{x - run}z"; run = None
    s.add(f'<path transform="translate({M} {top0}) scale({px})" fill="{GREEN}" shape-rendering="crispEdges" d="{d}"/>')
    s.line(0, 699.5, 1200, 699.5)
    s.save("footer")


os.makedirs(OUT, exist_ok=True)
hero(); links(); stack()
head("head-projects", "مشاريعي", 124, "مشاريع شغّالة، ادخل وجرّبها", "ستة منتجات اشتغلت عليها في مصر والسعودية.")
projects(); more(); stats()
head("head-experience", "خبراتي", 104, "اشتغلت فين وعملت إيه")
experience()
head("head-activity", "نشاطي", 112, "آخر سنة على GitHub")
footer()
