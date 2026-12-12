# Tsibec-desk-pet · Kaoruko Desktop Pet

[中文](README.zh-CN.md)

A lightweight macOS anime desktop companion that sits on your screen while you study and keeps an eye on your AI usage limits (Claude, Codex, or any custom provider you plug in).

![Kaoruko desktop companion: cake, reading, and quota alerts](docs/screenshot.png)

**Download:** [Kaoruko for macOS (Apple Silicon or Intel, macOS 13+)](https://github.com/czynk5tcn2-afk/Tsibec-desk-pet/releases/latest). Unzip it and drag `薰子.app` into Applications. The app is not notarized, so the first time macOS blocks it, open **System Settings > Privacy & Security** and click **Open Anyway**.

## Features

- **Always-on-top & Click-through**: Borderless transparent window floating above all windows. Drag anywhere to reposition; clicks on transparent pixels pass straight through to apps underneath.
- **GPU-driven Motion**: Breathing, blinking, 36-strip wind sway on hair and skirt, squash-and-stretch hops, spring-physics swing while dragging, cursor-aware head tilts, daytime petals, and night stars.
- **Interactive**: Click to say hello or pat her head; right-click menu to feed cake, read together, or take a nap.
- **Pomodoro Study Mode**: 25 / 50-minute study timer where she reads alongside you, reminds you to rest, and tracks completed daily sessions.
- **Four Looks**: Right-click -> 形象 switches between Kaoruko and anime-girl versions of Claude, GPT and Gemini, with a spin and a short self-introduction. The three AI looks have one outfit each.

  <img src="docs/looks.png" width="420" alt="The four looks: Kaoruko, Claude, GPT and Gemini">
- **Day & Night Routine**: Switches between daytime outfit and nightwear on a configurable schedule, with a spin animation and auto-nap when idle.
- **AI Quota Alerts**: Bubble alerts whenever Claude or Codex 5-hour / weekly usage limits shift, plus a quick "Check Quotas" summary in the right-click menu. Polls local Codex every 5 minutes without requiring an open chat session.
- **Tiny Footprint**: ~20 MB RAM and <1% CPU (animations run on Core Animation). Includes a Low-Power mode in the menu.

## Build from Source

Requires macOS 13+ and Xcode Command Line Tools (`xcode-select --install`).

```bash
git clone https://github.com/czynk5tcn2-afk/Tsibec-desk-pet.git
cd Tsibec-desk-pet
./build.sh install
```

Installs to `~/Applications/薰子.app` and launches it, adding a `✿` icon to the macOS menu bar with the same actions as right-clicking the pet. Enable launch-at-login from the menu if desired.

## Quota Data Sources

By default, the app only reads local files on your machine and queries the local Codex CLI—**nothing is uploaded**. Credential-based polling is disabled by default and requires explicit opt-in.

| Source | Setup | Requirement |
|---|---|---|
| **Codex (Live)** | Automatic. Runs local `codex app-server` every 5 minutes (no token cost, no credentials touched); toggle in right-click -> Quota Sources. | Codex CLI or ChatGPT desktop app installed |
| **Codex (Session Logs)** | Automatic fallback. Reads local `~/.codex/sessions/` logs when live query is unavailable. | At least one Codex session run |
| **Claude (Statusline Hook)** | Add `"statusLine": {"type": "command", "command": "/path/to/Tsibec-desk-pet/extras/claude-statusline.sh"}` to `~/.claude/settings.json`. | Claude Pro/Max + Claude Code CLI (`jq` required) |
| **Claude (Claude Usage Tracker)** | Automatic. Install open-source [Claude Usage Tracker](https://github.com/hamed-elfayome/Claude-Usage-Tracker) and enable its Statusline cache (`~/.claude/.statusline-usage-cache`). | Useful for Claude Desktop users |
| **Claude (Live API, off by default)** | Right-click -> Quota Sources -> Live Claude Query. Reads local Claude Code credentials to poll usage every 5 minutes. Uses an undocumented endpoint; leave off if you prefer. | Signed into Claude Code locally |
| **Any Custom Tool** | Write a small JSON file into `~/.pet-quota/<name>.json` following `docs/额度来源.md`. | Scriptable usage source |

## Customization

- **Swap Character Art**: Replace the 8 transparent PNGs in `Resources/frames/` (`day_` / `night_` × `idle`, `blink`, `read`, `hold`) keeping matching dimensions and aligned feet. White-background images can be matted with `tools/cutout.py`. Re-run `./build.sh install`.
- **Add a Look**: Add a case to `Skin` in `Sources/main.swift` and drop `<name>_idle.png` and `<name>_blink.png` (same shape as the others) into `Resources/frames/`; `_read` / `_hold` are optional and fall back to `_idle`. `tools/skin-cutout.py` and `tools/skin-frames.py` show how the Claude / GPT / Gemini frames were cut from three-view sheets.
- **Edit Dialogue**: Search for `lines` in `Sources/main.swift`.
- **AI Assistants**: Read [AGENTS.md](AGENTS.md) before modifying code.

## License & Art Notice

- Code is open-sourced under the [MIT License](LICENSE).
- **Character and artwork are NOT covered by the MIT License.** Kaoruko Waguri is a character from *The Fragrant Flower Blooms with Dignity* (*Kaoru Hana wa Rin to Saku*, Saka Mikami / Kodansha). The bundled sprites are AI-generated fan art for personal study only and must not be used commercially. No affiliation with the author, publisher, or studio is implied. Please open an issue for immediate removal if requested by the rights holder.
- Replace the sprite set with original artwork if redistributing.
