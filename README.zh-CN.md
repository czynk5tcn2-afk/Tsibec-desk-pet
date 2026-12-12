# Tsibec-desk-pet · 薰子桌宠

[English](README.md)

一个轻量的 macOS 二次元桌宠，你学习的时候她就待在屏幕上，顺便帮你盯着 AI 额度（Claude、Codex，或者你自己接进来的任何来源）。

![薰子桌宠：吃蛋糕、看书、额度提醒](docs/screenshot.png)

**下载：**[薰子 macOS 版（Apple 芯片或 Intel，macOS 13 及以上）](https://github.com/czynk5tcn2-afk/Tsibec-desk-pet/releases/latest)。解压后把 `薰子.app` 拖进「应用程序」。这个 App 没有经过苹果公证，第一次打开被拦的话，去「系统设置 > 隐私与安全性」点「仍要打开」。

## 功能

- **置顶、可点穿**：无边框透明窗口，浮在所有窗口上面。哪里都能拖着挪位置；点到透明的地方会直接点到下面的 App。
- **GPU 驱动的动作**：呼吸、眨眼，头发和裙子分 36 条随风摆，蹦跳时有压扁拉伸，拖着走会按弹簧物理晃，头会跟着鼠标歪，白天飘花瓣，晚上有星星。
- **能互动**：单击打招呼或摸头；右键菜单可以喂蛋糕、一起看书、睡午觉。
- **番茄钟学习模式**：25 / 50 分钟计时，她陪你一起看书，到点提醒你休息，还会记下当天完成了几轮。
- **四个形象**：右键「形象」可以在薰子和 Claude、GPT、Gemini 三个娘化形象之间切换，切换时会转一圈并自我介绍。三个 AI 形象各只有一套衣服。

  <img src="docs/looks.png" width="420" alt="四个形象：薰子、Claude、GPT、Gemini">
- **白天和夜晚**：按你设的时间在白天的衣服和睡衣之间切换，换装时转一圈，闲着会自动睡觉。
- **AI 额度提醒**：Claude 或 Codex 的 5 小时 / 每周额度一有变化就冒泡提醒，右键「查额度」可以看汇总。每 5 分钟查一次本机 Codex，不用开着对话。
- **很省资源**：约 20 MB 内存，CPU 占用不到 1%（动画跑在 Core Animation 上）。菜单里还有低功耗模式。

## 从源码构建

需要 macOS 13 及以上和 Xcode 命令行工具（`xcode-select --install`）。

```bash
git clone https://github.com/czynk5tcn2-afk/Tsibec-desk-pet.git
cd Tsibec-desk-pet
./build.sh install
```

会装到 `~/Applications/薰子.app` 并打开，菜单栏会多一个 `✿` 图标，里面的功能和右键桌宠一样。想开机自启可以在菜单里打开。

## 额度数据从哪来

默认只读你电脑上的本地文件、查询本机的 Codex 命令行，**什么都不上传**。要用登录凭据去查的方式默认关闭，得你自己手动打开。

| 来源 | 怎么设置 | 需要什么 |
|---|---|---|
| **Codex（实时）** | 自动。每 5 分钟跑一次本机 `codex app-server`（不花 token，不碰凭据）；在右键「额度来源」里开关。 | 装了 Codex 命令行或 ChatGPT 桌面版 |
| **Codex（会话日志）** | 自动兜底。实时查不到时读本机 `~/.codex/sessions/` 里的日志。 | 至少跑过一次 Codex 会话 |
| **Claude（状态栏钩子）** | 在 `~/.claude/settings.json` 里加 `"statusLine": {"type": "command", "command": "/path/to/Tsibec-desk-pet/extras/claude-statusline.sh"}`。 | Claude Pro/Max + Claude Code 命令行（要装 `jq`） |
| **Claude（Claude Usage Tracker）** | 自动。装开源的 [Claude Usage Tracker](https://github.com/hamed-elfayome/Claude-Usage-Tracker)，打开它的状态栏缓存（`~/.claude/.statusline-usage-cache`）。 | 适合用 Claude 桌面版的人 |
| **Claude（实时接口，默认关）** | 右键「额度来源」→「实时查询 Claude」。读本机 Claude Code 的登录凭据，每 5 分钟查一次用量。用的是没公开文档的接口，介意就别开。 | 本机登录过 Claude Code |
| **任何自定义工具** | 按 `docs/额度来源.md` 往 `~/.pet-quota/<名字>.json` 写一个小 JSON 文件。 | 能用脚本拿到用量 |

## 自定义

- **换角色图**：替换 `Resources/frames/` 里的 8 张透明 PNG（`day_` / `night_` × `idle`、`blink`、`read`、`hold`），尺寸保持一致、脚的位置对齐。白底图可以用 `tools/cutout.py` 抠图。改完重新跑 `./build.sh install`。
- **加一个形象**：在 `Sources/main.swift` 的 `Skin` 里加一项，把 `<名字>_idle.png` 和 `<名字>_blink.png`（和其他图同样形状）放进 `Resources/frames/`；`_read` / `_hold` 可以不放，会用 `_idle` 代替。Claude / GPT / Gemini 的图是怎么从三视图里切出来的，可以看 `tools/skin-cutout.py` 和 `tools/skin-frames.py`。
- **改台词**：在 `Sources/main.swift` 里搜 `lines`。
- **AI 助手**：改代码前先读 [AGENTS.md](AGENTS.md)。

## 许可和美术声明

- 代码以 [MIT 许可](LICENSE) 开源。
- **角色和美术不在 MIT 许可范围内。**和栗薰子是《薰香花朵凛然绽放》（三香见 / 讲谈社）里的角色。自带的立绘是 AI 生成的同人图，仅供个人学习，不能商用。和作者、出版社、动画公司都没有关系。版权方要求的话，开个 issue，马上删。
- 如果要再分发，请换成原创立绘。
