#!/usr/bin/env python3
"""Show the herdr-shepherd board as a side panel (like Files / Changes) toggled by a 'Cron' button in the top bar.
1. layouts/main-line.json: adds a 'cron' block to the 'panel-body' stack.
2. mods/tabs-cron: a copy of the built-in tabs mod with the panel button added (remembered per space like the
   others), and the layout's top bar uses it. A copy, so a herdr-app update can't remove the button; if an update
   changes the tabs mod, delete mods/tabs-cron and re-run.
Idempotent."""
import json, pathlib, shutil
home = pathlib.Path.home() / ".config/herdr-app"
# --- layout
lp = home / "layouts/main-line.json"
lay = json.loads(lp.read_text())
def find(n, i):
    if n.get("id") == i: return n
    for c in n.get("children", []):
        r = find(c, i)
        if r: return r
body = find(lay, "panel-body")
if not any(c.get("id") == "cron" for c in body["children"]):
    if not (lp.parent / "main-line.json.bak-pre-cron").exists():
        shutil.copy(lp, lp.parent / "main-line.json.bak-pre-cron")
    body["children"].append({"id": "cron", "type": "block", "content": {"mod": "cron"}})
    lp.write_text(json.dumps(lay, indent=2) + "\n"); print("layout patched")
else: print("layout already has cron")
# --- icon
(home / "mods/cron/clock.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>\n')
# --- tabs mod: patch a COPY (mods/tabs-cron), so a Herdr update that rewrites the stock `tabs` mod can't remove the button
src, dst = home / "mods/tabs", home / "mods/tabs-cron"
if not dst.exists():
    shutil.copytree(src, dst); print("tabs-cron created")
p = dst / "main.js"
if "/*cron-panel*/" in p.read_text(): print("tabs-cron already patched")
else:
    t = p.read_text()
    a1 = 'const enabled = shared("workspace.panels") ?? ["files", "changes"];'
    a2 = '''      .when(enabled.includes("changes"), el => el.child(panelButton("changes", "Changes", "mods/changes/changes.svg")))\n'''
    assert t.count(a1) == 1 and t.count(a2) == 1, "anchors not found (tabs mod changed; delete mods/tabs-cron after fixing)"
    t = t.replace(a1, 'const enabled = [...(shared("workspace.panels") ?? ["files", "changes"]), "cron"]; /*cron-panel*/')
    t = t.replace(a2, a2 + '      .child(panelButton("cron", "Cron", "mods/cron/clock.svg"))\n')
    p.write_text(t); print("tabs-cron patched")
# --- layout: the top bar uses the copy
tb = find(lay, "tabs")
if tb["content"]["mod"] != "tabs-cron":
    tb["content"]["mod"] = "tabs-cron"
    lp.write_text(json.dumps(lay, indent=2) + "\n"); print("layout: tabs bar now uses tabs-cron")
# --- cron mod: start narrow when used as a panel (the size callback does not fire for the first layout there)
sp = home / "mods/cron/main.js"
s = sp.read_text()
if "/*panel-width*/" not in s:
    old = "    this.width = 900;\n"
    assert s.count(old) == 1
    sp.write_text(s.replace(old, "    this.width = props()?.overlay ? 900 : 360; /*panel-width*/\n")); print("cron mod patched")
# --- cron mod: always use the narrow layout when it runs as a panel (the measured width is in physical px)
s = sp.read_text()
if "/*panel-narrow*/" not in s:
    assert s.count("this.width < NARROW") == 3 and s.count("this.width >= NARROW") == 1
    s = s.replace("this.width < NARROW", "this.narrow()").replace("this.width >= NARROW", "!this.narrow()")
    old = "  render(cx) {\n    const t = theme();\n    const now = Date.now();\n    const body = this.missing"
    assert s.count(old) == 1
    s = s.replace(old, "  narrow() { return props()?.overlay ? this.width < NARROW : true; } /*panel-narrow*/\n" + old)
    sp.write_text(s); print("cron mod narrow patched")

