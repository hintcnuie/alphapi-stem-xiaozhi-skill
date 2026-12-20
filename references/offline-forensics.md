# Offline forensics: determine board state without serial output

Use this when the USB serial is silent (this fork may hand UART0 to the N32
coprocessor while the app runs), when resuming an interrupted run, or when the
portal and the console disagree about activation. Everything here is **read-only**
with respect to the board: `read-flash` only copies flash to a local file.

## Hard constraints

- Use the dedicated Python env from Step 2 of `SKILL.md` (`alphapi-stem` conda env or a
  standalone venv), never `base` or system Python; **esptool at 115200 only, never
  `--baud`**. A faster baud leaves the chip unresponsive until a physical USB power
  cycle. The full 4 MB read takes ~110 s — wait for it.
- Use `/dev/cu.*`, never `/dev/tty.*`, no `sudo`. Keep exactly one board connected.
- Write dumps to a scratch directory, not the lesson repository.
- Mask any Wi-Fi password found in NVS in every output you produce.

## 1. Dump the whole flash

```bash
conda activate alphapi-stem   # or: source .venv-alphapi-stem/bin/activate
PORT=/dev/cu.usbmodemAlphaPi2
python -m esptool --port "$PORT" --chip esp32c3 \
  read-flash 0x0 0x400000 current_flash_4M.bin
wc -c current_flash_4M.bin   # must be exactly 4194304
```

A smaller read (e.g. `0x0 0x10000`) is enough for the partition table and bootloader.

## 2. Partition table tells which firmware is installed

```bash
xxd -s 32768 -l 320 current_flash_4M.bin     # 0x8000 partition table
```

| Layout | Meaning |
| --- | --- |
| `nvs` / `phy_init` / `factory` / `vfs` | MicroPython lesson firmware (backup state) |
| `nvs` / `otadata` / `app0` (0x10000, 3MB) / `spiffs` / `coredump` | Xiaozhi V2.4.16 Arduino/IDF firmware |

`0xE000` = `boot_app0` / otadata; `0x10000` app header starts with magic `0xe9`.
For a complete flash, `app0` should be mostly non-`0xFF` (field run: 80.2%),
and `spiffs` should contain data too. A valid table plus an empty `app0` means an
interrupted browser flash — re-run Steps 4-5 of `SKILL.md`.

Count differing 4 KB blocks against the backup to confirm a real reflash:

```bash
python3 - <<'PY'
a=open("current_flash_4M.bin","rb").read()
b=open("zero_backup_YYYYMMDD.bin","rb").read()
print(sum(1 for i in range(0,len(a),4096) if a[i:i+4096]!=b[i:i+4096]),"of",len(a)//4096,"blocks differ")
PY
```

## 3. Version and fork strings

```bash
strings current_flash_4M.bin | grep -iE "AlphaPi_Xiaozhi|V2\.4\.16|AlphaPi-XZ|tenclass|192\.168\.4\.1"
```

Expect `=== AlphaPi_Xiaozhi V2.4.16 (ESP32-C3) ===`, `V2.4.16 配置</h3>`,
`AlphaPi-XZ-<last 4 hex of MAC>`, `api.tenclass.net/xiaozhi/ota/`. An older
version string means a stale flasher HTML was used.

## 4. NVS configuration (0x9000, size 0x5000)

```bash
python3 - <<'PY'
import re
d=open("current_flash_4M.bin","rb").read()[0x9000:0xf000]
seen=[]
for m in re.finditer(rb"[ -~]{3,}", d):
    t=m.group().decode("ascii")
    if t not in seen: seen.append(t)
print("\n".join(seen))
PY
```

Keys seen on this fork:

| Namespace / key | Meaning |
| --- | --- |
| `xiaozhi`, `cfg`, `nvs.net80211` | app namespaces |
| `ap.ssid` | config AP, e.g. `AlphaPi-XZ-xxxx` (open network) |
| `sta.ssid`, `sta.pswd` | saved router Wi-Fi — **password is plaintext, mask it** |
| `WIFI_STA_DEF` | cached STA IP, e.g. `c0 a8 32 2a` = 192.168.50.42 |
| `actcode` | cached 6-digit code (`cfg/actcode`) — **not necessarily server-valid** |
| `actboot` | flag for "check activation after reboot" |
| `opmode`, `vol`, `dhcp_state` | mode, volume, DHCP state |
| `token`, `activated`, `mqtt`, `ws` | absent ⇒ no official token fetched yet |

The code and `actboot` alone do **not** prove activation. Confirm with serial `i`
(`token: 已设置`, `ready=1`) and the console device list.

## 5. Find the device on the LAN

```bash
arp -a | grep -i "<last 3 octets of MAC>"    # e.g. esp32c3-90fc70 (192.168.50.42)
ping -c 1 <device-sta-ip>
curl -s -m 10 -o /tmp/portal.html -w "HTTP %{http_code}\n" http://<device-sta-ip>/
grep -oE "当前模式: <b[^>]*>[^<]*|状态: <b[^>]*>[^<]*|激活码: <code>[0-9]+" /tmp/portal.html
```

`HTTP 200` gives the live portal without touching the computer's Wi-Fi. `HTTP 502`
means config mode is closed (normal after the official-mode boot); long-press **A**
2 s to reopen, or use the phone + `http://192.168.4.1/`.

## 6. Cross-check over USB serial (read-only commands only)

```bash
conda activate alphapi-stem   # or: source .venv-alphapi-stem/bin/activate
python -m serial.tools.miniterm /dev/cu.usbmodemAlphaPi2 115200   # Ctrl+] to exit
```

Send `i` for server info, `r` for a WebSocket reconnect, `a` for the OTA activation
recheck (writes the `actboot` flag and reboots — non-destructive). **Never send `F`.**
If the port is silent, fall back to sections 2-5 rather than resetting repeatedly.

## Completion signals

`[SRV] wss://api.tenclass.net:443/xiaozhi/v1/ (虾哥官方)` + `token: 已设置` +
`ready=1`, `[WS] 已连接` / `服务器 hello 握手成功 ✅`, console 设备管理 lists the
device, portal 已激活, and holding **C** yields a spoken reply.
