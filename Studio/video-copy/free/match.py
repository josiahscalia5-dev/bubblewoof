import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np; exec(open(S+"wan/speed.py").read().split("def one")[0].split("cv2.setNumThreads(1)")[1])
# where does the approved World 1 look like the first pictures of the new part? (so the original can lead into it without a jump)
def small(a): a=a[20:400]; return cv2.GaussianBlur(cv2.resize(cv2.cvtColor(a,cv2.COLOR_BGR2LAB),(120,95),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),1)
R={k:small(ride(k)) for k in range(0,112)}; A={j:small(pic("tA",j)) for j in range(1,30)}
D=np.array([[np.abs(R[k]-A[j]).mean() for j in A] for k in R]); np.save(S+"wan/match.npy",D)
print("ride 0 / A1 =",D[0,0].round(2),"  typical difference",np.median(D).round(2))
o=np.dstack(np.unravel_index(np.argsort(D.ravel()),D.shape))[0]; seen=[]
for k,j in o:
    if k>=16 and all(abs(k-a)>5 or abs(j-b)>3 for a,b in seen):
        seen.append((k,j)); print(f"ride {k} ~ A{j+1}: {D[k,j]:.2f}")
    if len(seen)>=10: break
