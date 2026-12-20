---
name: alphapi-stem-xiaozhi-skill
version: 1.2.0
description: 把 Alpha Pi Zero / STEM（三键 5×5 点阵 ESP32-C3 板，用户有时写作 STEAM）刷成小智 AI 语音助手的完整操作流程；当用户说"豆包/workbuddy，请使用这个skill，帮我把我的AlphaPi STEAM 刷成小智AI"、要求备份或恢复 Zero 固件、检查 Type-C 数据线与串口、准备 esptool 用的 Python 环境（没装 Python 时装 Miniconda、有 Python 时建独立虚拟环境）、刷后 USB 串口复检、手机连板子热点配 WiFi、官方小智 AI 激活/绑定、或使用 shj4588 AlphaPi-STEM-XIAOZHI V2.4.16 网页刷机工具时触发。断点续做与排障场景同样触发：继续完成未完成的任务、判断刷到第几步、验证码无效/激活失败、控制台已绑定但板子不能对话、串口静默、Web Serial/门户打不开、电脑连设备热点后断网。仅用于 Zero/STEM(C3)，禁止用于 One S(S2)。
agent_created: true
---

# Alpha Pi Zero / STEM 刷成小智 AI

## Purpose

Turn an Alpha Pi Zero / STEM board (ESP32-C3, 4 MB flash, 5×5 LED matrix, A/B/C keys, USB-C)
into the Xiaozhi AI voice terminal by flashing `shj4588/AlphaPi-STEM-XIAOZHI` V2.4.16.
Cover the full lifecycle: identify the board, verify the USB Type-C data cable,
locate the serial port, back up the current firmware, flash via the local web flasher,
recheck over USB serial, provision Wi-Fi through the board's own AP, activate/bind
the device on xiaozhi.me (official mode), smoke-test, and restore the backup on request.

Treat "AlphaPi STEAM" as a spelling variant of "AlphaPi STEM". Never apply this workflow
to the Alpha Pi One S (four keys, color screen, ESP32-S2, 8 MB flash); that board needs a
different 4in1 firmware and a different flashing method.

## Safety gates (never skip)

1. Confirm the board is Zero/STEM before any write. If the port is `AlphaPi_ONES2`,
   the board is One S — stop and explain that this skill does not apply.
2. Obtain explicit user confirmation before any `write-flash` or before clicking
   "开始烧录" in the browser. Flashing is destructive and overwrites the whole firmware.
3. Always create a full 4 MB backup before flashing. Record the exact backup filename
   and repeat it back to the user.
4. Keep exactly one board connected during the whole process. One S and Zero share
   VID/PID, so two boards can be confused.
5. Never unplug, power off, or reset the board while writing. Never put esptool in the
   conda `base` environment or system Python. Use a **dedicated** environment for this
   skill (`alphapi-stem` conda env, or a standalone venv); do not reuse the lesson
   project's `alphapi` env. See Step 2 for the decision tree.
6. Run the browser flasher from a local file, `localhost`, or HTTPS. A plain remote
   HTTP page cannot use Web Serial. Do not tell the user an online flasher URL exists —
   the upstream repository has no GitHub Pages site.
7. Never claim the device is activated until the console device list shows it AND the
   portal/serial reports activation. Local server mode needs no official activation;
   do not make the user obtain a Xiaozhi code for a local-only setup.
8. **Use 115200 only.** Never pass `--baud` to esptool on this board. A higher baud
   (e.g. 921600) fails mid-transfer and leaves the chip unresponsive to every reset
   mode until the user physically power-cycles the USB cable. Reading the full 4 MB
   at 115200 takes ~110 s — just wait.
9. **Never move the computer's Wi-Fi onto the board's AP.** The AP is a config-only
   network with no internet; doing so disconnects the user. Prefer the STA-side portal
   `http://<device-sta-ip>/` (same page, computer stays online). Only use a phone for
   `AlphaPi-XZ-xxxx` when the STA portal is unreachable.
10. **The 6-digit code shown in the portal is NOT automatically valid on xiaozhi.me.**
    In `未配置（新设备）` / local-server mode it is a locally cached `cfg/actcode` that
    was never registered with the OTA server; submitting it yields `验证码无效，请重新输入`.
    Switch to official mode and let the rebooted device perform the OTA check first,
    then submit the fresh code. See Step 8.
