# Setup notes (an example Herdr v2 setup)

Long-form notes behind this repo: how the setup was built, versions, keybinds and gotchas.
Machine-specific (Ubuntu 26.04, GNOME Wayland); treat it as a worked example, not a requirement.
Written 2026-12-02. The [top-level README](../README.md) is the index.

## Versions
| Thing | Version | Where |
|---|---|---|
| Herdr app (v2) | 0.1.18 | `~/.local/bin/herdr-app`, `~/.local/share/herdr-app/`, config `~/.config/herdr-app/` |
| herdr-core (`hc`) | 0.1.23 | `~/.local/bin/{herdr-core,hc}`, config `~/.config/herdr-core/` |
| herdr-line (mod id `ccline`) | upstream commit `01e0a98` (shentry/herdr-line, 2026-11-25) | `~/.config/herdr-app/mods/ccline/` |

Remove v2: delete `~/.local/share/herdr-app`, the `herdr-app`/`herdr-core`/`hc` symlinks, `~/.config/herdr-app`, `~/.config/herdr-core`, the `.desktop` entries.

## Repo layout
- `v2/` — `keys.json`, `settings.json`, `layouts/main-line.json` (clone of shipped `main` with the herdr-line bar), `herdr-app.desktop`, `autostart/herdr-v2.desktop`, `icons/`.
- `v2/mods/agents-menu/` + `v2/bin/herdr-unread` — right-click "Mark Done" on an agent row (see below).
- `herdr-line/patches/` + `apply-patches.sh` — local patches to the third-party mod.

## Install v2 from scratch
1. `curl -fsSL https://releases.herdr.dev/app/install.sh | sh` (installs app + `hc`, no sudo). Read the script first.
2. Launch `herdr-app` once (creates `~/.config/herdr-app/`), then close it.
3. Copy `v2/keys.json`, `v2/settings.json`, `v2/layouts/main-line.json` into `~/.config/herdr-app/` (layouts into `layouts/`).
4. Icons: copy `v2/icons/herdr-app-<size>.png` to `~/.local/share/icons/hicolor/<size>x<size>/apps/herdr-app.png` (see "Icon").
5. herdr-line: `git clone https://github.com/shentry/herdr-line` at commit `01e0a98`, then
   `python3 scripts/install.py --apply --pi-agent-dir /some/throwaway --activate-layout main-line`
   (needs the personal layout first: `herdr-app do layout.clone '{"name":"main","as":"main-line"}'`; the repo's own `layouts/main-line.json` already has the bar wired in).
   Review `install.py` / `collector.py` before applying — the mod is trusted JS + a Python collector (no network calls as of this commit).
6. `bash herdr-line/apply-patches.sh` — applies all patches in order, then runs `herdr-app check`.
7. Optional: `v2/autostart/herdr-v2.desktop` -> `~/.config/autostart/` to start the app at login.

## Keybinds
All in `v2/keys.json` -> `global`. ("workspace" in older Herdr = "space" here.)
| action | key | v2 command |
|---|---|---|
| new / close / rename tab | alt+t / alt+w / alt+r | `tab.new` / `tab.close` / `tab.rename` |
| next / prev tab | alt+right / alt+left | `tab.next` / `tab.prev` (overrides default pane.go:right/left) |
| new / rename space | alt+n / alt+shift+r | `space.new` / `space.rename` |
| next / prev space | alt+down / alt+up | `space.next` / `space.prev` (overrides default agent.next/prev) |
| next / prev agent | alt+shift+down / alt+shift+up | `agent.next` / `agent.prev` |
| toggle sidebar | alt+b | `layout.toggle:sidebar` |
| help | alt+? | `app.help` |
Pane focus stays on alt+h/j/k/l (default). Sidebar width is layout px (default 240), set via a layout clone.
Editing `keys.json` makes the whole file "mine": new upstream default keys no longer merge in automatically.
Settings: `telemetry:false` in `settings.json` (off); everything else default.

## herdr-line patches (apply in this order)
| # | Patch | Why |
|---|---|---|
| 00 | `translate-zh-en` | UI strings are hardcoded Chinese. `collector.py`'s Chinese regex is left alone (it parses the `dcc` tool's output). |
| 1 | `claude-quota-from-claude-json` | Claude 5H/7D quota normally needs the `dcc` tool; this reads `cachedUsageUtilization` in `~/.claude.json` (kept fresh by the 10-min `claude -p "/usage"` cron). |
| 2 | `poll-focused-agent-first` | Upstream only polls the first 8 agents of a space; with 12 agents in one space the focused one was never polled (bar stuck on "waiting for first-turn context stats"). |
| 3 | `default-single-line` | Default preset = Line Classic, 1 line / 32px (matches the 0.1.21 sidebar footer). |
| 4 | `quota-bar-single-line` | Show the 5H progress bar in single-line mode too. |
| 5 | `timer-left` | "working m:ss" pill on the left (after cache), not the right. |
| 6 | `hide-cost-hard` | Never render the `~$` estimate (it only priced the last ~192 KB of the session log at API list prices). |
| 7 | `system-stats` | CPU / RAM / GPU pills (`/proc/stat`, `/proc/meminfo`, `nvidia-smi`), local spaces only; new `icons/{cpu,ram,gpu}.svg`; "CPU / RAM / GPU" segment toggle. |
| 8 | `quota-before-system` | Quota pill left of CPU. |
Re-run `apply-patches.sh` after any mod update (`install.py --replace` overwrites the files).
Dropped as redundant: `hide-cost-by-default` (it only changed the default segment flag).

