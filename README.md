# alphapi-stem-xiaozhi-skill

把 **Alpha Pi Zero / STEM**（ESP32-C3、4MB flash、三键 A/B/C、5×5 点阵、USB-C）刷成
[小智 AI](https://xiaozhi.me) 语音终端的 WorkBuddy Skill。

上游固件：[shj4588/AlphaPi-STEM-XIAOZHI](https://github.com/shj4588/AlphaPi-STEM-XIAOZHI) V2.4.16。

> 注意：本 Skill 只适用于 Zero/STEM(C3)，**不适用于 Alpha Pi One S(S2)**。

## 目录结构

| 路径 | 说明 |
| --- | --- |
| `SKILL.md` | Skill 主文档：安全门槛、完整工作流、决策表 |
| `references/flashing-details.md` | 固件事实、URL、浏览器安全上下文、配网与激活细节、排障 |
| `scripts/preflight.py` | 只读预检脚本，检查串口、环境、刷机页、备份文件 |

## 安装

把本仓库放到本机目录后，软链接到 WorkBuddy 的 skills 目录：

```bash
ln -s /path/to/alphapi-stem-xiaozhi-skill \
      ~/.workbuddy/skills/alphapi-stem-xiaozhi-skill
```

## 环境要求

- macOS；Python 环境 `alphapi`（含 esptool、pyserial）
- Chrome 或 Edge（Web Serial）
- 本地刷机页 `AlphaPi_Xiaozhi_Flasher_V2.4.16.html`
- 一根能传数据的 USB Type-C 线

`SKILL.md` 与 `references/` 中的 `/Users/Think/...` 为本机绝对路径示例，
在其他机器上使用时需按实际环境调整。

## 使用

在 WorkBuddy 里说明"用这个 skill 把我的 AlphaPi STEAM 刷成小智 AI"即可触发；
也可以直接运行只读预检：

```bash
python3 scripts/preflight.py
```

## 许可

Skill 文档与脚本按仓库许可发布；上游固件为 AGPL-3.0-only，请勿用于 One S。