11. Offline NVS dumps contain the Wi-Fi password in plaintext. Mask credentials in
    chat replies, logs and commits; never put them into a public repository.

## Agent boundaries, resume and version

**This skill is machine-bound.** Paths under `/Users/Think/...`, the recommended
dedicated env `alphapi-stem` (or a local venv), and the port prefix are verified for
one workstation. State this and run `python3 scripts/status.py` before assuming any
step is done.

| The agent CAN do (read-only) | The user MUST do |
| --- | --- |
| `ls /dev/cu.usbmodem*`, `chip-id`, `read-flash` to a file | Plug/unplug the USB cable (power cycle) |
| `preflight.py` / `status.py`, parse flash partition table, strings, NVS | Click 连接串口 / 开始烧录 in Chrome (Web Serial) |
| Send read-only serial commands `i` `r` `a` `w` `v` (never `F`) | Hold key **C** to speak, long-press **A** for the portal |
| HTTP GET the portal on the STA IP, read its state | Join the AP with a phone, add the device on xiaozhi.me |
| Back up 4 MB firmware, verify byte count | Explicitly confirm any `write-flash` / 开始烧录 |

**Resuming an interrupted run.** Do not re-run the workflow from Step 0. Run
`python3 scripts/status.py`; it reports the detected stage and the next command.
Quick stage routing:

| Observed state | Stage | Next step |
| --- | --- | --- |
| `AlphaPi_ONES2` port | wrong board | Stop; this skill is Zero/STEM only |
| No `cu.usbmodem*` port | Step 1 | Check the USB-C **data** cable |
| Port OK, no `zero_backup_YYYYMMDD.bin` | Step 3 | Back up 4 MB |
| Backup OK, flash partition table is MicroPython (`factory`/`vfs`) | Step 4-5 | Browser flasher (hand off to user) |
| Flash has `app0`/`otadata`/`spiffs`, portal says `未配置（新设备）` | Step 8 | Switch to official mode, get a server-valid code |
| `i` shows `wss://api.tenclass.net...` + `token: 已设置` + `ready=1` | Step 9 | Hold **C** and speak (user) |
| Console shows device (1) but `i` shows `ws://:8000/...`, empty token | Step 8.7 | Send `a` over serial to force OTA recheck |

**Version:** see `VERSION` and `CHANGELOG.md`. v1.0.0 = original linear workflow;
v1.1.0 adds the safety gates, resume/status tooling, STA-side portal, activation
causal chain and completion checklist derived from a full 2026-12-20 field run;
v1.2.0 adds the Python-environment decision tree (Miniconda / conda `alphapi-stem`
/ non-conda venv) and updates the scripts to discover the dedicated env.

## Workflow

### Step 0 — Identify the board

- Ask the user to look at the hardware: 5×5 dot matrix + A/B/C keys + USB-C port;
  the back of the board is printed `AlphaPi STEM v1.05`. That is Zero/STEM.
- Run `ls /dev/cu.usbmodemAlphaPi*`. A path containing `AlphaPi2` indicates Zero.
  A path containing `AlphaPi_ONES2` indicates One S — stop immediately.
- Optionally confirm the chip with `python -m esptool --port <port> --chip esp32c3 chip-id`
  inside the dedicated environment prepared in Step 2. A C3 chip ID confirms the board family.

### Step 1 — Verify the USB Type-C data cable

A cable that only charges will power the board but will not create a serial port.
Check in this order:

1. Verify the board end is USB-C and the computer end is USB-A or USB-C.
2. Plug the cable in and run `ls /dev/cu.usbmodem*`. A `cu.usbmodemAlphaPi2` entry
   proves the cable carries data. If the board lights up but no port appears,
   the cable is charge-only — replace it.
3. Cross-check with a phone: the same cable should transfer files to a computer.
4. If the port appears and disappears, or flashing drops mid-way, replace the cable
   with a short, good-quality USB 2.0 data cable. Avoid hubs and extension cables.
5. Do not flash while powering only from a charger or battery pack.

### Step 2 — Locate the serial port and prepare the environment

