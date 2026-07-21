#!/bin/zsh
set -eu

session='arc-r11l-495a7899-api-20260720-175239-13'
x0="${1:-0}"
x1="${2:-63}"
y0="${3:-0}"
y1="${4:-63}"

tmux capture-pane -p -t "$session" -S -90 | awk -v x0="$x0" -v x1="$x1" -v y0="$y0" -v y1="$y1" '
  /^[0-9][0-9] / { row[substr($0,1,2) + 0] = substr($0,4,64) }
  END {
    printf "    "
    for (x=x0; x<=x1; x++) printf "%d", int(x/10)%10
    printf "\n    "
    for (x=x0; x<=x1; x++) printf "%d", x%10
    printf "\n"
    for (y=y0; y<=y1; y++) {
      s = substr(row[y], x0+1, x1-x0+1)
      gsub(/5/, ".", s)
      printf "%02d  %s\n", y, s
    }
  }
'
