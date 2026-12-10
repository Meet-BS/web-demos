"""Draws every image in img/: card pictures and the page wall, plus the favicon.
Usage, from the repo root: python3 -I tools/make-images.py   (needs Google Chrome and cwebp: brew install webp)
Each picture is seeded by its name, so re-running leaves the existing ones as they are. To add a card picture,
add its name and neon to ACCENT and its object to objects(), then run this.
ponytail: drawn as SVG, shipped as WebP. The SVG filters cost ~0.5 s of painting per image; a WebP costs ~20 ms."""
import base64, json, math, os, random, re, subprocess, tempfile, zlib

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img")
out = tempfile.mkdtemp()
INK, MORTAR, BRICK = "#0d0c10", "#151318", "#2c2833"
NEON = ["#ff2e93", "#00e0ff", "#19f5a8", "#ffd60a", "#ff8a00", "#b8ff1f", "#a46bff", "#ff4d5e"]
# Objects: paper with ink outlines and the demo's neon, like the posters on the page.
DARK, MID, LIGHT, CREAM, LEAF = "#0d0c10", "#0d0c10", "#cfcad8", "#fffdf7", "#8f9a7a"
FONT = "font-family=\"'Arial Black','Arial Bold',Impact,sans-serif\" font-weight=\"900\""
rng = random.Random()
f1 = lambda v: f"{v:.1f}"


class Wall:
    """Collects defs (patterns, gradients) and art for one SVG document."""
    def __init__(self):
        self.defs, self.n = [], 0

    def uid(self, p):
        self.n += 1
        return f"{p}{self.n}"

    def bricks(self, w, h, bh):
        bw, g = bh * 2.2, max(2.0, bh * .09)
        pid = self.uid("b")
        row = lambda x, y: f'<rect x="{f1(x + g / 2)}" y="{f1(y + g / 2)}" width="{f1(bw - g)}" height="{f1(bh - g)}" rx="{f1(g / 2)}" fill="{BRICK}"/>'
        self.defs.append(f'<pattern id="{pid}" width="{f1(bw)}" height="{f1(2 * bh)}" patternUnits="userSpaceOnUse">'
                         f'<rect width="{f1(bw)}" height="{f1(2 * bh)}" fill="{MORTAR}"/>{row(0, 0)}{row(-bw / 2, bh)}{row(bw / 2, bh)}</pattern>')
        shade = []
        for r in range(int(h / bh) + 1):
            for c in range(-1, int(w / bw) + 2):
                if rng.random() < .14:
                    x, y = c * bw - (r % 2) * bw / 2 + g / 2, r * bh + g / 2
                    tone = ("#fff", rng.uniform(.03, .07)) if rng.random() < .6 else ("#000", rng.uniform(.15, .3))
                    shade.append(f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(bw - g)}" height="{f1(bh - g)}" rx="{f1(g / 2)}" fill="{tone[0]}" opacity="{tone[1]:.2f}"/>')
        return f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>' + "".join(shade)

    def blur(self, sd):
        fid = self.uid("f")
        self.defs.append(f'<filter id="{fid}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{f1(sd)}"/></filter>')
        return fid

    def grad(self, a, b):
        gid = self.uid("g")
        self.defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        return gid

    def halftone(self, cx, cy, r, col, d):
        pid, mid, rid = self.uid("h"), self.uid("m"), self.uid("r")
        self.defs.append(f'<pattern id="{pid}" width="{f1(d)}" height="{f1(d)}" patternUnits="userSpaceOnUse" patternTransform="rotate(22)">'
                         f'<circle cx="{f1(d / 2)}" cy="{f1(d / 2)}" r="{f1(d * .3)}" fill="{col}"/></pattern>'
                         f'<radialGradient id="{rid}"><stop offset=".2" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
                         f'<mask id="{mid}" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#{rid})"/></mask>')
        return f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r)}" fill="url(#{pid})" mask="url(#{mid})"/>'


def blob_path(cx, cy, r, n=8, j=.28):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.2, .2)
        rr = r * (1 + rng.uniform(-j, j))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * .85))
    d = f"M{f1(pts[0][0])} {f1(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += (f"C{f1(p1[0] + (p2[0] - p0[0]) / 6)} {f1(p1[1] + (p2[1] - p0[1]) / 6)} "
              f"{f1(p2[0] - (p3[0] - p1[0]) / 6)} {f1(p2[1] - (p3[1] - p1[1]) / 6)} {f1(p2[0])} {f1(p2[1])}")
    return d + "Z"


