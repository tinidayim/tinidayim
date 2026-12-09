"""Builds the animated fantasy SVGs for the GitHub profile README.
All text is converted to paths so it looks the same on every OS (SVGs shown via <img> cannot load fonts).
Needs macOS (system fonts) and: pip install fonttools pillow
Run from anywhere: python src/build.py   (writes ../assets/*.svg and src/avatar-512.png)"""
import base64, io, random, sys
from pathlib import Path
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

HERE = Path(__file__).parent
ART = HERE / "art"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent) / "assets"
OUT.mkdir(parents=True, exist_ok=True)
SUP = "/System/Library/Fonts/Supplemental/"
FONTS = {
    "title": TTFont(SUP + "Herculanum.ttf"),
    "caps": TTCollection(SUP + "Copperplate.ttc").fonts[2],
    "body": TTCollection(SUP + "Baskerville.ttc").fonts[0],
    "italic": TTCollection(SUP + "Baskerville.ttc").fonts[2],
}
rnd = random.Random(7)


def measure(font, text, size, spacing=0):
    f = FONTS[font]; cmap = f.getBestCmap(); hmtx = f["hmtx"]
    s = size / f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[32])][0] * s + spacing for c in text) - spacing


def text(font, txt, size, x, y, anchor="middle", spacing=0):
    """Return an SVG path 'd' for txt with its baseline at y."""
    f = FONTS[font]; cmap = f.getBestCmap(); gs = f.getGlyphSet(); hmtx = f["hmtx"]
    s = size / f["head"].unitsPerEm
    w = measure(font, txt, size, spacing)
    cx = x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
    pen = SVGPathPen(gs, ntos=lambda v: f"{round(v, 1):g}")
    for c in txt:
        g = cmap.get(ord(c), cmap[32])
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
        cx += hmtx[g][0] * s + spacing
    return pen.getCommands()


def wrap(font, txt, size, width):
    lines, cur = [], ""
    for word in txt.split():
        t = (cur + " " + word).strip()
        if measure(font, t, size) > width and cur:
            lines.append(cur); cur = word
        else:
            cur = t
    return lines + [cur]


def png(name, scale=1):
    im = Image.open(ART / name)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


GOLD = """<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff7d6"/><stop offset=".45" stop-color="#ffd36b"/>
  <stop offset=".75" stop-color="#d08a22"/><stop offset="1" stop-color="#7a4510"/></linearGradient>"""
