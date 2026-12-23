"""Builds every SVG used by README.md into ../assets.

    pip install fonttools pillow
    python tools/build.py

Same look as the portfolio site: rounded cards, device mockups, animated scenes.
Change GREEN / LIME to recolour (also scenes/scenes.css and .github/workflows).
Fonts are SIL OFL (Google Fonts), subset and embedded so Arabic shapes correctly.
"""
import base64, html, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
GREEN, LIME = "#00823b", "#2fc274"
INK, MUTE, SOFT = "#141a17", "#5b625e", "#f3f5f4"
NIGHT, CARD, EDGE, PALE, SNOW = "#0c1310", "#121b17", "#24302a", "#a8b4ae", "#f4f7f5"
FONTS = {"f4": "Markazi400.ttf", "f6": "Markazi600.ttf", "f7": "Markazi700.ttf", "m": "Plex500.ttf", "ru": "Ruqaa700.ttf"}
EASE = "cubic-bezier(.2,.7,.2,1)"
R = 44  # sheet corner radius


def path(*p): return os.path.join(HERE, *p)


def read(*p):
    with open(path(*p), encoding="utf8") as f: return f.read()


class Svg:
    def __init__(self, w, h, title, bg="#fff", corners=""):
        """corners: which corners of the sheet are rounded, any of t(op), b(ottom), l / r (bottom left / right)."""
        self.w, self.h, self.title, self.bg = w, h, title, bg
        self.out, self.used, self.css, self.still = [], {}, "", ""
        t = R if "t" in corners else 0
        l, r = (R if set("b" + c) & set(corners) else 0 for c in "lr")
        self.shape = f"M{t} 0H{w - t}Q{w} 0 {w} {t}V{h - r}Q{w} {h} {w - r} {h}H{l}Q0 {h} 0 {h - l}V{t}Q0 0 {t} 0z"

    def add(self, s): self.out.append(s)

    def text(self, x, y, s, font="f4", size=30, fill=INK, anchor="middle", ltr=False, cls=""):
        # with direction=rtl, anchor "start" is the right edge
        self.used.setdefault(font, set()).update(s)
        self.add(f'<text x="{x}" y="{y}" direction="{"ltr" if ltr else "rtl"}" text-anchor="{anchor}" '
                 f'class="{font} {cls}" font-size="{size}" fill="{fill}">{html.escape(s)}</text>')

    def rect(self, x, y, w, h, r, fill, extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>')

    def card(self, x, y, w, h): self.rect(x, y, w, h, 44, CARD, f'stroke="{EDGE}" stroke-width="2"')

    def icon(self, name, x, y, size, fill=INK):
        p = re.search(r'\bd="([^"]+)"', read("icons", name + ".svg"))[1]
        self.add(f'<path transform="translate({x} {y}) scale({size / 24})" fill="{fill}" d="{p}"/>')

    def pic(self, file, w, h, attrs, q=80):
        im = Image.open(path(*file)).convert("RGB").resize((w, h), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "WEBP", quality=q)
        self.add(f'<image {attrs} href="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"/>')

    def head(self, y, eye, lines, fill=INK, mute=MUTE, size=76):
        self.text(self.w / 2, y, eye, "f4", 31, mute)
        for i, l in enumerate(lines):
            self.text(self.w / 2, y + 82 + i * size * 1.12, l, "f7", size, fill)

    def save(self, name):
        faces = ""
        for f, chars in self.used.items():
            o = subset.Options(); o.layout_features = ["*"]; o.flavor = "woff"
            ft = TTFont(path("fonts", FONTS[f]))
            s = subset.Subsetter(o); s.populate(text="".join(sorted(chars)) + " "); s.subset(ft)
            ft.flavor = "woff"; b = io.BytesIO(); ft.save(b)
            faces += (f"@font-face{{font-family:{f};src:url(data:font/woff;base64,{base64.b64encode(b.getvalue()).decode()})}}"
                      f".{f}{{font-family:{f},serif}}")
        still = f"@media(prefers-reduced-motion:reduce){{{self.still}}}" if self.still else ""
        edge = f'stroke="{EDGE}" stroke-width="3"' if self.bg == NIGHT else ""  # keeps the card visible on GitHub dark
        bg = f'<path d="{self.shape}" fill="{self.bg}"/>' if self.bg else ""
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf8", newline="\n") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img">'
                     f'<title>{html.escape(self.title)}</title><style>{faces}{self.css}{still}</style>'
                     f'<clipPath id="sheet"><path d="{self.shape}"/></clipPath>{bg}'
                     f'<g clip-path="url(#sheet)">{"".join(self.out)}{f'<path d="{self.shape}" fill="none" {edge}/>' if edge else ""}</g></svg>')


