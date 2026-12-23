"""YKI Shorts — illustration layer (OPT-IN per episode: EPISODE["illustrations"]).

Flat, friendly, procedural illustrations that SHOW the meaning of a teaching beat. Everything is
drawn here with Pillow vector shapes (2x supersampled, premultiplied downscale) plus colour emoji
glyphs from Segoe UI Emoji (system font) used as characters. No downloaded or third-party artwork.

Style rules (see edit spec "Illustration style"; candidate for the Brand Bible):
  * One scene per teaching beat, in a reserved box in the empty area between cards and subtitles,
    inside the safe zone; never over a card, a subtitle, the hook text, the pill or the watermark
    (the engine checks this on every frame).
  * Placement (pilot rules, QA P12 draft): directly next to its own card, >= 20 px clearance to cards,
    the burned subtitle box, pill, watermark and hook text; never in the top band by the watermark;
    skip the beat if < 180 px free height; main object >= 140 px where the free height allows.
  * Palette: brand primary #0B3D91, text #111827, correct #16A34A, wrong #DC2626 + neutral
    illustration colours below (icy blues, warm oranges, slate greys). Never yellow #FFD23F
    (reserved for Finnish text); no drawn yellow fills. Emoji glyphs keep their native colours
    (faces ~ #FEC73C), never inside a card, >= 20 px from any yellow Finnish box.
  * Vocabulary: mascot (🥶 + navy coat + orange scarf) = HAS a sensation (Minulla on ...);
    face in the drawn ice_block = IS the thing (Minä olen ...); ice is always the drawn ice_block.
  * Motion (engine, layer level): entrance 10 frames ease-in-out (scale 0.90 -> 1.00, fade,
    rise 16 px) on the cue word, exit 6 frames (fade, scale -> 0.96) ending on the beat change.
    Inside a scene: sub-element pops 0.6 -> 1.02 -> 1.00 (max 1.02, Brand Bible P9), idle loops
    (float, shiver, spin, falling particles). No new SFX.
"""
import math, pathlib, random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFont

import yki_emoji

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT_HEAD = str(ROOT / "00_Brand" / "assets" / "fonts" / "Montserrat-ExtraBold.ttf")
SS = 2                      # supersampling factor
FPS = 30
IN_FR, OUT_FR = 10, 6       # layer entrance / exit in frames

# ---------------------------------------------------------------- palette (no #FFD23F here)
PRIMARY = (0x0B, 0x3D, 0x91)
TEXT = (0x11, 0x18, 0x27)
GREEN = (0x16, 0xA3, 0x4A)
RED = (0xDC, 0x26, 0x26)
WHITE = (255, 255, 255)
ICE0, ICE1, ICE2, ICE3, ICE4 = (0xE0, 0xF2, 0xFE), (0xBA, 0xE6, 0xFD), (0x7D, 0xD3, 0xFC), (0x38, 0xBD, 0xF8), (0x02, 0x84, 0xC7)
SUN0, SUN1, SUN2, HEAT = (0xFD, 0xBA, 0x74), (0xFB, 0x92, 0x3C), (0xF9, 0x73, 0x16), (0xEA, 0x58, 0x0C)
GREY1, GREY2, GREY3 = (0xCB, 0xD5, 0xE1), (0x94, 0xA3, 0xB8), (0x64, 0x74, 0x8B)
PALETTE_DOC = ("brand: #0B3D91 primary (coat, arrow, '?', speech bubble), #16A34A correct badge, #DC2626 wrong badge; "
               "icy: #E0F2FE #BAE6FD #7DD3FC #38BDF8 #0284C7 (snow, ice, water, cold mercury); "
               "warm: #FDBA74 #FB923C #F97316 #EA580C (sun, scarf, hot mercury); "
               "neutral slate: #CBD5E1 #94A3B8 #64748B (glass, thermometer, growl lines); "
               "faces/props = Segoe UI Emoji glyphs in their native colours (faces ≈ #FEC73C), max 3 per scene, never inside a card "
               "and ≥ 20 px from any yellow Finnish box; #FFD23F never used in an illustration; no drawn yellow fills or shapes. "
               "Added 2026-12-19 (YKI-001 v7 / YKI-003 v5): brand mid-blue #3B63B0 (apartment block, writing ink, read lines, "
               "sound waves, seal ribbons), light brand tint #D8E0ED (house walls, spoken bubble, reason puzzle piece), white paper "
               "#FFFFFF with #CBD5E1 shadow (exam sheet, certificate, page), Finnish-flag cross #002F6C (same as the engine's 🇫🇮), "
               "warm #FDBA74 for lit windows (light on = bright), warm heart #FB923C→#EA580C (never red: red = wrong). "
               "Added 2026-12-21 (YKI-004/005): slate #64748B / dark slate #475569 (second person's coat, key, wrench, roller handle, "
               "wall), brand mid-blue #3B63B0 for the coffee cup, paint roller and calendar dot, fresh paint = mid-blue tint #A6B8DA")


