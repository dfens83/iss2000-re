#!/usr/bin/env python3
"""Report which project dependencies are installed (see docs/setup.md).

Usage:
    python3 tools/check_env.py

Checks commands on PATH, the git commit guard and the ROM location.
Exit status is 1 if a required item is missing, 0 otherwise.
Optional items only print a hint.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (label, command, phase, required)
COMMANDS = [
    ("git", "git", "all", True),
    ("Node.js (PJ64 script tests)", "node", "1", False),
    ("jpegtran (lossless scans)", "jpegtran", "1", False),
    ("MIPS assembler", "mips-linux-gnu-as", "2", False),
    ("MIPS objdump", "mips-linux-gnu-objdump", "2", False),
    ("gcc", "gcc", "2", False),
    ("make", "make", "2", False),
    ("flips (BPS patches)", "flips", "2", False),
]


# Commands that do not accept --version.
VERSION_FLAG = {"jpegtran": "-version"}


def version(cmd):
    """Return the first line of the version output, or '' if it fails."""
    flag = VERSION_FLAG.get(cmd, "--version")
    try:
        out = subprocess.run([cmd, flag], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    text = (out.stdout or out.stderr).strip()
    return text.splitlines()[0][:60] if text else ""


def main():
    missing_required = False
    print(f"{'item':34} {'phase':6} status")

    ok = sys.version_info >= (3, 8)
    print(f"{'Python >= 3.8':34} {'all':6} "
          f"{'ok' if ok else 'MISSING'} ({sys.version.split()[0]})")
    missing_required |= not ok

    for label, cmd, phase, required in COMMANDS:
        path = shutil.which(cmd)
        if path:
            status = f"ok ({version(cmd) or path})"
        elif required:
            status = "MISSING (required)"
            missing_required = True
        else:
            status = "not installed (optional)"
        print(f"{label:34} {phase:6} {status}")

    hooks = subprocess.run(["git", "-C", ROOT, "config", "core.hooksPath"],
                           capture_output=True, text=True).stdout.strip()
    if hooks == ".githooks":
        print(f"{'commit guard (core.hooksPath)':34} {'all':6} ok")
    else:
        print(f"{'commit guard (core.hooksPath)':34} {'all':6} "
              "MISSING: run  git config core.hooksPath .githooks")
        missing_required = True

    rom = os.path.join(ROOT, "rom", "baserom.z64")
    if os.path.isfile(rom):
        print(f"{'rom/baserom.z64':34} {'all':6} ok")
    else:
        print(f"{'rom/baserom.z64':34} {'all':6} not found: dump your "
              "cartridge, then  python3 tools/rom_info.py rom/YOUR_FILE "
              "--convert rom/baserom.z64")

    print("\nDetails and install commands: docs/setup.md")
    return 1 if missing_required else 0


if __name__ == "__main__":
    sys.exit(main())