def bubble(cx, cy, r, col):
    d, o = blob_path(cx, cy, r), r * .12
    drips = "".join(f'<path d="M{f1(cx + rng.uniform(-.6, .6) * r)} {f1(cy + r * .55)}v{f1(rng.uniform(.3, 1.1) * r)}" stroke="{col}" stroke-width="{f1(r * .09)}" stroke-linecap="round"/>'
                    for _ in range(rng.randint(0, 3)))
    return (f'{drips}<path d="{d}" fill="{INK}" transform="translate({f1(o)} {f1(o)})"/>'
            f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{f1(r * .08)}"/>'
            f'<path d="M{f1(cx - r * .55)} {f1(cy - r * .05)}q{f1(r * .08)} {f1(-r * .45)} {f1(r * .5)} {f1(-r * .5)}" stroke="#fff" stroke-width="{f1(r * .08)}" fill="none" stroke-linecap="round" opacity=".9"/>'
            f'<circle cx="{f1(cx - r * .62)}" cy="{f1(cy + r * .2)}" r="{f1(r * .05)}" fill="#fff"/>')


def arrow(x, y, L, ang, col, w):
    a = math.radians(ang)
    b = a + rng.uniform(-.7, .7)
    p1 = (x + L * .5 * math.cos(b), y + L * .5 * math.sin(b))
    c = a + rng.uniform(-.5, .5)
    p2 = (x + L * math.cos(c), y + L * math.sin(c))
    th = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    nx, ny, hl = -math.sin(th), math.cos(th), w * 1.9
    tip = (p2[0] + hl * math.cos(th), p2[1] + hl * math.sin(th))
    head = f"M{f1(tip[0])} {f1(tip[1])}L{f1(p2[0] + nx * hl)} {f1(p2[1] + ny * hl)}L{f1(p2[0] - nx * hl)} {f1(p2[1] - ny * hl)}Z"
    shaft = f"M{f1(x)} {f1(y)}Q{f1(p1[0])} {f1(p1[1])} {f1(p2[0])} {f1(p2[1])}"
    o = w * .32
    return (f'<g stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="{shaft}" stroke="{INK}" stroke-width="{f1(w + 2 * o)}" fill="none"/><path d="{head}" fill="{INK}" stroke="{INK}" stroke-width="{f1(2 * o)}"/>'
            f'<path d="{shaft}" stroke="{col}" stroke-width="{f1(w)}" fill="none"/><path d="{head}" fill="{col}"/>'
            f'<path d="{shaft}" stroke="#fff" stroke-width="{f1(w * .16)}" fill="none" opacity=".75" transform="translate({f1(-w * .18)} {f1(-w * .18)})"/></g>')


def tag(x, y, s, col):
    d = f"M{f1(x)} {f1(y)}"
    for _ in range(rng.randint(4, 7)):
        d += (f"c{f1(s * rng.uniform(-.05, .15))} {f1(-s * rng.uniform(.4, 1))} {f1(s * rng.uniform(-.25, .35))} {f1(-s * rng.uniform(.1, .9))} "
              f"{f1(s * rng.uniform(.18, .38))} {f1(s * rng.uniform(-.15, .3))}")
    under = f"M{f1(x - s * .2)} {f1(y + s * .3)}q{f1(s)} {f1(s * .25)} {f1(s * 2.2)} {f1(-s * .2)}"
    return f'<path d="{d}{under}" stroke="{col}" stroke-width="{f1(s * .07)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def star(cx, cy, r, col):
    pts = " ".join(f"{f1(cx + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5))},{f1(cy - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5))}" for i in range(10))
    return f'<polygon points="{pts}" fill="{col}" stroke="{INK}" stroke-width="{f1(r * .12)}" stroke-linejoin="round" transform="rotate({rng.randint(-25, 25)} {f1(cx)} {f1(cy)})"/>'


def crown(x, y, s, col):
    d = f"M{f1(x)} {f1(y)}l{f1(s * .1)} {f1(-s * .55)} {f1(s * .25)} {f1(s * .3)} {f1(s * .15)} {f1(-s * .5)} {f1(s * .15)} {f1(s * .5)} {f1(s * .25)} {f1(-s * .3)} {f1(s * .1)} {f1(s * .55)}z"
    tips = "".join(f'<circle cx="{f1(x + dx * s)}" cy="{f1(y + dy * s)}" r="{f1(s * .06)}" fill="{col}"/>' for dx, dy in ((.1, -.62), (.5, -.82), (.9, -.62)))
    return f'<g transform="rotate({rng.randint(-15, 15)} {f1(x)} {f1(y)})"><path d="{d}" fill="none" stroke="{col}" stroke-width="{f1(s * .07)}" stroke-linejoin="round"/>{tips}</g>'


