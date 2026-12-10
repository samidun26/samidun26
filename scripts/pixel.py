"""Pixel-art primitives for the profile SVGs: palette, sprites, a bitmap font,
and a small helper that turns timelines into CSS keyframes.

Standard library only. Every sprite is a list of strings; each character is a
palette key and '.' is transparent. Sprites are drawn with their feet at y=0.
"""

PAL = {
    "K": "#1b1626",  # outline
    "H": "#5a3424", "h": "#83502f",  # hair
    "S": "#f5c9a0", "s": "#dd9f78",  # skin
    "W": "#ffffff",
    "R": "#de4a3f", "r": "#a8322e",  # scarf
    "B": "#3d72dc", "b": "#2a50a0",  # tunic
    "L": "#7b4b26", "Y": "#f4c542",  # belt, gold
    "P": "#3a3552",  # trousers
    "I": "#2f8fb0", "g": "#4a4f5c", "p": "#f49a9a",  # iris, gauntlet, blush
    "O": "#6b4428", "o": "#4a2d18",  # boots / wood
    "M": "#b9c6d8", "G": "#c99a2e",  # blade, hilt
    "V": "#8f5bd6", "v": "#c09cf5", "U": "#6a3fb0",  # slime
    "C": "#6fe3ff", "c": "#d4f8ff", "d": "#2f9fd0",  # crystal
    "F": "#ff8a1f", "f": "#ffd23f", "E": "#e2412b",  # fire
    "N": "#8a5a2b", "n": "#5e3b1a",  # chest wood
    "X": "#2a1a0e",  # chest interior
}

# ---------------------------------------------------------------- hero ---

_HEAD = [
    "......KKKKK.....",
    "....KKHHhHHK....",
    "...KHHHhhHHHK...",
    "..KHHHHHHHHHHK..",
    ".KHHHHHHHSSSSK..",
    "..KHHHHHSSKKSK..",
    ".KHHHHHSSSWISK..",
    "..KHHHHSSSSSSK..",
    "...KKHHSSSsSK...",
]
_BODY = [
    "....KKrRRRRRK...",
    "..KrrRRRRRRRK...",
    ".KrrKBBBBBBBBK..",
    ".KrK.KBBBBBSSK..",
    "..K..KLLLYLLK...",
    ".....KbBBBBbK...",
]
_LEGS_IDLE = [
    ".....KPPPPPK....",
    ".....KPPKPPK....",
    ".....KPPKPPK....",
    ".....KOOKOOOK...",
    ".....KKKKKKKK...",
]
_LEGS_STRIDE = [
    ".....KPPPPPK....",
    "....KPPKKPPPK...",
    "...KPPK...KPPK..",
    "..KOOOK...KOOOK.",
    "..KKKKK...KKKKK.",
]
_LEGS_PASS = [
    ".....KPPPPPK....",
    "......KPPPPK....",
    "......KPPPPK....",
    "......KOOOOOK...",
    "......KKKKKKK...",
]
_LEGS_SIT = [
    ".....KPPPPPPPPK.",
    ".....KKKKKKKOOOK",
    "............KKKK",
]


def _pad(rows, width):
    return [r.ljust(width, ".") for r in rows]


def _set(rows, pts):
    g = [list(r) for r in rows]
    for (x, y), c in pts.items():
        g[y][x] = c
    return ["".join(r) for r in g]


HERO_IDLE = _HEAD + _BODY + _LEGS_IDLE
HERO_STRIDE = _HEAD + _BODY + _LEGS_STRIDE
HERO_PASS = _HEAD + _BODY + _LEGS_PASS

# Lunge with the sword out in front.
HERO_ATTACK = _pad(_HEAD, 28) + [
    "....KKrRRRRRK...............",
    "..KrrRRRRRRRK..GKKKKKKKKKKK.",
    ".KrrKBBBBBBBBSSGWWWWWWWWWWWK",
    ".KrK.KBBBBBBBSSGMMMMMMMMMMMK",
    "..K..KLLLYLLK..GKKKKKKKKKKK.",
    ".....KbBBBBbK...............",
] + _pad(_LEGS_STRIDE, 28)


