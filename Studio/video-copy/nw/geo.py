# geo.py: the simple 3D shape both worlds share: a round drum (seen from a little right of and above its middle) with a flat river in it.
# "z1" of a point = how large a ring of light bulbs would look at that distance (radius in picture points). Moving on by D: 1/z1 gets smaller by D.
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import numpy as np,cv2,json
W,H=480,848
AX,AY=-.285,.105; OUT=1.13; RIV,TILT=1.55,.11
VP1=np.array([331.,265.]); VP2=np.array([354.,283.])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def z_wall(dx,dy):
    b=dx*AX+dy*AY; c=1-AX*AX-AY*AY; return (-b+np.sqrt(b*b+c*(dx*dx+dy*dy)))/c/OUT
def z_river(dx,dy): return RIV*(dy-TILT*dx)
def z1(dx,dy): return np.maximum(np.maximum(z_wall(dx,dy),z_river(dx,dy)),1.)
