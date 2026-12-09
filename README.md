# shepherdr

Small, readable patches and mods for [Herdr](https://herdr.dev) v2 (the desktop app and `hc`). Every patch is a
script you can read in a minute, apply on its own, and undo.

> Written against Herdr app 0.1.18 / herdr-core 0.1.23 on Ubuntu 26.04 (GNOME, Wayland); the Shepherd tabs patch was
> re-checked on 0.1.21. Linux-first: a few patches read `/proc` or `nvidia-smi`. Patches target specific upstream
> versions, so they may need updating after a Herdr update. Each one asserts the text it replaces and fails loudly if
> upstream changed.

## Before you start

1. Install Herdr v2 (read the script first): `curl -fsSL https://releases.herdr.dev/app/install.sh | sh`
2. Launch `herdr-app` once so `~/.config/herdr-app/` exists, then close it.
3. Back up `~/.config/herdr-app/`. The scripts edit files in place (or add copies of mods next to the stock ones).
4. Most patches here work on a personal layout called `main-line`. Create it from the shipped one, then use it:
   `herdr-app do layout.clone '{"name":"main","as":"main-line"}'` (or copy `v2/layouts/main-line.json` into
   `~/.config/herdr-app/layouts/`).

Every patch is **idempotent**: it prints `patched` / `created` or `already patched` / `already there`, so re-running it
is safe. Run the commands below from the root of this repository.

## Patches

### Sidebar and layout

1. **`v2/patches/compact-sidebar.py`: a compact Spaces and Agents sidebar.**
   Replaces the lettered square next to each space with a small colored dot, and shrinks the rows in the Spaces list
   (30px to 26px) and the Agents list (30px to 26px). It works on copies of the stock `spaces` and `agents-menu` mods
   (`spaces-dots`, `agents-menu-compact`) and points the layout at them, so a Herdr update to the stock mods can't undo it.
   - Needs: the `main-line` layout, and the `agents-menu` mod from item 3 (the script copies whatever is in
     `~/.config/herdr-app/mods/agents-menu`; if you don't use item 3, copy the stock `agents` mod there first).
   - Apply: `python3 v2/patches/compact-sidebar.py`
   - Undo: copy `layouts/main-line.json.bak-pre-dots` back over `main-line.json`.
   - Tweak: row heights are the `rowHeight` line in `mods/spaces-dots/main.js` and the `.h(26)` on the agent row in
     `mods/agents-menu-compact/main.js`.

2. **`v2/patches/shepherd-side-panel.py`: the Shepherd board as a side panel.**
   Shows the [herdr-shepherd](https://github.com/mikedclarke/herdr-shepherd) board (scheduled agent runs) as a panel next to
   Files / Changes, with a **Shepherd** button in the top bar. It adds a `shepherd` block to the layout, patches the board
   mod to use its narrow layout as a panel, and puts the button in a copy of the tabs mod (`tabs-shepherd`), so a Herdr
   update to the stock tabs mod can't remove it.
   - Needs: herdr-shepherd installed with its board mod copied to `~/.config/herdr-app/mods/shepherd` (see
     [`herdr-shepherd/README.md`](herdr-shepherd/README.md)), and the `main-line` layout.
   - Apply: `python3 v2/patches/shepherd-side-panel.py`
   - If a Herdr update changes the tabs mod and the button disappears or the script says "anchors not found": delete
     `~/.config/herdr-app/mods/tabs-shepherd` and re-run.
   - Undo: copy `layouts/main-line.json.bak-pre-shepherd` back over `main-line.json`.

### Mods

3. **`v2/mods/agents-menu/` + `v2/bin/herdr-unread`: right-click "Mark Done" on an agent.**
   Herdr has no "mark unread". This makes a finished agent show as unviewed Done again, by writing `working` then `done`
   status to the agent's pty. Local agents only; tested with Claude Code agents.
   - Apply: `cp -r v2/mods/agents-menu ~/.config/herdr-app/mods/`, then
     `install -m755 v2/bin/herdr-unread ~/.local/bin/`, then in `~/.config/herdr-app/layouts/main-line.json` set the Agents
     block's `"mod"` to `"agents-menu"`. Check with `herdr-app check agents-menu`.
   - Undo: set that block's `"mod"` back to `"agents"`.

### Status bar ([herdr-line](https://github.com/shentry/herdr-line), commit `01e0a98`)

These patch the third-party herdr-line mod (mod id `ccline`) in `~/.config/herdr-app/mods/ccline/`. Install herdr-line
first (review its `install.py` and `collector.py` before applying: they are trusted JS plus a Python collector):
`python3 scripts/install.py --apply --pi-agent-dir /some/throwaway --activate-layout main-line`.

**Apply all of them, in order:** `bash herdr-line/apply-patches.sh` (it then runs `herdr-app check`). Re-run it after any
herdr-line update, since `install.py --replace` overwrites the files. Or apply one at a time:
`python3 herdr-line/patches/<name>.py`. Apply them in this order:

4. **`00-translate-zh-en`:** translates herdr-line's hardcoded Chinese UI strings to English. The Chinese regex in
   `collector.py` is left alone, because it parses the `dcc` tool's output.
5. **`claude-quota-from-claude-json`:** reads the Claude 5H / 7D quota from `cachedUsageUtilization` in `~/.claude.json`
   when the `dcc` tool isn't installed. That file stays fresh if something runs `claude -p "/usage"` now and then.
6. **`poll-focused-agent-first`:** upstream polls only the first 8 agents of a space; this polls the focused one first, so
   the bar no longer gets stuck on "waiting for first-turn context stats" in a space with many agents.
7. **`default-single-line`:** the default preset becomes the single-line "Line Classic" bar (30px).
8. **`quota-bar-single-line`:** shows the 5H quota progress bar in single-line mode too.
9. **`timer-left`:** moves the "working m:ss" timer pill to the left, after the cache pill.
10. **`hide-cost-hard`:** never shows the `~$` cost estimate, whatever the saved config says. (The estimate only priced the
    last ~192 KB of the session log, so it was misleading.)
11. **`system-stats`:** adds CPU / RAM / GPU pills (from `/proc/stat`, `/proc/meminfo` and `nvidia-smi`) for local spaces,
    plus a "CPU / RAM / GPU" segment toggle. Needs an NVIDIA GPU for the GPU pill.
12. **`quota-before-system`:** puts the quota pill left of the CPU pill. Apply after `system-stats`.

### Scheduled agent runs

13. **`herdr-shepherd/`: config, systemd units and board mod for [herdr-shepherd](https://github.com/mikedclarke/herdr-shepherd).**
    Runs agents or scripts on a schedule as visible tabs in Herdr. Install steps are in
    [`herdr-shepherd/README.md`](herdr-shepherd/README.md): install herdr-shepherd, copy `config.toml`, install the two
    systemd user units so a timer keeps the daemon up, copy `mod-board/` for the board window, and use
    `actions.example/weekly-routine.toml` as a template for a scheduled action.

## Example config

`v2/` holds `keys.json`, `settings.json`, `layouts/main-line.json`, `.desktop` entries and icons from the setup these
patches were written on. Copy what you want into `~/.config/herdr-app/`; the keybind table and a few gotchas are in
[`docs/setup-notes.md`](docs/setup-notes.md). Editing `keys.json` makes the whole file yours, so new upstream default keys
stop merging in.

## Contributing

PRs and issues are welcome: new patches, fixes for newer Herdr versions, other-OS or other-GPU variants, docs.

- One patch is one small idempotent script that asserts the text it replaces occurs exactly once and prints `patched` / `already patched`.
- Say which upstream version or commit it was written against.
- Keep it generic: no personal paths, ids or tokens (use `$HOME`, placeholders and `*.example` files).
- Add an entry to the list above with what it does, what it needs and how to apply it.

## Credits

Patches modify, but do not redistribute, third-party code: [herdr-line](https://github.com/shentry/herdr-line) and
[herdr-shepherd](https://github.com/mikedclarke/herdr-shepherd) (MIT). `v2/mods/agents-menu/` and
`herdr-shepherd/mod-board/` are derived from mods shipped with Herdr / herdr-shepherd; check their licenses before reusing
them. Other mods worth a look: [awesome-herdr](https://github.com/yigitkonur/awesome-herdr).
