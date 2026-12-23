import sys,os; os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); exec(open("g/big.py").read().split('\nif __name__=="__main__"')[0])
print("SEG1",SEG1,"RATE",RATE,"TS",TS,"KH",KH)
print([(k,[(round(float(x),2),round(float(w),2)) for x,w in play(k*RATE,SEG1)]) for k in (0,5,10,15,20,25,30,35,40,45,50,60,70,80,87,100,120,140)])
d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); o=[]; g=lambda n:cv2.cvtColor(cv2.imread(f"cc/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
yy2,xx2=np.mgrid[0:848,0:480].astype(np.float32)
for n in range(0,42,2):
    f=d.calc(g(n),g(n+1),None); r=[]
    for a,b in ((560,620),(640,700),(720,780),(780,830)):
        for c,e in ((20,140),(170,310),(330,460)): v=np.median(f[a:b,c:e,1]); h=(a+b)/2-265; r.append(v/h**2*1e6)
    o.append((n,[round(float(v)) for v in r]))
for q in o: print(q)