# ---------------------------------------------------------------- easing
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def eio(x):
    """cubic ease-in-out"""
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def eout(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def prog(lt, t0, dur):
    return clamp01((lt - t0) / dur) if dur > 0 else float(lt >= t0)


def popc(x):
    """sub-element pop: 0.6 -> 1.02 -> 1.0 (max overshoot 1.02)"""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    if x < 0.65: return 0.6 + 0.42 * eout(x / 0.65)
    return 1.02 - 0.02 * (x - 0.65) / 0.35


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


# ---------------------------------------------------------------- image helpers (premultiplied)
def fade(im, a):
    if a >= 0.996: return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def resize(im, w, h, flt=Image.BICUBIC):
    return im.convert("RGBa").resize((max(1, int(round(w))), max(1, int(round(h)))), flt).convert("RGBA")


def rotate(im, ang):
    return im.convert("RGBa").rotate(ang, Image.BICUBIC, expand=True).convert("RGBA")


def comp(dst, im, x, y):
    """alpha_composite with clipping (negative / overflowing offsets allowed)."""
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w, h = min(im.width - sx0, dst.width - dx0), min(im.height - sy0, dst.height - dy0)
    if w > 0 and h > 0:
        dst.alpha_composite(im, (dx0, dy0), (sx0, sy0, sx0 + w, sy0 + h))


def layer(w, h):
    return Image.new("RGBA", (max(1, int(math.ceil(w))), max(1, int(math.ceil(h)))), (0, 0, 0, 0))


class Sc:
    """Scene canvas in logical px (drawn at SS x)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = layer(w * SS, h * SS)

    def put(self, im, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
        if im is None or alpha <= 0.004 or scale <= 0.02: return
        if angle: im = rotate(im, angle)
        if abs(scale - 1) > 1e-3: im = resize(im, im.width * scale, im.height * scale)
        im = fade(im, alpha)
        comp(self.img, im, cx * SS - im.width / 2, cy * SS - im.height / 2)

    def result(self):
        return resize(self.img, self.w, self.h, Image.LANCZOS)


# ---------------------------------------------------------------- cached elements (all at SS)
@lru_cache(maxsize=256)
def emoji_img(ch, px):
    if yki_emoji.strike() is None:
        f = ImageFont.truetype(yki_emoji.PATH, int(px * SS * 0.9), layout_engine=yki_emoji.BASIC)
        n = int(px * SS * 1.7)
        im = layer(n, n)
        ImageDraw.Draw(im).text((n / 2, n / 2), ch, font=f, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox())
    else:
        im = yki_emoji.glyph(ch)
    k = px * SS / max(im.size)
    return resize(im, im.width * k, im.height * k)


@lru_cache(maxsize=64)
def text_img(s, px, col):
    f = ImageFont.truetype(FONT_HEAD, int(px * SS), layout_engine=yki_emoji.BASIC)
    bb = f.getbbox(s)
    im = layer(bb[2] - bb[0] + 8, bb[3] - bb[1] + 8)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), s, font=f, fill=col)
    return im


@lru_cache(maxsize=64)
def flake(px, col=ICE3):
    n = px * SS
    im = layer(n + 4, n + 4)
    d = ImageDraw.Draw(im)
    c, r, w = (n + 4) / 2, n / 2 - 1, max(2, int(n * 0.085))
    for k in range(6):
        a = math.radians(90 + k * 60)
        ex, ey = c + r * math.cos(a), c + r * math.sin(a)
        d.line([(c, c), (ex, ey)], fill=col, width=w)
        for s in (0.55,):
            bx, by = c + r * s * math.cos(a), c + r * s * math.sin(a)
            for da in (-40, 40):
                b = math.radians(90 + k * 60 + da)
                d.line([(bx, by), (bx + r * 0.32 * math.cos(b), by + r * 0.32 * math.sin(b))], fill=col, width=w)
    d.ellipse([c - w, c - w, c + w, c + w], fill=col)
    return im


@lru_cache(maxsize=32)
def sparkle(px, col=ICE3):
    n = px * SS
    im = layer(n, n)
    c, r, q = n / 2, n / 2, n * 0.11
    pts = []
    for k in range(8):
        a = math.radians(-90 + k * 45)
        rr = r if k % 2 == 0 else q
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    ImageDraw.Draw(im).polygon(pts, fill=col)
    return im


@lru_cache(maxsize=16)
def ice_block(w, h):
    W, H = w * SS, h * SS
    base = layer(W, H)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=0.17 * W, fill=ICE1 + (150,))
    shade = layer(W, H)
    ImageDraw.Draw(shade).polygon([(W, H * 0.45), (W, H), (W * 0.45, H)], fill=ICE2 + (110,))
    mask = layer(W, H)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=0.17 * W, fill=(255, 255, 255, 255))
    shade.putalpha(ImageChops.darker(shade.getchannel("A"), mask.getchannel("A")))
    base.alpha_composite(shade)
    shine = layer(W, H)
    sd = ImageDraw.Draw(shine)
    sd.polygon([(W * 0.16, H * 0.12), (W * 0.36, H * 0.12), (W * 0.14, H * 0.52), (W * 0.1, H * 0.4)], fill=(255, 255, 255, 185))
    sd.polygon([(W * 0.44, H * 0.12), (W * 0.52, H * 0.12), (W * 0.2, H * 0.72), (W * 0.15, H * 0.66)], fill=(255, 255, 255, 120))
    base.alpha_composite(shine)
    ImageDraw.Draw(base).rounded_rectangle([0, 0, W - 1, H - 1], radius=0.17 * W, outline=ICE3, width=int(5 * SS))
    return base


@lru_cache(maxsize=8)
def ice_heart(px):
    import numpy as np
    n = px * SS
    pts = []
    for i in range(160):
        t = 2 * math.pi * i / 160
        pts.append((16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    sx = (n * 0.92) / (max(xs) - min(xs))
    sy = (n * 0.86) / (max(ys) - min(ys))
    P = [((x - min(xs)) * sx + n * 0.04, (y - min(ys)) * sy + n * 0.07) for x, y in pts]
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).polygon(P, fill=255)
    g = np.linspace(0, 1, n)[:, None, None]
    arr = (np.array(ICE1)[None, None, :] * (1 - g) + np.array(ICE3)[None, None, :] * g).repeat(n, axis=1)
    im = Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    # highlight on the left lobe + frost cracks
    hl = layer(n, n)
    ImageDraw.Draw(hl).ellipse([n * 0.17, n * 0.17, n * 0.36, n * 0.33], fill=(255, 255, 255, 200))
    hl.putalpha(ImageChops.darker(hl.getchannel("A"), mask))
    im.alpha_composite(hl)
    w = max(2, int(n * 0.018))
    d.line([(n * 0.55, n * 0.24), (n * 0.6, n * 0.42), (n * 0.53, n * 0.52), (n * 0.6, n * 0.66)], fill=WHITE, width=w, joint="curve")
    d.line([(n * 0.6, n * 0.42), (n * 0.72, n * 0.46)], fill=WHITE, width=w)
    d.line([(n * 0.53, n * 0.52), (n * 0.42, n * 0.58)], fill=WHITE, width=w)
    d.line(P + [P[0]], fill=ICE4, width=int(5 * SS), joint="curve")
    return im


@lru_cache(maxsize=8)
def badge(kind, r):
    n = int(2 * r * SS) + 4
    im = layer(n, n)
    d = ImageDraw.Draw(im)
    c, R = n / 2, r * SS
    d.ellipse([c - R, c - R, c + R, c + R], fill=WHITE)
    d.ellipse([c - R + 4 * SS, c - R + 4 * SS, c + R - 4 * SS, c + R - 4 * SS], fill=GREEN if kind == "ok" else RED)
    w = int(R * 0.2)
    if kind == "ok":
        d.line([(c - R * 0.42, c + R * 0.02), (c - R * 0.1, c + R * 0.34), (c + R * 0.45, c - R * 0.3)], fill=WHITE, width=w, joint="curve")
    else:
        k = R * 0.34
        d.line([(c - k, c - k), (c + k, c + k)], fill=WHITE, width=w)
        d.line([(c - k, c + k), (c + k, c - k)], fill=WHITE, width=w)
    return im


@lru_cache(maxsize=8)
def character(face, px):
    """Friendly bust: emoji face + primary-blue coat + warm orange scarf."""
    S = SS
    W, H = int(px * 1.5 * S), int(px * 1.8 * S)
    im = layer(W, H)
    d = ImageDraw.Draw(im)
    cx = W / 2
    d.rounded_rectangle([cx - px * 0.66 * S, px * 0.9 * S, cx + px * 0.66 * S, H + px * 0.5 * S], radius=px * 0.48 * S, fill=PRIMARY)
    d.line([(cx, px * 1.12 * S), (cx, H)], fill=(0x08, 0x2C, 0x6A), width=int(px * 0.03 * S))
    e = emoji_img(face, px)
    comp(im, e, cx - e.width / 2, px * 0.5 * S - e.height / 2)
    d.rounded_rectangle([cx - px * 0.43 * S, px * 0.86 * S, cx + px * 0.43 * S, px * 1.07 * S], radius=px * 0.1 * S, fill=SUN2)
    tx0, tx1 = cx + px * 0.1 * S, cx + px * 0.3 * S
    d.rounded_rectangle([tx0, px * 0.98 * S, tx1, px * 1.55 * S], radius=px * 0.06 * S, fill=SUN2)
    for yy in (1.2, 1.34):
        d.line([(tx0, px * yy * S), (tx1, px * yy * S)], fill=SUN0, width=int(px * 0.04 * S))
    for xx in (-0.25, -0.05):
        d.line([(cx + px * xx * S, px * 0.88 * S), (cx + px * xx * S, px * 1.05 * S)], fill=SUN0, width=int(px * 0.04 * S))
    # soft fade at the bottom of the bust (no hard crop line)
    f0 = int(H * 0.8)
    ramp = Image.linear_gradient("L").resize((W, H - f0))
    ramp = ramp.point(lambda v: 255 - v)
    a = im.getchannel("A")
    a.paste(ImageChops.multiply(a.crop((0, f0, W, H)), ramp), (0, f0))
    im.putalpha(a)
    return im


@lru_cache(maxsize=8)
def bust(face, px, h, feather=12):
    """The mascot cropped to h logical px (face + scarf + top of coat) with a soft bottom edge, for short strips."""
    im = character(face, px).crop((0, 0, int(px * 1.5 * SS), int(h * SS)))
    f0 = int((h - feather) * SS)
    ramp = Image.linear_gradient("L").resize((im.width, im.height - f0)).point(lambda v: 255 - v)
    a = im.getchannel("A")
    a.paste(ImageChops.multiply(a.crop((0, f0, im.width, im.height)), ramp), (0, f0))
    im.putalpha(a)
    return im


@lru_cache(maxsize=8)
def drop(px, col=ICE3):
    n = px * SS
    im = layer(n * 0.8, n)
    d = ImageDraw.Draw(im)
    w = n * 0.8
    r = w / 2 - 1
    d.ellipse([w / 2 - r, n - 2 * r - 1, w / 2 + r, n - 1], fill=col)
    d.polygon([(w / 2, 0), (w / 2 - r * 0.92, n - r * 1.35), (w / 2 + r * 0.92, n - r * 1.35)], fill=col)
    d.ellipse([w / 2 - r * 0.5, n - r * 1.3, w / 2 - r * 0.1, n - r * 0.75], fill=(255, 255, 255, 200))
    return im


def thermometer(h, level, col):
    S = SS
    w = h * 0.4
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    tw, br = h * 0.16, h * 0.15
    cx = w * 0.4
    ow = int(4 * S)
    d.rounded_rectangle([(cx - tw / 2) * S, 0, (cx + tw / 2) * S, (h - br) * S], radius=tw / 2 * S, fill=WHITE, outline=GREY3, width=ow)
    d.ellipse([(cx - br) * S, (h - 2 * br) * S + 1, (cx + br) * S, h * S - 2], fill=WHITE, outline=GREY3, width=ow)
    d.rectangle([(cx - tw / 2) * S + ow, (h - 2 * br - 4) * S, (cx + tw / 2) * S - ow, (h - 2 * br + 12) * S], fill=WHITE)
    ir, iw = br - 7, tw / 2 - 7
    d.ellipse([(cx - ir) * S, (h - br - ir) * S, (cx + ir) * S, (h - br + ir) * S], fill=col)
    lo, hi = h - 2 * br + 6, tw * 0.75
    top = lo - clamp01(level) * (lo - hi)
    d.rounded_rectangle([(cx - iw) * S, top * S, (cx + iw) * S, (h - br) * S], radius=iw * S, fill=col)
    for k in range(5):
        y = hi + 10 + k * (lo - hi - 20) / 4
        d.line([((cx + tw / 2 + 8) * S, y * S), ((cx + tw / 2 + (24 if k % 2 == 0 else 16)) * S, y * S)], fill=GREY2, width=int(4 * S))
    return im


def sun(r, angle):
    S = SS
    R = r * 1.5
    n = int(2 * R * S) + 4
    im = layer(n, n)
    d = ImageDraw.Draw(im)
    c = n / 2
    for k in range(12):
        a = math.radians(angle + k * 30)
        r0, r1, hw = r * 1.1, r * (1.46 if k % 2 == 0 else 1.3), math.radians(8.5)
        d.polygon([(c + r0 * S * math.cos(a - hw), c + r0 * S * math.sin(a - hw)),
                   (c + r1 * S * math.cos(a), c + r1 * S * math.sin(a)),
                   (c + r0 * S * math.cos(a + hw), c + r0 * S * math.sin(a + hw))], fill=SUN1)
    for i in range(18):
        rr = r * S * (1 - i / 18 * 0.6)
        d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=lerp(SUN2, SUN0, i / 17))
    return im


def glass(w, h, level, phase):
    S, m = SS, 8
    W, H = (w + 2 * m) * S, (h + 2 * m) * S
    im = layer(W, H)
    tl, tr = (m * S, m * S), ((m + w) * S, m * S)
    br, bl = ((m + w * 0.87) * S, (m + h) * S), ((m + w * 0.13) * S, (m + h) * S)
    body = layer(W, H)
    ImageDraw.Draw(body).polygon([tl, tr, br, bl], fill=ICE0 + (170,))
    im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    if level > 0.005:
        yt = m + h - level * h * 0.9

        def xl(y): return m + w * 0.13 * (y - m) / h

        def xr(y): return m + w - w * 0.13 * (y - m) / h
        pts = []
        for i in range(25):
            x = xl(yt) + (xr(yt) - xl(yt)) * i / 24
            pts.append((x * S, (yt + 4 * math.sin(phase + i * 0.55)) * S))
        pts += [br, bl]
        d.polygon(pts, fill=ICE2)
        d.line(pts[:25], fill=ICE3, width=int(4 * S))
    sh = layer(W, H)
    ImageDraw.Draw(sh).polygon([((m + w * 0.16) * S, (m + h * 0.1) * S), ((m + w * 0.27) * S, (m + h * 0.1) * S),
                                ((m + w * 0.3) * S, (m + h * 0.85) * S), ((m + w * 0.22) * S, (m + h * 0.85) * S)],
                               fill=(255, 255, 255, 170))
    im.alpha_composite(sh)
    d.line([tl, bl, br, tr], fill=GREY3, width=int(6 * S), joint="curve")
    d.line([tl, tr], fill=GREY2, width=int(4 * S))
    return im


def arrow(length, th, col):
    S = SS
    hl = th * 1.6
    im = layer((length + 4) * S, th * 2.4 * S)
    d = ImageDraw.Draw(im)
    cy = im.height / 2
    x1 = max(0, length - hl) * S
    d.rounded_rectangle([0, cy - th / 2 * S, x1 + 2, cy + th / 2 * S], radius=th / 2 * S, fill=col)
    d.polygon([(x1 - 2, cy - th * 1.15 * S), (length * S, cy), (x1 - 2, cy + th * 1.15 * S)], fill=col)
    return im


def bubble(w, h, lt, hz=1.6, amp=9):
    """Typing bubble = 'write a comment' (series vocabulary). YKI-002 I10 uses the v5 defaults (1.6 Hz, 9 px);
    new scenes use hz=1.0, amp=6 (P12 idle limit <= 1.1 Hz / <= 7 px)."""
    S = SS
    im = layer((w + 4) * S, (h + 30) * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S, h * S], radius=h * 0.42 * S, fill=PRIMARY)
    d.polygon([(w * 0.18 * S, (h - 4) * S), (w * 0.38 * S, (h - 4) * S), (w * 0.12 * S, (h + 26) * S)], fill=PRIMARY)
    for i in range(3):
        b = max(0.0, math.sin(2 * math.pi * hz * lt - i * 0.9))
        x, y, r = w * (0.3 + 0.2 * i), h / 2 - amp * b, h * 0.1
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=WHITE)
    return im


def ring(sc, cx, cy, rx, ry, col, width, alpha):
    if alpha <= 0.01: return
    S = SS
    im = layer(2 * rx * S + 4, 2 * ry * S + 4)
    ImageDraw.Draw(im).ellipse([2, 2, im.width - 3, im.height - 3], outline=col, width=int(width * S))
    sc.put(im, cx, cy, alpha=alpha)


def wiggle_line(sc, pts, col, width, alpha=1.0):
    if alpha <= 0.01: return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0 = min(xs) - width, min(ys) - width
    im = layer((max(xs) - x0 + width) * SS, (max(ys) - y0 + width) * SS)
    ImageDraw.Draw(im).line([((x - x0) * SS, (y - y0) * SS) for x, y in pts], fill=col, width=int(width * SS), joint="curve")
    sc.put(im, x0 + im.width / SS / 2, y0 + im.height / SS / 2, alpha=alpha)


def snow(sc, lt, n, seed, size=(14, 30), speed=(45, 90), col=ICE3, alpha=0.9, area=None):
    rng = random.Random(seed)
    x0, y0, x1, y1 = area or (0, 0, sc.w, sc.h)
    span = (y1 - y0) + 60
    for _ in range(n):
        x, ys, v = rng.uniform(x0 + 15, x1 - 15), rng.uniform(0, span), rng.uniform(*speed)
        s, ph, spin = rng.randint(*size), rng.uniform(0, 6.28), rng.choice((-1, 1)) * rng.uniform(20, 60)
        y = y0 - 30 + (ys + v * lt) % span
        edge = clamp01(min((y - (y0 - 30)) / 45, ((y1 + 30) - y) / 45))
        sc.put(flake(s, col), x + 12 * math.sin(1.4 * lt + ph), y, angle=spin * lt, alpha=alpha * edge)


# ================================================================ scenes  (sc, lt = s since scene in, cues = {name: rel s})
def s_hook_shiver(sc, lt, cues):
    """Hook: a shivering bundled-up character, snow falling behind and in front."""
    snow(sc, lt, 14, 11, alpha=0.75)
    sh = 3.5 * math.sin(2 * math.pi * 9 * lt)
    sc.put(character("🥶", 170), sc.w / 2 + sh, sc.h / 2 + 14 + 3 * math.sin(2 * math.pi * 0.7 * lt))
    snow(sc, lt, 5, 12, size=(26, 34), speed=(70, 100), alpha=0.9)


def s_frozen_person(sc, lt, cues):
    """'Minä olen kylmä' = a person who IS cold: a face frozen inside an ice block + red ✗ (with the buzz)."""
    cx, cy = sc.w / 2, sc.h / 2
    for k in range(6):
        a = lt * 0.9 + k * math.pi / 3
        sc.put(flake(24), cx + 178 * math.cos(a), cy + 92 * math.sin(a), angle=lt * 40 + k * 20, alpha=0.85)
    sc.put(emoji_img("😐", 128), cx, cy)
    sc.put(ice_block(204, 204), cx, cy)
    for dx, dy, ph in ((-62, -64, 0.0), (60, 52, 1.7), (36, -74, 3.1)):
        a = 0.5 + 0.5 * math.sin(lt * 4 + ph)
        sc.put(sparkle(24, WHITE), cx + dx, cy + dy, scale=0.6 + 0.4 * a, alpha=a)
    x = prog(lt, cues.get("x", 0.12), 0.25)
    sc.put(badge("x", 34), cx + 104, cy - 82, scale=popc(x), alpha=min(1.0, 3 * x))


def s_heart_touch(sc, lt, cues):
    """'cold heart / cold to touch': an ice heart (left) + a finger touching the drawn ice block (same ice as I2/I5), frost burst (right)."""
    cy = sc.h / 2
    hx, hy = 245, cy + 4 * math.sin(2 * math.pi * 0.8 * lt)
    sc.put(ice_heart(196), hx, hy)
    for dx, dy, ph in ((-92, -70, 0.0), (96, -58, 2.0), (80, 74, 4.0)):
        a = 0.5 + 0.5 * math.sin(lt * 4.5 + ph)
        sc.put(sparkle(26), hx + dx, hy + dy, scale=0.6 + 0.4 * a, alpha=a)
    bx = 585
    sc.put(ice_block(150, 150), bx, cy)
    tc = cues.get("touch", 0.7)
    x = prog(lt, tc - 0.3, 0.35)
    if x > 0:
        jit = 2.0 * math.sin(2 * math.pi * 11 * lt) if lt > tc else 0
        sc.put(emoji_img("👉", 108), bx - 300 + 172 * eio(x) + jit, cy + 6, alpha=min(1.0, 3 * x))
    b = lt - tc
    if b > 0:
        ph = (b % 1.1) / 1.1
        px, py = bx - 74, cy + 2
        for k in range(7):
            a = math.radians(-90 + k * 30 - 90)
            r0, r1 = 18 + 34 * ph, 34 + 46 * ph
            wiggle_line(sc, [(px + r0 * math.cos(a), py + r0 * math.sin(a)), (px + r1 * math.cos(a), py + r1 * math.sin(a))],
                        ICE3, 6, alpha=1 - ph)


def s_feel_cold(sc, lt, cues):
    """'Minulla on kylmä': the bundled character shivers, thermometer drops, cold ripples land ON the person; ✓ on the ding, then the shiver calms (±0.9 px) through both Finnish reads."""
    snow(sc, lt, 11, 23, alpha=0.7, area=(0, 50, sc.w, sc.h - 50))   # v6: keeps flakes >= 20 px from card H / subtitle box
    cx, cy = 300, 212
    ta = cues.get("at", 1e9)
    for k in range(3):
        p = lt - ta - k * 0.45
        if p < 0: continue
        p = (p % 1.35) / 1.35
        ring(sc, cx, cy + 4, 112 + 70 * p, 128 + 62 * p, ICE3, 6, (1 - p) * 0.85)
    calm = 1 - 0.7 * prog(lt, cues.get("ok", 1e9), 0.3)       # QA R4-04: ±3 px -> ±0.9 px once the ✓ lands (FI reads)
    sh = 3.0 * calm * math.sin(2 * math.pi * 9 * lt)
    sc.put(character("🥶", 150), cx + sh, cy)
    lvl = 0.72 - 0.56 * eio(prog(lt, 0.35, 1.5))
    sc.put(thermometer(300, lvl, ICE3), 590, 206)
    sc.put(flake(44, ICE4), 662, 70, angle=lt * 30)
    x = prog(lt, cues.get("ok", 1e9), 0.25)
    sc.put(badge("ok", 34), cx + 104, 66, scale=popc(x), alpha=min(1.0, 3 * x))


def s_at_me(sc, lt, cues):
    """minä -> minu-LLA = 'at me': an arrow points AT the cold mascot and a ❄ lands ON them (✓ you HAVE the
    sensation); contrast on 'not': a face frozen in the drawn ice block (✗ you ARE NOT the feeling)."""
    # strip box is 146 px tall; drawn content kept in rows 10..136 (>= 20 px to card G above and the subtitle box below)
    top, fx = 10, 262
    cy = top + 59                                   # face centre of the 118 px mascot
    g = eio(prog(lt, 0.15, 0.45))
    if g > 0.01:
        L = 150 * g
        sc.put(arrow(L, 16, PRIMARY), 50 + L / 2, cy)
    sc.put(bust("🥶", 118, 126), fx, top + 63)
    tm = cues.get("means", 1.5)
    x = prog(lt, tm, 0.6)
    lx, ly = fx + 44, 40                            # flake lands on the top-right of the head
    if x > 0:
        e = eio(x)
        px = 60 + (lx - 60) * e
        py = cy + (ly - cy) * e - 14 * math.sin(math.pi * e)
        sc.put(flake(52, ICE3), px, py, angle=lt * 60, alpha=min(1.0, 4 * x))
    if x >= 1:
        p = ((lt - tm - 0.6) % 1.4) / 1.4
        ring(sc, fx, cy, 66 + 10 * p, 56 + 4 * p, ICE3, 4, (1 - p) * 0.7)
    xb = prog(lt, cues.get("have", 1e9), 0.25)
    sc.put(badge("ok", 24), fx + 74, 108, scale=popc(xb), alpha=min(1.0, 3 * xb))
    xn = prog(lt, cues.get("not", 1e9), 0.3)
    if xn > 0:
        rx, ry, s, a = 560, 73, popc(xn), min(1.0, 3 * xn)
        sc.put(emoji_img("😐", 88), rx, ry, scale=s, alpha=a)
        sc.put(ice_block(124, 124), rx, ry, scale=s, alpha=a)
        sc.put(badge("x", 24), rx + 74, 108, scale=s, alpha=a)


def s_hot(sc, lt, cues):
    """'Minulla on kuuma': spinning sun, sweating face with heat shimmer, thermometer rising."""
    sc.put(sun(78, 22 * lt), 160, 140)
    fx, fy = 395, 300 + 3 * math.sin(2 * math.pi * 0.9 * lt)
    for k, x0 in enumerate((348, 395, 442)):
        ph = lt * 5 + k * 1.3
        pts = [(x0 + 6 * math.sin(ph + i * 0.7), 186 - i * 6) for i in range(10)]
        wiggle_line(sc, pts, SUN1, 6, alpha=0.45 + 0.4 * math.sin(lt * 3 + k))
    sc.put(emoji_img("🥵", 200), fx, fy)
    for k in range(2):
        p = ((lt + k * 0.55) % 1.1) / 1.1
        sc.put(drop(30), fx - 92 - 4 * p, fy - 30 + 70 * p, alpha=math.sin(math.pi * p))
    lvl = 0.2 + 0.7 * eio(prog(lt, 0.25, 1.8))
    sc.put(thermometer(340, lvl, HEAT), 640, 272)


def s_hungry(sc, lt, cues):
    """'Minulla on nälkä': drooling face 🤤 (wants food, held still) + an empty plate that rattles, with dark rumble lines at the plate."""
    env = 0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * lt)
    sc.put(emoji_img("🤤", 160), 250, 165)
    px, py = 545, 170
    for side in (-1, 1):
        for k in range(3):
            y = py - 22 + k * 22
            x0 = px + side * (112 + k * 6)
            pts = [(x0 + side * i * 9, y + (7 if i % 2 else -7) * (0.6 + 0.4 * env)) for i in range(5)]
            wiggle_line(sc, pts, GREY3, 5, alpha=0.6 + 0.4 * env)
    # rattle capped at 1.8° (≈ ±3 px at the rim), pulsing at 1.1 Hz
    sc.put(emoji_img("🍽", 190), px, py, angle=1.8 * math.sin(2 * math.pi * 6 * lt) * env)


def s_happy_tired(sc, lt, cues):
    """Contrast (Minä olen): happy and tired ARE the person — a bouncing smile and a sleepy face with Zzz."""
    sc.put(emoji_img("😊", 104), 215, 72 - 7 * abs(math.sin(2 * math.pi * 1.1 * lt)))
    sc.put(emoji_img("😴", 104), 465, 72, angle=4 * math.sin(2 * math.pi * 0.5 * lt))
    for k, px in enumerate((34, 28, 24)):
        p = (lt * 0.8 + k / 3) % 1
        sc.put(text_img("Z", px, PRIMARY), 532 + 62 * p, 70 - 46 * p, alpha=math.sin(math.pi * p))


def s_thirst_glass(sc, lt, cues):
    """Quiz 'thirst = ?': an empty glass and a big '?'; on 'jano' the drops fall in and the glass fills."""
    gx, gy, gw, gh = 330, 300, 200, 270
    tf = cues.get("fill", 1e9)
    lvl = 0.74 * eio(prog(lt, tf + 0.15, 0.5))
    sc.put(glass(gw, gh, lvl, lt * 6), gx, gy)
    for k, dx in enumerate((-40, 0, 40)):
        fall = eio(prog(lt, tf - 0.05 + k * 0.06, 0.35))
        y = 70 + 4 * math.sin(lt * 3 + k) + fall * 210
        sc.put(drop(34 if k == 1 else 28), gx + dx, y, alpha=1 - clamp01((fall - 0.8) / 0.2))
    q = 1 - prog(lt, tf, 0.3)
    sc.put(text_img("?", 170, PRIMARY), 575, 200 + 8 * math.sin(2 * math.pi * 0.8 * lt), scale=0.85 + 0.15 * q, alpha=q)
    if lt > tf:
        for k, (vx, ph) in enumerate(((-60, 0.2), (55, 0.6), (-30, 1.1), (38, 1.5), (0, 1.9))):
            a = 0.5 + 0.5 * math.sin(lt * 4.2 + ph * 3)
            sc.put(sparkle(26), gx + vx * 2.6, gy - 150 + 60 * math.sin(ph * 2.0), scale=0.6 + 0.4 * a, alpha=a * prog(lt, tf + 0.4, 0.3))


def s_comment(sc, lt, cues):
    """'How do you say I'm thirsty? Write it in the comments': the full glass; a typing speech bubble pops on 'Write'."""
    sc.put(glass(80, 110, 0.74, lt * 6), 255, 76)
    x = prog(lt, cues.get("write", 0.0), 0.25)
    sc.put(bubble(196, 96, lt), 478, 76 + 3 * math.sin(2 * math.pi * 0.8 * lt), scale=popc(x), alpha=min(1.0, 3 * x))


# ================================================================ series vocabulary added 2026-12-19 (YKI-001 v7 / YKI-003 v5)
# learner  = the channel's neutral person (same flat bust as the mascot: navy coat; white shirt collar, NO scarf —
#            the orange scarf + 🥶 stays reserved for "has a sensation"). Face = Segoe emoji, chosen per meaning.
# house    = "home / koti" (flat: navy roof, light brand-tint walls, warm door, glass windows; lit = warm #FDBA74)
# building = "apartment block / where you live" (brand mid-blue block, window grid); pin = "this place / city"
# spoken bubble (light brand tint, no dots) = something said aloud; typing bubble (navy + dots) = write a comment
# exam paper / certificate + Finnish flag = the YKI exam (the flag is the engine's 🇫🇮 drawing, same proportions)
# subtest symbols = the SAME emoji as the YKI-001 recap card: 📖 reading, 🎧 listening, ✍️ writing, 🗣️ speaking
# warm heart = "I like" (opinion); puzzle pieces = joining an opinion and its reason (koska)
TINT = (0xD8, 0xE0, 0xED)          # light brand tint (PRIMARY 16 % on white): walls, spoken bubble, page
MID = (0x3B, 0x63, 0xB0)           # brand mid-blue (same as the card stair / scale blocks): building, writing ink
FLAG_BLUE = (0x00, 0x2F, 0x6C)     # engine draw_runs() flag cross


@lru_cache(maxsize=16)
def learner(face, px, coat=PRIMARY, dark=(0x08, 0x2C, 0x6A)):
    """Neutral learner bust: emoji face + navy coat + white shirt collar (no scarf)."""
    S = SS
    W, H = int(px * 1.5 * S), int(px * 1.8 * S)
    im = layer(W, H)
    d = ImageDraw.Draw(im)
    cx = W / 2
    d.rounded_rectangle([cx - px * 0.66 * S, px * 0.9 * S, cx + px * 0.66 * S, H + px * 0.5 * S], radius=px * 0.48 * S, fill=coat)
    d.polygon([(cx - px * 0.24 * S, px * 0.86 * S), (cx + px * 0.24 * S, px * 0.86 * S), (cx, px * 1.34 * S)], fill=WHITE)
    lw = int(px * 0.045 * S)
    d.line([(cx - px * 0.27 * S, px * 0.9 * S), (cx - px * 0.02 * S, px * 1.38 * S)], fill=dark, width=lw)
    d.line([(cx + px * 0.27 * S, px * 0.9 * S), (cx + px * 0.02 * S, px * 1.38 * S)], fill=dark, width=lw)
    d.line([(cx, px * 1.38 * S), (cx, H)], fill=dark, width=int(px * 0.03 * S))
    e = emoji_img(face, px)
    comp(im, e, cx - e.width / 2, px * 0.5 * S - e.height / 2)
    f0 = int(H * 0.8)
    ramp = Image.linear_gradient("L").resize((W, H - f0)).point(lambda v: 255 - v)
    a = im.getchannel("A")
    a.paste(ImageChops.multiply(a.crop((0, f0, W, H)), ramp), (0, f0))
    im.putalpha(a)
    return im


def _shadowed_sheet(w, h, radius=10):
    S = SS
    im = layer((w + 10) * S, (h + 10) * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8 * S, 8 * S, (w + 8) * S, (h + 8) * S], radius=radius * S, fill=GREY1 + (150,))
    d.rounded_rectangle([0, 0, w * S, h * S], radius=radius * S, fill=WHITE)
    return im, d