- Run `ls /dev/cu.usbmodemAlphaPi*` again and use the exact visible path in every command.
  Use `/dev/cu.*`, never `/dev/tty.*`, and do not use `sudo`.
- The browser flasher itself needs **no local Python** (it uses embedded esptool-js), but
  the mandatory 4 MB backup, restore, `chip-id` and post-flash serial check do. Decide
  the environment **before** any esptool command:

| Situation | How to check | What to do |
| --- | --- | --- |
| No Python installed | `python3 --version` fails and `command -v conda` is empty | **Recommend installing Miniconda**: download the macOS installer from `https://repo.anaconda.com/miniconda/` (Apple Silicon → arm64, Intel → x86_64), install it, then create a dedicated env: `conda create -n alphapi-stem python=3.11 -y` → `conda activate alphapi-stem` → `python -m pip install esptool`. |
| Python installed **and** conda is available | `command -v conda && conda --version` works (if conda is not on PATH, source its profile first, e.g. `source /opt/anaconda3/etc/profile.d/conda.sh` or `~/miniconda3/etc/profile.d/conda.sh`) | Create a **new dedicated** conda env `alphapi-stem` with the three commands above. Do **not** install into `base`, system Python, or the lesson project's `alphapi` env. Conda env names cannot contain spaces, so "alphapi steam" is written `alphapi-stem`. |
| Python installed, **no** conda | `python3 --version` works, `command -v conda` is empty | Use a standard virtual environment: `python3 -m venv .venv-alphapi-stem` → `source .venv-alphapi-stem/bin/activate` → `python -m pip install esptool`. If `uv` is installed, `uv venv --python 3.11 .venv-alphapi-stem` is equivalent. |
| The chosen env lacks esptool | `python -m esptool version` reports `No module named esptool` | Install only **inside that env** with `python -m pip install esptool` (pyserial comes with it). Stop if the user insists on `base` or system Python. |

- **Why a dedicated env — say this to the user:** dependency isolation (esptool/pyserial
  cannot clash with the lesson project or other Python tools); reproducibility (Python
  3.11 + esptool 5.x is the verified combination); reversibility (delete the env to roll
  back, leaving `base` and system Python untouched); safety (this machine previously hit
  a `cryptography/cffi` conflict when esptool was installed into `base`). If the user has
  no Python, installing Miniconda gives both the isolated env and a clean way to manage it.
- In every later command, `python` means the interpreter of that dedicated env:
  `conda activate alphapi-stem` for conda, or `source .venv-alphapi-stem/bin/activate`
  for a venv. `preflight.py` / `status.py` also run with plain `python3` (standard library
  only), but the serial probe needs the dedicated env with pyserial.
- Never install esptool into `base` or system Python. Keep the flashing toolchain
  independent of the course project's `alphapi` env. Full commands and rationale are in
  `references/flashing-details.md` under "Python environment decision tree".

### Step 3 — Back up the current firmware

- Derive today's date with `date +%Y%m%d` and build the filename `zero_backup_YYYYMMDD.bin`.
- Check for an existing file with `ls -l zero_backup_YYYYMMDD.bin`. If it exists, choose a
  different name and tell the user the old file would be overwritten.
- Run the read command with the verified port and the chosen filename:

  ```bash
  python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
    read-flash 0x0 0x400000 zero_backup_YYYYMMDD.bin
  ```

- Verify the resulting file is exactly 4194304 bytes (`wc -c < zero_backup_YYYYMMDD.bin`).
  Record and repeat the filename to the user. This file is the only way back to
  MicroPython after flashing.
- On `Failed to connect ... No serial data received`: unplug USB for 3–5 seconds and
  replug, close other serial monitors, re-check the port, and retry. Zero does not
  need a BOOT button. A hung board may need a physical power cycle.

### Step 4 — Obtain the web flasher page

- Prefer the already downloaded local copy:
  `/Users/Think/Documents-Local/dev/AlphaPi-STEM-XIAOZHI/AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
  (about 8 MB). Verify the file exists before using it.
- If absent, download it from `github.com/shj4588/AlphaPi-STEM-XIAOZHI` (branch/tag
  `2.4.16`): open the file page for `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`, click **Raw**,
  then save the page locally. Keep the `.html` extension; browsers may append `.txt`.
  Direct raw URL:
  `https://raw.githubusercontent.com/shj4588/AlphaPi-STEM-XIAOZHI/2.4.16/AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
