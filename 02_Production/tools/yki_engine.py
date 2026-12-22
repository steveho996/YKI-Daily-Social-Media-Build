"""YKI Shorts — shared layout/render engine (one engine = identical look in every video).

Pipeline per episode (data in tools/episodes/yki_###.py):
  1. TTS: every VO row is its own clip (edge-tts; [EN] Ava +0%, [FI] Noora -15%), cached in
     02_Production/raw/YKI-###_clips/. Leading/trailing silence trimmed, durations measured.
  2. Timeline: clips joined with fixed gaps (0.25 s; 0.40 s around/between repeated FI reads),
     written to 02_Production/raw/YKI-###_vo.wav. All timecodes come from this real audio.
  3. SRT from the real word timings (edge-tts WordBoundary), validated.
  4. Frames drawn with Pillow (background, series pill, watermark, cards, burned subtitles,
     end card), piped to ffmpeg; SFX mixed; measured linear gain to -14 LUFS / <= -1 dBTP.
  5. Edit spec markdown generated from the same timeline (shot list with real timecodes).

Usage:
  py yki_engine.py YKI-001 --version 1            (full build)
  py yki_engine.py YKI-001 --version 1 --dry      (audio/SRT/spec + layout check, no video)
  py yki_engine.py --validate-srt <file.srt>
"""
import argparse, asyncio, importlib, json, math, pathlib, re, subprocess, sys, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import yki_say
from yki_ffmpeg import tool

# ----------------------------------------------------------------------------- paths / tools
ROOT = pathlib.Path(__file__).resolve().parents[2]
FFMPEG, FFPROBE = tool("ffmpeg"), tool("ffprobe")
RAW, SUBS, SPECS, EXPORTS = (ROOT / "02_Production" / d for d in ("raw", "subtitles", "edit-specs", "exports"))
SFX_DIR = ROOT / "00_Brand" / "assets" / "sfx"
LOGO_MARK = ROOT / "00_Brand" / "assets" / "logo" / "yki-logo-mark-720.png"
LOGO_H = ROOT / "00_Brand" / "assets" / "logo" / "yki-logo-horizontal-2000.png"

# Fonts — Brand Bible §Font: Montserrat ExtraBold (headings/hook/pill/card titles) + Inter Bold
# (subtitles/body/card text). Static files from the official Google Fonts repo (OFL), kept in the
# project (not installed system-wide); variable sources + licences in 00_Brand/assets/fonts/source/.
# Glyphs missing in these fonts (emoji, ✅ ❌ ✔ …) fall back per run to FONT_EMOJI (tokenize() checks
# each font's cmap); flag 🇫🇮 and keycaps 1️⃣ are drawn as graphics.
FONT_DIR = ROOT / "00_Brand" / "assets" / "fonts"
FONT_HEAD = str(FONT_DIR / "Montserrat-ExtraBold.ttf")
FONT_BODY = str(FONT_DIR / "Inter-Bold.ttf")
FONT_EMOJI = "C:/Windows/Fonts/seguiemj.ttf"     # system colour-emoji font (fallback only)
for _f in (FONT_HEAD, FONT_BODY, FONT_EMOJI):
    if not pathlib.Path(_f).exists():
        raise SystemExit(f"font missing: {_f}")

# ----------------------------------------------------------------------------- brand constants
W, H, FPS = 1080, 1920, 30
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 60, 920, 250, 1440
CX = (SAFE_X0 + SAFE_X1) // 2              # 490: horizontal centre of the safe zone
BG = (0xF7, 0xF9, 0xFC)
PRIMARY = (0x0B, 0x3D, 0x91)
TEXT = (0x11, 0x18, 0x27)
YELLOW = (0xFF, 0xD2, 0x3F)
GREEN = (0x16, 0xA3, 0x4A)
RED = (0xDC, 0x26, 0x26)
WHITE = (255, 255, 255)

VOICES = {"en": ("en-US-AvaMultilingualNeural", "+0%"), "fi": ("fi-FI-NooraNeural", "-15%")}
SR = 48000
LEAD_IN = 0.10          # s before the first VO word
GAP = 0.25              # s between rows
GAP_REPEAT = 0.40       # s between the two reads of a key FI word, and around that row
MIN_BLOCK, MAX_BLOCK = 1.0, 3.0
SFX_GAIN_DB = {"pop": -14.0, "ding": -11.0, "buzz": -13.0}

# layout
CARD_W = 840                                  # cards x 70..910
CARD_X = CX - CARD_W // 2
CARD_PAD_X, CARD_PAD_Y, CARD_GAP, CARD_R = 40, 30, 14, 34
REGION_Y0, REGION_Y1 = 365, 1230              # content column (below pill, above subtitles)
GROUP_GAP = 22
SUB_SIZE, SUB_MAX_W, SUB_BOTTOM = 60, 860, 1430
SUB_MIN, SUB_MAX = 58, 64                     # Brand Bible v1.1 §5: 58–64 px, never below 58 (rewrap first)
SUB_PAD_X = 28                                # box padding each side (box width = text + 56)
POP_MAX = 1.02                                # Brand Bible v1.1 §3: max pop overshoot / pulse scale
PULSE_AMP = POP_MAX - 1.0
MAX_CROSS = 0.25                              # only in/out transitions <= 0.25 s may cross the safe zone
PILL = dict(x=60, y=262, h=72, size=40, pad=28, t_in=2.0, t_out=5.0, slide_fr=7)   # 7 fr = 0.233 s <= MAX_CROSS
WM = dict(w=130, x1=920, y=262, alpha=0.70)

# ---- layout rules v2 (Brand Bible v1.3 P13 + consistency log 2026-12-18 P11). ON for YKI-004 and later, OFF for
# YKI-001–003, whose approved exports must keep composing to identical frames. Episode key "rules" (1 or 2) overrides.
FIT_MIN_V1, FIT_MIN_V2 = 30, 48               # auto-fit floor for card teaching lines (h / en / q / mix / fi)
FIT_MIN = FIT_MIN_V1                          # set per build by set_rules()
RULES = 1
ILLUS_GAP = 24                                # v2: drawn gap card -> scene (top of the drawn content over the whole scene)
ILLUS_CLEAR = 20                              # v2: min distance scene -> any other drawn element, every frame
FOLLOW_DUR = 0.30                             # v2: a scene under a growing card eases down in the 0.30 s BEFORE each growth


def set_rules(ep):
    global RULES, FIT_MIN
    RULES = ep.get("rules", 2 if int(ep["id"].split("-")[1]) >= 4 else 1)
    FIT_MIN = FIT_MIN_V2 if RULES >= 2 else FIT_MIN_V1


# ============================================================================= text helpers
_font_cache, _cmap_cache = {}, {}


def font(path, size):
    key = (path, int(size))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, int(size))
    return _font_cache[key]


def cmap(path):
    if path not in _cmap_cache:
        _cmap_cache[path] = set(TTFont(path).getBestCmap().keys())
    return _cmap_cache[path]


def tokenize(text, fpath):
    """Split text into runs: ('t', str) text, ('e', ch) emoji, ('k', digit) keycap, ('f', 'FI') flag."""
    runs, buf, i = [], "", 0
    cm = cmap(fpath)
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1:i + 3]
        if ch.isdigit() and ("\u20e3" in nxt):
            if buf: runs.append(("t", buf)); buf = ""
            runs.append(("k", ch)); i += 1 + nxt.index("\u20e3") + 1; continue
        if 0x1F1E6 <= ord(ch) <= 0x1F1FF:
            if buf: runs.append(("t", buf)); buf = ""
            runs.append(("f", "FI")); i += 2; continue
        if ch in "\ufe0f\u200d":
            i += 1; continue
        if ord(ch) not in cm:
            if buf: runs.append(("t", buf)); buf = ""
            runs.append(("e", ch)); i += 1; continue
        buf += ch; i += 1
    if buf: runs.append(("t", buf))
    return runs


def run_width(run, f, size):
    kind, s = run
    if kind == "t": return f.getlength(s)
    if kind == "e": return size * 1.12
    if kind == "k": return size * 1.0
    if kind == "f": return size * 1.35
    return 0


def text_width(text, fpath, size):
    f = font(fpath, size)
    return sum(run_width(r, f, size) for r in tokenize(text, fpath))


def draw_runs(d, img, x, baseline, text, fpath, size, fill, key_style=("white", PRIMARY)):
    """Draw text with emoji/keycap/flag runs on `d` at (x, baseline). Returns end x."""
    f = font(fpath, size)
    asc, _ = f.getmetrics()
    for kind, s in tokenize(text, fpath):
        if kind == "t":
            d.text((x, baseline), s, font=f, fill=fill, anchor="ls")
            x += f.getlength(s)
        elif kind == "e":
            ef = font(FONT_EMOJI, size * 0.92)
            d.text((x + size * 0.04, baseline + size * 0.08), s, font=ef, embedded_color=True, anchor="ls")
            x += size * 1.12
        elif kind == "k":                       # keycap: rounded square + digit
            sz = size * 0.92
            top = baseline - size * 0.78
            box_fill, digit = (WHITE, PRIMARY) if key_style[0] == "white" else (PRIMARY, WHITE)
            d.rounded_rectangle([x + size * 0.04, top, x + size * 0.04 + sz, top + sz], radius=sz * 0.2, fill=box_fill)
            df = font(FONT_HEAD, size * 0.62)
            d.text((x + size * 0.04 + sz / 2, top + sz / 2), s, font=df, fill=digit, anchor="mm")
            x += size * 1.0
        elif kind == "f":                       # Finnish flag (Windows has no flag emoji glyphs)
            fw, fh = size * 1.15, size * 0.72
            top = baseline - size * 0.66
            x0 = x + size * 0.1
            d.rectangle([x0, top, x0 + fw, top + fh], fill=WHITE, outline=(200, 205, 215), width=max(1, int(size * 0.03)))
            blue = (0x00, 0x2F, 0x6C)
            cw = fh * 0.26
            d.rectangle([x0 + fw * 0.30, top, x0 + fw * 0.30 + cw, top + fh], fill=blue)
            d.rectangle([x0, top + fh / 2 - cw / 2, x0 + fw, top + fh / 2 + cw / 2], fill=blue)
            x += size * 1.35
    return x


def parse_markup(s):
    """'{y:...}' yellow box, '{g:...}' yellow + glow, '{u:...}' underline. Returns [(style, text)]."""
    out, pos = [], 0
    for m in re.finditer(r"\{([ygu]):(.*?)\}", s):
        if m.start() > pos: out.append(("p", s[pos:m.start()]))
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(s): out.append(("p", s[pos:]))
    return out


def plain(s):
    return "".join(t for _, t in parse_markup(s)).replace("[", "").replace("]", "")


# ============================================================================= line renderers
INNER_W = CARD_W - 2 * CARD_PAD_X
STYLE = {  # style: (font, size, colour)
    "h": (FONT_HEAD, 54, WHITE),
    "en": (FONT_BODY, 50, WHITE),
    "q": (FONT_BODY, 54, WHITE),
    "fi": (FONT_BODY, 60, TEXT),
    "mix": (FONT_BODY, 56, WHITE),
    "lbl": (FONT_HEAD, 42, WHITE),
    "cp": (FONT_HEAD, 44, WHITE),       # comment prompt line on the recap card (same size in every video)
}


def fit_size(text, fpath, size, maxw, extra=0, floor=30):
    while size > floor and text_width(text, fpath, size) + extra > maxw:
        size -= 2
    if floor >= FIT_MIN_V2 and text_width(text, fpath, size) + extra > maxw:
        raise SystemExit(f"CARD FAIL: {text!r} does not fit {maxw}px at the {floor}px floor — rewrap or split the card")
    return size


def new_layer(w, h):
    return Image.new("RGBA", (int(math.ceil(w)), int(math.ceil(h))), (0, 0, 0, 0))


def render_text_line(text, style, size=None):
    fpath, base, col = STYLE[style]
    size = fit_size(text, fpath, size or base, INNER_W, floor=FIT_MIN if style in ("h", "en", "q") else 30)
    f = font(fpath, size)
    asc, desc = f.getmetrics()
    w = text_width(text, fpath, size)
    img = new_layer(w + 4, asc + desc + 6)
    d = ImageDraw.Draw(img)
    draw_runs(d, img, 2, asc + 3, text, fpath, size, col)
    return img