def exam_paper(w, h, fills):
    """Exam sheet: navy header bar, 4 answer rows; fills[k] in 0..1 = row k filled in (mid-blue ink)."""
    S = SS
    im, d = _shadowed_sheet(w, h)
    d.rounded_rectangle([0, 0, w * S, h * 0.16 * S], radius=10 * S, fill=PRIMARY)
    d.rectangle([0, h * 0.09 * S, w * S, h * 0.16 * S], fill=PRIMARY)
    for k in range(4):
        y = h * (0.3 + 0.18 * k)
        d.rounded_rectangle([w * 0.1 * S, (y - 11) * S, (w * 0.1 + 22) * S, (y + 11) * S], radius=5 * S, fill=GREY2)
        x0, x1 = w * 0.1 + 38, w * 0.88
        d.rounded_rectangle([x0 * S, (y - 6) * S, x1 * S, (y + 6) * S], radius=6 * S, fill=GREY1)
        f = clamp01(fills[k] if k < len(fills) else 0)
        if f > 0.01:
            d.rounded_rectangle([x0 * S, (y - 6) * S, (x0 + (x1 - x0) * f) * S, (y + 6) * S], radius=6 * S, fill=MID)
    return im


def text_page(w, h, sweeps):
    """A page of text (4 grey lines); sweeps[k] in 0..1 = how far line k has been read (brand blue)."""
    S = SS
    im, d = _shadowed_sheet(w, h)
    for k in range(4):
        y = h * (0.22 + 0.19 * k)
        x0, x1 = w * 0.1, w * (0.9 if k < 3 else 0.62)
        d.rounded_rectangle([x0 * S, (y - 7) * S, x1 * S, (y + 7) * S], radius=7 * S, fill=GREY1)
        f = clamp01(sweeps[k] if k < len(sweeps) else 0)
        if f > 0.01:
            d.rounded_rectangle([x0 * S, (y - 7) * S, (x0 + (x1 - x0) * f) * S, (y + 7) * S], radius=7 * S, fill=MID)
    return im


@lru_cache(maxsize=8)
def certificate(w, h):
    """Official certificate: white sheet, navy inner border, title bar + text lines (no text)."""
    S = SS
    im, d = _shadowed_sheet(w, h, radius=8)
    m = 14
    d.rounded_rectangle([m * S, m * S, (w - m) * S, (h - m) * S], radius=6 * S, outline=PRIMARY, width=int(5 * S))
    d.rounded_rectangle([w * 0.22 * S, h * 0.2 * S, w * 0.78 * S, (h * 0.2 + 16) * S], radius=8 * S, fill=PRIMARY)
    for k, (a, b) in enumerate(((0.18, 0.82), (0.18, 0.7), (0.18, 0.5))):
        y = h * (0.45 + 0.15 * k)
        d.rounded_rectangle([w * a * S, (y - 5) * S, w * b * S, (y + 5) * S], radius=5 * S, fill=GREY1)
    return im


@lru_cache(maxsize=8)
def seal(r):
    """Rosette seal with two ribbon tails (brand blues)."""
    S = SS
    n = int(2.4 * r * S)
    im = layer(n, n * 1.3)
    d = ImageDraw.Draw(im)
    c = n / 2
    for sx in (-1, 1):
        x0 = c + sx * r * 0.25 * S
        d.polygon([(x0 - r * 0.28 * S, c), (x0 + r * 0.28 * S, c), (x0 + sx * r * 0.45 * S + r * 0.25 * S, c + r * 1.75 * S),
                   (x0 + sx * r * 0.45 * S, c + r * 1.5 * S), (x0 + sx * r * 0.45 * S - r * 0.25 * S, c + r * 1.75 * S)], fill=MID)
    pts = []
    for k in range(32):
        a = math.radians(k * 360 / 32)
        rr = r * (1.0 if k % 2 == 0 else 0.9) * S
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=PRIMARY)
    d.ellipse([c - r * 0.7 * S, c - r * 0.7 * S, c + r * 0.7 * S, c + r * 0.7 * S], outline=WHITE, width=int(4 * S))
    return im


@lru_cache(maxsize=4)
def fi_flag(w, pole_h):
    """Finnish flag on a pole — same drawing as the engine's 🇫🇮 (white field, #002F6C cross at 0.30 w, cross 0.26 h)."""
    S = SS
    fw, fh = w, w * 0.626
    im = layer((w + 20) * S, pole_h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 10 * S, pole_h * S], radius=5 * S, fill=GREY3)
    d.ellipse([-3 * S, -6 * S, 13 * S, 10 * S], fill=GREY3)
    x0, y0 = 10 * S, 8 * S
    d.rectangle([x0, y0, x0 + fw * S, y0 + fh * S], fill=WHITE, outline=(200, 205, 215), width=int(3 * S))
    cw = fh * 0.26
    d.rectangle([x0 + fw * 0.30 * S, y0, x0 + (fw * 0.30 + cw) * S, y0 + fh * S], fill=FLAG_BLUE)
    d.rectangle([x0, y0 + (fh / 2 - cw / 2) * S, x0 + fw * S, y0 + (fh / 2 + cw / 2) * S], fill=FLAG_BLUE)
    return im


def house(w, lit=0.0):
    """Home: navy roof + chimney, light brand-tint walls, warm door, two windows (lit -> warm light)."""
    S = SS
    im = layer(w * S, w * S)
    d = ImageDraw.Draw(im)
    d.rectangle([w * 0.66 * S, w * 0.1 * S, w * 0.78 * S, w * 0.34 * S], fill=PRIMARY)
    d.rectangle([w * 0.12 * S, w * 0.42 * S, w * 0.88 * S, w * 0.99 * S], fill=TINT)
    d.polygon([(0, w * 0.47 * S), (w * 0.5 * S, w * 0.04 * S), (w * S, w * 0.47 * S)], fill=PRIMARY)
    d.rounded_rectangle([w * 0.42 * S, w * 0.66 * S, w * 0.58 * S, w * 0.99 * S], radius=w * 0.03 * S, fill=SUN2)
    d.ellipse([w * 0.53 * S, w * 0.81 * S, w * 0.56 * S, w * 0.84 * S], fill=SUN0)
    win = lerp(ICE1, SUN0, clamp01(lit))
    for x in (0.2, 0.64):
        d.rounded_rectangle([w * x * S, w * 0.56 * S, w * (x + 0.16) * S, w * 0.72 * S], radius=w * 0.02 * S, fill=win)
        d.line([(w * (x + 0.08) * S, w * 0.56 * S), (w * (x + 0.08) * S, w * 0.72 * S)], fill=WHITE, width=int(w * 0.018 * S))
        d.line([(w * x * S, w * 0.64 * S), (w * (x + 0.16) * S, w * 0.64 * S)], fill=WHITE, width=int(w * 0.018 * S))
    return im


