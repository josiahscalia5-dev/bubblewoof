import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('c0.jpg');cv2.imwrite('soleA.png',a[640:800,170:640])
for n,(x0,y0,x1,y1) in dict(l_top=(225,728,310,738),l_mid=(215,745,330,755),l_low=(240,765,320,774),r_top=(530,715,600,725),r_mid=(490,735,600,745),r_low=(490,758,560,768)).items(): print(n,a[y0:y1,x0:x1].mean((0,1)).round()[::-1])
