#!/usr/bin/env bash
# Re-apply all local herdr-line (mod "ccline") patches, in dependency order.
# Every patch is idempotent. Run after (re)installing / updating herdr-line.
set -euo pipefail
d="$(cd "$(dirname "$0")" && pwd)/patches"
for p in 00-translate-zh-en claude-quota-from-claude-json poll-focused-agent-first \
         default-single-line quota-bar-single-line timer-left hide-cost-hard \
         system-stats quota-before-system; do
  printf '%-34s ' "$p"; python3 "$d/$p.py"
done
herdr-app check ~/.config/herdr-app/mods/ccline
