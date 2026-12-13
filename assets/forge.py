#!/usr/bin/env python3
"""Builds the animated SVG panels used by README.md.

Edit the words below, then run:  python assets/forge.py
Stdlib only. Images come from assets/art (public-domain works, see assets/art/CREDITS.md) and are
embedded, because GitHub shows SVGs as images that cannot load other files.

Design pass follows unslop by Damir Sokolovsky (@heydamir), CC BY 4.0: one neutral ramp, three text
roles, one rare accent, no gradient text, no glows, no uppercase tracked labels, no italic. All motion
is real art moving (camera drift, Friedrich's own fog, Van Gogh's sky) or text being written and lit.
"""
import base64
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
ART = HERE / "art"

INK, SURFACE, RAISED = "#07070a", "#0f0f13", "#19191e"
PRIMARY, SECONDARY, MUTED = "#ece7dd", "#a8a297", "#8a857b"
ACCENT = "#c9a15e"  # candle gold, used once or twice in the whole profile
DISPLAY = "'Cinzel','Trajan Pro','Cormorant SC',Georgia,serif"  # headlines only
SANS = "'Instrument Sans','Inter','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Mono',Consolas,'SF Mono',Menlo,monospace"
EASE = "cubic-bezier(.22,1,.36,1)"

BASE_CSS = f"""
.kb{{transform-box:fill-box;transform-origin:center;animation:kb 26s ease-in-out infinite alternate}}
@keyframes kb{{from{{transform:scale(1) translate(0,0)}}to{{transform:scale(1.1) translate(-2.5%,-1.5%)}}}}
.enter{{animation:enter 600ms {EASE} both}}
@keyframes enter{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.wv{{animation:wv 7s ease-in-out infinite}}
@keyframes wv{{0%,100%{{fill-opacity:1}}7%{{fill-opacity:.3}}16%{{fill-opacity:1}}}}
.ty{{animation:ty 600ms linear both}}
@keyframes ty{{from{{fill-opacity:0}}to{{fill-opacity:1}}}}
.mist{{mix-blend-mode:screen}}
.driftA{{animation:driftA 34s ease-in-out infinite alternate}}
@keyframes driftA{{from{{transform:translateX(-420px)}}to{{transform:translateX(0)}}}}
.driftB{{animation:driftB 23s ease-in-out infinite alternate}}
@keyframes driftB{{from{{transform:translateX(0)}}to{{transform:translateX(-420px)}}}}
.sweep{{animation:sweep 13s linear infinite}}
@keyframes sweep{{from{{transform:translateX(-600px)}}to{{transform:translateX(1800px)}}}}
.draw{{stroke-dasharray:1;animation:draw 7s {EASE} infinite}}
@keyframes draw{{0%{{stroke-dashoffset:1}}30%,72%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def attr(s):
    return escape(s, {'"': "&quot;"})


def data(name):
    return "data:image/jpeg;base64," + base64.b64encode((ART / f"{name}.jpg").read_bytes()).decode()


def text(x, y, s, size, color=PRIMARY, family=SANS, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def letters(x, y, s, size, cls, step, delay=0.0, color=PRIMARY, family=SANS, weight=400, anchor="start", dur=None):
    """Text split into one tspan per letter, each animated a little after the last."""
    spans = "".join(f'<tspan class="{cls}" style="animation-delay:{delay + i * step:.3f}s'
                    f'{f";animation-duration:{dur}s" if dur else ""}">{escape(c)}</tspan>' for i, c in enumerate(s))
    return (f'<text xml:space="preserve" x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{spans}</text>')


def fade(id_, stops, x2="1", y2="0"):
    s = "".join(f'<stop offset="{o}" stop-color="{INK}" stop-opacity="{a}"/>' for o, a in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


LIGHT = ('<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


def beam(h, dur=13, delay=0):
    """Moonlight crossing the picture."""
    return (f'<g class="mist"><rect class="sweep" style="animation-duration:{dur}s;animation-delay:{delay}s" x="0" y="-40" '
            f'width="360" height="{h + 80}" fill="url(#beam)" transform="skewX(-18)"/></g>')


def mist(y, w, opacity=(.4, .28)):
    """Two layers of Friedrich's own fog drifting past each other."""
    return (f'<g class="mist" opacity="{opacity[0]}"><use class="driftA" href="#fog" x="0" y="{y}"/></g>'
            f'<g class="mist" opacity="{opacity[1]}"><use class="driftB" href="#fog" x="0" y="{y + 40}"/></g>')


