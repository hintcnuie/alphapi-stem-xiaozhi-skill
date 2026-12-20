---
name: alphapi-stem-xiaozhi-skill
description: 把 Alpha Pi Zero / STEM（三键 5×5 点阵 ESP32-C3 板，用户有时写作 STEAM）刷成小智 AI 语音助手的完整操作流程；当用户说"豆包/workbuddy，请使用这个skill，帮我把我的AlphaPi STEAM 刷成小智AI"、要求备份或恢复 Zero 固件、检查 Type-C 数据线与串口、刷后 USB 串口复检、手机连板子热点配 WiFi、官方小智 AI 激活/绑定、或使用 shj4588 AlphaPi-STEM-XIAOZHI V2.4.16 网页刷机工具时触发。仅用于 Zero/STEM(C3)，禁止用于 One S(S2)。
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
   conda `base` environment or system Python; use the project environment `alphapi`.
6. Run the browser flasher from a local file, `localhost`, or HTTPS. A plain remote
   HTTP page cannot use Web Serial. Do not tell the user an online flasher URL exists —
   the upstream repository has no GitHub Pages site.
7. Never claim the device is activated until the console device list shows it AND the
   portal/serial reports activation. Local server mode needs no official activation;
   do not make the user obtain a Xiaozhi code for a local-only setup.

## Workflow

### Step 0 — Identify the board

- Ask the user to look at the hardware: 5×5 dot matrix + A/B/C keys + USB-C port;
  the back of the board is printed `AlphaPi STEM v1.05`. That is Zero/STEM.
- Run `ls /dev/cu.usbmodemAlphaPi*`. A path containing `AlphaPi2` indicates Zero.
  A path containing `AlphaPi_ONES2` indicates One S — stop immediately.
- Optionally confirm the chip with `python -m esptool --port <port> --chip esp32c3 chip-id`
  inside the `alphapi` environment. A C3 chip ID confirms the board family.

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
- Activate the environment: `source /opt/anaconda3/etc/profile.d/conda.sh && conda activate alphapi`.
- If `python -m esptool` reports `No module named esptool`, stop and ask the user to
  prepare the project environment from the project README. Do not install into `base`.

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

### Step 6 — Post-flash USB recheck (read-only)

- Only after the flasher logs "烧录完成" may the cable be touched. Keep the USB data
  cable connected; close the browser's serial connection first so the port is free.
- Re-run `ls /dev/cu.usbmodemAlphaPi*`. The port must still be
  `/dev/cu.usbmodemAlphaPi2`. If it vanished, replug once (allowed now) and retry.
- Open a 115200 serial monitor inside `alphapi` (pyserial 3.5 is available):

  ```bash
  source /opt/anaconda3/etc/profile.d/conda.sh && conda activate alphapi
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

### Step 7 — Connect the phone to the board's own Wi-Fi and add the router Wi-Fi

This fork uses AP SSID `AlphaPi-XZ-xxxx` (derived from the MAC), **not** the upstream
generic `Xiaozhi-XXXX`. It is an open network with no password.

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

1. In the portal **激活** fieldset, from local mode click
   **切换到官方服务器 / 获取激活码（重启生效）**. If already in official mode,
   click **重启并联网核对激活状态（约 15 秒）** instead. The button writes a flag
   and reboots; TLS cannot run while the AP portal is up, so the OTA check happens
   after reboot in pure STA mode.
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

### Step 9 — Final smoke test

- Hold key **C**, speak, release, listen for the reply. Check serial for `[WS]`
  connection and, in official mode, successful OTA/token lines.
- Local server mode: confirm `ws://<host>:8000/xiaozhi/v1/` in the portal **服务器**
  block; no activation is involved. Media library on port 8100 is a separate service.

### Step 10 — Restore the MicroPython backup (only on explicit request)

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

## Resources

- `references/flashing-details.md` — firmware facts, exact URLs, browser security context,
  post-flash USB serial recheck, Wi-Fi/activation details and official doc URLs,
  troubleshooting detail, and links to the project's student/teacher guides.
- `scripts/preflight.py` — read-only check for environment, port, local flasher page,
  and existing backup files; prints the commands to use. It never writes to the board.
- Local upstream repository: `/Users/Think/Documents-Local/dev/AlphaPi-STEM-XIAOZHI`.
- Project docs: `kids-science/zero-for-beginners.md` section 9 (manual flashing) and 9.1
  (what an AI Skill is, how to invoke this one, manual vs Skill), plus
  `kids-science/zero-for-beginners-teacher-guide.md` lesson 4 and its ★ Skill专题
  (definition, structure, authoring steps, classroom use) in the lesson repository.
