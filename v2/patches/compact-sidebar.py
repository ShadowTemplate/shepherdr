#!/usr/bin/env python3
"""Compact sidebar: a colored dot instead of the lettered square in the Spaces list, and tighter rows in the
Spaces list (26px, 24px under a repo) and the Agents list (26px).
Works on COPIES of the built-in mods, so a Herdr update to the stock `spaces` / `agents-menu` mods can't undo it:
1. mods/spaces       -> mods/spaces-dots          (dot mark, row height)
2. mods/agents-menu  -> mods/agents-menu-compact  (agent row height)
3. layouts/main-line.json: the 'spaces' and 'agents' blocks use the copies.
Idempotent; each edit asserts the text it replaces occurs exactly once. Written against Herdr app 0.1.18.
Re-run after a mod update if you want the copies refreshed: delete mods/spaces-dots / mods/agents-menu-compact first.
Needs: layouts/main-line.json (see v2/layouts)."""
import json, pathlib, shutil
home = pathlib.Path.home() / ".config/herdr-app"

def clone(src, dst, edits):
    d = home / "mods" / dst
    if d.exists():
        print(dst, "already there"); return
    shutil.copytree(home / "mods" / src, d)
    p = d / "main.js"
    t = p.read_text()
    for old, new in edits:
        assert t.count(old) == 1, f"{dst}: anchor not found: {old[:60]}"
        t = t.replace(old, new)
    p.write_text(t); print(dst, "created")

clone("spaces", "spaces-dots", [
    ('.child(h_flex().size(18).flex_none().rounded(5).bg(fill).items_center().justify_center().text_size(10.5)'
     '.font_bold().text_color("#ffffff").child(spaceAvatar(w.name)))',
     '.child(h_flex().size(18).flex_none().items_center().justify_center().child(div().size(10).rounded(5).bg(fill)))'),
    ("const rowHeight = ({ tree }) => (tree ? 28 : 30);",
     "const rowHeight = ({ tree }) => (tree ? 24 : 26);"),
])
# agent row: the one with .px(8) before .h(30) (the group header has .pt(8) in between)
clone("agents-menu", "agents-menu-compact", [
    ('      return h_flex()\n        .id(`ag-${a.address}`)\n        .px(8)\n        .h(30)',
     '      return h_flex()\n        .id(`ag-${a.address}`)\n        .px(8)\n        .h(26)'),
])

lp = home / "layouts/main-line.json"
lay = json.loads(lp.read_text())
def find(n, i):
    if n.get("id") == i: return n
    for c in n.get("children", []):
        r = find(c, i)
        if r: return r
changed = False
for block, mod in (("spaces", "spaces-dots"), ("agents", "agents-menu-compact")):
    b = find(lay, block)
    assert b, f"layout has no '{block}' block"
    if b["content"]["mod"] != mod:
        b["content"]["mod"] = mod; changed = True
if changed:
    bak = lp.parent / "main-line.json.bak-pre-dots"
    if not bak.exists(): shutil.copy(lp, bak)
    lp.write_text(json.dumps(lay, indent=2) + "\n"); print("layout patched")
else: print("layout already patched")
