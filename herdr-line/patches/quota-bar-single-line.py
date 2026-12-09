#!/usr/bin/env python3
"""Show the 5H quota progress bar in single-line mode too. Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
old = 'bar: cfg.lines === 2 && primaryPct != null ? renderTextBar(primaryPct, 8, cfg.barStyle) : null,'
new = 'bar: primaryPct != null ? renderTextBar(primaryPct, 8, cfg.barStyle) : null,'
if new in t: print("already patched"); raise SystemExit
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8"); print("patched")