def hero():
    s = Svg(1200, 1116, "عبدالرحمن جمجوم، مطوّر Full-stack", corners="t")
    s.add('<clipPath id="av"><rect x="1078" y="40" width="70" height="70" rx="21"/></clipPath>')
    s.pic(("avatar.webp",), 140, 140, 'x="1078" y="40" width="70" height="70" clip-path="url(#av)"', 88)
    s.text(1058, 90, "عبدالرحمن جمجوم", "ru", 42, INK, "start")
    s.text(52, 86, "Gamgom29", "f4", 32, MUTE, "start", ltr=True)
    s.add('<rect x="457" y="166" width="286" height="56" rx="28" fill="none" stroke="#dfe4e1" stroke-width="2"/>'
          '<circle class="pg" cx="712" cy="194" r="7" fill="#17b35b"/><circle cx="712" cy="194" r="7" fill="#17b35b"/>')
    s.text(692, 204, "متاح لمشاريع جديدة", "f4", 30, MUTE, "start")
    s.text(600, 332, "ببني المنتج كله،", "f7", 112, cls="up")
    s.text(600, 452, "من الواجهة لحد السيرفر", "f7", 112, cls="up u2")
    s.text(600, 528, "مطوّر Full-stack من الجيزة. بعمل أنظمة تجارة وتوصيل", "f4", 36, MUTE, cls="up u3")
    s.text(600, 574, "وتعليم، والناس بتستخدمها كل يوم.", "f4", 36, MUTE, cls="up u3")
    # three fixed frames, the shots slide inside them
    order = ["cars", "takween", "dukan", "motors", "bsohula", "levoile"]
    s.add("<defs>")
    for k in order:
        s.pic(("mocks", k + ".webp"), 860, 638, f'id="{k}" width="600" height="445"', 76)
    s.add('</defs><filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="22" stdDeviation="26" flood-color="#0c1310" flood-opacity=".2"/></filter>')

    def frame(cx, cy, w, rot, off, main=False):
        h = w * 445 / 600
        s.add(f'<g transform="translate({cx} {cy}) rotate({rot})">')
        if main: s.rect(-w / 2 - 11, -h / 2 - 11, w + 22, h + 22, 50, "#fff", 'filter="url(#sh)"')
        s.add(f'<clipPath id="f{off}"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="40"/></clipPath>'
              f'<g clip-path="url(#f{off})"><g transform="translate({-w / 2} {-h / 2}) scale({w / 600})"><g class="sl">')
        for n in range(7):
            s.add(f'<use href="#{order[(n + off) % 6]}" x="{n * 599.5}"/>')
        s.add("</g></g></g></g>")

    frame(82, 874, 500, -5, 0); frame(1118, 874, 500, 5, 2); frame(600, 854, 560, 0, 1, True)
    keys = "".join(f"{n / 6 * 100:.2f}%,{(n + .66) / 6 * 100:.2f}%{{transform:translateX({-599.5 * n}px)}}" for n in range(6))
    s.css = (f".sl{{animation:sl 18s infinite cubic-bezier(.65,0,.2,1)}}@keyframes sl{{{keys}to{{transform:translateX(-3597px)}}}}"
             f".up{{animation:up 1s both {EASE} .1s}}.u2{{animation-delay:.35s}}.u3{{animation-delay:.65s}}"
             "@keyframes up{from{opacity:0;filter:blur(14px);transform:translateY(30px)}}"
             ".pg{transform-box:fill-box;transform-origin:center;animation:pg 2s infinite}@keyframes pg{80%,to{transform:scale(2.6);opacity:0}}")
    s.still = ".sl,.up,.pg{animation:none}"
    s.save("hero")


def links():
    data = [("gmail", "ابعتلي إيميل", 44, 292, 142), ("linkedin", "LinkedIn", 8, 292, 98),
            ("x", "X", 8, 292, 18), ("codeforces", "Codeforces", 8, 256, 124)]
    for ic, label, x0, x1, w in data:
        s = Svg(300, 124, label)
        main = ic == "gmail"
        s.rect(x0, 16, x1 - x0, 78, 39, GREEN if main else SOFT)
        c, cx, half = ("#fff" if main else INK), (x0 + x1) / 2, (w + 42) / 2
        s.icon(ic, cx + half - 30 if main else cx - half, 40, 30, c)
        s.text(cx - 21 if main else cx + 21, 66, label, "f6", 34, c)
        s.save("link-" + ic)


