#!/usr/bin/env python3
"""Read-only state/resume check for the Alpha Pi Zero / STEM Xiaozhi workflow.

Answers "which step is an interrupted run at, and what should I do next?".
It never writes to the board, never sends `F`, never changes the computer's Wi-Fi,
and by default never resets the chip (no esptool read-flash). Use --flash only if
you explicitly accept the reset caused by esptool.

    python3 scripts/status.py [--sta-ip 192.168.50.42] [--flash]

Run with the dedicated env python to enable the serial probe:
    conda activate alphapi-stem && python scripts/status.py
    # or: source .venv-alphapi-stem/bin/activate && python scripts/status.py
"""

import argparse
import glob
import re
import subprocess
import sys
import urllib.request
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
PORT = "/dev/cu.usbmodemAlphaPi2"
REPOS = (
    Path("/Users/Think/Documents-Local/dev/alpha-pi-one-s-port-report"),
    Path("/Users/Think/本地文档/dev/alpha-pi-one-s-port-report"),
)


def run(cmd, timeout=15):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except Exception:
        return None


def find_env_python():
    """Return (python path, esptool version) for the first dedicated env with esptool."""
    for candidate in ENV_CANDIDATES:
        if not candidate.exists():
            continue
        result = run([str(candidate), "-m", "esptool", "version"], timeout=20)
        if result and result.returncode == 0:
            return candidate, result.stdout.strip().splitlines()[0]
    return None, None


def serial_probe():
    """Send the read-only `i` command and return its text (no reset, no writes)."""
    try:
        import serial  # noqa: F401 - optional, provided by the dedicated env
    except ImportError:
        return None, "serial module unavailable (run with the alphapi-stem env / venv python)"
    try:
        s = serial.Serial(PORT, 115200, timeout=0.3)
        s.reset_input_buffer()
        s.write(b"i")
        s.flush()
        buf = b""
        end = __import__("time").time() + 2.5
        while __import__("time").time() < end:
            chunk = s.read(4096)
            if chunk:
                buf += chunk
        s.close()
        return buf.decode("utf-8", "replace"), None
    except Exception as exc:
        return None, f"serial probe failed: {exc}"


def guess_sta_ip():
    r = run(["arp", "-a"])
    if not r:
        return None
    for line in r.stdout.splitlines():
        if re.search(r"esp32|alphapi|64:e8:33", line, re.I):
            m = re.search(r"\((\d+\.\d+\.\d+\.\d+)\)", line)
            if m:
                return m.group(1)
    return None


def portal_state(ip):
    try:
        with urllib.request.urlopen(f"http://{ip}/", timeout=6) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as exc:
        if "502" in str(exc) or "Bad Gateway" in str(exc):
            return None, "HTTP 502 — config mode closed (normal after official-mode boot); long-press A 2s to reopen"
        return None, f"unreachable ({exc})"
    mode = re.search(r"当前模式: <b[^>]*>([^<]*)", html)
    status = re.search(r"状态: <b[^>]*>([^<]*)", html)
    code = re.search(r"激活码: <code>(\d+)", html)
    return {
        "mode": mode.group(1) if mode else "?",
        "status": status.group(1) if status else "?",
        "code": code.group(1) if code else None,
    }, None


