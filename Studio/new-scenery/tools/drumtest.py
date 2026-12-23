# drumtest.py : the long drum in silver with golden light, drawn exactly (machine.py), as base for layouts
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/machine')
import numpy as np,cv2,time
import machine as M
S='/tmp/claude-0/s/518830892029/scratchpad/';t=time.time()
# colours measured in the owner's opening film (picture 228): steel d=dark m=middle l=light w=warm lamp light h=hole g=far g f=fog, all blue-green-red
M.STEEL['film']=dict(d=(58,40,46),m=(150,112,118),l=(236,214,214),w=(150,215,255),h=(34,20,24),g=(200,225,255),f=(190,170,175))
L=[(a,1.2+.8*i,.30,.95) for i,a in enumerate((1.25,2.35,.6,1.75,2.8,.2))]
a=M.drum(576,1024,.5,.385,.62,.28,'film',lamps=L,N=34,hole=.17,fog=6.5)[0]
b=M.drum(576,1024,.5,.36,.80,.10,'film',lamps=L,N=40,hole=.16,fog=8)[0]
cv2.imwrite(S+'look/drum.jpg',np.hstack([a,b]).astype(np.uint8),[1,92]);print('%.0f s'%(time.time()-t))
