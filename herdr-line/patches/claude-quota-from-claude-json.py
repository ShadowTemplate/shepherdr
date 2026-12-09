#!/usr/bin/env python3
"""Make herdr-line's collector read Claude 5H/7D quota from ~/.claude.json
(cachedUsageUtilization) when the `dcc` tool is not installed. Idempotent."""
import pathlib
p = pathlib.Path.home() / ".config/herdr-app/mods/ccline/collector.py"
t = p.read_text(encoding="utf-8")
if "load_claude_json_quota" in t:
    print("already patched"); raise SystemExit
helper = '''def load_claude_json_quota():
    try:
        d = json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8"))
        u = (d.get("cachedUsageUtilization") or {}).get("utilization") or {}
    except (OSError, ValueError):
        return {}
    out = {}
    for src, label in (("five_hour", "5H"), ("seven_day", "7D")):
        item = u.get(src)
        if isinstance(item, dict):
            pct = item.get("utilization_precise", item.get("utilization"))
            if isinstance(pct, (int, float)):
                out[label] = {"percent": float(pct), "resetsAt": item.get("resets_at")}
    return out


def load_dcc_quota(root_dir):
'''
t = t.replace("def load_dcc_quota(root_dir):\n", helper, 1)
t = t.replace('    if not shutil.which("dcc"):\n        return {}\n',
              '    if not shutil.which("dcc"):\n        return load_claude_json_quota()\n', 1)
t = t.replace('                return cached.get("quota") or {}\n',
              '                return cached.get("quota") or load_claude_json_quota()\n', 1)
p.write_text(t, encoding="utf-8"); print("patched")
