#!/bin/bash
# pair.sh out.jpg picture picture ... : top = approved (he sits still in the middle), bottom = the same moment put together from the layers (steered by 4 px). Cut around him.
cd /tmp/claude-0/s/518830892029/scratchpad/nw; o=$1; shift; (OW=800 DPR=2 COLS=$# TAKE=0 node g/look.cjs g/pa_$$.jpg 0 0 "$@" &); OW=800 DPR=2 COLS=$# TAKE=0 node g/look.cjs g/pb_$$.jpg ${X:-4} 0 "$@"; sleep 1; while [ ! -s g/pa_$$.jpg ]; do sleep .3; done; sleep .5
python3 - $o $$ ${F:-.6} <<'PY'
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np
o,p,f=sys.argv[1:4]; P=[cv2.imread(f"g/{n}_{p}.jpg") for n in("pa","pb")]; h=P[0].shape[0]; P=[q[int(h*.42):int(h*.88)] for q in P]; cv2.imwrite(o,cv2.resize(np.vstack(P),None,fx=float(f),fy=float(f),interpolation=cv2.INTER_AREA),[1,90])
PY
rm -f g/pa_$$.jpg g/pb_$$.jpg
