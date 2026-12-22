# ring.py : where the second golden arch stands in every picture 12..66 (its lamps, its inner edge), measured in the game's own pictures.
# lamps: bright round spots on the ring; ring centre and radius from a circle/ellipse through them, step by step from picture 60 back
from base import *
def lamps(i):
    a=ext(i);L=a.min(2);b=cv2.GaussianBlur(L,(0,0),1.0)
    m=(b>205).astype(np.uint8);n,lab,st,ce=cv2.connectedComponentsWithStats(m,connectivity=4);o=[]
    for k in range(1,n):
        x,y,w,h,s=st[k]
        if 25<s<900 and .5<w/h<2 and s>.55*w*h:o.append((ce[k][0],ce[k][1],s))
    return np.array(o)
def fit(p,w=None):                      # circle (algebraic, then geometric)
    x,y=p[:,0],p[:,1];A=np.c_[2*x,2*y,np.ones(len(x))];c=np.linalg.lstsq(A,x*x+y*y,rcond=None)[0];r=np.sqrt(c[2]+c[0]**2+c[1]**2);return np.array([c[0],c[1],r])
if __name__=='__main__':
    # start: picture 60, ring of lamps radius ~127 video px round (283,276)
    cx,cy=px(283,276);cur=np.array([cx,cy,127*K]);out={}
    for i in list(range(60,11,-1))+list(range(61,86)):
        if i==61:cur=np.array(out[60][:3])
        q=lamps(i);
        for _ in range(4):
            r=np.hypot(q[:,0]-cur[0],q[:,1]-cur[1]);ok=(abs(r-cur[2])<cur[2]*.07)&(q[:,1]<cur[1]+cur[2]*.35);c=fit(q[ok])
            if ok.sum()<5:break
            cur=c
        r=np.hypot(q[ok,0]-cur[0],q[ok,1]-cur[1]);out[i]=(*cur,ok.sum(),np.abs(r-cur[2]).max())
        if i%4==0:print(i,'centre (%.1f, %.1f) radius %.1f video px, %d lamps, worst %.2f px'%(cur[0]/K+X0+.33,cur[1]/K+Y0+.33,cur[2]/K,ok.sum(),out[i][4]))
    np.save('ring.npy',np.array([[i,*out[i]] for i in sorted(out)]))
