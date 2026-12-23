# pose.py: which film picture of the blue world fits best to his pose in World 1 while the ring of light passes him
import sys; sys.argv=["x"]; exec(open("ride.py").read())
sm=lambda n:cv2.resize(cutmask(int(round(n))),(120,212),interpolation=cv2.INTER_AREA)
ks=range(TC,TC+13,2); A=[sm(play(k*RATE,SEG1)[-1][0]) for k in ks]; r=[]
for s in range(84,116):
    d=0
    for k,a in zip(ks,A): n=s+(k-K2)*RATE; d+=np.abs(a-sm(n)).mean() if n<=138 else 9
    r.append((round(float(d/len(A))*1000,2),s))
print("TS",TS,"TC",TC,sorted(r)[:6])