def building(w, h, lit=(), amt=0.0, floors=3, cols=3):
    """Apartment block (brand mid-blue), window grid; windows in `lit` ((floor, col), floor 0 = top) glow warm by amt."""
    S = SS
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S, h * S], radius=w * 0.04 * S, fill=MID)
    d.rectangle([0, 0, w * S, h * 0.07 * S], fill=PRIMARY)
    top, bot = h * 0.14, h * 0.78
    fh = (bot - top) / floors
    ww = w * 0.8 / cols
    for f in range(floors):
        for c in range(cols):
            x0 = w * 0.1 + c * ww + ww * 0.15
            y0 = top + f * fh + fh * 0.15
            col = lerp(ICE1, SUN0, amt) if (f, c) in lit else ICE1
            d.rounded_rectangle([x0 * S, y0 * S, (x0 + ww * 0.7) * S, (y0 + fh * 0.7) * S], radius=4 * S, fill=col)
    d.rounded_rectangle([w * 0.4 * S, h * 0.83 * S, w * 0.6 * S, h * S], radius=4 * S, fill=PRIMARY)
    return im


@lru_cache(maxsize=8)
def pin(px):
    """Map pin = 'this place' (brand navy, white centre)."""
    S = SS
    w = px * 0.72
    im = layer(w * S, px * S)
    d = ImageDraw.Draw(im)
    r = w / 2
    d.ellipse([0, 0, w * S, w * S], fill=PRIMARY)
    d.polygon([(w * 0.08 * S, r * 1.3 * S), (w * 0.92 * S, r * 1.3 * S), (r * S, px * S)], fill=PRIMARY)
    d.ellipse([(r - r * 0.4) * S, (r - r * 0.4) * S, (r + r * 0.4) * S, (r + r * 0.4) * S], fill=WHITE)
    return im


def spoken_bubble(w, h, tail="left"):
    """Speech bubble for something SAID (light brand tint, no typing dots)."""
    S = SS
    im = layer((w + 4) * S, (h + 30) * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S, h * S], radius=h * 0.32 * S, fill=TINT)
    if tail == "left":
        d.polygon([(w * 0.14 * S, (h - 4) * S), (w * 0.34 * S, (h - 4) * S), (w * 0.08 * S, (h + 26) * S)], fill=TINT)
    else:
        d.polygon([(w * 0.66 * S, (h - 4) * S), (w * 0.86 * S, (h - 4) * S), (w * 0.92 * S, (h + 26) * S)], fill=TINT)
    return im


def sound_arcs(sc, x0, cy, lt, direction=1, n=3, span=150, h=120, period=1.2, col=MID, width=7, alpha=1.0):
    """Sound waves travelling away from x0 (direction +1 = to the right): arcs grow, fade in, fade out. 1/period Hz."""
    for k in range(n):
        p = ((lt / period) + k / n) % 1.0
        r = 24 + span * p
        a = alpha * math.sin(math.pi * p) * 0.95
        if a <= 0.02: continue
        hh = h * (0.45 + 0.55 * p)
        # draw the outer half of an ellipse of radius r (only the side facing `direction`)
        big = layer((2 * r + width) * SS, (hh + width) * SS)
        ImageDraw.Draw(big).arc([width / 2 * SS, width / 2 * SS, (2 * r + width / 2) * SS, (hh + width / 2) * SS],
                                -50 if direction > 0 else 130, 50 if direction > 0 else 230, fill=col, width=int(width * SS))
        half = big.crop((int((r + width / 2) * SS), 0, big.width, big.height)) if direction > 0 else \
            big.crop((0, 0, int((r + width / 2) * SS), big.height))
        cx = x0 + direction * (half.width / SS / 2)
        sc.put(half, cx, cy, alpha=a)


@lru_cache(maxsize=8)
def warm_heart(px):
    """'I like' heart: warm orange gradient (never red: red = wrong), soft highlight, no outline."""
    n = px * SS
    pts = []
    for i in range(160):
        t = 2 * math.pi * i / 160
        pts.append((16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    sx, sy = (n * 0.94) / (max(xs) - min(xs)), (n * 0.88) / (max(ys) - min(ys))
    P = [((x - min(xs)) * sx + n * 0.03, (y - min(ys)) * sy + n * 0.06) for x, y in pts]
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).polygon(P, fill=255)
    import numpy as np
    g = np.linspace(0, 1, n)[:, None, None]
    arr = (np.array(SUN1)[None, None, :] * (1 - g) + np.array(HEAT)[None, None, :] * g).repeat(n, axis=1)
    im = Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")
    im.putalpha(mask)
    hl = layer(n, n)
    ImageDraw.Draw(hl).ellipse([n * 0.18, n * 0.18, n * 0.36, n * 0.32], fill=(255, 255, 255, 170))
    hl.putalpha(ImageChops.darker(hl.getchannel("A"), mask))
    im.alpha_composite(hl)
    return im


def puzzle(w, h, col, tab_right=False, socket_left=False):
    """Flat puzzle piece: rounded body; a round tab sticking out on the right and/or a round socket on the left."""
    S = SS
    r = h * 0.19
    im = layer((w + r * 2 + 4) * S, (h + 4) * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S, h * S], radius=h * 0.12 * S, fill=col)
    if tab_right:
        d.ellipse([(w - r * 0.35) * S, (h / 2 - r) * S, (w + r * 1.65) * S, (h / 2 + r) * S], fill=col)
    if socket_left:
        m = Image.new("L", im.size, 255)
        rs = r * 1.06
        ImageDraw.Draw(m).ellipse([(-rs * 0.35 - 0.06 * r) * S, (h / 2 - rs) * S, (rs * 1.65) * S, (h / 2 + rs) * S], fill=0)
        im.putalpha(ImageChops.darker(im.getchannel("A"), m))
    return im


# ---------------------------------------------------------------- YKI-001 scenes (v7)
def s_exam_hook(sc, lt, cues):
    """Hook 'Taking YKI? The whole exam in 40 s': the learner next to a YKI exam sheet whose 4 answer rows fill in fast, one after another (= all 4 parts, quickly)."""
    sc.put(learner("🙂", 160), 250, 200 + 3 * math.sin(2 * math.pi * 0.8 * lt))
    f0 = cues.get("fill", 1.2)
    fills = [eio(prog(lt, f0 + 0.24 * k, 0.24)) for k in range(4)]
    sc.put(rotate(exam_paper(240, 290, tuple(round(f, 3) for f in fills)), 4), 560, 196)


def s_official_test(sc, lt, cues):
    """'Finland's official language test for adults': Finnish flag (Finland's), an official certificate whose seal pops on 'official', the adult learner on 'adults'."""
    sc.put(fi_flag(132, 240), 216, 140)
    sc.put(certificate(260, 190), 440, 132)
    x = prog(lt, cues.get("official", 0.4), 0.25)
    sc.put(seal(34), 540, 196, scale=popc(x), alpha=min(1.0, 3 * x))
    xa = prog(lt, cues.get("adults", 1.2), 0.25)
    sc.put(learner("🙂", 118), 690, 152, scale=popc(xa), alpha=min(1.0, 3 * xa))


def s_reading(sc, lt, cues):
    """Subtest 1 'Reading / tekstin ymmärtäminen' (understanding text): 📖 (same icon as the recap card) + a page whose lines are read one by one."""
    sc.put(emoji_img("📖", 168), 270, 118 + 3 * math.sin(2 * math.pi * 0.8 * lt))
    sw = [eio(prog(lt, 0.25 + 0.55 * k, 0.55)) for k in range(4)]
    sc.put(text_page(300, 180, tuple(round(s, 3) for s in sw)), 560, 118)


def s_listening(sc, lt, cues):
    """Subtest 2 'Listening / puheen ymmärtäminen' (understanding speech): 🎧 (recap-card icon) with sound waves arriving from both sides."""
    cx, cy = 390, 118
    sound_arcs(sc, cx - 250, cy, lt, direction=1, span=120, h=130)
    sound_arcs(sc, cx + 250, cy, lt, direction=-1, span=120, h=130)
    sc.put(emoji_img("🎧", 170), cx, cy + 3 * math.sin(2 * math.pi * 0.8 * lt))


def s_writing(sc, lt, cues):
    """Subtest 3 'Writing / kirjoittaminen': ✍️ (recap-card icon) writes two lines on a sheet; the hand moves on the EN label and rests during the Finnish read."""
    S = SS
    px, py, pw, ph = 430, 122, 360, 190
    page, d = _shadowed_sheet(pw, ph)
    lines = (((0.1, 0.5), 0.35, 0.88), ((0.62, 1.0), 0.65, 0.66))     # (t0, t1), row y (x ph), right end (x pw)
    pos = []
    for k, ((t0, t1), yr, xr) in enumerate(lines):
        p = eio(prog(lt, t0, t1 - t0))
        y, x0, x1 = ph * yr, pw * 0.1, pw * xr
        if p > 0:
            n = max(2, int(40 * p))
            pts = [((x0 + (x1 - x0) * p * i / (n - 1)) * S, (y + 7 * math.sin(i * 0.9 + k)) * S) for i in range(n)]
            d.line(pts, fill=MID, width=int(6 * S), joint="curve")
        pos.append((x0 + (x1 - x0) * p, y))
    sc.put(page, px + 5, py + 5)
    # pen tip: along line 1, a smooth return to the start of line 2 (0.5–0.62 s), then along line 2
    r = eio(prog(lt, 0.5, 0.12))
    if lt < 0.62:
        tx = pos[0][0] + (pw * 0.1 - pos[0][0]) * r
        ty = pos[0][1] + (pos[1][1] - pos[0][1]) * r
    else:
        tx, ty = pos[1]
    hx, hy = px - pw / 2 + tx, py - ph / 2 + ty
    calm = 2 * math.sin(2 * math.pi * 0.8 * lt) * prog(lt, 1.0, 0.3)
    sc.put(emoji_img("✍️", 140), hx + 44, hy - 46 + calm)


def s_speaking(sc, lt, cues):
    """Subtest 4 'Speaking / puhuminen': 🗣️ (recap-card icon) with sound waves going out from the mouth."""
    cx, cy = 300, 118
    sc.put(emoji_img("🗣️", 172), cx, cy + 3 * math.sin(2 * math.pi * 0.8 * lt))
    sound_arcs(sc, cx + 100, cy - 6, lt, direction=1, span=200, h=150)


def s_comment_nervous(sc, lt, cues):
    """Recap 'Which part scares you most? Tell me in the comments': the learner with 😬 (as on the card); the typing bubble (= write a comment, series vocabulary) pops on 'Tell'."""
    sc.put(learner("😬", 130), 250, 122 + 2 * math.sin(2 * math.pi * 0.8 * lt))
    x = prog(lt, cues.get("write", 0.5), 0.25)
    sc.put(bubble(196, 96, lt, hz=1.0, amp=6), 500, 100 + 3 * math.sin(2 * math.pi * 0.8 * lt), scale=popc(x), alpha=min(1.0, 3 * x))


# ---------------------------------------------------------------- YKI-003 scenes (v5)
def s_home_hook(sc, lt, cues):
    """Hook 'Describe your home in three sentences': the home (drawn house) and three spoken bubbles popping one by one (= three sentences)."""
    sc.put(house(250), 390, 175)
    for k, (bx, by, tail) in enumerate(((140, 92, "right"), (640, 84, "left"), (650, 236, "left"))):
        x = prog(lt, cues.get(f"b{k + 1}", 1.0 + 0.3 * k), 0.25)
        if x <= 0: continue
        b = spoken_bubble(150, 84, tail)
        ImageDraw.Draw(b).rounded_rectangle([30 * SS, 30 * SS, 120 * SS, 52 * SS], radius=11 * SS, fill=PRIMARY)
        sc.put(b, bx, by + 2 * math.sin(2 * math.pi * 0.8 * lt + k), scale=popc(x), alpha=min(1.0, 3 * x))


def s_task_speak(sc, lt, cues):
    """'Speaking practice … The task: Kerro kodistasi' (tell about your home): the learner speaks (sound waves); on 'Kerro' a spoken bubble with the home pops."""
    sc.put(learner("🙂", 150), 210, 176 + 2 * math.sin(2 * math.pi * 0.8 * lt))
    sound_arcs(sc, 286, 112, lt, direction=1, span=130, h=120, alpha=1 - prog(lt, cues.get("kerro", 9e9), 0.3))
    x = prog(lt, cues.get("kerro", 9e9), 0.25)
    if x > 0:
        sc.put(spoken_bubble(290, 206, "left"), 545, 130, scale=popc(x), alpha=min(1.0, 3 * x))
        sc.put(house(150), 545, 106, scale=popc(prog(lt, cues["kerro"] + 0.12, 0.25)), alpha=min(1.0, 3 * x))


def s_where_live(sc, lt, cues):
    """Step 1 'Asun kaksiossa Tampereella' (I live in a 2-room flat in Tampere): an apartment block; on 'kaksiossa' two windows of one flat light up (2 rooms); on 'Tampereella' a map pin lands on it (this city)."""
    xl = eio(prog(lt, cues.get("flat", 0.6), 0.35))
    sc.put(building(230, 220, lit=((1, 0), (1, 1)), amt=xl), 390, 208)
    if xl > 0.01:
        p = prog(lt, cues["flat"], 0.25)
        sc.put(sparkle(26, SUN1), 302, 160, scale=popc(p) * 0.9, alpha=(1 - prog(lt, cues["flat"] + 0.5, 0.4)) * min(1.0, 3 * p))
    xp = prog(lt, cues.get("city", 1.4), 0.35)
    if xp > 0:
        e = eout(xp)
        sc.put(pin(92), 470, 66 - 22 * (1 - e), alpha=min(1.0, 3 * xp), scale=popc(prog(lt, cues["city"] + 0.25, 0.25)) if xp >= 0.7 else 1.0)


def s_your_city(sc, lt, cues):
    """'Swap in your own city': three different places side by side; the pin (recall) hops from the Tampere block to another city on 'own'."""
    sc.put(building(150, 140), 200, 160)
    sc.put(house(150), 400, 155)
    sc.put(building(140, 150, floors=3, cols=2), 600, 155)    # ground line y230 for all three
    h = eio(prog(lt, cues.get("hop", 0.6), 0.5))
    cy = 62 + (52 - 62) * h - 16 * math.sin(math.pi * h)     # tip on block A roof (y92) -> block C roof (y82)
    sc.put(pin(60), 200 + 400 * h, cy)


def s_koska_link(sc, lt, cues):
    """Step 3 'your opinion, plus a reason with koska': an opinion piece (warm heart = I like) and a reason piece (?) snap together on 'koska' (koska = because joins them)."""
    w, h = 200, 150
    j = eio(prog(lt, cues.get("koska", 1.5), 0.45))
    lx, rx0, rx1, cy = 285, 605, 495, 128
    click = popc(prog(lt, cues.get("koska", 1.5) + 0.45, 0.25)) if j >= 1 else 1.0
    L = puzzle(w, h, PRIMARY, tab_right=True)
    sc.put(L, lx + (L.width / SS - w) / 2, cy, scale=click)
    sc.put(warm_heart(88), lx, cy + 2, scale=click)
    R = puzzle(w, h, TINT, socket_left=True)
    rx = rx0 + (rx1 - rx0) * j
    sc.put(R, rx + (R.width / SS - w) / 2, cy, scale=click)
    sc.put(text_img("?", 104, PRIMARY), rx + 6, cy, scale=click)
    if j >= 1:
        p = prog(lt, cues["koska"] + 0.45, 0.6)
        for k in range(6):
            a = math.radians(-90 + k * 60)
            sc.put(sparkle(22, SUN1), lx + 100 + 30 * math.cos(a) * (1 + 1.6 * p), cy + 30 * math.sin(a) * (1 + 1.6 * p), alpha=(1 - p))


