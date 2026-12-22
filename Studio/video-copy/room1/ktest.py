import sys
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
o=[]
for n,(x,y) in(('tube',(330,980)),('door',(60,240)),('tube',(40,300))):
    a=cv2.imread(f'{S}/room2/out/{n}.png').astype(np.float32)
    r=[a]
    for k in(1.5,1.7):
        w=round(480*k);h=round(2340*w/1080)
        s=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);b=cv2.resize(s,(1080,2340),interpolation=cv2.INTER_CUBIC)
        r.append(b.clip(0,255));print(n,k,'mean diff',round(float(np.abs(a-b).mean()),2))
    o.append(np.hstack([i[y:y+420,x:x+420] for i in r]))
cv2.imwrite(S+'/r2/ktest.jpg',np.vstack(o),[1,93])
