# Flashing details and verified facts

## Upstream firmware (verified 2026-12-20)

- Repository: `https://github.com/shj4588/AlphaPi-STEM-XIAOZHI`
  (default branch and tag: `2.4.16`; API metadata `has_pages: false`).
- Version: V2.4.16, released 2026-11-15. Target: ESP32-C3, 4 MB flash.
- Single-source Arduino `.ino` firmware; board uses an N32 coprocessor for audio and matrix.
- Flasher page: `AlphaPi_Xiaozhi_Flasher_V2.4.16.html` in repository root,
  8,463,363 bytes. It is self-contained: split firmware files plus a 4 MB full image
  are embedded. The first load fetches esptool-js from a CDN, so internet is needed once.
- Direct raw URL:
  `https://raw.githubusercontent.com/shj4588/AlphaPi-STEM-XIAOZHI/2.4.16/AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
- Local copy used by this skill:
  `/Users/Think/Documents-Local/dev/AlphaPi-STEM-XIAOZHI/AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
- Baud rate: 115200. Zero needs no BOOT button; replug USB on failure.
- Modes: "分文件烧录（推荐）" writes bootloader/partition table/boot_app0/app at
  0x0/0x8000/0xE000/0x10000 and preserves NVS; "完整固件（单文件）" writes a 4 MB
  image at 0x0 and clears all configuration.
- Version confirmation: serial banner `=== AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) ===`
  or captive portal title `AlphaPi Xiaozhi V2.4.16 配置`.
- Config AP SSID is `AlphaPi-XZ-xxxx` (last 4 hex chars of MAC), open network,
  portal at `http://192.168.4.1/`. This differs from upstream generic firmware's
  `Xiaozhi-XXXX`; do not tell the user to look for the latter on this board.
- Portal buttons (exact labels in V2.4.16):
  - 激活 / official mode: `重启并联网核对激活状态（约 15 秒）`
  - 激活 / local mode: `切换到官方服务器 / 获取激活码（重启生效）`
  - WiFi: `保存并重启`
  - 服务器: `保存并切换到本地服务器（重启生效）` or
    `保存本地服务器配置（当前已是本地模式 · 未改动则不重启）`
- Official OTA URL compiled into this fork: `https://api.tenclass.net/xiaozhi/ota/`.
- License: AGPL-3.0-only. Do not flash this firmware onto One S.

## Browser security context (why remote HTTP fails)

Web Serial (`navigator.serial`) requires a secure context. Per MDN
(`https://developer.mozilla.org/en-US/docs/Web/API/Web_Serial_API` and
`https://developer.mozilla.org/zh-CN/docs/Web/Security/Secure_Contexts`):

- Trusted: `https://` pages, `http://localhost` / `http://127.0.0.1`, and `file://` pages.
- Not trusted: plain remote `http://` pages, including LAN addresses such as
  `http://192.168.1.10:8080/flash.html`. Browsers disable serial access there.
- The upstream repository has no GitHub Pages, so there is no hosted official flasher URL.
  Download the HTML and open it locally, or host it on an HTTPS site under your control.
- Opening the GitHub file preview page or the raw text page does not run the flasher.

## USB Type-C data cable checklist

1. Board end: USB-C. Computer end: USB-A or USB-C.
2. Power alone is not enough. A charge-only cable lights the board but never creates
   `/dev/cu.usbmodemAlphaPi2`.
3. Positive test: plug the cable in and run `ls /dev/cu.usbmodem*`. A stable
   `cu.usbmodemAlphaPi2` entry means the cable carries data.
4. Cross-test: use the same cable to transfer a file between a phone and a computer.
5. Replace the cable if the port fluctuates, if flashing stops mid-way, or if the
   board resets when the cable is moved. Prefer short USB 2.0 data cables; avoid
   hubs, extension cables, and charger-only power.

## Python environment decision tree (verified 2026-12-20)

The browser flasher uses embedded esptool-js, so **flashing itself needs no local
Python**. The mandatory 4 MB backup, restore, `chip-id` and post-flash serial check
do need a Python environment with `esptool` (which bundles `pyserial`). Decide as follows
and report the decision to the user before running any esptool command.