- The firmware is already embedded in that HTML (split files plus a 4 MB full image).
  Do not ask the user to download a separate `.bin`. GitHub file preview pages do not
  run the flasher.

### Step 5 — Flash in the browser

- Open the local HTML with Chrome or Edge by double-clicking it (`file://` address).
  The first load needs internet access to fetch esptool-js from a CDN.
- In the page: click "连接串口", choose `cu.usbmodemAlphaPi2`, keep baud rate at **115200**.
- Select "分文件烧录（推荐）" to preserve NVS settings (Wi-Fi, server, activation).
  Leave "烧录前擦除整片 Flash" unchecked unless the user explicitly wants a clean device.
- Repeat the safety summary and obtain confirmation, then click "开始烧录".
- Wait for the log to show "烧录完成" before allowing any cable removal.
  Failure: unplug and replug USB, then retry the same mode. Zero needs no BOOT key.
- The browser step cannot be replaced by a terminal command. If the user expects a
  one-command flash, explain that Web Serial requires the browser page.
- **Agent hand-off:** opening the local `file://` page is as far as the agent can go.
  Port selection and 开始烧录 are user clicks in Chrome's Web Serial dialog. State the
  safety summary (board confirmed, backup filename, mode, baud), obtain explicit
  confirmation, then hand over with exact click instructions. Never claim a flash
  completed without the user reporting 烧录完成 or a subsequent flash/NVS read proving it.

### Step 6 — Post-flash USB recheck (read-only)

- Only after the flasher logs "烧录完成" may the cable be touched. Keep the USB data
  cable connected; close the browser's serial connection first so the port is free.
- Re-run `ls /dev/cu.usbmodemAlphaPi*`. The port must still be
  `/dev/cu.usbmodemAlphaPi2`. If it vanished, replug once (allowed now) and retry.
- Open a 115200 serial monitor inside the dedicated env from Step 2 (pyserial comes
  with esptool):

  ```bash
  conda activate alphapi-stem      # or: source .venv-alphapi-stem/bin/activate
  python -m serial.tools.miniterm /dev/cu.usbmodemAlphaPi2 115200
  ```

  `screen /dev/cu.usbmodemAlphaPi2 115200` also works on macOS. Exit miniterm with
  `Ctrl+]`.
- To capture the boot banner, start the monitor and then replug USB once; look for:
  - `=== AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) ===`
  - `[CFG] 配置模式开启：手机连 AP "AlphaPi-XZ-xxxx"，网页 http://192.168.4.1/`
  - `[OTA] 需要激活！激活码: 123456` (official mode, not yet bound)
  - `Device-Id` and current-mode lines from the portal state.
  An older version string means the wrong or stale HTML was flashed — redo Steps 4-5.
- Read-only serial commands while the monitor is open: `i` = current server info,
  `a` = recheck activation over the network, `w` = toggle the config portal,
  `r` = reconnect WebSocket. `F` is factory reset — never send it unless the user
  explicitly asks, because it clears Wi-Fi, server and activation state.
- State clearly that MicroPython REPL is gone after this flash: previous lesson scripts
  cannot be deployed until the backup is written back.
- **If the USB serial is silent** (no banner, `i` gets no reply): this fork can hand
  UART0 to the N32 coprocessor while the app runs, so a silent port does NOT prove a
  failed flash. Use the read-only fallback instead of repeatedly resetting the board:
  read the whole 4 MB at 115200 to a file and verify the `AlphaPi_Xiaozhi V2.4.16`
  banner string, the `app0` partition, and NVS keys (see
  `references/offline-forensics.md`), or HTTP GET the STA-side portal below.
  Sending `a` also reboots the device into a state that usually prints the full banner.

### Step 7 — Connect the phone to the board's own Wi-Fi and add the router Wi-Fi

This fork uses AP SSID `AlphaPi-XZ-xxxx` (derived from the MAC), **not** the upstream
generic `Xiaozhi-XXXX`. It is an open network with no password.

