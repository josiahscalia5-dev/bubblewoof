#!/usr/bin/env bash
# autosave.sh WORKSHOP [SECONDS] : saves everything to GitHub every 5 minutes (the owner's standing order). Start it once, as soon as the workshop stands:
#   setsid nohup bash Studio/video-copy/autosave.sh WORKSHOP >/dev/null 2>&1 &
# It runs by itself and costs no credits. What it did: tail WORKSHOP/autosave.log (look there now and then: "SAVE FAILED" = it tries again 5 minutes later).
# It uses save.sh, so it goes to the branch that is checked out and never to main. It ends when the session's computer goes to sleep: start it again then.
W=${1:?workshop folder}; P=${2:-300}; R=$(cd "$(dirname "$0")/../.." && pwd); L=$W/autosave.log
exec 8>"$W/autosave.lock"; flock -n 8 || { echo "already running"; exit 0; }
while :; do
  n=$(git -C "$R" status --porcelain | wc -l); f=$(git -C "$R" status --porcelain | head -3 | sed 's/^...//; s/"//g; s|.*/\(.\)|\1|' | paste -sd, | sed 's/,/, /g')
  m="Automatic save"; [ "$n" -gt 0 ] && m="Automatic save: $f"; [ "$n" -gt 3 ] && m="$m and $((n-3)) more"
  bash "$W/save.sh" "$m" 8>&- 2>&1 | tail -1 >>"$L"
  sleep "$P" 8>&-
done