def _victory(p=6):
    """Sword raised overhead. p is how many rows of blade stick up above the head."""
    base = [("." * 18)] * p + _pad(HERO_IDLE, 18)
    pts = {(14, 0): "K", (15, 0): "K"}
    for y in range(1, p + 2):
        pts.update({(13, y): "K", (14, y): "W", (15, y): "M", (16, y): "K"})
    for x in range(12, 18):
        pts[(x, p + 2)] = "G"
    for y in (p + 3, p + 4):
        pts.update({(13, y): "K", (14, y): "S", (15, y): "S", (16, y): "K"})
    for y in range(p + 5, p + 11):
        pts.update({(14, y): "B", (15, y): "b", (16, y): "K"})
    # the hand that was held out front is now up on the hilt
    pts.update({(11, p + 12): "B", (12, p + 12): "B"})
    # happy closed eyes
    pts.update({(10, p + 5): "S", (11, p + 5): "K", (10, p + 6): "K", (11, p + 6): "S", (12, p + 6): "K"})
    return _set(base, pts)


HERO_VICTORY = _victory()
HERO_SIT = _HEAD + _BODY + _LEGS_SIT
HERO_SIT_SLEEP = _set(HERO_SIT, {(10, 5): "S", (11, 5): "S", (11, 6): "K", (10, 6): "K", (12, 6): "K"})

PORTRAIT = [
    ".....KKKKKK.....",
    "...KKHHHhHHKK...",
    "..KHHHhhHHHHHK..",
    ".KHHhHHHHHHHHHK.",
    ".KHHHHHHHHHHHHK.",
    "KHHHHSHHHHHSHHHK",
    "KHHHSSSHHHSSSHHK",
    "KHHKKKSSSSKKKHHK",
    ".KSKWISSSSKWISK.",
    ".KSKIISSSSKIISK.",
    ".KpSSSSSSSSSSpK.",
    "..KSSSSssSSSSK..",
    "...KSSSSSSSSK...",
    "....KKSSSSKK....",
    "..KKrRRRRRRrKK..",
    ".KrRRRRRRRRRRrK.",
]
PORTRAIT_BLINK = _set(PORTRAIT, {(x, y): ("K" if y == 9 else "S")
                                  for x in (3, 4, 5, 10, 11, 12) for y in (7, 8, 9)})

# ------------------------------------------------------------- others ---

SLIME = [
    "....KKKK....",
    "..KKvvVVKK..",
    ".KvvVVVVVVK.",
    ".KvWVVVVVVK.",
    "KVVVVVVVVVVK",
    "KVVVKVVVKVVK",
    "KVVVKVVVKVVK",
    "KVVVVVVVVVVK",
    "KUUVVVVVVUUK",
    ".KKKKKKKKKK.",
]
SLIME_SQUISH = [
    "....KKKKKK....",
    "..KKvvVVVVKK..",
    ".KvWVVVVVVVVK.",
    "KVVVVKVVVKVVVK",
    "KVVVVKVVVKVVVK",
    "KVVVVVVVVVVVVK",
    "KUUVVVVVVVVUUK",
    ".KKKKKKKKKKKK.",
]

CHEST_SHUT = [
    ".KKKKKKKKKKKK.",
    "KNNNNNNNNNNNNK",
    "KNnNNNNNNNNnNK",
    "KYYYYYKKYYYYYK",
    "KKKKKKYYKKKKKK",
    "KNNNNNKYKNNNNK",
    "KNnNNNNNNNNnNK",
    "KNNNNNNNNNNNNK",
    "KYYYYYYYYYYYYK",
    "KKKKKKKKKKKKKK",
]
CHEST_OPEN = [
    ".KKKKKKKKKKKK.",
    "KnnnnnnnnnnnnK",
    "KnNNNNNNNNNNnK",
    "KYYYYYYYYYYYYK",
    "KKKKKKKKKKKKKK",
    "KXXXXXXXXXXXXK",
    "KXfXXXXXXXXfXK",
    "KKKKKKYYKKKKKK",
    "KNNNNNKYKNNNNK",
    "KNnNNNNNNNNnNK",
    "KNNNNNNNNNNNNK",
    "KYYYYYYYYYYYYK",
    "KKKKKKKKKKKKKK",
]

CRYSTAL = [
    "...KK...",
    "..KcCK..",
    ".KcCCCK.",
    ".KcCCCK.",
    "KcCCCCdK",
    "KcCCCCdK",
    "KCCCCCdK",
    ".KCCCdK.",
    ".KCCCdK.",
    "..KCdK..",
    "..KCdK..",
    "...KK...",
]

