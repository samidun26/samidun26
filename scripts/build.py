#!/usr/bin/env python3
"""Builds the animated pixel-art scenes in assets/ for the profile README.

    python3 scripts/build.py

Standard library only. Scenes are plain SVG with CSS keyframes (and SMIL for
the typewriter), so they animate inside a GitHub README with no JavaScript.
"""
import os
import random

from pixel import (BUBBLE_ALERT, CHEST_OPEN, CHEST_SHUT, CRYSTAL, CURSOR, FLAME_A,
                   FLAME_B, HERO_ATTACK, HERO_IDLE, HERO_PASS, HERO_SIT, HERO_SIT_SLEEP,
                   HERO_STRIDE, HERO_VICTORY, LOGS, PORTRAIT, PORTRAIT_BLINK, SLIME,
                   SLIME_SQUISH, WINDOW_DEFS, Timeline, outlined_text, pixels, svg_doc,
                   text, text_width, walk_intervals, window)

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
GOLD = "#ffd25e"
INK = "#f4f6ff"
SHADOW = "#0b0d26"


def save(name, svg):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"  {name:<18} {len(svg) / 1024:6.1f} KB")


def hero_frames(tl, px, frames, default="idle"):
    """frames: {name: [intervals]} -> stacked sprite groups that swap in time."""
    sprites = {"idle": HERO_IDLE, "stride": HERO_STRIDE, "pass": HERO_PASS,
               "attack": HERO_ATTACK, "victory": HERO_VICTORY, "sit": HERO_SIT,
               "sleep": HERO_SIT_SLEEP}
    out = ""
    for name, spans in frames.items():
        if not spans:
            continue
        cls = tl.show(spans)
        op = "" if name == default else ' opacity="0"'
        out += f'<g class="{cls}"{op}>{pixels(sprites[name], px)}</g>'
    return out


def walker(tl, px, walk, still):
    """Hero frames for a scene of walking segments plus explicit still poses."""
    stride, passing = walk_intervals(walk)
    frames = {"stride": stride, "pass": passing}
    frames.update(still)
    return hero_frames(tl, px, frames)


def mover(tl, keys, default_x, inner, default_y=0):
    """Wrap content in a group that slides along x (and optionally y) keyframes."""
    cls = tl.smooth([(t, (x,)) for t, x in keys], fmt="translate({}px,0px)")
    return (f'<g class="{cls}" transform="translate({default_x} {default_y})">{inner}</g>')


def grass_line(w, y, seed):
    """A thin strip of pixel grass the characters walk on (transparent page)."""
    rnd = random.Random(seed)
    out = f'<rect x="0" y="{y}" width="{w}" height="4" fill="#3f9b4b"/>'
    out += f'<rect x="0" y="{y + 4}" width="{w}" height="4" fill="#2c6e37"/>'
    tufts = ""
    for x in range(8, w - 8, 4):
        r = rnd.random()
        if r < 0.22:
            tufts += f"M{x} {y - 4}h4v4h-4z"
        elif r < 0.27:
            tufts += f"M{x} {y - 8}h4v8h-4z"
    out += f'<path fill="#57b85f" d="{tufts}"/>'
    flowers = ""
    for x in range(40, w - 40, 4):
        if rnd.random() < 0.012:
            flowers += f"M{x} {y - 8}h4v4h-4z"
    out += f'<path fill="#ffd25e" d="{flowers}"/>'
    return out


# ================================================================ banner ===

