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


def graffiti(W, w, h, s, calm=None, feature=(), tile=False):
    """A brick wall painted edge to edge, like a real hall of fame. s scales the pieces (1 = ~280px letters).
    tile: every piece is drawn again one height up and down, each right after itself, so the image repeats
    vertically without a seam (same stacking on both sides of the join)."""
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
    if tile:
        parts = [p + "".join(f'<g transform="translate(0 {dy})">{p}</g>' for dy in (-h, h)) for p in parts]
    return "".join(parts)


def svg(W, w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"{extra}>'
            f'<defs>{"".join(W.defs)}</defs>{body}</svg>')


def seed(name): rng.seed(zlib.crc32(name.encode()))


def field(x, y, w, fill=CREAM): return f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="4" fill="{fill}" stroke="{LIGHT}"/>'


BANG = "Impact, Arial Black, sans-serif"


def burst(cx, cy, r1, r2, n=12, fill="#ffd60a"):
    """A comic starburst: n spikes between radius r1 and r2."""
    pts = " ".join(f"{cx + (r1 if i % 2 else r2) * math.cos(math.pi * i / n):.1f},{cy + (r1 if i % 2 else r2) * math.sin(math.pi * i / n):.1f}" for i in range(2 * n))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'


def sparkle(x, y, r, fill=CREAM):
    return f'<path d="M{x} {y - r}Q{x} {y} {x + r} {y}Q{x} {y} {x} {y + r}Q{x} {y} {x - r} {y}Q{x} {y} {x} {y - r}z" fill="{fill}"/>'


