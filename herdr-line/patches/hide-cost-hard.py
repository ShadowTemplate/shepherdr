#!/usr/bin/env python3
"""Never render the herdr-line cost segment, regardless of saved config. Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
old = "  let costItem = null;\n  if (segs.cost) {"
new = "  let costItem = null;\n  if (false && segs.cost) { /*cost-hidden*/"
if new in t: print("already patched"); raise SystemExit
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8"); print("patched")
