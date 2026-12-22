"""Colour emoji on any system.

Windows: Segoe UI Emoji (the look of YKI-001 to YKI-005, drawn exactly as before).
Linux / cloud: Noto Color Emoji, a bitmap font with one fixed size, so each glyph is drawn once at that size and
scaled into the box Segoe would fill. Layout is the same on both; only the emoji artwork differs.
Override with env YKI_EMOJI_FONT=<path>.
"""
import os, pathlib
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

STRIKES = (109, 136, 128, 160)                 # bitmap sizes used by Noto Color Emoji builds
SEGOE_BOX = (0.125, -0.913, 1.249, 0.211)      # glyph box in em, from (x, baseline)
BITMAP_CX = 0.587                              # glyph centre in em: keeps edge-to-edge art inside the engine's run width
CANDIDATES = (os.environ.get("YKI_EMOJI_FONT"), "C:/Windows/Fonts/seguiemj.ttf",
              "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", "/usr/share/fonts/noto/NotoColorEmoji.ttf",
              "/usr/share/fonts/google-noto-emoji/NotoColorEmoji.ttf")
BASIC = ImageFont.Layout.BASIC                 # same text spacing on every system (Windows Pillow has no Raqm)


def find():
    for c in CANDIDATES:
        if c and pathlib.Path(c).exists():
            return str(c)
    raise SystemExit("emoji font missing: run 02_Production/tools/setup_cloud.sh (Linux) or set YKI_EMOJI_FONT")


PATH = find()


@lru_cache(maxsize=1)
def strike():
    """None for a scalable font, else the only size the bitmap font can be opened at."""
    if os.environ.get("YKI_EMOJI_STRIKE"):     # test hook: treat any font as a bitmap font
        return int(os.environ["YKI_EMOJI_STRIKE"])
    try:
        ImageFont.truetype(PATH, 50, layout_engine=BASIC)
        return None
    except OSError:
        for s in STRIKES:
            try:
                ImageFont.truetype(PATH, s, layout_engine=BASIC)
                return s
            except OSError:
                pass
        raise SystemExit(f"cannot open emoji font {PATH}")


@lru_cache(maxsize=128)
def glyph(ch):
    """Bitmap-font glyph, cropped to its pixels (RGBA)."""
    s = strike()
    f = ImageFont.truetype(PATH, s, layout_engine=BASIC)
    im = Image.new("RGBA", (s * 3, s * 3), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((s * 1.5, s * 1.5), ch.replace("\ufe0f", ""), font=f, embedded_color=True, anchor="mm")
    box = im.getbbox()
    if not box:
        raise SystemExit(f"emoji {ch!r} is not in {PATH}")
    return im.crop(box)


def draw(d, img, x, baseline, ch, em, get_font):
    """Draw one emoji of font size em with its origin at (x, baseline)."""
    if strike() is None:
        d.text((x, baseline), ch, font=get_font(PATH, em), embedded_color=True, anchor="ls")
        return
    g = glyph(ch)
    x0, y0, x1, y1 = SEGOE_BOX
    k = (x1 - x0) * em / max(g.size)
    g = g.resize((max(1, round(g.width * k)), max(1, round(g.height * k))), Image.LANCZOS)
    cx, cy = x + BITMAP_CX * em, baseline + (y0 + y1) / 2 * em
    img.alpha_composite(g, (max(0, round(cx - g.width / 2)), max(0, round(cy - g.height / 2))))