FOG = f'<image id="fog" href="{data("fog")}" width="1600" height="400" preserveAspectRatio="none"/>' if (ART / "fog.jpg").exists() else ""


def frame(w, h, r):
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r - .5}" fill="none" stroke="{PRIMARY}" stroke-opacity=".1"/>'


def svg(name, w, h, body, label, css="", defs="", r=16):
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
           f'aria-label="{attr(label)}"><title>{escape(label)}</title><style>{BASE_CSS}{css}</style>'
           f'<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>{defs}</defs>'
           f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="{SURFACE}"/>{body}</g>{frame(w, h, r)}</svg>')
    (HERE / f"{name}.svg").write_text(doc, encoding="utf-8")
    print(f"built {name}.svg  {len(doc) // 1024} KB")


def sky_band(name, w, h, opacity=1.0, dur=40):
    """Van Gogh's sky, two copies panning against each other so the swirls seem to turn."""
    return (f'<image id="sky" href="{data(name)}" width="{w * 1.25:.0f}" height="{h}" preserveAspectRatio="xMidYMid slice"/>',
            f'<g opacity="{opacity}"><use class="pan" style="animation-duration:{dur}s" href="#sky"/>'
            f'<g class="mist" opacity=".35" transform="translate(0 {-h * .1:.0f}) scale(1.2)">'
            f'<use class="pan rev" style="animation-duration:{dur * .7:.0f}s" href="#sky"/></g></g>',
            ".pan{animation:pan 40s ease-in-out infinite alternate}.rev{animation-direction:alternate-reverse}"
            "@keyframes pan{to{transform:translateX(-%dpx)}}" % (w * .25))


# ---------------------------------------------------------------- hero: Doré's rider before the castle

PHRASES = ["Draw a box in the air. Pinch, and it comes alive",
           "Ten shaders, written by hand, running in your browser",
           "One click, and a whole Windows desktop changes its skin",
           "Open a portal between your hands. Twist to change what is inside"]


def hero():
    W, H = 1200, 600
    css = """.ph{opacity:0;animation:ph 24s linear infinite}
@keyframes ph{0%{opacity:1}23%{opacity:1}25%,100%{opacity:0}}
.ph .ty{animation:pty 24s linear infinite both}
@keyframes pty{0%{fill-opacity:0}.3%,100%{fill-opacity:1}}
@media (prefers-reduced-motion:reduce){.p0{opacity:1}}"""
    defs = FOG + LIGHT + fade("left", ((0, .88), (.38, .62), (.62, 0))) + fade("low", ((.7, 0), (1, .7)), x2="0", y2="1")
    phrases = "".join(
        f'<g class="ph p{i}" style="animation-delay:{i * 6}s">'
        + letters(64, 328, p, 18, "ty", .035, delay=i * 6)
        + "</g>" for i, p in enumerate(PHRASES))
    body = "".join([
        f'<image class="kb" href="{data("hero")}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>',
        mist(330, W, (.32, .22)), beam(H),
        f'<rect width="{W}" height="{H}" fill="url(#left)"/><rect width="{W}" height="{H}" fill="url(#low)"/>',
        f'<g class="enter">{letters(64, 200, "Aryan Gothwal", 60, "wv", .08, delay=1, family=DISPLAY, weight=500)}</g>',
        f'<g class="enter" style="animation-delay:80ms">{text(64, 244, "Hand-tracked interfaces and real-time shaders,", 20, SECONDARY)}'
        f'{text(64, 272, "plus desktop and Android apps", 20, SECONDARY)}</g>',
        f'<line class="draw" pathLength="1" x1="64" y1="300" x2="460" y2="300" stroke="{PRIMARY}" stroke-opacity=".25"/>',
        phrases,
        text(64, 568, "Gustave Doré, Idylls of the King, 1868", 12, MUTED),
    ])
    svg("hero", W, H, body, "Aryan Gothwal: hand-tracked interfaces and real-time shaders, plus desktop and Android apps. "
        "Background: Gustave Doré's engraving of a lone rider before a castle.", css, defs)


