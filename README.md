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

### 一句话触发

在 WorkBuddy 里直接说：

> 豆包/workbuddy，请使用这个 skill，帮我把我的 AlphaPi STEAM 刷成小智 AI

断点续做（"继续完成未完成的任务"）或排障（验证码无效、已绑定但不能对话、串口静默等）
同样会触发。Agent 每次动手前会先跑只读脚本确认当前进度：

```bash
conda activate alphapi-stem                    # 或 source .venv-alphapi-stem/bin/activate
python3 scripts/status.py                      # 判断当前第几步、下一条命令
python3 scripts/preflight.py                   # 刷机前只读预检
python scripts/status.py                       # 在专用环境中运行，含串口 i 探测
```

### 整体流程速览（刷机 + 激活）

从一块出厂 MicroPython 的 Zero，到能对话的小智 AI，一共九步。第 1～3、5、9 步由 Agent
引导并复述确认；浏览器、手机和官网上的动作需要你亲自点。

| 步骤 | 做什么 | 谁来做 | 关键点 |
| --- | --- | --- | --- |
| 1 认板认线 | 看外观（三键点阵），`ls /dev/cu.usbmodemAlphaPi*` 看到 `AlphaPi2`；确认是数据线 | Agent 查、你确认 | 出现 `AlphaPi_ONES2` 立刻停手；充电线只会亮灯、不出串口 |
| 2 备环境 | 无 Python 装 Miniconda，建专用环境 `alphapi-stem` 并装 esptool | Agent 引导 | 不装进 base / 系统 Python，也不复用课程的 `alphapi` |
| 3 备份 | `read-flash 0x0 0x400000` 存成 `zero_backup_日期.bin`，核对 4,194,304 字节 | Agent | 这是刷回 MicroPython 的唯一退路，文件名要记牢 |
| 4 网页刷机 | Chrome/Edge 打开本地 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`，选串口、115200、分文件烧录，点「开始烧录」 | **你点** | 固件已内嵌，不用另找 `.bin`；不勾「擦除整片」；写入时绝不拔线 |
| 5 刷后复检 | 串口看启动横幅 `AlphaPi_Xiaozhi V2.4.16` | Agent | 从此没有 MicroPython REPL，旧脚本不能再推 |
| 6 配网 | 手机连 `AlphaPi-XZ-xxxx`，或电脑开 `http://<板子IP>/`，填 2.4GHz Wi-Fi 保存重启 | **你填** | 只支持 2.4GHz；别把电脑 Wi-Fi 切到设备热点（无外网） |
| 7 官方激活 | 门户点「切换到官方服务器 / 获取激活码」→ 重启 → 拿**新**激活码 → `xiaozhi.me` 控制台 → 添加设备 → 填 6 位码 | **你点** | 6 位码由官方服务器签发；旧码 / 本地缓存码无效，必须切官方模式重启后再用新码 |
| 8 验收 | 控制台列出设备、门户显示「已激活」、按住 **C** 说话有回应 | **你按** | 三者都满足才算成功 |
| 9 恢复（按需） | `write-flash 0x0 zero_backup_日期.bin` 写回备份 | Agent 引导、你确认 | 会清空 `main.py` 和声音卡片，课后要重推 |

**为什么有几下不能替你做**：连接串口、点「开始烧录」、在 `xiaozhi.me` 添加设备、按住 C 说话、
物理拔插 USB，都是 Web Serial 弹窗或真人动作。Agent 只会打开页面、备好命令和确认清单，
最后一下必须由你点；写操作前也会停下来等你点头。

**三个最常踩的坑**：① 拿门户上的旧激活码去官网 → `验证码无效`，要先切官方模式重启拿新码；
② 官网显示设备 (1) 但板子不说话 → 板子还在本地模式，串口发 `a` 重查；
③ 刷完推 Python 程序失败 → 已无 REPL，先按第 9 步写回备份。完整细节见 `SKILL.md` 与
`references/flashing-details.md`，中途卡住先跑 `scripts/status.py` 看下一步。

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