**Prefer the STA-side portal when the board is already on the router Wi-Fi.** The
httpd serves the same page on the STA address, so `http://<device-sta-ip>/` works while
the computer stays online (find the IP via `arp -a`, the `WIFI_STA_DEF` NVS value, or
the serial `[WiFi] ... IP=` line). This avoids both the phone-only workflow and any
Wi-Fi switching on the computer. Example from the field run: `http://192.168.50.42/`.
After switching to official mode the config portal closes (`HTTP 502`) and the AP
disappears — that is expected; long-press **A** 2 s to reopen it.

1. A brand-new/unconfigured board opens the portal automatically at first power-on,
   or after Wi-Fi fails for about 60 s. Otherwise long-press key **A for 2 s**
   (physical rescue), or send `w` over serial. The matrix shows the Wi-Fi icon briefly.
2. On the phone, join `AlphaPi-XZ-xxxx`. The captive portal may open automatically;
   if not, keep the phone on that AP and browse to **http://192.168.4.1/**.
3. In the **WiFi** fieldset: fill **SSID** and **密码**, then click
   **保存并重启**. Only **2.4 GHz** networks are supported; an iPhone hotspot must
   enable "最大兼容性". The scan list may take about 5 s — do not close the page.
4. The device writes NVS and reboots (~15 s). Portal actions carry a one-time token,
   so refreshing an old page will not trigger a second reboot.
5. Verify over serial (`[WiFi] OK IP=...`), or reopen the portal (`w` / long-press A)
   and confirm the current SSID. If it falls back to the AP after 60 s, recheck the
   password and the 2.4 GHz band. AP and STA coexist, so the portal stays usable
   while the board is online.

### Step 8 — Activate on the official Xiaozhi server (official mode only)

Skip this step if the user selected the local server: local mode needs no activation.

> **Causal chain — do not shortcut.** `门户显示激活码` ≠ `xiaozhi.me 可接受的验证码`.
> In `当前模式: 未配置（新设备）` / local mode, the portal's `状态: 未激活 · 激活码: xxxxxx`
> is the cached `cfg/actcode` (also visible in NVS), generated locally and never
> registered with the OTA server. Submitting it gives **验证码无效，请重新输入**.
> Correct order: **switch to official mode → device reboots and runs the OTA check in
> pure STA → server registers a fresh code → portal/serial show the NEW code →
> submit that code on xiaozhi.me**. Never hand the user an NVS-extracted code as if it
> were server-valid.

1. In the portal **激活** fieldset, from local mode click
   **切换到官方服务器 / 获取激活码（重启生效）**. If already in official mode,
   click **重启并联网核对激活状态（约 15 秒）** instead. The button writes a flag
   and reboots; TLS cannot run while the AP portal is up, so the OTA check happens
   after reboot in pure STA mode. The response page says
   `✅ 设备 2 秒后重启，切换到官方服务器并联网实查激活状态…`. Wait ~15 s and reload
   the portal: the mode must now read official and the activation code may have
   changed. Portal buttons carry one-time tokens, so reloading an old URL is a no-op.
2. After reboot the firmware requests `https://api.tenclass.net/xiaozhi/ota/`.
   The portal then shows **状态: 未激活 · 激活码: 123456**, and the serial log prints
   `[OTA] 需要激活！激活码: 123456` plus
   `[OTA] 打开 xiaozhi.me 登录 -> 控制台 -> 设备管理 -> 添加设备`.
   Upstream generic firmware speaks the 6 digits aloud; on this fork the code is
   primarily shown in the portal / serial. If no code appears, press **C** once or
   send `a` to force another OTA check.
3. **Open the official activation page for the user** (do not only paste a URL):

   ```bash
   open -a "Google Chrome" "https://xiaozhi.me"
   ```

   Use `open "https://xiaozhi.me"` for the default browser if Chrome is absent.
4. Guide the user through the current console UI (it changes over time; follow the
   on-page prompts): register / log in → **控制台** → left nav **+新建智能体** →
   on the agent card click **添加设备** (or **设备管理** → **+添加设备**) →
   enter the **6-digit activation code** → click **添加设备**.
5. The device polls `.../ota/activate` (`202` = waiting, `200` = bound), then
   re-fetches the token and enters standby. Confirm in the console **设备管理**
   list and in the portal: status becomes **已激活**. Press **C** to test speech.
   Personal basic use is free, but benefits and quotas can change; GitHub binding
   is optional and unlocks more models. Do not promise permanent free service.
