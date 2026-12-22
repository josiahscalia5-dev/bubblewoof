# seams.py stills-folder [rows] : laundry room or Room 1: how well the strips above and below fit the video: the step across the seam (mean of rows just outside minus just inside, minus the normal change between rows), per picture -> list, seams_<side>.npy
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from multiprocessing import Pool
D='/tmp/claude-0/s/518830892029/scratchpad/';SN=sys.argv[1]
def one(p):
    s=cv2.imread(p);M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA).astype(np.float32)[:,48:528];T=s[880:992,600:1176].astype(np.float32)[:,48:528];L=s[880:1056,8:584].astype(np.float32)[:,48:528]
    q=lambda a:cv2.GaussianBlur(a,(0,0),3)
    up=q((T[98:103].mean(0)-M[1:6].mean(0))[None])[0];n1=q((M[1:6].mean(0)-M[6:11].mean(0))[None])[0];lo=q((L[9:14].mean(0)-M[842:847].mean(0))[None])[0];n2=q((M[842:847].mean(0)-M[837:842].mean(0))[None])[0]
    e=lambda d,n:float(np.maximum(np.abs(d).max(-1)-np.abs(n).max(-1)*1.2,0).mean());return int(os.path.basename(p)[:3]),e(up,n1),e(lo,n2)
if __name__=='__main__':
    F=sorted(D+SN+'/'+f for f in os.listdir(D+SN) if f.endswith('.jpg'))
    with Pool(2) as P:R=np.array(P.map(one,F))
    np.save(D+'gold/seams.npy',R)
    for k,n in ((1,'above'),(2,'below')):
        o=R[np.argsort(-R[:,k])][:44];print(n,'middle %.1f'%np.median(R[:,k]),' '.join('%d:%.0f'%(a[0],a[k]) for a in o))
