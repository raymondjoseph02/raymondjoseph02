"""
Builds the SVG panels for the GitHub profile README so it matches the portfolio.

Every panel embeds the site's own fonts (Geist, Geist Mono, Mrs Saint Delafield) and
images as base64, so GitHub renders them exactly with no outside requests.

Run:  python3 build.py   ->  writes assets/*.svg
"""

import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

SITE = "https://ray-gamma-six.vercel.app"

# Dark tokens from portfolio/app/globals.css
C = {
    "page": "#111113",
    "surface": "#18181b",
    "raised": "#1f1f23",
    "fg": "#f4f4f5",
    "fg2": "#a1a1aa",
    "fg3": "#71717a",
    "line": "#27272a",
    "line2": "#3f3f46",
    "inverse": "#fafaf9",
    "ink": "#111113",
}


def b64(name: str) -> str:
    return base64.b64encode((SRC / name).read_bytes()).decode()


FONTS = {
    "sans": f"@font-face{{font-family:'Geist';src:url(data:font/woff2;base64,{b64('geist.woff2')}) format('woff2');font-weight:100 900;}}",
    "mono": f"@font-face{{font-family:'Geist Mono';src:url(data:font/woff2;base64,{b64('geist-mono.woff2')}) format('woff2');font-weight:100 900;}}",
    "script": f"@font-face{{font-family:'Sig';src:url(data:font/woff2;base64,{b64('signature.woff2')}) format('woff2');}}",
}

BASE_CSS = """
.sans{font-family:'Geist',ui-sans-serif,system-ui,sans-serif;}
.mono{font-family:'Geist Mono',ui-monospace,monospace;}
.sig{font-family:'Sig','Snell Roundhand',cursive;}
"""


def svg(w: int, h: int, body: str, fonts=("sans", "mono"), css: str = "", title: str = "") -> str:
    style = "".join(FONTS[f] for f in fonts) + BASE_CSS + css
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{style}</style>{body}</svg>"
    )


# Geist widths in em, measured in the browser (canvas measureText) so pills hug their labels.
MEASURED = {
    "Let's talk": 4.299, "Portfolio": 4.0, "Download resume": 8.412, "LinkedIn": 3.971,  # weight 500
}
MEASURED_400 = {
    "TypeScript": 4.907, "JavaScript": 4.935, "HTML": 2.652, "CSS": 1.983, "React": 2.678,
    "Next.js": 3.174, "Vue": 1.743, "SolidJS": 3.527, "Tailwind CSS": 5.958, "Redux": 2.931,
    "Three.js": 3.515, "GSAP": 2.608, "ScrollTrigger": 5.804, "Lenis": 2.421, "Node.js": 3.423,
    "Firebase": 3.925, "Figma": 2.816, "Jest": 2.024, "Vercel": 2.876, "Netlify": 3.004, "Git": 1.296,
}


def text_w(s: str, size: float, mono: bool = False, weight: int = 400) -> float:
    table = MEASURED if weight >= 500 else MEASURED_400
    if not mono and s in table:
        return table[s] * size
    if mono:
        return len(s) * 0.6 * size
    wide = set("mwMW@")
    narrow = set("iljtfr.,:;'! |()")
    caps = set("ABCDEFGHJKLNOPQRSTUVXYZ")
    w = 0.0
    for ch in s:
        if ch in wide:
            w += 0.82
        elif ch in narrow:
            w += 0.3
        elif ch in caps:
            w += 0.66
        elif ch.isdigit():
            w += 0.58
        else:
            w += 0.54
    return w * size


def pill(x, y, label, size=13, pad=14, h=30, fill=None, stroke=None, color=None, mono=True):
    w = text_w(label, size, mono) + pad * 2
    cls = "mono" if mono else "sans"
    return (
        f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{fill or C["raised"]}" '
        f'stroke="{stroke or C["line2"]}"/>'
        f'<text x="{x + w/2:.1f}" y="{y + h/2 + size*0.36:.1f}" text-anchor="middle" class="{cls}" '
        f'font-size="{size}" fill="{color or C["fg2"]}">{escape(label)}</text>'
    ), w