6. If the portal says **已激活（本地缓存）** but the board cannot talk, the local
   cache is stale (device was unbound on the website). Click
   **重启并联网核对激活状态** or send `a`. Only on explicit user request, clear
   everything with `F` and re-provision.
7. **Console already shows 设备 (1) but the board will not talk** — the reverse of (6),
   and easy to misread as "done". Check with read-only serial `i`: if it reports
   `[SRV] ws://:8000/xiaozhi/v1/ (本地服务器)`, `token: (空)`, `ready=0`, the board
   is still in local/unconfigured mode and has never fetched the official token.
   Send **`a`** (or click 重启并联网核对激活状态). The serial then shows
   `[ACT] 联网核对激活状态：写 actboot 标志，重启后 OTA 实查...`,
   `[CFG] 配置模式关闭，回 STA`, the boot banner, `[OTA] 激活完成 ✅`,
   `[SRV] wss://api.tenclass.net:443/xiaozhi/v1/ (虾哥官方)`, `token: 已设置`,
   `[WS] 待机（按需连接：按住说话时才连）`. Send `r` to verify the handshake.
   Note the config portal closes and the AP disappears after this boot: long-press
   **A** 2 s to reopen, and use `http://<device-sta-ip>/` once the board is on the router.

### Step 9 — Final smoke test

- Hold key **C**, speak, release, listen for the reply. Check serial for `[WS]`
  connection and, in official mode, successful OTA/token lines.
- Key map from the V2.4.16 boot banner: **按住 C** = talk / press during playback to
  interrupt; **A 单击** = volume −; **B 单击** = volume + (25 steps, 1 pixel per step);
  **A 长按 2 s** = toggle the config portal. This fork connects on demand, so a
  `[WS] 待机` line between conversations is normal.
- **Completion checklist (claim success only when these hold):** console 设备管理
  lists the device; portal says 已激活; serial `i` shows
  `wss://api.tenclass.net:443/xiaozhi/v1/ (虾哥官方)`, `token: 已设置`, `ready=1`;
  `r` yields `[WS] 已连接` and `服务器 hello 握手成功 ✅`; holding **C** produces a
  spoken reply. A single `[WS] 连接失败（6s 超时）` during boot is harmless if `r`
  then succeeds.
- Local server mode: confirm `ws://<host>:8000/xiaozhi/v1/` in the portal **服务器**
  block; no activation is involved. Media library on port 8100 is a separate service.

### Step 10 — Restore the MicroPython backup (only on explicit request)

- Activate the dedicated env from Step 2 first; every `python` below refers to it.
- Re-run `ls /dev/cu.usbmodemAlphaPi*` and confirm the port.
- Confirm the exact backup filename with the user, then run:

  ```bash
  python -m esptool --port /dev/cu.usbmodemAlphaPi2 --chip esp32c3 \
    write-flash 0x0 zero_backup_YYYYMMDD.bin
  ```

- Warn before writing: this overwrites the whole flash and clears `main.py` and all
  `.dat` audio cards. After restore, redeploy the lesson program and re-upload the cards.
  Locate the lesson repository by testing which of
  `/Users/Think/Documents-Local/dev/alpha-pi-one-s-port-report` or
  `/Users/Think/本地文档/dev/alpha-pi-one-s-port-report` exists; run
  `python code/host/deploy_c3.py code/board/hello_keys_c3.py` from that directory.

## Decision table

