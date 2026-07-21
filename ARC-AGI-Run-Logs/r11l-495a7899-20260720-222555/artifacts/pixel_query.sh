#!/bin/zsh
set -eu

session='arc-r11l-495a7899-api-20260720-175239-13'
if (( $# == 0 || $# % 2 != 0 )); then
  print -u2 'usage: pixel_query.sh X Y [X Y ...]'
  exit 2
fi

coords="$*"
tmux capture-pane -p -t "$session" -S -90 | awk -v coords="$coords" '
  /^[0-9][0-9] / { row[substr($0,1,2) + 0] = substr($0,4,64) }
  END {
    n = split(coords, a, " ")
    for (i = 1; i <= n; i += 2) {
      x = a[i] + 0
      y = a[i+1] + 0
      printf "(%d,%d)=%s\n", x, y, substr(row[y], x+1, 1)
    }
  }
'