def splatter(x, y, s, col):
    return "".join(f'<circle cx="{f1(x + rng.gauss(0, s))}" cy="{f1(y + rng.gauss(0, s))}" r="{f1(rng.uniform(.03, .12) * s)}" fill="{col}"/>' for _ in range(rng.randint(8, 16)))


def xmark(x, y, s, col):
    return f'<path d="M{f1(x)} {f1(y)}l{f1(s)} {f1(s)}M{f1(x + s)} {f1(y)}l{f1(-s)} {f1(s)}" stroke="{col}" stroke-width="{f1(s * .18)}" stroke-linecap="round"/>'


def zigzag(x, y, s, col):
    d = f"M{f1(x)} {f1(y)}" + "".join(f"l{f1(s * .3)} {f1(s * (.35 if i % 2 else -.35))}" for i in range(6))
    return f'<path d="{d}" stroke="{col}" stroke-width="{f1(s * .08)}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'


def throw(W, x, y, txt, size, ang):
    c1, c2, c3 = rng.sample(NEON, 3)
    gid = W.grad(c1, c2)
    t = lambda attrs: f'<text {attrs}>{txt}</text>'
    return (f'<g transform="translate({f1(x)} {f1(y)}) rotate({ang})" {FONT} font-size="{f1(size)}" text-anchor="middle" stroke-linejoin="round" paint-order="stroke">'
            + t(f'x="{f1(size * .07)}" y="{f1(size * .07)}" fill="{INK}" stroke="{INK}" stroke-width="{f1(size * .3)}"')
            + t(f'fill="{c3}" stroke="{c3}" stroke-width="{f1(size * .3)}"')
            + t(f'fill="{INK}" stroke="{INK}" stroke-width="{f1(size * .17)}"')
            + t(f'fill="url(#{gid})"')
            + t(f'fill="none" stroke="#fff" stroke-width="{f1(size * .022)}" opacity=".8" transform="translate({f1(-size * .025)} {f1(-size * .03)})"')
            + "</g>")


# A leading "~" paints the word and then crosses it out.
WORDS = ["Meet", "3L!!", "5xx", "CS", "A11Y", "DietCoke-404", "TajSets?", "MRP",
         "404", "DietCoke", "~Coke", "Increment?", "Rating?", "AI", "Claude"]
PAINT = ["#ff1f8f", "#ff2e93", "#e0249a", "#ff8a00", "#ffc21a", "#ffd60a", "#19e3a0", "#19f5a8", "#00e0ff", "#b8ff1f", "#a46bff", "#ff4d5e"]


def piece(W, x, y, size, ang, skew, txt):
    """One wildstyle throw-up: 3D extrusion, neon outer line, black line, gradient fill, white shine."""
    strike, txt = txt.startswith("~"), txt.lstrip("~")
    c1, c2, c3 = rng.sample(PAINT, 3)
    gid = W.grad(c1, c2)
    ext = rng.choice(["#2a0d3a", "#0d0c10", "#3a1020", "#0b2a2a"])
    size *= min(1, 4 / len(txt)) ** .8  # long words shrink so every piece covers about the same width
    t = lambda attrs: f'<text {attrs}>{txt}</text>'
    depth = "".join(t(f'x="{f1(i * size * .016)}" y="{f1(i * size * .02)}" fill="{ext}" stroke="{ext}" stroke-width="{f1(size * .16)}"') for i in range(6, 0, -1))
    return (f'<g transform="translate({f1(x)} {f1(y)}) rotate({ang:.1f}) skewX({skew:.1f})" {FONT} font-size="{f1(size)}" letter-spacing="{f1(-size * .07)}" '
            f'text-anchor="middle" stroke-linejoin="round" paint-order="stroke">'
            + depth
            + t(f'fill="{c3}" stroke="{c3}" stroke-width="{f1(size * .27)}"')
            + t(f'fill="{INK}" stroke="{INK}" stroke-width="{f1(size * .15)}"')
            + t(f'fill="url(#{gid})"')
            + t(f'fill="none" stroke="#fff" stroke-width="{f1(size * .02)}" opacity=".85" transform="translate({f1(-size * .022)} {f1(-size * .03)})"')
            + (cross_out(size, len(txt)) if strike else "")
            + "</g>")