# ---------------------------------------------------------------- header (hero)
def header():
    W, H = 1280, 560
    words = ["TypeScript", "JavaScript", "React", "Next.js"]
    step = 2.6
    total = step * len(words)
    # each word: rolls up in, holds, rolls up out (same feel as the site's GSAP swap)
    a = 0.55 / total * 100
    hold = step / total * 100
    css = f"""
@keyframes roll{{0%{{transform:translateY(190px)}}{a:.2f}%{{transform:translateY(0)}}{hold:.2f}%{{transform:translateY(0)}}{hold + a:.2f}%{{transform:translateY(-190px)}}100%{{transform:translateY(-190px)}}}}
.w{{transform:translateY(190px);animation:roll {total}s cubic-bezier(.76,0,.24,1) infinite both;}}
@keyframes drift{{to{{transform:rotate(-24deg) translateX(24px);opacity:.6}}}}
.beam{{transform-box:fill-box;transform-origin:top;transform:rotate(-28deg);animation:drift 9s ease-in-out infinite alternate;}}
@media (prefers-reduced-motion:reduce){{.w,.beam{{animation:none}}.w0{{transform:none}}}}
"""
    word_els = "".join(
        f'<text class="sans w w{i}" style="animation-delay:{i*step}s" x="40" y="{H-34}" font-size="176" '
        f'font-weight="500" letter-spacing="-7" fill="{C["fg"]}">{w}</text>'
        for i, w in enumerate(words)
    )
    body = f"""
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <clipPath id="wordbox"><rect x="0" y="{H-196}" width="{W}" height="196"/></clipPath>
  <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".18" stop-color="#fff" stop-opacity=".25"/><stop offset=".42" stop-color="#fff"/>
  </linearGradient>
  <linearGradient id="fadeB" x1="0" x2="0" y1="0" y2="1">
    <stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/>
  </linearGradient>
  <mask id="photoMask"><rect x="470" width="{W-470}" height="{H}" fill="url(#fade)"/></mask>
  <filter id="gray"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="linear" slope=".82"/><feFuncG type="linear" slope=".82"/><feFuncB type="linear" slope=".82"/></feComponentTransfer></filter>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <linearGradient id="beamG" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset=".85" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{C['page']}"/>
  <g filter="url(#blur)">
    <rect class="beam" x="260" y="-120" width="70" height="760" fill="url(#beamG)"/>
    <rect class="beam" x="420" y="-120" width="40" height="760" fill="url(#beamG)" style="animation-delay:-3s"/>
    <rect class="beam" x="560" y="-120" width="90" height="760" fill="url(#beamG)" style="animation-delay:-6s"/>
  </g>
  <image href="data:image/jpeg;base64,{b64('hero.jpg')}" x="470" y="-60" width="810" height="1080"
    preserveAspectRatio="xMidYMin slice" filter="url(#gray)" mask="url(#photoMask)"/>

  <text x="44" y="98" class="sig" font-size="78" fill="{C['fg']}">Ray</text>
  <text x="46" y="140" class="sans" font-size="19" fill="{C['fg2']}">Lagos :: Nigeria</text>

  <text x="44" y="214" class="sans" font-size="46" font-weight="500" letter-spacing="-1.4" fill="{C['fg']}">Frontend developer crafting</text>
  <text x="44" y="266" class="sans" font-size="46" font-weight="500" letter-spacing="-1.4" fill="{C['fg2']}">interfaces people remember.</text>

  <g transform="translate(44 290) scale(1.25)">
    <rect width="248" height="46" rx="23" fill="{C['raised']}" fill-opacity=".85" stroke="{C['line2']}"/>
    <circle cx="23" cy="23" r="13" fill="{C['inverse']}"/>
    <text x="23" y="27.5" text-anchor="middle" class="sans" font-size="12" font-weight="700" fill="{C['ink']}">W.</text>
    <text x="46" y="20" class="sans" font-size="13" font-weight="500" fill="{C['fg']}">Awwwards Honors</text>
    <text x="46" y="35" class="sans" font-size="11" fill="{C['fg3']}">for the Kore portfolio</text>
    <path d="M226 17l6 6-6 6" fill="none" stroke="{C['fg2']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  </g>

  <g clip-path="url(#wordbox)">{word_els}</g>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" fill="none" stroke="{C['line']}"/>
"""
    return svg(W, H, body, fonts=("sans", "script"), css=css, title="Raymond Joseph, frontend developer crafting interfaces people remember")


