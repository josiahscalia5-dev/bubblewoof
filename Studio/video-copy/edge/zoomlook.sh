# zoomlook.sh out.jpg x y0 y1 x0 x1 pictures... : phone pictures of Room 1 (steered to x), cut to a part (in parts of 1000 of the phone picture), side by side
T=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; W=$T/bw; cd $W/r2/stage; out=$1; x=$2; y0=$3; y1=$4; x0=$5; x1=$6; shift 6
export ROOM=${ROOM:-tunnel} DPR=1.8 OW=720 COLS=${COLS:-7} TUBE=$W/r2/stage/tube.webm TUNNEL=$W/r1/stage/quick.webm STILLS="tunnel=$W/r1/stage/sj,tube=${TS:-$W/r2/stage/sn}" MOVIE=$W/cut/mv
nice node look.cjs $T/edge/zl_$$.jpg $x ${JUMP:-0} "$@"; python3 -I - $T/edge/zl_$$.jpg $out $y0 $y1 $x0 $x1 $COLS "$@" <<'PY'
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
src,out,y0,y1,x0,x1,C=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:8]];P=sys.argv[8:];a=cv2.imread(src);n=len(P);r=-(-n//C);h=a.shape[0]//r;w=a.shape[1]//C;L=[]
for i,p in enumerate(P):
    b=a[(i//C)*h+3:(i//C+1)*h-3,(i%C)*w+3:(i%C+1)*w-3];H,Wd=b.shape[:2];b=b[H*y0//1000:H*y1//1000,Wd*x0//1000:Wd*x1//1000].copy();cv2.putText(b,p,(6,30),0,1,(255,255,255),2);L.append(b)
while len(L)%C:L.append(L[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(L[k:k+C]) for k in range(0,len(L),C)]),[1,90])
PY
rm -f $T/edge/zl_$$.jpg