TECH = [("nextdotjs", "Next.js", INK), ("nestjs", "NestJS", "#e0234e"), ("react", "React", "#0a8fb0"), ("angular", "Angular", "#d6002f"),
        ("springboot", "Spring Boot", "#4f9427"), ("postgresql", "PostgreSQL", "#336791"), ("nodedotjs", "Node.js", "#3f8a36"),
        ("redis", "Redis", "#d8352a"), ("docker", "Docker", "#1d86d6"), ("typescript", "TypeScript", "#3178c6"),
        ("mongodb", "MongoDB", "#3d9440"), ("go", "Go", "#0091b3"), ("tailwindcss", "Tailwind", "#0891b2"), ("githubactions", "Actions", "#2088ff")]


def stack():
    s = Svg(1200, 150, "أدواتي: " + "، ".join(n for _, n, _ in TECH))
    cw = 236
    s.add('<linearGradient id="g"><stop stop-color="#000"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
          '<mask id="k"><rect width="1200" height="150" fill="url(#g)"/></mask><g mask="url(#k)"><g class="t">')
    for i, (ic, n, c) in enumerate(TECH * 2):
        x = i * cw
        s.rect(x + 8, 40, 64, 64, 20, SOFT); s.icon(ic, x + 23, 55, 34, c)
        s.text(x + 84, 82, n, "f4", 31, MUTE, "start", ltr=True)
    s.add("</g></g>")
    s.css = f".t{{animation:m 46s linear infinite}}@keyframes m{{to{{transform:translateX(-{cw * len(TECH)}px)}}}}"
    s.still = ".t{animation:none}"
    s.save("stack")


def projects():
    s = Svg(1200, 340, "مشاريع شغّالة، ادخل وجرّبها بنفسك")
    s.head(92, "أعمالي", ["مشاريع شغّالة،", "ادخل وجرّبها بنفسك"])
    s.save("head-projects")
    data = [("takween", "تكوين", "منصة تعليمية بحصص مباشرة ومشاركة شاشة"), ("cars", "الخضر للسيارات", "معرض سيارات سعودي بالعربي والإنجليزي"),
            ("motors", "الخضر موتورز", "قارن الموديلات واحجز تجربة قيادة"), ("bsohula", "بسهولة", "خدمات مدينة السادات في تطبيق واحد"),
            ("dukan", "دكان عبدالعزيز", "أجهزة منزلية بتتشحن لكل محافظات مصر"), ("levoile", "Le Voile", "متجر أزياء محتشمة بتوصيل لكل مصر")]
    for i, (key, name, desc) in enumerate(data):
        s = Svg(600, 580, f"{name}: {desc}")
        x0 = 52 if i % 2 == 0 else 14  # README order: left card, then right card
        s.add(f'<clipPath id="p"><rect x="{x0}" y="10" width="534" height="396" rx="38"/></clipPath>')
        s.pic(("mocks", key + ".webp"), 1000, 742, f'x="{x0}" y="10" width="534" height="396" clip-path="url(#p)"')
        s.text(x0 + 528, 466, name, "f7", 44, anchor="start")
        s.text(x0 + 528, 512, desc, "f4", 32, MUTE, "start")
        s.save("project-" + key)


def more():
    data = [("gezira", "جزيرة", ["تطبيق مفتوح المصدر", "للماك، بيحط الصلاة", "والمهام حوالين النوتش."]),
            ("motager", "Motager", ["مشروع التخرج: منصة", "لإنشاء المتاجر بـ Go", "و NestJS. التقدير A."]),
            ("erp", "نظام كاشير و ERP", ["لعميل خاص، شغّال على", "6 فروع وأكتر من", "10,000 فاتورة."])]
    for (key, name, lines), (x0, x1, c) in zip(data, [(52, 390, "l"), (31, 369, ""), (10, 348, "r")]):
        s = Svg(400, 320, name + ": " + " ".join(lines), corners=c)
        s.rect(x0, 6, x1 - x0, 254, 38, SOFT)
        s.text(x1 - 32, 74, name, "f7", 40, anchor="start")
        for k, l in enumerate(lines):
            s.text(x1 - 32, 124 + k * 42, l, "f4", 31, MUTE, "start")
        s.save("more-" + key)