FLAME_A = [
    "...f....",
    "...ff...",
    "..fFf.f.",
    "..fFFff.",
    ".fFEFFf.",
    ".fFEEFf.",
    "fFEEEEFf",
    ".FEEEEF.",
]
FLAME_B = [
    "....f...",
    "..f.ff..",
    "..ffFf..",
    ".fFFFf..",
    ".fFEFFf.",
    "fFFEEFf.",
    "fFEEEEFf",
    ".FEEEEF.",
]
LOGS = [
    "KK......KK",
    "KNKK..KKNK",
    ".KnNKKNnK.",
    "..KKnnKK..",
    ".KNnKKnNK.",
    "KNKK..KKNK",
]

CURSOR = [
    "KKKKK.....",
    "KWWWWKKKK.",
    "KWWWWWWWWK",
    "KWWWKKKKK.",
    "KWWWWK....",
    "KWWWWK....",
    ".KKKKK....",
]

BUBBLE_ALERT = [
    ".KKKKKKK.",
    "KWWWWWWWK",
    "KWWWEWWWK",
    "KWWWEWWWK",
    "KWWWEWWWK",
    "KWWWWWWWK",
    "KWWWEWWWK",
    "KWWWWWWWK",
    ".KKKKKKK.",
    "...KWK...",
    "....K....",
]


def pixels(rows, px, ox=0.0, oy=0.0, pal=None, anchor_bottom=True, extra=""):
    """Render a sprite as one <path> per colour, merging horizontal runs.

    With anchor_bottom the sprite's last row sits on y=oy (feet on the ground).
    """
    pal = pal or PAL
    h = len(rows)
    top = oy - h * px if anchor_bottom else oy
    by = {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            if c == ".":
                x += 1
                continue
            x2 = x
            while x2 < len(row) and row[x2] == c:
                x2 += 1
            w = (x2 - x) * px
            by.setdefault(c, []).append(
                f"M{_n(ox + x * px)} {_n(top + y * px)}h{_n(w)}v{_n(px)}h{_n(-w)}z")
            x = x2
    return "".join(f'<path fill="{pal[c]}" d="{"".join(d)}"{extra}/>' for c, d in by.items())


def _n(v):
    v = round(v, 2)
    return str(int(v)) if v == int(v) else str(v)


# -------------------------------------------------------- bitmap font ---
# 7 rows to the baseline, 2 more for descenders. Glyphs are variable width.

_F = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", ".####"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##", ".#..", ".#..", "###.", ".#..", ".#..", ".#.."],
    "g": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "j": ["..#", "...", "..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"],
    "l": ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#..", ".#..", "###.", ".#..", ".#..", ".#..", "..##"],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": ["..", "..", "..", "..", "..", ".#", ".#", "#."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    ":": [".", ".", "#", ".", ".", ".", "#"],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    "-": ["....", "....", "....", "####", "....", "....", "...."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "(": [".#", "#.", "#.", "#.", "#.", "#.", ".#"],
    ")": ["#.", ".#", ".#", ".#", ".#", ".#", "#."],
    "~": [".....", ".....", ".#...", "#.#.#", "...#.", ".....", "....."],
    "*": ["..#..", "..#..", ".###.", "#####", ".###.", ".#.#.", "#...#"],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
}


def text_width(s, scale):
    return sum((len(_F[ch][0]) + 1) * scale for ch in s) - scale


def text(s, scale, x, y, fill, shadow=None, glyph_offsets=False):
    """Draw pixel text with its cap top at y. Returns (svg, width[, offsets])."""
    runs = []
    cx = x
    offs = []
    for ch in s:
        g = _F[ch]
        offs.append(cx)
        for gy, row in enumerate(g):
            gx = 0
            while gx < len(row):
                if row[gx] != "#":
                    gx += 1
                    continue
                gx2 = gx
                while gx2 < len(row) and row[gx2] == "#":
                    gx2 += 1
                w = (gx2 - gx) * scale
                runs.append(f"M{_n(cx + gx * scale)} {_n(y + gy * scale)}h{_n(w)}v{_n(scale)}h{_n(-w)}z")
                gx = gx2
        cx += (len(g[0]) + 1) * scale
    width = cx - x - scale
    offs.append(cx)
    d = "".join(runs)
    svg = ""
    if shadow:
        svg += f'<path fill="{shadow}" transform="translate({_n(scale)} {_n(scale)})" d="{d}"/>'
    svg += f'<path fill="{fill}" d="{d}"/>'
    if glyph_offsets:
        return svg, width, offs
    return svg, width


