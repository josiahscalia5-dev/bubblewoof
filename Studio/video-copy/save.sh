#!/usr/bin/env bash
# save.sh [message] : copies the tools into the repository, commits and pushes to this session's own branch. Prints one line.
# It works from any workshop folder: in the repository every tool keeps the usual path (O), setup.sh changes it when needed.
S=$(cd "$(dirname "$0")" && pwd); O=/tmp/claude-0/s/518830892029/scratchpad; R=/home/user/bubblewoof; V=$R/Studio/video-copy; B=$(git -C $R branch --show-current)
case "$B" in ""|main|master) echo "NOT SAVED: '$B' is not an own branch"; exit 1;; esac
L=${CLAUDE_CODE_REMOTE_SESSION_ID:+https://claude.ai/code/session_${CLAUDE_CODE_REMOTE_SESSION_ID#cse_}}
exec 9>$S/save.lock; flock 9
mkdir -p $V/room $V/room1 $V/stage $V/turn $V/title $V/cut $V/start $V/stock
# take from to pattern... : small files only; what is gone here goes there too, but only files of these kinds: the owner's words and pictures in the same folder stay
take(){ local a=$1 b=$2; shift 2; for g in "$@"; do find $b -maxdepth 1 -type f -name "$g" -delete; done; for g in "$@"; do find $a -maxdepth 1 -type f -name "$g" -size -300k -exec cp -p {} $b/ \;; done; }
take $S/r2 $V/room '*.py' '*.sh' '*.json' '*.npy'
take $S/r2/stage $V/stage '*.cjs' '*.js' 'plan*.json' '*.py' '*.sh'
take $S/turn $V/turn '*.py' '*.js' '*.cjs' '*.html' '*.sh' '*.json' '*.npy'
take $S/cover $V/title '*.py'; take $S/cut $V/cut '*.py'
take $S/r1 $V/room1 '*.py' '*.sh' '*.json' '*.npy'; take $S/home $V/start '*.py' '*.cjs' '*.sh'
mkdir -p $V/phone; [ -d $S/phone ] && take $S/phone $V/phone '*.sh' '*.cjs'
mkdir -p $V/cam; take $S/cam $V/cam '*.py' '*.sh' '*.cjs' '*.js' '*.json' '*.npy'
mkdir -p $V/open; [ -d $S/open ] && take $S/open $V/open '*.py' '*.sh'
mkdir -p $V/whirl; [ -d $S/whirl ] && take $S/whirl $V/whirl '*.py' '*.sh' '*.npz'
mkdir -p $V/bridge; [ -d $S/bridge ] && take $S/bridge $V/bridge '*.py' '*.sh' '*.npz' '*.npy' '*.json'
mkdir -p $V/vace; for d in $S/vace $S/../vace; do [ -d $d ] && { take $d $V/vace '*.py' '*.sh' 'creep.npy'; mkdir -p $V/vace/strip; cp -p $d/strip/still_low*.png $V/vace/strip/ 2>/dev/null; [ -f $d/words.pt ] && cp -p $d/words.pt $V/vace/; break; }; done
for n in coin gold edge tall suds swirl enemy far nw; do mkdir -p $V/$n; for d in $S/$n $S/../$n; do [ -d $d ] && { take $d $V/$n '*.py' '*.sh' '*.cjs' '*.npy' '*.json'; for q in new.png thinp.npz lowA.npy passby.npz still.npy flow.npz plane.npz lie.png lie.npz foot.npz topstep.npy geo.npz; do [ -f $d/$q ] && cp -p $d/$q $V/$n/; done; break; }; done; done
mkdir -p $V/nw/g; for d in $S/nw/g $S/../nw/g; do [ -d $d ] && { take $d $V/nw/g '*.py' '*.sh' '*.cjs' '*.json' '*.npz'; break; }; done      # the three new worlds as playable rooms
mkdir -p $V/ride3d; for d in $S/v3/py $S/../v3/py; do [ -d $d ] && { take $d $V/ride3d '*.py' '*.cjs' '*.js' '*.sh' '*.json'; break; }; done      # the real 3D ride: how its pictures are made, how to look at it
mkdir -p $V/sd; for d in $S/sd $S/../sd; do [ -d $d ] && { take $d $V/sd '*.py' '*.sh'; break; }; done
cp $S/get-sdk.sh $S/save.sh $S/stock.sh $S/setup.sh $V/ 2>/dev/null; cp $S/apk/same.py $V/cut/ 2>/dev/null
[ "$S" = "$O" ] || grep -rlIF "$S" $V --include='*.py' --include='*.sh' --include='*.cjs' --include='*.js' --include='*.json' --include='*.html' | xargs -r sed -i "s|$S|$O|g"
case "$S" in */scratchpad/*) U=${S%/*}; grep -rlIF "$U/" $V --include='*.py' --include='*.sh' --include='*.cjs' | xargs -r sed -i "s|$U/|$O/|g";; esac      # look-at-it pictures next to the workshop
cd $R || exit 1
# what is finished in the workshop, for the next session
n(){ ls $S/$1 2>/dev/null | grep -cE '^[0-9]+\.(png|jpg)$'; }
{ echo "Finished pictures in the workshop (written by every save)"; for r in r1 r2; do echo "$r: sharpened up $(n $r/up), raw cut-outs matte $(n $r/matte), cut-outs mat $(n $r/mat), tall pictures ext $(n $r/ext), world without him cw $(ls $S/$r/cw 2>/dev/null | grep -cE '^[0-9]+\.png$'), packed pics $(n $r/pics)"; done
  echo "camera turn (cam/): sharpened up $(n cam/up), cut-outs mat $(n cam/mat), pictures without him fil $(n cam/fil), tall pictures ext $(n cam/ext), finished pictures out $(n cam/out)"; echo "stored in stock/: $(ls $V/stock 2>/dev/null | sed 's/\..*//' | sort -u | tr '\n' ' ')"; echo "game films: $(cd Game/web/art; ls -la --time-style=+%H:%M *.mp4 | awk '{print $7" "$5" bytes "$6";"}' | tr '\n' ' ')"; } > $V/STATE.txt
note=""; for f in Game/web/*.js; do node --check $f >/dev/null 2>&1 || note="$note $(basename $f) is half-written;"; done
git add -A -- . 2>/dev/null                                        # everything; .gitignore keeps keys and build folders out
if git diff --cached --quiet; then git fetch -q origin $B 2>/dev/null; [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/$B 2>/dev/null)" ] && { echo "$(TZ=UTC date +%H:%M) UTC: nothing new since the last save, all is on GitHub ($(git log -1 --format=%h))"; exit 0; }
else git commit -q -m "${1:-Save the work in progress}${note:+ ($note)}" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>${L:+
Claude-Session: $L}" || { echo "SAVE FAILED at commit"; exit 1; }; fi
for w in 0 2 4 8 16; do sleep $w; git push -q -u origin $B 2>$S/push.txt && { echo "$(TZ=UTC date +%H:%M) UTC: saved to GitHub ($(git log -1 --format=%h), $(git show --stat --format= HEAD | tail -1 | sed 's/^ *//'))${note:+ note:$note}"; exit 0; }; done
echo "SAVE FAILED at push: $(tail -1 $S/push.txt)"; exit 1
