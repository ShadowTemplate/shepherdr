#!/usr/bin/env python3
"""Add CPU / RAM / GPU pills to the herdr-line bar. Idempotent.
collector.py: new `system` block (from /proc/stat, /proc/meminfo, nvidia-smi).
main.js: keep it and pass it to buildStatusModel (local spaces only).
layout.js: cpu/ram/gpu items + 'system' segment toggle. Icons: icons/{cpu,ram,gpu}.svg"""
import pathlib
base = pathlib.Path.home() / ".config/herdr-app/mods/ccline"

def patch(name, pairs):
    p = base / name
    t = p.read_text(encoding="utf-8")
    if pairs[0][1] in t:
        print(name, "already patched"); return
    for old, new in pairs:
        assert t.count(old) == 1, (name, old[:60])
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8"); print(name, "patched")

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">\n  %s\n</svg>\n'
icons = {
 "cpu": '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
 "ram": '<rect x="2" y="7" width="20" height="10" rx="1"/><path d="M6 17v3M10 17v3M14 17v3M18 17v3M6 11v2M10 11v2M14 11v2M18 11v2"/>',
 "gpu": '<rect x="2" y="6" width="18" height="11" rx="2"/><circle cx="11" cy="11.5" r="3"/><path d="M22 9v6M6 17v3M10 17v3"/>',
}
for n, body in icons.items():
    (base / "icons" / f"{n}.svg").write_text(SVG % body, encoding="utf-8")

# ---- collector.py
SYSFN = '''def system_stats(root_dir):
    out = {}
    try:
        with open("/proc/stat") as fh:
            parts = [float(x) for x in fh.readline().split()[1:]]
        idle = parts[3] + (parts[4] if len(parts) > 4 else 0.0)
        total = sum(parts[:8]) if len(parts) >= 8 else sum(parts)
        cache = root_dir / "cache" / "sys-cpu.json"
        prev = None
        try:
            prev = json.loads(cache.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            prev = None
        if not prev or total <= prev.get("total", 0) or time.time() - prev.get("t", 0) > 30:
            time.sleep(0.15)
            with open("/proc/stat") as fh:
                p2 = [float(x) for x in fh.readline().split()[1:]]
            i2 = p2[3] + (p2[4] if len(p2) > 4 else 0.0)
            t2 = sum(p2[:8]) if len(p2) >= 8 else sum(p2)
            prev = {"idle": idle, "total": total}
            idle, total = i2, t2
        dt = total - prev["total"]
        if dt > 0:
            out["cpu"] = {"percent": round(max(0.0, min(100.0, (1.0 - (idle - prev["idle"]) / dt) * 100.0)), 1)}
        try:
            atomic_write(cache, compact_json({"idle": idle, "total": total, "t": time.time()}))
        except OSError:
            pass
    except (OSError, ValueError, IndexError):
        pass
    try:
        mem = {}
        with open("/proc/meminfo") as fh:
            for line in fh:
                k, _, v = line.partition(":")
                if k in ("MemTotal", "MemAvailable"):
                    mem[k] = float(v.split()[0]) * 1024.0
        if mem.get("MemTotal"):
            used = mem["MemTotal"] - mem.get("MemAvailable", 0.0)
            out["ram"] = {"percent": round(used * 100.0 / mem["MemTotal"], 1), "usedGb": round(used / 2**30, 1), "totalGb": round(mem["MemTotal"] / 2**30, 1)}
    except (OSError, ValueError):
        pass
    if shutil.which("nvidia-smi"):
        try:
            proc = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
                                  capture_output=True, text=True, timeout=1.5)
            if proc.returncode == 0 and proc.stdout.strip():
                u, mu, mt = [float(x) for x in proc.stdout.strip().splitlines()[0].split(",")]
                out["gpu"] = {"percent": u, "vramUsedGb": round(mu / 1024.0, 1), "vramTotalGb": round(mt / 1024.0, 1)}
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
    return out


def cmd_collect(argv):
'''
patch("collector.py", [
 ("def cmd_collect(argv):\n", SYSFN),
 ('compact_json({"ok": True, "updated": time.time(), "agents": agents_out})',
  'compact_json({"ok": True, "updated": time.time(), "agents": agents_out, "system": system_stats(root_dir)})'),
])

# ---- main.js
patch("main.js", [
 ("            this.collected = { ...this.collected, ...parsed.agents };\n",
  "            this.collected = { ...this.collected, ...parsed.agents };\n            if (parsed.system) this.system = parsed.system; /*sys*/\n"),
 ("    const model = buildStatusModel({\n      agent: sc.target,\n      collected,\n",
  "    const model = buildStatusModel({\n      agent: sc.target,\n      collected,\n      system: sc.space?.machine ? null : this.system || null,\n"),
 ("    return pal[item.category] || pal.text;\n",
  '    return pal[item.category] || pal[{ cpu: "context", ram: "vcs", gpu: "quota" }[item.category]] || pal.text;\n'),
])

# ---- layout.js
ITEMS = '''  // 8b. System stats (CPU / RAM / GPU)
  const sysItems = [];
  const sys = (segs.system !== false && system) || null;
  if (sys) {
    const sev = (p) => (p >= 90 ? "crit" : p >= 75 ? "warn" : "normal");
    const add = (id, label, s, extra, tip) => {
      if (!s || s.percent == null) return;
      const pc = Math.round(Number(s.percent));
      sysItems.push({
        id, category: id, severity: sev(pc), priority: 2,
        icon: `mods/ccline/icons/${id}.svg`,
        tooltip: tip,
        variants: [
          { icon: `mods/ccline/icons/${id}.svg`, text: `${label} ${pc}%${extra ? ` · ${extra}` : ""}` },
          { icon: `mods/ccline/icons/${id}.svg`, text: `${label} ${pc}%` },
          null,
        ],
      });
    };
    add("cpu", "CPU", sys.cpu, null, `CPU usage: ${sys.cpu?.percent}%`);
    add("ram", "RAM", sys.ram, sys.ram ? `${sys.ram.usedGb}G` : null, sys.ram ? `RAM: ${sys.ram.usedGb} / ${sys.ram.totalGb} GiB (${sys.ram.percent}%)` : "");
    add("gpu", "GPU", sys.gpu, sys.gpu ? `${sys.gpu.vramUsedGb}G` : null, sys.gpu ? `GPU: ${sys.gpu.percent}% · VRAM ${sys.gpu.vramUsedGb} / ${sys.gpu.vramTotalGb} GiB` : "");
  }

  // 9. Cost / ACU
'''
patch("layout.js", [
 ("  // 9. Cost / ACU\n", ITEMS),
 ("  config: rawConfig,\n  herdrTheme,\n  widthPx = 1100,", "  config: rawConfig,\n  system,\n  herdrTheme,\n  widthPx = 1100,"),
 ("      right: compact([modeItem, quotaItem, costItem, ...workspaceItems, ...controls]),",
  "      right: compact([modeItem, ...sysItems, quotaItem, costItem, ...workspaceItems, ...controls]),"),
 ("      right: compact([modeItem, activityItem, costItem]),", "      right: compact([modeItem, activityItem, ...sysItems, costItem]),"),
 ("      workspace: true,\n    },\n    models: [],", "      workspace: true,\n      system: true,\n    },\n    models: [],"),
 ('  { key: "workspace", label: "Workspace summary" },\n', '  { key: "workspace", label: "Workspace summary" },\n  { key: "system", label: "CPU / RAM / GPU" },\n'),
])
