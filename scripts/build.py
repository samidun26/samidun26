#!/usr/bin/env python3
"""Builds the animated pixel-art scenes in assets/ for the profile README.

    python3 scripts/build.py

Standard library only. Scenes are plain SVG with CSS keyframes (and SMIL for
the typewriter), so they animate inside a GitHub README with no JavaScript.
"""
import os
import random

from pixel import (BOSS, BOSS_PAL, BUBBLE_ALERT, CHARS, CHEST_OPEN, CHEST_SHUT, CRYSTAL,
                   CURSOR, FLAME_A, FLAME_B, LOGS, MACCA_PORTRAIT, MAGE_PAL, PAL, PORTRAIT,
                   PORTRAIT_BLINK, SLIME,
                   WINDOW_DEFS, Timeline, outlined_text, pixels, svg_doc, text, text_width,
                   walk_intervals, window)

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
GOLD = "#ffd25e"
INK = "#f4f6ff"
SHADOW = "#0b0d26"


def save(name, svg):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"  {name:<18} {len(svg) / 1024:6.1f} KB")


def char_frames(tl, px, char, frames, default="idle"):
    """frames: {pose: [intervals]} -> stacked sprite groups that swap in time."""
    pal, sprites = CHARS[char]
    out = ""
    for name, spans in frames.items():
        if not spans:
            continue
        cls = tl.show(spans)
        op = "" if name == default else ' opacity="0"'
        out += f'<g class="{cls}"{op}>{pixels(sprites[name], px, pal=pal)}</g>'
    return out


def walker(tl, px, walk, still, char="hero", default="idle"):
    """Frames for a character who walks during `walk` and holds poses in `still`."""
    stride, passing = walk_intervals(walk)
    frames = {"stride": stride, "pass": passing}
    frames.update(still)
    return char_frames(tl, px, char, frames, default)


def mover(tl, keys, default_x, inner):
    """Wrap content in a group that slides along x keyframes."""
    cls = tl.smooth([(t, (x,)) for t, x in keys], fmt="translate({}px,0px)")
    return f'<g class="{cls}" transform="translate({default_x} 0)">{inner}</g>'


def hopper(tl, keys, inner):
    """Wrap content in a group that moves along y keyframes (jumps, hops)."""
    if not keys:
        return inner
    cls = tl.smooth([(t, (y,)) for t, y in keys], fmt="translate(0px,{}px)")
    return f'<g class="{cls}">{inner}</g>'