| Case | Detection | Recommended action |
| --- | --- | --- |
| No Python | `python3 --version` fails; `command -v conda` empty | Install **Miniconda**: open `https://repo.anaconda.com/miniconda/`, download the macOS installer (arm64 for Apple Silicon, x86_64 for Intel), install it, then `conda create -n alphapi-stem python=3.11 -y` → `conda activate alphapi-stem` → `python -m pip install esptool`. |
| Python + conda | `command -v conda && conda --version` works; if not on PATH, `source /opt/anaconda3/etc/profile.d/conda.sh` or `~/miniconda3/etc/profile.d/conda.sh` | Create a **new dedicated** env `alphapi-stem` (same three commands). Never install into `base`, system Python, or the lesson project's `alphapi` env. "alphapi steam" is written `alphapi-stem` because conda env names cannot contain spaces. |
| Python, no conda | `python3 --version` works; `command -v conda` empty | `python3 -m venv .venv-alphapi-stem` → `source .venv-alphapi-stem/bin/activate` → `python -m pip install esptool`. With `uv`: `uv venv --python 3.11 .venv-alphapi-stem` → `source .venv-alphapi-stem/bin/activate`. |
| esptool missing | `python -m esptool version` → `No module named esptool` | `python -m pip install esptool` **inside the chosen env only**. Stop if the user insists on `base` or system Python. |

**Benefits to tell the user:** isolation (versions cannot clash with the lesson project
or other tools), reproducibility (Python 3.11 + esptool 5.x verified), reversibility
(delete the env instead of repairing the system), and safety (installing into `base`
previously broke `cryptography/cffi` on this machine). For a machine with no Python,
Miniconda supplies both the interpreter and an env manager in one installer.

Use the dedicated env for all commands below. Prefer `conda activate alphapi-stem` or
`source .venv-alphapi-stem/bin/activate`; the old `/opt/anaconda3/envs/alphapi` path is
kept only as a legacy fallback in the scripts.

## Command quick reference (macOS / Linux)

```bash
# Environment: activate the dedicated env from the decision tree above
# conda: conda activate alphapi-stem
# venv:  source .venv-alphapi-stem/bin/activate

# Identify port (Zero = AlphaPi2, One S = AlphaPi_ONES2)
ls /dev/cu.usbmodemAlphaPi*

# Optional chip check
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 chip-id

# Backup (4 MB = 4194304 bytes); replace YYYYMMDD with date +%Y%m%d
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
  read-flash 0x0 0x400000 zero_backup_YYYYMMDD.bin
wc -c zero_backup_YYYYMMDD.bin

# Restore (destructive: clears main.py and .dat cards)
python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
  write-flash 0x0 zero_backup_YYYYMMDD.bin

# Post-flash read-only serial check (pyserial ships with esptool; exit with Ctrl+])
python -m serial.tools.miniterm /dev/cu.usbmodemAlphaPi2 115200
# macOS alternative: screen /dev/cu.usbmodemAlphaPi2 115200

# Serial commands after flashing (read-only unless noted)
# i=server info  a=recheck activation  w=toggle portal  r=reconnect WS
# F=FACTORY RESET (destructive: clears WiFi/server/activation); never send implicitly
```

Full command set printed by the V2.4.16 boot banner (verified over USB serial):

| Key | Effect |
| --- | --- |
| `o` | switch to official server (snapshot first) |
| `l` | switch to local server |
| `a` | **write `actboot` flag, reboot, then live OTA activation check** |
| `i` | current server info, token presence, `ready/rec/play`, decoder stats |
| `h` | send hello |
| `1` / `0` | start / stop listen |
| `w` | toggle the config web portal |
| `s` | stop |
| `r` | reconnect WebSocket |
| `F` | **factory reset** (clears Wi-Fi/server/activation) — never send implicitly |
| `v` | verbose diagnostics |
| A long-press 2 s | toggle config portal (physical) |

`a` is the key repair command: `[ACT] 联网核对激活状态：写 actboot 标志，重启后 OTA 实查...`
→ `[CFG] 配置模式关闭，回 STA` → reboot banner → `[OTA] 激活完成 ✅`
→ `[SRV] wss://api.tenclass.net:443/xiaozhi/v1/ (虾哥官方)` + `token: 已设置`
→ `[WS] 待机（按需连接：按住说话时才连）`. `r` then proves the handshake:
`[WS] 已连接` / `服务器 hello 握手成功 ✅` / `[SRV] ready=1`.

Boot banner key map: `按住 C=说话/播放中按下即打断 | A 单击=音量- | B 单击=音量+`
`(25 档，1 像素1档) | A 长按2s=配网门户`.