def objects(ACC, HOLE=BRICK):
    O = {}
    O["basic"] = (f'<rect x="92" y="62" width="190" height="150" rx="12" fill="{CREAM}" stroke="{MID}" stroke-width="3"/>'
        f'<path d="M92 90h190" stroke="{MID}" stroke-width="3"/>'
        + "".join(f'<circle cx="{108 + i * 14}" cy="76" r="4.5" fill="{c}"/>' for i, c in enumerate(("#ff4d5e", "#ffd60a", "#19f5a8")))
        + field(110, 106, 150, LIGHT) + field(110, 128, 110, LIGHT)
        + f'<g transform="rotate(-5 230 170)"><rect x="166" y="122" width="132" height="96" rx="10" fill="{ACC}"/>'
        f'<rect x="158" y="114" width="132" height="96" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M184 150v-10a14 14 0 0 1 28 0v10" fill="none" stroke="{DARK}" stroke-width="5"/>'
        f'<rect x="176" y="148" width="44" height="36" rx="6" fill="{ACC}" stroke="{DARK}" stroke-width="3"/><circle cx="198" cy="163" r="4" fill="{DARK}"/><path d="M198 165v8" stroke="{DARK}" stroke-width="3"/>'
        f'<rect x="230" y="146" width="46" height="10" rx="3" fill="{LIGHT}"/><rect x="230" y="164" width="46" height="10" rx="3" fill="{LIGHT}"/><rect x="230" y="182" width="46" height="16" rx="4" fill="{DARK}"/></g>'
        + burst(300, 70, 22, 38) + f'<text x="300" y="80" font-family="Impact, Arial Black, sans-serif" font-size="26" fill="{DARK}" text-anchor="middle" transform="rotate(10 300 70)">401</text>'
        + sparkle(72, 120, 9) + sparkle(318, 200, 7, ACC))
    O["form"] = (f'<g transform="rotate(-5 190 155)"><rect x="118" y="66" width="140" height="172" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<rect x="158" y="54" width="60" height="22" rx="6" fill="{ACC}" stroke="{DARK}" stroke-width="3"/>'
        + field(138, 98, 100) + field(138, 126, 100) + field(138, 154, 100)
        + f'<path d="M144 105q7-7 14 0t14 0t14 0" stroke="{DARK}" stroke-width="2.5" fill="none"/>'
        f'<path d="M145 133h1m9 0h1m9 0h1m9 0h1m9 0h1" stroke="{DARK}" stroke-width="6" stroke-linecap="round"/>'
        f'<rect x="138" y="186" width="100" height="32" rx="6" fill="{DARK}"/><text x="188" y="209" font-family="{BANG}" font-size="18" letter-spacing="1" fill="{ACC}" text-anchor="middle">LOG IN</text></g>'
        f'<g transform="rotate(-35 296 140)"><rect x="284" y="66" width="24" height="104" fill="#ffd60a" stroke="{DARK}" stroke-width="3"/>'
        f'<rect x="284" y="56" width="24" height="16" rx="4" fill="#ff2e93" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M284 170l12 26 12-26z" fill="{CREAM}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/><path d="M292 188l4 8 4-8z" fill="{DARK}"/></g>'
        + burst(86, 72, 20, 34, fill=ACC) + f'<text x="86" y="82" font-family="{BANG}" font-size="22" fill="{DARK}" text-anchor="middle" transform="rotate(-10 86 72)">OK!</text>'
        + sparkle(330, 210, 9) + sparkle(84, 200, 7, ACC))
    O["simple"] = (f'<g transform="rotate(-18 200 170)"><circle cx="140" cy="170" r="40" fill="none" stroke="{CREAM}" stroke-width="16"/><circle cx="140" cy="170" r="40" fill="none" stroke="{DARK}" stroke-width="2"/>'
        f'<path d="M176 160h100v24h-18v22h-20v-22h-62z" fill="{CREAM}" stroke="{DARK}" stroke-width="2"/><circle cx="140" cy="170" r="10" fill="{ACC}"/></g>'
        f'<g transform="rotate(8 284 92)"><rect x="236" y="50" width="96" height="84" fill="#ffd60a" stroke="{DARK}" stroke-width="3"/><rect x="262" y="42" width="44" height="14" fill="{CREAM}" opacity=".75"/>'
        f'<text x="284" y="90" font-family="Marker Felt, Comic Sans MS, cursive" font-size="26" fill="{DARK}" text-anchor="middle">pa$$</text>'
        f'<text x="284" y="118" font-family="Marker Felt, Comic Sans MS, cursive" font-size="15" fill="{DARK}" text-anchor="middle">shh!</text></g>'
        + f'<path d="M96 96l-14-12M110 84l-6-18M82 116l-20-4" stroke="{ACC}" stroke-width="5" stroke-linecap="round"/>'
        + sparkle(214, 64, 10) + sparkle(336, 196, 8, ACC) + sparkle(72, 214, 6))
    O["multipage"] = ("".join(f'<g transform="rotate({r} {x} 170)"><rect x="{x - 42}" y="116" width="84" height="112" rx="8" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<text x="{x}" y="196" font-family="{BANG}" font-size="58" fill="{c}" stroke="{DARK}" stroke-width="2.5" text-anchor="middle">{n}</text></g>'
        for x, r, n, c in [(110, -9, 1, ACC), (200, -1, 2, ACC), (290, 8, 3, LIGHT)])
        + "".join(f'<path d="M{a} 104Q{(a + b) / 2} 50 {b} 104" stroke="{CREAM}" stroke-width="4" stroke-dasharray="8 7" fill="none"/>'
        f'<path d="M{b - 12} 92l12 12 4-16" stroke="{CREAM}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' for a, b in [(116, 194), (206, 284)])
        + sparkle(58, 120, 8) + sparkle(352, 214, 7, ACC))
    O["otp"] = (f'<g transform="rotate(-6 158 148)"><rect x="110" y="60" width="96" height="176" rx="18" fill="{DARK}" stroke="{LIGHT}" stroke-width="4"/><rect x="118" y="76" width="80" height="144" rx="8" fill="{CREAM}"/>'
        f'<path d="M146 118a12 12 0 0 1 24 0v12h-24z" fill="none" stroke="{DARK}" stroke-width="3"/><rect x="141" y="126" width="34" height="26" rx="4" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>'
        + "".join(f'<circle cx="{131 + i * 11}" cy="176" r="3.5" fill="{DARK}"/>' for i in range(6))
        + f'<rect x="128" y="194" width="60" height="18" rx="5" fill="{DARK}"/></g>'
        f'<path d="M92 104q-10 14 0 28M78 94q-16 24 0 48M226 196q10 14 0 28" stroke="{ACC}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'<path d="M236 118l-18 28 40-28z" fill="{ACC}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="216" y="56" width="152" height="64" rx="14" fill="{ACC}" stroke="{DARK}" stroke-width="3"/><path d="M238 117h24" stroke="{ACC}" stroke-width="5"/>'
        f'<text x="292" y="99" font-family="ui-monospace, Menlo, monospace" font-size="27" font-weight="700" fill="{DARK}" text-anchor="middle">123 456</text>'
        + sparkle(352, 170, 10) + sparkle(318, 214, 6, ACC))
    O["dlink"] = (f'<g transform="rotate(-4 180 170)"><rect x="90" y="112" width="180" height="120" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M92 116l88 66 88-66" fill="none" stroke="{DARK}" stroke-width="3"/></g>'
        f'<path d="M206 104l-10-18M222 100l2-22M190 112l-20-10" stroke="{CREAM}" stroke-width="4" stroke-linecap="round"/>'
        f'<g transform="translate(262 72) rotate(-35)" fill="none" stroke-width="10"><g stroke="{DARK}" stroke-width="14"><rect x="-38" y="-14" width="44" height="28" rx="14"/><rect x="0" y="-14" width="44" height="28" rx="14"/></g>'
        f'<g stroke="{ACC}"><rect x="-38" y="-14" width="44" height="28" rx="14"/><rect x="0" y="-14" width="44" height="28" rx="14"/></g></g>'
        + sparkle(70, 90, 9) + sparkle(338, 112, 7, ACC))
    O["static-otp"] = ("".join(f'<g transform="rotate({r} {79 + i * 42} 146)"><rect x="{62 + i * 42}" y="122" width="34" height="48" rx="6" fill="{CREAM}" stroke="{ACC if i == 3 else (DARK if i < 3 else LIGHT)}" stroke-width="{4 if i == 3 else 3}"/>'
        + (f'<text x="{79 + i * 42}" y="157" font-family="{BANG}" font-size="30" fill="{DARK}" text-anchor="middle">{i + 1}</text>' if i < 3 else "")
        + (f'<rect x="{70 + i * 42}" y="132" width="5" height="28" fill="{ACC}"/>' if i == 3 else "") + '</g>'
        for i, r in enumerate((-6, 4, -3, 5, -4, 3)))
        + "".join(f'<path d="M{x} 112q21-26 42 0" stroke="{CREAM}" stroke-width="3" stroke-dasharray="6 5" fill="none"/><path d="M{x + 34} 104l8 8 2-11" stroke="{CREAM}" stroke-width="3" fill="none" stroke-linecap="round"/>' for x in (79, 121, 163))
        + f'<rect x="150" y="196" width="100" height="10" rx="5" fill="{CREAM}"/>'
        + sparkle(64, 84, 8) + sparkle(346, 200, 7, ACC))
    O["header"] = (f'<path d="M170 20L188 104M230 20L212 104" stroke="{ACC}" stroke-width="9" stroke-linecap="round"/>'
        f'<g transform="rotate(7 200 170)"><rect x="186" y="96" width="28" height="18" rx="4" fill="{LIGHT}" stroke="{DARK}" stroke-width="3"/>'
        f'<rect x="140" y="108" width="120" height="132" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M140 146v-28a10 10 0 0 1 10-10h100a10 10 0 0 1 10 10v28z" fill="{ACC}" stroke="{DARK}" stroke-width="3"/>'
        f'<text x="200" y="136" font-family="Impact, Arial Black, sans-serif" font-size="15" letter-spacing="1" fill="{DARK}" text-anchor="middle">ALL ACCESS</text>'
        f'<text x="200" y="192" font-family="Impact, Arial Black, sans-serif" font-size="44" fill="{DARK}" text-anchor="middle">VIP</text>'
        + "".join(f'<rect x="{154 + i * 7}" y="204" width="{2 + i % 3}" height="22" fill="{DARK}"/>' for i in range(14)) + '</g>'
        + sparkle(112, 120, 11) + sparkle(292, 150, 9, ACC) + sparkle(282, 98, 6) + sparkle(120, 204, 6, ACC))
    O["cookie"] = (f'<ellipse cx="190" cy="214" rx="120" ry="22" fill="{CREAM}" stroke="{LIGHT}" stroke-width="3"/>'
        f'<circle cx="190" cy="150" r="66" fill="#f2a33a" stroke="{DARK}" stroke-width="3"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#5a3214"/>' for x, y, r in [(162, 124, 8), (196, 112, 6), (172, 166, 7), (204, 150, 9), (222, 186, 6), (150, 150, 5), (186, 196, 5)])
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>' for x, y, r in [(250, 104, 22), (262, 134, 18), (238, 82, 15)])
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f2a33a" stroke="{DARK}" stroke-width="1.5"/>' for x, y, r in [(286, 168, 5), (298, 190, 3.5), (272, 196, 4), (304, 158, 2.5)])
        + f'<path d="M288 86l18-10M294 108l22 0M284 64l12-16" stroke="{ACC}" stroke-width="5" stroke-linecap="round"/>'
        + f'<text x="318" y="70" font-family="Impact, Arial Black, sans-serif" font-size="34" fill="{ACC}" stroke="{DARK}" stroke-width="1.5" text-anchor="middle" transform="rotate(12 318 70)">NOM!</text>'
        + sparkle(96, 96, 9) + sparkle(110, 60, 5, ACC))
    oct_pts = " ".join(f"{200 + 30 * math.cos(math.pi / 8 + i * math.pi / 4):.1f},{138 + 30 * math.sin(math.pi / 8 + i * math.pi / 4):.1f}" for i in range(8))
    O["blocking"] = (f'<rect x="80" y="62" width="220" height="170" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        + field(100, 84, 140, LIGHT) + field(100, 106, 180, LIGHT) + field(100, 128, 160, LIGHT) + field(100, 150, 120, LIGHT)
        + f'<rect x="80" y="62" width="220" height="170" rx="10" fill="{DARK}" opacity=".6"/>'
        f'<g transform="rotate(-4 200 150)"><rect x="132" y="92" width="136" height="118" rx="10" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>'
        f'<polygon points="{oct_pts}" fill="#ff4d5e" stroke="{DARK}" stroke-width="3"/>'
        f'<text x="200" y="145" font-family="{BANG}" font-size="17" fill="#fff" text-anchor="middle">STOP</text>'
        f'<rect x="172" y="178" width="56" height="22" rx="5" fill="{ACC}" stroke="{DARK}" stroke-width="2"/><text x="200" y="195" font-family="{BANG}" font-size="14" fill="{DARK}" text-anchor="middle">OK</text></g>'
        + burst(312, 62, 26, 46) + f'<text x="312" y="69" font-family="{BANG}" font-size="18" fill="{DARK}" text-anchor="middle" transform="rotate(10 312 62)">WAIT!</text>'
        + sparkle(56, 110, 8) + sparkle(334, 200, 7, ACC))
    O["slow"] = (f'<g transform="translate(18 100) scale(.6)"><rect x="150" y="62" width="100" height="12" rx="4" fill="{ACC}" stroke="{DARK}" stroke-width="3"/><rect x="150" y="226" width="100" height="12" rx="4" fill="{ACC}" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M162 74h76c0 48-30 56-30 76s30 28 30 76h-76c0-48 30-56 30-76s-30-28-30-76z" fill="{CREAM}" stroke="{DARK}" stroke-width="4"/>'
        f'<path d="M176 100h48c-6 16-16 22-24 30c-8-8-18-14-24-30zM172 220c4-24 18-30 28-34c10 4 24 10 28 34z" fill="{ACC}" stroke="{DARK}" stroke-width="3"/></g>'
        f'<path d="M322 212L316 172M334 212L342 174" stroke="#c6f28b" stroke-width="5" stroke-linecap="round"/>'
        f'<rect x="196" y="208" width="152" height="26" rx="13" fill="#c6f28b" stroke="{DARK}" stroke-width="3"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{CREAM}" stroke="{DARK}" stroke-width="2.5"/><circle cx="{x + 2}" cy="{y}" r="2.5" fill="{DARK}"/>' for x, y in [(316, 170), (342, 172)])
        + f'<circle cx="256" cy="176" r="42" fill="{ACC}" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M256 176m-6 0a6 6 0 1 1 12 0a12 12 0 1 1 -24 0a20 20 0 1 1 40 0a28 28 0 1 1 -56 0" stroke="{DARK}" stroke-width="3" fill="none"/>'
        + "".join(f'<text x="{x}" y="{y}" font-family="{BANG}" font-size="{f}" fill="{CREAM}" transform="rotate(-12 {x} {y})">z</text>' for x, y, f in [(300, 118, 18), (318, 92, 24), (340, 62, 32)])
        + sparkle(70, 72, 8) + sparkle(186, 96, 6, ACC))
    O["viewport"] = (f'<rect x="70" y="70" width="200" height="132" rx="8" fill="{CREAM}" stroke="{DARK}" stroke-width="4"/>'
        f'<rect x="84" y="84" width="172" height="104" fill="{LIGHT}" stroke="{DARK}" stroke-width="2"/>'
        f'<path d="M150 202v22M120 228h100" stroke="{DARK}" stroke-width="5" stroke-linecap="round"/>'
        f'<rect x="250" y="112" width="70" height="124" rx="12" fill="{CREAM}" stroke="{DARK}" stroke-width="4"/>'
        f'<rect x="259" y="128" width="52" height="88" fill="{ACC}" stroke="{DARK}" stroke-width="2"/>'
        f'<circle cx="285" cy="226" r="4" fill="{DARK}"/>'
        f'<path d="M98 136h144M106 128l-8 8l8 8M234 128l8 8l-8 8" stroke="{ACC}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        f'<path d="M285 140v64M277 148l8-8l8 8M277 196l8 8l8-8" stroke="{DARK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        + sparkle(60, 64, 8) + sparkle(338, 96, 7, ACC) + sparkle(96, 230, 6))
    O["sitemap"] = (f'<g transform="rotate(-3 200 150)"><rect x="84" y="72" width="232" height="156" fill="#f3e3b8" stroke="{DARK}" stroke-width="3"/>'
        f'<rect x="70" y="62" width="26" height="176" rx="13" fill="#e2c98a" stroke="{DARK}" stroke-width="3"/><rect x="304" y="62" width="26" height="176" rx="13" fill="#e2c98a" stroke="{DARK}" stroke-width="3"/>'
        f'<path d="M116 204C150 120 196 226 236 150S272 104 282 112" stroke="{ACC}" stroke-width="5" stroke-dasharray="10 8" stroke-linecap="round" fill="none"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{CREAM}" stroke="{DARK}" stroke-width="3"/>' for x, y in [(116, 204), (176, 170), (236, 150)])
        + f'<path d="M278 90l22 22M300 90l-22 22" stroke="#ff4d5e" stroke-width="7" stroke-linecap="round"/>'
        + sparkle(130, 106, 14, DARK) + '</g>'
        + sparkle(52, 90, 8) + sparkle(352, 206, 7, ACC) + sparkle(350, 70, 6))
    O["pdf"] = (f'<g transform="rotate(4 205 150)"><path d="M140 64h90l40 40v136h-130z" fill="{CREAM}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M230 64v40h40" fill="{LIGHT}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="124" y="114" width="74" height="34" rx="6" fill="{ACC}" stroke="{DARK}" stroke-width="2"/><text x="161" y="138" font-family="sans-serif" font-size="18" font-weight="700" fill="{DARK}" text-anchor="middle">PDF</text>'
        + field(158, 162, 90, LIGHT) + field(158, 214, 70, LIGHT) + '</g>'
        f'<g transform="rotate(-12 206 196)"><rect x="142" y="180" width="128" height="34" rx="4" fill="{CREAM}" fill-opacity=".6" stroke="#ff4d5e" stroke-width="4"/>'
        f'<text x="206" y="205" font-family="{BANG}" font-size="20" letter-spacing="1" fill="#ff4d5e" text-anchor="middle">TOP SECRET</text></g>'
        f'<circle cx="306" cy="84" r="28" fill="#ffd60a" stroke="{DARK}" stroke-width="3"/><path d="M296 82v-8a10 10 0 0 1 20 0v8" fill="none" stroke="{DARK}" stroke-width="4"/>'
        f'<rect x="291" y="80" width="30" height="22" rx="4" fill="{ACC}" stroke="{DARK}" stroke-width="3"/>'
        + sparkle(82, 96, 9) + sparkle(340, 196, 7, ACC) + sparkle(96, 210, 6))
    return O