STAR = ["...Y...", "...Y...", "..YWY..", "YYWWWYY", ".YYWYY.", ".YY.YY.", "YY...YY"]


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
    T = 22
    tl = Timeline(T, "b")
    rnd = random.Random(26)
    px = 6
    HX, MX, CX = 540, 410, 280  # you, Macca and the cat: battle positions
    KX = 830                    # the boss
    scenery = ""

    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#0a0d2c"/><stop offset=".55" stop-color="#1d1a4d"/>'
            '<stop offset="1" stop-color="#3b2a63"/></linearGradient>'
            f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
            '<linearGradient id="band" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#1a0f3d"/><stop offset=".5" stop-color="#3a1f7a"/>'
            '<stop offset="1" stop-color="#1a0f3d"/></linearGradient>')

    # stars
    stars, twinkle = "", ""
    for i in range(70):
        x, y = rnd.randrange(0, W, 3), rnd.randrange(6, 230, 3)
        s = 3 if rnd.random() < 0.8 else 6
        if i % 5 == 0:
            twinkle += (f'<rect class="tw" style="animation-delay:-{rnd.uniform(0, 3):.2f}s" x="{x}" y="{y}" '
                        f'width="{s}" height="{s}" fill="#fff7d6"/>')
        else:
            stars += f"M{x} {y}h{s}v{s}h-{s}z"
    scenery += f'<path fill="#c9c6ff" opacity=".7" d="{stars}"/>{twinkle}'

    # moon
    moon = ["".join("m" if (x - 5.5) ** 2 + (y - 5.5) ** 2 < 30 else "." for x in range(12)) for y in range(12)]
    for cx, cy in ((3, 4), (4, 4), (7, 7), (8, 7), (7, 8), (4, 8)):
        moon[cy] = moon[cy][:cx] + "n" + moon[cy][cx + 1:]
    scenery += pixels(moon, 6, 1040, 24, pal={"m": "#fff1c1", "n": "#e8d49a"}, anchor_bottom=False)

    cloud = ["...cccc.....", ".cccccccc...", "cccccccccccc", ".ccccccccccc"]
    for y, dur, x0 in ((60, 70, 80), (150, 95, 700), (100, 120, 380)):
        scenery += (f'<g class="cl" style="animation-duration:{dur}s;animation-delay:-{x0 / 1300 * dur:.1f}s">'
                    f'{pixels(cloud, 6, -80, y, pal={"c": "#2c2a63"}, anchor_bottom=False)}</g>')

    mtn, h = "", 60
    for x in range(0, W, 12):
        h = max(28, min(110, h + rnd.choice((-12, -6, 0, 6, 12))))
        mtn += f"M{x} {G - h}h12V{G}h-12z"
    scenery += f'<path fill="#221f52" d="{mtn}"/>'

    castle = ["K.K.K......K.K.K", "KKKKK......KKKKK", ".KKK..K.K...KKK.", ".KKK.KKKKK..KKK.",
              ".KwK.KKKKK..KwK.", ".KKKKKKKKKKKKKK.", ".KKKKKKwKKKKKKK.", ".KKKKKKKKKKKKKK.",
              ".KKKKKKwwKKKKKK.", ".KKKKKKwwKKKKKK."]
    scenery += pixels(castle, 5, 150, G - 74, pal={"K": "#17143d", "w": "#ffcf6b"})
    scenery += f'<path fill="#17143d" d="M100 {G - 74}h180v74h-180z"/>'
    pine = ["...t...", "..ttt..", ".ttttt.", "..ttt..", ".ttttt.", "ttttttt", "...k...", "...k..."]
    for x in list(range(-10, 120, 34)) + list(range(1000, 1220, 30)) + [690]:
        scenery += pixels(pine, rnd.choice((4, 5, 6)), x, G, pal={"t": "#123a3a", "k": "#0d2424"})

    scenery += f'<rect x="0" y="{G}" width="{W}" height="{H - G}" fill="#5b3a22"/>'
    scenery += f'<rect x="0" y="{G}" width="{W}" height="9" fill="#3f9b4b"/>'
    scenery += f'<rect x="0" y="{G + 9}" width="{W}" height="4" fill="#2c6e37"/>'
    dirt = "".join(f"M{rnd.randrange(0, W, 6)} {rnd.randrange(G + 18, H, 6)}h6v6h-6z" for _ in range(90))
    scenery += f'<path fill="#4a2e1a" d="{dirt}"/>'
    tufts = "".join(f"M{x} {G - 6}h6v6h-6z" for x in range(0, W, 6) if rnd.random() < 0.18)
    scenery += f'<path fill="#57b85f" d="{tufts}"/>'

    tw_ = text_width("SAMIDUN", 8)
    t_svg, _ = outlined_text("SAMIDUN", 8, (W - tw_) / 2, 30, GOLD, outline="#2a1840")
    sub = "~ software & UI/UX engineer ~"
    s_svg, _ = text(sub, 3, (W - text_width(sub, 3)) / 2, 106, "#cfc8ff", shadow=SHADOW)
    scenery += t_svg + s_svg

    action = ""

    # ---------------------------------------------------------------- boss
    white = {k: "#ffffff" for k in "KVvUWYR"}
    hits = [(6.25, 6.35), (6.45, 6.55), (7.95, 8.05), (8.15, 8.25), (9.2, 9.3), (9.4, 9.5),
            (13.45, 13.55), (13.65, 13.75)]
    flash = tl.show(hits)
    boss = (f'<g class="breathe org-b">{pixels(BOSS, px, pal=BOSS_PAL)}'
            f'<g class="{flash}" opacity="0">{pixels(BOSS, px, pal=white)}</g></g>')
    shake = tl.smooth([(6.25, (0,)), (6.32, (-10,)), (6.42, (10,)), (6.52, (-6,)), (6.62, (0,)),
                       (7.95, (0,)), (8.02, (-10,)), (8.12, (10,)), (8.22, (0,)),
                       (9.2, (0,)), (9.27, (-14,)), (9.37, (14,)), (9.47, (-8,)), (9.57, (0,)),
                       (13.45, (0,)), (13.52, (-14,)), (13.62, (14,)), (13.72, (-8,)), (13.82, (0,))],
                      fmt="translate({}px,0px)")
    poof = tl.smooth([(13.9, (1, 1)), (14.05, (1.2, 0.75)), (14.3, (0.05, 0.05)), (14.31, (0, 0)),
                      (21.9, (0, 0)), (21.91, (1, 1))], fmt="scale({},{})")
    lunge = tl.smooth([(10.4, (0,)), (10.6, (-130,)), (10.7, (-130,)), (11.0, (0,))],
                      fmt="translate({}px,0px)")
    drop = tl.smooth([(4.2, (-440,)), (4.55, (0,)), (4.65, (-22,)), (4.75, (0,))],
                     fmt="translate(0px,{}px)", easing="ease-in")
    action += (f'<g transform="translate({KX} {G})"><g class="{drop}" transform="translate(0 -440)">'
               f'<g class="{lunge}"><g class="{shake}"><g class="{poof} org-b">{boss}</g></g></g></g></g>')

    # sparkles when it pops
    spark = ""
    for i, (dx, dy) in enumerate(((-80, -60), (80, -70), (-40, -120), (60, -10), (0, -110), (-90, 0),
                                  (100, -40), (30, -140))):
        c = tl.smooth([(14.0, (0, 0, 0)), (14.01, (0, 0, 1)), (14.8, (dx, dy, 0))],
                      fmt="translate({}px,{}px);opacity:{}")
        spark += (f'<g class="{c}" opacity="0"><path fill="{GOLD if i % 2 else "#ffffff"}" '
                  f'd="M-3 -9h6v6h6v6h-6v6h-6v-6h-6v-6h6z"/></g>')
    action += f'<g transform="translate({KX + 72} {G - 50})">{spark}</g>'

    # name + HP bar, draining with every hit
    hp_show = tl.show([(5.8, 14.1)])
    drain = tl.smooth([(6.3, (1,)), (6.6, (0.82,)), (8.0, (0.82,)), (8.3, (0.6,)), (9.25, (0.6,)),
                       (9.55, (0.38,)), (13.5, (0.38,)), (13.9, (0,)), (21.9, (0,)), (21.91, (1,))],
                      fmt="scaleX({})")
    lab, _ = outlined_text("BUG KING", 2, KX + 12, G - 160, "#ffffff")
    action += (f'<g class="{hp_show}" opacity="0">{lab}'
               f'<rect x="{KX}" y="{G - 142}" width="144" height="12" fill="{SHADOW}"/>'
               f'<rect x="{KX + 3}" y="{G - 139}" width="138" height="6" fill="#3b1d1d"/>'
               f'<rect class="{drain} org-l" x="{KX + 3}" y="{G - 139}" width="138" height="6" fill="#5ee06a"/></g>')

    # hero's slash
    slash = ["..........WW", ".........WW.", "........WW..", ".......WW...", "......WW....",
             ".....WW.....", "....WW......", "...WW.......", "..WW........", ".WW.........", "WW.........."]
    action += f'<g class="{tl.show([(6.2, 6.42)])}" opacity="0">{pixels(slash, 8, KX - 10, G - 10)}</g>'

    # mage's star bolts
    for i in range(3):
        a = 7.5 + i * 0.14
        c = tl.smooth([(a, (0, 0, 0)), (a + 0.01, (0, 0, 1)), (a + 0.42, (KX + 30 - (MX + 90), 40 - i * 22, 1)),
                       (a + 0.43, (0, 0, 0))], fmt="translate({}px,{}px);opacity:{}")
        action += (f'<g transform="translate({MX + 90} {G - 150})"><g class="{c}" opacity="0">'
                   f'{pixels(STAR, 4, -14, 0, pal=PAL)}</g></g>')
    glow = tl.show([(7.35, 7.5), (7.6, 7.75), (7.85, 8.0)])
    action += (f'<g class="{glow}" opacity="0"><path fill="#fff6b0" '
               f'd="M{MX + 84} {G - 156}h12v-12h12v12h12v12h-12v12h-12v-12h-12z"/></g>')

    # damage numbers
    def damage(value, t0, x, y, scale=5, color="#ffffff"):
        d, _ = outlined_text(value, scale, 0, 0, color)
        c = tl.smooth([(t0, (0, 0)), (t0 + 0.01, (0, 1)), (t0 + 0.2, (-26, 1)), (t0 + 0.32, (-18, 1)),
                       (t0 + 1.0, (-18, 1)), (t0 + 1.3, (-30, 0))], fmt="translate(0px,{}px);opacity:{}")
        return f'<g transform="translate({x} {y})"><g class="{c}" opacity="0">{d}</g></g>'

    action += damage("128", 6.3, KX + 40, G - 200)
    action += damage("256", 8.0, KX + 30, G - 200)
    action += damage("512", 9.25, KX + 40, G - 200)
    action += damage("9999", 13.55, KX - 10, G - 214, scale=7, color=GOLD)
    action += damage("MISS", 10.65, HX - 120, G - 136, scale=3, color="#cfd5ff")

    # ------------------------------------------------------------- the party
    alert = tl.show([(4.6, 5.4)])

    def member(char, x0, x_keys, y_keys, poses, head=128, extra=""):
        walk = poses.pop("walk")
        sprite = walker(tl, px, walk, poses, char=char)
        bubble = pixels(BUBBLE_ALERT, 4, 52, -head)
        inner = hopper(tl, y_keys, sprite + extra) + f'<g class="{alert}" opacity="0">{bubble}</g>'
        return f'<g transform="translate(0 {G})">' + mover(tl, x_keys, x0, inner) + "</g>"

    off = 920
    heart = [".KK.KK.", "KRRKRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]
    love = tl.smooth([(14.7, (0, 0)), (14.71, (0, 1)), (16.2, (-30, 1)), (16.6, (-40, 0))],
                     fmt="translate(0px,{}px);opacity:{}")
    purr = f'<g class="{love}" opacity="0">{pixels(heart, 5, 72, -80, pal=PAL)}</g>'
    action += member("cat", CX,
                     [(0, CX - 650), (4, CX), (8.7, CX), (9.1, 728), (9.6, 728), (10.05, CX), (17, CX),
                      (21.8, CX + off)],
                     [(8.7, 0), (8.8, -90), (8.9, -130), (9.0, -100), (9.1, 0), (9.6, 0), (9.72, -100),
                      (9.84, -130), (9.95, -90), (10.05, 0), (14.64, 0), (14.74, -20), (14.84, 0),
                      (15.2, 0), (15.3, -20), (15.4, 0)],
                     {"walk": [(0, 4), (17, 21.8)],
                      "idle": [(4, 8.7), (9.6, 14.6), (16.8, 17), (21.8, 22)],
                      "attack": [(8.7, 9.6)], "victory": [(14.6, 16.8)]}, head=74, extra=purr)
    # claw marks when the cat lands
    claw = "".join(f'<path fill="#ffffff" d="M{KX + 20 + k * 22} {G - 100}l6 0l26 60l-6 0z"/>' for k in range(3))
    action += f'<g class="{tl.show([(9.12, 9.38)])}" opacity="0">{claw}</g>'
    action += member("mage", MX,
                     [(0, MX - 650), (4, MX), (17, MX), (21.8, MX + off)],
                     [(14.62, 0), (14.72, -14), (14.82, 0)],
                     {"walk": [(0, 4), (17, 21.8)],
                      "idle": [(4, 7.3), (8.4, 14.6), (16.8, 17), (21.8, 22)],
                      "attack": [(7.3, 8.4)], "victory": [(14.6, 16.8)]})
    action += member("hero", HX,
                     [(0, HX - 650), (4, HX), (6.0, HX), (6.22, 690), (6.8, 690), (7.2, HX), (17, HX),
                      (21.8, HX + off)],
                     [(6.8, 0), (6.9, -26), (7.0, -34), (7.1, -26), (7.2, 0), (10.5, 0), (10.62, -40),
                      (10.72, -46), (10.82, -40), (10.95, 0), (14.6, 0), (14.7, -14), (14.8, 0)],
                     {"walk": [(0, 4), (17, 21.8)],
                      "idle": [(4, 6), (6.8, 13.0), (13.7, 14.6), (16.8, 17), (21.8, 22)],
                      "attack": [(6.0, 6.8)], "victory": [(13.0, 13.7), (14.6, 16.8)]})

    # ------------------------------------------------------ action labels
    for words, a, b in (("samidun: Slash", 5.9, 6.9), ("Macca: Star Bolt", 7.2, 8.4),
                        ("Black Cat: Pounce", 8.6, 9.7), ("BUG KING: Tackle", 10.25, 11.1)):
        lt, lw = text(words, 2, 0, 0, INK, shadow=SHADOW)
        action += (f'<g class="{tl.show([(a, b)])}" opacity="0">{window(22, 22, lw + 48, 52)}'
                   f'<g transform="translate(46 42)">{lt}</g></g>')

    # ------------------------------------------------------------ starfall
    for i in range(8):
        a = 13.0 + i * 0.06
        tx = KX + 10 + (i * 37) % 130
        c = tl.smooth([(a, (0, 0, 0)), (a + 0.01, (0, 0, 1)), (a + 0.38, (-260, 430, 1)), (a + 0.39, (-260, 430, 0))],
                      fmt="translate({}px,{}px);opacity:{}")
        trail = "".join(f'<rect x="{6 + k * 12}" y="{-6 - k * 18}" width="8" height="8" fill="#fff3b0" '
                        f'opacity="{0.7 - k * 0.2:.1f}"/>' for k in range(3))
        action += (f'<g transform="translate({tx + 260} {G - 60 - 430})"><g class="{c}" opacity="0">'
                   f'{trail}{pixels(STAR, 6, -21, -21, pal=PAL, anchor_bottom=False)}</g></g>')

    # flashes: the battle start and the big hit
    fl = tl.smooth([(5.4, (0,)), (5.47, (0.28,)), (5.57, (0,)), (5.67, (0.28,)), (5.77, (0,)),
                    (13.42, (0,)), (13.5, (0.4,)), (13.7, (0,))], prop="opacity")
    action += f'<rect class="{fl}" width="{W}" height="{H}" fill="#ffffff" opacity="0"/>'

    quake = tl.smooth([(4.55, (0, 0)), (4.6, (0, 6)), (4.66, (0, -4)), (4.72, (0, 3)), (4.8, (0, 0)),
                       (10.7, (0, 0)), (10.75, (6, 0)), (10.82, (-6, 0)), (10.9, (3, 0)), (10.97, (0, 0)),
                       (13.45, (0, 0)), (13.5, (-8, 4)), (13.57, (8, -4)), (13.64, (-5, 3)), (13.72, (4, 0)),
                       (13.8, (0, 0))], fmt="translate({}px,{}px)")

    # victory window
    vic = tl.smooth([(14.75, (0.6, 0)), (14.9, (1.05, 1)), (15.0, (1, 1)), (16.7, (1, 1)), (16.9, (0.9, 0))],
                    fmt="scale({});opacity:{}")
    vt, vw = outlined_text("VICTORY!", 4, 0, 0, GOLD, outline=SHADOW)
    l2, l2w = text("BUG KING defeated   +9999 EXP", 2, 0, 0, INK, shadow=SHADOW)
    ww = max(vw, l2w) + 56
    wx, wy = 700, G - 130
    action += (f'<g class="{vic} org-c" opacity="0">{window(wx, wy, ww, 96)}'
               f'<g transform="translate({wx + (ww - vw) / 2} {wy + 22})">{vt}</g>'
               f'<g transform="translate({wx + (ww - l2w) / 2} {wy + 62})">{l2}</g></g>')

    # ------------------------------------------------------- anime cut-in
    by, bh = 112, 150
    lines = "".join(f'<rect class="spd" style="animation-delay:-{rnd.uniform(0, .4):.2f}s" x="{rnd.randrange(0, W)}" '
                    f'y="{by + 8 + rnd.randrange(0, bh - 16, 4)}" width="{rnd.choice((120, 180, 260))}" height="3" '
                    f'fill="#ffffff" opacity=".35"/>' for _ in range(18))
    stripes = "".join(f'<path fill="#5a35b8" opacity=".35" d="M{x} {by + bh}l60 -{bh}h40l-60 {bh}z"/>'
                      for x in range(-60, W + 60, 140))
    def frame(x, face, pal):
        return (f'<rect x="{x - 8}" y="{by + 12}" width="128" height="128" fill="#0b0d26"/>'
                f'<rect x="{x - 4}" y="{by + 16}" width="120" height="120" fill="#e9edff"/>'
                f'<rect x="{x}" y="{by + 20}" width="112" height="112" fill="#2b3a9e"/>'
                f'{pixels(face, 7, x, by + 20, anchor_bottom=False, pal=pal)}')
    slide = tl.smooth([(11.5, (300,)), (11.72, (0,))], fmt="translate({}px,0px)")
    slide2 = tl.smooth([(11.6, (300,)), (11.82, (0,))], fmt="translate({}px,0px)")
    port = f'{frame(112, PORTRAIT, PAL)}</g><g class="{slide2}">{frame(252, MACCA_PORTRAIT, MAGE_PAL)}'
    t1, _ = text("DUO ART: samidun + Macca", 3, 410, by + 30, "#cfc8ff", shadow=SHADOW)
    t2, _ = outlined_text("STARFALL!", 8, 410, by + 66, GOLD, outline="#2a1840")
    band = tl.smooth([(11.39, (W, 0)), (11.4, (W, 1)), (11.6, (0, 1)), (12.8, (0, 1)), (13.0, (-W, 1)),
                      (13.01, (-W, 0))], fmt="translate({}px,0px);opacity:{}")
    cutin = (f'<g class="{band}" transform="translate({W} 0)" opacity="0">'
             f'<rect x="0" y="{by}" width="{W}" height="{bh}" fill="url(#band)"/>{stripes}{lines}'
             f'<rect x="0" y="{by}" width="{W}" height="5" fill="{GOLD}"/>'
             f'<rect x="0" y="{by + bh - 5}" width="{W}" height="5" fill="{GOLD}"/>'
             f'<g class="{slide}">{port}</g>{t1}{t2}</g>')

    body = (f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'<g class="{quake}">{scenery}{action}</g>{cutin}</g>')

    extra = (".org-b{transform-box:fill-box;transform-origin:50% 100%}"
             ".org-l{transform-box:fill-box;transform-origin:0 50%}"
             ".org-c{transform-box:fill-box;transform-origin:50% 50%}"
             "@keyframes tw{0%{opacity:1}50%{opacity:.15}}.tw{animation:tw 2.6s step-end infinite}"
             "@keyframes cl{from{transform:translateX(0)}to{transform:translateX(1300px)}}"
             ".cl{animation:cl 90s linear infinite}"
             "@keyframes br{0%{transform:scale(1,1)}50%{transform:scale(1.03,.96)}}"
             ".breathe{animation:br .9s steps(2) infinite}"
             "@keyframes spd{from{transform:translateX(0)}to{transform:translateX(-1400px)}}"
             ".spd{animation:spd .45s linear infinite}")
    svg = svg_doc(W, H, body, "samidun",
                  "Pixel-art night battle. samidun (a swordsman with black hair and glasses), Macca "
                  "(a star mage with long black hair) and their black cat fight a crowned purple slime "
                  "called BUG KING. Each takes a turn, the two call down a duo special named STARFALL "
                  "for 9999 damage, and the party cheers VICTORY before walking on.",
                  defs=defs + WINDOW_DEFS, style=tl.css(extra))
    save("banner.svg", svg)


# ================================================================ dialog ===

def dialog():
    W, H = 1200, 308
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
        "I'm a software & UI/UX engineer at Taiwan Mobile.",
        "Computer Science at BINUS, now on my MBA there.",
        "I mix code with creative design to build things",
        "that feel good to use. Even little game worlds.",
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
    walk = [(0, 4.0), (6.6, 11.0)]
    still = lambda: {"idle": [(4.0, 6.6), (11.0, 12)]}
    for char, x in (("cat", 300), ("mage", 400), ("hero", 510)):
        sprite = walker(tl, px, walk, still(), char=char)
        xs = [(0, x - 650), (4.0, x), (6.6, x), (11.0, x + 1000), (12, x + 1000)]
        body += f'<g transform="translate(0 {G})">' + mover(tl, xs, x, sprite) + "</g>"

    # BUG follows, hopping
    sx = [(0, -440), (4.3, 210), (6.9, 210), (11.3, 1230), (12, 1230)]
    hops = [(0, (0,))]
    for k in range(16):
        t = k * 0.25
        if t >= 4.0:
            break
        hops += [(t + 0.125, (-14,)), (t + 0.25, (0,))]
    hops += [(4.3, (0,)), (4.6, (-24,)), (4.9, (0,)), (5.2, (-24,)), (5.5, (0,)), (6.9, (0,))]
    t = 6.9
    while t < 11.3:
        hops += [(t + 0.125, (-14,)), (t + 0.25, (0,))]
        t += 0.25
    hop = tl.smooth(hops, fmt="translate(0px,{}px)")
    slime = f'<g class="{hop}">{pixels(SLIME, px)}</g>'
    heart = [".KK.KK.", "KRRKRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]
    hs = tl.smooth([(4.5, (0, 0)), (4.55, (0, 1)), (5.6, (-22, 1)), (6.0, (-30, 0))],
                   fmt="translate(0px,{}px);opacity:{}")
    slime += f'<g class="{hs}" opacity="0">{pixels(heart, 4, 10, -48)}</g>'
    body += f'<g transform="translate(0 {G})">' + mover(tl, sx, 210, slime) + "</g>"

    mt, mw = text("BUG joined your party!", 2, 0, 0, INK, shadow=SHADOW)
    ww = mw + 48
    pop = tl.smooth([(4.4, (0.6, 0)), (4.55, (1.05, 1)), (4.65, (1, 1)), (6.4, (1, 1)), (6.6, (0.9, 0))],
                    fmt="scale({});opacity:{}")
    body += (f'<g class="{pop} org-c" opacity="0">{window(640, 34, ww, 56)}'
             f'<g transform="translate({640 + 24} {34 + 22})">{mt}</g></g>')
    extra = ".org-c{transform-box:fill-box;transform-origin:50% 50%}"
    svg = svg_doc(W, H, body, "BUG joined your party",
                  "samidun, Macca and the black cat walk across the page with the purple slime BUG hopping behind. "
                  "They stop, a heart pops up, and a window says: BUG joined your party!",
                  defs=WINDOW_DEFS, style=tl.css(extra))
    save("party.svg", svg)


# ================================================================= chest ===

ITEMS = [
    ("React.js", "#61dafb", "Front-end apps at work, with solid API integration."),
    ("JavaScript", "#f7df1e", "The language behind most of what I ship."),
    ("TypeScript", "#3178c6", "Keeps a 3D cartoon island from falling apart."),
    ("TanStack Query", "#ff4154", "Data fetching, caching and sync, done right."),
    ("CSS", "#7c8cff", "Pixel-perfect layouts. Yes, this is all CSS too."),
    ("UI/UX Design", "#ff9ad5", "User flows, wireframes and polished screens."),
    ("QA Automation", "#7ee787", "Find the bugs before the players do."),
    ("Code Review", "#ffb86b", "A second pair of eyes on every pull request."),
    ("SwiftUI", "#f05138", "Native Mac and iPhone apps: ponyhub, Keebs, Duit."),
    ("Three.js", "#e8e8e8", "WebGL worlds: Ballyhoo Island and Neon Highway."),
    ("Web Audio", "#ffb000", "Every sound synthesized live. No audio files."),
    ("Python", "#ffd43b", "Turns WhatsApp order chats into ledgers."),
    ("Supabase", "#3ecf8e", "Databases with row-level security."),
    ("Claude Code", "#d97757", "Building partner. wa-ledger is a plugin for it."),
]


def chest():
    W, H, G = 1200, 350, 336
    T = 16
    tl = Timeline(T, "c")
    px = 5
    body = grass_line(W, G, 7)

    # chest
    shut = tl.smooth([(0, (1,)), (2.55, (1,)), (2.56, (0,)), (15.2, (0,)), (15.21, (1,))], prop="opacity")
    opened = tl.smooth([(2.55, (0,)), (2.56, (1,)), (14.8, (1,)), (15.2, (0,))], prop="opacity")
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
    hero = walker(tl, px, [(0, 2.2)], {"idle": [(2.2, 2.8), (4.8, 16)], "victory": [(2.8, 4.8)]})
    fade = tl.smooth([(14.8, (1,)), (15.2, (0,)), (15.99, (0,)), (16, (1,))], prop="opacity")
    xs = [(0, -100), (2.2, 150), (16, 150)]
    body += f'<g transform="translate(0 {G})"><g class="{fade}">' + mover(tl, xs, 150, hero) + "</g></g>"

    # inventory window
    ROWS = (len(ITEMS) + 1) // 2
    wx, wy, ww, wh = 440, 6, 750, 108 + ROWS * 30
    body += window(wx, wy, ww, wh)
    t, _ = text("INVENTORY", 3, wx + 34, wy + 28, GOLD, shadow=SHADOW)
    body += t
    col_x = (wx + 82, wx + 410)
    row_y = [wy + 70 + i * 30 for i in range(ROWS)]
    slots = []
    for i, (name, color, _) in enumerate(ITEMS):
        x, y = col_x[i // ROWS], row_y[i % ROWS]
        slots.append((x, y))
        g = ["..K..", ".KcK.", "KcccK", ".KcK.", "..K.."]
        body += pixels(g, 3, x, y + 3, pal={"K": SHADOW, "c": color}, anchor_bottom=False)
        nt, _ = text(name, 3, x + 26, y, INK, shadow=SHADOW)
        body += nt
    body += f'<rect x="{wx + 24}" y="{wy + 70 + ROWS * 30}" width="{ww - 48}" height="3" fill="#8f9be8" opacity=".6"/>'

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
        dt, dw = text(desc, 2, wx + 34, wy + 82 + ROWS * 30, "#cfd5ff", shadow=SHADOW)
        assert dw < ww - 60, desc
        body += f'<g class="{cls}"{"" if i == 0 else " opacity=\"0\""}>{dt}</g>'

    svg = svg_doc(W, H, body, "Inventory",
                  "The hero opens a treasure chest. An inventory window lists my skills and tools: "
                  + ", ".join(n for n, _, _ in ITEMS) + ".",
                  defs=WINDOW_DEFS, style=tl.css())
    save("inventory.svg", svg)



# =========================================================== achievement ===

TROPHY = [
    "..KKKKKKKKK..",
    "KKKYYYYYWYKKK",
    "KYKYYYYYWYKYK",
    "KYKYYYYYYYKYK",
    "KKKYYYYYYYKKK",
    "..KoYYYYYYK..",
    "...KoYYYYK...",
    "....KKoKK....",
    ".....KYK.....",
    ".....KYK.....",
    "...KKKKKKK...",
    "...KoooooK...",
    "...KKKKKKK...",
]
TROPHY_PAL = {"K": "#2a1840", "Y": "#ffd25e", "W": "#fff7d6", "o": "#c98a1e"}


def achievement():
    W, H, G = 1200, 186, 172
    T = 10
    tl = Timeline(T, "a")
    px = 5
    body = grass_line(W, G, 11)

    # the hero walks in, cheers when the toast pops, then waits
    hero = walker(tl, px, [(0, 1.8)], {"idle": [(1.8, 2.4), (4.8, T)], "victory": [(2.4, 4.8)]})
    fade = tl.smooth([(9.3, (1,)), (9.6, (0,)), (9.99, (0,)), (10, (1,))], prop="opacity")
    xs = [(0, -100), (1.8, 150), (T, 150)]
    body += f'<g transform="translate(0 {G})"><g class="{fade}">' + mover(tl, xs, 150, hero) + "</g></g>"

    # the toast
    wx, wy, ww, wh = 320, 8, 860, 150
    toast = window(wx, wy, ww, wh)
    bob = ('<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
           'dur="0.8s" repeatCount="indefinite" calcMode="discrete"/>')
    toast += (f'<g transform="translate({wx + 34} {wy + 34})"><g>{bob}'
              f'{pixels(TROPHY, 6, 0, 0, pal=TROPHY_PAL, anchor_bottom=False)}</g></g>')
    for i, (dx, dy) in enumerate(((-14, -12), (78, -6), (84, 66), (-16, 70))):
        tw = tl.show([(2.6 + i * 0.35 + k * 1.4, 3.1 + i * 0.35 + k * 1.4) for k in range(5)])
        x, y = wx + 34 + dx, wy + 34 + dy
        toast += (f'<g class="{tw}" opacity="0"><path fill="#fff7d6" '
                  f'd="M{x + 4} {y}h4v4h4v4h-4v4h-4v-4h-4v-4h4z"/></g>')
    tx = wx + 150
    lines = [
        ("ACHIEVEMENT UNLOCKED!", 3, GOLD, wy + 26),
        ("Paper presented at AIRoSIP 2026", 3, INK, wy + 62),
        ("Indonesian Hoax News Detection Using Gradient Boosting", 2, "#cfd5ff", wy + 98),
        ("with Local Interpretable Explanations", 2, "#cfd5ff", wy + 120),
    ]
    for s_, sc, col, y in lines:
        t_, w_ = text(s_, sc, tx, y, col, shadow=SHADOW)
        assert tx + w_ < wx + ww - 24, s_
        toast += t_
    pop = tl.smooth([(0, (-24, 0)), (2.0, (-24, 0)), (2.3, (0, 1)), (9.2, (0, 1)), (9.5, (-24, 0)), (T, (-24, 0))],
                    fmt="translate(0px,{}px);opacity:{}")
    body += f'<g class="{pop}">{toast}</g>'

    svg = svg_doc(W, H, body, "Achievement unlocked",
                  "A trophy pops up in an RPG window: Achievement unlocked! Paper presented at AIRoSIP 2026: "
                  "Indonesian Hoax News Detection Using Gradient Boosting with Local Interpretable Explanations.",
                  defs=WINDOW_DEFS, style=tl.css())
    save("achievement.svg", svg)


# ================================================================== camp ===

def camp():
    W, H, G = 1200, 230, 214
    T = 10
    tl = Timeline(T, "s")
    px = 5
    body = grass_line(W, G, 11)
    defs = WINDOW_DEFS + ('<radialGradient id="glow"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/>'
                          '<stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>'
                          '<radialGradient id="cglow"><stop offset="0" stop-color="#6fe3ff" stop-opacity=".5"/>'
                          '<stop offset="1" stop-color="#6fe3ff" stop-opacity="0"/></radialGradient>')
    body += '<ellipse class="flk" cx="420" cy="190" rx="240" ry="80" fill="url(#glow)"/>'

    seat = ["KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK", "KNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNK",
            "KnNNNnNNNNNnNNNNnNNNNNnNNNNnNNNNnK", "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK"]
    body += pixels(seat, 5, 130, G)

    pal_c, sp_c = CHARS["cat"]
    pal_h, sp_h = CHARS["hero"]
    pal_m, sp_m = CHARS["mage"]
    # the cat is curled up asleep on the log
    body += f'<g transform="translate(140 {G - 20})">{pixels(sp_c["sit"], px, pal=pal_c)}</g>'
    # the hero nods off
    awake = tl.show([(0, 3.5)])
    asleep = tl.show([(3.5, 10)])
    body += (f'<g transform="translate(250 {G - 20})"><g class="{awake}">{pixels(sp_h["sit"], px, pal=pal_h)}</g>'
             f'<g class="{asleep}" opacity="0">{pixels(sp_h["sleep"], px, pal=pal_h)}</g></g>')
    # the mage sits across the fire, facing the others
    mw = len(sp_m["sit"][0]) * px
    body += (f'<g transform="translate({470 + mw} {G}) scale(-1 1)">'
             f'{pixels(sp_m["sit"], px, pal=pal_m, oy=0)}</g>')
    body += pixels(["KKKKKKKKKKKKKKKK", "KNNNNNNNNNNNNNNK", "KKKKKKKKKKKKKKKK"], 5, 470, G)

    # Zzz
    for i, (x, d) in enumerate(((216, 0.2), (216, 1.9), (322, 4.0), (322, 5.6), (322, 7.2))):
        z = tl.smooth([(d, (0, 0, 0)), (d + 0.05, (0, 0, 1)), (d + 1.8, (24, -46, 0))],
                      fmt="translate({}px,{}px);opacity:{}")
        zt, _ = text("z" if i % 2 == 0 else "Z", 3 if i % 2 == 0 else 4, 0, 0, "#cfd5ff", shadow=SHADOW)
        zy = G - 100 if x < 300 else G - 132
        body += f'<g transform="translate({x} {zy})"><g class="{z}" opacity="0">{zt}</g></g>'

    # campfire
    body += pixels(LOGS, 5, 395, G)
    body += (f'<g class="fa">{pixels(FLAME_A, 5, 400, G - 14)}</g>'
             f'<g class="fb" opacity="0">{pixels(FLAME_B, 5, 400, G - 14)}</g>')
    for dx, dur, delay in ((0, 1.6, 0), (14, 1.9, 0.6), (-10, 2.2, 1.1), (6, 1.7, 1.5)):
        body += (f'<rect class="spk" style="animation-duration:{dur}s;animation-delay:-{delay}s" '
                 f'x="{425 + dx}" y="{G - 60}" width="5" height="5" fill="#ffd23f"/>')

    # save crystal
    body += '<ellipse class="cg" cx="636" cy="140" rx="50" ry="50" fill="url(#cglow)"/>'
    body += f'<g class="bob">{pixels(CRYSTAL, 5, 616, 176)}</g>'
    body += f'<rect x="622" y="{G - 6}" width="28" height="5" fill="#000" opacity=".25"/>'

    wx, wy, ww, wh = 700, 26, 480, 166
    body += window(wx, wy, ww, wh)
    t1, _ = text("SAVE POINT", 3, wx + 34, wy + 28, GOLD, shadow=SHADOW)
    t2, _ = text("Thanks for visiting, traveler.", 2, wx + 34, wy + 70, INK, shadow=SHADOW)
    t3, _ = text("Your progress has been saved.", 2, wx + 34, wy + 96, INK, shadow=SHADOW)
    t4, _ = text("Press    to continue.", 2, wx + 34, wy + 122, INK, shadow=SHADOW)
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
                  "The party rests around a campfire next to a floating save crystal: the black cat "
                  "curled up asleep, samidun dozing off, Macca keeping watch. A window says: SAVE POINT. "
                  "Thanks for visiting, traveler. Your progress has been saved. Press star to continue.",
                  defs=defs, style=tl.css(extra))
    save("savepoint.svg", svg)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print("Building scenes:")
    banner()
    dialog()
    achievement()
    party()
    chest()
    camp()
