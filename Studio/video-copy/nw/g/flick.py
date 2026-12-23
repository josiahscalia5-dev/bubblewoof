# flick.py FOLDER A B : how much the filled water flickers: what is left of the change from picture to picture after the movement is taken out, inside the filled part against the real water around it
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import cv2,numpy as np
d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); cv2.setNumThreads(2)
I=[cv2.imread(f"{d}/{n:03d}.png")[336:].astype(np.float32) for n in range(a,b)]; U=[cv2.imread(f"um/{n:03d}.png",0)[336:]>0 for n in range(a,b)]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); yy,xx=np.mgrid[0:512,0:480].astype(np.float32); r=[]
for i in range(len(I)-1):
    g=[cv2.cvtColor(v.astype(np.uint8),cv2.COLOR_BGR2GRAY) for v in I[i:i+2]]; f=dis.calc(g[1],g[0],None); w=cv2.remap(I[i],xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.erode((U[i]&U[i+1]).astype(np.uint8),np.ones((9,9)).astype(np.uint8))>0; o=~(cv2.dilate((U[i]|U[i+1]).astype(np.uint8),np.ones((9,9),np.uint8))>0); o[:120]=False
    e=np.abs(w-I[i+1]).mean(2); es=np.abs(cv2.GaussianBlur(w-I[i+1],(0,0),7)).mean(2); r.append((e[m].mean(),e[o].mean(),es[m].mean(),es[o].mean()))
r=np.array(r); print(d,a,b,"fine: inside %.1f outside %.1f | soft: inside %.1f outside %.1f"%tuple(r.mean(0)),"| worst soft inside",np.round(np.sort(r[:,2])[-3:],1))
