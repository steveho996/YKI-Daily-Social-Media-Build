"""Find ffmpeg/ffprobe: env YKI_FFMPEG_DIR, then PATH, then the winget install folder of the current user."""
import os, pathlib, shutil


def tool(name):
    d = os.environ.get("YKI_FFMPEG_DIR")
    for f in (f"{name}.exe", name):
        if d and (pathlib.Path(d) / f).is_file():
            return str(pathlib.Path(d) / f)
    base = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    hits = sorted(base.glob(f"Gyan.FFmpeg*/ffmpeg-*/bin/{name}.exe")) if base.is_dir() else []
    p = shutil.which(name) or (str(hits[-1]) if hits else None)
    if not p:
        raise SystemExit(f"{name} not found: install ffmpeg or set YKI_FFMPEG_DIR")
    return p