# ---------------------------------------------------------------- section headers: bands of the Starry Night

def header(name, title, sub, sky):
    W, H = 900, 120
    img, layers, css = sky_band(f"sky-{sky}", W, H)
    defs = img + fade("mid", ((0, .4), (.5, .8), (1, .4)))
    half = len(sub) * 3.7 + 24
    body = "".join([
        layers, f'<rect width="{W}" height="{H}" fill="url(#mid)"/>',
        letters(450, 64, title, 28, "wv", .09, family=DISPLAY, weight=500, anchor="middle"),
        text(450, 92, sub, 14, SECONDARY, anchor="middle"),
        f'<line class="draw" pathLength="1" x1="{450 - half:.0f}" y1="87" x2="{450 - half - 150:.0f}" y2="87" stroke="{PRIMARY}" stroke-opacity=".3"/>',
        f'<line class="draw" pathLength="1" x1="{450 + half:.0f}" y1="87" x2="{450 + half + 150:.0f}" y2="87" stroke="{PRIMARY}" stroke-opacity=".3"/>',
    ])
    svg(name, W, H, body, f"{title}: {sub}", css, defs, r=12)


# ---------------------------------------------------------------- about: Dürer's knight

ABOUT = ["I build software you can see and touch: interfaces you steer with",
         "your bare hands, GPU shaders written line by line, a Rust app that",
         "re-skins a whole Windows desktop in one click, and Android apps."]
LEDGER = [("Current project", "Rice Studio, one-click Windows theming in Rust"),
          ("Latest release", "Pinch-Box, hand-tracked GPU effects in the browser"),
          ("Drawn to", "Computer vision, real-time graphics, motion in UI")]


def about():
    W, H = 900, 320
    css = """.row{animation:row 9s ease-in-out infinite}
@keyframes row{0%,100%{fill:#a8a297}8%,26%{fill:#ece7dd}34%{fill:#a8a297}}"""
    defs = FOG + fade("edge", ((.55, 0), (1, 1))) + '<clipPath id="pic"><rect width="256" height="320"/></clipPath>'
    x, t0 = 296, .5
    para, k = [], 0
    for i, s in enumerate(ABOUT):  # the paragraph writes itself once, letter by letter
        para.append(letters(x, 112 + i * 28, s, 17, "ty", .012, delay=t0 + k * .012))
        k += len(s)
    body = "".join([
        f'<g clip-path="url(#pic)"><image class="kb" style="animation-duration:20s" href="{data("about")}" width="256" '
        f'height="{H}" preserveAspectRatio="xMidYMid slice"/>{mist(170, W, (.3, .2))}'
        f'<rect width="256" height="{H}" fill="url(#edge)" opacity=".9"/></g>',
        f'<g class="enter">{letters(x, 72, "I am Aryan Gothwal", 28, "wv", .08, delay=1.5, family=DISPLAY, weight=500)}</g>',
        "".join(para),
        f'<line class="draw" pathLength="1" x1="{x}" y1="196" x2="{W - 40}" y2="196" stroke="{PRIMARY}" stroke-opacity=".18"/>',
        "".join(f'<g class="enter" style="animation-delay:{t0 + k * .012 + i * .1:.2f}s">{text(x, 228 + i * 28, a, 13, MUTED)}'
                f'<text class="row" style="animation-delay:{i * 3}s" x="{x + 136}" y="{228 + i * 28}" font-family="{SANS}" '
                f'font-size="15" fill="{SECONDARY}">{escape(b)}</text></g>' for i, (a, b) in enumerate(LEDGER)),
        text(24, 304, "Albrecht Dürer, 1513", 12, MUTED),
    ])
    svg("about", W, H, body, "I am Aryan Gothwal. " + " ".join(ABOUT) + " "
        + " ".join(f"{a}: {b}." for a, b in LEDGER), css, defs)


