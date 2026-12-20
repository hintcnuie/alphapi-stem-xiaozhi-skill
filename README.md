# alphapi-stem-xiaozhi-skill

把 **Alpha Pi Zero / STEM**（ESP32-C3、4MB flash、三键 A/B/C、5×5 点阵、USB-C）刷成
[小智 AI](https://xiaozhi.me) 语音终端的 WorkBuddy Skill。

上游固件：[shj4588/AlphaPi-STEM-XIAOZHI](https://github.com/shj4588/AlphaPi-STEM-XIAOZHI) V2.4.16。

> 本 Skill 只适用于 Zero/STEM(C3)，**不适用于 Alpha Pi One S(S2)**。
> 当前版本：**v1.2.0**（版本管理：`VERSION`、`CHANGELOG.md`、git tag、GitHub Release）。

## 目录结构

| 路径 | 说明 |
| --- | --- |
| `SKILL.md` | 主文档：安全门槛、Agent 边界与断点续做、完整工作流、决策表 |
| `references/flashing-details.md` | 固件事实、URL、浏览器安全上下文、完整串口命令表、配网/激活细节、排障 |
| `references/offline-forensics.md` | 串口静默时的离线取证（分区表、版本串、NVS、STA IP）与脱敏约定 |
| `scripts/preflight.py` | 只读预检：串口、环境、刷机页、浏览器、备份文件 |
| `scripts/status.py` | **断点续做**：判断当前处于第几步并给出下一条命令 |
| `VERSION` / `CHANGELOG.md` | 版本元数据与变更记录 |

## 安装

把本仓库放到本机目录后，软链接到 WorkBuddy 的 skills 目录：

```bash
ln -s /path/to/alphapi-stem-xiaozhi-skill \
      ~/.workbuddy/skills/alphapi-stem-xiaozhi-skill
```

校验安装与版本：

```bash
readlink ~/.workbuddy/skills/alphapi-stem-xiaozhi-skill
grep '^version:' ~/.workbuddy/skills/alphapi-stem-xiaozhi-skill/SKILL.md
cat ~/.workbuddy/skills/alphapi-stem-xiaozhi-skill/VERSION
```

## 环境要求

- macOS；**浏览器刷机本身不需要本地 Python**，但备份/恢复/串口复检需要 esptool
- Python 环境按情况三选一（详见 `SKILL.md` Step 2 与 `references/flashing-details.md`）：
  - 没有 Python → 建议安装 **Miniconda**，再建专用环境 `alphapi-stem`；
  - 有 Python 且用 conda → 新建专用环境 `alphapi-stem`，**不要**用 base 或课程项目的 `alphapi`；
  - 有 Python 但没有 conda → 用 `venv` / `uv` 建独立环境 `.venv-alphapi-stem`。
  - 好处：依赖隔离、版本可复现、可随时删除回退、不污染 base 或系统 Python。
- Chrome 或 Edge（Web Serial）
- 本地刷机页 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
- 一根能传数据的 USB Type-C 线

> **本机绑定**：`SKILL.md`、`references/` 与脚本中的 `/Users/Think/...` 路径、
> 推荐专用环境 `alphapi-stem`、串口前缀均按一台工作站验证过。换机器需按实际环境调整，
> 并先运行 `status.py` 做校验。

## 使用

在 WorkBuddy 里说明"用这个 skill 把我的 AlphaPi STEAM 刷成小智 AI"即可触发；
断点续做或排障（验证码无效、已绑定但不能对话、串口静默等）同样会触发。

```bash
conda activate alphapi-stem                    # 或 source .venv-alphapi-stem/bin/activate
python3 scripts/status.py                      # 判断当前第几步、下一条命令
python3 scripts/preflight.py                   # 刷机前只读预检
python scripts/status.py                       # 在专用环境中运行，含串口 i 探测
```

## 安全约束速查

- esptool **只用 115200**，禁止 `--baud` 提速（会挂板，需物理断电重插）。
- **不要把电脑 Wi-Fi 切到设备热点** `AlphaPi-XZ-xxxx`（无外网出口）；板子连上路由器后
  直接用 `http://<设备STA IP>/` 打开同一个配置门户。
- 门户显示的 6 位激活码在"未配置（新设备）"模式下只是本地缓存，**不等于**
  xiaozhi.me 可接受的验证码；先切官方模式并等重启 OTA 实查。
- 烧录、点击 Web Serial、按住 C 说话、物理拔插 USB 都属于用户操作，Agent 不代劳。
- NVS 里含 WiFi 密码明文，输出与提交前需脱敏。

## 版本管理

`VERSION` 为当前版本；每次发布打 annotated tag 并创建 GitHub Release，变更写入
`CHANGELOG.md`。v1.0.0 是原始线性流程基线，v1.1.0 增加安全门槛、状态/续做工具、
STA 侧门户、激活因果链与完成验收清单；v1.2.0 增加 Python 环境决策树，并让
`preflight.py` / `status.py` 自动发现专用环境。

## 许可

Skill 文档与脚本按仓库许可发布；上游固件为 AGPL-3.0-only，请勿用于 One S。
