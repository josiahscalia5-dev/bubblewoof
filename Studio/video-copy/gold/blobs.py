# blobs.py look|job|take : the brown glassy shapes left and right of him in the laundry room (three times, before a big gold button) are painted over with water by the film painter
import sys,os,json,time;D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,D+'bw/pylib');sys.path.insert(0,D+'vace')
import cv2,numpy as np
from film import job,take,J
Y0,Y1=336,640
# picture: middle of the left one x,y, middle of the right one x,y, half width, half height
E=dict(a=[(104,204,418,284,418,14,10),(106,192,432,296,432,24,16),(108,176,446,308,446,30,20),(110,162,462,326,462,36,24),(112,148,481,341,481,42,28),(114,130,502,356,502,48,32),(116,108,529,379,529,54,36),(118,78,566,404,566,60,40),(119,58,585,424,585,62,42),(120,36,606,446,606,62,44)],
 b=[(288,186,322,294,322,18,11),(290,181,337,298,337,24,15),(292,173,350,296,350,28,18),(294,177,367,301,367,27,20),(296,171,386,308,386,28,21),(298,162,408,314,408,31,24),(300,154,428,326,428,38,26),(302,140,452,344,452,44,29),(304,130,480,354,480,48,32),(306,115,508,364,508,54,36),(308,86,552,392,552,60,42),(309,66,575,412,575,64,46),(310,42,600,436,600,66,48)],
 c=[(318,200,420,284,420,16,12),(320,194,425,292,425,22,15),(322,186,432,302,432,28,18),(324,176,440,316,440,32,22),(326,164,452,320,452,36,24),(328,154,468,330,468,40,28),(330,146,484,338,484,46,31),(331,140,498,344,498,48,33),(332,128,515,358,515,52,36),(333,114,530,366,530,56,38),(334,92,548,390,548,60,42),(335,70,566,412,566,64,46),(336,46,588,434,588,66,48)])
R=dict(a=(104,120),b=(288,314),c=(318,336))
def mask(k,f):
    t=np.array(E[k],float);m=np.zeros((848,480),np.uint8)
    if not t[0,0]<=f<=t[-1,0]:return m
    q=[np.interp(f,t[:,0],t[:,i]) for i in range(1,7)]
    for x,y in ((q[0],q[1]),(q[2],q[3])):cv2.ellipse(m,(round(x),round(y)),(round(q[4]*1.12),round(q[5]*1.12)),0,0,360,255,-1)
    return m
def him(f):                                       # he stays as he is
    a=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg')[662:662+418,1288:1288+405,1];b=(77,358,283,315);y,x=np.mgrid[0:848,0:480].astype(np.float32)
    return cv2.remap(a,((x+.5-b[0])/b[2]*405-.5).astype(np.float32),((y+.5-b[1])/b[3]*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
pic=lambda f:cv2.imread(D+f'bw/r2/n/{f:03d}.png')
def full(k,f):m=mask(k,f);h=cv2.dilate(him(f),np.ones((3,3),np.uint8));return np.where(h>60,0,m).astype(np.uint8)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='look':
        rows=[]
        for k in 'abc':
            a,z=R[k];r=[]
            for f in np.linspace(a,min(z,E[k][-1][0]),10).round().astype(int):
                p=pic(f);c,_=cv2.findContours(full(k,f),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(p,c,-1,(60,255,60),1);cv2.putText(p,str(f),(6,Y0+22),0,.6,(255,255,255),1);r.append(p[Y0:Y1])
            rows.append(np.hstack(r))
        cv2.imwrite('blobs.jpg',np.vstack(rows),[1,88])
    if w=='job':
        for k in sys.argv[2]:
            a,z=R[k];V=[pic(f)[Y0:Y1] for f in range(a,z+1)];M=[full(k,f)[Y0:Y1] for f in range(a,z+1)];print(k,len(V));job('blob_'+k,V,M,'swirl',seed=3)