| Symptom | Likely cause | Action |
| --- | --- | --- |
| Board lights up but no `cu.usbmodem*` port | Charge-only USB-C cable | Replace with a data cable; cross-check with a phone |
| `python3: command not found` | No Python on the machine | Install Miniconda, create `alphapi-stem` env (Step 2); browser flasher alone still cannot back up |
| `conda: command not found` but Python exists | Python without conda | Create `.venv-alphapi-stem` with `venv` or `uv` (Step 2); do not install into system Python |
| `No module named esptool` | esptool missing in the active env | `python -m pip install esptool` inside the dedicated env; never in `base` |
| Port appears as `AlphaPi_ONES2` | One S board connected | Stop; this skill is Zero/STEM only |
| `No serial data received` | Board hung, port occupied, wrong port name | Unplug/replug, close serial monitors, use `/dev/cu.*`, no sudo |
| Flasher buttons do nothing | Page served over plain remote HTTP | Open local `file://`, `localhost`, or an HTTPS page |
| Web Serial unavailable in browser | Browser without Web Serial | Use Chrome or Edge |
| Old version banner after flashing | Wrong or stale HTML page | Re-download V2.4.16 flasher and repeat |
| No AP after flashing | Stale NVS says "已激活"; portal not opened | Long-press A 2 s or send `w`; on explicit request send `F` and re-provision |
| Looking for `Xiaozhi-XXXX` hotspot | Wrong SSID family | This fork uses `AlphaPi-XZ-xxxx`; phone joins it, then open `http://192.168.4.1/` |
| Phone on AP but portal will not open | Phone left the AP or captive portal did not launch | Stay on `AlphaPi-XZ-xxxx` and manually browse `http://192.168.4.1/` |
| Saved Wi-Fi falls back to AP after 60 s | 5 GHz network, wrong password, weak signal | Use 2.4 GHz only; iPhone hotspot needs "最大兼容性"; re-save SSID/password |
| Portal says 已激活（本地缓存） but device is silent | Device unbound on xiaozhi.me; stale local cache | Click **重启并联网核对激活状态** or send `a`; rebind with current code |
| No 6-digit code appears | OTA not reached yet or still local mode | Wait for reboot in pure STA, press C, or send `a`; switch to official mode first |
| Page refresh caused a second reboot | One-time portal token reused | Reload the portal fresh; old tokens are intentionally rejected |
| Python scripts fail after flashing | Xiaozhi firmware has no MicroPython REPL | Restore the backup from Step 10 |
| `验证码无效，请重新输入` on xiaozhi.me | Portal code is a cached `cfg/actcode`; device never ran the official-mode OTA check | Click 切换到官方服务器 / 获取激活码（重启生效）, wait for reboot, submit the NEW code |
| Console shows 设备 (1) but board cannot talk | Board still in local mode (`ws://:8000/`, empty token, `ready=0`) | Send `a` over serial; verify `token: 已设置` + `ready=1`, then `r` |
| No banner/`i` reply, every esptool reset mode fails | Board hung after a non-115200 esptool attempt | Physical USB power cycle 3-5 s; never use `--baud` again |
| Computer loses internet after joining the AP | Config-only AP has no uplink | Rejoin router Wi-Fi; use `http://<device-sta-ip>/` instead |
| STA-side portal returns 502 / AP disappeared | Config mode closed after official-mode boot | Expected; long-press A 2 s to reopen |
| Interrupted run: which step is next? | Linear workflow has no resume entry | Run `python3 scripts/status.py` |

## Resources

- `references/flashing-details.md` — **Python environment decision tree** (Miniconda /
  conda `alphapi-stem` / non-conda venv), firmware facts, exact URLs, browser security
  context, post-flash USB serial recheck, Wi-Fi/activation details and official doc URLs,
  troubleshooting detail, and links to the project's student/teacher guides.
- `scripts/preflight.py` — read-only check for environment, port, local flasher page,
  and existing backup files; prints the commands to use. It never writes to the board.
- `scripts/status.py` — **resume/state script**: detects the current stage (board,
  backup, firmware signature in flash, serial `i` state, STA portal, activation) and
  prints the next command. Read-only; start here for 继续完成未完成的任务.
- `references/offline-forensics.md` — read the 4 MB flash to a file and determine the
  firmware, version, NVS config and cached STA IP without relying on serial output;
  includes credential-masking rules.
- `VERSION`, `CHANGELOG.md` — version metadata for this skill package.
- Local upstream repository: `/Users/Think/Documents-Local/dev/AlphaPi-STEM-XIAOZHI`.
- Project docs: `kids-science/zero-for-beginners.md` section 9 (manual flashing,
  Wi-Fi/activation, five safety rules for adults) and 9.1 (what an AI Skill is, how to
  invoke this one, manual vs Skill), plus
  `kids-science/zero-for-beginners-teacher-guide.md` lesson 4 (activation causal chain,
  safety gates 7-11) and its ★ Skill专题 (definition, environment decision tree,
  structure, authoring steps, classroom use) in the lesson repository.
