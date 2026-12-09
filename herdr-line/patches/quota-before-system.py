#!/usr/bin/env python3
"""Single-line herdr-line: put the quota pill left of CPU/RAM/GPU (run after system-stats.py). Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
old = "right: compact([modeItem, ...sysItems, quotaItem, costItem, ...workspaceItems, ...controls]),"
new = "right: compact([modeItem, quotaItem, ...sysItems, costItem, ...workspaceItems, ...controls]),"
if new in t: print("already patched"); raise SystemExit
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8"); print("patched")
