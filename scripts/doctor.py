"""Offline checks only. Never execute client binaries."""
import os
import shutil
import sys
from pathlib import Path

import dispatch as d


def main():
    print("Dagua Agent Team | offline checks")
    core = sys.platform == "win32" and sys.version_info >= (3, 10)
    print("Runtime:", sys.platform, sys.version.split()[0], "OK" if core else "UNSUPPORTED")
    if not core:
        return 1
    try:
        cfg = d.settings()
    except d.Stop:
        print("INVALID settings.local.json | see settings.example.json")
        return 2
    path = cfg.get("agy_exe") or Path(os.environ["LOCALAPPDATA"]) / "agy/bin/agy.exe"
    found = Path(path).is_file() or (not cfg.get("agy_exe") and shutil.which("agy.exe"))
    print("Antigravity:", "FOUND" if found else "MISSING agy.exe")
    try:
        d.check_dsh()
    except (d.Stop, OSError, KeyError, ValueError):
        print("DSH: MISSING or unsupported launcher")
    else:
        print("DSH: FOUND")
    try:
        d.route()
    except d.Stop:
        print("DSH route: NOT SET | see README.md")
    else:
        print("DSH route: SET (not verified)")
    for name in ("ffmpeg", "ffprobe"):
        print(name, "FOUND" if shutil.which(name) else "MISSING (video only)")
    print("No login or service check. Only your selected assistant is required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
