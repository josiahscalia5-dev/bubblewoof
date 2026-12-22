#!/usr/bin/env bash
# stock.sh keep NAME FOLDER EXT [first] : stores numbered pictures (FOLDER/000.EXT ...) as nearly lossless films in the repository, parts under 45 MB (FROM=/other/folder: read them there, they come back to FOLDER)
# stock.sh tar NAME FOLDER file...      : stores small files as they are
# stock.sh back [NAME...]               : puts everything (or some of it) back into the workshop. Run by setup.sh.
set -euo pipefail
S=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; V=${REPO:-/home/user/bubblewoof}/Studio/video-copy/stock; mkdir -p "$V"
case $1 in
keep) n=$2; d=$3; e=$4; a=${5:-0}; cd "${FROM:-$S/$d}"; c=$(ls | grep -cE "^[0-9]+\.$e\$"); w=$(ls | grep -E "^[0-9]+\.$e\$" | head -1 | sed "s/\.$e//" | tr -d '\n' | wc -c)
  rm -f "$V/$n".*; ffmpeg -v error -y -framerate 24 -start_number "$a" -i "%0${w}d.$e" -c:v libx265 -preset fast -crf ${CRF:-7} -x265-params log-level=error:keyint=24 -pix_fmt yuv444p10le "$V/$n.mkv"
  split -b 45M -d "$V/$n.mkv" "$V/$n.mkv."; rm "$V/$n.mkv"; echo "$d $e $a $w $c" > "$V/$n.film"; du -ch "$V/$n".* | tail -1;;
tar) n=$2; d=$3; shift 3; tar -C "$S/$d" -cf - "$@" | split -b 45M -d - "$V/$n.tar."; echo "$d" > "$V/$n.box"; du -ch "$V/$n".* | tail -1;;
back) shift; cd "$V"; for f in *.film *.box; do [ -e "$f" ] || continue; n=${f%.*}; if [ $# -gt 0 ] && ! [[ " $* " == *" $n "* ]]; then continue; fi
    if [[ $f == *.film ]]; then read -r d e a w c < "$f"; mkdir -p "$S/$d"; [ "$(ls "$S/$d" | grep -cE "^[0-9]+\.$e\$" || true)" -ge "$c" ] && { echo "$n is there"; continue; }
      cat "$n".mkv.* > "$S/$n.mkv"; q=(); [ "$e" = jpg ] && q=(-q:v 1); ffmpeg -v error -y -i "$S/$n.mkv" -fps_mode passthrough "${q[@]}" -pix_fmt $([ "$e" = jpg ] && echo yuvj444p || echo rgb24) -start_number "$a" "$S/$d/%0${w}d.$e"; rm "$S/$n.mkv"; echo "$n: $c pictures back in $d"
    else read -r d < "$f"; mkdir -p "$S/$d"; cat "$n".tar.* | tar -C "$S/$d" -xf -; echo "$n back in $d"; fi; done;;
esac