def cross_out(size, n):
    """A sprayed red bar across the word, ink-outlined, tilted a touch."""
    half, y = size * .3 * n, -size * .34
    d = f'M{f1(-half)} {f1(y + size * .06)}L{f1(half)} {f1(y - size * .06)}'
    return (f'<path d="{d}" stroke="{INK}" stroke-width="{f1(size * .2)}" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#ff4d5e" stroke-width="{f1(size * .12)}" stroke-linecap="round"/>')


def drips(x, y, s, col):
    return "".join(f'<path d="M{f1(x + rng.uniform(-1, 1) * s)} {f1(y)}v{f1(rng.uniform(.4, 2.2) * s)}" stroke="{col}" stroke-width="{f1(rng.uniform(.06, .14) * s)}" stroke-linecap="round"/>'
                   for _ in range(rng.randint(2, 5)))


def sparkle(x, y, r):
    return f'<path d="M{f1(x)} {f1(y - r)}Q{f1(x)} {f1(y)} {f1(x + r)} {f1(y)}Q{f1(x)} {f1(y)} {f1(x)} {f1(y + r)}Q{f1(x)} {f1(y)} {f1(x - r)} {f1(y)}Q{f1(x)} {f1(y)} {f1(x)} {f1(y - r)}z" fill="#fff"/>'


def graffiti(W, w, h, s, calm=None, feature=()):
    """A brick wall painted edge to edge, like a real hall of fame. s scales the pieces (1 = ~280px letters)."""
    bh = 18 * max(s, .45)
    bw, g = bh * 2.2, max(1.5, bh * .1)
    parts = [W.bricks(w, h, bh)]
    # Fill-in: big soft fields so no bare brick shows between pieces.
    fog = W.blur(60 * s)
    parts.append(f'<g filter="url(#{fog})">' + "".join(
        f'<ellipse cx="{f1(rng.uniform(0, w))}" cy="{f1(rng.uniform(0, h))}" rx="{f1(rng.uniform(150, 320) * s)}" ry="{f1(rng.uniform(110, 230) * s)}" fill="{rng.choice(PAINT)}" opacity=".9"/>'
        for _ in range(max(6, int(w * h / (260 * 260 * s * s))))) + "</g>")
    parts += [W.halftone(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(90, 180) * s, rng.choice(PAINT), 9 * s) for _ in range(max(2, int(w * h / (700 * 700 * s * s))))]
    # Pieces on a jittered grid, so they overlap everywhere without clumping.
    cell = 300 * s
    # ponytail: rows overlap a little, not half, and words cycle through WORDS, so each one reads in full.
    cells = [(cx, cy) for cy in range(-1, int(h / (cell * .8)) + 2) for cx in range(-1, int(w / cell) + 2)]
    rng.shuffle(cells)
    words = rng.sample(WORDS, len(WORDS))
    for i, (cx, cy) in enumerate(cells):
        x, y = (cx + rng.uniform(.1, .9)) * cell, (cy + rng.uniform(.5, .9)) * cell * .8
        size = rng.uniform(.75, 1.1) * 280 * s
        parts.append(drips(x, y + size * .05, size * .25, rng.choice(PAINT)))
        parts.append(piece(W, x, y, size, rng.uniform(-18, 18), rng.uniform(-14, 8), words[i % len(words)]))
    for _ in range(max(1, int(w * h / (750 * 750 * s * s)))):
        parts.append(arrow(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(160, 300) * s, rng.uniform(-180, 180), rng.choice(PAINT), rng.uniform(16, 26) * s))
    # Featured words go on last, big and nearly straight, so nothing paints over them.
    for txt, fx, fy, k in feature:
        parts.append(drips(fx * w, fy * h, 70 * s, rng.choice(PAINT)))
        parts.append(piece(W, fx * w, fy * h, k * 300 * s, rng.uniform(-14, 14), rng.uniform(-10, 4), txt))
    for _ in range(int(w * h / (120 * 120 * s * s))):
        parts.append(splatter(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(10, 40) * s, rng.choice(PAINT + ["#fff", INK])))
    for _ in range(int(w * h / (260 * 260 * s * s))):
        parts.append(sparkle(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(5, 14) * s))
    # The bricks show through the paint: mortar grooves and a lit lower edge on every course.
    mid = W.uid("mo")
    W.defs.append(f'<pattern id="{mid}" width="{f1(bw)}" height="{f1(2 * bh)}" patternUnits="userSpaceOnUse">'
                  f'<path d="M0 {f1(g / 2)}H{f1(bw)}M0 {f1(bh + g / 2)}H{f1(bw)}M{f1(g / 2)} 0V{f1(bh)}M{f1(bw / 2 + g / 2)} {f1(bh)}V{f1(2 * bh)}" stroke="#000" stroke-width="{f1(g)}" opacity=".4"/>'
                  f'<path d="M0 {f1(bh - .5)}H{f1(bw)}M0 {f1(2 * bh - .5)}H{f1(bw)}" stroke="#fff" stroke-width="1" opacity=".22"/></pattern>')
    parts.append(f'<rect width="{w}" height="{h}" fill="url(#{mid})" style="mix-blend-mode:multiply"/>')
    gid = W.uid("gr")
    W.defs.append(f'<filter id="{gid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{.9 / max(s, .5):.2f}" numOctaves="2" seed="7"/>'
                  f'<feColorMatrix type="saturate" values="0"/></filter>')
    parts.append(f'<rect width="{w}" height="{h}" filter="url(#{gid})" opacity=".35" style="mix-blend-mode:multiply"/>')
    if calm:
        cx, cy, rx, ry = calm
        parts.append(f'<ellipse cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="{INK}" opacity=".55" filter="url(#{W.blur(28)})"/>')
    return "".join(parts)