def outlined_text(s, scale, x, y, fill, outline="#1b1626"):
    svg, w = text(s, scale, x, y, fill)
    d = svg.split(' d="')[1].split('"')[0]
    out = "".join(
        f'<path fill="{outline}" transform="translate({_n(dx * scale)} {_n(dy * scale)})" d="{d}"/>'
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)))
    return out + svg, w


# ------------------------------------------------------------ windows ---

def stepped(x, y, w, h, s):
    """A rectangle with two-step pixel corners, as a path."""
    return (f"M{_n(x + 2 * s)} {_n(y)}H{_n(x + w - 2 * s)}v{_n(s)}h{_n(s)}v{_n(s)}h{_n(s)}"
            f"V{_n(y + h - 2 * s)}h{_n(-s)}v{_n(s)}h{_n(-s)}v{_n(s)}H{_n(x + 2 * s)}v{_n(-s)}"
            f"h{_n(-s)}v{_n(-s)}h{_n(-s)}V{_n(y + 2 * s)}h{_n(s)}v{_n(-s)}h{_n(s)}z")


WINDOW_DEFS = (
    '<linearGradient id="win" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#3a52c4"/><stop offset=".55" stop-color="#1f2a8c"/>'
    '<stop offset="1" stop-color="#121860"/></linearGradient>')


def window(x, y, w, h, s=4):
    """A retro RPG message window: dark rim, white frame, blue gradient."""
    return (f'<path fill="#0b0d26" d="{stepped(x, y, w, h, s)}"/>'
            f'<path fill="#e9edff" d="{stepped(x + s, y + s, w - 2 * s, h - 2 * s, s)}"/>'
            f'<path fill="#0b0d26" d="{stepped(x + 2 * s, y + 2 * s, w - 4 * s, h - 4 * s, s)}"/>'
            f'<path fill="url(#win)" d="{stepped(x + 3 * s, y + 3 * s, w - 6 * s, h - 6 * s, s)}"/>')


# ---------------------------------------------------------- animation ---

class Timeline:
    """Collects CSS keyframes for one looping scene of length T seconds."""

    def __init__(self, T, prefix):
        self.T = T
        self.prefix = prefix
        self.rules = []
        self.n = 0

    def _name(self):
        self.n += 1
        return f"{self.prefix}{self.n}"

    def _pct(self, t):
        return f"{max(0.0, min(100.0, t / self.T * 100)):.3f}".rstrip("0").rstrip(".") + "%"

    def steps(self, points, prop="opacity", fmt="{}"):
        """Discrete: each value holds until the next point. points: [(t, v)]."""
        name = self._name()
        pts = sorted(points)
        if pts[0][0] > 0:
            pts.insert(0, (0, pts[-1][1]))
        frames = "".join(f"{self._pct(t)}{{{prop}:{fmt.format(v)}}}" for t, v in pts)
        frames += f"100%{{{prop}:{fmt.format(pts[-1][1])}}}"
        self.rules.append(f"@keyframes {name}{{{frames}}}"
                          f".{name}{{animation:{name} {self.T}s step-end infinite}}")
        return name

    def show(self, intervals):
        """Opacity 1 inside the given (start, end) intervals, 0 elsewhere."""
        pts = {0: 0}
        for a, b in intervals:
            pts[a] = 1
            pts.setdefault(b, 0)
        for a, b in intervals:
            if b in pts and not any(x[0] == b for x in intervals):
                pts[b] = 0
        return self.steps(sorted(pts.items()))

    def smooth(self, points, prop="transform", fmt="{}", easing="linear"):
        """Interpolated keyframes. points: [(t, value)] with value formatted by fmt."""
        name = self._name()
        pts = sorted(points)
        if pts[0][0] > 0:
            pts.insert(0, (0, pts[0][1]))
        if pts[-1][0] < self.T:
            pts.append((self.T, pts[-1][1]))
        frames = "".join(f"{self._pct(t)}{{{prop}:{fmt.format(*v) if isinstance(v, tuple) else fmt.format(v)}}}"
                         for t, v in pts)
        self.rules.append(f"@keyframes {name}{{{frames}}}"
                          f".{name}{{animation:{name} {self.T}s {easing} infinite}}")
        return name

    def css(self, extra=""):
        return ("<style>" + "".join(self.rules) + extra +
                "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def walk_intervals(segments, step=0.15):
    """Split walking segments into alternating stride/pass frame intervals."""
    stride, passing = [], []
    for a, b in segments:
        t, i = a, 0
        while t < b - 1e-9:
            e = min(b, t + step)
            (stride if i % 2 == 0 else passing).append((round(t, 3), round(e, 3)))
            t, i = e, i + 1
    return stride, passing


def svg_doc(w, h, body, title, desc, defs="", style=""):
    from html import escape
    title, desc = escape(title), escape(desc)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d" shape-rendering="crispEdges">'
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'<defs>{defs}</defs>{style}{body}</svg>\n')