def s_like_home(sc, lt, cues):
    """'Pidän kodistani, koska se on valoisa ja rauhallinen': the home; a warm heart pops on 'Pidän' (I like), the sun comes out and the windows light up on 'valoisa' (bright), the calm learner 😌 on 'rauhallinen' (peaceful)."""
    xs = prog(lt, cues.get("bright", 1.8), 0.3)
    sc.put(sun(46, 10 * lt), 150, 96, scale=popc(xs), alpha=min(1.0, 3 * xs))
    sc.put(house(220, lit=eio(prog(lt, cues.get("bright", 1.8), 0.4))), 390, 150)
    xh = prog(lt, cues.get("like", 0.15), 0.25)
    sc.put(warm_heart(78), 505, 62 + 2 * math.sin(2 * math.pi * 0.8 * lt), scale=popc(xh), alpha=min(1.0, 3 * xh))
    xc = prog(lt, cues.get("calm", 2.7), 0.3)
    sc.put(learner("😌", 110), 668, 150, scale=popc(xc), alpha=min(1.0, 3 * xc))


def s_comment_learner(sc, lt, cues):
    """Recap 'Now you: describe your home in one Finnish sentence in the comments': the learner; the typing bubble (= write a comment) pops on 'Now'."""
    sc.put(learner("🙂", 130), 250, 122 + 2 * math.sin(2 * math.pi * 0.8 * lt))
    x = prog(lt, cues.get("write", 0.3), 0.25)
    sc.put(bubble(196, 96, lt, hz=1.0, amp=6), 500, 100 + 3 * math.sin(2 * math.pi * 0.8 * lt), scale=popc(x), alpha=min(1.0, 3 * x))


# ================================================================ series vocabulary added 2026-12-21 (YKI-004 / YKI-005)
# Fixed meanings (QA, consistency log 2026-12-21) — each symbol is defined ONCE here:
# second_person = the other person (landlord, neighbour, friend): the learner bust with a SLATE coat; the card gives the role
# key (slate), handed over = renting / getting a flat (never "rent" as money)
# two busts + slate wall = neighbours;  wrench (slate) = maintenance (huolto);  paint_roller (mid-blue, slate handle) =
# renovation (remontti) — never swapped;  coffee_cup (mid-blue, slate steam) = coffee / meeting a friend
# calendar_page (navy header, 7 columns, ONE mid-blue dot, no letters/numbers) = a day; column 6 = lauantai (week starts Monday)
# learner 🤒 = ill (kipeä), never the 🥶 mascot
SLATE, SLATE_D = GREY3, (0x47, 0x55, 0x69)
PAINT = (0xA6, 0xB8, 0xDA)         # fresh paint = MID tint
BOB = 2 * math.pi * 0.8            # idle bob: 0.8 Hz


def second_person(face, px):
    """The other person: learner bust, slate coat, white collar, no scarf."""
    return learner(face, px, SLATE, SLATE_D)


@lru_cache(maxsize=8)
def key_img(length):
    """Door key, slate, lying horizontally: ring bow on the left, two teeth on the right."""
    S, L = SS, length
    h = L * 0.46
    im = layer(L * S, h * S)
    d = ImageDraw.Draw(im)
    r, cy = h / 2, h / 2
    d.rounded_rectangle([r * 1.6 * S, (cy - L * 0.05) * S, (L - 1) * S, (cy + L * 0.05) * S], radius=L * 0.03 * S, fill=SLATE)
    for x, n in ((0.74, 0.17), (0.88, 0.21)):
        d.rounded_rectangle([L * x * S, cy * S, L * (x + 0.075) * S, (cy + L * n) * S], radius=L * 0.015 * S, fill=SLATE)
    d.ellipse([0, 0, 2 * r * S - 1, 2 * r * S - 1], fill=SLATE)
    d.ellipse([r * 0.5 * S, r * 0.5 * S, r * 1.5 * S, r * 1.5 * S], fill=(0, 0, 0, 0))
    return im


@lru_cache(maxsize=8)
def wall_img(w, h):
    """One vertical slate wall (the wall between two flats)."""
    im = layer(w * SS, h * SS)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=6 * SS, fill=SLATE)
    return im


@lru_cache(maxsize=8)
def hex_nut(r):
    im = layer(2 * r * SS + 4, 2 * r * SS + 4)
    d, c = ImageDraw.Draw(im), r * SS + 2
    d.polygon([(c + r * SS * math.cos(math.radians(60 * k)), c + r * SS * math.sin(math.radians(60 * k))) for k in range(6)], fill=GREY2)
    q = r * 0.45 * SS
    d.ellipse([c - q, c - q, c + q, c + q], fill=WHITE)
    return im


@lru_cache(maxsize=8)
def wrench(length):
    """Open-ended spanner, slate, vertical, jaw at the top. Canvas centre = centre of the jaw (so it turns around the nut)."""
    S, L = SS, length
    R = L * 0.19
    n = int(2 * (L - R) * S)
    im = layer(n, n)
    d = ImageDraw.Draw(im)
    c = n / 2
    hw = L * 0.068
    d.rounded_rectangle([c - hw * S, c, c + hw * S, c + (L - R - 2) * S], radius=hw * S, fill=SLATE)
    d.ellipse([c - R * S, c - R * S, c + R * S, c + R * S], fill=SLATE)
    m = Image.new("L", im.size, 255)
    md = ImageDraw.Draw(m)
    j = R * 0.52                       # jaw opening (flat to flat of the nut)
    md.rectangle([c - j * S, c - R * 1.2 * S, c + j * S, c + R * 0.12 * S], fill=0)
    md.polygon([(c - j * S, c + R * 0.1 * S), (c + j * S, c + R * 0.1 * S), (c, c + j * 1.05 * S)], fill=0)
    hy = c + (L - R - hw * 1.6) * S
    md.ellipse([c - hw * 0.45 * S, hy - hw * 0.45 * S, c + hw * 0.45 * S, hy + hw * 0.45 * S], fill=0)
    im.putalpha(ImageChops.darker(im.getchannel("A"), m))
    return im


@lru_cache(maxsize=8)
def paint_roller(h):
    """Paint roller lying on its side (cylinder vertical on the left, slate frame + grip to the right). h = cylinder length.
    Returns an image h*1.5 wide; the cylinder is its left h*0.36."""
    S = SS
    w, cw = h * 1.5, h * 0.36
    im = layer(w * S, (h + 2) * S)
    d = ImageDraw.Draw(im)
    lw = h * 0.065
    # frame: out of the cylinder's top end, right, down to the middle, then into the grip
    x1, y0, ym = h * 0.62, h * 0.12, h * 0.5
    d.line([(cw * 0.6 * S, y0 * S), (x1 * S, y0 * S), (x1 * S, ym * S), (h * 0.85 * S, ym * S)], fill=SLATE, width=int(lw * S), joint="curve")
    d.rounded_rectangle([h * 0.8 * S, (ym - h * 0.09) * S, (w - 1) * S, (ym + h * 0.09) * S], radius=h * 0.08 * S, fill=SLATE_D)
    d.rounded_rectangle([0, 0, cw * S, h * S], radius=h * 0.07 * S, fill=MID)
    d.rounded_rectangle([cw * 0.16 * S, h * 0.08 * S, cw * 0.32 * S, h * 0.92 * S], radius=h * 0.03 * S, fill=(0x6B, 0x8B, 0xC8))
    return im


@lru_cache(maxsize=8)
def coffee_cup(h):
    """Coffee cup, mid-blue, coffee visible in the opening, slate saucer (steam is drawn by steam())."""
    S = SS
    w = h * 1.5
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    cx, bw = w * 0.45, h * 0.98
    d.ellipse([(cx + bw * 0.28) * S, h * 0.2 * S, (cx + bw * 0.78) * S, h * 0.66 * S], outline=MID, width=int(h * 0.1 * S))
    d.rounded_rectangle([(cx - bw * 0.68) * S, h * 0.88 * S, (cx + bw * 0.68) * S, (h - 1) * S], radius=h * 0.06 * S, fill=GREY2)
    x0, x1 = cx - bw / 2, cx + bw / 2
    d.rectangle([x0 * S, h * 0.13 * S, x1 * S, h * 0.5 * S], fill=MID)
    d.ellipse([x0 * S, h * 0.06 * S, x1 * S, h * 0.94 * S], fill=MID)
    d.rectangle([x0 * S, 0, x1 * S, h * 0.12 * S], fill=(0, 0, 0, 0))
    d.ellipse([x0 * S, 0.02 * h * S, x1 * S, h * 0.25 * S], fill=(0x6B, 0x8B, 0xC8))
    d.ellipse([(x0 + h * 0.06) * S, h * 0.06 * S, (x1 - h * 0.06) * S, h * 0.22 * S], fill=SLATE_D)
    return im


def steam(sc, cx, y_top, h, lt, gap=26, width=7):
    """Three slate steam lines above a cup (slow sway 0.7 Hz, constant extent)."""
    for k in range(3):
        n, x = 16, cx + (k - 1) * gap
        pts = [(x + 6 * math.sin(i / (n - 1) * 5.0 + 2 * math.pi * 0.7 * lt + k), y_top + h * i / (n - 1)) for i in range(n)]
        wiggle_line(sc, pts, GREY2, width, alpha=0.75 + 0.2 * math.sin(2 * math.pi * 0.7 * lt + k * 1.4))


@lru_cache(maxsize=4)
def calendar_page(w, h):
    """Calendar page: navy header with two rings, 7 columns x 3 weeks of plain day cells. No letters, no numbers, no dot."""
    S = SS
    top = 14
    sheet, d0 = _shadowed_sheet(w, h - top, radius=16)
    im = layer((w + 10) * S, (h + 10) * S)
    im.alpha_composite(sheet, (0, top * S))
    d = ImageDraw.Draw(im)
    hd = h * 0.25
    d.rounded_rectangle([0, top * S, w * S, (top + hd) * S], radius=16 * S, fill=PRIMARY)
    d.rectangle([0, (top + hd / 2) * S, w * S, (top + hd) * S], fill=PRIMARY)
    for x in (0.25, 0.75):
        d.rounded_rectangle([(w * x - 7) * S, 0, (w * x + 7) * S, (top + hd * 0.5) * S], radius=7 * S, fill=GREY2)
    for r in range(3):
        for c in range(7):
            x, y = calendar_cell(w, h, r, c)
            q = CAL_CELL / 2 * (w / 390)
            d.rounded_rectangle([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], radius=8 * S, fill=GREY1)
    return im


CAL_CELL = 40


def calendar_cell(w, h, r, c):
    """Centre of day cell (week r, weekday c; 0 = Monday) in calendar_page coordinates."""
    y0 = 14 + h * 0.25
    return w * 0.04 + w * 0.92 * (c + 0.5) / 7, y0 + 5 + (h - y0 - 10) * (r + 0.5) / 3


# ---------------------------------------------------------------- YKI-004 scenes
def s_key_handover(sc, lt, cues):
    """'vuokranantaja' (landlord): the second person (slate coat) hands the key of a flat to the learner — the key slides across once, on the first read, then rests by the learner."""
    sc.put(second_person("🙂", 116), 130, 110)
    sc.put(learner("🙂", 116), 650, 110)
    e = eio(prog(lt, cues.get("give", 0.45), 0.6))
    sc.put(key_img(170), 312 + 156 * e, 112 - 16 * math.sin(math.pi * e) + 2 * math.sin(BOB * lt))


def s_block_alone(sc, lt, cues):
    """'kerrostalo' (apartment building): one apartment block alone, all windows unlit (lit windows would mean one flat)."""
    sc.put(building(330, 350, floors=4, cols=4), 260, 190)


def s_neighbours(sc, lt, cues):
    """'naapuri' (neighbour): beside the block (unlit), the learner and the second person, both 🙂, with one slate wall between them."""
    sc.put(building(170, 204, floors=4, cols=3), 95, 112)
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 112), 340, 113 + b)
    sc.put(second_person("🙂", 112), 660, 113 - b)
    sc.put(wall_img(26, 204), 500, 112)


def s_wrench(sc, lt, cues):
    """'huoltoyhtiö' (maintenance company): a slate wrench turns a nut once, then rests (wrench = maintenance / repair)."""
    e = eio(prog(lt, 0.35, 0.6))
    a = 62 - 34 * e
    nx, ny = 190, 120
    sc.put(wrench(390), nx, ny, angle=a)
    sc.put(hex_nut(37), nx, ny, angle=a + 30)


def s_paint_roller(sc, lt, cues):
    """'remontti' (renovation): the paint roller rolls across once and leaves a band of fresh paint (roller = renovation)."""
    h, y = 176, 110
    e = eio(prog(lt, 0.3, 0.6))
    x = 120 + 250 * e + 2 * math.sin(BOB * lt) * prog(lt, 0.95, 0.4)
    band(sc, 100, x + 20, y, h - 16)
    sc.put(paint_roller(h), x + h * 0.75, y)


def band(sc, x0, x1, cy, h):
    """A band of fresh paint from x0 to x1."""
    if x1 - x0 < 4: return
    im = layer((x1 - x0) * SS, h * SS)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=8 * SS, fill=PAINT)
    sc.put(im, (x0 + x1) / 2, cy)


def s_block_roller(sc, lt, cues):
    """Recall for 'Kerrostalossa on remontti': the same apartment block and the same paint roller — side by side, unlit; the roller paints one band of fresh paint starting at the block."""
    sc.put(building(170, 204, floors=4, cols=3), 95, 112)
    h, y = 150, 112
    e = eio(prog(lt, 0.35, 0.6))
    x = 230 + 170 * e + 2 * math.sin(BOB * lt) * prog(lt, 1.0, 0.4)
    band(sc, 204, x + 16, y, h - 14)
    sc.put(paint_roller(h), x + h * 0.75, y)


# ---------------------------------------------------------------- YKI-005 scenes
def s_coffee_task(sc, lt, cues):
    """'The task: cancel coffee with a friend': the learner 😕 beside a steaming coffee cup (coffee = meeting a friend). No ✗ on the cup: ✗ only means wrong Finnish."""
    sc.put(learner("😕", 150), 160, 150 + 2 * math.sin(BOB * lt))
    sc.put(coffee_cup(150), 440, 200)
    steam(sc, 432, 48, 62, lt)


def s_ill_learner(sc, lt, cues):
    """'koska olen kipeä' (because I'm sick): the learner with the ill face 🤒 (never the 🥶 mascot, which means feeling cold)."""
    sc.put(learner("🤒", 190), 200, 185 + 3 * math.sin(BOB * lt))


