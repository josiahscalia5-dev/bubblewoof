# pose.py : where he sits in every picture, measured on his own cut-out (L/NNNa.png): middle of the seat, lean. -> g/pose.json
import sys,json,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw")
import cv2,numpy as np
from multiprocessing import Pool
def one(k):
    a=cv2.imread(f"L/{k:03d}a.png",0)
    if a is None: return k,None
    a=a.astype(np.float32)/255; y,x=np.nonzero(a>.5); w=a[y,x]; X,Y=x-48.,y-104.; m=np.array([np.average(X,weights=w),np.average(Y,weights=w)]); c=np.cov(np.stack([X,Y]),aweights=w); lean=.5*np.arctan2(2*c[0,1],c[0,0]-c[1,1]); up=lean+np.pi/2 if abs(lean)<np.pi/4 else lean
    d=(X-m[0])*np.cos(up)+(Y-m[1])*np.sin(up); s=-(X-m[0])*np.sin(up)+(Y-m[1])*np.cos(up); return k,[*m,np.degrees(up-np.pi/2),d.min(),np.percentile(d,99.5),np.percentile(s,.5),np.percentile(s,99.5),len(y)]
if __name__=="__main__":
    with Pool(2) as p: r=dict(p.map(one,range(563),chunksize=16))
    json.dump({str(k):v for k,v in r.items() if v},open("g/pose.json","w")); print("picture: middle x y, lean in degrees, top, bottom, left, right, size")
    for k in range(0,563,14):
        if r[k]: print(k,[round(float(v),1) for v in r[k]])