# ---------------------------------------------------------------- proof strip
def proof():
    W, H = 1280, 160
    items = [
        ("Awwwards Honors", "for the Kore portfolio frontend"),
        ("120 students", "on a school portal I built full stack"),
        ("PRD to launch", "leading the frontend on Scribe-net"),
    ]
    col = W / 3
    cells = ""
    for i, (big, small) in enumerate(items):
        x = i * col + 36
        if i:
            cells += f'<line x1="{i*col}" x2="{i*col}" y1="28" y2="{H-28}" stroke="{C["line"]}"/>'
        cells += (
            f'<text x="{x}" y="46" class="mono" font-size="15" letter-spacing="1" fill="{C["fg3"]}">0{i+1}</text>'
            f'<text x="{x}" y="88" class="sans" font-size="36" font-weight="500" letter-spacing="-1" fill="{C["fg"]}">{escape(big)}</text>'
            f'<text x="{x}" y="122" class="sans" font-size="19" fill="{C["fg2"]}">{escape(small)}</text>'
        )
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="{C['surface']}" stroke="{C['line']}"/>
{cells}"""
    return svg(W, H, body, title="Awwwards Honors; 120 students on a school portal; PRD to launch on Scribe-net")


# ---------------------------------------------------------------- section label
def label(name: str, text: str, count: str = ""):
    W, H = 1280, 76
    right = (
        f'<text x="{W}" y="52" text-anchor="end" class="mono" font-size="18" letter-spacing="1" fill="#8b8b94">{escape(count)}</text>'
        if count
        else ""
    )
    body = f"""
<text x="0" y="52" class="sans" font-size="40" font-weight="500" letter-spacing="-1.2" fill="#8b8b94">{escape(text)}</text>
{right}
<line x1="0" x2="{W}" y1="75.5" y2="75.5" stroke="#8b8b94" stroke-opacity=".35"/>"""
    (OUT / f"label-{name}.svg").write_text(svg(W, H, body, title=text))


# ---------------------------------------------------------------- project cards
def card(i, total, name, kind, lines, tags, image=None, award=None):
    W, H = 1280, 340
    media_w = 420 if image else 0
    text_x = 40
    tag_els, tx = "", text_x
    for t in tags:
        el, w = pill(tx, H - 72, t, size=15, h=36, pad=14)
        tag_els += el
        tx += w + 10

    desc = "".join(
        f'<text x="{text_x}" y="{186 + n*32}" class="sans" font-size="22" fill="{C["fg2"]}">{escape(l)}</text>'
        for n, l in enumerate(lines)
    )

    media = ""
    if image:
        mx = W - media_w - 24
        media = f"""
<clipPath id="m"><rect x="{mx}" y="24" width="{media_w}" height="{H-48}" rx="14"/></clipPath>
<image href="data:image/jpeg;base64,{b64(image)}" x="{mx}" y="24" width="{media_w}" height="{H-48}"
  preserveAspectRatio="xMidYMid slice" clip-path="url(#m)"/>
<rect x="{mx+.5}" y="24.5" width="{media_w-1}" height="{H-49}" rx="14" fill="none" stroke="#fff" stroke-opacity=".08"/>"""
        if award:
            el, w = pill(0, 0, award, size=14, h=34, pad=14, fill="#111113cc", stroke="#ffffff22", color=C["fg"])
            media += f'<g transform="translate({mx + 16} {H - 24 - 16 - 34})">{el}</g>'
    else:
        # no screenshot yet: a large outlined index number, like an editorial folio
        media = (
            f'<text x="{W-36}" y="{H-30}" text-anchor="end" class="sans" font-size="230" font-weight="600" '
            f'letter-spacing="-10" fill="none" stroke="{C["line2"]}" stroke-width="1.5">0{i}</text>'
        )

    arrow_x = (W - media_w - 24 - 28 - 48) if image else (W - 32 - 48)
    arrow = f"""
<g transform="translate({arrow_x} 32) scale(1.09)">
  <circle cx="22" cy="22" r="22" fill="{C['inverse']}"/>
  <path d="M16 28l12-12M18 16h10v10" fill="none" stroke="{C['ink']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""

    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="{C['surface']}" stroke="{C['line']}"/>
