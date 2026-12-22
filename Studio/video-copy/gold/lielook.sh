# lielook.sh stills-folder out.jpg pictures... : the button he hops over, in the running game, steered to the left (upper row) and to the right (lower row)
S=/tmp/claude-0/s/518830892029/scratchpad; cd $S/r2/stage; ST=$1; OUT=$2; shift 2
export STILLS="tunnel=$S/r1/stage/sn_new,tube=$S/r2/stage/$ST" TUBE=$S/r2/stage/tube.webm ROOM=tube DPR=1.5 OW=600
A=$(mktemp -p $S --suffix=.jpg); B=$(mktemp -p $S --suffix=.jpg)
timeout 110 node look.cjs $A -80 0 "$@" & timeout 110 node look.cjs $B 80 0 "$@" & wait
python3 -I - $A $B $OUT $# <<'PY'
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
n=int(sys.argv[4]);R=[]
for k in sys.argv[1:3]:
    a=cv2.imread(k);h,w=a.shape[:2];cols=round(w/606);rows=round(h/1306);T=[]
    for i in range(n):
        y,x=divmod(i,cols);t=a[y*h//rows:(y+1)*h//rows,x*w//cols:(x+1)*w//cols];th,tw=t.shape[:2];t=t[int(th*.44):int(th*.90)];W=2560//n;T.append(cv2.resize(t,(W,round(W*t.shape[0]/t.shape[1])),interpolation=cv2.INTER_AREA))
    R.append(np.hstack(T))
cv2.imwrite(sys.argv[3],np.vstack(R),[1,92])
PY
rm -f $A $B
