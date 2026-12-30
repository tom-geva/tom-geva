"""The letters on Tom Geva's GitHub profile, drawn in code. Run: python tools/letters.py

Every word fills its row from edge to edge. A row can have any height: strokes stretch, slits and round holes keep
their size. The line between two rows is a curve that moves, and the letters on both sides bend with it.
"""
import base64, functools, html, io, math, os
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDE = {"I": .5, "M": 1.22, "W": 1.22, " ": .3, "L": .86, "E": .92, "T": .96}


ARC = [6]                           # steps in a rounded corner. The big words get more


def shape(p):
    """p: corners as (x, y) or (x, y, radius). The number of points never depends on the height."""
    out, n = [], len(p)
    for i, q in enumerate(p):
        x, y = q[:2]
        r = q[2] if len(q) > 2 else 0
        if len(q) < 3:
            out.append((x, y))
            continue
        a, b = p[i - 1], p[(i + 1) % n]
        d = []
        for o in (a, b):
            l = math.hypot(o[0] - x, o[1] - y) or 1
            d.append(((o[0] - x) / l, (o[1] - y) / l))
        cx, cy = x + r * (d[0][0] + d[1][0]), y + r * (d[0][1] + d[1][1])
        for k in range(ARC[0] + 1):
            t = math.pi / 2 * k / ARC[0]
            out.append((cx - r * (math.cos(t) * d[1][0] + math.sin(t) * d[0][0]), cy - r * (math.cos(t) * d[1][1] + math.sin(t) * d[0][1])))
    return out


def hole(x, y, r):
    return [(x + r * math.cos(-math.pi * k / 10), y + r * math.sin(-math.pi * k / 10)) for k in range(20)]


def glyph(c, w, h, s, R):
    r = min(R, w * .48, h * .48)
    s = min(s, h * .13)
    q = min(s * 1.05, h * .15)
    e = w * .42                     # where a slit from the side ends
    if c == "T":
        b, i = min(h * .36, w * .36), w * .26
        return [shape([(0, 0), (w, 0), (w, b), (w - i, b), (w - i, h), (i, h), (i, b), (0, b)])]
    if c == "I":
        return [shape([(0, 0), (w, 0), (w, h), (0, h)])]
    if c == "L":
        b = min(h * .36, w * .4)
        return [shape([(0, 0), (w * .56, 0), (w * .56, h - b), (w, h - b), (w, h), (0, h)])]
    if c == "O":
        return [shape([(0, 0, r), (w, 0, r), (w, h, r), (0, h, r)]), hole(w / 2, h / 2, q)]
    if c == "D":
        return [shape([(0, 0), (w, 0, r), (w, h, r), (0, h)]), hole(w / 2, h / 2, q)]
    if c == "E":
        a, b = h * .335, h * .665
        return [shape([(0, 0), (w, 0), (w, a - s / 2), (e, a - s / 2), (e, a + s / 2), (w, a + s / 2), (w, b - s / 2), (e, b - s / 2), (e, b + s / 2), (w, b + s / 2), (w, h), (0, h)])]
    if c == "S":
        a, b = h * .335, h * .665
        k = min(r, a - s / 2 - 1)
        return [shape([(0, 0, k), (w, 0, k), (w, a - s / 2), (e, a - s / 2), (e, a + s / 2), (w, a + s / 2, min(k, h * .12)), (w, h, k), (0, h, k), (0, b + s / 2), (w - e, b + s / 2), (w - e, b - s / 2), (0, b - s / 2, min(k, h * .12))])]
    if c == "G":
        a, b = h * .40, h * .62
        return [shape([(0, 0, r), (w, 0, min(r, h * .3)), (w, a - s / 2), (w * .36, a - s / 2), (w * .36, b + s / 2), (w * .68, b + s / 2), (w * .68, b - s / 2), (w * .36 + s, b - s / 2), (w * .36 + s, a + s / 2), (w, a + s / 2), (w, h, min(r, h * .3)), (0, h, r)])]
    if c == "B":
        k, v = min(r, h * .24), min(r, h * .2, w * .16)
        return [shape([(0, 0), (w * .96, 0, k), (w * .96, h / 2, v), (w * .96 - v, h / 2), (w, h / 2, v), (w, h, k), (0, h)]), hole(w * .52, h * .27, q), hole(w * .52, h * .73, q)]
    if c == "P":
        b, k = h * .62, min(r, h * .3, w * .42)
        return [shape([(0, 0), (w, 0, k), (w, b, k), (w * .56, b), (w * .56, h), (0, h)]), hole(w * .54, b * .5, q)]
    if c == "A":
        d = min(h * .2, w * .3)
        return [shape([(0, h), (0, 0, r), (w, 0, r), (w, h), (w / 2 + s / 2, h), (w / 2 + s / 2, h - d), (w / 2 - s / 2, h - d), (w / 2 - s / 2, h)]), hole(w / 2, h * .42, q)]
    if c == "M":
        d, v = h * .3, min(h * .24, w * .16)
        return [shape([(0, 0), (w * .5 - v * .8, 0), (w * .5, v), (w * .5 + v * .8, 0), (w, 0), (w, h), (w * .67 + s / 2, h), (w * .67 + s / 2, d), (w * .67 - s / 2, d), (w * .67 - s / 2, h), (w * .33 + s / 2, h), (w * .33 + s / 2, d), (w * .33 - s / 2, d), (w * .33 - s / 2, h), (0, h)])]
    if c == "W":
        d, v = h * .7, min(h * .24, w * .16)
        return [shape([(0, 0), (w * .33 - s / 2, 0), (w * .33 - s / 2, d), (w * .33 + s / 2, d), (w * .33 + s / 2, 0), (w * .67 - s / 2, 0), (w * .67 - s / 2, d), (w * .67 + s / 2, d), (w * .67 + s / 2, 0), (w, 0), (w, h), (w * .5 + v * .8, h), (w * .5, h - v), (w * .5 - v * .8, h), (0, h)])]
    if c == "V":
        return [shape([(0, 0), (w * .5 - s * .55, 0), (w * .5, h * .56), (w * .5 + s * .55, 0), (w, 0), (w * .74, h), (w * .26, h)])]
    if c == "Y":
        return [shape([(0, 0), (w * .5 - s * .55, 0), (w * .5, h * .34), (w * .5 + s * .55, 0), (w, 0), (w * .74, h * .6), (w * .74, h), (w * .26, h), (w * .26, h * .6)])]
    if c == "H":
        a, b = h * .5 - h * .13, h * .5 + h * .13
        return [shape([(0, 0), (w / 2 - s / 2, 0), (w / 2 - s / 2, a), (w / 2 + s / 2, a), (w / 2 + s / 2, 0), (w, 0), (w, h), (w / 2 + s / 2, h), (w / 2 + s / 2, b), (w / 2 - s / 2, b), (w / 2 - s / 2, h), (0, h)])]
    if c == "K":
        v = w * .2
        return [shape([(0, 0), (w * .52, 0), (w * .52, h * .3), (w * .66, 0), (w, 0), (w * .8, h * .5), (w, h), (w * .66, h), (w * .52, h * .7), (w * .52, h), (0, h)])]
    raise SystemExit(f"no drawing for {c!r}")