<text x="{text_x}" y="60" class="mono" font-size="15" letter-spacing="1" fill="{C['fg3']}">{i:02d} / {total:02d}   ·   {escape(kind.upper())}</text>
<text x="{text_x - 4}" y="140" class="sans" font-size="80" font-weight="500" letter-spacing="-3.2" fill="{C['fg']}">{escape(name)}</text>
{desc}
{tag_els}
{media}
{arrow}"""
    return svg(W, H, body, title=f"{name}: {' '.join(lines)}")


# ---------------------------------------------------------------- stack
def stack():
    rows = [
        ("Languages", ["TypeScript", "JavaScript", "HTML", "CSS"]),
        ("Frameworks", ["React", "Next.js", "Vue", "SolidJS", "Tailwind CSS", "Redux", "Three.js"]),
        ("Motion", ["GSAP", "ScrollTrigger", "Lenis"]),
        ("Backend", ["Node.js", "Firebase"]),
        ("Tools", ["Figma", "Jest", "Vercel", "Netlify", "Git"]),
    ]
    W = 1280
    row_h = 66
    H = 28 + row_h * len(rows) + 12
    body = f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="{C["surface"]}" stroke="{C["line"]}"/>'
    for r, (lab, items) in enumerate(rows):
        y = 28 + r * row_h
        if r:
            body += f'<line x1="36" x2="{W-36}" y1="{y-10}" y2="{y-10}" stroke="{C["line"]}"/>'
        body += f'<text x="36" y="{y+28}" class="mono" font-size="15" letter-spacing="1" fill="{C["fg3"]}">{escape(lab.upper())}</text>'
        x = 240
        for it in items:
            el, w = pill(x, y + 4, it, size=18, h=40, pad=18, mono=False, color=C["fg"])
            body += el
            x += w + 10
    return svg(W, H, body, title="Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i in rows))


# ---------------------------------------------------------------- buttons
def button(name, label, primary=False, icon="arrow"):
    size, h, pad = 16, 48, 24
    icon_w = 22
    w = text_w(label, size, weight=500) + 10 + pad * 2 + icon_w
    fill = C["inverse"] if primary else C["surface"]
    color = C["ink"] if primary else C["fg"]
    stroke = C["inverse"] if primary else C["line2"]
    ix = w - pad - 13
    icons = {
        "arrow": f'<path d="M{ix} {h/2+5}l10-10M{ix+2} {h/2-5}h8v8" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
        "down": f'<path d="M{ix+6} {h/2-7}v13M{ix+1} {h/2+1}l5 5 5-5" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    body = (
        f'<rect x=".5" y=".5" width="{w-1:.1f}" height="{h-1}" rx="{h/2}" fill="{fill}" stroke="{stroke}"/>'
        f'<text x="{pad}" y="{h/2 + size*0.36:.1f}" class="sans" font-size="{size}" font-weight="500" fill="{color}">{escape(label)}</text>'
        + icons[icon]
    )
    (OUT / f"btn-{name}.svg").write_text(svg(round(w), h, body, fonts=("sans",), title=label))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1280, 260
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="22" fill="{C['page']}" stroke="{C['line']}"/>
<text x="40" y="60" class="mono" font-size="15" letter-spacing="1" fill="{C['fg3']}">CONTACT</text>
<text x="40" y="128" class="sans" font-size="54" font-weight="500" letter-spacing="-2" fill="{C['fg']}">Have a product that needs</text>
<text x="40" y="190" class="sans" font-size="54" font-weight="500" letter-spacing="-2" fill="{C['fg2']}">a frontend people remember?</text>
<text x="{W-48}" y="{H-50}" text-anchor="end" class="sig" font-size="96" fill="{C['fg']}">Ray</text>
"""
    return svg(W, H, body, fonts=("sans", "mono", "script"), title="Have a product that needs a frontend people remember?")


if __name__ == "__main__":
    (OUT / "header.svg").write_text(header())
    (OUT / "proof.svg").write_text(proof())
    label("work", "Selected work", "(03)")
    label("stack", "Tech stack")
    (OUT / "work-kore.svg").write_text(
        card(1, 3, "Kore", "Case study · PLNTR",
             ["Award-winning portfolio for a UGC creator. The hero works",
              "like a phone camera, with stacked photo layers for an instant snap."],
             ["Next.js", "GSAP", "TypeScript"], image="kore.jpg", award="Awwwards Honors"))
    (OUT / "work-scribe-net.svg").write_text(
        card(2, 3, "Scribe-net", "Case study · Techscribe Nexus Dynamics",
             ["Affordable data plans for areas of Nigeria without stable internet.",
              "I led the frontend from PRD to launch."],
             ["Role-based UI", "Paystack", "Monorepo"]))
    (OUT / "work-fountain-i.svg").write_text(
        card(3, 3, "Fountain-i Academy", "Case study · Techscribe Nexus Dynamics",
             ["A school portal that replaced paper records and hand-calculated",
              "results. Live with 120 students and 64 parents."],
             ["React", "Node.js", "MySQL"]))
    (OUT / "stack.svg").write_text(stack())
    button("talk", "Let's talk", primary=True)
    button("portfolio", "Portfolio")
    button("resume", "Download resume", icon="down")
    button("linkedin", "LinkedIn")
    (OUT / "footer.svg").write_text(footer())
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:28} {f.stat().st_size/1024:6.1f} KB")
