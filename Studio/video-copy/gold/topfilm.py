# topfilm.py stills-folder out.jpg pictures... : laundry room as the game's film has it: the upper part of the picture as the phone shows it (film x 0..480, y -104..Y), to see edges between the strip above and the video. COLS W Y X0 X1
import sys,os;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np
W=int(os.environ.get('W','300'));Y=int(os.environ.get('Y','220'));COLS=int(os.environ.get('COLS','8'));X0=int(os.environ.get('X0','0'));X1=int(os.environ.get('X1','480'));R=[]
for f in [int(v) for v in sys.argv[3:]]:
    s=cv2.imread(D+f'{sys.argv[1]}/{f:03d}.jpg');M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);t=np.vstack([s[880:984,600:1176],M,s[888:1056,8:584]])[0:104+Y,48+X0:48+X1]
    t=cv2.resize(t,(W,round(W*t.shape[0]/t.shape[1])),interpolation=cv2.INTER_AREA if W<X1-X0 else cv2.INTER_CUBIC);cv2.putText(t,str(f),(4,20),0,.6,(0,0,0),3);cv2.putText(t,str(f),(4,20),0,.6,(255,255,255),1);R.append(cv2.copyMakeBorder(t,2,2,2,2,cv2.BORDER_CONSTANT,value=(0,0,0)))
while len(R)%COLS:R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+COLS]) for i in range(0,len(R),COLS)]),[1,90])
