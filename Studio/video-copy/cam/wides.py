import sys;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/cam")
from cl import *
exec(open(S+'/cam/tall.py').read().rsplit("if __name__=='__main__':",1)[0])
r=[]
for g in (162,168,174,180,186,190):
    T=wide(g)[156:156+330];G=cv2.cvtColor((T*255).astype(np.uint8),6).astype(np.float32)/255;b=T[...,0]-T[...,2];Q=np.dstack([lp(G,1.5)*1.,lp(b,2.)*2.]);J=0
    gx=[cv2.Sobel(Q[...,i],5,1,0,ksize=5) for i in (0,1)];gy=[cv2.Sobel(Q[...,i],5,0,1,ksize=5) for i in (0,1)]
    xx_=lp(sum(a*a for a in gx),22);yy_=lp(sum(a*a for a in gy),22);xy_=lp(sum(a*c for a,c in zip(gx,gy)),22);th=.5*np.arctan2(2*xy_,xx_-yy_)          # direction of the strongest change; the stripe runs across it
    V=(T*255).astype(np.uint8).copy()
    for y in (20,70,120,180,240):
        for x in range(30,V.shape[1]-20,60):
            a=th[y,x]+np.pi/2;d=np.array([np.cos(a),np.sin(a)])*22;p=np.array([x,y]);cv2.line(V,tuple((p-d).astype(int)),tuple((p+d).astype(int)),(255,255,255),2)
    for x in range(-180,660,60): cv2.putText(V,str(x),(int((x+180)*1.5),320),0,.5,(0,255,255),1)
    r.append(tag(V,g,.8))
sheet('/tmp/claude-0/s/383958245476/scratchpad/wides.jpg',r,2,.9)