def flash_signature():
    """Optional: read the first 64 KB and classify the partition table."""
    env_python, _ = find_env_python()
    if env_python is None:
        return None, "no dedicated env with esptool (see SKILL.md Step 2)"
    r = run([
        str(env_python), "-m", "esptool", "--port", PORT, "--chip", "esp32c3",
        "read-flash", "0x0", "0x10000", "/tmp/alphapi_status_head.bin",
    ], timeout=90)
    if not r or r.returncode != 0:
        return None, "esptool read failed (board busy / wrong port?)"
    try:
        part = Path("/tmp/alphapi_status_head.bin").read_bytes()[0x8000:0x8200]
    except Exception as exc:
        return None, str(exc)
    if b"factory" in part and b"vfs" in part:
        return "micropython", None
    if b"app0" in part and b"otadata" in part:
        return "xiaozhi", None
    return "unknown", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sta-ip", help="device IP on the router Wi-Fi (auto-detected via arp if omitted)")
    ap.add_argument("--flash", action="store_true", help="also read flash (RESETS the board via esptool)")
    args = ap.parse_args()

    print("== Alpha Pi Zero / STEM Xiaozhi — status / resume (read-only) ==")
    stage, notes = None, []

    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    ones = [p for p in ports if "AlphaPi_ONES2" in p]
    zero = [p for p in ports if "AlphaPi2" in p]
    print(f"Ports: {ports or 'NONE'}")
    if ones:
        print("  STOP: One S detected — this skill is Zero/STEM only.")
        return 2
    if not zero:
        print("  No Zero port → Step 1: verify the USB-C DATA cable.")
        return 0
    print(f"  Zero/STEM candidate: {zero[0]}")

    env_python, version = find_env_python()
    if env_python:
        print(f"esptool: OK ({version}) in {env_python} (115200 ONLY, never --baud)")
    else:
        print("esptool: NOT AVAILABLE in a dedicated env -> see SKILL.md Step 2")
        notes.append("no Python: install Miniconda -> conda create -n alphapi-stem python=3.11 -y; "
                     "Python + conda: create NEW alphapi-stem; Python without conda: venv .venv-alphapi-stem")

    print(f"Flasher page: {'OK ' + str(FLASHER.stat().st_size) + ' bytes' if FLASHER.exists() else 'MISSING'}")

    repo = next((p for p in REPOS if p.is_dir()), None)
    backups = sorted(repo.glob(BACKUP_PREFIX + "*.bin")) if repo else []
    good = [p for p in backups if p.stat().st_size == 4194304]
    print(f"Backups: {[p.name for p in backups] or 'NONE'}"
          f"{' (4MB OK: ' + good[-1].name + ')' if good else ''}")
    if not good:
        stage = "Step 3"
        print(f"  → create backup: cd {repo or Path.cwd()} && "
              f"python -m esptool --port {PORT} --chip esp32c3 "
              f"read-flash 0x0 0x400000 {BACKUP_PREFIX}{date.today().strftime('%Y%m%d')}.bin")

    txt, err = serial_probe()
    if txt:
        print("Serial `i`:")
        for line in txt.strip().splitlines():
            print("  " + line)
        official = "wss://api.tenclass.net" in txt
        token = "token: 已设置" in txt
        ready = "ready=1" in txt
        local = "ws://:8000" in txt or "(本地服务器)" in txt
        if official and token and ready:
            stage = "Step 9 (ready)"
        elif local:
            stage = "Step 8.7 (console bound, board still local)"
            notes.append("send `a` over serial to force the OTA recheck, then `r`; "
                         "never send `F`")
    else:
        print(f"Serial `i`: {err or 'silent'} → use offline forensics / STA-side portal")
        notes.append("silent serial is common while the app runs; if bound earlier, "
                     "hold C to speak; send `a` (reboots) only when diagnosing activation")

    ip = args.sta_ip or guess_sta_ip()
    if ip:
        state, perr = portal_state(ip)
        print(f"STA portal http://{ip}/: {state or perr}")
        if state:
            if "未配置" in state["mode"]:
                stage = stage or "Step 8 (not switched to official mode)"
                notes.append("portal code is a local cache; click "
                             "切换到官方服务器 / 获取激活码（重启生效）, then submit the NEW code")
            if "未激活" in state["status"]:
                notes.append("do NOT claim activated; console device list + portal must agree")
    else:
        print("STA portal: IP unknown (pass --sta-ip; find via `arp -a` or NVS WIFI_STA_DEF).")
        notes.append("never move the computer's Wi-Fi onto the board AP — it has no uplink")

    if args.flash:
        sig, ferr = flash_signature()
        print(f"Flash signature (64K read, board was reset): {sig or ferr}")
        if sig == "micropython":
            stage = "Step 4-5 (browser flasher; hand the clicks to the user)"
        elif sig == "xiaozhi":
            notes.append("firmware looks flashed; confirm version string via offline forensics")

    print("\n== Current stage / next command ==")
    print(f"  {stage or 'undetermined — run with the dedicated-env python and/or --sta-ip'}")
    for n in notes:
        print(f"  - {n}")
    print("  - Full read-only fallback: references/offline-forensics.md")
    print("  - Completion checklist: SKILL.md Step 9")
    return 0


if __name__ == "__main__":
    sys.exit(main())
