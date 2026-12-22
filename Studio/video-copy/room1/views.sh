# views.sh out.jpg scale frames... : previews of world.py, three programs at a time, one sheet
W=/tmp/claude-0/s/058206007938/scratchpad/bw/bw; cd $W/r1; o=$1; s=$2; shift 2; d=$(mktemp -d -p $W/r1/tmp); i=0
for p in 0 1 2; do a=(); j=0; for f in "$@"; do [ $((j%3)) = $p ] && a+=($f); j=$((j+1)); done; (for f in ${a[@]}; do python3 -I world.py look $d/$(printf %03d $f).jpg $f 2>&1 | grep -E "Error|error" | tail -n 1; done) & done; wait
python3 -I - "$o" "$s" $d <<'P'
import sys,glob
sys.path.insert(0,'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pylib')
import cv2,numpy as np
v=[cv2.imread(p) for p in sorted(glob.glob(sys.argv[3]+'/*.jpg'))]
if v: cv2.imwrite(sys.argv[1],cv2.resize(np.vstack(v),None,fx=float(sys.argv[2]),fy=float(sys.argv[2]),interpolation=cv2.INTER_AREA),[1,88])
P
rm -r $d
