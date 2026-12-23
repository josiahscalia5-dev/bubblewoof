import sys,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np
T="/tmp/claude-0/s/518830892029/scratchpad/nw/"; L=[int(v) for v in sys.argv[2].split(",")]; w=int(sys.argv[3]); c=int(sys.argv[4]); R=[]
for n in L:
    f=T+f"tt/out/{n}.png" if n>180 else T+f"tn/{n-153:03d}.png"; P=cv2.resize(cv2.imread(f),(w,w*1680//864),interpolation=cv2.INTER_AREA); cv2.putText(P,str(n),(4,18),0,.55,(255,255,255),2); R.append(P)
R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,90])