def s_new_day(sc, lt, cues):
    """'suggest a new day … Käykö sinulle lauantai?': a calendar page; one mid-blue dot pops in column 6 (Saturday, weeks start on Monday) exactly on the first 'lauantai'."""
    w, h = 390, 204
    cx, cy = 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    x = prog(lt, cues.get("dot", 1.5), 0.25)
    if x > 0:
        dx, dy = calendar_cell(w, h, 1, 5)
        n = 46
        dot = layer(n * SS, n * SS)
        ImageDraw.Draw(dot).ellipse([0, 0, n * SS - 1, n * SS - 1], fill=MID)
        sc.put(dot, cx - w / 2 + dx, cy - h / 2 + dy, scale=popc(x), alpha=min(1.0, 3 * x))


def s_coffee_friends(sc, lt, cues):
    """'Nähdään pian!' (See you soon!): the learner and the friend (second person), both 🙂, with the coffee cup between them."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 138), 120, 140 + b)
    sc.put(second_person("🙂", 138), 660, 140 - b)
    sc.put(coffee_cup(130), 398, 196)
    steam(sc, 391, 62, 56, lt, gap=24)


# ---------------------------------------------------------------- YKI-006–010 elements (fixed meanings, consistency log 2026-12-23)
# jacket (mid-blue; navy zip, slate gap = broken zip) = the bought item;  loudspeaker (slate) + waves = public announcement
# clock (navy rim, no digits) = time;  train (mid-blue) = train;  radiator (tint ribs, slate valve) = heating
# envelope (tint, navy flap line) = formal email / letter


@lru_cache(maxsize=8)
def jacket(h, broken=False):
    """Zip-up jacket, mid-blue. broken=True: the lower half of the zip gapes open and the slider hangs loose."""
    S = SS
    w = h * 1.12
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    P = lambda *xy: [(x * w * S, y * h * S) for x, y in xy]
    dark = (0x2B, 0x4C, 0x8F)
    d.polygon(P((0.27, 0.10), (0.10, 0.22), (0.0, 0.80), (0.15, 0.84), (0.27, 0.42)), fill=dark)
    d.polygon(P((0.73, 0.10), (0.90, 0.22), (1.0, 0.80), (0.85, 0.84), (0.73, 0.42)), fill=dark)
    d.rounded_rectangle([0.22 * w * S, 0.08 * h * S, 0.78 * w * S, 0.99 * h * S], radius=0.05 * h * S, fill=MID)
    d.rounded_rectangle([0.36 * w * S, 0.0, 0.64 * w * S, 0.15 * h * S], radius=0.05 * h * S, fill=PRIMARY)
    zw = int(0.035 * h * S)
    if broken:
        d.line(P((0.5, 0.04), (0.5, 0.45)), fill=GREY1, width=zw)
        d.polygon(P((0.5, 0.42), (0.60, 0.99), (0.40, 0.99)), fill=WHITE)
        for sx in (-1, 1):
            d.line(P((0.5, 0.42), (0.5 + sx * 0.10, 0.99)), fill=SLATE, width=zw)
        d.rounded_rectangle([0.455 * w * S, 0.40 * h * S, 0.545 * w * S, 0.52 * h * S], radius=0.02 * h * S, fill=SLATE_D)
    else:
        d.line(P((0.5, 0.04), (0.5, 0.97)), fill=GREY1, width=zw)
        d.rounded_rectangle([0.46 * w * S, 0.13 * h * S, 0.54 * w * S, 0.24 * h * S], radius=0.02 * h * S, fill=SLATE_D)
    for sx in (0.29, 0.60):
        d.rounded_rectangle([sx * w * S, 0.64 * h * S, (sx + 0.10) * w * S, 0.67 * h * S], radius=4, fill=dark)
    return im


@lru_cache(maxsize=8)
def loudspeaker(h):
    """Station loudspeaker, slate horn opening to the right."""
    S = SS
    w = h * 1.15
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0.32 * h * S, 0.36 * w * S, 0.68 * h * S], radius=0.06 * h * S, fill=SLATE_D)
    d.polygon([(0.28 * w * S, 0.34 * h * S), (0.86 * w * S, 0.02 * h * S), (0.86 * w * S, 0.98 * h * S), (0.28 * w * S, 0.66 * h * S)], fill=SLATE)
    d.rounded_rectangle([0.82 * w * S, 0, 0.94 * w * S, h * S - 1], radius=0.05 * h * S, fill=SLATE_D)
    return im


def clock(r, minutes, late=0.0):
    """Round clock, navy rim, 12 plain ticks, no digits; `late` minutes after `minutes` are shaded with the tint."""
    S = SS
    im = layer(2 * r * S, 2 * r * S)
    d = ImageDraw.Draw(im)
    c = r * S
    d.ellipse([0, 0, 2 * c - 1, 2 * c - 1], fill=PRIMARY)
    q = r * 0.86 * S
    d.ellipse([c - q, c - q, c + q, c + q], fill=WHITE)
    if late > 0.05:
        a0 = -90 + minutes * 6
        d.pieslice([c - q, c - q, c + q, c + q], a0, a0 + late * 6, fill=PAINT)
    for k in range(12):
        a = math.radians(30 * k)
        d.line([(c + r * 0.72 * S * math.cos(a), c + r * 0.72 * S * math.sin(a)), (c + r * 0.80 * S * math.cos(a), c + r * 0.80 * S * math.sin(a))],
               fill=SLATE, width=int(r * 0.05 * S))
    m = minutes + late
    for ang, ln, wd in ((math.radians(-90 + (10 + m / 60) * 30), 0.42, 0.10), (math.radians(-90 + m * 6), 0.64, 0.07)):
        d.line([(c, c), (c + r * ln * S * math.cos(ang), c + r * ln * S * math.sin(ang))], fill=TEXT, width=int(r * wd * S))
    d.ellipse([c - r * 0.08 * S, c - r * 0.08 * S, c + r * 0.08 * S, c + r * 0.08 * S], fill=TEXT)
    return im


@lru_cache(maxsize=8)
def train(w, h):
    """Train carriage from the side, mid-blue, nose to the right, three windows, slate wheels."""
    S = SS
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    b = 0.84 * h
    d.rounded_rectangle([0, 0, 0.8 * w * S, b * S], radius=0.1 * h * S, fill=MID)
    d.polygon([(0.7 * w * S, 0), (0.84 * w * S, 0), (0.99 * w * S, 0.55 * h * S), (0.99 * w * S, b * S), (0.7 * w * S, b * S)], fill=MID)
    d.rectangle([0, 0.60 * h * S, 0.99 * w * S, 0.69 * h * S], fill=PRIMARY)
    for x in (0.06, 0.26, 0.46):
        d.rounded_rectangle([x * w * S, 0.17 * h * S, (x + 0.15) * w * S, 0.48 * h * S], radius=0.05 * h * S, fill=TINT)
    d.polygon([(0.72 * w * S, 0.17 * h * S), (0.82 * w * S, 0.17 * h * S), (0.91 * w * S, 0.48 * h * S), (0.72 * w * S, 0.48 * h * S)], fill=TINT)
    for x in (0.14, 0.32, 0.62, 0.80):
        r = 0.12 * h
        d.ellipse([(x * w - r) * S, (h - 2 * r - 1) * S, (x * w + r) * S, (h - 1) * S], fill=SLATE_D)
    return im


@lru_cache(maxsize=4)
def radiator(w, h):
    """Wall radiator: seven light ribs, slate frame bars and valve."""
    S = SS
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0.02 * w * S, 0.16 * h * S, 0.98 * w * S, 0.24 * h * S], radius=6, fill=SLATE)
    d.rounded_rectangle([0.02 * w * S, 0.76 * h * S, 0.98 * w * S, 0.84 * h * S], radius=6, fill=SLATE)
    for k in range(7):
        x = (0.07 + 0.118 * k) * w
        d.rounded_rectangle([x * S, 0, (x + 0.09 * w) * S, (h - 1) * S], radius=0.04 * w * S, fill=GREY2)
        d.rounded_rectangle([(x + 0.015 * w) * S, 0.05 * h * S, (x + 0.05 * w) * S, 0.95 * h * S], radius=0.02 * w * S, fill=TINT)
    d.rounded_rectangle([0.90 * w * S, 0.08 * h * S, (w - 1) * S, 0.32 * h * S], radius=0.03 * w * S, fill=SLATE_D)
    return im


@lru_cache(maxsize=4)
def envelope(w, h):
    S = SS
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=0.08 * h * S, fill=TINT)
    lw = int(0.045 * h * S)
    d.line([(0.04 * w * S, 0.08 * h * S), (0.5 * w * S, 0.58 * h * S), (0.96 * w * S, 0.08 * h * S)], fill=PRIMARY, width=lw, joint="curve")
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=0.08 * h * S, outline=PRIMARY, width=lw)
    return im


def rails(sc, x0, x1, y):
    im = layer((x1 - x0) * SS, 10 * SS)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=5 * SS, fill=SLATE)
    sc.put(im, (x0 + x1) / 2, y)


# ---------------------------------------------------------------- YKI-006 scenes
def s_broken_jacket(sc, lt, cues):
    """The new jacket with a broken zip (the zip gapes open), beside the learner 😕."""
    sc.put(learner("😕", 130), 170, 130 + 2 * math.sin(BOB * lt))
    sc.put(jacket(205, True), 500, 118)


def s_shop_talk(sc, lt, cues):
    """'Anteeksi, minulla on ongelma': the learner speaks (sound waves going out) to the shop assistant (second person)."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 130), 130, 130 + b)
    sound_arcs(sc, 236, 96, lt, direction=1, span=170, h=120)
    sc.put(second_person("🙂", 130), 620, 130 - b)


def s_swap_jacket(sc, lt, cues):
    """'Voisinko vaihtaa sen uuteen?': the broken jacket, an arrow, and a new jacket with a whole zip, popping on 'uuteen'."""
    sc.put(jacket(196, True), 150, 112)
    sc.put(arrow(130, 22, PRIMARY), 370, 112, alpha=prog(lt, cues.get("swap", 0.6), 0.25))
    x = prog(lt, cues.get("new", 1.2), 0.25)
    sc.put(jacket(196, False), 590, 112, scale=popc(x), alpha=min(1.0, 3 * x))


# ---------------------------------------------------------------- YKI-007 scenes
def s_station_listen(sc, lt, cues):
    """Listening: the station loudspeaker sends sound waves to the learner (waves going in = listening)."""
    sc.put(loudspeaker(170), 130, 118)
    sound_arcs(sc, 240, 118, lt, direction=1, span=200, h=150)
    sc.put(learner("🙂", 140), 640, 136 + 2 * math.sin(BOB * lt))


def s_late_clock(sc, lt, cues):
    """'myöhässä' (late): a clock without digits; the minute hand moves on by ten minutes and the lateness is shaded."""
    e = eio(prog(lt, 0.4, 0.6))
    sc.put(clock(102, 0, 10 * e), 150, 110)


def s_train_leaves(sc, lt, cues):
    """'lähtee' (leaves): the train rolls forward along the track once, then rests."""
    e = eio(prog(lt, 0.35, 0.6))
    rails(sc, 40, 740, 196)
    sc.put(train(400, 150), 255 + 250 * e, 116)


def s_train_track(sc, lt, cues):
    """'raiteelta' (from the track): the train stands on its track and a map pin marks the track (this place)."""
    rails(sc, 40, 740, 214)
    sc.put(train(330, 124), 230, 148)
    x = prog(lt, 0.3, 0.25)
    sc.put(pin(150), 580, 130, scale=popc(x), alpha=min(1.0, 3 * x))


# ---------------------------------------------------------------- YKI-008 scenes
def s_coffee_some(sc, lt, cues):
    """'Juon kahvia' (some coffee, no exact amount): one steaming coffee cup."""
    sc.put(coffee_cup(170), 220, 170)
    steam(sc, 211, 22, 62, lt)


def s_water_bread(sc, lt, cues):
    """'Juon vettä' … 'Syön leipää': a glass of water; the bread pops on 'leipää'."""
    sc.put(glass(130, 176, 0.72, 2 * math.pi * 0.7 * lt), 230, 108)
    x = prog(lt, cues.get("bread", 2.0), 0.25)
    sc.put(emoji_img("🍞", 172), 500, 110, scale=popc(x), alpha=min(1.0, 3 * x))


def s_whole_coffee(sc, lt, cues):
    """'Juon kahvin' (the whole coffee): the same coffee cup; the steam stops and the cup is empty at the end (all of it is drunk)."""
    e = eio(prog(lt, cues.get("drink", 0.5), 0.9))
    h = 170
    sc.put(coffee_cup(h), 220, 170)
    if e < 1: steam(sc, 211, 22 + 20 * e, max(8, 62 * (1 - e)), lt)
    if e > 0:                                             # the coffee in the opening gives way to the empty cup
        cx, bw, S = h * 1.5 * 0.45, h * 0.98, SS
        im = layer(h * 1.5 * S, h * S)
        ImageDraw.Draw(im).ellipse([(cx - bw / 2 + h * 0.06) * S, h * 0.06 * S, (cx + bw / 2 - h * 0.06) * S, h * 0.22 * S], fill=WHITE)
        sc.put(im, 220, 170, alpha=e)


# ---------------------------------------------------------------- YKI-009 scenes
def s_cold_radiator(sc, lt, cues):
    """'patteri on ollut rikki' (the radiator is broken): a radiator with one ice-blue snowflake (= cold)."""
    sc.put(radiator(290, 180), 220, 110)
    sc.put(flake(120), 510, 110, angle=8 * math.sin(2 * math.pi * 0.7 * lt))


def s_email_task(sc, lt, cues):
    """'a formal complaint': the learner 😕 and an envelope (= formal email)."""
    sc.put(learner("😕", 140), 160, 140 + 2 * math.sin(BOB * lt))
    sc.put(envelope(240, 160), 500, 130)


def s_fix_radiator(sc, lt, cues):
    """'Voisitteko lähettää huollon paikalle?': the wrench (= huolto, maintenance) beside the radiator; it turns its nut once."""
    e = eio(prog(lt, cues.get("fix", 0.6), 0.6))
    sc.put(radiator(290, 180), 220, 112)
    a = 62 - 34 * e
    sc.put(wrench(270), 470, 88, angle=a)
    sc.put(hex_nut(26), 470, 88, angle=a + 30)


# ---------------------------------------------------------------- YKI-010 scenes
def city(sc, x, y, k=1.0):
    """City = a group of buildings on a ground line."""
    for dx, w, h, fl, co in ((-150, 110, 150, 3, 2), (0, 140, 200, 4, 3), (145, 110, 128, 3, 2)):
        sc.put(building(int(w * k), int(h * k), floors=fl, cols=co), x + dx * k, y - h * k / 2)
    rails(sc, x - 225 * k, x + 225 * k, y)


def s_city_opinion(sc, lt, cues):
    """The question about city life: the learner beside a city (a group of buildings)."""
    sc.put(learner("🙂", 140), 130, 140 + 2 * math.sin(BOB * lt))
    city(sc, 520, 226)


