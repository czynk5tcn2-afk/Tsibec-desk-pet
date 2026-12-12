# Assistant Developer Guide (`desktop-pet`)

This is a standalone macOS desktop companion app: a borderless transparent window floating on top of other windows, built in Swift + AppKit + Core Animation inside a single `Sources/main.swift` file with zero third-party dependencies.

## Build & Install

```bash
./build.sh install
```

Builds into `build/`, copies the `.app` bundle to `~/Applications/`, and relaunches it. Increment `VERSION` after code changes.

## Project Structure

- `Sources/main.swift`: All application logic (`Pet` window/animation/menu, `QuotaWatcher` CSV reader, `CodexWatcher` session log reader, `FolderWatcher` for `~/.pet-quota/` and Claude Usage Tracker cache, `LiveFetcher` 5-minute background poller, `BubbleView` speech bubble).
- `Resources/frames/`: Kaoruko's 8 transparent PNG frames (`day_` / `night_` × `idle`, `blink`, `read`, `hold`), plus `claude_`, `gpt_`, `gemini_` × `idle`, `blink` for the other looks (540×842, same aspect, bottom-aligned feet). A look without `read` / `hold` uses `idle`.
- Looks (`Skin` enum, `Prefs.skin`, the right-click Look submenu): only Kaoruko changes outfits; other looks follow the day/night schedule silently (petals vs stars) and hide the outfit menu items. `changeSkin(to:)` swaps frames mid-spin. Debug command `skin:<kaoruko|claude|gpt|gemini>`.
- `tools/skin-cutout.py` / `tools/skin-frames.py`: how the three AI looks were cut from front views of three-view sheets and given closed-eye blink frames.
- `tools/cutout.py`: Removes white backgrounds from character sprites (requires Pillow, numpy, scipy).
- `extras/claude-statusline.sh`: Claude Code statusline hook writing official `rate_limits` into `~/.pet-quota/claude.json`.
- `docs/额度来源.md`: Generic JSON schema for adding new quota providers.
- Preferences are stored in `UserDefaults` (position, scale, quiet mode, alert thresholds, outfit schedule).

## Quota Sources

- **Codex Live Query** (`LiveFetcher`, `liveCodex` enabled by default): Spawns local `codex app-server` every 5 minutes via JSON-RPC (`initialize`, `initialized`, `account/rateLimits/read`) and writes `~/.pet-quota/codex.json`. Zero token usage and no credential access.
- **Codex Session Logs**: Reads the latest `token_count` event's `rate_limits` (`primary` = 5h, `secondary` = weekly) from `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` (last 4 days, tail 256 KB).
- **Claude Usage Tracker**: Reads `~/.claude/.statusline-usage-cache` when updated within the last 15 minutes.
- **Claude Live Query** (`liveClaude`, **disabled by default**): Reads local Claude Code credentials to call `api.anthropic.com/api/oauth/usage` and writes `~/.pet-quota/claude.json`. Never refreshes expired tokens automatically.
- **Generic Folder (`~/.pet-quota/*.json`)**: Any JSON matching `docs/额度来源.md`. Files named `Claude` updated within 6 hours take precedence over CSV logs.
- **Quota Log CSV**: Optional CSV path (e.g., `~/.claude/quota-log.csv`), configurable via `defaults write <bundle-id> csvPath <path>`.
- Do not add credential-reading, undocumented API calls, or network uploads without keeping them opt-in and off by default.

## Debug Interface (No Screen Recording Permission Needed)

A built-in debug command pipe is disabled by default:

1. Enable `debug` in `UserDefaults` and relaunch the app.
2. Write one or more action names to the app's cache `cmd` file (`greet`, `skin:<name>`, `pat`, `cake`, `read`, `nap`, `day`, `night`, `quota`, `chat`, `study`, `studydone`, `autonap`, `fakequota`, `hop`, `spin`, `fidget`, `petal`, `twinkle`, `swing`, `codexpoll`, `folderpoll`, `livepoll`).
3. Use `snap:<name>` or `snap:<name>@0.3` to render the window onto a dark backdrop PNG plus a `.txt` state dump for automated verification.

## Animation Architecture

Everything runs on Core Animation layers for <1% CPU and ~20 MB RAM. Avoid per-frame CPU bitmap redraws:

- Nested layers keep motions independent: `mover` (hops, squash/stretch, outfit spin) -> `swing` (60 fps drag spring) -> `lean` (cursor tilt / sleep droop) -> `body` (breathing).
- Hair/skirt wind effect slices the sprite into 36 horizontal strips sharing one backing image, applying a phase-shifted sine wave down the torso/skirt with 1pt overlap to prevent seams.
- Speech bubbles animate text reveal using transparent placeholders so layout never jumps, expanding upward from the feet.
- Click-through hit-testing checks image alpha under the cursor and bubble bounds.