## Post-flash Wi-Fi and official activation (verified 2026-12-20)

Official references:

- xiaozhi.me console / add-device guide:
  `https://xiaozhi.me/xz-docs/docs/tutorial-basics/configure-wifi-and-add-devices/`
- Xiaozhi.dev activation flow (upstream generic firmware, background only):
  `https://xiaozhi.dev/docs/usage/activation/`
- Console entry that the agent should actually open for the user:
  `https://xiaozhi.me` (macOS: `open -a "Google Chrome" "https://xiaozhi.me"`)

Board-specific facts (verified from the local V2.4.16 `.ino`):

- Fresh device (empty Wi-Fi credentials in NVS) boots straight into the AP portal;
  otherwise long-press A 2 s or send serial `w`.
- AP runs in `WIFI_AP_STA` mode, so STA stays online while the portal is open.
  The AP+STA portal cannot perform TLS; that is why every official-mode switch writes
  NVS and reboots before the OTA check.
- Portal actions are GET forms protected by one-time tokens. Refreshing an old URL is
  rejected and will not reboot the device a second time.
- A bound device shows `已激活（本地缓存）`; only `/recheck` or serial `a` performs a
  live server check. A stale cache after the website unbind must be cleared with an
  explicitly requested `F` factory reset.
- The activation code is cached in NVS `cfg/actcode` and shown in the portal as
  `状态: 未激活 · 激活码: 123456`; serial prints `[OTA] 需要激活！激活码: ...`.
  Upstream generic firmware speaks the digits aloud; this fork primarily displays
  them in the portal and serial log.
- Local server mode (`ws://<host>:8000/xiaozhi/v1/`) needs **no** official activation.

Generic upstream background (do not conflate with this fork):

- Device first joins `Xiaozhi-XXXX` and the user opens `http://192.168.4.1/`.
  Only 2.4 GHz is supported; an iPhone hotspot needs "最大兼容性".
- After Wi-Fi, the device asks OTA for an activation code; the user enters the
  6-digit code in the console. The device polls `.../ota/activate` until HTTP 200,
  then loads the websocket/mqtt configuration and enters standby.
- Console flow: `https://xiaozhi.me` → register/login → **控制台** →
  **+新建智能体** → **添加设备** (or **设备管理** → **+添加设备**) →
  enter the 6 digits → **添加设备**. The device is auto-activated and appears in
  **设备管理**. Official docs say the test server is currently free, but benefits
  and quotas may change; GitHub binding is optional and unlocks more models/features.
  Never promise permanent free service.

## STA-side portal and activation code semantics (field-verified 2026-12-20)

- The httpd serves the **same** config page on the STA address once the board joins the
  router Wi-Fi: `http://<device-sta-ip>/` (field example `http://192.168.50.42/`,
  hostname `esp32c3-90fc70` in `arp -a`, IP also cached in NVS `WIFI_STA_DEF`).
  Using it keeps the computer online. **Do not switch the computer's Wi-Fi to
  `AlphaPi-XZ-xxxx`** — that AP has no uplink and disconnects the user.
- `当前模式: 未配置（新设备）` + server block `未配置（新设备：…或点上方激活按钮连官方)`
  means local mode. Its `状态: 未激活 · 激活码: xxxxxx` is a **locally cached**
  `cfg/actcode` (also readable from NVS `actcode`), not an OTA-registered code.
  Submitting it on xiaozhi.me returns `验证码无效，请重新输入`.
- Order that works: click `切换到官方服务器 / 获取激活码（重启生效）` → response
  `✅ 设备 2 秒后重启，切换到官方服务器并联网实查激活状态…` → reboot performs the
  OTA check in pure STA → a server-registered code appears → submit **that** code.
  Portal actions are GET forms with one-time tokens (`name='t' value=...`), so a
  refreshed old URL does nothing.
- Reverse mismatch: console shows `设备 (1)` but the board stays in local mode
  (`[SRV] ws://:8000/xiaozhi/v1/ (本地服务器)`, `token: (空)`, `ready=0`). Send serial
  `a` to force the OTA recheck and token fetch.
- After official-mode boot the config portal closes (STA-side `HTTP 502`) and the AP
  disappears from Wi-Fi scans. Expected behaviour; long-press **A** 2 s to reopen.
