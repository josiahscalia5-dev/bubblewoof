import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); sys.path.insert(0,S+"wan")
import cv2,numpy as np; exec(open(S+"wan/join.py").read().split('if __name__')[0])
name,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); K=[int(x) for x in sys.argv[4:]]; T=[]
for k in K:
    a=cv2.resize(out(k),(w,round(w*1248/720)),interpolation=cv2.INTER_AREA); cv2.putText(a,f"{k} {k/30:.2f}s",(6,20),0,.55,(0,0,0),4); cv2.putText(a,f"{k} {k/30:.2f}s",(6,20),0,.55,(255,255,255),1); T.append(a)
while len(T)%cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(S+f"wan/{name}.jpg",np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[1,91])