# ---------------------------------------------------------------- project cards: names only

NUMERALS = ["I", "II", "III", "IV", "V", "VI"]


def card(i, slug, title, desc, stack, tag=""):
    W, H = 440, 232
    css = """.glow{animation:glow 8s ease-in-out infinite}
@keyframes glow{0%,100%{fill:#8a857b}10%,22%{fill:#ece7dd}32%{fill:#8a857b}}
.lamp{animation:lamp 18s ease-in-out infinite alternate}
@keyframes lamp{from{transform:translate(-120px,30px)}to{transform:translate(360px,-20px)}}"""
    defs = ('<radialGradient id="lamp"><stop offset="0" stop-color="#ece7dd" stop-opacity=".07"/>'
            '<stop offset="1" stop-color="#ece7dd" stop-opacity="0"/></radialGradient>')
    items = stack.split(" · ")
    stack_t = (f'<text xml:space="preserve" x="24" y="208" font-family="{MONO}" font-size="12" fill="{MUTED}">'
               + '<tspan fill="#4a4a52"> · </tspan>'.join(
                   f'<tspan class="glow" style="animation-delay:{i * .6 + j * 1.2:.1f}s">{escape(s)}</tspan>' for j, s in enumerate(items))
               + "</text>")
    underline = min(392, round(len(title) * 21))
    body = "".join([
        f'<ellipse class="lamp" style="animation-delay:{-i * 3}s" cx="120" cy="110" rx="220" ry="140" fill="url(#lamp)"/>',
        text(24, 44, NUMERALS[i], 14, MUTED, family=DISPLAY),
        text(416, 44, tag, 12, ACCENT, anchor="end") if tag else "",
        letters(24, 92, title, 32, "wv", .09, delay=i * .5, family=DISPLAY, weight=500),
        f'<line class="draw" style="animation-delay:{i * .5}s" pathLength="1" x1="24" y1="108" x2="{24 + underline}" y2="108" '
        f'stroke="{PRIMARY}" stroke-opacity=".3"/>',
        "".join(text(24, 140 + k * 22, s, 15, SECONDARY) for k, s in enumerate(wrap(desc, 50)[:3])),
        stack_t,
    ])
    svg(f"card-{slug}", W, H, body, f"{title}: {desc} Built with {stack}.", css, defs)


# ---------------------------------------------------------------- stack and links

ROWS = [("Languages", ["Rust", "Kotlin", "Python", "TypeScript", "JavaScript"]),
        ("Graphics and vision", ["WebGL2", "GLSL", "WGSL", "OpenGL", "MediaPipe"]),
        ("Platforms", ["Windows", "macOS", "Android", "Slint", "Cloudflare Pages", "D1"])]


def arsenal():
    W, H = 900, 216
    img, layers, css = sky_band("sky-4", W, H, opacity=.16, dur=50)
    css += """.chip{animation:chip 9s ease-in-out infinite}
@keyframes chip{0%,100%{stroke-opacity:.1;fill:#19191e}6%,14%{stroke-opacity:.5;fill:#26262c}22%{stroke-opacity:.1;fill:#19191e}}"""
    o, n = [layers], 0
    for j, (label, items) in enumerate(ROWS):
        y = 56 + j * 52
        row = [text(32, y + 5, label, 13, MUTED)]
        x = 208
        for it in items:
            w = round(len(it) * 7.6 + 24)
            row.append(f'<rect class="chip" style="animation-delay:{n * .35:.2f}s" x="{x}" y="{y - 14}" width="{w}" height="28" rx="6" '
                       f'fill="{RAISED}" stroke="{PRIMARY}" stroke-opacity=".1"/>' + text(x + w / 2, y + 5, it, 14, anchor="middle"))
            x += w + 8
            n += 1
        o.append(f'<g class="enter" style="animation-delay:{j * 80}ms">{"".join(row)}</g>')
    svg("arsenal", W, H, "".join(o), "; ".join(f"{l}: {', '.join(i)}" for l, i in ROWS), css, img)


