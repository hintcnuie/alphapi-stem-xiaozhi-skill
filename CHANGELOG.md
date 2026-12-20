# Changelog

Versions are managed as annotated git tags + GitHub Releases; `VERSION` holds the
current one. All dates are in the Asia/Shanghai timezone.

## [1.2.0] — 2026-12-20

### Added
- **Python environment decision tree** in `SKILL.md` Step 2 and
  `references/flashing-details.md`: no Python → recommend installing Miniconda and
  creating `alphapi-stem`; Python + conda → create a NEW dedicated `alphapi-stem` env
  (never `base`, system Python, or the lesson project's `alphapi`); Python without
  conda → `venv` / `uv` env `.venv-alphapi-stem`. Includes the benefits to tell users
  (isolation, reproducibility, reversibility, avoiding the earlier `cryptography/cffi`
  conflict) and the note that conda env names cannot contain spaces.
- Decision-table rows for missing Python, missing conda and missing esptool.

### Changed
- Safety gate 5, agent boundaries, Step 0/6/10 and offline-forensics now refer to the
  dedicated environment instead of the hard-coded lesson `alphapi` env.
- `preflight.py` and `status.py` discover the dedicated env automatically (conda
  `alphapi-stem` in common install locations, local `.venv-alphapi-stem`, with the old
  `alphapi` path kept only as a legacy fallback) and print activation instructions.
- `README.md` environment requirements and version metadata updated.

## [1.1.0] — 2026-12-20

Improvements from a complete field run: flash → Wi-Fi → console binding → first
conversation. The original v1.0.0 content was factually accurate (version banner,
`AlphaPi-XZ-` SSID, partition layout, portal button labels, OTA URL all verified);
what was missing was the **resume / troubleshooting / human-handoff** layer.

### Added
- `SKILL.md` frontmatter `version` and resume/troubleshooting trigger words
  (继续完成未完成的任务, 验证码无效, 已绑定但不能对话, 串口静默, 断网 …).
- **Agent boundaries, resume and version** chapter: what the agent can do read-only,
  what the user must click/press, and a state → next-step routing table.
- `scripts/status.py` — read-only resume/state script (ports, env, flasher, backups,
  serial `i`, STA IP via ARP, portal state) that prints the current stage and next
  command. Optional `--flash` for the 64 KB partition-table signature.
- `references/offline-forensics.md` — determine firmware/version/NVS/cached STA IP
  from a 4 MB flash dump when the USB serial is silent.
- STA-side portal `http://<device-sta-ip>/` as the preferred config entry point.
- Full V2.4.16 serial command table (`o/l/a/i/h/1/0/w/s/r/F/v`), boot banner key
  map, and a Step 9 **completion checklist**.
- `VERSION`, this `CHANGELOG.md`, and version metadata in `SKILL.md`/`README.md`.

### Changed
- Step 8 now spells out the causal chain: a portal code in `未配置（新设备）` mode
  is a cached `cfg/actcode` and is **not** accepted by xiaozhi.me; official-mode
  switch + rebooted OTA check must come first.
- New Step 8.7 covers the reverse mismatch (console shows 设备 (1), board still
  `ws://:8000/` with empty token): send `a`, then `r`.
- Step 5 states the Web Serial hand-off explicitly; Step 6 gained a silent-serial
  fallback; Step 7 gained the STA portal; Decision table gained 6 rows.
- `preflight.py` now checks for Chrome/Edge and prints the hard rules.

### Safety
- **115200 only** — never pass `--baud` to esptool; a faster baud hangs the chip until
  a physical USB power cycle (observed with 921600).
- **Never move the computer's Wi-Fi onto `AlphaPi-XZ-xxxx`** (config-only AP, no
  uplink); doing so disconnected the user during the field run.
- NVS contains the Wi-Fi password in plaintext: mask credentials in replies, logs
  and commits.
- `F` (factory reset) remains forbidden unless explicitly requested.

## [1.0.0] — 2026-12-20

Original baseline: linear 10-step workflow, safety gates, decision table,
`references/flashing-details.md`, and `scripts/preflight.py`.
