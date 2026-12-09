#!/usr/bin/env python3
"""Single-line herdr-line: show the 'working' run timer on the left, after the cache item. Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
old_l = "      left: compact([agentItem, modelItem, dirItem, gitItem, contextTextItem, cacheItem]),\n      right: compact([modeItem, activityItem, quotaItem, costItem, ...workspaceItems, ...controls]),"
new_l = "      left: compact([agentItem, modelItem, dirItem, gitItem, contextTextItem, cacheItem, activityItem]),\n      right: compact([modeItem, quotaItem, costItem, ...workspaceItems, ...controls]),"
if "cacheItem, activityItem])" in t: print("already patched"); raise SystemExit
assert t.count(old_l) == 1
p.write_text(t.replace(old_l, new_l), encoding="utf-8"); print("patched")