def banner():
    W, H, G = 1200, 350, 300
    T = 16
    tl = Timeline(T, "b")
    rnd = random.Random(26)
    px = 6
    body = ""

    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#0a0d2c"/><stop offset=".55" stop-color="#1d1a4d"/>'
            '<stop offset="1" stop-color="#3b2a63"/></linearGradient>'
            '<clipPath id="frame"><rect width="1200" height="350" rx="14"/></clipPath>')
    body += '<g clip-path="url(#frame)">'
    body += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'

    # stars
    stars, twinkle = "", ""
    for i in range(70):
        x, y = rnd.randrange(0, W, 3), rnd.randrange(6, 230, 3)
        s = 3 if rnd.random() < 0.8 else 6
        if i % 5 == 0:
            delay = rnd.uniform(0, 3)
            twinkle += (f'<rect class="tw" style="animation-delay:-{delay:.2f}s" x="{x}" y="{y}" '
                        f'width="{s}" height="{s}" fill="#fff7d6"/>')
        else:
            stars += f"M{x} {y}h{s}v{s}h-{s}z"
    body += f'<path fill="#c9c6ff" opacity=".7" d="{stars}"/>{twinkle}'

    # moon
    moon = []
    for y in range(12):
        row = ""
        for x in range(12):
            d = (x - 5.5) ** 2 + (y - 5.5) ** 2
            row += "m" if d < 30 else "."
        moon.append(row)
    for cx, cy in ((3, 4), (4, 4), (7, 7), (8, 7), (7, 8), (4, 8)):
        if moon[cy][cx] == "m":
            moon[cy] = moon[cy][:cx] + "n" + moon[cy][cx + 1:]
    body += pixels(moon, 6, 1040, 24, pal={"m": "#fff1c1", "n": "#e8d49a"}, anchor_bottom=False)

    # drifting clouds
    cloud = ["...cccc.....", ".cccccccc...", "cccccccccccc", ".ccccccccccc"]
    for i, (y, dur, x0) in enumerate(((60, 70, 80), (150, 95, 700), (100, 120, 380))):
        body += (f'<g class="cl" style="animation-duration:{dur}s;animation-delay:-{x0 / 1300 * dur:.1f}s">'
                 f'{pixels(cloud, 6, -80, y, pal={"c": "#2c2a63"}, anchor_bottom=False)}</g>')

    # far mountains
    mtn = ""
    h = 60
    for x in range(0, W, 12):
        h = max(28, min(110, h + rnd.choice((-12, -6, 0, 6, 12))))
        mtn += f"M{x} {G - h}h12V{G}h-12z"
    body += f'<path fill="#221f52" d="{mtn}"/>'

    # castle on a far hill with lit windows
    castle = [
        "K.K.K......K.K.K",
        "KKKKK......KKKKK",
        ".KKK..K.K...KKK.",
        ".KKK.KKKKK..KKK.",
        ".KwK.KKKKK..KwK.",
        ".KKKKKKKKKKKKKK.",
        ".KKKKKKwKKKKKKK.",
        ".KKKKKKKKKKKKKK.",
        ".KKKKKKwwKKKKKK.",
        ".KKKKKKwwKKKKKK.",
    ]
    body += pixels(castle, 5, 150, G - 74, pal={"K": "#17143d", "w": "#ffcf6b"})
    body += f'<path fill="#17143d" d="M100 {G - 74}h180v74h-180z"/>'

    # pine trees
    pine = ["...t...", "..ttt..", ".ttttt.", "..ttt..", ".ttttt.", "ttttttt", "...k...", "...k..."]
    trees = ""
    for x in list(range(-10, 120, 34)) + list(range(940, 1220, 30)) + [330, 362, 690]:
        s = rnd.choice((4, 5, 6))
        trees += pixels(pine, s, x, G, pal={"t": "#123a3a", "k": "#0d2424"})
    body += trees

    # ground
    body += f'<rect x="0" y="{G}" width="{W}" height="{H - G}" fill="#5b3a22"/>'
    body += f'<rect x="0" y="{G}" width="{W}" height="9" fill="#3f9b4b"/>'
    body += f'<rect x="0" y="{G + 9}" width="{W}" height="4" fill="#2c6e37"/>'
    dirt = "".join(f"M{rnd.randrange(0, W, 6)} {rnd.randrange(G + 18, H, 6)}h6v6h-6z" for _ in range(90))
    body += f'<path fill="#4a2e1a" d="{dirt}"/>'
    tufts = "".join(f"M{x} {G - 6}h6v6h-6z" for x in range(0, W, 6) if rnd.random() < 0.18)
    body += f'<path fill="#57b85f" d="{tufts}"/>'

    # title
    tw = text_width("SAMIDUN", 8)
    t_svg, _ = outlined_text("SAMIDUN", 8, (W - tw) / 2, 30, GOLD, outline="#2a1840")
    body += t_svg
    sub = "~ builder of small worlds ~"
    sw = text_width(sub, 3)
    s_svg, _ = text(sub, 3, (W - sw) / 2, 106, "#cfc8ff", shadow=SHADOW)
    body += s_svg

    # ---- the slime (BUG) ----
    sx = 794
    slime =(f'<g class="sqa">{pixels(SLIME, px, px)}</g>'
             f'<g class="sqb" opacity="0">{pixels(SLIME_SQUISH, px)}</g>')
    white = {k: "#ffffff" for k in "KVvUW"}
    flash = tl.show([(6.25, 6.35), (6.45, 6.55), (6.65, 6.75)])
    slime += f'<g class="{flash}" opacity="0">{pixels(SLIME, px, px, pal=white)}</g>'
    shake = tl.smooth([(6.25, (0,)), (6.3, (-8,)), (6.4, (8,)), (6.5, (-6,)), (6.6, (6,)),
                       (6.7, (-3,)), (6.8, (0,))], fmt="translate({}px,0px)")
    poof = tl.smooth([(7.25, (1, 1)), (7.4, (1.25, 0.7)), (7.6, (0.1, 0.1)), (7.61, (0, 0)),
                      (15.2, (0, 0)), (15.21, (0.4, 1.6)), (15.5, (1.15, 0.85)), (15.7, (1, 1))],
                     fmt="scale({},{})")
    body += (f'<g transform="translate({sx} {G})"><g class="{shake}"><g class="{poof} org-b">'
             f'{slime}</g></g></g>')

    # sparkles when it pops
    spark = ""
    for i, (dx, dy) in enumerate(((-50, -40), (50, -50), (-30, -80), (40, -10), (0, -70), (-60, 0))):
        c = tl.smooth([(7.4, (0, 0, 0)), (7.41, (0, 0, 1)), (8.1, (dx, dy, 0))],
                      fmt="translate({}px,{}px);opacity:{}")
        spark += (f'<g class="{c}" opacity="0"><path fill="{GOLD if i % 2 else "#ffffff"}" '
                  f'd="M-3 -9h6v6h6v6h-6v6h-6v-6h-6v-6h6z"/></g>')
    body += f'<g transform="translate({sx + 42} {G - 30})">{spark}</g>'

    # enemy name + HP bar
    hp_show = tl.show([(5.5, 7.3)])
    drain = tl.smooth([(6.3, (1,)), (6.8, (0,))], fmt="scaleX({})")
    lab, _ = outlined_text("BUG", 2, sx + 6, G - 96, "#ffffff")
    body += (f'<g class="{hp_show}" opacity="0">{lab}'
             f'<rect x="{sx}" y="{G - 76}" width="84" height="12" fill="{SHADOW}"/>'
             f'<rect x="{sx + 3}" y="{G - 73}" width="78" height="6" fill="#3b1d1d"/>'
             f'<rect class="{drain} org-l" x="{sx + 3}" y="{G - 73}" width="78" height="6" fill="#5ee06a"/></g>')

    # slash
    slash = ["..........WW", ".........WW.", "........WW..", ".......WW...", "......WW....",
             ".....WW.....", "....WW......", "...WW.......", "..WW........", ".WW.........",
             "WW.........."]
    sl = tl.show([(6.2, 6.42)])
    body += f'<g class="{sl}" opacity="0">{pixels(slash, 7, sx - 4, G - 6)}</g>'

    # damage number
    dmg, dw = outlined_text("128", 5, 0, 0, "#ffffff")
    rise = tl.smooth([(6.3, (0, 0)), (6.31, (0, 1)), (6.5, (-26, 1)), (6.62, (-18, 1)),
                      (7.4, (-18, 1)), (7.7, (-30, 0))],
                     fmt="translate(0px,{}px);opacity:{}")
    body += f'<g transform="translate({sx + 70} {G - 102})"><g class="{rise}" opacity="0">{dmg}</g></g>'

    # battle flash
    fl = tl.smooth([(4.95, (0,)), (5.02, (0.28,)), (5.12, (0,)), (5.22, (0.28,)), (5.32, (0,))],
                   prop="opacity")
    body += f'<rect class="{fl}" width="{W}" height="{H}" fill="#ffffff" opacity="0"/>'

    # ---- the hero ----
    walk = [(0, 4.0), (10.2, 14.8)]
    hero = walker(tl, px, walk, {
        "idle": [(4.0, 6.0), (6.9, 8.1), (10.0, 10.2), (14.8, 16)],
        "attack": [(6.0, 6.9)],
        "victory": [(8.1, 10.0)],
    })
    hop = tl.smooth([(6.9, (0,)), (7.0, (-26,)), (7.1, (-34,)), (7.2, (-26,)), (7.3, (0,)),
                     (8.1, (0,)), (8.2, (-14,)), (8.3, (0,))], fmt="translate(0px,{}px)")
    xs = [(0, -110), (4.0, 520), (6.0, 520), (6.22, 680), (6.9, 680), (7.3, 520),
          (10.2, 520), (14.8, 1320), (16, 1320)]
    alert = tl.show([(4.35, 5.4)])
    bubble = f'<g class="{alert}" opacity="0">{pixels(BUBBLE_ALERT, 4, 70, -128)}</g>'
    body += f'<g transform="translate(0 {G})">' + mover(tl, xs, 520, f'<g class="{hop}">{hero}</g>{bubble}') + "</g>"

    # victory window
    vic = tl.smooth([(8.15, (0.6, 0)), (8.3, (1.05, 1)), (8.4, (1, 1)), (9.9, (1, 1)), (10.1, (0.9, 0))],
                    fmt="scale({});opacity:{}")
    vt, vw = outlined_text("VICTORY!", 4, 0, 0, GOLD, outline=SHADOW)
    line2 = "BUG defeated   +128 EXP"
    l2, l2w = text(line2, 2, 0, 0, INK, shadow=SHADOW)
    ww = max(vw, l2w) + 56
    wx, wy = 650, G - 124
    body += (f'<g class="{vic} org-c" opacity="0">{window(wx, wy, ww, 96)}'
             f'<g transform="translate({wx + (ww - vw) / 2} {wy + 22})">{vt}</g>'
             f'<g transform="translate({wx + (ww - l2w) / 2} {wy + 62})">{l2}</g></g>')
    body += "</g>"

    extra = (".org-b{transform-box:fill-box;transform-origin:50% 100%}"
             ".org-l{transform-box:fill-box;transform-origin:0 50%}"
             ".org-c{transform-box:fill-box;transform-origin:50% 50%}"
             "@keyframes tw{0%{opacity:1}50%{opacity:.15}}.tw{animation:tw 2.6s step-end infinite}"
             "@keyframes cl{from{transform:translateX(0)}to{transform:translateX(1300px)}}"
             ".cl{animation:cl 90s linear infinite}"
             "@keyframes sqa{0%{opacity:1}50%{opacity:0}}@keyframes sqb{0%{opacity:0}50%{opacity:1}}"
             ".sqa{animation:sqa .9s step-end infinite}.sqb{animation:sqb .9s step-end infinite}")
    svg = svg_doc(W, H, body, "samidun",
                  "Pixel-art night scene. A small hero in a red scarf walks in, meets a purple "
                  "slime called BUG, defeats it for 128 damage, cheers VICTORY, and walks on.",
                  defs=defs + WINDOW_DEFS, style=tl.css(extra))
    save("banner.svg", svg)