def web_scene():
    """The responsive browser: three layouts that swap as the size switch moves."""
    g = '<rect x="122" y="16" width="196" height="32" rx="11" fill="#22302a"/><rect class="wk" x="126" y="20" width="62" height="24" rx="9" fill="#00823b"/>'
    for i, t in enumerate(("1440", "780", "390")):
        g += f'<text x="{157 + i * 62}" y="36" class="c">{t}</text>'
    for n, (w, cols) in enumerate(((340, 3), (236, 2), (140, 1))):
        x = 220 - w / 2
        g += (f'<g class="wf w{n}f"><rect x="{x}" y="66" width="{w}" height="230" rx="15" fill="#1d2923" stroke="#34453c"/>'
              + "".join(f'<circle cx="{x + 18 + d * 12}" cy="83" r="3.5" fill="#40524a"/>' for d in range(3))
              + f'<text x="{x + w - 14}" y="110">متجرك</text><rect x="{x + 14}" y="101" width="44" height="8" rx="4" fill="#34453c"/>')
        cw = (w - 28 - (cols - 1) * 10) / cols
        for c, col in enumerate((LIME, "#f2b04a", "#6aa8f7")):
            cx, cy = x + w - 14 - cw - (c % cols) * (cw + 10), 124 + (c // cols) * 112
            g += (f'<clipPath id="u{n}{c}"><rect x="{cx}" y="{cy}" width="{cw}" height="102" rx="11"/></clipPath><g clip-path="url(#u{n}{c})">'
                  f'<rect x="{cx}" y="{cy}" width="{cw}" height="102" fill="#26352e"/><rect x="{cx}" y="{cy}" width="{cw}" height="64" fill="{col}"/></g>')
        g += "</g>"
    g += '<path class="wc" d="M0 0l20 8-8 3-3 8z" fill="#fff" stroke="#0c1310"/>'
    css = (f".wk{{animation:wk 9s infinite {EASE}}}@keyframes wk{{0%,28%{{transform:none}}36%,61%{{transform:translateX(62px)}}69%,94%{{transform:translateX(124px)}}}}"
           f".wc{{animation:wc 9s infinite {EASE}}}@keyframes wc{{0%,20%{{transform:translate(164px,38px)}}27%,52%{{transform:translate(226px,38px)}}60%,88%{{transform:translate(288px,38px)}}to{{transform:translate(164px,38px)}}}}"
           f".wf{{opacity:0;transform-origin:220px 66px;animation:wf 9s infinite {EASE}}}.w1f{{animation-delay:-6s}}.w2f{{animation-delay:-3s}}"
           "@keyframes wf{0%{opacity:0;transform:scaleX(1.25)}5%,31%{opacity:1;transform:none}36%,to{opacity:0;transform:scaleX(.8)}}")
    return g, css


def scene(s, key, g, x, y, w):
    """Drops a 440x260 animated scene at x,y."""
    s.used.setdefault("m", set()).update("".join(re.findall(r">([^<]+)<", g)))
    s.add(f'<clipPath id="c-{key}"><rect width="440" height="260" rx="22"/></clipPath>'
          f'<g transform="translate({x} {y}) scale({w / 440})" clip-path="url(#c-{key})"><rect width="440" height="260" fill="url(#sc)"/>'
          f'<g class="sc {key}" direction="rtl">{g}</g></g>')


def services():
    s = Svg(1200, 1850, "خدماتي: واجهات، لوحات تحكم، تتبّع لحظي، ربط دفع وشحن، سيرفر وقواعد بيانات", NIGHT, "tb")
    web, css = web_scene()
    s.css = css + read("scenes", "scenes.css").replace("\n", "")
    s.still = ".sc *{animation-play-state:paused!important;animation-delay:-4.6s!important}.wf{animation:none!important}.w0f{opacity:1}"
    s.add('<radialGradient id="sc" cx=".5" cy=".3" r=".8"><stop stop-color="#1b2822"/><stop offset=".8" stop-color="#141d19"/></radialGradient>')
    s.head(110, "خدماتي", ["كل اللي نظامك محتاجه،", "عند شخص واحد"], SNOW, PALE)
    cards = [("web", "مواقع وواجهات", ["بتتظبط على كل شاشة، بالعربي والإنجليزي،", "بـ Next.js و React و Angular."]),
             ("dash", "أنظمة ولوحات تحكم", ["كاشير و ERP و CRM، بصلاحيات لكل موظف", "وتقارير تعرف منها شغلك ماشي إزاي."]),
             ("map", "تتبّع ورسايل لحظية", ["مكان السواق وحالة الطلب والشات،", "كله بيتحدّث من غير ريفريش."]),
             ("api", "ربط الدفع والشحن", ["Paymob و Tap و Bosta و Shopify،", "والتحديثات بترجعلك لوحدها."])]
    for i, (k, t, d) in enumerate(cards):
        x, y = (612 if i % 2 == 0 else 48), 372 + (i // 2) * 540
        s.card(x, y, 540, 520)
        scene(s, k, web if k == "web" else read("scenes", k + ".svg"), x + 20, y + 20, 500)
        s.text(x + 508, y + 382, t, "f7", 42, SNOW, "start")
        for n, l in enumerate(d): s.text(x + 508, y + 430 + n * 42, l, "f4", 31, PALE, "start")
    s.card(48, 1452, 1104, 346)
    scene(s, "db", read("scenes", "db.svg"), 632, 1477, 500)
    s.text(590, 1552, "سيرفر وقواعد بيانات", "f7", 42, SNOW, "start")
    for n, l in enumerate(["ده أساس شغلي. بصمّم الجداول والـ API", "بـ NestJS أو Spring Boot، وكل حركة فلوس", "بتتعمل كلها أو تترجع كلها."]):
        s.text(590, 1604 + n * 44, l, "f4", 32, PALE, "start")
    s.save("services")


def how():
    s = Svg(1200, 1130, "أكتر من سنتين خبرة، 8 أنظمة شغّالة، 10,000 فاتورة على نظام واحد. أربع خطوات من الفكرة للتشغيل", NIGHT, "tb")
    s.card(48, 48, 1104, 180)
    for i, (n, l) in enumerate([("+10,000", "فاتورة على نظام واحد"), ("+8", "أنظمة شغّالة"), ("+2", "سنين خبرة")]):
        x = 48 + 368 * i
        if i: s.add(f'<path d="M{x} 84V192" stroke="{EDGE}" stroke-width="2"/>')
        s.text(x + 184, 138, n, "m", 58, LIME, ltr=True); s.text(x + 184, 188, l, "f4", 32, PALE)
    s.head(326, "إزاي بشتغل", ["أربع خطوات من الفكرة للتشغيل"], SNOW, PALE)
    icons = ['<circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/>',
             '<ellipse cx="12" cy="5.5" rx="7" ry="2.5"/><path d="M5 5.5v13c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-13M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5"/>',
             '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
             '<path d="M5 15c-1.5 1.3-2 5-2 5s3.7-.5 5-2M9 12a22 22 0 0 1 12-9c0 5-3 9-9 12zM9 12H5s.5-3 2-4 5 0 5 0M12 15v4s3-.5 4-2 0-5 0-5"/>']
    steps = [("نفهم المطلوب", ["مين هيستخدم النظام،", "وإيه أول حاجة لازم تشتغل."]), ("نصمّم البيانات", ["الجداول الأول، لأن أي غلطة", "فيها بتكبر مع كل شاشة."]),
             ("نبني الواجهة والسيرفر", ["جزء جزء، وكل جزء بيتجرّب", "قبل اللي بعده."]), ("ننشر ونشغّل", ["بـ Docker و GitHub Actions،", "وكل تحديث بينزل بنفس الخطوات."])]
    y0, dy = 520, 160
    line = f'd="M600 {y0}V{y0 + 3 * dy}" stroke-width="4"'
    s.add(f'<path {line} stroke="{EDGE}"/><path class="rail" pathLength="1" {line} stroke="{LIME}"/>')
    for i, (t, d) in enumerate(steps):
        y, right, a = y0 + i * dy, i % 2 == 0, 2 + i * 19
        node = f'<rect x="588" y="{y - 12}" width="24" height="24" rx="8"'
        s.add(f'<circle cx="600" cy="{y}" r="24" fill="{LIME}" class="halo" style="animation-delay:{i * 1.7:.1f}s"/>'
              f'{node} fill="{NIGHT}" stroke="#3f544a" stroke-width="3"/>{node} fill="{LIME}" class="nd{i}"/>')
        ix = 452 if right else 658
        s.rect(ix, y - 45, 90, 90, 28, "#1b2521", 'stroke="#2d3c35" stroke-width="2"')
        s.add(f'<g transform="translate({ix + 25} {y - 20}) scale(1.67)" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icons[i]}</g>')
        s.text(ix + (-30 if right else 120), y + 10, str(i + 1), "m", 26, PALE)
        tx, an = (658, "end") if right else (542, "start")
        s.text(tx, y - 18, t, "f7", 42, SNOW, an)
        for n, l in enumerate(d): s.text(tx, y + 24 + n * 38, l, "f4", 31, PALE, an)
        s.css += f".nd{i}{{animation:nd{i} 9s infinite}}@keyframes nd{i}{{0%,{a}%{{opacity:0}}{a + 4}%,94%{{opacity:1}}to{{opacity:0}}}}"
    s.css += (".rail{stroke-dasharray:1;animation:rail 9s infinite linear}@keyframes rail{0%,3%{stroke-dashoffset:1;opacity:1}62%,94%{stroke-dashoffset:0;opacity:1}to{stroke-dashoffset:0;opacity:0}}"
              ".halo{opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 9s infinite}@keyframes halo{0%{opacity:0;transform:scale(.4)}4%{opacity:.35}14%,to{opacity:0;transform:scale(1.7)}}")
    s.still = ".rail,.halo,.nd0,.nd1,.nd2,.nd3{animation:none!important}"
    s.save("how")


def experience():
    jobs = [("BASS", ["مطوّر Backend، المعادي", "من أبريل 2026 لحد دلوقتي"], ["نظام مراسلات مؤسسي بـ Spring Boot،", "مربوط بـ Documentum و OpenText."]),
            ("عمل حر", ["مطوّر Full-stack، دوام جزئي", "من أكتوبر 2023 لحد دلوقتي"], ["أنظمة CRM للمبيعات والواتساب", "بـ NestJS و Angular و Next.js."]),
            ("KLEX", ["مطوّر Backend، مصر", "من نوفمبر 2025 لأبريل 2026"], ["أربع تطبيقات، منها متجر بيخدم أكتر", "من 1,000 مستخدم، ومنصة تكوين."]),
            ("Menaverse", ["مطوّر Backend، الرياض (عن بُعد)", "من مايو 2024 لنوفمبر 2025"], ["تلات منصات، منها نظام لوجستي", "بتتبّع لحظي ومحفظة رقمية."])]
    s = Svg(1200, 870, "الخبرات: " + "؛ ".join(f"{a}، {'، '.join(b)}" for a, b, _ in jobs), NIGHT, "tb")
    s.head(100, "خبراتي", ["اشتغلت فين وعملت إيه"], SNOW, PALE)
    for i, (co, wh, d) in enumerate(jobs):
        y = 248 + i * 148
        s.add(f'<path d="M48 {y}H1152" stroke="{EDGE}" stroke-width="2"/>')
        s.text(1144, y + 66, co, "f7", 46, SNOW, "start")
        for n in (0, 1):
            s.text(912, y + 62 + n * 42, wh[n], "f4", 31, PALE, "start")
            s.text(486, y + 62 + n * 42, d[n], "f4", 32, SNOW, "start")
    s.save("experience")


def activity():
    for mode, ink, mute in (("light", INK, MUTE), ("dark", "#f0f6fc", "#9198a1")):
        s = Svg(1200, 230, "آخر سنة على GitHub", None)
        s.head(80, "نشاطي", ["آخر سنة على GitHub"], ink, mute)
        s.save("head-activity-" + mode)


def footer():
    s = Svg(1200, 800, "احكيلي عن مشروعك. ابعتلي إيميل", "#eef2f0", "tb")
    s.add('<path d="M-20 0H1220V330Q600 560-20 330z" fill="#fff"/>')
    s.text(600, 150, "احكيلي عن مشروعك", "f7", 104)
    s.text(600, 214, "مش لازم تكون كل التفاصيل جاهزة. ابعت الفكرة ونرتّبها سوا.", "f4", 36, MUTE)
    s.rect(478, 262, 244, 82, 41, GREEN)
    s.icon("gmail", 662, 288, 30, "#fff"); s.text(640, 315, "ابعتلي إيميل", "f6", 35, "#fff", "start")
    s.text(600, 690, "عبدالرحمن", "ru", 250, "#dae2de", cls="nm")
    s.css = ".nm{animation:nm 9s infinite alternate ease-in-out}@keyframes nm{from{transform:translateY(16px)}to{transform:translateY(-10px)}}"
    s.still = ".nm{animation:none}"
    s.save("footer")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (hero, links, stack, projects, more, services, how, experience, activity, footer): f()
