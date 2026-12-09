#!/usr/bin/env python3
"""herdr-line polls only the first 8 agents of a space; put the tracked agent first so it is always polled. Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/main.js"
t = p.read_text(encoding="utf-8")
if "/*focused-first*/" in t: print("already patched"); raise SystemExit
old = "const targetsPayload = candidates.slice(0, 8).map((item) => ({"
new = ("const ordered = sc.target ? [sc.target, ...candidates.filter((c) => c.terminal !== sc.target.terminal)] : candidates; /*focused-first*/\n"
       "    const targetsPayload = ordered.slice(0, 8).map((item) => ({")
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8"); print("patched")
