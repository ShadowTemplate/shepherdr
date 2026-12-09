#!/usr/bin/env python3
"""Translate herdr-line's hardcoded Chinese UI strings (main.js, layout.js) to English.
collector.py's Chinese regex (dcc quota parser) is intentionally left alone. Idempotent."""
import pathlib
base = pathlib.Path.home() / ".config/herdr-app/mods/ccline"
M = [
("Herdr Line · Herdr 全局状态栏配置","Herdr Line · Global status bar settings"),
("恢复默认","Reset to defaults"),("完成","Done"),
("实时预览 · Live Preview","Live Preview"),
("${cfg.lines} 行布局 (${cfg.height}px) · 皮肤: ${cfg.skin} · 配色: ","${cfg.lines}-line layout (${cfg.height}px) · skin: ${cfg.skin} · palette: "),
("预设方案 (Presets)","Presets"),("外观与皮肤 (Style & Palette)","Style & Palette"),("指标开关 (Segments)","Segments"),
("行数与底栏高度","Lines and bar height"),("单行紧凑 (30px)","Compact single line (30px)"),("双行完整 (48px)","Full two lines (48px)"),
("追踪模式: 智能跟随活跃 Agent","Tracking: follow active agent"),("追踪模式: 仅当前聚焦窗格","Tracking: focused pane only"),
("分段皮肤 (Skin)","Segment skin"),("进度条字符集 (Bar Glyphs)","Bar glyphs"),("主题配色板 (Palette)","Theme palette"),
("双行完整形态：模型/目录/Git/上下文/缓存 + 速率/计量条/配额/工作区汇总","Full two-line: model/dir/Git/context/cache + rate/meters/quota/workspace summary"),
("经典单行：左模型·目录·Git·上下文·缓存，右配额·花费·工作区控制","Classic single line: model · dir · Git · context · cache on the left, quota · cost · workspace controls on the right"),
("agyline 风格：紧凑单行，右对齐模式·子智能体·5H/7D 配额·会话花费","agyline style: compact single line, right-aligned mode · sub-agents · 5H/7D quota · session cost"),
("胶囊仪表盘：Catppuccin 圆角胶囊分段，上下双行全指标展示","Pill dashboard: Catppuccin rounded pill segments, two lines with all metrics"),
("Powerline 色块：Tokyo Night 高对比实心色块拼接","Powerline blocks: Tokyo Night high-contrast solid blocks"),
("极简模式：仅保留当前 Agent、模型、上下文百分比、缓存与花费","Minimal: only current agent, model, context %, cache and cost"),
("Pill 胶囊","Pill"),("Powerline 色块","Powerline blocks"),
("Agent 切换器","Agent switcher"),("模型名称","Model name"),("推理档位 (Effort)","Effort level"),("目录名称","Directory name"),
("Git 分支与同步","Git branch & sync"),("Git 增删行数","Git added/removed lines"),("上下文用量","Context usage"),("上下文进度条","Context bar"),
("缓存倒计时与命中","Cache countdown & hits"),("首字延迟与 tok/s","TTFT & tok/s"),("5H / 7D / 额度配额","5H / 7D / quota"),
("会话花费 / ACU","Session cost / ACU"),("运行模式 (Mode)","Mode"),("运行计时与子智能体","Run timer & sub-agents"),("会话标识","Session title"),("工作区全局汇总","Workspace summary"),
("当前追踪: ","Tracking: "),(" · 点击在 ${agentCount} 个活跃 Agent 间切换"," · click to switch between ${agentCount} active agents"),
("当前窗格: ","Current pane: "),(" · 点击聚焦"," · click to focus"),
("模型: ","Model: "),(" · 推理档位: "," · effort: "),(" · 窗口: "," · window: "),
("工作目录: ","Working dir: "),("Git 分支: ","Git branch: "),(" · 改动: "," · changes: "),(" · 工作区干净"," · clean worktree"),
("上下文总计: ","Context total: "),("模型窗口: ","Model window: "),("未缓存输入: ","Uncached input: "),("缓存命中读取: ","Cache read: "),("本轮输出: ","Output this turn: "),
("当前会话上下文用量","Current session context usage"),("剩 ${","left ${"),
(" 命中率: "," hit rate: "),(" · 保温剩余: "," · cache TTL left: "),("响应延迟与生成速率: ","Latency & generation rate: "),
("配额状态: ","Quota: "),("按官方 Token 单价估算的会话成本: ","Session cost estimated at official token prices: "),("会话累计花费: ","Session total cost: "),
("当前运行权限/模式: ","Current permission mode: "),("会话: ","Session: "),
("有 Agent 等待你的确认 · 点击立即跳转","An agent is waiting for your confirmation · click to jump"),
(" · 全局共 ${ws.totalAgents} 个运行中 Agent"," · ${ws.totalAgents} agents running in total"),
("打开 Herdr Line 可视化配置器 (预设 / 皮肤 / 配色 / 指标开关)","Open Herdr Line configurator (presets / skins / palettes / segments)"),
("打开 Herdr 命令面板","Open Herdr command palette"),
(" · 等待首轮上下文统计"," · waiting for first-turn context stats"),
]
M.sort(key=lambda x: -len(x[0]))
for f in ("main.js", "layout.js"):
    p = base / f
    t = p.read_text(encoding="utf-8")
    for a, b in M:
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8")
print("translated")