def s_city_like(sc, lt, cues):
    """'Mielestäni kaupungissa on hyvä asua': the city and a warm heart (= I like it), popping on 'hyvä'."""
    city(sc, 300, 216)
    x = prog(lt, cues.get("good", 1.2), 0.25)
    sc.put(warm_heart(140), 640, 110 + 2 * math.sin(BOB * lt), scale=popc(x), alpha=min(1.0, 3 * x))


def s_city_noise(sc, lt, cues):
    """'kaupungissa on melua' (there is noise in the city): sound waves leave the city and reach the learner 😣."""
    city(sc, 225, 216, 0.95)
    sound_arcs(sc, 440, 110, lt, direction=1, span=130, h=140)
    sc.put(learner("😣", 130), 670, 130 + 2 * math.sin(BOB * lt))


# ---------------------------------------------------------------- YKI-011–015 elements
# health sign (white cross on a mid-blue plate) = health care (health centre / pharmacy);  💊 = medicine / pharmacy
# prescription = white sheet with the health sign and ink lines;  phone (navy, light bars) + waves = phone call / voicemail
@lru_cache(maxsize=8)
def health_sign(px):
    S = SS
    im = layer(px * S, px * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, px * S - 1, px * S - 1], radius=0.2 * px * S, fill=MID)
    a, b = 0.38, 0.62
    d.rounded_rectangle([a * px * S, 0.18 * px * S, b * px * S, 0.82 * px * S], radius=0.03 * px * S, fill=WHITE)
    d.rounded_rectangle([0.18 * px * S, a * px * S, 0.82 * px * S, b * px * S], radius=0.03 * px * S, fill=WHITE)
    return im


@lru_cache(maxsize=4)
def rx_sheet(w, h):
    im, d = _shadowed_sheet(w, h, radius=12)
    S = SS
    sg = health_sign(int(w * 0.3))
    im.alpha_composite(sg, (int(w * 0.1 * S), int(h * 0.1 * S)))
    for k, f in enumerate((0.78, 0.6, 0.7)):
        y = h * (0.5 + 0.15 * k)
        d.rounded_rectangle([w * 0.1 * S, y * S, w * (0.1 + f) * S, (y + h * 0.05) * S], radius=6, fill=SLATE)
    return im


@lru_cache(maxsize=4)
def phone(h):
    S = SS
    w = h * 0.54
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=0.12 * h * S, fill=PRIMARY)
    d.rounded_rectangle([0.09 * w * S, 0.09 * h * S, 0.91 * w * S, 0.88 * h * S], radius=0.05 * h * S, fill=TINT)
    for k, f in enumerate((0.6, 0.45)):
        y = h * (0.34 + 0.16 * k)
        d.rounded_rectangle([0.2 * w * S, y * S, (0.2 + f) * w * S, (y + 0.06 * h) * S], radius=6, fill=MID)
    return im


def cal_dot(sc, w, h, cx, cy, r, c, alpha=1.0, scale=1.0, col=MID):
    dx, dy = calendar_cell(w, h, r, c)
    n = 46
    dot = layer(n * SS, n * SS)
    ImageDraw.Draw(dot).ellipse([0, 0, n * SS - 1, n * SS - 1], fill=col)
    sc.put(dot, cx - w / 2 + dx, cy - h / 2 + dy, scale=scale, alpha=alpha)


def s_fever(sc, lt, cues):
    """'kuume' (fever): the ill learner 🤒 and a thermometer whose level rises once."""
    sc.put(learner("🤒", 140), 200, 140 + 2 * math.sin(BOB * lt))
    sc.put(thermometer(206, 0.25 + 0.6 * eio(prog(lt, 0.4, 0.6)), (0xF9, 0x73, 0x16)), 470, 122)


def s_health_centre(sc, lt, cues):
    """'terveyskeskus' (health centre): a building with the health sign beside it."""
    sc.put(building(230, 206, floors=3, cols=4), 190, 116)
    x = prog(lt, 0.35, 0.25)
    sc.put(health_sign(130), 460, 116, scale=popc(x), alpha=min(1.0, 3 * x))


def s_booking(sc, lt, cues):
    """An appointment: a calendar page; one mid-blue dot pops on a weekday (column 2 = tiistai)."""
    w, h, cx, cy = 390, 204, 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    x = prog(lt, cues.get("dot", 0.6), 0.25)
    if x > 0: cal_dot(sc, w, h, cx, cy, 1, 1, min(1.0, 3 * x), popc(x))


def s_prescription(sc, lt, cues):
    """'resepti' (prescription): a sheet with the health sign and written lines."""
    sc.put(rx_sheet(170, 210), 200, 118)


def s_pharmacy(sc, lt, cues):
    """'apteekki' (pharmacy): the health sign and medicine 💊."""
    sc.put(health_sign(170), 180, 110)
    x = prog(lt, 0.35, 0.25)
    sc.put(emoji_img("💊", 160), 440, 110, scale=popc(x), alpha=min(1.0, 3 * x))


def s_like_coffee(sc, lt, cues):
    """'Pidän kahvista' (I like coffee): the coffee cup and a warm heart (= like), popping on the verb."""
    sc.put(coffee_cup(160), 190, 172)
    steam(sc, 181, 30, 58, lt)
    x = prog(lt, 0.3, 0.25)
    sc.put(warm_heart(140), 460, 142 + 2 * math.sin(BOB * lt), scale=popc(x), alpha=min(1.0, 3 * x))


def s_music_finland(sc, lt, cues):
    """'Pidän musiikista' … 'Pidän Suomesta': a music note 🎵; the Finnish flag pops on 'Suomesta'."""
    sc.put(emoji_img("🎵", 150), 190, 110)
    x = prog(lt, cues.get("fi", 2.0), 0.25)
    sc.put(fi_flag(200, 200), 480, 112, scale=popc(x), alpha=min(1.0, 3 * x))


def s_class_message(sc, lt, cues):
    """The task: the learner 😕 and a phone with a private message (to the teacher)."""
    sc.put(learner("😕", 140), 160, 140 + 2 * math.sin(BOB * lt))
    sc.put(phone(206), 460, 116)


def s_doctor_reason(sc, lt, cues):
    """'koska minulla on lääkäriaika' (a doctor's appointment): the calendar with one dot, and the health sign."""
    w, h, cx, cy = 390, 204, 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    x = prog(lt, cues.get("dot", 0.8), 0.25)
    if x > 0:
        cal_dot(sc, w, h, cx, cy, 1, 1, min(1.0, 3 * x), popc(x))
        sc.put(health_sign(140), 560, 116, scale=popc(x), alpha=min(1.0, 3 * x))


def s_phone_listen(sc, lt, cues):
    """Listening to a voicemail: sound waves go from the phone to the learner."""
    sc.put(phone(206), 140, 120)
    sound_arcs(sc, 215, 118, lt, direction=1, span=200, h=150)
    sc.put(learner("🙂", 140), 640, 136 + 2 * math.sin(BOB * lt))


def s_moved(sc, lt, cues):
    """'siirretty' (moved): on the calendar the dot slides from one weekday to a later one."""
    w, h, cx, cy = 390, 204, 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    e = eio(prog(lt, 0.5, 0.6))
    cal_dot(sc, w, h, cx, cy, 1, 1, col=PAINT)
    cal_dot(sc, w, h, cx, cy, 1, 1 + 2 * e)


def s_thursday(sc, lt, cues):
    """'torstaina' (on Thursday): the dot is in column 4 (weeks start on Monday)."""
    w, h, cx, cy = 390, 204, 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    x = prog(lt, 0.3, 0.25)
    if x > 0: cal_dot(sc, w, h, cx, cy, 1, 3, min(1.0, 3 * x), popc(x))


def s_nine_clock(sc, lt, cues):
    """'kello yhdeksän' (nine o'clock): the clock without digits shows nine."""
    S, r = SS, 102
    im = clock(r, 0)
    d = ImageDraw.Draw(im)
    c = r * S
    q = r * 0.70 * S
    d.ellipse([c - q, c - q, c + q, c + q], fill=WHITE)
    d.line([(c, c), (c - r * 0.42 * S, c)], fill=TEXT, width=int(r * 0.10 * S))
    d.line([(c, c), (c, c - r * 0.64 * S)], fill=TEXT, width=int(r * 0.07 * S))
    d.ellipse([c - r * 0.08 * S, c - r * 0.08 * S, c + r * 0.08 * S, c + r * 0.08 * S], fill=TEXT)
    sc.put(im, 150, 110)


def s_call_doctor(sc, lt, cues):
    """A phone call: the learner speaks (sound waves going out) into the phone; the health sign shows who is called."""
    sc.put(learner("🙂", 130), 120, 130 + 2 * math.sin(BOB * lt))
    sound_arcs(sc, 222, 96, lt, direction=1, span=150, h=120)
    sc.put(phone(200), 470, 114)
    sc.put(health_sign(140), 660, 114)


# ---------------------------------------------------------------- YKI-016–020 elements
# computer (navy screen, light bars, slate stand) = the digital YKI test;  shop (mid-blue, awning) = kauppa
@lru_cache(maxsize=4)
def computer(w, bars=3):
    S = SS
    h = w * 0.78
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, 0.76 * h * S], radius=0.06 * w * S, fill=PRIMARY)
    d.rounded_rectangle([0.05 * w * S, 0.05 * w * S, 0.95 * w * S, 0.76 * h * S - 0.05 * w * S], radius=0.03 * w * S, fill=TINT)
    for k, f in enumerate((0.55, 0.7, 0.4)[:bars]):
        y = h * (0.18 + 0.15 * k)
        d.rounded_rectangle([0.13 * w * S, y * S, (0.13 + f) * w * S, (y + 0.06 * h) * S], radius=6, fill=MID)
    d.rectangle([0.43 * w * S, 0.75 * h * S, 0.57 * w * S, 0.92 * h * S], fill=SLATE)
    d.rounded_rectangle([0.28 * w * S, 0.90 * h * S, 0.72 * w * S, h * S - 1], radius=0.03 * w * S, fill=SLATE)
    return im


@lru_cache(maxsize=4)
def shop(w, h):
    S = SS
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0.05 * w * S, 0.2 * h * S, 0.95 * w * S, h * S - 1], radius=6 * S, fill=TINT)
    n = 6
    for k in range(n):
        x0, x1 = w * k / n, w * (k + 1) / n
        d.rounded_rectangle([x0 * S, 0.06 * h * S, x1 * S, 0.40 * h * S], radius=0.05 * h * S, fill=PRIMARY if k % 2 == 0 else MID)
    d.rectangle([0, 0.02 * h * S, w * S, 0.16 * h * S], fill=PRIMARY)
    d.rectangle([0.14 * w * S, 0.50 * h * S, 0.50 * w * S, 0.82 * h * S], fill=ICE1)
    d.rounded_rectangle([0.60 * w * S, 0.50 * h * S, 0.84 * w * S, h * S - 1], radius=4 * S, fill=MID)
    return im


def s_digital_test(sc, lt, cues):
    """The YKI test on a computer: the learner and a computer."""
    sc.put(learner("🙂", 140), 140, 140 + 2 * math.sin(BOB * lt))
    sc.put(computer(260), 500, 116)


def s_test_centre(sc, lt, cues):
    """'You still go to a test centre': a building with the map pin (= this place) and a computer inside the test centre."""
    sc.put(building(200, 200, floors=3, cols=3), 140, 116)
    sc.put(pin(130), 330, 110)
    sc.put(computer(230), 560, 112)


def s_same_tasks(sc, lt, cues):
    """'The tasks are similar to the paper test': the exam sheet, an arrow, the same rows on a computer."""
    sc.put(exam_paper(150, 200, (1, 1, 1, 1)), 130, 116)
    sc.put(arrow(120, 22, PRIMARY), 330, 112)
    sc.put(computer(250), 570, 114)


def s_work_hours(sc, lt, cues):
    """'työaika' (working hours): the clock without digits."""
    sc.put(clock(102, 0), 150, 110)


def s_workplace(sc, lt, cues):
    """'työpaikka' (workplace): a building with the map pin (= this place)."""
    sc.put(building(230, 206, floors=3, cols=4), 190, 116)
    x = prog(lt, 0.35, 0.25)
    sc.put(pin(150), 460, 116, scale=popc(x), alpha=min(1.0, 3 * x))


def s_salary(sc, lt, cues):
    """'palkka' (salary): banknotes 💶."""
    sc.put(emoji_img("💶", 180), 160, 105 + 2 * math.sin(BOB * lt))