# ------------------------------------------------------------ the party ---
# Each character shares the sprite keys above and swaps colours with its own
# palette, so the same body template can be a tunic, a robe or a jacket.

MAGE_PAL = dict(PAL, H="#ff6fae", h="#ffb3d4", R="#f4f2ff", r="#c9c6e8",
                B="#7a5ad8", b="#5b3fb5", I="#7a3fd0", O="#4a2d6b", N="#8a5a2b")
BRAWL_PAL = dict(PAL, H="#3fbf7f", h="#86e3b0", R="#3a3a48", r="#26262f",
                 B="#f08a24", b="#c0651a", P="#2d2f45", I="#c0651a", L="#3a3a48")
BOSS_PAL = dict(PAL, R="#e2412b")

_HEAD_MAGE = [
    "......KKKKK.....",
    "....KKHHhHHK....",
    "...KHHHhhHHHK...",
    ".WWHHHHHHHHHHK..",
    "KWWKHHHHHSSSSK..",
    "KHHKHHHHSSKKSK..",
    "KHHKHHHSSSWISK..",
    "KHHKKHHSSpSSSK..",
    "KHHK.KKSSsSSK...",
]
_BODY_MAGE = [
    "KHHK.KRRRRRRK...",
    "KHHK.KRRRRRRK...",
    ".KHKKBBBBBBBBK..",
    "..K.KBBBBBBSSK..",
    "....KBBBYBBBK...",
    "....KbBBBBBbK...",
]
_LEGS_MAGE = [
    "...KBBBBBBBBK...",
    "...KbBBBBBBbK...",
    "...KKKKKKKKKK...",
    ".....KOK.KOK....",
    ".....KKK.KKK....",
]
_LEGS_MAGE_STRIDE = [
    "...KBBBBBBBBK...",
    "..KbBBBBBBBBbK..",
    "..KKKKKKKKKKKK..",
    "...KOK....KOK...",
    "...KKK....KKK...",
]


def _staff(rows, top, hand=12):
    """A wooden staff held out in front, with a gold star on top."""
    rows = _pad(rows, 18)
    pts = {(15, top): "Y", (14, top + 1): "Y", (15, top + 1): "W", (16, top + 1): "Y",
           (15, top + 2): "Y", (13, hand): "S", (14, hand): "S"}
    for y in range(top + 3, min(len(rows), top + 17)):
        pts[(15, y)] = "N"
    return _set(rows, pts)


MAGE_IDLE = _staff(_HEAD_MAGE + _BODY_MAGE + _LEGS_MAGE, 3)
MAGE_STRIDE = _staff(_HEAD_MAGE + _BODY_MAGE + _LEGS_MAGE_STRIDE, 3)
MAGE_PASS = _staff(_HEAD_MAGE + _BODY_MAGE + _LEGS_MAGE, 4)
MAGE_CAST = _staff(["." * 16] * 4 + _HEAD_MAGE + _BODY_MAGE + _LEGS_MAGE, 0, hand=16)
MAGE_VICTORY = _set(MAGE_CAST, {(10, 9): "S", (11, 9): "K", (10, 10): "K", (11, 10): "S",
                                (12, 10): "K"})
MAGE_SIT = _staff(_HEAD_MAGE + _BODY_MAGE + [
    "...KBBBBBBBBBK..",
    "...KKKKKKKKKOOK.",
    ".............KK.",
], 1)