def cuts(c, step):
    """How many pieces each edge needs, so it can bend."""
    return [max(1, math.ceil(abs(b[0] - a[0]) / step - 1e-6)) for a, b in zip(c, c[1:] + c[:1])]


def fine(c, ns):
    out = []
    for a, b, n in zip(c, c[1:] + c[:1], ns, strict=True):
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def ease(t):
    t = max(0, min(1, t))
    return t * t * t * (t * (6 * t - 15) + 10)


class Wall:
    def __init__(self, words, width, height, gap, tall, slit, radius, hold=2.3, move=1.5, letter=7):
        self.words, self.W, self.H, self.gap, self.s, self.R, self.lg = words, width, height, gap, slit, radius, letter
        n = len(words)
        self.arc = 16 if n < 3 and width > 500 else 9 if radius > 30 else 6
        short = (height - gap * (n - 1) - tall) / (n - 1)
        self.states = [[tall if i == k else short for i in range(n)] for k in range(n)]
        self.T = n * (hold + move)
        self.times = []                                     # (moment, state, how far the wave to the next state has come)
        F = 11
        for k in range(n):
            t0 = k * (hold + move)
            self.times.append((t0, k, 0))
            self.times += [(t0 + hold + move * f / F, k, f / F) for f in range(F)]
        self.times.append((self.T, 0, 0))
        self.hold, self.move = hold, move

    def edge(self, i, k, p, x):
        """Top of row i at x, while state k turns into the next one."""
        a = sum(self.states[k][:i]) + i * self.gap
        b = sum(self.states[(k + 1) % len(self.words)][:i]) + i * self.gap
        return a + (b - a) * ease((p * 2.2 - x / self.W) / 1.2)

    def letters(self, i):
        t = self.words[i]
        unit = (self.W - self.lg * (len(t) - 1)) / sum(WIDE.get(c, 1) for c in t)
        x = 0
        for c in t:
            w = WIDE.get(c, 1) * unit
            if c != " ":
                yield c, x, w
            x += w + self.lg

    def outline(self, i, c, x0, w, k, p):
        ARC[0] = self.arc
        mid = x0 + w / 2
        h = self.edge(i + 1, k, p, mid) - self.gap - self.edge(i, k, p, mid)
        return h, glyph(c, w, h, self.s, self.R)

    @functools.cache
    def pieces(self, i, c, x0, w):
        """The same cuts in every keyframe. A browser can only blend two outlines with the same number of points."""
        step = self.W / (90 if len(self.words) < 3 else 48)
        every = [[cuts(con, step) for con in self.outline(i, c, x0, w, k, p)[1]] for _, k, p in self.times]
        return [[max(e) for e in zip(*cons, strict=True)] for cons in zip(*every, strict=True)]

    def path(self, i, c, x0, w, k, p):
        g, d = self.gap, ""
        h, cons = self.outline(i, c, x0, w, k, p)
        for con, ns in zip(cons, self.pieces(i, c, x0, w), strict=True):
            s = []
            for x, y in fine(con, ns):
                X = x0 + x
                a, b = self.edge(i, k, p, X), self.edge(i + 1, k, p, X) - g
                s.append(f"{X:.1f}".removesuffix(".0") + " " + f"{a + (b - a) * y / h:.1f}".removesuffix(".0"))
            d += "M" + "L".join(s) + "Z"
        return d

    def on(self, i, a, b):
        """Colors over time for row i: a when it's small, b when it's tall."""
        n, T, u = len(self.words), self.T, self.hold + self.move
        keys = [(0, b if i == 0 else a)]
        for t, c0, c1 in ([(i * u - self.move * .75, a, b)] if i else []) + [(i * u + self.hold + self.move * .1, b, a)] + ([(T - self.move * .75, a, b)] if i == 0 else []):
            keys += [(t, c0), (t + self.move * .6, c1)]
        keys.append((T, keys[-1][1]))
        return f'<animate attributeName="fill" dur="{T:g}s" repeatCount="indefinite" keyTimes="{";".join(f"{t / T:.4f}" for t, _ in keys)}" values="{";".join(c for _, c in keys)}"/>'

    def svg(self, x, y, ink, hot):
        still, live = "", ""
        kt = ";".join(f"{t / self.T:.4f}" for t, _, _ in self.times)
        for i in range(len(self.words)):
            col = hot if i == 0 else ink
            ds = [[self.path(i, c, a, w, k, p) for _, k, p in self.times] for c, a, w in self.letters(i)]
            still += f'<path fill="{col}" d="{"".join(d[0] for d in ds)}"/>'
            live += f'<g fill="{col}">{self.on(i, ink, hot) if hot != ink else ""}'
            live += "".join(f'<path d="{d[0]}"><animate attributeName="d" dur="{self.T:g}s" repeatCount="indefinite" keyTimes="{kt}" values="{";".join(d)}"/></path>' for d in ds) + "</g>"
        return f'<g transform="translate({x} {y})" fill-rule="evenodd"><g class="still">{still}</g><g class="live">{live}</g></g>'


