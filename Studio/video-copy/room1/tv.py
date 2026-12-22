# tv.py out.jpg folder height frames... : tall pictures side by side, with the video's own frame marked by small ticks
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
out,d,h=sys.argv[1],sys.argv[2],int(sys.argv[3]);r=[]
for f in sys.argv[4:]:
    a=cv2.imread(f'{d}/{int(f):03d}.png')
    for px,py in((0,0),(480,0),(0,848),(480,848)):
        X,Y=round((px+MX)*K),round((py+MT)*K);cv2.line(a,(X-10,Y),(X+10,Y),(255,255,255),2);cv2.line(a,(X,Y-10),(X,Y+10),(255,255,255),2)
    a=cv2.resize(a,(round(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA);cv2.putText(a,f,(6,22),0,.7,(0,0,0),4);cv2.putText(a,f,(6,22),0,.7,(255,255,255),2);r.append(a)
cv2.imwrite(out,np.hstack(r),[1,90])
