# unroll.py : the drum's wall and the river of a film picture rolled out flat. Camera: focal length f (film px), tube radius 1, camera at (cx,cy) from the tube's axis, vanishing point (px,py)
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
V=S+"v3/"
def wall(im,k,px,py,cx,cy,f,z0,z1,h,a0=-200,a1=20,w=1400):
    A=np.radians(np.linspace(a0,a1,w))[None]; Z=np.geomspace(z1,z0,h)[:,None]          # far at the top, near at the bottom
    X=(f*(np.cos(A)-cx)/Z+px)*k; Y=(f*(np.sin(A)-cy)/Z+py)*k
    return cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=(40,40,40))
def river(im,k,px,py,f,H,z0,z1,h,x0,x1,w):
    X=np.linspace(x0,x1,w)[None]; Z=np.geomspace(z1,z0,h)[:,None]; U=(f*X/Z+px)*k; W=np.broadcast_to((f*H/Z+py)*k,U.shape)
    return cv2.remap(im,U.astype(np.float32),W.astype(np.float32),cv2.INTER_LINEAR,borderValue=(40,40,40))
if __name__=="__main__":
    im=cv2.imread(V+"up4/000.png"); im1=cv2.resize(cv2.imread(V+"n/104.png"),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); im2=cv2.imread(V+"up4/360.png"); im3=cv2.imread(V+"up4/264.png")
    f=680
    a=wall(im1,4,250,272,0,.0,f,1.35,9,800); b=wall(im2,4,240,330,0,0,f,1.3,9,800); c=wall(im3,4,240,330,0,0,f,1.3,9,800)
    cv2.imwrite(V+"sheets/u_wall.jpg",np.vstack([a,b,c]),[1,88])
    d=river(im1,4,250,272,f,.42,.55,6,900,-1.1,1.1,1000); e=river(im2,4,240,330,f,.42,.55,6,900,-1.1,1.1,1000); cv2.imwrite(V+"sheets/u_river.jpg",np.hstack([d,e]),[1,88])
