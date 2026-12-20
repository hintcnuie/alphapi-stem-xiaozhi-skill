#!/usr/bin/env python3
"""Read-only preflight check for the Alpha Pi Zero / STEM Xiaozhi flashing workflow.

Never writes to the board. Prints detected ports, environment state, local flasher page,
and any existing backup files, plus the exact commands to run next.
"""

import glob
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

FLASHER = Path("/Users/Think/Documents-Local/dev/AlphaPi-STEM-XIAOZHI/AlphaPi_Xiaozhi_Flasher_V2.4.16.html")
ENV_PYTHON = Path("/opt/anaconda3/envs/alphapi/bin/python")
BACKUP_PREFIX = "zero_backup_"


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except Exception as exc:  # noqa: BLE001 - diagnostic script
        return None


def main():
    print("== Alpha Pi Zero / STEM Xiaozhi flash preflight (read-only) ==")

    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    zero = [p for p in ports if "AlphaPi2" in p]
    ones = [p for p in ports if "AlphaPi_ONES2" in p]
    print(f"USB serial ports: {ports or 'NONE'}")
    if ones:
        print("STOP: AlphaPi_ONES2 detected -> One S board. This skill is Zero/STEM only.")
    if zero:
        print(f"Zero/STEM port candidate: {zero[0]}")
    elif not ones:
        print("No Zero port: verify a USB Type-C DATA cable (charging-only cables give no port).")

    if ENV_PYTHON.exists():
        result = run([str(ENV_PYTHON), "-m", "esptool", "version"])
        if result and result.returncode == 0:
            print(f"esptool: OK ({result.stdout.strip().splitlines()[0]})")
        else:
            print("esptool: NOT AVAILABLE in alphapi env -> prepare env from project README.")
    else:
        print(f"alphapi env not found at {ENV_PYTHON}; activate conda env before esptool.")

    if FLASHER.exists():
        size = FLASHER.stat().st_size
        print(f"Local flasher: {FLASHER} ({size} bytes)")
        if size < 8_000_000:
            print("WARNING: flasher looks truncated; re-download V2.4.16 HTML.")
    else:
        print(f"Local flasher MISSING: {FLASHER}")
        print("Download from https://github.com/shj4588/AlphaPi-STEM-XIAOZHI (tag 2.4.16).")

    repo = None
    for candidate in (
        Path("/Users/Think/Documents-Local/dev/alpha-pi-one-s-port-report"),
        Path("/Users/Think/本地文档/dev/alpha-pi-one-s-port-report"),
    ):
        if candidate.is_dir():
            repo = candidate
            break
    if repo is None:
        repo = Path.cwd()
        print("WARNING: lesson repository not found; falling back to current directory.")
    print(f"Working directory for backup/restore: {repo}")

    backups = sorted(repo.glob(BACKUP_PREFIX + "*.bin"))
    print(f"Existing backups: {[p.name for p in backups] or 'NONE'}")
    for path in backups:
        print(f"  {path.name}: {path.stat().st_size} bytes"
              f"{' (OK, 4MB)' if path.stat().st_size == 4194304 else ' (WRONG SIZE)'}")

    today = date.today().strftime("%Y%m%d")
    target = f"{BACKUP_PREFIX}{today}.bin"
    print(f"\nSuggested backup filename (check overwrite first): {target}")
    print(f"  cd {repo}")
    print(f"  ls -l {target}")
    print("  python -m esptool --port <PORT> --chip esp32c3 read-flash 0x0 0x400000 " + target)
    chrome = Path("/Applications/Google Chrome.app").exists()
    edge = Path("/Applications/Microsoft Edge.app").exists()
    print(f"Web Serial browser: {'Chrome' if chrome else ('Edge' if edge else 'MISSING -> install Chrome or Edge')}")

    print("\nOpen the flasher with Chrome/Edge (file://), select <PORT>, baud 115200,")
    print("choose '分文件烧录（推荐）', then click 开始烧录 only after backup and confirmation.")
    print("\nHARD RULES: esptool at 115200 ONLY (never --baud, it hangs the chip until a")
    print("physical USB power cycle); never move the computer's Wi-Fi onto the board AP;")
    print("portal/Chrome clicks and holding key C are user actions, not agent actions.")
    print("Resuming an interrupted run? Run: scripts/status.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