_HEAD_BRAWL = [
    "...K..K.K.......",
    "..KHK.KHKK......",
    "..KHHKHHHHKK....",
    ".KHHHHHHHHHHK...",
    "WWKWWWWWWWWWWK..",
    ".WKHHHHHSSKKSK..",
    "..KHHHHSSSWISK..",
    "..KHHHHSSSSSSK..",
    "...KKHHSSsSSK...",
]
_BODY_BRAWL = [
    "....KKrRRRRRK...",
    "..KrrRRRRRRRK...",
    ".KrrKBBBBBBBBK..",
    ".KrK.KBBBBBggK..",
    "..K..KLLLLLLK...",
    ".....KbBBBBbK...",
]
BRAWL_IDLE = _HEAD_BRAWL + _BODY_BRAWL + _LEGS_IDLE
BRAWL_STRIDE = _HEAD_BRAWL + _BODY_BRAWL + _LEGS_STRIDE
BRAWL_PASS = _HEAD_BRAWL + _BODY_BRAWL + _LEGS_PASS
BRAWL_PUNCH = _pad(_HEAD_BRAWL, 20) + [
    "....KKrRRRRRK.......",
    "..KrrRRRRRRRK...KKK.",
    ".KrrKBBBBBBBBBBKgggK",
    ".KrK.KBBBBBBBBBKgggK",
    "..K..KLLLLLLK...KKK.",
    ".....KbBBBBbK.......",
] + _pad(_LEGS_STRIDE, 20)


def _brawl_victory():
    """A fist pump beside the head."""
    base = _pad(BRAWL_IDLE, 19)
    pts = {}
    for x in (14, 15, 16, 17):
        pts[(x, 2)] = "K"
        pts[(x, 6)] = "K"
    for y in (3, 4, 5):
        pts.update({(13, y): "K", (14, y): "g", (15, y): "g", (16, y): "g", (17, y): "g", (18, y): "K"})
    pts[(15, 3)] = "W"
    for y in range(7, 11):
        pts.update({(14, y): "B", (15, y): "b", (16, y): "K"})
    pts.update({(11, 12): "B", (12, 12): "B"})
    pts.update({(10, 5): "S", (11, 5): "K", (10, 6): "K", (11, 6): "S", (12, 6): "K"})
    return _set(base, pts)


BRAWL_VICTORY = _brawl_victory()
BRAWL_SIT = _HEAD_BRAWL + _BODY_BRAWL + _LEGS_SIT

BOSS = [
    "........K.KK.KK.K.......",
    "........KYKYYKYKK.......",
    "........KYYYYYYYK.......",
    "........KYRYYYRYK.......",
    "........KKKKKKKKK.......",
    ".....KKKVVVVVVVVVKKK....",
    "...KKVVVVVVVVVVVVVVVKK..",
    "..KVVvvVVVVVVVVVVVVVVVK.",
    ".KVVvWvVVVVVVVVVVVVVVVVK",
    ".KVVvvVVVVVVVVVVVVVVVVVK",
    "KVVVVVKKVVVVVVVVKKVVVVVK",
    "KVVVVVVKKVVVVVVKKVVVVVVK",
    "KVVVVVVKWKVVVVKWKVVVVVVK",
    "KVVVVVVKKKVVVVKKKVVVVVVK",
    "KVVVVVVVVVVVVVVVVVVVVVVK",
    "KVVVVVVKKKKKKKKKKVVVVVVK",
    "KVVVVVVKWKWKWKWKKVVVVVVK",
    "KUUVVVVVKKKKKKKKVVVVVUUK",
    "KUUUUVVVVVVVVVVVVVVUUUUK",
    ".KKKKKKKKKKKKKKKKKKKKKK.",
]

CHARS = {
    "hero": (PAL, {"idle": HERO_IDLE, "stride": HERO_STRIDE, "pass": HERO_PASS,
                   "attack": HERO_ATTACK, "victory": HERO_VICTORY, "sit": HERO_SIT,
                   "sleep": HERO_SIT_SLEEP}),
    "mage": (MAGE_PAL, {"idle": MAGE_IDLE, "stride": MAGE_STRIDE, "pass": MAGE_PASS,
                        "attack": MAGE_CAST, "victory": MAGE_VICTORY, "sit": MAGE_SIT}),
    "brawler": (BRAWL_PAL, {"idle": BRAWL_IDLE, "stride": BRAWL_STRIDE, "pass": BRAWL_PASS,
                            "attack": BRAWL_PUNCH, "victory": BRAWL_VICTORY, "sit": BRAWL_SIT}),
}
