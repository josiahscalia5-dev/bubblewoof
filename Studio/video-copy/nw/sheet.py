# sheet.py OUT.jpg FOLDER SCALE COLS k,k,k
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import cv2,numpy as np
o,f,s,c,ks=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),[int(v) for v in sys.argv[5].split(",")]; a=[]
for k in ks: p=cv2.resize(cv2.imread(f"{f}/{k:03d}.png"),None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(p,str(k),(5,18),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,0,0),3); cv2.putText(p,str(k),(5,18),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1); a.append(p)
while len(a)%c: a.append(np.zeros_like(a[0]))
cv2.imwrite(o,np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]),[1,90])