GLOW = """<filter id="glow" x="-30%" y="-60%" width="160%" height="220%">
  <feGaussianBlur stdDeviation="{0}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""


def shine(id_, width, dur=5):
    return f"""<linearGradient id="{id_}" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="0;{width + 520};{width + 520}" keyTimes="0;.55;1" dur="{dur}s" repeatCount="indefinite"/></linearGradient>"""


def embers(n, w, h, colors, rmax=2.4):
    out = []
    for _ in range(n):
        x = rnd.uniform(0, w); r = rnd.uniform(.8, rmax); d = rnd.uniform(5, 12); delay = rnd.uniform(-12, 0)
        drift = rnd.uniform(-40, 40); c = rnd.choice(colors)
        out.append(f'<circle cx="{x:.0f}" cy="{h + 10}" r="{r:.1f}" fill="{c}" filter="url(#soft)">'
                   f'<animate attributeName="cy" from="{h + 10}" to="{rnd.uniform(-10, h * .3):.0f}" dur="{d:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="cx" values="{x:.0f};{x + drift:.0f};{x:.0f}" dur="{d:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;1;.8;0" dur="{d:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def stars(n, w, h):
    return "".join(
        f'<circle cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(0, h):.0f}" r="{rnd.uniform(.6, 1.6):.1f}" fill="#fff">'
        f'<animate attributeName="opacity" values=".1;1;.1" dur="{rnd.uniform(2, 5):.1f}s" begin="{rnd.uniform(-5, 0):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(n))


def corners(w, h, m=10, L=46, color="url(#gold)"):
    """Ornate gold corner brackets with a diamond at each corner."""
    out = []
    for sx, sy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        x = w - m if sx else m; y = h - m if sy else m
        dx = -1 if sx else 1; dy = -1 if sy else 1
        out.append(f'<path d="M{x},{y + dy * L} L{x},{y} L{x + dx * L},{y}" fill="none" stroke="{color}" stroke-width="2.5"/>'
                   f'<path d="M{x + dx * 6},{y + dy * (L - 14)} L{x + dx * 6},{y + dy * 6} L{x + dx * (L - 14)},{y + dy * 6}" fill="none" stroke="{color}" stroke-width="1" opacity=".7"/>'
                   f'<rect x="{x - 5}" y="{y - 5}" width="10" height="10" transform="rotate(45 {x} {y})" fill="#1a0f2e" stroke="{color}" stroke-width="2"/>')
    return "".join(out)


def magic_circle(cx, cy, r, color, dur=60, opacity=.35):
    ticks = "".join(
        f'<rect x="{cx - 1.5}" y="{cy - r - 9}" width="3" height="{rnd.choice([6, 10, 14])}" transform="rotate({i * 15} {cx} {cy})"/>'
        for i in range(24))
    return f"""<g opacity="{opacity}" stroke="{color}" fill="none">
  <g><circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1.5"/><circle cx="{cx}" cy="{cy}" r="{r - 14}" stroke-width="1" stroke-dasharray="2 7"/>
  <g fill="{color}" stroke="none">{ticks}</g>
  <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></g>
  <g><circle cx="{cx}" cy="{cy}" r="{r + 16}" stroke-width="1" stroke-dasharray="40 10 4 10"/>
  <polygon points="{' '.join(f'{cx + (r + 16) * __import__("math").cos(a * 3.14159 / 3):.1f},{cy + (r + 16) * __import__("math").sin(a * 3.14159 / 3):.1f}' for a in range(6))}" stroke-width=".8"/>
  <animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="{dur * 1.6}s" repeatCount="indefinite"/></g></g>"""


def write(name, w, h, body, defs=""):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>{GOLD}{GLOW.format(6)}<filter id="soft" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="1.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>{defs}</defs>
{body}</svg>"""
    (OUT / name).write_text(svg)
    print(name, len(svg) // 1024, "KB")


# ---------- header ----------
W, H = 1000, 424
title = text("title", "TINIDAYIM", 84, 500, 166, spacing=8)
sub = text("caps", "CYBER SECURITY ANALYST", 25, 500, 222, spacing=7)
tag = text("italic", "Warden of networks, artificer of Azeroth addons", 21, 500, 258)
sw = measure("caps", "CYBER SECURITY ANALYST", 25, 7) / 2 + 26
write("header.svg", W, H, f"""
<clipPath id="frame"><rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="18"/></clipPath>
<g clip-path="url(#frame)">
  <image href="{png('banner.png')}" width="{W}" height="{H}" preserveAspectRatio="none" style="image-rendering:pixelated"/>
  <rect width="{W}" height="{H}" fill="url(#veil)"/>
  <rect width="{W}" height="{H}" fill="url(#vig)"/>
  {stars(50, W, 200)}
  {magic_circle(500, 175, 150, "#ffd36b", 80, .22)}
  <path d="{title}" fill="#ffb53a" filter="url(#bigglow)" opacity=".75"><animate attributeName="opacity" values=".45;.85;.45" dur="4s" repeatCount="indefinite"/></path>
  <path d="{title}" fill="url(#gold)" stroke="#3a1d06" stroke-width="1.5"/>
  <path d="{title}" fill="url(#shine)" style="mix-blend-mode:overlay"/>
  <g filter="url(#glow)">
    <path d="M{500 - sw - 140},213 L{500 - sw},213" stroke="url(#lineL)" stroke-width="1.5"/><path d="M{500 + sw},213 L{500 + sw + 140},213" stroke="url(#lineR)" stroke-width="1.5"/>
    <rect x="{500 - sw - 5}" y="208" width="10" height="10" transform="rotate(45 {500 - sw} 213)" fill="#7df9ff"/>
    <rect x="{500 + sw - 5}" y="208" width="10" height="10" transform="rotate(45 {500 + sw} 213)" fill="#7df9ff"/>
    <path d="{sub}" fill="#9ffbff"/>
  </g>
  <path d="{tag}" fill="#e6dcff" opacity=".92"/>
  {embers(45, W, H, ["#ffd36b", "#ffb347", "#7df9ff", "#c59bff"])}
</g>
<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="18" fill="none" stroke="url(#gold)" stroke-width="3"/>
<rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="12" fill="none" stroke="#ffd36b" stroke-opacity=".35" stroke-width="1"/>
{corners(W, H, 12)}""", defs=f"""
<radialGradient id="veil" cx=".5" cy=".42" r=".42"><stop offset="0" stop-color="#0b0620" stop-opacity=".78"/><stop offset=".6" stop-color="#0b0620" stop-opacity=".45"/><stop offset="1" stop-color="#0b0620" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
<linearGradient id="lineL"><stop offset="0" stop-color="#7df9ff" stop-opacity="0"/><stop offset="1" stop-color="#7df9ff"/></linearGradient>
<linearGradient id="lineR"><stop offset="0" stop-color="#7df9ff"/><stop offset="1" stop-color="#7df9ff" stop-opacity="0"/></linearGradient>
<filter id="bigglow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
{shine("shine", W, 6)}""")


# ---------- section dividers ----------
def divider(name, label):
    w, h = 1000, 90
    d = text("caps", label, 26, 500, 56, spacing=8)
    half = measure("caps", label, 26, 8) / 2 + 40
    write(name, w, h, f"""
<path d="M60,47 L{500 - half},47" stroke="url(#fadeL)" stroke-width="2"/><path d="M{500 + half},47 L940,47" stroke="url(#fadeR)" stroke-width="2"/>
<path d="M140,53 L{500 - half - 10},53" stroke="url(#fadeL)" stroke-width=".8"/><path d="M{500 + half + 10},53 L860,53" stroke="url(#fadeR)" stroke-width=".8"/>
<g filter="url(#glow)">
  <rect x="{500 - half + 12}" y="41" width="12" height="12" transform="rotate(45 {500 - half + 18} 47)" fill="url(#gold)"><animate attributeName="opacity" values=".5;1;.5" dur="2.5s" repeatCount="indefinite"/></rect>
  <rect x="{500 + half - 24}" y="41" width="12" height="12" transform="rotate(45 {500 + half - 18} 47)" fill="url(#gold)"><animate attributeName="opacity" values="1;.5;1" dur="2.5s" repeatCount="indefinite"/></rect>
</g>
<path d="{d}" fill="url(#gold)" stroke="#3a1d06" stroke-width=".6"/>
<path d="{d}" fill="url(#shine)"/>""", defs=f"""
<linearGradient id="fadeL"><stop offset="0" stop-color="#d9a441" stop-opacity="0"/><stop offset="1" stop-color="#d9a441"/></linearGradient>
<linearGradient id="fadeR"><stop offset="0" stop-color="#d9a441"/><stop offset="1" stop-color="#d9a441" stop-opacity="0"/></linearGradient>
{shine("shine", w, 7)}""")


divider("div-arsenal.svg", "THE ARSENAL")
divider("div-chronicles.svg", "THE CHRONICLES")
divider("div-summon.svg", "SUMMON ME")


# ---------- arsenal (tech sigils) ----------
SHIELD = "M0,-22 L18,-15 L18,2 C18,14 9,21 0,25 C-9,21 -18,14 -18,2 L-18,-15 Z"
tech = [("SECURITY", None, "#ff5470"), ("LUA", "Lua", "#7d8bff"), ("GO", "Go", "#29d3ff"),
        ("ASTRO", "Astro", "#d06bff"), ("ACTIONS", "CI", "#4ea8ff"), ("WARCRAFT", "WoW", "#ffc23d")]
w, h = 1000, 210
items = []
for i, (label, mono, c) in enumerate(tech):
    cx, cy = 95 + i * 162, 92
    hexa = " ".join(f"{cx + 42 * __import__('math').cos((a * 60 - 90) * 3.14159 / 180):.1f},{cy + 42 * __import__('math').sin((a * 60 - 90) * 3.14159 / 180):.1f}" for a in range(6))
    inner = (f'<path d="{SHIELD}" transform="translate({cx} {cy})" fill="none" stroke="{c}" stroke-width="3"/>'
             f'<path d="M-6,0 L-1,6 L8,-6" transform="translate({cx} {cy + 1})" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>'
             if mono is None else f'<path d="{text("caps", mono, 30 if len(mono) < 4 else 22, cx, cy + 10)}" fill="{c}"/>')
    items.append(f"""<g>
  <circle cx="{cx}" cy="{cy}" r="60" fill="{c}" opacity=".18" filter="url(#halo)"><animate attributeName="opacity" values=".08;.3;.08" dur="3s" begin="{-i * .5}s" repeatCount="indefinite"/></circle>
  <g stroke="{c}" fill="none" opacity=".75"><circle cx="{cx}" cy="{cy}" r="55" stroke-width="1.2" stroke-dasharray="3 6"/><circle cx="{cx}" cy="{cy}" r="61" stroke-width="2" stroke-dasharray="26 12"/>
    <animateTransform attributeName="transform" type="rotate" from="{0 if i % 2 else 360} {cx} {cy}" to="{360 if i % 2 else 0} {cx} {cy}" dur="{18 + i * 2}s" repeatCount="indefinite"/></g>
  <polygon points="{hexa}" fill="url(#stone)" stroke="url(#gold)" stroke-width="2.5"/>
  <g filter="url(#glow)">{inner}</g>
  <path d="{text('caps', label, 15, cx, 186, spacing=3)}" fill="url(#gold)"/>
</g>""")
write("arsenal.svg", w, h, f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="16" fill="url(#panel)" stroke="url(#gold)" stroke-width="2" stroke-opacity=".6"/>
{stars(30, w, h)}
{''.join(items)}""", defs="""
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140c2b"/><stop offset="1" stop-color="#07050f"/></linearGradient>
<radialGradient id="stone" cx=".5" cy=".35" r=".7"><stop offset="0" stop-color="#2b1e4d"/><stop offset="1" stop-color="#0d0819"/></radialGradient>
<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>""")


# ---------- project cards ----------
def card(name, icon, title, kind, desc, tags, accent):
    w, h = 490, 330
    lines = wrap("body", desc, 16.5, w - 64)
    body = "".join(f'<path d="{text("body", l, 16.5, 32, 172 + j * 23, anchor="start")}" fill="#ddd5f0"/>' for j, l in enumerate(lines))
    tx, pills = 32, []
    for t in tags:
        tw = measure("caps", t, 12, 1.5) + 24
        pills.append(f'<rect x="{tx}" y="{h - 52}" width="{tw:.0f}" height="26" rx="13" fill="{accent}" fill-opacity=".12" stroke="{accent}" stroke-opacity=".7"/>'
                     f'<path d="{text("caps", t, 12, tx + tw / 2, h - 34.5, spacing=1.5)}" fill="{accent}"/>')
        tx += tw + 8
    perim = 2 * (w - 12 + h - 12)
    write(name, w, h, f"""
<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="16" fill="url(#cardbg)"/>
<clipPath id="c"><rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="16"/></clipPath>
<g clip-path="url(#c)">{stars(25, w, h)}{embers(14, w, h, [accent, "#ffd36b"], 2)}
  <circle cx="{w - 70}" cy="70" r="80" fill="{accent}" opacity=".18" filter="url(#halo)"><animate attributeName="opacity" values=".1;.3;.1" dur="3.5s" repeatCount="indefinite"/></circle>
  {magic_circle(w - 70, 70, 52, accent, 40, .45)}
</g>
<image href="{png(icon, 2)}" x="{w - 134}" y="6" width="128" height="128" style="image-rendering:pixelated">
  <animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="3s" repeatCount="indefinite"/></image>
<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="13" fill="none" stroke="url(#gold)" stroke-width="2" stroke-opacity=".75"/>
<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="13" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round" stroke-dasharray="90 {perim - 90}" filter="url(#glow)">
  <animate attributeName="stroke-dashoffset" from="0" to="-{perim}" dur="7s" repeatCount="indefinite"/></rect>
{corners(w, h, 6, 30)}
<path d="{text('caps', title, 36, 32, 76, anchor='start', spacing=3)}" fill="url(#gold)" stroke="#3a1d06" stroke-width=".6"/>
<path d="{text('caps', title, 36, 32, 76, anchor='start', spacing=3)}" fill="url(#shine)"/>
<path d="{text('italic', kind, 17, 32, 108, anchor='start')}" fill="{accent}"/>
<path d="M32,128 L{w - 150},128" stroke="url(#rule)" stroke-width="1.5"/>
{body}{''.join(pills)}""", defs=f"""
<linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1036"/><stop offset=".6" stop-color="#0d0920"/><stop offset="1" stop-color="#07050f"/></linearGradient>
<linearGradient id="rule"><stop offset="0" stop-color="#d9a441"/><stop offset="1" stop-color="#d9a441" stop-opacity="0"/></linearGradient>
<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>
{shine("shine", w, 5)}""")


card("card-ravenwatch.svg", "raven.png", "RAVENWATCH", "World of Warcraft: Forever addon",
     "See what your friends did while you were away: levels gained, bosses slain, deaths and loot. "
     "Huginn, a tiny Go app, carries every chronicle through a shared Drive or Dropbox folder.",
     ["LUA", "GO", "WOW API"], "#5ef3ff")
card("card-coinhound.svg", "hound.png", "COINHOUND", "Auction house flipping addon",
     "Scans the auction house, learns each item's usual price and sales speed, and sniffs out what is "
     "listed too cheap. Buy & List flips it for profit, with loss protection built in.",
     ["LUA", "WOW API", "PRICE STATS"], "#ffc23d")


# ---------- footer ----------
w, h = 1000, 150
l1 = text("italic", "Questions, ideas or quests? Open an issue on any project above.", 20, 500, 52)
l2 = text("caps", "MAY YOUR LOOT BE LEGENDARY", 20, 500, 104, spacing=6)
write("footer.svg", w, h, f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="16" fill="url(#panel)" stroke="url(#gold)" stroke-width="2" stroke-opacity=".6"/>
<clipPath id="c"><rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="16"/></clipPath>
<g clip-path="url(#c)">{stars(40, w, h)}
  <path d="M0,150 C200,110 300,135 500,120 C700,105 800,135 1000,115 L1000,150 Z" fill="#5ef3ff" opacity=".08">
    <animate attributeName="d" dur="9s" repeatCount="indefinite" values="M0,150 C200,110 300,135 500,120 C700,105 800,135 1000,115 L1000,150 Z;M0,150 C200,130 300,110 500,128 C700,140 800,110 1000,125 L1000,150 Z;M0,150 C200,110 300,135 500,120 C700,105 800,135 1000,115 L1000,150 Z"/></path>
  {embers(25, w, h, ["#ffd36b", "#5ef3ff"], 1.8)}</g>
<path d="{l1}" fill="#e6dcff"/>
<g filter="url(#glow)"><path d="{l2}" fill="url(#gold)"/></g>
<path d="{l2}" fill="url(#shine)"/>""", defs=f"""
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140c2b"/><stop offset="1" stop-color="#07050f"/></linearGradient>
{shine("shine", w, 6)}""")

# ---------- avatar: crisp 512px upscale so GitHub doesn't blur it ----------
Image.open(ART / "avatar.png").convert("RGB").resize((512, 512), Image.NEAREST).save(HERE / "avatar-512.png")
print("avatar-512.png")

# ---------- 4K wallpaper (3840x2160): art/wallpaper.png is 640x360, scaled x6 so every pixel stays crisp ----------
if (ART / "wallpaper.png").exists():
    Image.open(ART / "wallpaper.png").convert("RGB").resize((3840, 2160), Image.NEAREST).save(HERE / "wallpaper-4k.png")
    print("wallpaper-4k.png")
