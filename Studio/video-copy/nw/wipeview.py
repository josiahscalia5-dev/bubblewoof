import sys; sys.argv=["x"]; exec(open("door.py").read().split('if __name__')[0])
o=[]
for n in (4,20,38,84,96,110):
    P=nocoin(n) if n<60 else pic(n); o.append(wipe(P,cutmask(n))[330:848,30:450])
cv2.imwrite("wiped.jpg",np.clip(np.hstack([cv2.resize(p,None,fx=.72,fy=.72,interpolation=cv2.INTER_AREA) for p in o]),0,255).astype(np.uint8),[1,90])
