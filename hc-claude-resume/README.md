# hc-claude-resume: bring a Herdr v2 session back after a reboot

After a reboot, Herdr v2 recovers every terminal with the same address and in the same folder, but only as an empty
shell. By design it never re-runs the program that was in it, so your Claude Code sessions, dev servers and
monitors are gone and the tabs you renamed are back to `~`. In Herdr v1 a Claude hook reported session ids and
sessions came back on their own; that hook does nothing in v2. This does the job from the outside.

> Tested on Herdr app 0.1.21 / herdr-core 0.1.23, Ubuntu 26.04 (GNOME, Wayland), Claude Code 2.1.x. Needs Python 3.11+
> (`tomllib`), `herdr-core` and `herdr-app` on the PATH or in `~/.local/bin`, and a systemd user session.

## What it does

- **Snapshot (every minute):** for each terminal it records the Claude Code session running there (id and folder), the
  name of its tab, and any foreground program that matches a rule in `rules.toml`. A session or program that ended, or a
  terminal you closed, is forgotten, so it does not come back.
- **Restore (at login):** it renames the tabs that reset to `~`, types `cd <folder> && claude --resume <id>` into every
  terminal that came back as an idle shell, then re-runs the recorded programs (dev servers, `htop`, dashboards).
- Terminals are matched by address (`t7`), which never changes. Everything is typed into the terminal's own shell,
  so it runs with your normal environment (nvm, virtualenvs, direnv).
- Programs are re-run **only** if they match an allowlist rule, so a deploy or a migration is never repeated.

## Install

1. `install -m755 hc-claude-resume ~/.local/bin/`
2. `mkdir -p ~/.config/hc-claude-resume && cp rules.toml.example ~/.config/hc-claude-resume/rules.toml`, then edit the rules.
3. `cp hc-claude-restore.service hc-claude-snapshot.service hc-claude-snapshot.timer ~/.config/systemd/user/`
4. `systemctl --user daemon-reload && systemctl --user enable hc-claude-restore.service && systemctl --user enable --now hc-claude-snapshot.timer`
5. Run `systemctl --user start hc-claude-restore.service` once. With nothing recorded yet it does nothing, except mark
   this boot as restored: the snapshot is gated on that mark, so it never records over a good state before the boot's
   restore has run. From then on the snapshot timer keeps the state up to date.

Check it after a reboot with `journalctl --user -u hc-claude-restore`: it logs every tab it renamed, every session it
resumed and every program it started.

## Rules

`rules.toml` lists regexes for programs that are safe to restart (see `rules.toml.example`). The command line is read from
`/proc` (the foreground process group of the terminal's shell). For `npm run dev` that is `npm run dev` in the project
folder. A rule may set `delay` (seconds) for a program that needs another service first.

## Limits

- Sessions come back idle: work that was mid-turn when the machine went down does not continue.
- Environment variables typed inline (`PORT=3001 npm run dev`) are not part of the recorded command, and an alias is
  recorded in its expanded form.
- Only local terminals; terminals on added machines (`machine/t3`) are skipped.
- It reads `~/.claude/sessions/<pid>.json` to learn the session id. That is Claude Code's internal file, not a documented
  interface, so a Claude Code update can break it. `HC_CLAUDE_CMD` sets the command used to resume (default `claude`).
- A session you exit in the last minute before a reboot may be resumed, and one you start in that minute may not be.
- The snapshot interval is one minute; restore waits up to about four minutes for terminals to come back.

## Undo

`systemctl --user disable --now hc-claude-restore.service hc-claude-snapshot.timer`, then delete the files above and
`~/.local/state/hc-claude-resume/`.
