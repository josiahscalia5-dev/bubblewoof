import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lama import *
e134=([401,555,617,679,741,848,1018],[194,93,67,44,4,-60,-165],[289,374,400,430,467,530,632])
def edge(e,yy): return np.interp(yy,e[0],e[1]),np.interp(yy,e[0],e[2])
def clean(u,y):
    """clean stream from the two moments of the video where he is in the air; u -1..1 across, y in video px"""
    f3,f4=frame(133),frame(134)
    yy=np.where(y>846,324+524*524/np.maximum(y-324,1),y)
    l4,r4=edge(e134,yy)
    def get(u):
        xs=(l4+r4)/2+u*(r4-l4)/2
        t=ss(735,765,yy)[...,None]
        return samp(f3,xs,yy)*(1-t)+samp(f4,xs,yy)*t
    a=get(u);b=get(-u)
    # right half low down: use the left half mirrored (the small video mark sits there)
    w=(ss(.02,.12,u)*ss(772,790,yy))[...,None]
    return a*(1-w)+b*w