# ================================================================ dialog ===

def dialog():
    W, H = 1200, 270
    tl = Timeline(6, "d")
    body = window(6, 6, W - 12, H - 12, s=4)

    # portrait
    body += (f'<rect x="40" y="40" width="176" height="176" fill="#0b0d26"/>'
             f'<rect x="44" y="44" width="168" height="168" fill="#e9edff"/>'
             f'<rect x="48" y="48" width="160" height="160" fill="#2b3a9e"/>')
    blink = tl.show([(4.6, 4.78)])
    open_ = tl.show([(0, 4.6), (4.78, 6)])
    body += (f'<g class="{open_}">{pixels(PORTRAIT, 9, 56, 56, anchor_bottom=False)}</g>'
             f'<g class="{blink}" opacity="0">{pixels(PORTRAIT_BLINK, 9, 56, 56, anchor_bottom=False)}</g>')

    name, _ = text("samidun", 3, 248, 40, GOLD, shadow=SHADOW)
    body += name

    lines = [
        "Oh! A traveler. Welcome to my corner of GitHub.",
        "I build small game worlds that secretly teach",
        "real skills: Morse code, ear training, focus.",
        "And Mac & iPhone apps that stay out of the way.",
    ]
    x0, y0, lh, scale = 248, 92, 38, 3
    t = 0.7
    per_char = 0.03
    defs = WINDOW_DEFS
    for i, line in enumerate(lines):
        svg, w, offs = text(line, scale, x0, y0 + i * lh, INK, shadow=SHADOW, glyph_offsets=True)
        assert x0 + w < W - 40, (line, w)
        widths = [round(o - x0, 1) for o in offs]
        vals = ";".join(str(v) for v in widths)
        times = ";".join(f"{k / len(widths):.4f}" for k in range(len(widths)))
        dur = per_char * len(line)
        defs += (f'<clipPath id="c{i}"><rect x="{x0}" y="{y0 + i * lh - 4}" width="0" height="{lh}">'
                 f'<animate attributeName="width" calcMode="discrete" values="{vals}" keyTimes="{times}" '
                 f'begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>')
        body += f'<g clip-path="url(#c{i})">{svg}</g>'
        t += dur + 0.35

    arrow = ["#######", ".#####.", "..###..", "...#..."]
    arrow = [r.replace("#", "Y") for r in arrow]
    body += (f'<g class="arw" style="animation-delay:{t:.2f}s" opacity="0">'
             f'{pixels(arrow, 4, W - 76, H - 34)}</g>')
    extra = ("@keyframes arw{0%{opacity:1;transform:translateY(0)}50%{opacity:1;transform:translateY(5px)}"
             "100%{opacity:1;transform:translateY(0)}}.arw{animation:arw 1s step-end infinite forwards}")
    svg = svg_doc(W, H, body, "Hi, I'm samidun",
                  "A retro RPG dialog box with a pixel portrait. Text: " + " ".join(lines),
                  defs=defs, style=tl.css(extra))
    save("dialog.svg", svg)