## Gotchas learned
- **Don't edit `~/.config/herdr-app/shared.json` while the app runs** — it holds state in memory and rewrites the file (a cost-toggle edit was reverted). Change mod behaviour in mod code, or toggle in the UI. Mod config lives under `ccline.config` there.
- A saved herdr-line config (set by clicking a preset) overrides patched defaults.
- `herdr-app ls/status/shot/do` need a running window and must run **outside** Claude's sandbox (`dangerouslyDisableSandbox`) to reach the display/socket. A window with the right name is not proof a mod change worked: always `herdr-app check <mod dir>` + `herdr-app shot`.
- Closing the window keeps terminals alive in `hc`; closing a pane/tab/space kills its terminals.
- **Dock icon blank**: the installer ships only an SVG; GNOME's dash wanted PNGs in `hicolor/<size>x<size>/apps/` (like the other custom apps). Fixed by `v2/icons/`.
- GNOME Shell blocks `Introspect.GetWindows` / `Shell.Eval`, so the window's app_id can't be read from a script.
- Third-party v2 mods/layouts: ~2,100 listed at https://github.com/yigitkonur/awesome-herdr . Shortlist: herdr-automations, herdr-usage-limits, Danipulok/herdr-mods.
- Cost number math (for reference): `(in*1 + cache_read*0.1 + cache_write*1.25 + out*5) * price_per_Minput / 1e6`, price by family (Sonnet 3, Opus>=4.5 5, Haiku 1, Fable 10).
- Cache pill: `59:51 · 99% hit` = prompt-cache time left (1h TTL) and share of input tokens read from cache.

## Experiments (not part of the current setup)
- `cron/` — the Cron scheduler for agent runs, built on herdr-shepherd (installed 2026-12-02, core backend, systemd timer keeps the daemon up).

## Agents: right-click "Mark Done" (2026-12-08)
Herdr has no "mark unread". Done = finished while unviewed; viewing it makes it idle. Trick: programs report status via OSC 7501,
so `herdr-unread <t>` writes `working` then `done` (`ESC ] 7501 ; state=done:app=claude-code ESC \`) to the agent's pty
(`/proc/<pid>/fd/0` of `herdr-core get <t>`). A bare `done` isn't enough; the app needs a working turn first.
- `v2/mods/agents-menu/` is a clone of the shipped `agents` mod plus a right-click popup on rows. If the agent is the open one,
  focus moves to the next agent (`agent.next`) first, since the focused agent counts as seen. Local agents only.
- Install: copy to `~/.config/herdr-app/mods/agents-menu/`, copy `v2/bin/herdr-unread` to `~/.local/bin/` (chmod +x);
  `layouts/main-line.json` already points the Agents block at `agents-menu`. Then `herdr-app check agents-menu`.
- Revert: set that block's `"mod"` back to `"agents"`.

## Tab name follows `cd` (shell hook)
The tab renames itself to the directory's basename whenever you `cd`. This is not a Herdr feature: it is a `PROMPT_COMMAND` hook in `~/.bashrc`, kept here as `v2/bin/herdr-tab-title.sh`.
- Only active inside a Herdr terminal (`$HC_TERMINAL_ID` set) and when `herdr-app` is on the PATH.
- Runs before each prompt, but does nothing unless `$PWD` changed. Name = `${PWD##*/}`; `~` for `$HOME`, `/` for the root.
- Finds the tab via `herdr-app ls` (the one whose terminals contain `$HC_TERMINAL_ID`), then `herdr-app do tab.rename --id <tab> --name <name>`, in a backgrounded subshell so the prompt isn't delayed.
- Install: append `source /path/to/v2/bin/herdr-tab-title.sh` to `~/.bashrc` (bash only; zsh would need a `chpwd` hook instead).
- Side effect: manual renames (alt+r) get overwritten at the next `cd`. After a reboot new shells start in `~`, which is why `hc-claude-resume` has to rename tabs back.
