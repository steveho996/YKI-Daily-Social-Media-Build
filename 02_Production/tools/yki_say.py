"""Finnish pronunciation of "YKI" ([yki], one word, never the letters Y-K-I) in Ava's English lines.

Ava reads "Yki" inside an English sentence as "eeki": the k-i part is right, the first vowel is [i] instead of the
Finnish [y]. This module replaces only that vowel with Ava's own [y], recorded from a Finnish sentence
(00_Brand/voice/ava-fi_yki_*.mp3), re-pitched (PSOLA, formants kept) to the pitch, length and level of the original.
On-screen text and subtitles keep "YKI".
"""
import json, pathlib, re
import numpy as np

VOICE = pathlib.Path(__file__).resolve().parents[2] / "00_Brand" / "voice"
RX = re.compile(r"\bYKI\b")


def spoken(text):
    """Text sent to TTS (English rows)."""
    return RX.sub("Yki", text)


def _db(a, sr, t, w=0.005):
    i0, i1 = max(0, int((t - w) * sr)), max(1, int((t + w) * sr))
    return 20 * np.log10(np.sqrt(np.mean(a[i0:i1] ** 2)) + 1e-6) if i1 <= len(a) else -120.0


def find_vowel(a, sr, ws):
    """(start, end) of the first vowel of yki: the voiced run that ends at the k closure. ws = word start (s)."""
    t = np.arange(max(0.0, ws - 0.03), ws + 0.32, 0.0025)
    db = np.array([_db(a, sr, x) for x in t])
    late = np.where((t > ws + 0.06) & (t < ws + 0.21))[0]
    pk = late[db[late].argmax()]
    thr = db[pk] - 16
    i = pk
    while i > 0 and db[i] > thr: i -= 1
    j = pk
    while j < len(t) - 1 and db[j] > thr: j += 1
    if not (0.04 <= t[j] - t[i] <= 0.18) or db[max(0, i - 8):i + 1].min() > db[pk] - 15:
        raise ValueError(f"YKI vowel not isolated at {ws:.3f}s: {t[i]:.3f}-{t[j]:.3f}")
    return t[i], t[j]


def f0_at(a, sr, t, lo=130, hi=380):
    n = int(0.016 * sr)
    c = int(t * sr)
    s = a[max(0, c - n):c + n]
    s = s - s.mean()
    r = np.correlate(s, s, "full")[len(s) - 1:]
    r = r / (len(s) - np.arange(len(s)))
    k0, k1 = int(sr / hi), int(sr / lo)
    return sr / (k0 + int(np.argmax(r[k0:k1])))


def contour(a, sr, s, e):
    ts = np.linspace(s + 0.018, max(s + 0.02, e - 0.018), 7)
    f = np.array([f0_at(a, sr, x) for x in ts])
    m = np.median(f)
    f = np.where(abs(f / m - 1) > 0.2, m, f)                     # drop octave errors
    p = np.polyfit(ts, f, 1)
    return lambda x: float(np.clip(np.polyval(p, x), m * 0.88, m * 1.12)), m


def epochs(a, sr, s, e, f):
    """Pitch marks: waveform peaks of the low-passed vowel, one per period."""
    from scipy.signal import butter, sosfiltfilt
    lp = sosfiltfilt(butter(2, 600, fs=sr, output="sos"), a)
    mid = (s + e) / 2
    P = 1 / f(mid)
    seg = lp[int((mid - P / 2) * sr):int((mid + P / 2) * sr)]
    m0 = int((mid - P / 2) * sr) + int(seg.argmax())
    out = [m0]
    for d in (1, -1):
        m = m0
        while True:
            P = sr / f(m / sr)
            c = m + d * P
            if not (s * sr <= c <= e * sr): break
            i0 = int(c - 0.2 * P)
            m = i0 + int(lp[i0:int(c + 0.2 * P)].argmax())
            out.append(m)
    return np.array(sorted(out))


_src = {}


def sources(decode, sr):
    if not _src:
        for k in ("low", "high"):
            a = decode(VOICE / f"ava-fi_yki_{k}.mp3")
            w = next(w for w in json.loads((VOICE / f"ava-fi_yki_{k}.json").read_text("utf-8")) if w[0] == "yki")
            s, e = find_vowel(a, sr, w[1])
            f, m = contour(a, sr, s, e)
            _src[k] = dict(a=a, s=s, e=e, m=m, ep=epochs(a, sr, s, e, f))
    return _src


def patch(a, sr, starts, decode):
    """Replace the first vowel of every "Yki" (word starts in s) in clip a. Returns (audio, info)."""
    a, info = a.copy(), []
    for ws in starts:
        s, e = find_vowel(a, sr, ws)
        f, m = contour(a, sr, s, e)
        src = min(sources(decode, sr).values(), key=lambda q: abs(np.log(q["m"] / m)))
        i0, i1 = int(s * sr), int(e * sr)
        buf = np.zeros(i1 - i0 + sr // 10, dtype=np.float64)
        off = sr // 20
        t = s
        while t < e:
            P = sr / f(t)
            u = src["s"] + (t - s) / (e - s) * (src["e"] - src["s"])
            c = int(src["ep"][np.abs(src["ep"] - u * sr).argmin()])
            h = int(sr / src["m"])
            h = min(h, int(P * 1.15))
            g = src["a"][c - h:c + h] * np.hanning(2 * h)
            p = int(t * sr) - i0 + off
            q0 = max(0, p - h)
            g = g[q0 - (p - h):]
            q1 = min(len(buf), q0 + len(g))
            buf[q0:q1] += g[:q1 - q0]
            t += P / sr
        new = buf[off:off + i1 - i0]
        old = a[i0:i1]
        new *= np.sqrt(np.mean(old ** 2) / (np.mean(new ** 2) + 1e-12))
        n = min(int(0.010 * sr), len(new) // 4)
        r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
        new[:n] = new[:n] * r + old[:n] * (1 - r)
        new[-n:] = new[-n:] * r[::-1] + old[-n:] * (1 - r[::-1])
        a[i0:i1] = new.astype(np.float32)
        info.append(dict(s=round(s, 3), e=round(e, 3), f0=round(m), src_f0=round(src["m"])))
    return a, info
