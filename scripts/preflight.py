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
SKILL_DIR = Path(__file__).resolve().parent.parent
# Dedicated env for this skill first; the lesson project's `alphapi` is only a legacy fallback.
ENV_CANDIDATES = (
    Path("/opt/anaconda3/envs/alphapi-stem/bin/python"),
    Path.home() / "miniconda3/envs/alphapi-stem/bin/python",
    Path.home() / "anaconda3/envs/alphapi-stem/bin/python",
    Path.home() / "miniforge3/envs/alphapi-stem/bin/python",
    SKILL_DIR / ".venv-alphapi-stem/bin/python",
    Path.cwd() / ".venv-alphapi-stem/bin/python",
    Path("/opt/anaconda3/envs/alphapi/bin/python"),
)
BACKUP_PREFIX = "zero_backup_"


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except Exception as exc:  # noqa: BLE001 - diagnostic script
        return None


def find_env_python():
    """Return (python path, esptool version) for the first dedicated env with esptool."""
    for candidate in ENV_CANDIDATES:
        if not candidate.exists():
            continue
        result = run([str(candidate), "-m", "esptool", "version"])
        if result and result.returncode == 0:
            return candidate, result.stdout.strip().splitlines()[0]
    return None, None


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

    env_python, version = find_env_python()
    if env_python:
        print(f"esptool: OK ({version}) in {env_python}")
        if "alphapi-stem" in str(env_python):
            print("  activate with: conda activate alphapi-stem  # or: source .venv-alphapi-stem/bin/activate")
        else:
            print("  NOTE: legacy alphapi env found; create a dedicated alphapi-stem per SKILL.md Step 2")
    else:
        print("esptool: NOT AVAILABLE in a dedicated env -> see SKILL.md Step 2.")
        print("  no Python: install Miniconda, then conda create -n alphapi-stem python=3.11 -y")
        print("  Python + conda: create a NEW alphapi-stem env (never base / system / lesson alphapi)")
        print("  Python, no conda: python3 -m venv .venv-alphapi-stem; then pip install esptool")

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
    print("physical USB power cycle); esptool ONLY in a dedicated env (never base or system")
    print("Python); never move the computer's Wi-Fi onto the board AP; portal/Chrome clicks")
    print("and holding key C are user actions, not agent actions.")
    print("Resuming an interrupted run? Run: scripts/status.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