def button(name, label, sub, sky):
    W, H = 280, 56
    img, layers, css = sky_band(f"sky-{sky}", W, H, opacity=.22, dur=30)
    css += ".nudge{animation:nudge 2.4s ease-in-out infinite}@keyframes nudge{0%,60%,100%{transform:none}30%{transform:translate(2px,-2px)}}"
    arrow = (f'<g transform="translate(244 20)"><g class="nudge" fill="none" stroke="{SECONDARY}" stroke-width="1.5" '
             f'stroke-linecap="round" stroke-linejoin="round"><path d="M4.7 11.3 11.3 4.7M4.7 4.7h6.6v6.6"/></g></g>')  # lucide arrow-up-right
    body = (f'<rect width="{W}" height="{H}" fill="{RAISED}"/>{layers}'
            + letters(20, 26, label, 15, "wv", .08, weight=500) + text(20, 42, sub, 13, MUTED) + arrow)
    svg(name, W, H, body, f"{label}: {sub}", css, img, r=10)


# ---------------------------------------------------------------- footer: Friedrich's wanderer

def footer():
    W, H = 1200, 400
    defs = FOG + LIGHT + fade("base", ((.55, 0), (1, .85)), x2="0", y2="1")
    body = "".join([
        f'<image class="kb" style="animation-duration:36s" href="{data("footer")}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>',
        mist(170, W, (.4, .3)), beam(H, 17, 4),
        f'<rect width="{W}" height="{H}" fill="url(#base)"/>',
        letters(32, 368, "Built in the dark, shipped to the light", 16, "wv", .05),
        text(W - 32, 368, "Art: Doré, Dürer, Van Gogh, Friedrich. Public domain", 12, MUTED, anchor="end"),
    ])
    svg("footer", W, H, body, "Caspar David Friedrich's Wanderer above the Sea of Fog. Built in the dark, shipped to the light.", defs=defs)


# ---------------------------------------------------------------- build everything

PROJECTS = [
    ("pinch-box", "Pinch-Box", "Draw a box in the air, pinch to lock it, and stack live GPU effects on your "
     "webcam. Ten hand-written shaders, all in the browser.", "JavaScript · WebGL2 · GLSL · MediaPipe", ""),
    ("rice-studio", "Rice Studio", "Re-themes a whole Windows desktop in one click: top bar, tiling windows, launcher, "
     "wallpapers, and a one-step undo.", "Rust · Slint · WGSL", "Work in progress"),
    ("portals", "Portals", "Open a portal between your hands and twist your wrists to change the world inside it. "
     "Six GPU effects, built for an IT exhibition.", "Python · OpenGL · GLSL · MediaPipe", ""),
    ("mihon-nova", "Mihon Nova", "My Android manga reader built on Mihon, with local recommendations, a cleaner UI "
     "and smooth theme motion.", "Kotlin · Android", ""),
    ("air-writing", "Air Writing Pro", "Write in mid-air with one finger. Gestures for every tool, rendering at your "
     "display's refresh rate, fully offline.", "TypeScript · Windows · macOS", ""),
    ("labpaper", "LabPaper", "Runs class tests in a school computer lab: a question bank, a live board of every PC, "
     "and MCQs that mark themselves.", "JavaScript · Cloudflare Pages · D1", ""),
]

if __name__ == "__main__":
    hero()
    about()
    arsenal()
    footer()
    for i, (n, t, s) in enumerate((("h-chronicle", "The chronicle", "About me"),
                                   ("h-relics", "Relics", "Selected projects"),
                                   ("h-arsenal", "Arsenal", "What I build with"),
                                   ("h-deeds", "Constellation of deeds", "My contributions, one square per day"),
                                   ("h-summon", "Summon me", "Where to find me"))):
        header(n, t, s, i)
    for i, p in enumerate(PROJECTS):
        card(i, *p)
    button("btn-github", "GitHub", "@BeastBoyyy", 1)
    button("btn-repos", "All repositories", "Every project, newest first", 3)
