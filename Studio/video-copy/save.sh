#!/usr/bin/env bash
# save.sh [message] : copies the tools into the repository, commits and pushes to my own branch. Prints one line.
S=/tmp/claude-0/s/518830892029/scratchpad; R=/home/user/bubblewoof; V=$R/Studio/video-copy; B=claude/exciting-einstein-2vx787
exec 9>$S/save.lock; flock 9
mkdir -p $V/room $V/stage $V/turn $V/title $V/cut
rsync -a --delete --max-size=300k --include='*.py' --include='*.sh' --include='*.json' --include='*.npy' --exclude='*' $S/r2/ $V/room/
rsync -a --delete --max-size=300k --include='*.cjs' --include='*.js' --include='plan*.json' --include='*.py' --include='*.sh' --exclude='*' $S/r2/stage/ $V/stage/
rsync -a --delete --max-size=300k --include='*.py' --include='*.js' --include='*.cjs' --include='*.html' --include='*.sh' --include='*.json' --include='*.npy' --exclude='*' $S/turn/ $V/turn/
rsync -a --delete --max-size=300k --include='*.py' --exclude='*' $S/cover/ $V/title/; rsync -a --include='*.py' --exclude='*' $S/cut/ $V/cut/
cp $S/get-sdk.sh $S/save.sh $V/ 2>/dev/null; cp $S/apk/same.py $V/cut/ 2>/dev/null
cd $R || exit 1
note=""; for f in Game/web/*.js; do node --check $f >/dev/null 2>&1 || note="$note $(basename $f) is half-written;"; done
git add -A Game Studio *.md 2>/dev/null
if git diff --cached --quiet; then git fetch -q origin $B 2>/dev/null; [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/$B 2>/dev/null)" ] && { echo "$(TZ=UTC date +%H:%M) UTC: nothing new since the last save, all is on GitHub ($(git log -1 --format=%h))"; exit 0; }
else git commit -q -m "${1:-Save the work in progress}${note:+ ($note)}" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01AvQv6VLzHwsiEbe43ZYEWe" || { echo "SAVE FAILED at commit"; exit 1; }; fi
for w in 0 2 4 8 16; do sleep $w; git push -q -u origin $B 2>$S/push.txt && { echo "$(TZ=UTC date +%H:%M) UTC: saved to GitHub ($(git log -1 --format=%h), $(git show --stat --format= HEAD | tail -1 | sed 's/^ *//'))${note:+ note:$note}"; exit 0; }; done
echo "SAVE FAILED at push: $(tail -1 $S/push.txt)"; exit 1