def svg(W, w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"{extra}>'
            f'<defs>{"".join(W.defs)}</defs>{body}</svg>')


def seed(name): rng.seed(zlib.crc32(name.encode()))


def field(x, y, w, fill=CREAM): return f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="4" fill="{fill}" stroke="{LIGHT}"/>'


def objects(ACC, HOLE=BRICK):
    O = {}
    O["basic"] = (f'<rect x="120" y="80" width="160" height="150" rx="12" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        f'<path d="M120 108h160" stroke="{MID}" stroke-width="3"/><circle cx="136" cy="94" r="4" fill="{ACC}"/><circle cx="150" cy="94" r="4" fill="{LIGHT}"/>'
        + field(140, 124, 120) + field(140, 150, 120) +
        f'<rect x="196" y="182" width="64" height="26" rx="6" fill="{DARK}"/><path d="M152 196a10 10 0 0 1 20 0v14h-20z" fill="none" stroke="{ACC}" stroke-width="3"/>')
    O["form"] = (f'<rect x="130" y="70" width="140" height="170" rx="10" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        f'<rect x="170" y="60" width="60" height="20" rx="6" fill="{MID}"/>'
        + field(150, 100, 100) + field(150, 128, 100) + field(150, 156, 100) +
        f'<rect x="150" y="190" width="100" height="28" rx="6" fill="{DARK}"/><path d="M186 204h28" stroke="{ACC}" stroke-width="3" stroke-linecap="round"/>')
    O["simple"] = (f'<circle cx="160" cy="160" r="40" fill="none" stroke="{CREAM}" stroke-width="16"/><circle cx="160" cy="160" r="40" fill="none" stroke="{MID}" stroke-width="2"/>'
        f'<path d="M196 150h96v24h-18v20h-20v-20h-58z" fill="{CREAM}" stroke="{MID}" stroke-width="2"/><circle cx="160" cy="160" r="9" fill="{ACC}"/>')
    O["multipage"] = (f'<rect x="170" y="66" width="120" height="160" rx="8" fill="{LIGHT}"/>'
        f'<rect x="145" y="78" width="120" height="160" rx="8" fill="{CREAM}" stroke="{LIGHT}" stroke-width="2"/>'
        f'<rect x="120" y="90" width="120" height="160" rx="8" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        + "".join(f'<circle cx="{146 + i * 34}" cy="120" r="11" fill="{ACC if i == 0 else LIGHT}"/><text x="{146 + i * 34}" y="125" font-family="sans-serif" font-size="13" font-weight="700" fill="{DARK if i == 0 else CREAM}" text-anchor="middle">{i + 1}</text>' for i in range(3))
        + field(138, 150, 84) + field(138, 176, 84) + f'<rect x="138" y="206" width="84" height="24" rx="6" fill="{DARK}"/>')
    O["otp"] = (f'<rect x="150" y="56" width="100" height="186" rx="18" fill="{DARK}" stroke="{CREAM}" stroke-width="2"/><rect x="158" y="72" width="84" height="150" rx="8" fill="{CREAM}"/>'
        f'<rect x="185" y="62" width="30" height="5" rx="2.5" fill="{MID}"/>'
        f'<path d="M188 100a12 12 0 0 1 24 0v12h-24z" fill="none" stroke="{DARK}" stroke-width="3"/><rect x="183" y="110" width="34" height="24" rx="4" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>'
        + "".join(f'<circle cx="{172 + i * 11}" cy="166" r="3.5" fill="{DARK}"/>' for i in range(6)) +
        f'<rect x="170" y="186" width="60" height="20" rx="5" fill="{MID}"/>')
    O["dlink"] = (f'<rect x="110" y="100" width="180" height="120" rx="10" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        f'<path d="M112 104l88 66 88-66" fill="none" stroke="{MID}" stroke-width="3"/>'
        f'<g transform="translate(220 70) rotate(-35)" fill="none" stroke-width="10"><g stroke="{DARK}" stroke-width="14"><rect x="-38" y="-14" width="44" height="28" rx="14"/><rect x="0" y="-14" width="44" height="28" rx="14"/></g>'
        f'<g stroke="{ACC}"><rect x="-38" y="-14" width="44" height="28" rx="14"/><rect x="0" y="-14" width="44" height="28" rx="14"/></g></g>')
    O["static-otp"] = ("".join(f'<rect x="{88 + i * 38}" y="120" width="30" height="42" rx="6" fill="{CREAM}" stroke="{DARK if i < 3 else LIGHT}" stroke-width="3"/>' for i in range(6))
        + "".join(f'<text x="{103 + i * 38}" y="149" font-family="sans-serif" font-size="20" font-weight="700" fill="{DARK}" text-anchor="middle">{d}</text>' for i, d in enumerate("123"))
        + f'<rect x="204" y="126" width="5" height="30" fill="{ACC}"/>'
        + f'<rect x="150" y="188" width="100" height="10" rx="5" fill="{CREAM}"/>')
    O["header"] = (f'<path d="M110 110h150l40 40-40 40h-150z" fill="{CREAM}" stroke="{MID}" stroke-width="3" stroke-linejoin="round"/>'
        f'<circle cx="270" cy="150" r="8" fill="{HOLE}" stroke="{MID}" stroke-width="3"/>'
        f'<rect x="128" y="132" width="40" height="12" rx="4" fill="{ACC}" stroke="{DARK}"/><rect x="174" y="132" width="64" height="12" rx="4" fill="{LIGHT}"/>'
        f'<rect x="128" y="156" width="110" height="12" rx="4" fill="{LIGHT}"/><path d="M278 150c40-20 50-60 30-90" fill="none" stroke="{CREAM}" stroke-width="3"/>')
    O["cookie"] = (f'<ellipse cx="200" cy="200" rx="110" ry="24" fill="{CREAM}" stroke="{LIGHT}" stroke-width="3"/>'
        f'<circle cx="200" cy="152" r="58" fill="#f2a33a"/><circle cx="200" cy="152" r="58" fill="none" stroke="{DARK}" stroke-width="3"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{DARK}"/>' for x, y, r in [(180, 130, 7), (215, 122, 5), (228, 150, 7), (190, 165, 6), (210, 180, 5), (170, 155, 4)])
        + f'<path d="M150 118c10 6 18 4 24-4" stroke="{ACC}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    O["blocking"] = (f'<rect x="100" y="70" width="200" height="160" rx="10" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        + field(118, 96, 120, LIGHT) + field(118, 120, 160, LIGHT) + field(118, 144, 140, LIGHT) +
        f'<rect x="100" y="70" width="200" height="160" rx="10" fill="{DARK}" opacity=".55"/>'
        f'<rect x="140" y="112" width="120" height="80" rx="8" fill="{CREAM}"/><rect x="156" y="128" width="88" height="10" rx="4" fill="{LIGHT}"/>'
        f'<rect x="176" y="160" width="48" height="20" rx="5" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>')
    O["slow"] = (f'<rect x="150" y="62" width="100" height="12" rx="4" fill="{DARK}"/><rect x="150" y="226" width="100" height="12" rx="4" fill="{DARK}"/>'
        f'<path d="M162 74h76c0 48-30 56-30 76s30 28 30 76h-76c0-48 30-56 30-76s-30-28-30-76z" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        f'<path d="M176 100h48c-6 16-16 22-24 30c-8-8-18-14-24-30zM172 220c4-24 18-30 28-34c10 4 24 10 28 34z" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>')
    O["sitemap"] = (f'<path d="M200 98v34M130 132h140M130 132v30M200 132v30M270 132v30M200 196v26M175 222h50" stroke="{CREAM}" stroke-width="4" fill="none"/>'
        f'<rect x="172" y="70" width="56" height="34" rx="6" fill="{DARK}" stroke="{CREAM}" stroke-width="2"/>'
        + "".join(f'<rect x="{x - 24}" y="162" width="48" height="34" rx="6" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>' for x in (130, 200, 270))
        + f'<rect x="154" y="222" width="34" height="24" rx="5" fill="{ACC}" stroke="{DARK}" stroke-width="2"/><rect x="212" y="222" width="34" height="24" rx="5" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>')
    O["pdf"] = (f'<path d="M140 66h90l40 40v136h-130z" fill="{CREAM}" stroke="{MID}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M230 66v40h40" fill="{LIGHT}" stroke="{MID}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="124" y="122" width="74" height="34" rx="6" fill="{ACC}" stroke="{DARK}" stroke-width="2"/><text x="161" y="146" font-family="sans-serif" font-size="18" font-weight="700" fill="{DARK}" text-anchor="middle">PDF</text>'
        + field(158, 172, 90, LIGHT) + field(158, 196, 70, LIGHT))
    return O


# One neon per demo: the same colour as the demo's page accent and landing card.
ACCENT = {"basic": "#ff4d5e", "form": "#19f5a8", "simple": "#00e0ff", "multipage": "#b8ff1f", "otp": "#ff2e93",
          "dlink": "#ff8a00", "static-otp": "#a46bff", "header": "#b8ff1f", "cookie": "#ffd60a",
          "blocking": "#ffd60a", "slow": "#ff8a00", "sitemap": "#00e0ff", "pdf": "#ff2e93"}


def floor(w, h, y, edge="#86808f"):
    planks = "".join(f'<path d="M{x} {y + 8}v{h - y}" stroke="#35323d" stroke-width="2"/>' for x in range(37, w, 74))
    return (f'<rect y="{y}" width="{w}" height="{h - y}" fill="#1b1a20"/>{planks}'
            f'<rect y="{y}" width="{w}" height="6" fill="{edge}"/>')


for name in ACCENT:
    seed(name)
    W, w, h = Wall(), 400, 300
    wall = graffiti(W, w, h - 50, .5, calm=(200, 150, 125, 95))
    obj = objects(ACCENT[name])[name]
    body = (wall + floor(w, h, h - 56, ACCENT[name])
            + f'<ellipse cx="200" cy="{h - 58}" rx="110" ry="10" fill="{INK}" opacity=".35"/>' + obj)
    open(os.path.join(out, f"{name}.svg"), "w").write(svg(W, w, h, body))

FEATURED = ["Meet", "TajSets?", "DietCoke-404", "3L!!"]
SPOTLIGHT = ["404", "DietCoke", "~Coke", "Increment?", "Rating?", "AI", "Claude"]


def featured(bands):
    """Per 1000px band of wall: each featured word twice at mixed sizes, overlapping. The last, smallest
    round puts one of each in its own quarter of the band, on top, so every word reads in full in every band."""
    out = []
    for b in range(bands):
        y = lambda f: (b + f) / bands
        out += [(t, rng.uniform(.08, .92), y(rng.uniform(.1, .9)), k) for k in (.75,) for t in rng.sample(FEATURED, 4)]
        spots = [(.25, .27), (.75, .27), (.25, .75), (.75, .75)]
        out += [(t, x + rng.uniform(-.08, .08), y(fy + rng.uniform(-.06, .06)), .42) for t, (x, fy) in zip(rng.sample(FEATURED, 4), spots)]
        # The newer words get one clear spot each too, between the featured ones.
        gaps = [(.17, .5), (.5, .5), (.83, .5), (.12, .04), (.5, .04), (.88, .04), (.3, .96)]
        out += [(t, x + rng.uniform(-.04, .04), y(fy), .38) for t, (x, fy) in zip(rng.sample(SPOTLIGHT, len(SPOTLIGHT)), gaps)]
    return out


# Page background: one big wall, painted everywhere.
seed("wall")
# ponytail: tall enough for the home page (~4800px at 1440 wide); longer pages repeat it.
W, w, h = Wall(), 1600, 4800
open(os.path.join(out, "wall.svg"), "w").write(svg(W, w, h, graffiti(W, w, h, 1, feature=featured(h // 1000)), ' preserveAspectRatio="xMidYMid slice"'))

# Favicon: the header's WD sticker (.brand .mark in index.html): a pink blob with a white edge, cyan offset
# shadow, tilted -8deg. The blob is that CSS border-radius (46% 54% 42% 58% / 55% 45% 55% 45%) as four arcs.
def blob(x, y, s):
    a = lambda rx, ry, ex, ey: f"A{f1(rx * s)} {f1(ry * s)} 0 0 1 {f1(x + ex * s)} {f1(y + ey * s)}"
    return (f"M{f1(x + .46 * s)} {f1(y)}" + a(.54, .45, 1, .45) + a(.42, .55, .58, 1)
            + a(.58, .45, 0, .55) + a(.46, .55, .46, 0) + "Z")
mark = blob(2, 2, 57)
fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><g transform="rotate(-8 32 32)">'
       f'<path d="{mark}" fill="#00e0ff" transform="translate(3 3)"/>'
       f'<path d="{mark}" fill="#ff2e93" stroke="#fff" stroke-width="2.5"/>'
       f'<text x="34.5" y="42" font-family="Bangers, Impact, \'Arial Narrow\', sans-serif" font-size="34" '
       f'text-anchor="middle" fill="{INK}" transform="skewX(-6)">WD</text></g></svg>')
open(os.path.join(IMG, "favicon.svg"), "w").write(fav)

# Draw each SVG onto a canvas in headless Chrome and read the pixels back, then encode WebP.
# ponytail: a canvas, not --screenshot. Screenshots raster in tiles, and the blend modes leave seams at the tile edges.
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SIZES = {"wall": (1280, 3840)}
PAGE = """<canvas></canvas><script>
const img = new Image(), c = document.querySelector('canvas');
img.onload = () => { [c.width, c.height] = %s; c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); document.body.textContent = c.toDataURL(); };
img.src = URL.createObjectURL(new Blob([%s], { type: 'image/svg+xml' }));</script>"""
for f in sorted(os.listdir(out)):
    name, size = f[:-4], SIZES.get(f[:-4], (800, 600))
    page = os.path.join(out, name + ".html")
    open(page, "w").write(PAGE % (json.dumps(size), json.dumps(open(os.path.join(out, f)).read())))
    for attempt in range(3):  # headless Chrome on macOS now and then exits 2 mid-run; a retry renders fine
        r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={out}/profile", "--virtual-time-budget=20000",
                            "--dump-dom", "file://" + page], capture_output=True, text=True)
        if r.returncode == 0:
            break
    r.check_returncode()
    dom = r.stdout
    png = os.path.join(out, name + ".png")
    open(png, "wb").write(base64.b64decode(re.search(r"data:image/png;base64,([A-Za-z0-9+/=]+)", dom)[1]))
    subprocess.run(["cwebp", "-quiet", "-q", "45" if name == "wall" else "60", "-m", "6", png, "-o", os.path.join(IMG, name + ".webp")], check=True)
    print("img/" + name + ".webp")

# The cards' frosted glass, baked: the veiled wall, blurred, brightened and desaturated at quarter size. Cards paint it
# lined up with the page wall (js/frost.js), so nothing is blurred live while scrolling. Same look as
# backdrop-filter: blur(14px) brightness(1.25) saturate(.8), at a fraction of the cost.
FROST = """<canvas></canvas><script>
const img = new Image(), a = document.createElement('canvas'), b = document.querySelector('canvas');
img.onload = () => {
  [a.width, a.height] = [img.width, img.height];
  const x = a.getContext('2d'); x.drawImage(img, 0, 0); x.fillStyle = 'rgba(13, 12, 16, .35)'; x.fillRect(0, 0, a.width, a.height);
  [b.width, b.height] = [a.width / 4, a.height / 4];
  const y = b.getContext('2d'); y.filter = 'blur(3px) brightness(1.25) saturate(.8)';
  for (const dy of [-b.height, 0, b.height]) y.drawImage(a, 0, dy, b.width, b.height);  // tiles above and below: the seam blurs like the rest
  document.body.textContent = b.toDataURL();
};
img.src = 'data:image/png;base64,%s';</script>"""
page = os.path.join(out, "wall-frost.html")
open(page, "w").write(FROST % base64.b64encode(open(os.path.join(out, "wall.png"), "rb").read()).decode())
for attempt in range(3):
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={out}/profile", "--virtual-time-budget=20000",
                        "--dump-dom", "file://" + page], capture_output=True, text=True)
    if r.returncode == 0:
        break
r.check_returncode()
png = os.path.join(out, "wall-frost.png")
open(png, "wb").write(base64.b64decode(re.search(r"data:image/png;base64,([A-Za-z0-9+/=]+)", r.stdout)[1]))
subprocess.run(["cwebp", "-quiet", "-q", "70", "-m", "6", png, "-o", os.path.join(IMG, "wall-frost.webp")], check=True)
print("img/wall-frost.webp")
