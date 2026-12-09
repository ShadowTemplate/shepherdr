# Source from ~/.bashrc: renames the Herdr (v2) tab to the current directory name whenever it changes (see docs/setup-notes.md)
if [ -n "$HC_TERMINAL_ID" ] && command -v herdr-app >/dev/null; then
  _herdr_tab_title() {
    [ "$PWD" = "$_herdr_last_pwd" ] && return
    _herdr_last_pwd=$PWD
    local name=${PWD##*/}
    [ "$PWD" = "$HOME" ] && name="~"
    [ -z "$name" ] && name="/"
    (
      tab=$(herdr-app ls 2>/dev/null | python3 -c "
import json,sys,os
t=os.environ['HC_TERMINAL_ID']
for s in json.load(sys.stdin)['spaces']:
    for tab in s['tabs']:
        if any(x['terminal']==t for x in tab['terminals']): print(tab['id'])
" 2>/dev/null)
      [ -n "$tab" ] && herdr-app do tab.rename --id "$tab" --name "$name" >/dev/null 2>&1
    ) &
    disown 2>/dev/null
  }
  PROMPT_COMMAND="_herdr_tab_title${PROMPT_COMMAND:+;$PROMPT_COMMAND}"
fi