- Completion signals: console 设备管理 lists the device, portal 已激活, `i` shows
  `wss://api.tenclass.net:443/xiaozhi/v1/ (虾哥官方)` / `token: 已设置` / `ready=1`,
  `r` yields `服务器 hello 握手成功 ✅`, and holding **C** produces a spoken reply.

## Troubleshooting

| Symptom | Cause | Action |
| --- | --- | --- |
| No `cu.usbmodem*` port | Charge-only cable, unplugged board, driver | Use a data cable; replug; check `ioreg -p IOUSB` |
| `No serial data received` | Board hung, serial monitor holds port, wrong port | Unplug 3–5 s, close monitors, use `/dev/cu.*`, no sudo |
| `Failed to start stub flasher` | Board not responding | Physical power cycle / replug; retry with correct port |
| Web Serial button inert | Plain HTTP page or unsupported browser | Open local `file://` in Chrome/Edge |
| Flasher reports wrong version | Old HTML cached | Re-download V2.4.16 HTML and reopen |
| No boot banner over USB after flash | Browser still holds port, or board not rebooted | Close browser serial, start miniterm, replug USB once |
| No AP after flash | Stale NVS "已激活" or portal closed | Long-press A 2 s or send `w`; explicit `F` only if user agrees |
| Cannot find `Xiaozhi-XXXX` | Wrong SSID expectation on this fork | Look for `AlphaPi-XZ-xxxx`, then `http://192.168.4.1/` |
| Wi-Fi saved but board returns to AP | 5 GHz, bad password, weak signal | Use 2.4 GHz; iPhone hotspot "最大兼容性"; re-save credentials |
| Portal shows 已激活（本地缓存） but silent | Unbound on xiaozhi.me, stale cache | Click **重启并联网核对激活状态** or send `a`; rebind with current code |
| No 6-digit activation code shown | Still local mode, or OTA not reached | Switch to official mode, wait for STA reboot, press C or send `a` |
| After restore, no HELLO | `main.py` and audio cards were cleared | Deploy `hello_keys_c3.py` and re-upload A/B/C `.dat` files |
| `验证码无效，请重新输入` on xiaozhi.me | Cached `cfg/actcode`, device never did official-mode OTA | Switch to official mode, wait for reboot, submit the new code |
| Console shows 设备 (1), board silent | Board still local: `ws://:8000/`, empty token, `ready=0` | Send `a`, then `r`; verify `token: 已设置` |
| No serial banner / `i` reply, all resets fail | Board hung after `--baud` speed-up | Physical USB power cycle 3-5 s; 115200 only, always |
| Computer offline after joining `AlphaPi-XZ-xxxx` | Config-only AP has no uplink | Rejoin router Wi-Fi; use `http://<device-sta-ip>/` |
| STA portal 502 / AP gone | Config mode closed after official-mode boot | Expected; long-press A 2 s to reopen |

## Offline forensics and credential handling

See `references/offline-forensics.md` for the full procedure. In short: at 115200,
`read-flash 0x0 0x400000` (~110 s) gives a file that reveals the partition table
(MicroPython `factory`/`vfs` vs Xiaozhi `app0`/`otadata`/`spiffs`), the exact version
banner string, the config AP SSID, the cached STA IP and NVS keys (`sta.ssid`,
`sta.pswd`, `actcode`, `actboot`, `opmode`, `dhcp_state`). This is the reliable
read-only fallback when the USB serial is silent.

**Privacy:** NVS stores the Wi-Fi password in plaintext. Mask it in chat replies,
logs, issues and commits. Never paste real credentials into a public repository.

## Project documentation index

- Student guide, section 9 (manual flashing, Wi-Fi/official activation, five safety
  rules) and 9.1 (what an AI Skill is, how to invoke this one, manual vs Skill):
  `kids-science/zero-for-beginners.md`
- Teacher guide, lesson 4 (activation causal chain, safety gates 7-11) and the ★
  Skill专题 (definition, Python environment decision tree, structure, authoring steps,
  classroom use): `kids-science/zero-for-beginners-teacher-guide.md`
- Repository README section 5.1: Alpha Pi Zero flashing
- `EXPLORATION_2026.md` section 3.1: firmware identification and verification notes
- Lesson repository path may alternate between
  `/Users/Think/Documents-Local/dev/alpha-pi-one-s-port-report` and
  `/Users/Think/本地文档/dev/alpha-pi-one-s-port-report` — detect before use.
