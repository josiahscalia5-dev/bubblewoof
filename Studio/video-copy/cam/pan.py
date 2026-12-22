# pan.py : how the picture moves from one whirlpool picture to the next: wall (top band) and water (bottom band), at five columns
import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1);np.set_printoptions(suppress=True,precision=1,linewidth=200)
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0)
g=lambda f:cv2.cvtColor(cv2.imread(f'n/{f}.png'),cv2.COLOR_BGR2GRAY)
o=[]
for f in range(153,214):
    a,b=g(f),g(f+1);u=D.calc(a,b,None)          # where a place of picture f is in picture f+1
    r=[f]
    for y0,y1 in ((40,120),(120,220),(700,800)):
        for x in (60,150,240,330,420):
            v=u[y0:y1,x-30:x+30];r+=[np.median(v[...,0])]
    for y0,y1 in ((40,120),(120,220),(700,800)): r+=[np.median(u[y0:y1,60:420,1])]
    o.append(r)
o=np.array(o);np.save('pan.npy',o)
print('pic | wall y 40-120 at x 60 150 240 330 420 | wall y 120-220 | water y 700-800 | up/down of the three')
for r in o: print(int(r[0]),r[1:6],r[6:11],r[11:16],r[16:])