def render_rich(segs, fpath, size, plain_col, in_box=False):
    """Inline segments; 'y'/'g' get their own yellow boxes, 'u' underlined (inside a yellow line box)."""
    f = font(fpath, size)
    asc, desc = f.getmetrics()
    padx, pady = 14, 8
    widths = []
    for st, t in segs:
        w = text_width(t.replace("[", "").replace("]", ""), fpath, size)
        widths.append(w + (2 * padx + 6 if st in "yg" else 0))
    total = sum(widths)
    hh = asc + desc + 2 * pady + 8
    img = new_layer(total + 8, hh)
    d = ImageDraw.Draw(img)
    x, base = 4, pady + asc + 4
    for (st, t), w in zip(segs, widths):
        if st in "yg":
            if st == "g":
                d.rounded_rectangle([x - 1, 0, x + w - 5, hh - 1], radius=16, fill=WHITE)
            d.rounded_rectangle([x + 3, 4, x + w - 9, hh - 5], radius=12, fill=YELLOW)
            if "[" in t:   # emphasised part inside the word: white glow ring, e.g. minu[lla]
                pre, rest = t.split("[", 1)
                mid, post = rest.split("]", 1)
                gx0 = x + padx + text_width(pre, fpath, size)
                gx1 = gx0 + text_width(mid, fpath, size)
                d.rounded_rectangle([gx0 - 5, 9, gx1 + 5, hh - 10], radius=10, outline=WHITE, width=5)
                t = pre + mid + post
            draw_runs(d, img, x + padx, base, t, fpath, size, TEXT)
        else:
            col = TEXT if in_box else plain_col
            draw_runs(d, img, x, base, t, fpath, size, col)
            if st == "u":
                uy = base + desc * 0.55
                d.rectangle([x, uy, x + w, uy + max(5, size * 0.09)], fill=PRIMARY)
        x += w
    return img


def render_fi_line(text, prefix=None, strike=False, size=None):
    """Finnish sentence on a yellow box (dark text). Optional ❌/✅ prefix outside the box, red strike."""
    fpath, base, _ = STYLE["fi"]
    segs = parse_markup(text)
    pre_w = 0
    size = size or base
    while True:
        pre_w = (size * 1.25) if prefix else 0
        tw = sum(text_width(t, fpath, size) for _, t in segs)
        if tw + 2 * 22 + pre_w <= INNER_W or size <= FIT_MIN:
            break
        size -= 2
    if RULES >= 2 and tw + 2 * 22 + pre_w > INNER_W:
        raise SystemExit(f"CARD FAIL: {text!r} does not fit {INNER_W}px at the {FIT_MIN}px floor — rewrap or split the card")
    f = font(fpath, size)
    asc, desc = f.getmetrics()
    padx, pady = 22, 10
    bw, bh = tw + 2 * padx, asc + desc + 2 * pady
    img = new_layer(pre_w + bw + 4, bh + 4)
    d = ImageDraw.Draw(img)
    if prefix:
        draw_runs(d, img, 0, pady + asc + 2, prefix, fpath, size, WHITE)
    bx = pre_w
    d.rounded_rectangle([bx, 2, bx + bw, 2 + bh], radius=14, fill=YELLOW)
    x, base = bx + padx, 2 + pady + asc
    for st, t in segs:
        w = text_width(t, fpath, size)
        draw_runs(d, img, x, base, t, fpath, size, TEXT)
        if st == "u":
            uy = base + desc * 0.45
            d.rectangle([x, uy, x + w, uy + max(5, size * 0.09)], fill=PRIMARY)
        x += w
    if strike:
        sy = 2 + pady + asc * 0.62
        d.rectangle([bx + padx - 8, sy, bx + bw - padx + 8, sy + max(6, size * 0.1)], fill=RED)
    return img


def render_fi_block(lines, size=56):
    """Full-message recap (consistency log 2026-12-21): several Finnish lines in ONE yellow box, left-aligned,
    fixed breaks, fixed size (never auto-shrunk). '{u:...}' underlines."""
    fpath = STYLE["fi"][0]
    f = font(fpath, size)
    asc, desc = f.getmetrics()
    padx, pady, lh = 30, 18, asc + desc + 4
    tw = max(text_width(plain(l), fpath, size) for l in lines)
    if size < FIT_MIN_V2 or tw + 2 * padx > INNER_W:
        raise SystemExit(f"CARD FAIL: message block {tw + 2 * padx:.0f}px wide at {size}px (max {INNER_W}, floor {FIT_MIN_V2}px)")
    img = new_layer(tw + 2 * padx, lh * len(lines) + 2 * pady)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=18, fill=YELLOW)
    for i, l in enumerate(lines):
        x, base = padx, pady + asc + i * lh
        for st, t in parse_markup(l):
            w = text_width(t, fpath, size)
            draw_runs(d, img, x, base, t, fpath, size, TEXT)
            if st == "u":
                uy = base + desc * 0.45
                d.rectangle([x, uy, x + w, uy + max(5, size * 0.09)], fill=PRIMARY)
            x += w
    return img