# One neon per demo: the same colour as the demo's page accent and landing card.
ACCENT = {"basic": "#ff4d5e", "form": "#19f5a8", "simple": "#00e0ff", "multipage": "#b8ff1f", "otp": "#ff2e93",
          "dlink": "#ff8a00", "static-otp": "#a46bff", "header": "#b8ff1f", "cookie": "#ffd60a",
          "blocking": "#ffd60a", "slow": "#ff8a00", "sitemap": "#00e0ff", "pdf": "#ff2e93",
          "viewport": "#a46bff"}


def floor(w, h, y, edge="#86808f"):
    planks = "".join(f'<path d="M{x} {y + 8}v{h - y}" stroke="#35323d" stroke-width="2"/>' for x in range(37, w, 74))
    return (f'<rect y="{y}" width="{w}" height="{h - y}" fill="#1b1a20"/>{planks}'
            f'<rect y="{y}" width="{w}" height="6" fill="{edge}"/>')


for name in ACCENT:
    seed(name)
    W, w, h = Wall(), 400, 300
    wall = f'<rect width="{w}" height="{h}" fill="{INK}"/>'  # plain black behind the object; the page keeps the wall
    obj = objects(ACCENT[name])[name]
    body = (wall + floor(w, h, h - 56, ACCENT[name])
            + obj)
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
# Longer pages repeat it, so it tiles without a seam (graffiti tile=True), and h is a whole number of brick courses (36px).
W, w, h = Wall(), 1600, 4680
open(os.path.join(out, "wall.svg"), "w").write(svg(W, w, h, graffiti(W, w, h, 1, feature=featured(h // 1000), tile=True), ' preserveAspectRatio="xMidYMid slice"'))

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
SIZES = {"wall": (1280, 3744)}  # 1600x4680 at 0.8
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
