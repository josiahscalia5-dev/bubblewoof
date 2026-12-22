from move import *
L=[int(v) for v in sys.argv[2:]];o=[]
for n in L:
    a=load(n).astype(np.float32);m=mask(n,8);r=cv2.imread(f'mat/{n:04d}.png',0)
    a[m>0]=a[m>0]*.55+np.array([0,90,0]);a[r>128]=a[r>128]*.6+np.array([0,0,110]);a=np.clip(a,0,255).astype(np.uint8);cv2.putText(a,str(n),(10,40),0,1.2,(255,255,255),3);o.append(cv2.resize(a,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(o))