def render_label(text, badge=False, size=None):
    """Subtest slot label, e.g. '1 · Reading', with a green 'grade' badge slot.
    The slot is always reserved (QA YKI-001 g2 R1-01): the label sits at its final position from
    its first frame, and only the badge appears later — the label never moves."""
    t = render_text_line(text, "lbl", size)
    f = font(FONT_BODY, 34)
    bw = f.getlength("grade") + 64
    bh = 50
    img = new_layer(t.width + 18 + bw, max(t.height, bh))
    img.alpha_composite(t, (0, (img.height - t.height) // 2))
    if not badge:
        return img
    d = ImageDraw.Draw(img)
    bx, by = t.width + 18, (img.height - bh) // 2
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh // 2, fill=GREEN)
    # check mark
    d.line([(bx + 16, by + 26), (bx + 25, by + 35), (bx + 40, by + 15)], fill=WHITE, width=6, joint="curve")
    d.text((bx + 50, by + bh / 2), "grade", font=f, fill=WHITE, anchor="lm")
    return img


def render_slots4():
    img = new_layer(INNER_W, 120)
    d = ImageDraw.Draw(img)
    n, sz, gap = 4, 104, 34
    x0 = (INNER_W - (n * sz + (n - 1) * gap)) / 2
    f = font(FONT_HEAD, 48)
    for i in range(n):
        x = x0 + i * (sz + gap)
        d.rounded_rectangle([x, 8, x + sz, 8 + sz], radius=20, outline=WHITE, width=5)
        d.text((x + sz / 2, 8 + sz / 2), str(i + 1), font=f, fill=WHITE, anchor="mm")
    return img


def render_stairs(labels=("Basic", "Intermediate", "Advanced"), glow=1):
    """3 steps; level name ABOVE each step, grade range inside the step."""
    img = new_layer(INNER_W, 270)
    d = ImageDraw.Draw(img)
    sw, gap = 236, 14
    x0 = (INNER_W - (3 * sw + 2 * gap)) / 2
    f = font(FONT_BODY, 34)
    fl = font(FONT_HEAD, 40)
    for i, lab in enumerate(labels):
        h = 84 + i * 62
        x, y1 = x0 + i * (sw + gap), 266
        y0 = y1 - h
        if i == glow:
            d.rounded_rectangle([x - 7, y0 - 7, x + sw + 7, y1 + 3], radius=18, fill=WHITE)
        d.rounded_rectangle([x, y0, x + sw, y1], radius=14, fill=YELLOW if i == glow else (0x3B, 0x63, 0xB0))
        d.text((x + sw / 2, y0 - 14 - (7 if i == glow else 0)), lab, font=f, fill=WHITE, anchor="mb")
        d.text((x + sw / 2, y1 - 42), f"{2 * i + 1}–{2 * i + 2}", font=fl, fill=TEXT if i == glow else WHITE, anchor="mm")
    return img


def render_scale6(hl=(3, 4)):
    img = new_layer(INNER_W, 110)
    d = ImageDraw.Draw(img)
    n, sz, gap = 6, 92, 16
    x0 = (INNER_W - (n * sz + (n - 1) * gap)) / 2
    f = font(FONT_HEAD, 46)
    for i in range(n):
        x = x0 + i * (sz + gap)
        on = (i + 1) in hl
        d.rounded_rectangle([x, 8, x + sz, 8 + sz], radius=16, fill=YELLOW if on else (0x3B, 0x63, 0xB0))
        d.text((x + sz / 2, 8 + sz / 2), str(i + 1), font=f, fill=TEXT if on else WHITE, anchor="mm")
    return img


def render_icons(items, nvis, size=96, keys=False):
    n = len(items)
    cell = size * 1.5
    img = new_layer(INNER_W, size * 1.35)
    d = ImageDraw.Draw(img)
    x0 = (INNER_W - n * cell) / 2
    for i, it in enumerate(items[:nvis]):
        x = x0 + i * cell + (cell - size * 1.12) / 2
        if keys:
            draw_runs(d, img, x + size * 0.06, size * 1.08, f"{it}\ufe0f\u20e3", FONT_BODY, size, WHITE)
        else:
            draw_runs(d, img, x, size * 1.08, it, FONT_BODY, size, WHITE)
    return img


# ============================================================================= card element
class Card:
    """A blue panel (#0B3D91) holding lines that appear at their own times (panel grows downward)."""

    def __init__(self, spec, T):
        self.spec = spec
        self.id = spec["id"]
        self.lines = spec["lines"]
        for ln in self.lines:
            ln["_t"] = T(ln["at"])
            if "badge_at" in ln: ln["_tb"] = T(ln["badge_at"])
            if "items_at" in ln: ln["_ti"] = [T(a) for a in ln["items_at"]]
        self.t_in = min(ln["_t"] for ln in self.lines)
        self.t_out = T(spec["until"])
        self.anim = spec.get("anim", "pop")
        self.pulse = spec.get("pulse", False)
        self.panel = spec.get("panel", True)
        self._cache = {}
        self.full_h = self.image(self.full_state()).height

    def state(self, t):
        st = []
        for ln in self.lines:
            vis = t >= ln["_t"]
            sub = 0
            if vis and "_tb" in ln: sub = int(t >= ln["_tb"])
            if vis and "_ti" in ln: sub = sum(t >= a for a in ln["_ti"])
            st.append((vis, sub))
        return tuple(st)

    def full_state(self):
        return tuple((True, len(ln.get("items_at", [])) or (1 if "badge_at" in ln else 0)) for ln in self.lines)

    def change_times(self):
        ts = []
        for ln in self.lines:
            ts.append(ln["_t"])
            if "_tb" in ln: ts.append(ln["_tb"])
            ts += ln.get("_ti", [])
        return sorted(set(ts))

    def line_image(self, ln, sub):
        s = ln["s"]
        if s in ("h", "en", "q", "lbl", "cp") and not ln.get("badge_at"):
            return render_text_line(ln["t"], s, ln.get("size"))
        if s == "lbl": return render_label(ln["t"], badge=bool(sub), size=ln.get("size"))
        if s == "fi": return render_fi_line(ln["t"], size=ln.get("size"))
        if s == "fi_block": return render_fi_block(ln["t"].split("\n"), size=ln.get("size", 56))
        if s == "fi_wrong": return render_fi_line(ln["t"], prefix="❌", strike=True, size=ln.get("size"))
        if s == "fi_right": return render_fi_line(ln["t"], prefix="✅", size=ln.get("size"))
        if s == "mix":
            fpath, size, col = STYLE["mix"]
            size = ln.get("size", size)
            segs = parse_markup(ln["t"])
            while size > FIT_MIN and sum(text_width(t.replace("[", "").replace("]", ""), fpath, size) + (34 if st in "yg" else 0) for st, t in segs) > INNER_W:
                size -= 2
            return render_rich(segs, fpath, size, col)
        if s == "slots4": return render_slots4()
        if s == "stairs": return render_stairs()
        if s == "scale6": return render_scale6()
        if s == "icons": return render_icons(ln["items"], sub, ln.get("size", 96))
        if s == "keys": return render_icons(ln["items"], len(ln["items"]), ln.get("size", 90), keys=True)
        raise ValueError(s)

    def image(self, st):
        if st in self._cache:
            return self._cache[st]
        imgs = [self.line_image(ln, sub) for ln, (vis, sub) in zip(self.lines, st) if vis]
        gap, pady = self.spec.get("gap", CARD_GAP), self.spec.get("pad_y", CARD_PAD_Y)
        hh = sum(i.height for i in imgs) + gap * (len(imgs) - 1) + 2 * pady
        img = new_layer(CARD_W, hh)
        d = ImageDraw.Draw(img)
        if self.panel:
            d.rounded_rectangle([0, 0, CARD_W - 1, hh - 1], radius=CARD_R, fill=PRIMARY)
        y = pady
        for li in imgs:
            img.alpha_composite(li, (int((CARD_W - li.width) / 2), int(y)))
            y += li.height + gap
        self._cache[st] = img
        return img


# ============================================================================= TTS + timeline
def parse_rows(rows):
    out = []
    for r in rows:
        rid, lang, text = r[:3]
        opts = r[3] if len(r) > 3 else {}
        parts = [p.strip() for p in text.split("…")]
        rep = 1
        if len(parts) == 2 and parts[0] == parts[1]:
            rep = 2
        out.append(dict(id=rid, lang=lang, text=text, say=parts[0] if rep == 2 else text, repeat=rep, **opts))
    return out


async def _tts(text, voice, rate):
    for attempt in range(6):
        try:
            audio, words = b"", []
            async for ch in __import__("edge_tts").Communicate(text, voice, rate=rate, boundary="WordBoundary").stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append(dict(text=ch["text"], s=ch["offset"] / 1e7, d=ch["duration"] / 1e7))
            if not audio:
                raise RuntimeError("empty audio")
            return audio, words
        except Exception as e:  # service sometimes disconnects
            print("  tts retry", attempt + 1, type(e).__name__, e)
            await asyncio.sleep(3 * (attempt + 1))
    raise RuntimeError(f"TTS failed: {text}")


def decode(path):
    p = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def trim(a, thr_db=-45.0, pre=0.015, post=0.04):
    win = int(0.005 * SR)
    n = len(a) // win
    rms = np.sqrt(np.mean(a[:n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    on = np.where(20 * np.log10(rms) > thr_db)[0]
    s = max(0, on[0] * win - int(pre * SR))
    e = min(len(a), (on[-1] + 1) * win + int(post * SR))
    return a[s:e], s / SR


MAX_PAUSE = 0.35       # internal pauses inside one TTS clip are capped (dead-air tightening)


def tighten(a, max_sil=MAX_PAUSE, thr_db=-45.0):
    """Shorten silent stretches longer than max_sil inside a clip. Returns (audio, cuts[(t_orig, removed)])."""
    win = int(0.01 * SR)
    n = len(a) // win
    rms = np.sqrt(np.mean(a[:n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thr_db
    keep, cuts, i, removed = [], [], 0, 0
    pos = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            run = (j - i) * win
            if run > max_sil * SR and i > 0 and j < n:
                half = int(max_sil * SR / 2)
                s0, s1 = i * win + half, j * win - half
                keep.append(a[pos:s0]); pos = s1
                removed += (s1 - s0)
                cuts.append((s1 / SR, removed / SR))
            i = j
        else:
            i += 1
    keep.append(a[pos:])
    return np.concatenate(keep), cuts


def remap(t, cuts):
    r = 0.0
    for t_orig, rem in cuts:
        if t >= t_orig: r = rem
    return t - r


def norm_word(w):
    return re.sub(r"[^0-9a-zåäöé]", "", w.lower())


def align_words(say, bounds, lead, dur, cuts=()):
    """Map script words (with punctuation) to times using edge-tts word boundaries."""
    sw = say.split()
    out, j = [], 0
    try:
        for b in bounds:
            key, acc, grp = norm_word(b["text"]), "", []
            while j < len(sw) and len(acc) < len(key):
                acc += norm_word(sw[j]); grp.append(sw[j]); j += 1
            while j < len(sw) and norm_word(sw[j]) == "":
                grp.append(sw[j]); j += 1
            if acc != key:
                raise ValueError(f"align {acc!r} != {key!r}")
            for k, g in enumerate(grp):
                s = b["s"] - lead + b["d"] * k / len(grp)
                e = b["s"] - lead + b["d"] * (k + 1) / len(grp)
                out.append(dict(w=g, s=max(0.0, remap(s, cuts)), e=min(dur, remap(e, cuts))))
        if j != len(sw):
            raise ValueError("leftover words")
        return out
    except ValueError as ex:  # proportional fallback
        print("  word-align fallback:", ex)
        tot = sum(len(w) + 1 for w in sw)
        acc, out = 0, []
        for w in sw:
            s = dur * acc / tot; acc += len(w) + 1
            out.append(dict(w=w, s=s, e=dur * acc / tot))
        return out


def build_clips(ep, rows):
    cdir = RAW / f"{ep['id']}_clips"
    cdir.mkdir(parents=True, exist_ok=True)
    for r in rows:
        mp3, js = cdir / f"{r['id']}.mp3", cdir / f"{r['id']}.json"
        voice, rate = VOICES[r["lang"]]
        said = yki_say.spoken(r["say"]) if r["lang"] == "en" else r["say"]   # "YKI" is said as a Finnish word
        meta = dict(text=said, voice=voice, rate=rate)
        if not (mp3.exists() and js.exists() and json.loads(js.read_text("utf-8"))["meta"] == meta):
            print("  TTS", r["id"], r["lang"], r["say"])
            audio, words = asyncio.run(_tts(said, voice, rate))
            mp3.write_bytes(audio)
            js.write_text(json.dumps(dict(meta=meta, words=words), ensure_ascii=False, indent=1), "utf-8")
        a = decode(mp3)
        if said != r["say"]:
            starts = [w["s"] for w in json.loads(js.read_text("utf-8"))["words"] if w["text"].startswith("Yki")]
            if len(starts) != len(yki_say.RX.findall(r["say"])):
                raise SystemExit(f"YKI FAIL row {r['id']}: {len(starts)} word boundaries found")
            a, r["yki"] = yki_say.patch(a, SR, starts, decode)
            print("  YKI -> Finnish [yki]", r["id"], r["yki"])
        a, lead = trim(a)
        a, cuts = tighten(a)
        r["audio"], r["dur"], r["cuts"] = a, len(a) / SR, cuts
        r["words"] = align_words(r["say"], json.loads(js.read_text("utf-8"))["words"], lead, r["dur"], cuts)
        if r.get("snap"):
            r["snapped"] = snap_onsets(r)


def snap_onsets(r, quiet_db=-42.0, loud_db=-32.0, before=0.08, after=0.30, min_quiet=0.03, min_step=0.08):
    """Row option "snap": move each word start (after the first) to the measured acoustic onset.
    edge-tts WordBoundary offsets run ~0.1–0.2 s early for Noora at −15 % (QA YKI-003 g2 R1-02).
    Onset = first 10 ms window inside [wb − before, wb + after] that is preceded by >= min_quiet s of
    quiet (< quiet_db) and reaches loud_db within 30 ms; onsets are kept monotonic (>= previous + min_step).
    If no onset is found the WordBoundary time is kept. Returns [(word, wb_s, new_s)]."""
    a = r["audio"]
    win = int(0.01 * SR)
    n = len(a) // win
    db = 20 * np.log10(np.sqrt(np.mean(a[:n * win].reshape(n, win) ** 2, axis=1)) + 1e-9)
    nq = int(round(min_quiet / 0.01))
    out, prev = [], 0.0
    for k, w in enumerate(r["words"]):
        if k == 0:
            prev = w["s"]; continue
        wb = w["s"]
        lo = max(int((wb - before) / 0.01), nq, int((prev + min_step) / 0.01))
        hi = min(int((wb + after) / 0.01), n - 3)
        new = None
        for i in range(lo, hi + 1):
            if db[i] >= quiet_db and all(db[i - nq:i] < quiet_db) and max(db[i:i + 3]) >= loud_db:
                new = i * 0.01
                break
        if new is not None:
            out.append((w["w"], wb, new))
            w["s"] = new
            w["e"] = max(w["e"], new + 0.05)
        prev = w["s"]
    return out


# ----------------------------------------------------------------------------- SRT planning
def wrap2(text, maxc=32, size=SUB_SIZE):
    """Wrap into <=2 lines of <=maxc chars whose box also fits SUB_MAX_W px at `size`. None if impossible."""
    def ok(line):
        return len(line) <= maxc and text_width(line, FONT_BODY, size) + 2 * SUB_PAD_X <= SUB_MAX_W
    if ok(text):
        return [text]
    words = text.split(" ")
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        if ok(a) and ok(b):
            score = abs(len(a) - len(b)) - (10 if a[-1] in ",.;:?!" else 0) + (4 if len(words[k - 1]) <= 3 else 0)
            score += 30 if a.count('"') % 2 else 0          # never split inside a quotation
            if best is None or score < best[0]:
                best = (score, [a, b])
    return best[1] if best else None


def sub_fit(text):
    """Brand Bible v1.1 §5: rewrap first at the standard size; only then step down, never below SUB_MIN.
    Returns (size, lines) or (None, None) — the caller must fail loudly."""
    for size in range(SUB_SIZE, SUB_MIN - 1, -2):
        lines = wrap2(text, size=size)
        if lines:
            return size, lines
    return None, None


def plan_blocks(r):
    """Return row-relative subtitle blocks: [(text, rel_start)] (end = next block start / row end+gap)."""
    if r["repeat"] == 2:
        one = r["dur"]
        total = 2 * one + GAP_REPEAT
        if total <= MAX_BLOCK - 0.2 and wrap2(r["text"]) and not r.get("split_reads"):   # split_reads: QA YKI-004 R1-03
            return [(r["text"], 0.0)]
        return [(r["say"], 0.0), (r["say"], one + GAP_REPEAT)]
    words = r["words"]
    n = len(words)
    tail = r["dur"] + GAP

    def bstart(i):
        return 0.0 if i == 0 else words[i]["s"] - 0.03

    # protected phrases (row option "keep"): no block break inside them
    bad = set()
    for ph in r.get("keep", []):
        pw = ph.split()
        for i in range(n - len(pw) + 1):
            if [w["w"] for w in words[i:i + len(pw)]] == pw:
                bad.update(range(i + 1, i + len(pw)))

    best = [None] * (n + 1)
    best[n] = (0.0, [])
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n + 1):
            txt = protect(" ".join(w["w"] for w in words[i:j]), r)
            lines = wrap2(txt)
            if lines is None:
                break
            dur = (bstart(j) if j < n else tail) - bstart(i)
            speech = (bstart(j) if j < n else r["dur"]) - bstart(i)
            if speech > MAX_BLOCK - 0.02 and j - i > 1:
                break
            if best[j] is None or j in bad:
                continue
            c = 1.0
            if dur < MIN_BLOCK: c += 100
            last = words[j - 1]["w"][-1]
            if j < n:
                c += 0 if last in ".?!" else (2 if last in ",;:" else 8)
                if words[j]["w"][-1] in ".?!": c += 4      # don't start a block with a sentence's last word
            if len(lines) == 2:
                c += abs(len(lines[0]) - len(lines[1])) / 20
                if lines[0][-1] not in ",.;:?!" and len(lines[0].split()[-1]) <= 3:
                    c += 0.5  # avoid ending line 1 on a short word ("to", "a")
            tot = c + best[j][0]
            if best[i] is None or tot < best[i][0]:
                best[i] = (tot, [(i, j)] + best[j][1])
    if best[0] is None:
        raise SystemExit(f"SUBTITLE FAIL row {r['id']}: no block plan fits 2 lines x 32 chars inside "
                         f"x{SAFE_X0}–{SAFE_X1} at {SUB_SIZE}px ({SUB_MIN}px floor) — fix the row, do not shrink")
    out = []
    for i, j in best[0][1]:
        out.append((protect(" ".join(w["w"] for w in words[i:j]), r), bstart(i)))
    return out


def protect(txt, r):
    for ph in r.get("keep", []):
        txt = txt.replace(ph, ph.replace(" ", "\u00a0"))
    return txt


def build_timeline(ep, rows):
    t = LEAD_IN
    for i, r in enumerate(rows):
        r["start"] = t
        r["reads"] = [(t, t + r["dur"])]
        if r["repeat"] == 2:
            s2 = t + r["dur"] + GAP_REPEAT
            r["reads"].append((s2, s2 + r["dur"]))
        r["end"] = r["reads"][-1][1]
        r["blocks"] = plan_blocks(r)
        nxt = rows[i + 1] if i + 1 < len(rows) else None
        gap = GAP_REPEAT if (r["repeat"] == 2 or (nxt and nxt["repeat"] == 2)) else GAP
        gap += r.get("extra_gap", 0.0)
        last_rel = r["blocks"][-1][1]
        rel_end = r["end"] - r["start"]
        gap = max(gap, MIN_BLOCK - (rel_end - last_rel))
        r["gap"] = gap
        t = r["end"] + gap
    cta = rows[-1]
    total = max(cta["end"] + 0.6, cta["start"] + 2.3)
    # assemble subtitle blocks
    subs = []
    for i, r in enumerate(rows):
        nxt_start = rows[i + 1]["start"] if i + 1 < len(rows) else total
        bl = r["blocks"]
        for k, (txt, rel) in enumerate(bl):
            s = r["start"] + rel
            e = (r["start"] + bl[k + 1][1]) if k + 1 < len(bl) else nxt_start
            e = min(e, s + MAX_BLOCK)
            subs.append(dict(row=r["id"], lang=r["lang"], text=txt, s=s, e=e,
                             burn=r["id"] not in (ep["hook"]["row"], rows[-1]["id"])))
    return total, subs


def write_vo(ep, rows, total):
    vo = np.zeros(int(math.ceil(total * SR)) + SR, dtype=np.float32)
    for r in rows:
        for s, _ in r["reads"]:
            i = int(round(s * SR))
            vo[i:i + len(r["audio"])] += r["audio"]
    vo = vo[:int(round(total * SR))]
    path = RAW / f"{ep['id']}_vo.wav"
    write_wav(path, vo)
    return vo, path


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768


# ----------------------------------------------------------------------------- SRT write/validate
def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(ep, subs):
    out = []
    for i, b in enumerate(subs, 1):
        size, wl = sub_fit(b["text"])
        if wl is None:
            raise SystemExit(f"SUBTITLE FAIL block {i} ({b['text']!r}): cannot fit in 2 lines x 32 chars inside "
                             f"x{SAFE_X0}–{SAFE_X1} even at the {SUB_MIN}px floor — rewrite/split the block, never shrink")
        lines = [l.replace("\u00a0", " ") for l in wl]
        b["size"] = size
        b["text"] = b["text"].replace("\u00a0", " ")
        body = "\n".join(lines)
        if b["lang"] == "fi":
            body = f'<font color="#FFD23F">{body}</font>'
        out.append(f"{i}\n{ts(b['s'])} --> {ts(b['e'])}\n{body}\n")
        b["lines"] = lines
    path = SUBS / f"{ep['id']}.srt"
    path.write_text("\n".join(out), encoding="utf-8")
    return path


def validate_srt(path):
    errs = []
    txt = pathlib.Path(path).read_text(encoding="utf-8")
    blocks = [b for b in re.split(r"\n\s*\n", txt.strip("\n")) if b.strip()]
    prev_end = -1
    tre = re.compile(r"^(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)$")
    for i, b in enumerate(blocks, 1):
        ls = b.split("\n")
        if ls[0].strip() != str(i): errs.append(f"block {i}: numbering '{ls[0]}'")
        m = tre.match(ls[1]) if len(ls) > 1 else None
        if not m:
            errs.append(f"block {i}: bad timecode line"); continue
        g = list(map(int, m.groups()))
        s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        if e <= s: errs.append(f"block {i}: end <= start")
        if s < prev_end - 1e-6: errs.append(f"block {i}: overlaps previous")
        d = e - s
        if d < MIN_BLOCK - 1e-6 or d > MAX_BLOCK + 1e-6: errs.append(f"block {i}: duration {d:.3f}s outside 1–3 s")
        text = ls[2:]
        if not 1 <= len(text) <= 2: errs.append(f"block {i}: {len(text)} lines")
        for l in text:
            pl = re.sub(r"</?font[^>]*>", "", l)
            if len(pl) > 32: errs.append(f"block {i}: line >32 chars ({len(pl)}): {pl}")
        prev_end = e
    return len(blocks), errs


# ============================================================================= frame composition
def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def pop_scale(x):
    """0..1 over the pop: 0.86 -> POP_MAX (1.02) -> 1.0  (Brand Bible v1.1 §3: max 1.02)"""
    if x >= 1: return 1.0
    if x < 0.6: return 0.86 + (POP_MAX - 0.86) * ease_out(x / 0.6)
    return POP_MAX - (POP_MAX - 1.0) * ((x - 0.6) / 0.4)


def with_alpha(img, a):
    if a >= 0.999: return img
    im = img.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def paste_scaled(canvas, img, cx, top, scale=1.0, alpha=1.0, anchor_center_y=False):
    if scale != 1.0:
        nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
        im = img.resize((nw, nh), Image.BICUBIC)
        ty = top + (img.height - nh) / 2
    else:
        im, ty = img, top
    im = with_alpha(im, alpha)
    px, py = int(round(cx - im.width / 2)), int(round(ty))
    canvas.alpha_composite(im, (px, py))
    bb = im.getchannel("A").getbbox()          # visible pixels only (panel included)
    return None if bb is None else (px + bb[0], py + bb[1], px + bb[2], py + bb[3])


class Hook:
    """Hook text: heading font, centered, word-pop timed across the hook VO row."""
    SIZE = 88

    def __init__(self, spec, row, cta_free=True):
        self.lines = spec["lines"]
        self.t0, self.t_out = 0.0, row["end"] + row["gap"] * 0.5
        size = self.SIZE
        wrapped = []
        for l in self.lines:
            wrapped += self.wrap(l, size)
        f = font(FONT_HEAD, size)
        asc, desc = f.getmetrics()
        lh = asc + desc + 8
        total_h = lh * len(wrapped)
        y0 = (SAFE_Y0 + SAFE_Y1) / 2 - total_h / 2 - 40
        self.words = []
        for li, line in enumerate(wrapped):
            ws = line.split(" ")
            widths = [text_width(w, FONT_HEAD, size) for w in ws]
            sp = f.getlength(" ")
            lw = sum(widths) + sp * (len(ws) - 1)
            x = CX - lw / 2
            for w, ww in zip(ws, widths):
                img = new_layer(ww + 8, lh + 10)
                draw_runs(ImageDraw.Draw(img), img, 4, asc + 6, w, FONT_HEAD, size, TEXT)
                self.words.append(dict(img=img, x=x - 4, y=y0 + li * lh - 6))
                x += ww + sp
        n = len(self.words)
        span = max(0.6, (row["end"] - row["start"]) * 0.8)
        for k, wd in enumerate(self.words):
            wd["t"] = 0.0 if k == 0 else row["start"] + span * k / n
        self.bbox = (min(w["x"] for w in self.words), y0 - 6,
                     max(w["x"] + w["img"].width for w in self.words), y0 + total_h + 4)

    @staticmethod
    def wrap(line, size):
        maxw = SAFE_X1 - SAFE_X0 - 40
        if text_width(line, FONT_HEAD, size) <= maxw:
            return [line]
        ws = line.split(" ")
        best = None
        for k in range(1, len(ws)):
            a, b = " ".join(ws[:k]), " ".join(ws[k:])
            if a.count('"') % 2:      # never break inside a quotation
                continue
            wa, wb = text_width(a, FONT_HEAD, size), text_width(b, FONT_HEAD, size)
            if wa <= maxw and wb <= maxw and (best is None or max(wa, wb) < best[0]):
                best = (max(wa, wb), [a, b])
        if best:
            return best[1]
        out, cur = [], ""
        for w in ws:
            c = (cur + " " + w).strip()
            if text_width(c, FONT_HEAD, size) <= maxw: cur = c
            else: out.append(cur); cur = w
        return out + [cur]

    def key(self, t):
        if t >= self.t_out: return None
        out_a = 1.0 if t < self.t_out - 0.12 else (self.t_out - t) / 0.12
        parts = []
        for k, wd in enumerate(self.words):
            if t >= wd["t"]:
                x = (t - wd["t"]) / 0.16
                parts.append((k, round(pop_scale(x), 3)))
        return ("hook", tuple(parts), round(out_a, 2))

    def draw(self, canvas, t):
        k = self.key(t)
        if not k: return
        _, parts, a = k
        boxes = []
        for idx, sc in parts:
            wd = self.words[idx]
            img = wd["img"]
            boxes.append(("hook", paste_scaled(canvas, img, wd["x"] + img.width / 2, wd["y"], sc, a), sc))
        return boxes


class Pill:
    def __init__(self, text):
        f = font(FONT_HEAD, PILL["size"])
        tw = f.getlength(text)
        w, h = tw + 2 * PILL["pad"], PILL["h"]
        self.img = new_layer(w, h)
        d = ImageDraw.Draw(self.img)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=PRIMARY)
        d.text((w / 2, h / 2 + 1), text, font=f, fill=WHITE, anchor="mm")
        self.bbox = (PILL["x"], PILL["y"], PILL["x"] + w, PILL["y"] + h)

    def key(self, t):
        if not PILL["t_in"] <= t < PILL["t_out"]: return None
        x = ease_out((t - PILL["t_in"]) / (PILL["slide_fr"] / FPS))
        a = min(1.0, (PILL["t_out"] - t) / 0.2)
        return ("pill", round(x, 3), round(a, 2))

    def draw(self, canvas, t):
        k = self.key(t)
        if not k: return
        _, x, a = k
        px = int(-self.img.width + (PILL["x"] + self.img.width) * x)
        canvas.alpha_composite(with_alpha(self.img, a * min(1, x * 1.5)), (px, PILL["y"]))
        return [("pill", (px, PILL["y"], px + self.img.width, PILL["y"] + self.img.height), 1.0)]


class EndCard:
    def __init__(self, t_in, t_out):
        self.t_in, self.t_out = t_in, t_out
        logo = Image.open(LOGO_H).convert("RGBA")
        lw = 760
        self.logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        size = 76
        lines = ["Follow for daily", "YKI prep 🇫🇮"]
        f = font(FONT_HEAD, size)
        asc, desc = f.getmetrics()
        lh = asc + desc + 6
        self.txt = new_layer(SAFE_X1 - SAFE_X0, lh * 2 + 10)
        d = ImageDraw.Draw(self.txt)
        for i, l in enumerate(lines):
            w = text_width(l, FONT_HEAD, size)
            draw_runs(d, self.txt, (self.txt.width - w) / 2, asc + 4 + i * lh, l, FONT_HEAD, size, TEXT)
        gap = 70
        tot = self.logo.height + gap + self.txt.height
        self.y_logo = (REGION_Y0 + REGION_Y1) / 2 - tot / 2
        self.y_txt = self.y_logo + self.logo.height + gap
        self.bbox = (CX - lw / 2, self.y_logo, CX + lw / 2, self.y_txt + self.txt.height)
        self.txt_w = max(text_width(l, FONT_HEAD, size) for l in lines)

    def key(self, t):
        if not self.t_in <= t: return None
        x = (t - self.t_in) / 0.2
        return ("end", round(pop_scale(x), 3), round(min(1, x * 1.6), 2))

    def draw(self, canvas, t):
        k = self.key(t)
        if not k: return
        _, sc, a = k
        return [("end card logo", paste_scaled(canvas, self.logo, CX, self.y_logo, sc, a), sc),
                ("end card text", paste_scaled(canvas, self.txt, CX, self.y_txt, sc, a), sc)]


class Illus:
    """OPT-IN illustration scene (EPISODE["illustrations"]; scenes in yki_illus.py). One scene per teaching
    beat inside a reserved box. Layer motion: entrance IN_FR frames ease-in-out (scale 0.90 -> 1.00, fade,
    rise 16 px) at `at`, exit OUT_FR frames (fade, scale -> 0.96) ending exactly at `until`. Scale never
    exceeds 1.0 at layer level (sub-element pops inside a scene max 1.02). Cues: {name: time ref} (absolute
    ref, converted to seconds after `at`) or a number (seconds after `at`).

    Placement, rules v1 (YKI-001–003): explicit `box` (x0, y0, x1, y1), content where the scene draws it.
    Placement, rules v2 (YKI-004+): the drawn content is TOP-ALIGNED — its highest pixel over the whole scene sits on
    the box top. Give `under`=<card id> + `size`=(w, h) instead of `box`: the box top is then ILLUS_GAP px under the
    card's drawn bottom, and when the card grows a line the scene eases down in the FOLLOW_DUR s before it."""

    def __init__(self, spec, T, cards=None):
        import yki_illus as IL
        self.IL = IL
        self.spec, self.id, self.scene = spec, spec["id"], spec["scene"]
        if self.scene not in IL.SCENES:
            raise SystemExit(f"unknown illustration scene {self.scene!r}")
        self.t_in, self.t_out = T(spec["at"]), T(spec["until"])
        self.cues = {k: (float(v) if isinstance(v, (int, float)) else T(v) - self.t_in)
                     for k, v in spec.get("cues", {}).items()}
        self.shift, self.moves, self.problems = 0, [], []
        if RULES < 2:
            self.box = tuple(int(v) for v in spec["box"])
            self.w, self.h = self.box[2] - self.box[0], self.box[3] - self.box[1]
            return
        if "under" in spec:
            c = cards[spec["under"]]
            self.w, self.h = spec["size"]
            hgt = lambda t: c.image(c.state(t)).height
            y0 = int(round(c.top)) + hgt(self.t_in) + ILLUS_GAP
            for ct in c.change_times():
                if self.t_in + 1e-6 < ct < self.t_out - 1e-6:
                    self.moves.append((max(self.t_in, ct - FOLLOW_DUR), ct, hgt(ct + 1e-6) - hgt(ct - 1e-4)))
            x0 = CX - self.w // 2 + spec.get("dx", 0)
        else:
            x0, y0, x1, y1 = (int(v) for v in spec["box"])
            self.w, self.h = x1 - x0, y1 - y0
        n = max(1, int((self.t_out - self.t_in) * FPS))       # drawn extent over the whole scene
        bbs = [IL.render_scene(self.scene, self.w, self.h, k / FPS, self.cues).getchannel("A").getbbox() for k in range(n + 1)]
        bbs = [b for b in bbs if b]
        ext = (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
        if ext[0] <= 0 or ext[1] <= 0 or ext[2] >= self.w or ext[3] >= self.h:
            self.problems.append(f"illus {self.id}: drawing {ext} touches its {self.w}x{self.h} canvas edge (clipped)")
        self.shift, self.y0 = -ext[1], y0
        y_end = y0 + sum(m[2] for m in self.moves)
        self.box = (x0, y_end, x0 + self.w, y_end + ext[3] - ext[1])      # final resting box of the drawn content

    def y(self, t):
        if RULES < 2: return self.box[1]
        return self.y0 + self.shift + sum(d * self.IL.eio((t - a) / max(1e-6, b - a)) for a, b, d in self.moves)

    def key(self, t):
        if not self.t_in <= t < self.t_out: return None
        return ("illus", self.id, int(round((t - self.t_in) * FPS)))

    def transform(self, t):
        IL = self.IL
        x_in = (t - self.t_in) / (IL.IN_FR / FPS)
        x_out = (self.t_out - t) / (IL.OUT_FR / FPS)
        e_in, e_out = IL.eio(x_in), IL.eio(x_out)
        sc = (0.90 + 0.10 * e_in) * (0.96 + 0.04 * e_out)
        return sc, e_in * e_out, (1 - e_in) * 16

    def draw(self, canvas, t):
        if not self.t_in <= t < self.t_out: return
        sc, a, dy = self.transform(t)
        img = self.IL.render_scene(self.scene, self.w, self.h, t - self.t_in, self.cues)
        cx = (self.box[0] + self.box[2]) / 2
        return [(f"illus {self.id}", paste_scaled(canvas, img, cx, self.y(t) + dy, round(sc, 4), a), round(sc, 4))]


def boxes_intersect(a, b, pad=0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def box_dist(a, b):
    """Euclidean distance between two boxes (0 = touching / overlapping)."""
    return math.hypot(max(0, a[0] - b[2], b[0] - a[2]), max(0, a[1] - b[3], b[1] - a[3]))


def render_sub(block):
    lines = block["lines"]
    fi = block["lang"] == "fi"
    size = block.get("size", SUB_SIZE)
    if not (SUB_MIN <= size <= SUB_MAX) or len(lines) > 2 or \
            max(text_width(l, FONT_BODY, size) for l in lines) + 2 * SUB_PAD_X > SUB_MAX_W:
        raise SystemExit(f"SUBTITLE FAIL: {lines!r} does not fit x{SAFE_X0}–{SAFE_X1} in 2 lines at "
                         f"{size}px (allowed {SUB_MIN}–{SUB_MAX}px) — never shrink below {SUB_MIN}px")
    f = font(FONT_BODY, size)
    asc, desc = f.getmetrics()
    lh = asc + desc - 4
    padx, pady = SUB_PAD_X, 14
    tw = max(text_width(l, FONT_BODY, size) for l in lines)
    w, h = tw + 2 * padx, lh * len(lines) + 2 * pady
    img = new_layer(w, h)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=YELLOW + (255,) if fi else (17, 24, 39, 204))
    for i, l in enumerate(lines):
        lw = text_width(l, FONT_BODY, size)
        draw_runs(d, img, (w - lw) / 2, pady + asc + i * lh - 2, l, FONT_BODY, size, TEXT if fi else WHITE)
    return img


# ============================================================================= build
def load_episode(vid):
    mod = importlib.import_module("episodes.yki_" + vid.split("-")[1])
    return mod.EPISODE


def make_T(rows, total):
    by = {r["id"]: r for r in rows}

    def T(ref):
        if isinstance(ref, (int, float)): return float(ref)
        if ref == "end": return total
        m = re.match(r"^([^>#+]+)(>|#2|\+(.+))?$", ref)
        rid, suf, word = m.group(1), m.group(2), m.group(3)
        r = by[rid]
        if not suf: return r["start"]
        if suf == ">": return r["end"]
        if suf == "#2": return r["reads"][1][0]
        for w in r["words"]:
            if norm_word(w["w"]) == norm_word(word) and w["w"].strip(",.:;!?\"'").startswith(word[0]):
                return r["start"] + max(0.0, w["s"] - 0.03)
        raise KeyError(f"word {word!r} not in row {rid}")
    return T


def layout_groups(cards, groups):
    """Each group is a list of card ids stacked vertically and centred in the content region."""
    for g in groups:
        cs = [cards[c] for c in g]
        tot = sum(c.full_h for c in cs) + GROUP_GAP * (len(cs) - 1)
        y = (REGION_Y0 + REGION_Y1) / 2 - tot / 2
        for c in cs:
            c.top = y
            y += c.full_h + GROUP_GAP


def build(vid, version, dry=False, check=False, preview=None):
    """preview: optional {frame_index: png_path} — saves those composed frames (check mode, no encode)."""
    ep = load_episode(vid)
    set_rules(ep)
    rows = parse_rows(ep["rows"])
    print(f"== {vid}: TTS / clips")
    build_clips(ep, rows)
    total, subs = build_timeline(ep, rows)
    vo, vo_path = write_vo(ep, rows, total)
    srt = write_srt(ep, subs)
    nblk, errs = validate_srt(srt)
    print(f"  VO {vo_path.name}: {total:.3f}s; SRT {nblk} blocks, errors: {errs or 'none'}")
    T = make_T(rows, total)
    by = {r["id"]: r for r in rows}

    # ---- elements
    cta = rows[-1]
    hook = Hook(ep["hook"], by[ep["hook"]["row"]])
    pill = Pill(ep["tag"])
    cards = {}
    for spec in ep["cards"]:
        cards[spec["id"]] = Card(spec, T)
    layout_groups(cards, ep["groups"])
    end = EndCard(cta["start"] - 0.05, total)
    illus = [Illus(s, T, cards) for s in ep.get("illustrations", [])]       # opt-in; [] = identical to pre-illustration renders
    wm = Image.open(LOGO_MARK).convert("RGBA")
    wm = wm.resize((WM["w"], int(wm.height * WM["w"] / wm.width)), Image.LANCZOS)
    wm = with_alpha(wm, WM["alpha"])
    wm_pos = (WM["x1"] - wm.width, WM["y"])

    # ---- safe-zone / overlap checks
    problems = []

    def chk(name, x0, y0, x1, y1, t0=None, t1=None):
        if x0 < SAFE_X0 - 0.5 or x1 > SAFE_X1 + 0.5 or y0 < SAFE_Y0 - 0.5 or y1 > SAFE_Y1 + 0.5:
            problems.append(f"{name} outside safe zone: ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")
    chk("hook", *hook.bbox)
    chk("pill", *pill.bbox)
    chk("watermark", wm_pos[0], wm_pos[1], wm_pos[0] + wm.width, wm_pos[1] + wm.height)
    if pill.bbox[2] > wm_pos[0] - 10: problems.append("pill overlaps watermark")
    for c in cards.values():
        chk(f"card {c.id}", CARD_X, c.top, CARD_X + CARD_W, c.top + c.full_h)
        if c.top < REGION_Y0 - 0.5 or c.top + c.full_h > REGION_Y1 + 0.5:
            problems.append(f"card {c.id} outside content region: {c.top:.0f}-{c.top + c.full_h:.0f}")
    chk("end card", *end.bbox)
    sub_imgs = {}
    for i, b in enumerate(subs):
        if not b["burn"]: continue
        im = render_sub(b)
        sub_imgs[i] = im
        chk(f"subtitle {i + 1}", CX - im.width / 2, SUB_BOTTOM - im.height, CX + im.width / 2, SUB_BOTTOM)
    # visible cards must not overlap each other in time+space
    cl = list(cards.values())
    for a in range(len(cl)):
        for b in range(a + 1, len(cl)):
            A, B = cl[a], cl[b]
            if A.t_in < B.t_out and B.t_in < A.t_out:
                if A.top < B.top + B.full_h and B.top < A.top + A.full_h:
                    problems.append(f"cards {A.id} and {B.id} overlap on screen")
    # illustration boxes: inside the safe zone, never over a card / subtitle / hook / end card / pill / watermark
    # that is on screen at the same time (static check on full reserved boxes; exact per-frame check below)
    for il in illus:
        problems += il.problems
        chk(f"illus {il.id}", *il.box)
        live = lambda t0, t1: il.t_in < t1 and t0 < il.t_out
        # a card is checked at the largest state it reaches while the scene is on screen (cards only grow downward);
        # a scene may therefore sit under a card's current lines and must exit before the card grows into its box
        def card_bottom(c):
            t_last = min(il.t_out, c.t_out) - 1e-4
            return c.top + (c.image(c.state(t_last)).height if t_last >= c.t_in else c.full_h)
        others = [(f"card {c.id}", (CARD_X, c.top, CARD_X + CARD_W, card_bottom(c)), c.t_in, c.t_out) for c in cards.values()]
        others += [(f"subtitle {i + 1}", (CX - im.width / 2, SUB_BOTTOM - im.height, CX + im.width / 2, SUB_BOTTOM), subs[i]["s"], subs[i]["e"])
                   for i, im in sub_imgs.items()]
        others += [("hook", hook.bbox, 0.0, hook.t_out), ("end card", end.bbox, end.t_in, total),
                   ("pill", pill.bbox, PILL["t_in"], PILL["t_out"]),
                   ("watermark", (wm_pos[0], wm_pos[1], wm_pos[0] + wm.width, wm_pos[1] + wm.height), 0.0, end.t_in)]
        for name, bb, t0, t1 in others:
            if live(t0, t1) and boxes_intersect(il.box, bb):
                problems.append(f"illus {il.id} box {il.box} overlaps {name} {tuple(int(v) for v in bb)} "
                                f"during {max(il.t_in, t0):.2f}–{min(il.t_out, t1):.2f}s")
    print("  layout check:", problems or "OK")

    # ---- SFX + mix
    sfx_events = []
    for c in cards.values():
        for ln in c.lines:
            if ln.get("sfx"): sfx_events.append((ln["_t"], ln["sfx"]))
            if ln.get("items_sfx"):
                for tt in ln["_ti"]: sfx_events.append((tt, ln["items_sfx"]))
    sfx_events.sort()
    mix = vo.copy()
    for t0, name in sfx_events:
        s = read_wav(SFX_DIR / f"{name}.wav") * (10 ** (SFX_GAIN_DB[name] / 20))
        i = int(t0 * SR)
        n = min(len(s), len(mix) - i)
        mix[i:i + n] += s[:n]
    tmpdir = RAW / f"{vid}_clips"
    mix_path = tmpdir / "_mix.wav"
    write_wav(mix_path, mix)

    info = dict(ep=ep, rows=rows, subs=subs, total=total, cards=cards, hook=hook, pill=pill, end=end,
                wm=(wm_pos, wm.size), sfx=sfx_events, problems=problems, srt=srt, srt_errs=errs, illus=illus)
    if dry:
        return info
    # ---- loudness: stereo measure, peak-limit below target TP, linear gain; iterate until within 0.1 LU
    norm_path = tmpdir / "_mix_norm.wav"

    def measure(path):
        p1 = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-af",
                             "aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True)
        m = json.loads(p1.stderr[p1.stderr.rindex("{"):p1.stderr.rindex("}") + 1])
        return float(m["input_i"]), float(m["input_tp"])

    if not check:        # check mode: layout-only pass (compose every frame + safe-zone check), no audio/encode
        I0, tp0 = measure(mix_path)
        gain = -14.0 - I0
        for it in range(4):
            lim = 10 ** ((-1.6 - gain) / 20)
            af = f"aformat=channel_layouts=stereo,alimiter=limit={min(1.0, lim):.4f}:attack=2:release=60:level=false,volume={gain:.2f}dB"
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(mix_path), "-af", af, "-ar", str(SR),
                            "-c:a", "pcm_f32le", str(norm_path)], check=True)
            I1, tp1 = measure(norm_path)
            print(f"  loudness pass {it + 1}: gain {gain:+.2f} dB -> {I1:.2f} LUFS, {tp1:.2f} dBTP")
            if abs(I1 + 14.0) <= 0.1:
                break
            gain += -14.0 - I1
        info["loud_chain"] = f"mix {I0:.1f} LUFS / {tp0:.1f} dBTP -> limiter + {gain:+.2f} dB"

    # ---- frames -> ffmpeg
    out = EXPORTS / f"{vid}_{ep['series']}_{ep['slug']}_v{version}.mp4"
    if out.exists() and not check:
        raise SystemExit(f"{out} exists — never overwrite; bump --version")
    base = Image.new("RGBA", (W, H), BG + (255,))
    nframes = int(round(total * FPS))
    frame_boxes = []
    cmd = [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(norm_path), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-b:v", "12M", "-minrate", "12M", "-maxrate", "12M", "-bufsize", "24M", "-x264-params", "nal-hrd=cbr", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)]
    proc = None if check else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_key, last_bytes, last_fr, il_hits = None, None, None, {}
    il_pad = ILLUS_CLEAR if RULES >= 2 else 0
    il_min, il_gap = {}, {}                      # v2: min distance per scene (any frame) / drawn gap to its card (held frame)
    card_list = sorted(cards.values(), key=lambda c: c.t_in)
    for fi in range(nframes):
        t = fi / FPS
        keys = []
        keys.append(hook.key(t))
        keys.append(pill.key(t))
        show_wm = t < end.t_in
        keys.append(show_wm)
        cstates = []
        for c in card_list:
            if not (c.t_in <= t < c.t_out):
                cstates.append(None); continue
            st = c.state(t)
            x_in = (t - c.t_in) / 0.2
            a_out = min(1.0, (c.t_out - t) / 0.12)
            sc = pop_scale(x_in) if c.anim == "pop" else 1.0
            dx = (1 - ease_out(x_in / 1.2)) * 160 if c.anim == "slide" else 0
            a_in = min(1.0, x_in * 1.6)
            if c.pulse and x_in >= 1:      # held pulse: max scale POP_MAX (1.02) -> panel stays in x60–920
                sc = 1 + PULSE_AMP * math.sin(2 * math.pi * 1.4 * (t - c.t_in - 0.2))
            # crossfade from previous state after a line is added
            prev, xf = None, 1.0
            for ct in c.change_times():
                if c.t_in < ct <= t and t - ct < 0.15:
                    prev = c.state(ct - 1e-4); xf = (t - ct) / 0.15
            cstates.append((st, round(sc, 3), round(dx, 1), round(a_in * a_out, 2), prev, round(xf, 2)))
        keys.append(tuple(cstates))
        keys.append(tuple(il.key(t) for il in illus))
        keys.append(end.key(t))
        sub_i = next((i for i, b in enumerate(subs) if b["burn"] and b["s"] <= t < b["e"]), None)
        keys.append(sub_i)
        key = tuple(keys)
        if key != last_key:
            fr = base.copy()
            boxes = []                                   # (element, visible bbox, scale) for the safe-zone check
            if show_wm:
                fr.alpha_composite(wm, wm_pos)
                boxes.append(("watermark", (wm_pos[0], wm_pos[1], wm_pos[0] + wm.width, wm_pos[1] + wm.height), 1.0))
            boxes += hook.draw(fr, t) or []
            boxes += pill.draw(fr, t) or []
            for il in illus:                             # under the cards (they never overlap; checked below)
                boxes += il.draw(fr, t) or []
            for c, cs in zip(card_list, cstates):
                if cs is None: continue
                st, sc, dx, a, prev, xf = cs
                img = c.image(st)
                if prev is not None and xf < 1:
                    boxes.append((f"card {c.id}", paste_scaled(fr, c.image(prev), CX + dx, c.top, sc, a), sc))
                    boxes.append((f"card {c.id}", paste_scaled(fr, img, CX + dx, c.top, sc, a * xf), sc))
                else:
                    boxes.append((f"card {c.id}", paste_scaled(fr, img, CX + dx, c.top, sc, a), sc))
            boxes += end.draw(fr, t) or []
            if sub_i is not None:
                im = sub_imgs[sub_i]
                sx, sy = int(CX - im.width / 2), int(SUB_BOTTOM - im.height)
                fr.alpha_composite(im, (sx, sy))
                boxes.append((f"subtitle {sub_i + 1}", (sx, sy, sx + im.width, sy + im.height), 1.0))
            last_bytes = None if proc is None else fr.convert("RGB").tobytes()
            last_key = key
            last_fr = fr
            for n_il, b_il, _ in boxes:                  # per-frame: illustration vs every other drawn element
                if not n_il.startswith("illus") or b_il is None: continue
                for n_o, b_o, _ in boxes:
                    if n_o.startswith("illus") or b_o is None: continue
                    if il_pad:
                        dist = box_dist(b_il, b_o)
                        if dist < il_min.get(n_il, (1e9,))[0]: il_min[n_il] = (dist, n_o, fi)
                        il_o = next(i for i in illus if f"illus {i.id}" == n_il)
                        if fi == int(round((il_o.t_out - 0.35) * FPS)) and n_o == f"card {il_o.spec.get('under')}":
                            il_gap[n_il] = b_il[1] - b_o[3]
                    if boxes_intersect(b_il, b_o, il_pad) and (not il_pad or box_dist(b_il, b_o) < il_pad):
                        il_hits.setdefault((n_il, n_o), []).append(fi)
        if preview and fi in preview:
            last_fr.convert("RGB").save(preview[fi])
        frame_boxes.append(boxes)
        if proc is not None:
            proc.stdin.write(last_bytes)
        if fi % 150 == 0: print(f"  frame {fi}/{nframes}")
    if proc is not None:
        proc.stdin.close()
        proc.wait()
        if proc.returncode: raise SystemExit("ffmpeg failed")
        info["export"] = out
    info["safe"] = safe_zone_report(frame_boxes)
    if illus:
        n_il = sum(1 for bx in frame_boxes if any(n.startswith("illus") for n, _, _ in bx))
        hits = "; ".join(f"{a} x {b}: {len(v)} fr ({v[0] / FPS:.2f}–{v[-1] / FPS:.2f}s)" for (a, b), v in il_hits.items())
        il_sc = max((sc for bx in frame_boxes for n, _, sc in bx if n.startswith("illus")), default=0)
        info["illus_check"] = dict(ok=not il_hits, summary=(
            f"{'PASS' if not il_hits else 'FAIL'} — {len(illus)} scenes, {n_il} frames with an illustration; "
            f"illustration bbox overlapping a card / subtitle / hook / pill / watermark / end card: {hits or 'none'}; "
            f"max illustration layer scale {il_sc:.3f}"))
        if RULES >= 2:
            info["illus_check"]["summary"] += (
                f"; required distance {il_pad} px on every frame; min distance per scene: "
                + ", ".join(f"{k[6:]} {v[0]:.0f} px ({v[1]}, {v[2] / FPS:.2f}s)" for k, v in il_min.items())
                + "; drawn gap to own card at the held frame: " + ", ".join(f"{k[6:]} {v} px" for k, v in il_gap.items()))
        info["safe"]["ok"] = info["safe"]["ok"] and not il_hits
        print("  illustration overlap check (per frame):", info["illus_check"]["summary"])
    print("  safe-zone check (per frame):", info["safe"]["summary"])
    return info


def safe_zone_report(frame_boxes):
    """Per-frame safe-zone check from the layout data (exact drawn bboxes, panels included).
    A crossing span longer than MAX_CROSS s = held-state violation (fail). Also checks max scale <= POP_MAX."""
    spans, cur, max_sc = [], {}, {}
    for fi, boxes in enumerate(frame_boxes + [[]]):
        out_now = {}
        for name, b, sc in boxes:
            if b is None: continue
            max_sc[name.split(" ")[0]] = max(max_sc.get(name.split(" ")[0], 0), sc)
            if b[0] < SAFE_X0 - 0.5 or b[2] > SAFE_X1 + 0.5 or b[1] < SAFE_Y0 - 0.5 or b[3] > SAFE_Y1 + 0.5:
                o = out_now.setdefault(name, list(b))
                o[:] = [min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])]
        for name in list(cur):
            if name not in out_now:
                f0, bb = cur.pop(name)
                spans.append(dict(el=name, t0=f0 / FPS, t1=fi / FPS, frames=fi - f0, bbox=tuple(bb)))
        for name, b in out_now.items():
            if name in cur:
                bb = cur[name][1]
                bb[:] = [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
            else:
                cur[name] = (fi, list(b))
    held = [s for s in spans if s["frames"] / FPS > MAX_CROSS + 1e-6]
    scale_bad = {k: v for k, v in max_sc.items() if v > POP_MAX + 1e-3}
    fmt_s = lambda s: f"{s['el']} {s['t0']:.2f}–{s['t1']:.2f}s ({s['frames']} fr) bbox x{s['bbox'][0]}–{s['bbox'][2]} y{s['bbox'][1]}–{s['bbox'][3]}"
    ok = not held and not scale_bad
    summary = (f"{'PASS' if ok else 'FAIL'} — {len(frame_boxes)} frames; held-state violations: "
               f"{'; '.join(map(fmt_s, held)) or 'none'}; transitions crossing (<= {MAX_CROSS} s, allowed): "
               f"{'; '.join(map(fmt_s, spans)) or 'none'}; max scale: "
               f"{', '.join(f'{k} {v:.3f}' for k, v in sorted(max_sc.items()))}"
               + (f"; SCALE > {POP_MAX}: {scale_bad}" if scale_bad else ""))
    return dict(ok=ok, held=held, spans=spans, max_scale=max_sc, summary=summary)


# ============================================================================= verification
def probe(path):
    p = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                        "stream=codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,bit_rate",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def loudness(path):
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = p.stderr[p.stderr.rindex("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    return I, tp


def frames(path, times, tag):
    outd = EXPORTS / "frames"
    outd.mkdir(exist_ok=True)
    res = []
    for name, t in times:
        o = outd / f"{pathlib.Path(path).stem}_{name}.png"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", str(o)],
                       check=True)
        res.append(o)
    return res


def scan_export(path, fps=10, thr=40, min_px=12):
    """Independent pixel scan of the rendered export at `fps`: every pixel that differs from the
    background by > thr (any channel) and lies outside x60–920 / y250–1440 counts. A sample with
    >= min_px such pixels is 'outside'. Runs of consecutive outside samples longer than MAX_CROSS s
    (i.e. >= 4 samples at 10 fps) are held-state violations."""
    p = subprocess.Popen([FFMPEG, "-v", "error", "-i", str(path), "-vf", f"fps={fps}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    fsz = W * H * 3
    mask_out = np.ones((H, W), bool)
    mask_out[SAFE_Y0:SAFE_Y1, SAFE_X0:SAFE_X1] = False
    bg = np.array(BG, np.int16)
    hits, k = [], 0
    while True:
        buf = p.stdout.read(fsz)
        if len(buf) < fsz: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.int16)
        m = (np.abs(fr - bg).max(axis=2) > thr) & mask_out
        n = int(m.sum())
        if n >= min_px:
            ys, xs = np.nonzero(m)
            hits.append((k / fps, n, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
        k += 1
    p.wait()
    runs, cur = [], None
    for t, n, bb in hits:
        if cur and abs(t - cur["t1"] - 1 / fps) < 1e-6:
            cur["t1"] = t; cur["n"] += 1
            cur["bbox"] = (min(cur["bbox"][0], bb[0]), min(cur["bbox"][1], bb[1]), max(cur["bbox"][2], bb[2]), max(cur["bbox"][3], bb[3]))
        else:
            cur = dict(t0=t, t1=t, n=1, bbox=bb); runs.append(cur)
    held = [r for r in runs if (r["n"] - 1) / fps > MAX_CROSS + 1e-6]   # n samples span >= (n-1)/fps s
    f = lambda r: f"{r['t0']:.1f}–{r['t1']:.1f}s ({r['n']} samples) x{r['bbox'][0]}–{r['bbox'][2]} y{r['bbox'][1]}–{r['bbox'][3]}"
    summary = (f"{'PASS' if not held else 'FAIL'} — {k} frames scanned at {fps} fps; held violations: "
               f"{'; '.join(map(f, held)) or 'none'}; transient samples outside (allowed <= {MAX_CROSS} s): "
               f"{'; '.join(map(f, runs)) or 'none'}")
    return dict(ok=not held, runs=runs, held=held, frames=k, summary=summary)


def illus_frames(path, illus):
    """Per illustration scene: one held frame (0.35 s before its exit, all cues played) and one
    mid-entrance frame (5 frames after its in-point). Returns [(il, hold_png, anim_png)]."""
    out = []
    for k, il in enumerate(illus, 1):
        h, a = frames(path, [(f"il{k:02d}_{il.id}_{il.scene}_hold", il.t_out - 0.35),
                             (f"il{k:02d}_{il.id}_{il.scene}_anim", il.t_in + 5 / FPS)], "")
        out.append((il, h, a))
    return out


def contact_sheet(items, dest, cols=3, tw=300):
    """Per scene: held frame + mid-entrance frame side by side (phone-size thumbnails), with scene id, name and time."""
    th = int(tw * H / W)
    lab = 46
    cw = 2 * tw + 8
    rows_n = math.ceil(len(items) / cols)
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * 16, rows_n * (th + lab + 24) + (rows_n + 1) * 16), (226, 232, 240))
    d = ImageDraw.Draw(sheet)
    f = font(FONT_BODY, 22)
    fs = font(FONT_BODY, 18)
    for i, (il, hold, anim) in enumerate(items):
        x, y = 16 + (i % cols) * (cw + 16), 16 + (i // cols) * (th + lab + 24 + 16)
        d.text((x, y + 2), f"{il.id} {il.scene}", font=f, fill=TEXT)
        d.text((x, y + 24), f"{fmt(il.t_in)}–{fmt(il.t_out)}", font=fs, fill=(0x64, 0x74, 0x8B))
        for j, (png, cap) in enumerate(((hold, f"held @{fmt(il.t_out - 0.35)}"), (anim, f"mid-entrance @{fmt(il.t_in + 5 / FPS)}"))):
            sheet.paste(Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS), (x + j * (tw + 8), y + lab))
            d.text((x + j * (tw + 8), y + lab + th + 2), cap, font=fs, fill=(0x64, 0x74, 0x8B))
    sheet.save(dest)
    return dest


# ============================================================================= edit spec
def fmt(t):
    ms = int(round(t * 1000))
    return f"{ms // 60000:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def line_desc(ln):
    s = ln["s"]
    if s in ("slots4", "stairs", "scale6", "icons", "keys"):
        if s == "slots4": return "[graphic: 4 empty numbered slots 1–4]"
        if s == "stairs": return "[graphic: 3-step staircase Basic 1–2 / Intermediate 3–4 / Advanced 5–6, middle step yellow + glow]"
        if s == "scale6": return "[graphic: grade scale 1–6, boxes 3 and 4 yellow]"
        if s == "icons": return "[icons: " + " ".join(ln["items"]) + "]"
        return "[keycap icons: " + " ".join(f"{k}\ufe0f\u20e3" for k in ln["items"]) + "]"
    if s == "fi_block": return "one yellow box: " + " / ".join("<u>**" + plain(l) + "**</u>" if l.startswith("{u:") else f"**{plain(l)}**" for l in ln["t"].split("\n"))
    t = plain(ln["t"])
    if s == "fi_wrong": return f"❌ ~~{t}~~ (yellow box, red strike-through)"
    if s == "fi_right": return f"✅ {t} (yellow box)"
    if s == "fi": return f"**{t}** (yellow box)"
    if s == "mix":
        parts = parse_markup(ln["t"])
        return "".join(f"**{x}**" if st in "yg" else x for st, x in parts).replace("[", "").replace("]", "") + " (bold = yellow highlight; " + ("glow ring on the bracketed part)" if "[" in ln["t"] else "no glow)")
    return t


STYLE_DESC = {
    "h": "Heading font 54px white", "cp": "Heading font 44px white (comment prompt)", "lbl": "Heading font 42px white", "en": "Body font 50px white",
    "q": "Body font 54px white", "fi": "Body font 60px #111827 on #FFD23F box r14",
    "fi_block": "Body font 56px #111827, one #FFD23F box r18, left-aligned, 7 fixed lines (never auto-shrunk)",
    "fi_wrong": "Body 60px #111827 on #FFD23F + ❌ + red #DC2626 strike", "fi_right": "Body 60px #111827 on #FFD23F + ✅",
    "mix": "Body 56px white; Finnish parts #111827 on #FFD23F", "slots4": "outline white 5px", "stairs": "graphic",
    "scale6": "graphic", "icons": "Segoe UI Emoji 96px", "keys": "keycap badges 90px",
}


def write_spec(info, version, export_info=None):
    ep, rows, subs, total, cards = info["ep"], info["rows"], info["subs"], info["total"], info["cards"]
    vid = ep["id"]
    fname = f"{vid}_{ep['series']}_{ep['slug']}_v{version}.mp4"
    L = []
    L.append(f"# Edit Spec — {vid} — {ep['title']}\n")
    L.append("| Field | Value |\n|---|---|")
    L.append(f"| Script version | scripts/{vid}.md ({ep['script_date']}) + QA {ep['qa']} |")
    L.append("| Canvas | 1080×1920, 30fps |")
    L.append(f"| Final duration | {total:.2f} s |")
    L.append(f"| VO source | 02_Production/raw/{vid}_vo.wav — edge-tts: [EN] en-US-AvaMultilingualNeural +0%, [FI] fi-FI-NooraNeural −15%; per-row clips in raw/{vid}_clips/ |")
    L.append("| Music | none (optional, Brand Bible §3) |" if RULES >= 2 else "| Music | none (pilot — no licensed track yet) |")
    L.append(f"| Export | exports/{fname} |")
    L.append(f"| Render engine | 02_Production/tools/yki_engine.py + tools/episodes/yki_{vid[-3:]}.py (shared by all videos) |\n")
    L.append("## Global layers (identical in every video — values from yki_engine.py)")
    L.append("| Layer | Spec |\n|---|---|")
    L.append("| Background | #F7F9FC full frame |")
    pb = info["pill"].bbox
    L.append(f"| Series tag pill | `{ep['tag']}` — x{pb[0]:.0f} y{pb[1]:.0f}, {pb[2] - pb[0]:.0f}×{pb[3] - pb[1]:.0f}px, heading font 40px white on #0B3D91, fully rounded; visible 2.000–5.000 s; slide-in from left 7 frames = 0.233 s (ease-out; the only moment it crosses x60), fade-out 0.2 s |")
    (wx, wy), (ww, wh) = info["wm"]
    L.append(f"| Watermark | yki-logo-mark-720.png scaled to {ww}×{wh}px at x{wx} y{wy} (top-right inside safe zone), 70% opacity; 0 s → start of end card |")
    L.append("| Content cards | panel #0B3D91, 840px wide (x70–910), radius 34, padding 40/30, line gap 14; each group of cards is centred vertically in y365–1230. In-animation: pop (scale 0.86→1.02→1.0 + fade, 0.2 s; max 1.02 → 857 px, x61–919) unless noted; slide-in from the right 0.24 s (crosses x920 for ≤ 0.17 s); recap pulse ±2 % (max 1.02, panel stays inside x60–920); a line added later cross-fades in over 0.15 s (card grows downward); out: fade 0.12 s |")
    L.append("| Finnish highlight | every Finnish word/sentence: text #111827 on #FFD23F rounded box (r14); English meaning on the same card in white below it |")
    L.append("| Subtitles (burned) | body font 60px (Brand Bible v1.1 §5: 58–64px; a line whose box would exceed x60–920 is rewrapped first, never shrunk below 58px — the engine stops with an error instead), centred on x490, bottom edge y1430, max 2 lines. EN: white on #111827 box 80% opacity; FI: #111827 on #FFD23F box. Hard cut in/out. Not burned for the hook row (the word-pop hook text is the hook subtitle) and the CTA row (the end card text is the same words) — both are in the .srt |")
    L.append("| Hook | heading font 88px #111827, centred on x490, vertically centred; word-pop (each word scale 0.86→1.02→1.0, 0.16 s) spread over the hook VO; on screen from 0.000 s |")
    eb = info["end"].bbox
    L.append(f"| CTA end card | yki-logo-horizontal-2000.png 760px wide + `Follow for daily` / `YKI prep 🇫🇮` heading font 76px #111827, centred x490, block y{eb[1]:.0f}–{eb[3]:.0f}; pop-in 0.2 s at CTA VO start, holds to the end; watermark hidden |")
    L.append("| SFX | 00_Brand/assets/sfx/pop.wav (−14 dB), ding.wav (−11 dB), buzz.wav (−13 dB) — same files in every video |")
    L.append("| Audio master | VO + SFX mixed; integrated loudness measured (loudnorm analysis pass) and a single linear gain applied to reach −14 LUFS (limiter only if TP would exceed −1.5 dBTP); AAC 192k 48 kHz stereo |\n")

    # shot list
    L.append("## Shot list (timecodes from the real VO)")
    L.append("| # | In | Out | VO | On-screen text (exact) | Position (x,y) | Style | Animation | Visual / B-roll | SFX | Music |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    card_list = list(cards.values())
    for i, r in enumerate(rows):
        t_in = r["start"] if i else 0.0
        t_out = rows[i + 1]["start"] if i + 1 < len(rows) else total
        vo = f"[{r['lang'].upper()}] {r['text']}"
        if r["repeat"] == 2:
            vo += f" (read ×2: {fmt(r['reads'][0][0])} and {fmt(r['reads'][1][0])}, 0.4 s pause)"
        texts, pos, sty, anim, sfx, vis = [], [], [], [], [], []
        if r["id"] == ep["hook"]["row"]:
            texts.append(" / ".join(ep["hook"]["lines"]))
            hb = info["hook"].bbox
            pos.append(f"centred x490, y{hb[1]:.0f}–{hb[3]:.0f}")
            sty.append("Hook 88px #111827"); anim.append("word-pop"); vis.append("plain background")
        if i == len(rows) - 1:
            texts.append("Follow for daily YKI prep 🇫🇮 (2 lines)")
            pos.append(f"logo + text y{eb[1]:.0f}–{eb[3]:.0f}"); sty.append("End card"); anim.append("pop-in, hold")
            vis.append("End card, horizontal logo")
        for c in card_list:
            for ln in c.lines:
                if t_in - 1e-6 <= ln["_t"] < t_out - 1e-6:
                    when = "" if abs(ln["_t"] - t_in) < 0.06 else f" @{fmt(ln['_t'])}"
                    texts.append(f"[{c.id}] {line_desc(ln)}{when}")
                    sty.append(f"[{c.id}] {STYLE_DESC[ln['s']]}")
                    if ln.get("sfx"): sfx.append(f"{ln['sfx']} @{fmt(ln['_t'])}")
                    if ln.get("items_sfx"):
                        sfx.append(", ".join(f"{ln['items_sfx']} @{fmt(x)}" for x in ln["_ti"]))
                if "_tb" in ln and t_in - 1e-6 <= ln["_tb"] < t_out - 1e-6:
                    texts.append(f"[{c.id}] + green `✔ grade` badge on `{ln['t']}`")
            if t_in - 1e-6 <= c.t_in < t_out - 1e-6:
                pos.append(f"[{c.id}] x{CARD_X}–{CARD_X + CARD_W}, y{c.top:.0f}–{c.top + c.full_h:.0f} (full height)")
                anim.append(f"[{c.id}] in {c.anim}{' + pulse' if c.pulse else ''} @{fmt(c.t_in)}, out fade @{fmt(c.t_out)}")
                if c.spec.get("visual"): vis.append(f"[{c.id}] {c.spec['visual']}")
        if i == 1:
            anim.append("series pill slides in @00:02.000 (out 00:05.000)")
        L.append(f"| {r['id']} | {fmt(t_in)} | {fmt(t_out)} | {vo} | {'<br>'.join(texts) or '(cards above stay)'} | "
                 f"{'<br>'.join(pos) or '—'} | {'<br>'.join(sty) or '—'} | {'<br>'.join(anim) or '—'} | "
                 f"{'<br>'.join(vis) or '—'} | {'<br>'.join(sfx) or '—'} | none |")
    L.append("")
    if info.get("illus"):
        import yki_illus as IL
        L.append("## Illustration style (opt-in layer — `illustrations` in the episode file, scenes in tools/yki_illus.py)")
        L.append("Purpose: one flat, friendly animated illustration per teaching beat that SHOWS the meaning, placed in the "
                 "empty area between the cards and the subtitles. Procedural Pillow vector shapes (2× supersampled) + Segoe UI "
                 "Emoji glyphs as characters; no downloaded or third-party artwork. No new SFX (pop/ding/buzz only, unchanged).\n")
        L.append("| Rule | Value |\n|---|---|")
        L.append("| Use | optional; at most one scene per teaching beat; each scene shows the meaning of its own card — never pure decoration, never something the rule does not cover (no feeling faces under a ✓ / `Minulla on` pattern). Skip the beat when its own card has < 180 px free height next to it (no thumbnails) |")
        L.append("| Placement | reserved box per scene directly next to its own card (below it, or above when the card is at the top; 20–40 px gap), inside the safe zone x60–920 / y250–1440 on every frame (no transition exception for illustrations); never beside another beat's card, never in the top band beside the watermark; never over a card panel, burned subtitle box, hook text, pill, watermark or end card on screen at the same time — checked statically (reserved boxes) and on every frame (drawn alpha bounding boxes) |")
        if RULES >= 2:
            L.append(f"| Top alignment (new from YKI-004) | the highest drawn pixel of the scene (over its whole duration) sits {ILLUS_GAP} px under the drawn bottom edge of its own card, so the held gap is 20–40 px. When the card gets another line, the scene eases down in the {FOLLOW_DUR:.2f} s before that line appears and keeps the same gap |")
        L.append("| Min clearance | " + ep.get("illus_clearance", "**20 px** from drawn illustration pixels to cards, the burned subtitle box, the pill, the watermark and the hook text (held state)") + " |")
        L.append("| Size | " + ep.get("illus_size", "main character/object ≥ 140 px tall where the free height allows (strip scenes: the full strip height minus the 20 px clearances)") + " |")
        L.append(f"| Colours | {IL.PALETTE_DOC}. **Emoji glyphs keep their native colours (faces ≈ #FEC73C). They are never inside a card and are ≥ 20 px from any yellow FI box. No drawn yellow fills.** (consistency log 2026-12-18, QA g2 r4) |")
        L.append(f"| Layer motion | in: {IL.IN_FR} frames ({IL.IN_FR / FPS:.2f} s) cubic ease-in-out — scale 0.90→1.00, fade 0→1, rise 16 px — starting on the cue word (VO word timings); out: {IL.OUT_FR} frames ({IL.OUT_FR / FPS:.2f} s) fade + scale →0.96, ending exactly on the beat change (next card / row). Layer scale never above 1.00 |")
        L.append("| Inside a scene | " + ep.get("illus_motion", "sub-element pops 0.6→1.02→1.00 over 0.25 s on their cue (max 1.02, Brand Bible P9); idle loops while held: float/bob 0.7–1.1 Hz (2–7 px), fast loops (≥ 6 Hz: shiver, rattle) ≤ ±3 px and calmed to ≤ ±1 px during a Finnish key read (I4 shiver 9 Hz ±3 px → ±0.9 px from the ding); sun spin 22°/s, falling snow / drops / Zzz particles (seeded, deterministic), ripple rings 1.35 s. No SFX from illustrations") + " |")
        L.append("| Style / vocabulary | flat drawn shapes (no outline) + Segoe UI Emoji glyphs, max 3 emoji per scene; no text except single symbols (?, Z, ❄). Fixed vocabulary: **mascot** (🥶 face + #0B3D91 coat + orange scarf) = has a sensation / `Minulla on…`; **face in the drawn ice block** = IS the thing / `Minä olen…`; green ✓ / red ✗ badges = correct / wrong only. One drawing per concept across the series (ice = the drawn `ice_block`, never 🧊)" + ep.get("illus_vocab", "") + " |\n")
        L.append("| Scene | Name | In | Out | Box (x0,y0–x1,y1) | Cues | What it shows |")
        L.append("|---|---|---|---|---|---|---|")
        for il in info["illus"]:
            b = il.box
            cues = ", ".join(f"{k} @{fmt(il.t_in + v)}" for k, v in il.cues.items()) or "—"
            L.append(f"| {il.id} | `{il.scene}` | {fmt(il.t_in)} | {fmt(il.t_out)} | {b[0]},{b[1]}–{b[2]},{b[3]} | {cues} | {IL.scene_doc(il.scene)} |")
        L.append("")
    L.append("## Subtitle blocks (same as the .srt)")
    L.append("| # | In | Out | Lang | Text | Burned |")
    L.append("|---|---|---|---|---|---|")
    for k, b in enumerate(subs, 1):
        L.append(f"| {k} | {fmt(b['s'])} | {fmt(b['e'])} | {b['lang'].upper()} | {' / '.join(b['lines'])} | {'yes' if b['burn'] else 'no (see global layers)'} |")
    L.append("")
    L.append("## QA items applied (Editor-owned)")
    for q in ep.get("qa_applied", []):
        L.append(f"- {q}")
    L.append("")
    L.append("## Questions for Planner")
    for q in ep.get("questions", []) or ["None."]:
        L.append(f"- {q}")
    L.append("")
    L.append("## Render notes")
    if export_info:
        L.append(f"- Rendered: yes — `exports/{fname}`")
        L.append(f"- ffprobe: {export_info['probe']}")
        L.append(f"- Loudness measured (ebur128 on the export): {export_info['I']:.1f} LUFS integrated, true peak {export_info['tp']:.1f} dBTP")
        L.append(f"- Review frames: {', '.join('exports/frames/' + p.name for p in export_info['frames'])}")
    L.append(f"- SRT validation: {info['srt_errs'] or 'passed (numbering, HH:MM:SS,mmm, no overlap, 1–3 s, ≤2 lines, ≤32 chars/line)'}")
    L.append(f"- Layout check (static full-state boxes, safe zone x60–920 / y250–1440, no card overlap): {info['problems'] or 'passed'}")
    if info.get("safe"):
        L.append(f"- **Safe-zone check, per frame (engine, exact drawn boxes incl. card panels, every frame at 30 fps):** {info['safe']['summary']}")
    if info.get("illus_check"):
        L.append(f"- **Illustration overlap check, per frame (engine, drawn illustration bbox vs every other drawn element):** {info['illus_check']['summary']}")
    if export_info and export_info.get("illus_frames"):
        L.append(f"- Illustration frames (held + mid-entrance per scene, Read and reviewed): exports/frames/{export_info['illus_frames'][0][1].name} … "
                 f"(pattern `<export>_ilNN_<id>_<scene>_hold/_anim.png`); contact sheet: exports/frames/{export_info['contact'].name}")
    if export_info and export_info.get("scan"):
        L.append(f"- **Safe-zone check, pixel scan of the export (10 fps, any non-background pixel outside x60–920 / y250–1440):** {export_info['scan']['summary']}")
    sizes = sorted({b.get('size', SUB_SIZE) for b in subs if b['burn']})
    L.append(f"- Burned subtitle sizes used: {', '.join(f'{z}px' for z in sizes)} (allowed 58–64px; none shrunk); widest box {max(render_sub(b).width for b in subs if b['burn'])}px of 860px")
    hk = next(r for r in rows if r['id'] == ep['hook']['row'])
    rc = next((r for r in rows if r['id'].startswith('R')), None)
    if rc:
        L.append(f"- Teaching body for time promises (end of hook VO → start of recap VO): {fmt(hk['end'])} → {fmt(rc['start'])} = {rc['start'] - hk['end']:.1f} s")
    if RULES >= 2:
        L.append(f"- Fonts: Montserrat ExtraBold (hook, pill, card headings, comment prompt, end card) + Inter Display Bold (subtitles, card text, Finnish boxes), files in 00_Brand/assets/fonts/. Emoji without a glyph in these fonts fall back to Segoe UI Emoji; 🇫🇮 and keycaps are drawn. Card teaching lines auto-fit down to {FIT_MIN} px at the lowest; below that the engine stops with an error.")
    else: L.append("- **Fonts: brand fonts** (Brand Bible §Font) — heading font = Montserrat ExtraBold (hook, series pill, card headings/labels, comment prompt, end card), body font = Inter Bold (subtitles, card text, Finnish boxes). Files `00_Brand/assets/fonts/Montserrat-ExtraBold.ttf` / `Inter-Bold.ttf` (OFL, official Google Fonts repo), loaded by path from the project (constants FONT_DIR / FONT_HEAD / FONT_BODY in yki_engine.py; not installed system-wide). Pilot-font exception (Arial Black / Segoe UI Bold, consistency log 2026-12-16) **closed** with this render.")
    if RULES < 2: L.append("- **Glyph fallback:** Montserrat/Inter cover every text character used (ä ö å é – — · → − ≈ ≤ …). Characters missing in both (✅ ❌ ✔ ✍ ✏ ⏱ and all pictographic emoji) fall back per run to Segoe UI Emoji (colour) via each font's cmap — no tofu. The flag 🇫🇮 and keycaps 1️⃣2️⃣3️⃣ have no Windows glyph and are drawn as graphics (Finnish flag; rounded keycap with digit in the heading font). Emoji kept unchanged in the .srt/captions.")
    L.append("- No music. SFX: pop and ding only." if RULES >= 2 else "- No music in the pilot (no licensed track chosen). SFX synthesized with ffmpeg (tools/make_sfx.py).")
    L.append("- Dead-air tightening: silences longer than 0.35 s inside one TTS clip (e.g. between two sentences of a row) are shortened to 0.35 s; speech itself is not time-stretched.\n- Gaps: 0.10 s lead-in, 0.25 s between rows, 0.40 s around and between the two reads of a key Finnish word; a gap is extended only where a subtitle block would otherwise be shorter than 1.0 s.")
    L.append("- True-peak control: edge-tts speech is very peaky (PLR ≈ 17 dB); reaching −14 LUFS with TP ≤ −1.5 dBTP uses ~3–4 dB of fast peak limiting (alimiter) before the gain (Brand Bible §3 allows ~3–4 dB).\n- **Human listening check (phone speaker + headphones): NOT DONE YET** — required before `SCHEDULED` (Brand Bible v1.1 §3); record the result here.")
    L.append("- Bitrate: CBR 12 Mbps (Brand Bible ~12–16 Mbps).")
    for n in ep.get("render_notes", []):
        L.append(f"- {n}")
    L.append("")
    L.append("## Revision log")
    L.append("| Date | Round | QA items fixed | Change |\n|---|---|---|---|")
    for rl in ep.get("revision_log", []):
        L.append(rl)
    path = SPECS / f"{vid}.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path


# ============================================================================= main
def main():
    global RAW, SUBS, SPECS, EXPORTS
    ap = argparse.ArgumentParser()
    ap.add_argument("vid", nargs="?")
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--validate-srt")
    ap.add_argument("--respec", action="store_true", help="rewrite the edit spec for an existing export (no render)")
    ap.add_argument("--check", action="store_true", help="compose every frame + per-frame safe-zone check, no encode/spec")
    ap.add_argument("--scan", help="pixel safe-zone scan of an existing export (10 fps)")
    ap.add_argument("--preview", help="comma-separated times (s): save composed frames as PNG (no encode)")
    ap.add_argument("--preview-dir", default=str(EXPORTS / "frames"))
    ap.add_argument("--out-root", help="trial render: write raw/ subtitles/ edit-specs/ exports/ under this folder instead of 02_Production")
    a = ap.parse_args()
    if a.out_root:
        RAW, SUBS, SPECS, EXPORTS = (pathlib.Path(a.out_root) / d for d in ("raw", "subtitles", "edit-specs", "exports"))
        for d in (RAW, SUBS, SPECS, EXPORTS): d.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    if a.validate_srt:
        n, errs = validate_srt(a.validate_srt)
        print(n, "blocks;", errs or "OK"); return
    if a.scan:
        r = scan_export(a.scan)
        print(r["summary"]); sys.exit(0 if r["ok"] else 1)
    if a.preview:
        pathlib.Path(a.preview_dir).mkdir(parents=True, exist_ok=True)
        pv = {int(round(float(x) * FPS)): str(pathlib.Path(a.preview_dir) / f"preview_{a.vid}_{float(x):06.2f}s.png")
              for x in a.preview.split(",")}
        info = build(a.vid, a.version, check=True, preview=pv)
        print("  preview frames:", ", ".join(pv.values()))
        sys.exit(0 if info["safe"]["ok"] and not info["problems"] else 1)
    if a.check:
        info = build(a.vid, a.version, check=True)
        sys.exit(0 if info["safe"]["ok"] and not info["problems"] else 1)
    info = build(a.vid, a.version, dry=a.dry or a.respec)
    ex = None
    if a.respec:
        ep = info["ep"]
        info["export"] = EXPORTS / f"{a.vid}_{ep['series']}_{ep['slug']}_v{a.version}.mp4"
    if not a.dry:
        out = info["export"]
        pr = probe(out)
        I, tp = loudness(out)
        v = next(s for s in pr["streams"] if s["codec_name"] == "h264")
        au = next(s for s in pr["streams"] if s["codec_name"] == "aac")
        dur = float(pr["format"]["duration"])
        ptxt = (f"{v['width']}×{v['height']}, {v['r_frame_rate']} fps, h264 + aac {au['sample_rate']} Hz "
                f"{au['channels']}ch, duration {dur:.3f} s, {int(pr['format']['bit_rate']) / 1e6:.1f} Mbps")
        rows = info["rows"]
        mid_card = sorted(info["cards"].values(), key=lambda c: c.t_in)
        midc = mid_card[len(mid_card) // 2]
        fr = [EXPORTS / "frames" / f"{out.stem}_{n}.png" for n in ("1_hook", "2_mid", "3_end")] if a.respec else frames(out, [("1_hook", 1.0), ("2_mid", (midc.t_in + midc.t_out) / 2 + 0.3),
                          ("3_end", info["total"] - 0.3)], "")
        scan = scan_export(out)
        print("  pixel safe-zone scan:", scan["summary"])
        ex = dict(probe=ptxt, I=I, tp=tp, frames=fr, scan=scan)
        if info.get("illus"):
            ilf = illus_frames(out, info["illus"])
            ex["illus_frames"] = ilf
            ex["contact"] = contact_sheet(ilf, EXPORTS / "frames" / f"{out.stem}_illus_contact-sheet.png")
            print("  contact sheet:", ex["contact"])
        print("  export:", out.name, ptxt, f"I={I} LUFS TP={tp} dBTP")
        assert v["width"] == 1080 and v["height"] == 1920 and v["r_frame_rate"] == "30/1" and 25 <= dur <= 60
    spec = write_spec(info, a.version, ex)
    print("  spec:", spec)


if __name__ == "__main__":
    main()
