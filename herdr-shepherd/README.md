# herdr-shepherd (scheduled agent sessions) — installed 2026-12-02

Runs agents/scripts on a schedule (heartbeats, cron routines) as visible tabs in a `scheduled` space of herdr v2.
Upstream: https://github.com/mikedclarke/herdr-shepherd (MIT, v0.11.2 at install).

## Install (what was done)
1. `curl` the upstream `scripts/install.sh`, read it, run with `INSTALL_DIR=~/.local/bin` (downloads the release tarball, verifies SHA256SUMS).
2. `~/.config/herdr-shepherd/config.toml` -> `backend = "core"` (copy here: `config.toml`).
3. `HC_TERMINAL_SOCKET=/run/user/1000/herdr-core/default.sock herdr-shepherd start` — runs the daemon in a kept core terminal named `shepherd` (`hc attach shepherd`, `hc read shepherd --lines 200`).
4. Autostart: systemd user timer `herdr-shepherd-start.timer` (60 s after login, then every 5 min) runs `herdr-shepherd start`, which is idempotent. Files here; install to `~/.config/systemd/user/`, then `systemctl --user enable --now herdr-shepherd-start.timer`.

## Use
Actions are TOML files in `~/.config/herdr-shepherd/actions/`. `herdr-shepherd list|status|start`.

## Caveats
- Agent runs open a tab through herdr-app, so the app window must be open; scripts run without it.
- Unattended `claude` runs need the tools they use pre-allowed in settings, otherwise the tab sits `blocked`.
## Board window (installed)
Upstream `mods/shepherd/` copied to `~/.config/herdr-app/mods/shepherd` (copy in `mod-board/`), checked with `herdr-app check`. Opens with **alt-s** (`"alt-s": "mod.open:shepherd"` in `keys.json` `global`; same key or Esc closes it). Lists actions, Enable/Pause, Run, New action. It only calls the `herdr-shepherd` CLI.

## Actions
- `actions.example/weekly-routine.toml`: example routine (Mondays 05:00, runs a prompt/skill in a project directory). Copy it to `~/.config/herdr-shepherd/actions/` and edit. Needs herdr-app open at that time.

## Side panel + top-bar button
`v2/patches/shepherd-side-panel.py` (idempotent) makes the board a side panel like Files/Changes: it adds a `shepherd` block to the `panel-body` stack in `layouts/main-line.json` (backup `main-line.json.bak-pre-shepherd`), creates `mods/tabs-shepherd` (a copy of the built-in `tabs` mod with a **Shepherd** button, icon `mods/shepherd/clock.svg`) and points the layout's top bar at it, and patches the board mod to always use its narrow layout when it runs as a panel (the measured width is in physical px, so the wide table was squeezed). `alt-s` still opens the wide overlay window. Because it works on a copy, a herdr-app update can't remove the button; if an update changes the tabs mod, delete `mods/tabs-shepherd` and re-run the script.
