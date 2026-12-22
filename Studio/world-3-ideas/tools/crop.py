# crop.py in out part : cuts the edges off (the ideas that are not for KLING need no exact place) and brings the rest back to 1080 x 1920
import sys,cv2
a=cv2.imread(sys.argv[1]);k=float(sys.argv[3]);H,W=a.shape[:2];w,h=int(W*k),int(H*k);x=(W-w)//2;b=cv2.resize(a[0:h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC);cv2.imwrite(sys.argv[2],b,[1,93]);print(sys.argv[2],b.shape)
