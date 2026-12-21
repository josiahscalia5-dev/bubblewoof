# pair.py name frame x0,y0,x1,y1 out : the video still (left) and the game (right), same place, same size
import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
n,f,c,o=sys.argv[1],int(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')],sys.argv[4]
v=cv2.resize(cv2.imread(f'n/{f:03d}.png'),(1080,1908),interpolation=cv2.INTER_CUBIC)
g=cv2.imread(f'out/{n}.png');vh=480*g.shape[0]/1080;top=round((317.2-.374*vh+104)*2.25)/2.25-104;g=g[round(-top*2.25):][:1908]
x0,y0,x1,y1=[round(a*2.25) for a in c]
cv2.imwrite(o,np.hstack([v[y0:y1,x0:x1],np.zeros((y1-y0,8,3),np.uint8),g[y0:y1,x0:x1]]),[cv2.IMWRITE_JPEG_QUALITY,94])
d=np.abs(v.astype(int)-g.astype(int));print(n,'average difference',round(float(d.mean()),2),'of 255; 99th',int(np.percentile(d.max(-1),99)))