# ================================================================= party ===

def party():
    W, H, G = 1200, 132, 118
    T = 12
    tl = Timeline(T, "p")
    px = 4
    body = grass_line(W, G, 3)

    hero = walker(tl, px, [(0, 4.0), (6.6, 11.0)], {"idle": [(4.0, 6.6), (11.0, 12)]})
    xs = [(0, -80), (4.0, 600), (6.6, 600), (11.0, 1300), (12, 1300)]
    body += f'<g transform="translate(0 {G})">' + mover(tl, xs, 600, hero) + "</g>"

    # BUG follows, hopping
    sx = [(0, -190), (4.3, 490), (6.9, 490), (11.3, 1190), (12, 1190)]
    hop = tl.smooth([(0, (0,)), (0.25, (-14,)), (0.5, (0,)), (0.75, (-14,)), (1.0, (0,)), (1.25, (-14,)),
                     (1.5, (0,)), (1.75, (-14,)), (2.0, (0,)), (2.25, (-14,)), (2.5, (0,)), (2.75, (-14,)),
                     (3.0, (0,)), (3.25, (-14,)), (3.5, (0,)), (3.75, (-14,)), (4.0, (0,)), (4.3, (0,)),
                     (4.6, (-24,)), (4.9, (0,)), (5.2, (-24,)), (5.5, (0,)),
                     (6.9, (0,)), (7.15, (-14,)), (7.4, (0,)), (7.65, (-14,)), (7.9, (0,)), (8.15, (-14,)),
                     (8.4, (0,)), (8.65, (-14,)), (8.9, (0,)), (9.15, (-14,)), (9.4, (0,)), (9.65, (-14,)),
                     (9.9, (0,)), (10.15, (-14,)), (10.4, (0,)), (10.65, (-14,)), (10.9, (0,)),
                     (11.15, (-14,)), (11.4, (0,))], fmt="translate(0px,{}px)")
    slime = f'<g class="{hop}">{pixels(SLIME, px)}</g>'
    heart = [".KK.KK.", "KRRKRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]
    hs = tl.smooth([(4.5, (0, 0)), (4.55, (0, 1)), (5.6, (-22, 1)), (6.0, (-30, 0))],
                   fmt="translate(0px,{}px);opacity:{}")
    slime += f'<g class="{hs}" opacity="0">{pixels(heart, 4, 10, -48)}</g>'
    body += f'<g transform="translate(0 {G})">' + mover(tl, sx, 490, slime) + "</g>"

    msg = "BUG joined your party!"
    mt, mw = text(msg, 2, 0, 0, INK, shadow=SHADOW)
    ww = mw + 48
    pop = tl.smooth([(4.4, (0.6, 0)), (4.55, (1.05, 1)), (4.65, (1, 1)), (6.4, (1, 1)), (6.6, (0.9, 0))],
                    fmt="scale({});opacity:{}")
    body += (f'<g class="{pop} org-c" opacity="0">{window(700, 30, ww, 56)}'
             f'<g transform="translate({700 + 24} {30 + 22})">{mt}</g></g>')
    extra = ".org-c{transform-box:fill-box;transform-origin:50% 50%}"
    svg = svg_doc(W, H, body, "BUG joined your party",
                  "The hero walks across the page with the purple slime BUG hopping behind. "
                  "They stop, a heart pops up, and a window says: BUG joined your party!",
                  defs=WINDOW_DEFS, style=tl.css(extra))
    save("party.svg", svg)


# ================================================================= chest ===

ITEMS = [
    ("Swift", "#f05138", "Native Mac and iPhone apps: ponyhub, Keebs, Duit."),
    ("SwiftUI", "#3d8bff", "Every window, island and menu bar popover."),
    ("TypeScript", "#3178c6", "Keeps a 3D cartoon island from falling apart."),
    ("Three.js", "#e8e8e8", "WebGL worlds: Ballyhoo Island and Neon Highway."),
    ("Web Audio", "#ffb000", "Every sound synthesized live. No audio files."),
    ("Tone.js", "#ff6ad5", "Drums, bass and arps locked to the scale."),
    ("Python", "#ffd43b", "Turns WhatsApp order chats into ledgers."),
    ("Supabase", "#3ecf8e", "Shared collections with row-level security."),
    ("Electron", "#9feaf9", "Focus Studio on the Mac desktop."),
    ("Claude Code", "#d97757", "Building partner. wa-ledger is a plugin for it."),
]


def chest():
    W, H, G = 1200, 290, 276
    T = 14
    tl = Timeline(T, "c")
    px = 5
    body = grass_line(W, G, 7)

    # chest
    shut = tl.smooth([(0, (1,)), (2.55, (1,)), (2.56, (0,)), (11.6, (0,)), (11.61, (1,))], prop="opacity")
    opened = tl.smooth([(2.55, (0,)), (2.56, (1,)), (11.2, (1,)), (11.6, (0,))], prop="opacity")
    cx = 250
    body += f'<g class="{shut}">{pixels(CHEST_SHUT, px, cx, G)}</g>'
    body += f'<g class="{opened}" opacity="0">{pixels(CHEST_OPEN, px, cx, G)}</g>'
    for i, (dx, dy, d) in enumerate(((-6, -74, 0), (66, -64, 0.4), (30, -92, 0.8), (-18, -40, 1.2))):
        tw = tl.show([(2.7 + d + k * 1.6, 3.2 + d + k * 1.6) for k in range(5)])
        body += (f'<g class="{tw}" opacity="0"><path fill="#ffe27a" '
                 f'd="M{cx + dx + 4} {G + dy}h4v4h4v4h-4v4h-4v-4h-4v-4h4z"/></g>')
    gem = ["..K..", ".KCK.", "KCcCK", ".KCK.", "..K.."]
    rise = tl.smooth([(2.6, (0, 0)), (2.61, (0, 1)), (3.4, (-70, 1)), (4.6, (-70, 1)), (4.9, (-80, 0))],
                     fmt="translate(0px,{}px);opacity:{}")
    body += f'<g transform="translate({cx + 22} {G - 40})"><g class="{rise}" opacity="0">{pixels(gem, 5, 0, 0)}</g></g>'

    # hero
    hero = walker(tl, px, [(0, 2.2)], {"idle": [(2.2, 2.8), (4.8, 14)], "victory": [(2.8, 4.8)]})
    fade = tl.smooth([(11.2, (1,)), (11.6, (0,)), (13.99, (0,)), (14, (1,))], prop="opacity")
    xs = [(0, -100), (2.2, 150), (14, 150)]
    body += f'<g transform="translate(0 {G})"><g class="{fade}">' + mover(tl, xs, 150, hero) + "</g></g>"

    # inventory window
    wx, wy, ww, wh = 440, 6, 750, 258
    body += window(wx, wy, ww, wh)
    t, _ = text("INVENTORY", 3, wx + 34, wy + 28, GOLD, shadow=SHADOW)
    body += t
    col_x = (wx + 82, wx + 410)
    row_y = [wy + 70 + i * 30 for i in range(5)]
    slots = []
    for i, (name, color, _) in enumerate(ITEMS):
        x, y = col_x[i // 5], row_y[i % 5]
        slots.append((x, y))
        g = ["..K..", ".KcK.", "KcccK", ".KcK.", "..K.."]
        body += pixels(g, 3, x, y + 3, pal={"K": SHADOW, "c": color}, anchor_bottom=False)
        nt, _ = text(name, 3, x + 26, y, INK, shadow=SHADOW)
        body += nt
    body += f'<rect x="{wx + 24}" y="{wy + 220}" width="{ww - 48}" height="3" fill="#8f9be8" opacity=".6"/>'

    start, step = 3.0, 0.8
    cur_pts, hl_pts = [], []
    for i, (x, y) in enumerate(slots):
        cur_pts.append((start + i * step, f"translate({x - 40}px,{y + 1}px)"))
    cur_pts.insert(0, (0, f"translate({slots[0][0] - 40}px,{slots[0][1] + 1}px)"))
    cur = tl.steps(cur_pts, prop="transform")
    bob = "<animateTransform attributeName=\"transform\" type=\"translate\" values=\"0 0;4 0;0 0\" dur=\"0.6s\" repeatCount=\"indefinite\" calcMode=\"discrete\"/>"
    body += (f'<g class="{cur}" transform="translate({slots[0][0] - 40} {slots[0][1] + 1})">'
             f'<g>{bob}{pixels(CURSOR, 3, 0, 0, anchor_bottom=False)}</g></g>')
    # descriptions
    for i, (_, _, desc) in enumerate(ITEMS):
        a = start + i * step
        b = start + (i + 1) * step if i < len(ITEMS) - 1 else T + 0.01
        spans = [(a, min(b, T))]
        if i == 0:
            spans.append((0, start))
        cls = tl.show(spans)
        dt, dw = text(desc, 2, wx + 34, wy + 232, "#cfd5ff", shadow=SHADOW)
        assert dw < ww - 60, desc
        body += f'<g class="{cls}"{"" if i == 0 else " opacity=\"0\""}>{dt}</g>'

    svg = svg_doc(W, H, body, "Inventory",
                  "The hero opens a treasure chest. An inventory window lists the tools I build with: "
                  + ", ".join(n for n, _, _ in ITEMS) + ".",
                  defs=WINDOW_DEFS, style=tl.css())
    save("inventory.svg", svg)


# ================================================================== camp ===

def camp():
    W, H, G = 1200, 230, 214
    T = 10
    tl = Timeline(T, "s")
    body = grass_line(W, G, 11)
    defs = WINDOW_DEFS + ('<radialGradient id="glow"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/>'
                          '<stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>'
                          '<radialGradient id="cglow"><stop offset="0" stop-color="#6fe3ff" stop-opacity=".5"/>'
                          '<stop offset="1" stop-color="#6fe3ff" stop-opacity="0"/></radialGradient>')
    body += '<ellipse class="flk" cx="470" cy="190" rx="170" ry="70" fill="url(#glow)"/>'

    # seat log
    seat = ["KKKKKKKKKKKKKKKKKK", "KNNNNNNNNNNNNNNNNK", "KnNNNnNNNNNnNNNNnK", "KKKKKKKKKKKKKKKKKK"]
    body += pixels(seat, 5, 290, G)
    px = 5
    awake = tl.show([(0, 3.5)])
    asleep = tl.show([(3.5, 10)])
    body += (f'<g transform="translate(300 {G - 20})"><g class="{awake}">{pixels(HERO_SIT, px)}</g>'
             f'<g class="{asleep}" opacity="0">{pixels(HERO_SIT_SLEEP, px)}</g></g>')
    # Zzz
    for i, d in enumerate((4.0, 5.6, 7.2)):
        z = tl.smooth([(d, (0, 0, 0)), (d + 0.05, (0, 0, 1)), (d + 1.8, (24, -46, 0))],
                      fmt="translate({}px,{}px);opacity:{}")
        zt, _ = text("z" if i != 1 else "Z", 3 if i != 1 else 4, 0, 0, "#cfd5ff", shadow=SHADOW)
        body += f'<g transform="translate(372 {G - 132})"><g class="{z}" opacity="0">{zt}</g></g>'

    # campfire
    body += pixels(LOGS, 5, 440, G)
    body += (f'<g class="fa">{pixels(FLAME_A, 5, 445, G - 14)}</g>'
             f'<g class="fb" opacity="0">{pixels(FLAME_B, 5, 445, G - 14)}</g>')
    for i, (dx, dur, delay) in enumerate(((0, 1.6, 0), (14, 1.9, 0.6), (-10, 2.2, 1.1), (6, 1.7, 1.5))):
        body += (f'<rect class="spk" style="animation-duration:{dur}s;animation-delay:-{delay}s" '
                 f'x="{470 + dx}" y="{G - 60}" width="5" height="5" fill="#ffd23f"/>')

    # save crystal
    body += '<ellipse class="cg" cx="586" cy="140" rx="52" ry="52" fill="url(#cglow)"/>'
    body += f'<g class="bob">{pixels(CRYSTAL, 5, 566, 176)}</g>'
    body += f'<rect x="572" y="{G - 6}" width="28" height="5" fill="#000" opacity=".25"/>'

    # window
    wx, wy, ww, wh = 680, 26, 500, 166
    body += window(wx, wy, ww, wh)
    t1, _ = text("SAVE POINT", 3, wx + 34, wy + 28, GOLD, shadow=SHADOW)
    t2, _ = text("Thanks for visiting, traveler.", 2, wx + 34, wy + 70, INK, shadow=SHADOW)
    t3, _ = text("Your progress has been saved.", 2, wx + 34, wy + 96, INK, shadow=SHADOW)
    t4, w4 = text("Press    to continue.", 2, wx + 34, wy + 122, INK, shadow=SHADOW)
    star = ["...Y...", "..YYY..", "YYYYYYY", ".YYYYY.", ".YY.YY.", "Y.....Y"]
    sx = wx + 34 + text_width("Press ", 2)
    body += t1 + t2 + t3 + t4
    body += f'<g class="blk">{pixels(star, 2, sx + 5, wy + 122, anchor_bottom=False)}</g>'

    extra = ("@keyframes fa{0%{opacity:1}50%{opacity:0}}@keyframes fb{0%{opacity:0}50%{opacity:1}}"
             ".fa{animation:fa .5s step-end infinite}.fb{animation:fb .5s step-end infinite}"
             "@keyframes flk{0%{opacity:.8}30%{opacity:1}60%{opacity:.7}}.flk{animation:flk 1.3s step-end infinite}"
             "@keyframes spk{0%{transform:translate(0,0);opacity:1}100%{transform:translate(8px,-70px);opacity:0}}"
             ".spk{animation:spk 1.8s steps(10) infinite}"
             "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(-10px)}}"
             ".bob{animation:bob 2.4s steps(6) infinite alternate}"
             "@keyframes cg{0%{opacity:.6}50%{opacity:1}}.cg{animation:cg 2.4s ease-in-out infinite alternate}"
             "@keyframes blk{0%{opacity:1}50%{opacity:.2}}.blk{animation:blk 1s step-end infinite}")
    svg = svg_doc(W, H, body, "Save point",
                  "The hero dozes by a campfire next to a floating save crystal. A window says: "
                  "SAVE POINT. Thanks for visiting, traveler. Your progress has been saved. "
                  "Press star to continue.",
                  defs=defs, style=tl.css(extra))
    save("savepoint.svg", svg)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print("Building scenes:")
    banner()
    dialog()
    party()
    chest()
    camp()
