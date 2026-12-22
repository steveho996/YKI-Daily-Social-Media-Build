"""Synthesize the 3 brand SFX (pop / ding / buzz) once, with ffmpeg, into 00_Brand/assets/sfx/.

Every video reuses these exact files (Brand Bible §6: only pop, ding, buzz).
Run:  py make_sfx.py            (skips files that already exist)
      py make_sfx.py --force    (rebuild)
"""
import subprocess, sys, pathlib
from yki_ffmpeg import tool

FFMPEG = tool("ffmpeg")
OUT = pathlib.Path(__file__).resolve().parents[2] / "00_Brand" / "assets" / "sfx"

SFX = {
    # 80 ms downward chirp with fast decay -> soft "pop"
    "pop": ("0.9*sin(2*PI*t*(1100-5000*t))*exp(-45*t)", 0.08),
    # 1 kHz + 2 kHz bell, ~300 ms decay -> "ding"
    "ding": ("(0.55*sin(2*PI*1000*t)*exp(-9*t)+0.35*sin(2*PI*2000*t)*exp(-13*t))*(1-exp(-400*t))", 0.40),
    # 150 Hz square, 250 ms, low-passed -> "buzz"
    "buzz": ("0.5*(2*gt(mod(t*150,1),0.5)-1)*(1-exp(-300*t))*(1-exp(-(0.25-t)*120))", 0.25),
}


def main(force=False):
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (expr, dur) in SFX.items():
        path = OUT / f"{name}.wav"
        if path.exists() and not force:
            print("exists", path)
            continue
        af = "lowpass=f=2500" if name == "buzz" else "anull"
        cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
               "-i", f"aevalsrc='{expr}':s=48000:d={dur}", "-af", af,
               "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(path)]
        subprocess.run(cmd, check=True)
        print("wrote", path)


if __name__ == "__main__":
    main("--force" in sys.argv)
