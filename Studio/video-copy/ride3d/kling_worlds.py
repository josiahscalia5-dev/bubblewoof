# kling_worlds.py : one start picture for KLING from each of the owner's three worlds: the game's own film pictures (nw/up: him in the middle, no coins, no KLING marks), 1080 x 1908. LOOK=1: also a close look at the far end.
import sys,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import cv2,numpy as np
OUT="/home/user/bubblewoof/Studio/for-kling/"; PICK={1:18,2:148,3:326}; COINS=eval(os.environ.get("COINS","{}")); far=[]; all_=[]
for w,i in PICK.items():
    u=cv2.imread(S+f"nw/up/{i:03d}.png")[:,72:792]
    if COINS.get(w):
        m=np.zeros(u.shape[:2],np.uint8)
        for x,y,r in COINS[w]: cv2.circle(m,(x,y),r,255,-1)
        u=cv2.inpaint(u,m,4,cv2.INPAINT_TELEA)
    b=cv2.resize(u,(1080,1908),interpolation=cv2.INTER_LANCZOS4); g=cv2.GaussianBlur(b,(0,0),1.6); b=cv2.addWeighted(b,1.35,g,-.35,0); cv2.imwrite(OUT+f"longer-world-{w}.png",b); all_.append(cv2.resize(b,(540,954),interpolation=cv2.INTER_AREA))
    c=cv2.resize(u[340:560,240:720],None,fx=2.6,fy=2.6,interpolation=cv2.INTER_CUBIC)
    for k in range(0,480,40): cv2.putText(c,str(240+k),(int(k*2.6),12),0,.42,(255,255,255),1)
    for k in range(0,220,20): cv2.putText(c,str(340+k),(0,int(k*2.6)+12),0,.42,(255,255,255),1)
    far.append(c)
cv2.imwrite(S+"v3/kling/far.jpg",np.vstack(far[:1]),[1,92]); cv2.imwrite(S+"v3/kling/three.jpg",np.hstack(all_),[1,90])
