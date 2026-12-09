#!/usr/bin/env python3
"""Default herdr-line to the single-line 'Line Classic' preset (30px). Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
old = '    preset: "cometix-pro",\n    skin: "plain",\n    palette: "herdr",\n    lines: 2,\n    height: 48,\n'
new = '    preset: "cometix",\n    skin: "plain",\n    palette: "herdr",\n    lines: 1,\n    height: 30,\n'
if new in t: print("already patched"); raise SystemExit
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8"); print("patched")
