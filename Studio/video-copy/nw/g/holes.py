# holes.py : where the cut-out of him (L/NNNa.png) lost a piece: his area in the lower half, left and right, against the median of the neighbours
import sys,json; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np
S={}
for k in range(563):
    a=cv2.imread(f"L/{k:03d}a.png",0)
    if a is None: continue
    a=a.astype(np.float32)/255; ys=np.flatnonzero((a>.5).any(1)); b=ys[-1]; q=a[b-70:b+1]; xs=np.flatnonzero((a[b-130:b+1]>.5).any(0)); m=(xs[0]+xs[-1])/2; m=int(m); S[k]=(q[:,:m-20].sum(),q[:,m+20:].sum(),a.sum())
K=sorted(S); A=np.array([S[k] for k in K]); bad={0:[],1:[],2:[]}
for i,k in enumerate(K):
    n=[j for j in range(max(0,i-14),min(len(K),i+15)) if abs(K[j]-k)<=14]; md=np.percentile(A[n],70,axis=0)
    for c,lim in((0,.86),(1,.86),(2,.955)):
        if A[i,c]<md[c]*lim: bad[c].append((k,round(float(A[i,c]/md[c]),2)))
for c,t in((0,"left"),(1,"right"),(2,"all")): print(t,len(bad[c]),bad[c])