def font(text):
    f = TTFont(os.path.join(ROOT, "tools", "MonaSans.woff2"))
    o = subset.Options()
    o.flavor, o.layout_features = "woff2", ["kern", "liga", "calt", "ccmp", "locl", "mark"]
    s = subset.Subsetter(o)
    s.populate(text=text)
    s.subset(f)
    b = io.BytesIO()
    f.flavor = "woff2"
    f.save(b)
    return base64.b64encode(b.getvalue()).decode()


THEME = {  # ink, quiet text, accent, background
    "dark": ("#FFFFFF", "#B7C0D6", "#5C7AFF", None),
    "light": ("#14213D", "#47536E", "#3355FF", None),
    "phone": ("#FFFFFF", "#C3CCE2", "#6D88FF", "#14213D"),
}


class Page:
    def __init__(self, theme, w):
        self.ink, self.soft, self.hot, self.bg = THEME[theme]
        self.w, self.body, self.text = w, "", ""

    def t(self, x, y, size, weight, lines, color=None, lead=1.45, extra=""):
        for i, l in enumerate(lines if isinstance(lines, (list, tuple)) else [lines]):
            self.text += l
            self.body += f'<text x="{x}" y="{y + i * size * lead:.1f}" font-size="{size}" font-weight="{weight}" fill="{color or self.ink}"{' class="turn"' if extra else ""}>{html.escape(l)}{extra}</text>'

    def save(self, name, h, title):
        bg = f'<rect width="{self.w}" height="{h}" rx="20" fill="{self.bg}"/>' if self.bg else ""
        style = "text{font-family:M,'Mona Sans','Segoe UI',system-ui,sans-serif;letter-spacing:-.005em}.still{display:none}@media(prefers-reduced-motion:reduce){.live{display:none}.still{display:inline}.turn{fill:"+self.ink+"!important}}"
        if self.text:
            style = f"@font-face{{font-family:M;font-weight:200 900;src:url(data:font/woff2;base64,{font(self.text)}) format('woff2')}}" + style
        s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {h}" width="{self.w}" height="{h}" role="img"><title>{html.escape(title)}</title><style>{style}</style>{bg}{self.body}</svg>'
        open(os.path.join(ROOT, "art", name + ".svg"), "w", encoding="utf-8", newline="\n").write(s)
        print(f"{name:18} {self.w}x{h}  {len(s) / 1024:.0f} KB")
