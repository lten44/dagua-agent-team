"""Offline checks only. Never execute client binaries."""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import dispatch as d


def initialize(raw):
    cfg=d.validate_settings(json.loads(raw,object_pairs_hook=d.unique_jobs))
    with d.CONFIG.open("x",encoding="utf8") as f:
        json.dump(cfg,f,ensure_ascii=False,indent=2)
        f.write("\n")


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--init",action="store_true",help="Create settings.local.json once from selected UTF-8 JSON on stdin")
    parser.add_argument("--native",choices=("available","unavailable","unknown"),default="unknown",
                        help="Current host's reported capability. Python cannot inspect live chat tools.")
    args=parser.parse_args()
    print("Dagua Agent Team | offline checks")
    core = os.name in ("nt","posix") and sys.version_info >= (3, 10)
    print("Runtime:", sys.platform, sys.version.split()[0], "OK" if core else "UNSUPPORTED")
    if not core:
        return 1
    if args.init:
        try:
            initialize(sys.stdin.buffer.read().decode("utf-8-sig"))
        except FileExistsError:
            print("EXISTS | existing settings unchanged")
            return 2
        except (OSError,ValueError):
            print("INIT FAILED | check permissions and settings format")
            return 2
        print("CREATED settings.local.json")
    print("Native delegation:",args.native,"(host report only, independent of external clients)")
    print("Optional external workers below. Native delegation needs none of them.")
    try:
        cfg = d.settings()
    except d.Stop:
        print("INVALID settings.local.json | see settings.example.json")
        return 2
    if not d.WINDOWS:
        print("POSIX preview | generic ACP text only; built-in clients and video require Windows")
        for name in cfg.get("acp_agents",{}):
            try:
                d.prepare_agent(name,False)
            except d.Stop as exc:
                print("ACP",name,str(exc))
            else:
                print("ACP",name,"FOUND | unverified")
        return 0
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
    print("Claude Code:", "FOUND" if d.claude_path(cfg).is_file() else "MISSING",
          "| model", "SET" if cfg.get("claude_model") else "NOT SET")
    for name,spec in cfg.get("acp_agents",{}).items():
        print("ACP",name,"FOUND" if Path(spec["exe"]).is_file() else "MISSING","| unverified")
    for name in ("gemini","opencode","ollama"):
        if shutil.which(name):
            print(name,"DETECTED ONLY | no built-in adapter")
    for name in ("ffmpeg", "ffprobe"):
        print(name, "FOUND" if shutil.which(name) else "MISSING (video only)")
    print("Local files only. No login, model or service check.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
