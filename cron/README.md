# Cron: scheduled agent runs

Runs agents and scripts on a schedule (heartbeats, cron-style routines) as visible tabs in a `scheduled` space of Herdr v2.

**Naming.** *shepherdr* is this repository. *Cron* is the scheduler inside it: the board window, the side panel, the
top-bar button, the systemd units and the mod (`mods/cron`). The scheduler engine is the third-party
[herdr-shepherd](https://github.com/mikedclarke/herdr-shepherd) (MIT, tested with v0.11.2), so its binary, its config
folder (`~/.config/herdr-shepherd/`) and the kept terminal it starts (named `shepherd`) keep upstream's name.

## Install
1. Install herdr-shepherd: fetch the upstream `scripts/install.sh`, read it, run it with `INSTALL_DIR=~/.local/bin`
   (it downloads the release tarball and verifies `SHA256SUMS`).
2. Set `backend = "core"` in `~/.config/herdr-shepherd/config.toml` (a copy is here: `config.toml`).
3. Start the daemon once by hand: `HC_TERMINAL_SOCKET=/run/user/$UID/herdr-core/default.sock herdr-shepherd start`.
   It runs in a kept core terminal named `shepherd` (`hc attach shepherd`, `hc read shepherd --lines 200`).
4. Autostart: copy `herdr-cron-start.service` and `herdr-cron-start.timer` to `~/.config/systemd/user/`, then
   `systemctl --user enable --now herdr-cron-start.timer`. The timer runs `herdr-shepherd start` 60 s after login and
   every 5 min; `start` is idempotent.

## Use
Actions are TOML files in `~/.config/herdr-shepherd/actions/`. CLI: `herdr-shepherd list|status|start|runs|enable|disable`.
`actions.example/weekly-routine.toml` is a template (Mondays 05:00, runs a prompt or skill in a project directory).

## Caveats
- Agent runs open a tab through herdr-app, so the app window must be open at that time; scripts run without it.
- Unattended `claude` runs need the tools they use pre-allowed in settings, otherwise the tab sits `blocked`.

## Board window
`mod-board/` is the herdr-shepherd board mod (derived from upstream's `mods/shepherd/`), installed as the mod **cron**:
`cp -r mod-board ~/.config/herdr-app/mods/cron`, then `herdr-app check cron`. It opens with **alt-s**
(`"alt-s": "mod.open:cron"` in `keys.json`, `global`; the same key or Esc closes it). It lists actions and offers
Enable / Pause, Run and New action, and only calls the `herdr-shepherd` CLI.

## Side panel and top-bar button

![The Cron panel next to Files and Changes](../docs/screenshots/cron-panel.png)

`python3 v2/patches/cron-side-panel.py` (run from the repository root, idempotent) makes the board a side panel like
Files / Changes. It adds a `cron` block to the `panel-body` stack in `layouts/main-line.json` (backup
`main-line.json.bak-pre-cron`), creates `mods/tabs-cron` (a copy of the built-in `tabs` mod with a **Cron** button, icon
`mods/cron/clock.svg`) and points the layout's top bar at it, and patches the board mod to use its narrow layout when it
runs as a panel (the measured width is in physical px, so the wide table was squeezed). `alt-s` still opens the wide
overlay window. Because it works on a copy, a herdr-app update can't remove the button; if an update changes the tabs
mod, delete `mods/tabs-cron` and re-run the script.

## Coming from the old name
This used to be called "Shepherd" here (folder `herdr-shepherd/`, mod `shepherd`, units `herdr-shepherd-start.*`,
`tabs-shepherd`, `alt-s` -> `mod.open:shepherd`). To migrate an existing install: `mods/shepherd` -> `mods/cron`,
`mods/tabs-shepherd` -> `mods/tabs-cron`, the `shepherd` ids in `layouts/main-line.json` and `keys.json` -> `cron`, and
the systemd units `herdr-shepherd-start.*` -> `herdr-cron-start.*` (disable the old timer first).
