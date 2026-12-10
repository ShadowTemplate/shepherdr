#!/usr/bin/env python3
"""Default herdr-line to the single-line 'Line Classic' preset, 32px tall so the bar's top edge lines up with the
32px sidebar footer of Herdr app 0.1.21. Also sets the 'Line Classic' preset to 32px, so picking it in the settings
dialog keeps the alignment. Idempotent; upgrades an install patched with the earlier 30px value."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/layout.js"
t = p.read_text(encoding="utf-8")
stock = '    preset: "cometix-pro",\n    skin: "plain",\n    palette: "herdr",\n    lines: 2,\n    height: 48,\n'
old30 = '    preset: "cometix",\n    skin: "plain",\n    palette: "herdr",\n    lines: 1,\n    height: 30,\n'
new = '    preset: "cometix",\n    skin: "plain",\n    palette: "herdr",\n    lines: 1,\n    height: 32,\n'
preset_old = '    id: "cometix",\n    name: "Line Classic",\n    lines: 1,\n    height: 30,\n'
preset_new = '    id: "cometix",\n    name: "Line Classic",\n    lines: 1,\n    height: 32,\n'
if new in t and preset_new in t: print("already patched"); raise SystemExit
if new not in t:
    src = stock if stock in t else old30
    assert t.count(src) == 1, "default config block not found"
    t = t.replace(src, new)
if preset_new not in t:
    assert t.count(preset_old) == 1, "Line Classic preset not found"
    t = t.replace(preset_old, preset_new)
p.write_text(t, encoding="utf-8"); print("patched")
