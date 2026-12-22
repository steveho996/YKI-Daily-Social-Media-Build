"""Generates the YKI Finnish Exam Prep logo SVGs (brand colors from brand-bible.md).

The "YKI" letters are drawn as geometric strokes (no font needed), so the mark
renders identically everywhere. Secondary text uses Montserrat ExtraBold.
Run:  python build_logo.py   then  render.ps1 / Chrome to export PNGs.
"""
from pathlib import Path

BLUE, YELLOW, BG, INK, GREEN, WHITE = "#0B3D91", "#FFD23F", "#F7F9FC", "#111827", "#16A34A", "#FFFFFF"
FONT = "@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@800&amp;display=block');"
HERE = Path(__file__).parent

# Mark drawn in a 1000x1000 space, centred on (500, 505).
LETTERS = f"""
  <clipPath id="cap"><rect x="0" y="395" width="1000" height="220"/></clipPath>
  <g clip-path="url(#cap)" transform="translate(-14 0)" stroke="{INK}" stroke-width="64" fill="none" stroke-linejoin="miter">
    <!-- Y -->
    <path d="M264 355 L347 520 L430 355 M347 520 V660"/>
    <!-- K -->
    <path d="M512 350 V660 M674 355 L512 544 M564 483 L677 655"/>
    <!-- I -->
    <path d="M748 350 V660"/>
  </g>"""

CHECK = f"""
  <g transform="translate(800 340)">
    <circle r="66" fill="{GREEN}" stroke="{{ring}}" stroke-width="16"/>
    <path d="M-30 2 L-9 24 L32 -22" fill="none" stroke="{WHITE}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""


def mark(ring: str) -> str:
    """Yellow highlight card + YKI + pass check. ring = colour behind the badge."""
    return f"""
<g transform="rotate(-4 500 505)">
  <rect x="200" y="335" width="600" height="340" rx="30" fill="{YELLOW}"/>
  {LETTERS}
  {CHECK.format(ring=ring)}
</g>"""


def svg(w, h, body, vb=None):
    vb = vb or f"0 0 {w} {h}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">
<title>YKI Finnish Exam Prep</title>
<defs><style>{FONT}
  .t {{ font-family: 'Montserrat', 'Arial Black', sans-serif; font-weight: 800; }}</style></defs>
{body}
</svg>
"""


# 1) Channel avatar (YouTube crops to a circle: everything stays inside r≈420)
avatar = svg(1000, 1000, f"""
<rect width="1000" height="1000" fill="{BLUE}"/>
<text class="t" x="500" y="268" text-anchor="middle" font-size="74" letter-spacing="10" fill="{WHITE}">FINNISH</text>
{mark(BLUE)}
<text class="t" x="500" y="800" text-anchor="middle" font-size="74" letter-spacing="6" fill="{YELLOW}">EXAM PREP</text>
""")

# 2) Mark only, transparent background (video watermark, favicon, stickers)
mark_only = svg(1000, 1000, mark("none").replace('stroke="none" stroke-width="16"', ""),
                vb="170 250 720 470")

# 3) Horizontal lockup for banners / end cards (on light background)
horizontal = svg(2000, 560, f"""
<g transform="translate(-150 -230)">{mark(BG)}</g>
<text class="t" x="800" y="235" font-size="150" fill="{BLUE}">FINNISH</text>
<text class="t" x="800" y="395" font-size="150" fill="{INK}">EXAM PREP</text>
<rect x="806" y="430" width="300" height="18" rx="9" fill="{YELLOW}"/>
""")

# 4) Facebook page cover, 1640x720 (2x of 820x360). Desktop trims top/bottom to ~624px,
#    mobile trims the sides to ~1280px, so the lockup stays inside the centre 1280x624.
fb_cover = svg(1640, 720, f"""
<rect width="1640" height="720" fill="{BG}"/>
<g transform="translate(820 360) scale(0.66) translate(-890 -240)">
<g transform="translate(-150 -230)">{mark(BG)}</g>
<text class="t" x="800" y="235" font-size="150" fill="{BLUE}">FINNISH</text>
<text class="t" x="800" y="395" font-size="150" fill="{INK}">EXAM PREP</text>
<rect x="806" y="430" width="300" height="18" rx="9" fill="{YELLOW}"/>
</g>
""")

for name, data in [("yki-logo-avatar.svg", avatar), ("yki-logo-mark.svg", mark_only),
                   ("yki-logo-horizontal.svg", horizontal), ("yki-facebook-cover.svg", fb_cover)]:
    (HERE / name).write_text(data, encoding="utf-8")
    print("wrote", name)