def s_colleagues(sc, lt, cues):
    """'työkaveri' (colleague): the learner and the second person, both 🙂, side by side with a computer between them."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 116), 110, 116 + b)
    sc.put(second_person("🙂", 116), 590, 116 - b)
    sc.put(computer(210), 350, 112)


def s_holiday(sc, lt, cues):
    """'loma' (holiday): the sun and the calm learner 😌."""
    sc.put(sun(64, 10 * lt), 150, 108)
    sc.put(learner("😌", 124), 440, 124 + 2 * math.sin(BOB * lt))


def s_free_task(sc, lt, cues):
    """The question about free time: the learner says it aloud; the spoken bubble holds a heart (= what I like)."""
    sc.put(learner("🙂", 140), 150, 140 + 2 * math.sin(BOB * lt))
    x = prog(lt, 0.3, 0.25)
    sc.put(spoken_bubble(240, 150, "left"), 460, 112, scale=popc(x), alpha=min(1.0, 3 * x))
    sc.put(warm_heart(96), 460, 98, scale=popc(x), alpha=min(1.0, 3 * x))


def s_twice_week(sc, lt, cues):
    """'kaksi kertaa viikossa' (twice a week): the calendar with two dots in one week, popping one by one."""
    w, h, cx, cy = 390, 204, 220, 115
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    for k, c in enumerate((1, 3)):
        x = prog(lt, cues.get("two", 0.6) + 0.3 * k, 0.25)
        if x > 0: cal_dot(sc, w, h, cx, cy, 1, c, min(1.0, 3 * x), popc(x))


def s_relax(sc, lt, cues):
    """'rentoutumaan' (to relax): the calm learner 😌."""
    sc.put(learner("😌", 150), 170, 150 + 3 * math.sin(BOB * lt))


def s_go_shop(sc, lt, cues):
    """'Menen kauppaan' (movement to): the learner, an arrow and the shop; the learner moves towards the shop once."""
    e = eio(prog(lt, 0.4, 0.6))
    sc.put(learner("🙂", 120), 110 + 50 * e, 122)
    sc.put(arrow(120, 22, PRIMARY), 340, 112)
    sc.put(shop(230, 200), 560, 114)


def s_at_shop(sc, lt, cues):
    """'Olen kaupassa' (location): the map pin is on the shop (= I am here); no arrow."""
    sc.put(shop(230, 200), 180, 114)
    x = prog(lt, 0.3, 0.25)
    sc.put(pin(150), 420, 110, scale=popc(x), alpha=min(1.0, 3 * x))


def s_party_task(sc, lt, cues):
    """The task: a birthday party invitation (🎂) sent as a private message (phone)."""
    sc.put(emoji_img("🎂", 170), 180, 116)
    sc.put(phone(200), 440, 114)


def s_six_clock(sc, lt, cues):
    """'kello kuusi' (at six): the clock without digits, hands at six."""
    sc.put(clock(102, 480), 150, 110)  # 10:00 + 480 min = 6:00


# ---------------------------------------------------------------- YKI-021–025 elements
@lru_cache(maxsize=4)
def bus_stop(h):
    """Bus stop: slate pole, mid-blue sign with a bus emoji."""
    S, w = SS, h * 0.62
    im = layer(w * S, h * S)
    d = ImageDraw.Draw(im)
    d.rectangle([(w / 2 - 4) * S, 0.4 * h * S, (w / 2 + 4) * S, h * S - 1], fill=SLATE)
    d.rounded_rectangle([0, 0, w * S - 1, 0.62 * h * S], radius=0.08 * w * S, fill=MID)
    d.rounded_rectangle([0.09 * w * S, 0.09 * w * S, 0.91 * w * S, 0.62 * h * S - 0.09 * w * S], radius=0.05 * w * S, fill=ICE1)
    b = emoji_img("🚌", int(0.62 * w))
    im.alpha_composite(b, (int(w * S / 2 - b.width / 2), int(0.31 * h * S - b.height / 2)))
    return im


def _pops(sc, ch, px, xs, cy, lt, t0=0.15, dt=0.25):
    for k, x in enumerate(xs):
        q = prog(lt, t0 + dt * k, 0.25)
        if q > 0: sc.put(emoji_img(ch, px), x, cy, scale=popc(q), alpha=min(1.0, 3 * q))


def s_shop_listen(sc, lt, cues):
    """Listening in a shop: the loudspeaker sends sound waves to the learner; the shop behind the loudspeaker."""
    sc.put(shop(200, 176), 116, 122)
    sc.put(loudspeaker(120), 310, 118)
    sound_arcs(sc, 390, 118, lt, direction=1, span=140, h=120)
    sc.put(learner("🙂", 140), 660, 136 + 2 * math.sin(BOB * lt))


def s_shop_closes(sc, lt, cues):
    """'suljetaan' (closes): the shop."""
    sc.put(shop(240, 206), 150, 114)


def s_quarter(sc, lt, cues):
    """'viidentoista minuutin' (fifteen minutes): the clock without digits; fifteen minutes are shaded."""
    sc.put(clock(102, 0, 15 * eio(prog(lt, 0.4, 0.6))), 150, 110)


def s_stop_sign(sc, lt, cues):
    """'pysäkki' (stop): a bus-stop sign."""
    sc.put(bus_stop(210), 120, 114)


def s_platform(sc, lt, cues):
    """'laituri' (platform): the train on its rail and the learner waiting beside it."""
    rails(sc, 190, 720, 196)
    sc.put(train(390, 146), 480, 116)
    sc.put(learner("🙂", 116), 100, 122 + 2 * math.sin(BOB * lt))


def s_ticket(sc, lt, cues):
    """'lippu' (ticket): 🎫."""
    sc.put(emoji_img("🎫", 170), 150, 106 + 2 * math.sin(BOB * lt))


def s_two_cars(sc, lt, cues):
    """'kaksi autoa' (two cars): two cars 🚗 pop one by one, so the number is seen."""
    _pops(sc, "🚗", 170, (140, 380), 110, lt)


def s_books_euros(sc, lt, cues):
    """'kolme kirjaa' … 'viisi euroa': three books 📘, then a banknote 💶 on 'euroa'."""
    _pops(sc, "📘", 130, (90, 235, 380), 108, lt, dt=0.15)
    x = prog(lt, cues.get("euro", 1.5), 0.25)
    if x > 0: sc.put(emoji_img("💶", 150), 590, 108, scale=popc(x), alpha=min(1.0, 3 * x))


def s_one_car(sc, lt, cues):
    """'yksi auto' (one car): one car 🚗."""
    sc.put(emoji_img("🚗", 180), 150, 106)


def s_weekend_task(sc, lt, cues):
    """The question about last weekend: the learner and the calendar with two dots at the end of one week (Saturday and Sunday)."""
    sc.put(learner("🙂", 140), 130, 140 + 2 * math.sin(BOB * lt))
    w, h, cx, cy = 390, 204, 480, 118
    sc.put(calendar_page(w, h), cx + 5, cy + 5)
    for k, c in enumerate((5, 6)):
        x = prog(lt, 0.4 + 0.2 * k, 0.25)
        if x > 0: cal_dot(sc, w, h, cx, cy, 1, c, min(1.0, 3 * x), popc(x))


def s_cook_film(sc, lt, cues):
    """'teimme ruokaa ja katsoimme elokuvan': a pan of food 🍲, then a film clapper 🎬 on 'elokuvan'."""
    sc.put(emoji_img("🍲", 160), 150, 108)
    x = prog(lt, cues.get("film", 1.5), 0.25)
    if x > 0: sc.put(emoji_img("🎬", 150), 430, 108, scale=popc(x), alpha=min(1.0, 3 * x))


def s_fun(sc, lt, cues):
    """'Meillä oli tosi hauskaa' (we had fun): the learner and a friend, both 😄."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("😄", 130), 130, 130 + b)
    sc.put(second_person("😄", 130), 400, 130 - b)


def s_bike_ad(sc, lt, cues):
    """The task: ask about a used bike: the bike 🚲 and a phone with the message."""
    sc.put(emoji_img("🚲", 190), 170, 116)
    sc.put(phone(200), 450, 114)


# ---------------------------------------------------------------- YKI-026–030 elements
def s_two_months(sc, lt, cues):
    """'about two months': two calendar pages; the second one pops after the first."""
    w, h = 330, 190
    for k, cx in enumerate((190, 560)):
        x = prog(lt, 0.1 + 0.35 * k, 0.25)
        if x > 0: sc.put(calendar_page(w, h), cx, 114, scale=popc(x), alpha=min(1.0, 3 * x))


def s_certificate_ok(sc, lt, cues):
    """'the certificate never expires': the YKI certificate with its seal, and the learner, calm."""
    sc.put(certificate(260, 190), 190, 116)
    sc.put(learner("😌", 124), 520, 124 + 2 * math.sin(BOB * lt))


def _emo(ch, px, w=300, cy=108):
    def f(sc, lt, cues): sc.put(emoji_img(ch, px), w / 2, cy + 2 * math.sin(BOB * lt))
    return f


s_rain = _emo("🌧️", 170); s_rain.__doc__ = """'sade' (rain): 🌧️."""
s_snow = _emo("❄️", 160); s_snow.__doc__ = """'lumi' (snow): ❄️."""
s_wind = _emo("💨", 160); s_wind.__doc__ = """'tuuli' (wind): 💨."""


def s_sunny(sc, lt, cues):
    """'aurinko' (sun): the sun."""
    sc.put(sun(68, 10 * lt), 150, 108)


def s_not_understood(sc, lt, cues):
    """You don't understand: the second person speaks (sound waves), the learner 😕 listens."""
    b = 2 * math.sin(BOB * lt)
    sc.put(second_person("🙂", 130), 110, 130 - b)
    sound_arcs(sc, 210, 100, lt, direction=1, span=190, h=130)
    sc.put(learner("😕", 130), 560, 130 + b)


def s_understood(sc, lt, cues):
    """Now it is clear: the learner 😌 with the second person 🙂."""
    b = 2 * math.sin(BOB * lt)
    sc.put(second_person("🙂", 126), 110, 126 - b)
    sc.put(learner("😌", 126), 400, 126 + b)


def s_dont_speak(sc, lt, cues):
    """'En puhu suomea' (I don't speak Finnish): the learner with a closed mouth 🤐."""
    sc.put(learner("🤐", 140), 160, 140 + 2 * math.sin(BOB * lt))


def s_restaurant_task(sc, lt, cues):
    """The task: feedback to a restaurant: food 🍲 and the envelope (formal email)."""
    sc.put(emoji_img("🍲", 170), 160, 112)
    sc.put(envelope(210, 140), 450, 112)


def s_good_slow(sc, lt, cues):
    """'Ruoka oli erinomaista, mutta palvelu oli hidasta': food 🍲 with a warm heart, then the clock with a delay on 'hidasta'."""
    sc.put(emoji_img("🍲", 150), 110, 110)
    sc.put(warm_heart(90), 260, 110)
    x = prog(lt, cues.get("slow", 1.8), 0.25)
    if x > 0: sc.put(clock(96, 0, 20), 520, 108, scale=popc(x), alpha=min(1.0, 3 * x))


# ---------------------------------------------------------------- YKI-031–035 elements
def s_radio_listen(sc, lt, cues):
    """Listening to a forecast: the loudspeaker sends sound waves to the learner (same picture as the station scene)."""
    s_station_listen(sc, lt, cues)


def s_cheese(sc, lt, cues):
    """'juusto' (cheese): 🧀."""
    sc.put(emoji_img("🧀", 160), 150, 106 + 2 * math.sin(BOB * lt))


def s_fruit(sc, lt, cues):
    """'hedelmä' (fruit): 🍎."""
    sc.put(emoji_img("🍎", 160), 150, 106 + 2 * math.sin(BOB * lt))


def s_vegetable(sc, lt, cues):
    """'vihannes' (vegetable): 🥕."""
    sc.put(emoji_img("🥕", 160), 150, 106 + 2 * math.sin(BOB * lt))


def s_love_you(sc, lt, cues):
    """'Rakastan sinua' (I love you): the learner 🙂, a warm heart, the second person 🙂."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 126), 100, 126 + b)
    x = prog(lt, 0.3, 0.25)
    if x > 0: sc.put(warm_heart(110), 330, 108, scale=popc(x), alpha=min(1.0, 3 * x))
    sc.put(second_person("🙂", 126), 560, 126 - b)


def s_music_snow(sc, lt, cues):
    """'Rakastan musiikkia' … 'Rakastan talvea': the note 🎵; the snowflake ❄️ pops on 'talvea' (winter)."""
    sc.put(emoji_img("🎵", 150), 160, 110)
    x = prog(lt, cues.get("winter", 1.8), 0.25)
    if x > 0: sc.put(emoji_img("❄️", 150), 420, 110, scale=popc(x), alpha=min(1.0, 3 * x))


def s_introduce(sc, lt, cues):
    """Introducing yourself: the learner speaks (sound waves) to the second person."""
    b = 2 * math.sin(BOB * lt)
    sc.put(learner("🙂", 130), 110, 130 + b)
    sound_arcs(sc, 210, 100, lt, direction=1, span=190, h=130)
    sc.put(second_person("🙂", 130), 560, 130 - b)


def s_in_finland(sc, lt, cues):
    """'Suomessa' (in Finland): the Finnish flag with the map pin (= this place)."""
    sc.put(fi_flag(200, 200), 170, 112)
    x = prog(lt, 0.3, 0.25)
    if x > 0: sc.put(pin(140), 400, 110, scale=popc(x), alpha=min(1.0, 3 * x))


def s_sick_message(sc, lt, cues):
    """The task: the learner with a fever 🤒 and a phone with the message (to the boss)."""
    sc.put(learner("🤒", 140), 160, 140 + 2 * math.sin(BOB * lt))
    sc.put(phone(206), 460, 116)


SCENES = {
    "hook_shiver": s_hook_shiver, "frozen_person": s_frozen_person, "heart_touch": s_heart_touch,
    "feel_cold": s_feel_cold, "at_me": s_at_me, "hot": s_hot, "hungry": s_hungry,
    "happy_tired": s_happy_tired, "thirst_glass": s_thirst_glass, "comment": s_comment,
    # YKI-001 v7
    "exam_hook": s_exam_hook, "official_test": s_official_test, "reading": s_reading, "listening": s_listening,
    "writing": s_writing, "speaking": s_speaking, "comment_nervous": s_comment_nervous,
    # YKI-003 v5
    "home_hook": s_home_hook, "task_speak": s_task_speak, "where_live": s_where_live, "your_city": s_your_city,
"koska_link": s_koska_link, "like_home": s_like_home, "comment_learner": s_comment_learner,
    # YKI-004 v1
    "key_handover": s_key_handover, "block_alone": s_block_alone, "neighbours": s_neighbours, "wrench": s_wrench,
    "paint_roller": s_paint_roller, "block_roller": s_block_roller,
    # YKI-005 v1
    "coffee_task": s_coffee_task, "ill_learner": s_ill_learner, "new_day": s_new_day, "coffee_friends": s_coffee_friends,
    # YKI-006 – YKI-010
    "broken_jacket": s_broken_jacket, "shop_talk": s_shop_talk, "swap_jacket": s_swap_jacket, "station_listen": s_station_listen, "late_clock": s_late_clock, "train_leaves": s_train_leaves, "train_track": s_train_track, "coffee_some": s_coffee_some, "water_bread": s_water_bread, "whole_coffee": s_whole_coffee, "cold_radiator": s_cold_radiator, "email_task": s_email_task, "fix_radiator": s_fix_radiator, "city_opinion": s_city_opinion, "city_like": s_city_like, "city_noise": s_city_noise,
    # YKI-011 – YKI-015
    "fever": s_fever, "health_centre": s_health_centre, "booking": s_booking, "prescription": s_prescription, "pharmacy": s_pharmacy, "like_coffee": s_like_coffee, "music_finland": s_music_finland, "class_message": s_class_message, "doctor_reason": s_doctor_reason, "phone_listen": s_phone_listen, "moved": s_moved, "thursday": s_thursday, "nine_clock": s_nine_clock, "call_doctor": s_call_doctor,
    # YKI-016 – YKI-020
    "digital_test": s_digital_test, "test_centre": s_test_centre, "same_tasks": s_same_tasks, "work_hours": s_work_hours, "workplace": s_workplace, "salary": s_salary, "colleagues": s_colleagues, "holiday": s_holiday, "free_task": s_free_task, "twice_week": s_twice_week, "relax": s_relax, "go_shop": s_go_shop, "at_shop": s_at_shop, "party_task": s_party_task, "six_clock": s_six_clock,
    # YKI-021 – YKI-025
    "shop_listen": s_shop_listen, "shop_closes": s_shop_closes, "quarter": s_quarter, "stop_sign": s_stop_sign, "platform": s_platform, "ticket": s_ticket, "two_cars": s_two_cars, "books_euros": s_books_euros, "one_car": s_one_car, "weekend_task": s_weekend_task, "cook_film": s_cook_film, "fun": s_fun, "bike_ad": s_bike_ad,
    # YKI-026 – YKI-030
    "two_months": s_two_months, "certificate_ok": s_certificate_ok, "rain": s_rain, "snow": s_snow, "wind": s_wind, "sunny": s_sunny, "not_understood": s_not_understood, "understood": s_understood, "restaurant_task": s_restaurant_task, "good_slow": s_good_slow, "dont_speak": s_dont_speak,
    # YKI-031 – YKI-035
    "radio_listen": s_radio_listen, "cheese": s_cheese, "fruit": s_fruit, "vegetable": s_vegetable, "love_you": s_love_you, "music_snow": s_music_snow, "introduce": s_introduce, "in_finland": s_in_finland, "sick_message": s_sick_message,
}


def render_scene(name, w, h, lt, cues):
    sc = Sc(w, h)
    SCENES[name](sc, lt, cues)
    return sc.result()


def scene_doc(name):
    return (SCENES[name].__doc__ or "").strip().replace("\n", " ")
