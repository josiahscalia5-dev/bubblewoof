from base import *
g=lambda m:cv2.GaussianBlur(cv2.cvtColor(np.clip(m,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1)
for i in [14,20,26,32,38,44,50,56,62,70,80]:
    a=g(ext(i));b=g(ref(i))
    m=np.zeros((H,W),np.uint8);m[20:-20,80:-10]=255
    # only the outer part (wall, first arch), not the place inside the second arch
    y,x=np.mgrid[0:H,0:W];x=(x+.5)/K+X0;y=(y+.5)/K+Y0;m[(y>180)&(x<330)]=0
    M=np.eye(2,3,dtype=np.float32);cc,M=cv2.findTransformECC(a,b,M,cv2.MOTION_AFFINE,(3,200,1e-7),m,5)
    q=M@np.array([W/2,60,1]);print(i,round(cc,4),'scale %.4f %.4f'%(M[0,0],M[1,1]),'shift at middle %.2f %.2f'%(q[0]-W/2,q[1]-60))
