# canvas.py : the wide picture (K=1): the film's place (cam/ext/184, columns 0..CUT) | a gap of GAP columns | Room 1's first picture without him and his wake -> canvas.png, canvas_m.png (white = to be painted)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/cam')
from cl import *
CUT,GAP=408,160
def new():
    e=cv2.resize(cv2.imread(S+'/r1/ext/000.png'),(576,1120),interpolation=cv2.INTER_AREA);c=cv2.imread(S+'/r1/cw/000.png');w=ss(300,330,np.arange(716,dtype=np.float32)*0+np.arange(716))[:,None,None];w=ss(0,24,np.arange(716,dtype=np.float32))[:,None,None]
    e=e.astype(np.float32);e[404:]=e[404:]*(1-w)+c*w;return (e+.5).astype(np.uint8)
if __name__=='__main__':
    a=cv2.resize(cv2.imread(S+'/cam/ext/184.png'),(576,1120),interpolation=cv2.INTER_AREA);b=new();o=np.zeros((1120,CUT+GAP+576,3),np.uint8);m=np.zeros(o.shape[:2],np.uint8)
    o[:,:CUT]=a[:,:CUT];o[:,CUT+GAP:]=b;m[:,CUT:CUT+GAP+3]=255;t=np.linspace(0,1,GAP)[None,:,None];o[:,CUT:CUT+GAP]=(cv2.blur(a[:,CUT-24:CUT],(24,61))[:,12:13]*(1-t)+cv2.blur(b[:,:24],(24,61))[:,12:13]*t).astype(np.uint8)
    cv2.imwrite('canvas.png',o);cv2.imwrite('canvas_m.png',m);print(o.shape)
